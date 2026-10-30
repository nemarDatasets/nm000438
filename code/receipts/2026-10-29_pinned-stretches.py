"""Receipt: stretches of consecutive samples constant at an extreme int32 count, per run and channel (nm000438).

Usage:
  python 2026-10-29_pinned-stretches.py scan <nm000438 root> <task> <n_tasks> <out dir>
  python 2026-10-29_pinned-stretches.py write <nm000438 root> <out dir> <target dir>
  python 2026-10-29_pinned-stretches.py report <nm000438 root> <nm000438 git clone> <out dir>

`scan` reads every int32 sample of its share of the runs (runs sorted by path, balanced by bytes) and writes one .npz
per run; `write` writes the events.tsv of every run with a stretch >= 1 s, and task-clinical_events.json, under
<target dir>; `report` checks that every run was scanned, compares the events files at the checkout with them, and
prints the tables. A stretch is a maximal run of >= 2
consecutive samples of one channel with the same value v, |v| >= 8,388,000 (PR #1's "constant at the extreme").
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
    return sorted(root.glob("sub-*/ses-*/ieeg/*_ieeg.vhdr"))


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
    gb = load[task] / 1e9
    print(f"task {task}/{n_tasks}: {len(mine)} runs, {gb:.1f} GB in {time.time() - t0:.0f} s")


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


def events_path(root: Path, vhdr: Path) -> str:
    return (vhdr.relative_to(root).parent / vhdr.name.replace("_ieeg.vhdr", "_events.tsv")).as_posix()


def write(root: Path, out: Path, target: Path) -> None:
    n_files = n_rows = 0
    for vhdr in runs(root):
        text = events_text(np.load(out / (vhdr.name.removesuffix("_ieeg.vhdr") + ".npz")))
        if text is not None:
            (target / events_path(root, vhdr)).parent.mkdir(parents=True, exist_ok=True)
            (target / events_path(root, vhdr)).write_text(text)
            n_files, n_rows = n_files + 1, n_rows + text.count("\n") - 1
    (target / "task-clinical_events.json").write_text(EVENTS_JSON)
    print(f"wrote {n_files} events.tsv ({n_rows} rows) and task-clinical_events.json under {target}")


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


def report(root: Path, clone: Path, out: Path) -> None:
    vhdrs = runs(root)
    head = git(clone, "rev-parse", "HEAD").decode().strip()
    print(f"checkout {head}, origin/main {git(clone, 'rev-parse', 'origin/main').decode().strip()}\n")
    missing = [v for v in vhdrs if not (out / (v.name.removesuffix("_ieeg.vhdr") + ".npz")).exists()]
    assert not missing, f"{len(missing)} runs not scanned, e.g. {missing[:3]}"
    keys = annex_keys(clone, "origin/main")
    assert len(keys) == 2 * len(vhdrs), (len(keys), len(vhdrs))
    n_match, n_bytes = 0, 0
    tot = dict(runs=0, samples=0, hours=0.0, ch_any=0, ch_min=0, n_all=0, n_min=0, s_all=0.0, s_min=0.0, s_min_good=0.0,
               n_10=0, s_10=0.0, bad=0, bad_over=0, good_over=0)
    hist = np.zeros(N_BINS, np.int64)
    values: Counter = Counter()
    per_run, per_sub = [], defaultdict(lambda: [0, 0, 0, 0.0, 0.0])
    expected: dict[str, str] = {}
    for vhdr in vhdrs:
        stem = vhdr.name.removesuffix("_ieeg.vhdr")
        sub = stem.split("_")[0]
        z = np.load(out / f"{stem}.npz")
        names, sfreq, n = list(z["names"]), float(z["sfreq"]), int(z["n"])
        base = vhdr.relative_to(root).as_posix().removesuffix(".vhdr")
        n_match += (keys[f"{base}.vhdr"] == str(z["sha_vhdr"])) + (keys[f"{base}.eeg"] == str(z["sha_eeg"]))
        n_bytes += vhdr.stat().st_size + vhdr.with_suffix(".eeg").stat().st_size
        rel = vhdr.relative_to(root).parent / f"{stem}_channels.tsv"
        rows = list(csv.DictReader(io.StringIO(git(clone, "show", f"HEAD:{rel.as_posix()}").decode()), delimiter="\t"))
        assert [r["name"] for r in rows] == names, rel
        bad = np.array([r["status"] == "bad" for r in rows])
        tot["runs"] += 1
        tot["samples"] += n * len(names)
        tot["hours"] += n / sfreq / 3600
        per_sub[sub][0] += 1
        hist += z["hist"].sum(axis=0)
        pv = z["pv"]
        for c, v, cnt, smp in pv.tolist():
            values[v] += smp
        tot["n_all"] += int(pv[:, 2].sum()) if len(pv) else 0
        tot["s_all"] += (pv[:, 3].sum() / sfreq) if len(pv) else 0.0
        tot["ch_any"] += len({c for c in pv[:, 0].tolist()}) if len(pv) else 0
        frac = np.zeros(len(names))
        if len(pv):
            np.add.at(frac, pv[:, 0], pv[:, 3] / n)  # share of samples in a stretch, per channel
        tot["bad"] += int(bad.sum())
        tot["bad_over"] += int((frac[bad] > 0.5).sum())
        tot["good_over"] += int((frac[~bad] > 0.5).sum())
        text = events_text(z)
        if text is not None:
            expected[events_path(root, vhdr)] = text
        k = z["kept"]
        k = k[k[:, 2] >= MIN_S * sfreq]
        if not len(k):
            continue
        chans = np.unique(k[:, 0])
        good_k = k[~bad[k[:, 0]]]
        union = merge(k[:, 1], k[:, 1] + k[:, 2])
        union_good = merge(good_k[:, 1], good_k[:, 1] + good_k[:, 2]) if len(good_k) else []
        dur = k[:, 2].sum() / sfreq
        tot["ch_min"] += len(chans)
        tot["n_min"] += len(k)
        tot["s_min"] += dur
        tot["n_10"] += int((k[:, 2] >= 10 * sfreq).sum())
        tot["s_10"] += k[k[:, 2] >= 10 * sfreq][:, 2].sum() / sfreq
        tot["s_min_good"] += good_k[:, 2].sum() / sfreq if len(good_k) else 0.0
        per_sub[sub][1] += 1
        per_sub[sub][2] += len(k)
        per_sub[sub][3] += dur
        per_sub[sub][4] += sum(e - s for s, e in union_good) / sfreq
        per_run.append((stem, n / sfreq, len(names), len(chans), int(bad[chans].sum()), len(k), len(good_k), dur,
                        sum(e - s for s, e in union) / sfreq, sum(e - s for s, e in union_good) / sfreq))
    print(f"{tot['runs']} runs ({tot['hours']:.1f} h, {tot['samples']:.4g} samples x channels), every int32 sample read; "
          f"sha256 of {n_match} of {2 * tot['runs']} files read ({n_bytes / 1e12:.2f} TB) equals its git-annex key at origin/main.")
    print(f"All stretches (>= 2 samples): {tot['n_all']} on {tot['ch_any']} channels, {tot['s_all'] / 3600:.1f} channel-hours; "
          "length histogram (samples, count): "
          + ", ".join(f"{2 ** b}-{2 ** (b + 1) - 1}: {c}" for b, c in enumerate(hist.tolist()) if c) + ".")
    print("Stretch values (share of stretch samples): "
          + ", ".join(f"{v} ({100 * s / sum(values.values()):.2f}%)" for v, s in values.most_common()) + ".")
    print(f"With every sample read, {tot['bad_over']} of the {tot['bad']} channels `bad` in channels.tsv at the checkout are "
          f"in a stretch for more than 50% of their run's samples, and {tot['good_over']} other channels are.")
    tree = git(clone, "ls-tree", "-r", "--name-only", "HEAD").decode().splitlines()
    at_head = {p for p in tree if p.endswith("_events.tsv")}
    equal = sum(git(clone, "show", f"HEAD:{p}").decode() == t for p, t in expected.items() if p in at_head)
    json_ok = "task-clinical_events.json" in tree and git(clone, "show", "HEAD:task-clinical_events.json").decode() == EVENTS_JSON
    print(f"events.tsv at the checkout: {equal} of {len(expected)} expected files equal "
          f"({sum(t.count(chr(10)) - 1 for t in expected.values())} artifact rows), {len(at_head - set(expected))} other "
          f"events.tsv; task-clinical_events.json as written by `write`: {json_ok}.")
    print(f"Stretches >= {MIN_S:g} s: {tot['n_min']} on {tot['ch_min']} channels in {len(per_run)} runs of "
          f"{sum(1 for s in per_sub.values() if s[1])} subjects, {tot['s_min'] / 3600:.1f} channel-hours, of which "
          f"{tot['s_min_good'] / 3600:.1f} on channels not `bad` in channels.tsv at the checkout; {tot['n_10']} of them "
          f">= 10 s ({tot['s_10'] / 3600:.1f} channel-hours).\n")
    print(f"| subject | runs with a stretch >= {MIN_S:g} s | stretches | channel-hours | hours with >= 1 non-bad channel in a stretch |")
    print("|---|---|---:|---:|---:|")
    for sub, (nr, hit, cnt, dur, ug) in sorted(per_sub.items()):
        if hit:
            print(f"| {sub} | {hit} of {nr} | {cnt} | {dur / 3600:.2f} | {ug / 3600:.2f} |")
    print(f"\n<details><summary>Per run ({len(per_run)} runs)</summary>\n")
    print("| run | duration (s) | channels | channels with a stretch | of which bad | stretches | on non-bad channels "
          "| channel-seconds | s with >= 1 channel in a stretch | s with >= 1 non-bad channel in a stretch |")
    print("|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|")
    for stem, dur_run, nch, nchan, nbad, cnt, cnt_good, dur, u, ug in per_run:
        print(f"| {stem} | {dur_run:.1f} | {nch} | {nchan} | {nbad} | {cnt} | {cnt_good} | {dur:.1f} | {u:.1f} | {ug:.1f} |")
    print("\n</details>")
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
