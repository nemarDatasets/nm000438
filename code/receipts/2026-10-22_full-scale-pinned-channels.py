import argparse
import re
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np

FULL_SCALE = 8_388_000  # abs int32 count; 24-bit full scale is 2**23 = 8_388_608
PASS1 = (200, 256)
REFINE = (5000, 128)
REFINE_RANGE = (0.25, 0.75)
BAD_FRACTION = 0.5


def read_vhdr(path):
    txt = path.read_text(encoding="utf-8")
    assert "BinaryFormat=INT_32" in txt and "DataOrientation=MULTIPLEXED" in txt, path
    chans = re.findall(r"^Ch\d+=([^,]*),[^,]*,([^,]*),", txt, flags=re.M)
    sfreq = 1e6 / float(re.search(r"SamplingInterval=([\d.]+)", txt).group(1))
    return [c[0] for c in chans], [c[1] for c in chans], sfreq


def fractions(x, n_windows, length):
    n = len(x)
    if n <= n_windows * length:
        n_windows, length = 1, n
    acc = np.zeros(x.shape[1])
    values = Counter()
    for start in np.linspace(0, n - length, n_windows).astype(np.int64):
        w = x[start : start + length].astype(np.int64)
        pinned = np.abs(w) >= FULL_SCALE
        acc += pinned.mean(axis=0)
        values.update(dict(zip(*(a.tolist() for a in np.unique(w[pinned], return_counts=True)))))
    return np.round(acc / n_windows, 4), f"{n_windows}x{length}", values


def scan(vhdr):
    names, res, sfreq = read_vhdr(vhdr)
    eeg = vhdr.with_suffix(".eeg")
    n = eeg.stat().st_size // (4 * len(names))
    assert n * 4 * len(names) == eeg.stat().st_size, eeg
    x = np.memmap(eeg, dtype="<i4", mode="r", shape=(n, len(names)))
    frac, how, values = fractions(x, *PASS1)
    lo, hi = REFINE_RANGE
    refined = how != f"1x{n}" and bool(((frac >= lo) & (frac <= hi)).any())
    if refined:
        frac, how, values = fractions(x, *REFINE)
    return dict(stem=vhdr.name.removesuffix("_ieeg.vhdr"), names=names, res=res, n=n, sfreq=sfreq, frac=frac, how=how,
                refined=refined, values=values)


def ranges(labels):
    nums = sorted(labels, key=int)
    out, i = [], 0
    while i < len(nums):
        j = i
        while j + 1 < len(nums) and int(nums[j + 1]) == int(nums[j]) + 1:
            j += 1
        out.append(nums[i] if i == j else f"{nums[i]}-{nums[j]}")
        i = j + 1
    return ", ".join(out)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("root", type=Path, help="nm000438 dataset root")
    root = parser.parse_args().root
    vhdrs = sorted(root.glob("sub-*/ses-*/ieeg/*_ieeg.vhdr"))
    with ThreadPoolExecutor(8) as ex:
        runs = list(ex.map(scan, vhdrs))
    hit = [r for r in runs if (r["frac"] > BAD_FRACTION).any()]
    res = sorted({v for r in runs for v in r["res"]})
    res_bad = sorted({v for r in hit for v, f in zip(r["res"], r["frac"]) if f > BAD_FRACTION})
    n_bad = sum(int((r["frac"] > BAD_FRACTION).sum()) for r in hit)
    n_refined = sum(r["refined"] for r in runs)
    print(f"{len(runs)} runs scanned: {sum(r['n'] <= PASS1[0] * PASS1[1] for r in runs)} at every sample, the others "
          f"at 200x256, of which {n_refined} were refined (5000x128, or every sample up to 640000 samples); "
          f"resolutions (µV/count): {', '.join(res)}; of the bad channels: {', '.join(res_bad)}, i.e. abs count "
          f"{FULL_SCALE} = {', '.join(sorted({f'{FULL_SCALE * abs(float(v)) / 1000:.1f}' for v in res_bad}))} mV.")
    values = sum((r["values"] for r in runs), Counter())
    top = ", ".join(f"{v} ({100 * c / values.total():.1f}%)" for v, c in values.most_common(3))
    print(f"Most frequent counts among the samples read at abs count >= {FULL_SCALE}: {top}.")
    print(f"{n_bad} channels in {len(hit)} runs of {len({r['stem'].split('_')[0] for r in hit})} subjects with more than "
          f"50% of samples at abs count >= {FULL_SCALE}; {sum(r['n'] < r['sfreq'] for r in hit)} of these runs are shorter "
          "than 1 s.\n")
    per_sub = defaultdict(list)
    n_runs = defaultdict(int)
    for r in runs:
        n_runs[r["stem"].split("_")[0]] += 1
    for r in hit:
        per_sub[r["stem"].split("_")[0]].append(r)
    print("| subject | runs affected | bad channels per run | runs |")
    print("|---|---|---|---|")
    for sub, rs in sorted(per_sub.items()):
        counts = [int((r["frac"] > BAD_FRACTION).sum()) for r in rs]
        span = f"{min(counts)}" if min(counts) == max(counts) else f"{min(counts)}-{max(counts)}"
        labels = [re.search(r"_run-(\d+)", r["stem"]).group(1) for r in rs]
        print(f"| {sub} | {len(rs)} of {n_runs[sub]} | {span} | {ranges(labels)} |")
    print(f"\n<details><summary>Per-run summary ({len(hit)} runs)</summary>\n")
    print("| run | samples | channels | windows x samples | bad channels | % of samples at full scale (min-max) |")
    print("|---|---:|---:|---|---:|---|")
    for r in hit:
        f = r["frac"][r["frac"] > BAD_FRACTION]
        print(f"| {r['stem']} | {r['n']} | {len(r['names'])} | {r['how']} | {len(f)} "
              f"| {100 * f.min():.1f}-{100 * f.max():.1f} |")
    print("\n</details>\n\n<details><summary>Per-channel % of samples at full scale (all bad channels)</summary>\n")
    for r in hit:
        listed = ", ".join(f"{n} {100 * f:.1f}" for n, f in zip(r["names"], r["frac"]) if f > BAD_FRACTION)
        print(f"- {r['stem']}: {listed}")
    print("\n</details>")


if __name__ == "__main__":
    main()
