#!/usr/bin/env python3
"""jfb1030 final lane (Oct 2026), nm000438: write ds004100 positions for the subjects whose identity was CONFIRMED by
nm438_ds004100_identity.py (report JSON). Per subject: electrodes.tsv x/y/z for the accepted contacts (confirmed from the signal,
not contradicted, lead rule applied) that have exactly one non-n/a position in ds004100's space-fsaverage electrodes.tsv;
every other contact stays n/a. coordsystem.json = ds004100's space (fsaverage), units mm (ds004100 says 'm' but its values and
its own description are mm), with a provenance description. participants.tsv ds004100_participant = sub-HUPnnn.
Channel types are NOT changed. Usage: nm438_apply_positions.py <clone> <identity.json> <ds_meta_dir> <out_summary.json>"""
import csv, glob, json, re, sys

C, REP, META, OUT = sys.argv[1:5]
rep = json.load(open(REP))


def canon(n):
    t = re.sub(r"^(EEG|POL)\s+", "", n.strip(), flags=re.I); t = re.sub(r"-ref$", "", t, flags=re.I).replace(" ", "")
    m = re.match(r"^([A-Za-z'_]+?)0*(\d+)$", t)
    return (m.group(1).upper() + str(int(m.group(2)))) if m else t.upper()


def rtsv(p):
    return list(csv.DictReader(open(p, encoding="utf-8-sig"), delimiter="\t"))


def wtsv(p, rows, cols):
    with open(p, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, delimiter="\t", lineterminator="\n"); w.writerow(cols)
        for r in rows:
            w.writerow([r[c] for c in cols])


summary = {}
pp = f"{C}/participants.tsv"; prow = rtsv(pp); pcols = list(prow[0].keys())
for sub, S in rep["subjects"].items():
    hup = S["candidate"]
    if not S.get("identity_confirmed"):
        summary[sub] = dict(hup=hup, identity_confirmed=False); continue
    elec, csys = {}, []
    for ep in glob.glob(f"{META}/{hup}/*/ieeg/*_space-*_electrodes.tsv"):
        csys.append(json.load(open(ep.replace("_electrodes.tsv", "_coordsystem.json"))))
        for r in rtsv(ep):
            elec.setdefault(canon(r["name"]), set()).add((r["x"], r["y"], r["z"]))
    assert len(csys) == 1 and csys[0]["iEEGCoordinateSystem"] == "fsaverage", csys
    pos = {c: list(elec[c])[0] for c in S["accepted"] if c in elec and len(elec[c]) == 1 and all(v not in ("n/a", "") for v in list(elec[c])[0])}
    ep = glob.glob(f"{C}/{sub}/*/ieeg/{sub}_*_electrodes.tsv"); assert len(ep) == 1; ep = ep[0]
    rows = rtsv(ep); cols = list(rows[0].keys())
    chnames = {r["name"] for p in glob.glob(f"{C}/{sub}/*/ieeg/*_channels.tsv") for r in rtsv(p)}
    assert sum(canon(r["name"]) in pos for r in rows) == len({canon(r["name"]) for r in rows} & set(pos)), "duplicate canon names"
    n = 0
    for r in rows:
        if canon(r["name"]) in pos and r["name"] in chnames:
            assert (r["x"], r["y"], r["z"]) == ("n/a", "n/a", "n/a"), r
            r["x"], r["y"], r["z"] = pos[canon(r["name"])]; n += 1
    assert max(abs(float(v)) for xyz in pos.values() for v in xyz) > 1.0, "values not mm-scale"
    wtsv(ep, rows, cols)
    cj = ep.replace("_electrodes.tsv", "_coordsystem.json")
    clips = [c for c in S["clip_results"] if c["aligned"]]
    d = {"iEEGCoordinateSystem": "fsaverage", "iEEGCoordinateUnits": "mm",
         "iEEGCoordinateSystemDescription": (
             f"Coordinates copied from OpenNeuro ds004100 v1.1.3 (doi:10.18112/openneuro.ds004100.v1.1.3, CC0), participant {hup}, "
             f"for the {n} contacts whose identity was confirmed from the signal (Oct 2026, code/jfb1030_nm000438_ds004100_identity.py: "
             f"{len(clips)} ds004100 clip(s) found inside this subject's recording with normalised cross-correlation >= 0.9; per-contact correlation rule, "
             f"lead rule). The other {len(rows) - n} contacts stay n/a; the release itself has no localisation. ds004100's coordsystem gives units 'm', "
             f"but its values are in mm (its description: FreeSurfer surface RAS of a 256x256x256 mm^3 volume). ds004100: "
             f"{csys[0].get('iEEGCoordinateSystemDescription', '')}")}
    json.dump(d, open(cj, "w", encoding="utf-8"), indent=2, ensure_ascii=False); open(cj, "a").write("\n")
    for r in prow:
        if r["participant_id"] == sub:
            assert r["ds004100_participant"] == "n/a"; r["ds004100_participant"] = hup
    summary[sub] = dict(hup=hup, identity_confirmed=True, accepted=len(S["accepted"]), with_position=len(pos), electrodes_rows_filled=n,
                        electrodes_rows=len(rows), aligned_clips=len(clips))
    print(sub, json.dumps(summary[sub]))
wtsv(pp, prow, pcols)
json.dump(summary, open(OUT, "w"), indent=1)
print("APPLY_DONE", sum(v.get("electrodes_rows_filled", 0) for v in summary.values()))
