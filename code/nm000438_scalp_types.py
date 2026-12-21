#!/usr/bin/env python3
"""Fix for nm000438 (Julien Gadonneix feedback #5), applied Oct 2026 after his PR #1 was merged
(it edits the same channels.tsv files).

Root cause (checked 30 Oct 2026): the conversion copied `type` from each release `_channels.tsv`, matching channel names
case-sensitively. The release writes `FZ`, `CZ`, `FP1`, `FP2` (type EEG); the MEF channel names are `Fz`, `Cz`, `Fp1`,
`Fp2`; the lookup failed and the converter fell back to MISC. Affected: sub-PennEPI00082, 00087, 00088, 00090, 00091,
00095, 00096, 00102, 00106 (every run).
Fix: for every BIDS channels.tsv row typed MISC whose name matches, case-insensitively, a release channels.tsv row of the
same subject, set `type` to the release type; then recount the type counts in the matching _ieeg.json.
ROC typed EEG in sub-PennEPI00086 and FP1/FP2 typed ECOG in sub-PennEPI00004 are the RELEASE's own types: left as is
(documented in the README).
Usage: nm000438_scalp_types.py <clone> [--write]
"""
import csv, glob, json, os, sys, collections

root = sys.argv[1]; write = "--write" in sys.argv
KEYS = {"EEG": "EEGChannelCount", "MISC": "MiscChannelCount", "ECOG": "ECOGChannelCount", "SEEG": "SEEGChannelCount",
        "ECG": "ECGChannelCount", "EOG": "EOGChannelCount", "EMG": "EMGChannelCount", "TRIG": "TriggerChannelCount"}
tot = collections.Counter()
for sd in sorted(glob.glob(f"{root}/sub-PennEPI*")):
    sub = os.path.basename(sd)
    rel = glob.glob(f"{root}/sourcedata/*/files/primary/{sub}/ses-postimplant/ieeg/*_channels.tsv")
    if not rel:
        continue
    rtype = {}
    for r in csv.DictReader(open(rel[0]), delimiter="\t"):
        rtype[r["name"].upper()] = r["type"]
    for f in sorted(glob.glob(f"{sd}/ses-postimplant/ieeg/*_channels.tsv")):
        rows = list(csv.reader(open(f), delimiter="\t"))
        h = rows[0]; it = h.index("type"); n = 0
        for r in rows[1:]:
            t = rtype.get(r[0].upper())
            if r[it] == "MISC" and t and t != "MISC" and r[0] != r[0].upper():
                r[it] = t; n += 1; tot[(sub, r[0], t)] += 1
        if n and write:
            with open(f, "w", newline="") as o:
                csv.writer(o, delimiter="\t", lineterminator="\n").writerows(rows)
            js = f.replace("_channels.tsv", "_ieeg.json"); d = json.load(open(js))
            c = collections.Counter(r[it] for r in rows[1:])
            for t, k in KEYS.items():
                if k in d or c.get(t):
                    d[k] = c.get(t, 0)
            json.dump(d, open(js, "w"), indent=2); open(js, "a").write("\n")
for k, v in sorted(tot.items()):
    print(*k, v)
print("rows changed", sum(tot.values()), "write" if write else "(dry run)")
