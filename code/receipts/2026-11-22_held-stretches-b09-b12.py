"""Receipt: held-sample marking for the subjects of CHANGES batches b09-b12 (nm000438).

Usage:
  python 2026-11-22_held-stretches-b09-b12.py scan <nm000438 root> <task> <n_tasks> <out dir>
  python 2026-11-22_held-stretches-b09-b12.py write <nm000438 root> <out dir> <target dir>
  python 2026-11-22_held-stretches-b09-b12.py report <nm000438 root> <nm000438 git clone> <out dir>

The batches added from 2026-11-10 on were converted without PR #1's marking. This applies the same two rules to the
runs of their 32 subjects, from one read of every int32 sample (`scan` is 2026-10-29_pinned-stretches.py's, verbatim):
- channels.tsv: a channel in a stretch for more than 50% of its run's samples is `bad`, with `status_description`
  "constant at int32 count(s) <values> in <x>% of samples" (2026-10-22_constant-extreme-channels.py's rule and wording;
  that receipt sampled windows, 2026-10-29_pinned-stretches.md showed the full-read set is identical);
- events.tsv: one `artifact` row per stretch of at least 1 s (2026-10-29_pinned-stretches.py's `events_text`).
A stretch is a maximal run of >= 2 consecutive samples of one channel with the same value v, |v| >= 8,388,000.
"""

import csv
import hashlib
import io
import re
import subprocess
import sys
import time
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np

# CHANGES batches b09-b12
SUBJECTS = tuple(f"sub-PennEPI{n:05d}" for n in (
    45, 46, 47, 48, 50, 53, 54, 55, 56, 57,  # b09
    58, 59, 60, 63, 64,  # b10
    65, 66, 67, 69,  # b11
    70, 71, 74, 75, 77, 78, 80, 81, 84, 89, 97, 163, 214,  # b12
))
BAD_FRACTION = 0.5

EXTREME = 8_388_000  # abs int32 count, as in code/receipts/2026-10-22_constant-extreme-channels.py
MIN_S = 1.0  # stretches listed per run and channel: duration >= 1 s
FLOOR_S = 0.1  # stretches kept in the .npz: duration >= 0.1 s (shorter ones only counted)
CHUNK = 64 << 20  # bytes per read
N_BINS = 40  # log2 stretch-length histogram, in samples


def read_vhdr(path: Path) -> tuple[list[str], float]:
    txt = path.read_text(encoding="utf-8")
    assert "BinaryFormat=INT_32" in txt and "DataOrientation=MULTIPLEXED" in txt, path
    names = re.findall(r"^Ch\d+=([^,]*),", txt, flags=re.M)
    sfreq = 1e6 / float(re.search(r"SamplingInterval=([\d.]+)", txt).group(1))
    return names, sfreq


def scan_run(vhdr: Path, out: Path) -> None:
    names, sfreq = read_vhdr(vhdr)
    eeg = vhdr.with_suffix(".eeg")
    n_ch = len(names)
    n = eeg.stat().st_size // (4 * n_ch)
    assert n * 4 * n_ch == eeg.stat().st_size, eeg
    floor = max(2, int(np.ceil(FLOOR_S * sfreq)))
    hist = np.zeros((n_ch, N_BINS), np.int64)  # all stretches, by floor(log2(length))
    per_value: dict[tuple[int, int], np.ndarray] = defaultdict(lambda: np.zeros(2, np.int64))  # count, samples
    kept = []  # arrays of (channel, start, length, value) for length >= floor
    prev = np.zeros(n_ch, np.int64)  # last sample of the previous chunk
    open_start = np.full(n_ch, -1, np.int64)  # start sample of a stretch still open at the chunk end

    def close(ch: int, start: np.ndarray, length: np.ndarray, value: np.ndarray) -> None:
        hist[ch] += np.bincount(np.log2(length).astype(int), minlength=N_BINS)
        for v in np.unique(value).tolist():
            per_value[(ch, v)] += (int((value == v).sum()), int(length[value == v].sum()))
        keep = length >= floor
        if keep.any():
            kept.append(np.stack([np.full(keep.sum(), ch), start[keep], length[keep], value[keep]], axis=1))

    rows = max(1, CHUNK // (4 * n_ch))
    sha = hashlib.sha256()
    with eeg.open("rb") as f:
        for offset in range(0, n, rows):
            buf = f.read(min(rows, n - offset) * n_ch * 4)
            sha.update(buf)
            x = np.frombuffer(buf, dtype="<i4").reshape(-1, n_ch)
            ext = np.abs(x) >= EXTREME
            for ch in np.flatnonzero(ext.any(axis=0) | (open_start >= 0)).tolist():
                v = x[:, ch].astype(np.int64)
                same = np.empty(len(v), bool)
                same[0] = offset > 0 and v[0] == prev[ch]
                same[1:] = v[1:] == v[:-1]
                cont = ext[:, ch] & same  # sample i is in the same constant-extreme stretch as sample i - 1
                d = np.diff(np.concatenate(([open_start[ch] >= 0], cont, [False])).astype(np.int8))
                a, b = np.flatnonzero(d == 1), np.flatnonzero(d == -1)  # cont runs [a, b): samples a - 1 .. b - 1
                start = offset + a - 1
                if open_start[ch] >= 0:
                    start = np.concatenate(([open_start[ch]], start))
                if cont[-1]:  # still open at the chunk end
                    open_start[ch] = start[-1]
                    start, b = start[:-1], b[:-1]
                else:
                    open_start[ch] = -1
                if len(start):
                    rel = np.maximum(start - offset, 0)  # carried stretch: its value is v[0] (or prev if it ended there)
                    value = np.where(start - offset >= 0, v[rel], prev[ch])
                    close(ch, start, offset + b - start, value)
            prev = x[-1].astype(np.int64)
    for ch in np.flatnonzero(open_start >= 0).tolist():
        close(ch, open_start[ch : ch + 1], n - open_start[ch : ch + 1], prev[ch : ch + 1])
    kept_arr = np.concatenate(kept) if kept else np.zeros((0, 4), np.int64)
    np.savez_compressed(
        out, names=np.array(names), sfreq=sfreq, n=n, hist=hist, sha_eeg=sha.hexdigest(),
        sha_vhdr=hashlib.sha256(vhdr.read_bytes()).hexdigest(),
        pv=np.array([(c, v, *cs) for (c, v), cs in sorted(per_value.items())], np.int64).reshape(-1, 4),
        kept=kept_arr[np.lexsort((kept_arr[:, 1], kept_arr[:, 0]))])




def runs(root: Path) -> list[Path]:
    return sorted(v for s in SUBJECTS for v in root.glob(f"{s}/ses-*/ieeg/*_ieeg.vhdr"))


def scan(root: Path, task: int, n_tasks: int, out: Path) -> None:
    vhdrs = runs(root)
    sizes = [v.with_suffix(".eeg").stat().st_size for v in vhdrs]
    share = [[] for _ in range(n_tasks)]
    load = [0] * n_tasks
    for i in sorted(range(len(vhdrs)), key=lambda i: -sizes[i]):  # largest first onto the least loaded task
        k = load.index(min(load))
        share[k].append(vhdrs[i])
        load[k] += sizes[i]
    mine = share[task]
    out.mkdir(parents=True, exist_ok=True)
    t0 = time.time()

    def one(vhdr: Path) -> None:
        target = out / (vhdr.name.removesuffix("_ieeg.vhdr") + ".npz")
        if not target.exists():
            scan_run(vhdr, target.with_suffix(".tmp.npz"))
            target.with_suffix(".tmp.npz").replace(target)

    with ThreadPoolExecutor(4) as ex:
        list(ex.map(one, mine))
    print(f"task {task}/{n_tasks}: {len(mine)} runs, {load[task] / 1e9:.1f} GB in {time.time() - t0:.0f} s")


EVENTS_JSON = """{
  "onset": {"Description": "Time of the first sample of the stretch", "Units": "s"},
  "duration": {"Description": "Length of the stretch (samples / SamplingFrequency)", "Units": "s"},
  "trial_type": {
    "Description": "Event type",
    "Levels": {
      "artifact": "Stretch of at least 1 s in which one channel holds one int32 count with |count| >= 8,388,000 on consecutive samples (a held value is not physiological; no source states its cause). Rule and coverage: code/receipts/2026-10-29_pinned-stretches.md"
    }
  },
  "sample": {"Description": "0-based index of the first sample of the stretch"},
  "channel": {"Description": "Channel (channels.tsv name) the stretch belongs to"},
  "int32_value": {"Description": "The held int32 count, as stored in the .eeg (BinaryFormat INT_32, before the header resolution)"}
}
"""


def events_text(z: np.lib.npyio.NpzFile) -> str | None:
    """events.tsv of one run: one artifact row per stretch >= 1 s, by onset then channel order."""
    sfreq, names = float(z["sfreq"]), list(z["names"])
    k = z["kept"]
    k = k[k[:, 2] >= MIN_S * sfreq]
    if not len(k):
        return None
    k = k[np.lexsort((k[:, 0], k[:, 1]))]
    rows = [f"{s / sfreq:.6f}\t{n / sfreq:.6f}\tartifact\t{s}\t{names[c]}\t{v}" for c, s, n, v in k.tolist()]
    return "onset\tduration\ttrial_type\tsample\tchannel\tint32_value\n" + "\n".join(rows) + "\n"


def held(z: np.lib.npyio.NpzFile) -> tuple[np.ndarray, list[list[int]]]:
    """Share of each channel's samples in a stretch, and the held values of each channel."""
    n_ch, n = len(z["names"]), int(z["n"])
    frac = np.zeros(n_ch)
    values: list[list[int]] = [[] for _ in range(n_ch)]
    for c, v, _, smp in z["pv"].tolist():
        frac[c] += smp / n
        values[c].append(v)
    return frac, values


def channels_text(original: str, z: np.lib.npyio.NpzFile) -> str | None:
    """channels.tsv with the channels in a stretch for > 50% of the run `bad`, or None if there are none."""
    frac, values = held(z)
    bad = np.flatnonzero(frac > BAD_FRACTION)
    if not len(bad):
        return None
    rows = list(csv.reader(io.StringIO(original), delimiter="\t"))
    header, body = rows[0], rows[1:]
    assert [r[0] for r in body] == list(z["names"]) and "status_description" not in header, header
    i_status = header.index("status")
    header = header[: i_status + 1] + ["status_description"] + header[i_status + 1 :]
    for r in body:
        r.insert(i_status + 1, "n/a")
    for c in bad.tolist():
        vs = sorted(values[c])
        word = "count" if len(vs) == 1 else "counts"
        body[c][i_status] = "bad"
        body[c][i_status + 1] = f"constant at int32 {word} {' or '.join(map(str, vs))} in {100 * frac[c]:.1f}% of samples"
    return "".join("\t".join(r) + "\n" for r in [header, *body])


def rel(root: Path, vhdr: Path, suffix: str) -> str:
    return (vhdr.relative_to(root).parent / vhdr.name.replace("_ieeg.vhdr", suffix)).as_posix()


def expected(root: Path, clone: Path, out: Path, ref: str) -> dict[str, str]:
    """The channels.tsv and events.tsv this receipt writes, from the files at ref."""
    files = {}
    for vhdr in runs(root):
        z = np.load(out / (vhdr.name.removesuffix("_ieeg.vhdr") + ".npz"))
        ch = rel(root, vhdr, "_channels.tsv")
        text = channels_text(git(clone, "show", f"{ref}:{ch}").decode(), z)
        if text is not None:
            files[ch] = text
        text = events_text(z)
        if text is not None:
            files[rel(root, vhdr, "_events.tsv")] = text
    return files


def write(root: Path, out: Path, target: Path) -> None:
    files = expected(root, target, out, "origin/main")
    for path, text in files.items():
        (target / path).write_text(text)
    n_ch = sum(p.endswith("_channels.tsv") for p in files)
    print(f"wrote {n_ch} channels.tsv and {len(files) - n_ch} events.tsv under {target}")


def git(clone: Path, *args: str) -> bytes:
    out = subprocess.run(["git", "-C", clone, *args], capture_output=True)
    assert out.returncode == 0, out.stderr.decode()
    return out.stdout


def annex_keys(clone: Path, ref: str) -> dict[str, str]:
    """sha256 of every annexed .vhdr/.eeg at ref, from its SHA256E key."""
    tree = [line.split("\t") for line in git(clone, "ls-tree", "-r", ref).decode().splitlines()]
    tree = [(meta.split()[2], path) for meta, path in tree if path.startswith("sub-") and path.endswith((".vhdr", ".eeg"))]
    blobs = subprocess.run(["git", "-C", clone, "cat-file", "--batch"], input="".join(f"{b}\n" for b, _ in tree).encode(),
                           capture_output=True, check=True).stdout
    keys, pos = {}, 0
    for _, path in tree:
        end = blobs.index(b"\n", pos)
        size = int(blobs[pos:end].split()[2])
        blob = blobs[end + 1 : end + 1 + size].decode()
        pos = end + 2 + size
        m = re.search(r"SHA256E-s\d+--([0-9a-f]{64})", blob)
        assert m and "annex/objects" in blob, (path, blob[:100])
        keys[path] = m.group(1)
    return keys


def merge(starts: np.ndarray, ends: np.ndarray) -> list[tuple[int, int]]:
    """Union of [start, end) intervals."""
    out: list[tuple[int, int]] = []
    for s, e in sorted(zip(starts.tolist(), ends.tolist())):
        if out and s <= out[-1][1]:
            out[-1] = (out[-1][0], max(out[-1][1], e))
        else:
            out.append((s, e))
    return out


def ranges(labels: list[str]) -> str:
    nums = sorted(labels, key=int)
    out, i = [], 0
    while i < len(nums):
        j = i
        while j + 1 < len(nums) and int(nums[j + 1]) == int(nums[j]) + 1:
            j += 1
        out.append(nums[i] if i == j else f"{nums[i]}-{nums[j]}")
        i = j + 1
    return ", ".join(out)


def report(root: Path, clone: Path, out: Path) -> None:
    vhdrs = runs(root)
    print(f"checkout {git(clone, 'rev-parse', 'HEAD').decode().strip()}, "
          f"origin/main {git(clone, 'rev-parse', 'origin/main').decode().strip()}\n")
    subjects_at_main = {p.split("/")[0] for p in git(clone, "ls-tree", "--name-only", "origin/main").decode().split()}
    assert set(SUBJECTS) <= subjects_at_main, set(SUBJECTS) - subjects_at_main
    missing = [v for v in vhdrs if not (out / (v.name.removesuffix("_ieeg.vhdr") + ".npz")).exists()]
    assert not missing, f"{len(missing)} runs not scanned, e.g. {missing[:3]}"
    keys = {p: k for p, k in annex_keys(clone, "origin/main").items() if p.split("/")[0] in SUBJECTS}
    assert len(keys) == 2 * len(vhdrs), (len(keys), len(vhdrs))
    at_main = git(clone, "ls-tree", "-r", "--name-only", "origin/main").decode().splitlines()
    marked = [p for p in at_main if p.split("/")[0] in SUBJECTS and p.endswith("_events.tsv")]
    marked += [p for p in at_main if p.split("/")[0] in SUBJECTS and p.endswith("_channels.tsv")
               and "status_description" in git(clone, "show", f"origin/main:{p}").decode().split("\n", 1)[0]]
    print(f"{len(SUBJECTS)} subjects, {len(vhdrs)} runs; at origin/main they have {len(marked)} events.tsv or "
          "channels.tsv with status_description.")
    n_match = n_bytes = 0
    tot = Counter()
    per_sub = defaultdict(lambda: dict(runs=0, bad_runs=[], bad_counts=[], ev_runs=0, rows=0, s=0.0))
    for vhdr in vhdrs:
        stem = vhdr.name.removesuffix("_ieeg.vhdr")
        sub = stem.split("_")[0]
        z = np.load(out / f"{stem}.npz")
        base = vhdr.relative_to(root).as_posix().removesuffix(".vhdr")
        n_match += (keys[f"{base}.vhdr"] == str(z["sha_vhdr"])) + (keys[f"{base}.eeg"] == str(z["sha_eeg"]))
        n_bytes += vhdr.stat().st_size + vhdr.with_suffix(".eeg").stat().st_size
        sfreq, n = float(z["sfreq"]), int(z["n"])
        frac, _ = held(z)
        nbad = int((frac > BAD_FRACTION).sum())
        k = z["kept"]
        k = k[k[:, 2] >= MIN_S * sfreq]
        ps = per_sub[sub]
        ps["runs"] += 1
        tot["hours"] += n / sfreq / 3600
        if nbad:
            ps["bad_runs"].append(re.search(r"_run-(\d+)", stem).group(1))
            ps["bad_counts"].append(nbad)
            tot["bad"] += nbad
            tot["bad_runs"] += 1
            tot["bad_short"] += n < sfreq
        if len(k):
            bad = frac > BAD_FRACTION
            ps["ev_runs"] += 1
            ps["rows"] += len(k)
            ps["s"] += k[:, 2].sum() / sfreq
            tot["rows"] += len(k)
            tot["ev_runs"] += 1
            tot["ch_min"] += len(np.unique(k[:, 0]))
            tot["s"] += k[:, 2].sum() / sfreq
            tot["s_good"] += k[~bad[k[:, 0]]][:, 2].sum() / sfreq
            tot["n_10"] += int((k[:, 2] >= 10 * sfreq).sum())
            tot["s_10"] += k[k[:, 2] >= 10 * sfreq][:, 2].sum() / sfreq
    print(f"Every int32 sample of the {len(vhdrs)} runs ({tot['hours']:.1f} h) was read; the sha256 of {n_match} of "
          f"{2 * len(vhdrs)} files read ({n_bytes / 1e12:.2f} TB) equals its git-annex key at origin/main.")
    files = expected(root, clone, out, "origin/main")
    at_head = git(clone, "ls-tree", "-r", "--name-only", "HEAD").decode().splitlines()
    equal = sum(p in at_head and git(clone, "show", f"HEAD:{p}").decode() == t for p, t in files.items())
    changed = git(clone, "diff", "--name-only", "origin/main", "HEAD").decode().splitlines()
    sidecars = [p for p in changed if p.startswith("sub-")]
    print(f"At the checkout, {equal} of {len(files)} expected files equal this receipt's output; the checkout changes "
          f"{len(sidecars)} files under sub-*, all of them expected: {set(sidecars) <= set(files)}.\n")
    print(f"`bad`: {tot['bad']} channels in {tot['bad_runs']} runs of {sum(1 for p in per_sub.values() if p['bad_runs'])} "
          f"subjects are in a stretch for more than 50% of their run's samples ({tot['bad_short']} of these runs are "
          "shorter than 1 s).")
    print(f"`artifact`: {tot['rows']} stretches of at least {MIN_S:g} s on {tot['ch_min']} channels in {tot['ev_runs']} "
          f"runs of {sum(1 for p in per_sub.values() if p['ev_runs'])} subjects, {tot['s'] / 3600:.1f} channel-hours, of "
          f"which {tot['s_good'] / 3600:.1f} on channels not `bad`; {tot['n_10']} of them >= 10 s "
          f"({tot['s_10'] / 3600:.1f} channel-hours).\n")
    print("| subject | runs with `bad` channels | bad channels per run | runs | runs with `artifact` rows | rows "
          "| channel-hours |")
    print("|---|---|---|---|---|---:|---:|")
    for sub, p in sorted(per_sub.items()):
        if not (p["bad_runs"] or p["ev_runs"]):
            continue
        c = p["bad_counts"]
        span = "" if not c else (f"{min(c)}" if min(c) == max(c) else f"{min(c)}-{max(c)}")
        print(f"| {sub} | {len(p['bad_runs'])} of {p['runs']} | {span} | {ranges(p['bad_runs'])} "
              f"| {p['ev_runs']} of {p['runs']} | {p['rows']} | {p['s'] / 3600:.2f} |")
    clean = sorted(s for s, p in per_sub.items() if not (p["bad_runs"] or p["ev_runs"]))
    print(f"\nSubjects with neither: {', '.join(clean) or 'none'}.")
    print(f"\nPython {sys.version.split()[0]}, numpy {np.__version__}")


def main() -> None:
    cmd, args = sys.argv[1], sys.argv[2:]
    if cmd == "scan":
        scan(Path(args[0]), int(args[1]), int(args[2]), Path(args[3]))
    elif cmd == "write":
        write(Path(args[0]), Path(args[1]), Path(args[2]))
    else:
        report(Path(args[0]), Path(args[1]), Path(args[2]))


if __name__ == "__main__":
    main()
