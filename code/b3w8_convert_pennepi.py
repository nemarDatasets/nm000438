#!/usr/bin/env python3
"""b3w8 c-pennepi converter (adapted from b3w5_convert_mayo.py): one Pennsieve PennEPI release (IEEG.org migration,
MEF 2.1, one .mef per channel) -> one staged BIDS-iEEG subject in work/c-pennepi/stage/<pid>/.

Per release:
 * gate: the fetch is complete (raw/<pid>.FETCHED, or the fetch TSV is all ok except readme.md, whose listing size 198 is
   stale: the Discover asset readme is 180 bytes; checked 2026-10-08 against assets.discover.pennsieve.io/.../readme.md).
 * decode every channel with mef2dump (mef_lib_2_1; block CRCs validated on the compressed bytes; exit 3 if encrypted).
 * privacy: MEF header subject name / id / free-text fields must be empty (else HOLD, values not printed), recording start
   must be in January 2000 (the IEEG.org de-identification epoch; else HOLD). MEF originals then go byte-identical to
   sourcedata. Text files of the release are copied with every calendar date set to day 01 (date_scrub.tsv); the EDF
   header (scalp EEG) gets patient field anonymised and start date day 01 (edf_scrub.tsv).
 * runs split at MEF discontinuities (identical segment boundaries required on all channels), BrainVision INT_32 =
   the MEF integer counts unchanged, resolution = MEF voltage_conversion_factor (µV/count, sign kept), every written
   sample compared with the decoded MEF sample (exact equality).
 * sidecars from the release (_ieeg.json fields, _channels.tsv type/reference/group, sessions.tsv), MNI152NLin6ASym
   electrodes.tsv + coordsystem.json verbatim (+ enrichment columns region_coarse, atlas_label_aal3_coarse by name),
   defaced pre-implant T1w/T2w promoted to BIDS anat (acq-3D_defaced -> acq-3Ddefaced, empty JSON fields dropped).
 * everything else of the release -> sourcedata/pennsieve-<pid>-v<ver>/ (same relative paths; binaries moved, no copy).
Markers: conv/<pid>.CONVERTED (+ conv/<pid>.json summary) or conv/<pid>.HOLD (reason). Every rename is logged first in
stage/<pid>/moves.tsv; a re-run of an unfinished pid moves files back to raw/ before starting again.
Usage: b3w8_convert_pennepi.py <pid> [<pid> ...]   env PAR (decode threads, 16), NSUBJ (subjects in parallel, 1)
"""
import collections, concurrent.futures as cf, csv, datetime as dt, glob, json, os, re, shutil, subprocess, sys, time, traceback
import numpy as np

R = "/voyager/ceph/groups/sdp190/bpinto/ieeg-nemar-20261005"
W = f"{R}/work/c-pennepi"
RAW, DUMP, STAGE, CONV = f"{W}/raw", f"{W}/dump", f"{W}/stage", f"{W}/conv"
ENR = f"{R}/harness/b3w8_enrich_pennepi"
MEF2DUMP = os.environ.get("MEF2DUMP", f"{W}/mef2dump")
PAR = int(os.environ.get("PAR", "16"))
CHUNK = 1 << 19
# 2026-10-17 tiny-.eeg audit (batch3/pennepi/TINY-EEG-20261017.md): every PennEPI MEF recording starts with a block holding
# ONE all-zero sample, flagged discontinuous before the real first block (~1.5 s later). Split at discontinuities, it became
# run-01 = 1 sample of zeros on every channel (272-984 bytes; identical bytes for equal channel counts -> one shared annex key).
# SKIP_ZERO_LEAD=1: a LEADING segment of <= ZERO_LEAD_MAX samples that is all zero on all channels is not written as a BIDS run
# (it stays in the byte-identical MEF in sourcedata); run numbers are kept (the first written run is then run-02), so names
# match the subjects already on NEMAR. Default 0 = old behaviour, until Bruno/coordinator decide (deleting run-01 from the
# published subjects needs Bruno's go). The segment is always reported in the summary (zero_lead).
# 2026-10-17 18:32 (coordinator; Bruno go for removing the placeholder): the chain submits convert Jobs with a fixed
# command string, so the switch is ALSO a flag file: work/c-pennepi/chain/SKIP_ZERO_LEAD present -> skip the zero lead.
# Env SKIP_ZERO_LEAD=1 forces on, SKIP_ZERO_LEAD=0 forces off; unset -> the flag file decides (read at every start).
# SKIP_ZERO_LEAD_FLAG overrides the flag path (unit tests only). Backup: b3w8_convert_pennepi.py.bak-20261017-zlflag.
SKIP_ZERO_LEAD_FLAG = os.environ.get("SKIP_ZERO_LEAD_FLAG", f"{R}/work/c-pennepi/chain/SKIP_ZERO_LEAD")
_ZL_ENV = os.environ.get("SKIP_ZERO_LEAD", "")
SKIP_ZERO_LEAD = (_ZL_ENV == "1") if _ZL_ENV in ("0", "1") else os.path.exists(SKIP_ZERO_LEAD_FLAG)
SKIP_ZERO_LEAD_SRC = f"env SKIP_ZERO_LEAD={_ZL_ENV}" if _ZL_ENV in ("0", "1") else f"flag file {SKIP_ZERO_LEAD_FLAG} {'present' if SKIP_ZERO_LEAD else 'absent'}"
ZERO_LEAD_MAX = int(os.environ.get("ZERO_LEAD_MAX", "16"))
TEXT_EXT = (".json", ".jsonl", ".tsv", ".csv", ".txt", ".md", ".log", ".html", ".xfm", ".itksnap", ".lta", ".dat", ".xml")
BIDS_TYPES = {"EEG", "ECOG", "SEEG", "DBS", "VEOG", "HEOG", "EOG", "ECG", "EMG", "TRIG", "AUDIO", "PD", "EYEGAZE", "PUPIL",
              "MISC", "SYSCLOCK", "ADC", "DAC", "REF", "OTHER"}
COUNT_KEYS = {"ECOG": "ECOGChannelCount", "SEEG": "SEEGChannelCount", "EEG": "EEGChannelCount", "EOG": "EOGChannelCount",
              "VEOG": "EOGChannelCount", "HEOG": "EOGChannelCount", "ECG": "ECGChannelCount", "EMG": "EMGChannelCount",
              "MISC": "MiscChannelCount", "TRIG": "TriggerChannelCount"}
PRIV_FIELDS = ("subject_first_name", "subject_second_name", "subject_third_name", "subject_id", "anonymized_subject_name",
               "unencrypted_text_field", "institution", "channel_comments", "study_comments")
PRIV_OK = {"", "none", "None", "anonymized", "Anonymized", "n/a"}
os.makedirs(CONV, exist_ok=True)


def releases():
    out = {}
    with open(f"{W}/meta/releases.tsv") as f:
        for r in csv.DictReader(f, delimiter="\t"):
            out[int(r["pid"])] = r
    return out


class Hold(Exception):
    pass


def natkey(n):
    return [int(t) if t.isdigit() else t for t in re.split(r"(\d+)", n)]


def scrub_dates(text):
    n = 0
    def iso(m):
        nonlocal n
        if m.group(3) == "01":
            return m.group(0)
        n += 1; return f"{m.group(1)}{m.group(2)}01"
    text = re.sub(r"\b((?:19|20)\d\d)([-/]\d\d[-/])(\d\d)(?![0-9])", iso, text)
    def us(m):
        nonlocal n
        if m.group(2) in ("01", "1"):
            return m.group(0)
        n += 1; return f"{m.group(1)}/01/{m.group(3)}"
    text = re.sub(r"(?<![0-9/.])(\d{1,2})/(\d{1,2})/((?:19|20)\d\d)(?![0-9])", us, text)
    def wd(m):
        nonlocal n
        if m.group(2) in ("01", "1"):
            return m.group(0)
        n += 1; return f"{m.group(1)} 01"
    text = re.sub(r"\b((?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*)\.? +(\d{1,2})(?=,? +(?:\d\d:\d\d|(?:19|20)\d\d))", wd, text)
    def dmy(m):
        nonlocal n
        if m.group(1) in ("01", "1"):
            return m.group(0)
        n += 1; return f"01{m.group(2)}"
    text = re.sub(r"\b(\d{1,2})([- ](?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*[- ](?:19|20)\d\d)\b", dmy, text)
    return text, n


def fetch_complete(pid, ver):
    if os.path.exists(f"{RAW}/{pid}.FETCHED"):
        return True, "FETCHED marker"
    f = f"{RAW}/{pid}/pennsieve_{pid}_v{ver}_fetch.tsv"
    if not os.path.exists(f):
        return False, "fetch not finished (no fetch TSV)"
    rows = list(csv.DictReader(open(f), delimiter="\t"))
    bad = [r for r in rows if not r["status"].startswith("ok")]
    other = [r for r in bad if not (r["path"] == "readme.md" and r["status"].startswith("SIZE_MISMATCH")
                                    and os.path.getsize(f"{RAW}/{pid}/files/readme.md") > 0)]
    if other:
        return False, f"{len(other)} file(s) not fetched, e.g. {other[0]['path']} {other[0]['status']}"
    return True, f"fetch TSV {len(rows)} files ok" + (" (readme.md listing size stale: served Discover asset readme kept)" if bad else "")


def dump_one(args):
    mef, pre = args
    if os.path.exists(pre + ".done") and os.path.exists(pre + ".raw32"):
        return pre, 0, open(pre + ".done").read()
    r = subprocess.run([MEF2DUMP, mef, pre], capture_output=True, text=True)
    if r.returncode == 0:
        open(pre + ".done", "w").write(r.stdout.strip())
    return pre, r.returncode, (r.stdout.strip() + " " + r.stderr[-300:]).strip()


class Mover:
    """rename with a write-ahead log so an interrupted run can be rolled back"""
    def __init__(self, st):
        self.f = open(f"{st}/moves.tsv", "a")

    def mv(self, src, dst):
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        self.f.write(f"{src}\t{dst}\n"); self.f.flush(); os.fsync(self.f.fileno())
        os.rename(src, dst)


def rollback(st):
    mv = f"{st}/moves.tsv"
    if not os.path.exists(mv):
        return 0
    n = 0
    for line in reversed(open(mv).read().splitlines()):
        src, dst = line.split("\t")
        if os.path.exists(dst) and not os.path.exists(src):
            os.makedirs(os.path.dirname(src), exist_ok=True); os.rename(dst, src); n += 1
    return n


def segments(names, dd, fs):
    """per channel: segment list from its block table; must be identical on all channels"""
    ref = None
    for n in names:
        a = np.loadtxt(f"{dd}/{n}.blocks.tsv", skiprows=1, dtype=np.int64, usecols=(1, 4, 5, 6), ndmin=2)
        if not np.all(a[:, 3] == 1):
            raise Hold(f"block CRC failure in channel {n}")
        st_us, cnt, disc = a[:, 0], a[:, 1], a[:, 2]
        samp0 = np.concatenate([[0], np.cumsum(cnt)])
        b = list(np.flatnonzero(disc))
        if not b or b[0] != 0:
            b = [0] + b
        b.append(len(cnt))
        segs = []
        for x, y in zip(b[:-1], b[1:]):
            exp = st_us[x] + (samp0[x + 1:y] - samp0[x]) * 1e6 / fs
            jit = float(np.max(np.abs(st_us[x + 1:y] - exp))) if y - x > 1 else 0.0
            segs.append(dict(s0=int(samp0[x]), s1=int(samp0[y]), t0=int(st_us[x]), n=int(samp0[y] - samp0[x]), jitter_us=jit))
        if ref is None:
            ref = (n, segs, int(samp0[-1]))
        else:
            if len(segs) != len(ref[1]) or any(s["s0"] != r["s0"] or s["s1"] != r["s1"] or abs(s["t0"] - r["t0"]) > 1e6 / fs
                                                for s, r in zip(segs, ref[1])):
                raise Hold(f"segment boundaries of channel {n} differ from {ref[0]} ({len(segs)} vs {len(ref[1])} runs)")
    return ref[1], ref[2]


def bv_name(n):
    return n.replace(",", "\\1")


def hw_filters(h):
    hf = h.get("HardwareFilters")
    if isinstance(hf, dict):
        for v in hf.values():
            if isinstance(v, dict):
                lo = next((v[k] for k in v if k.lower().startswith("min")), None)
                hi = next((v[k] for k in v if k.lower().startswith("max")), None)
                try:
                    return {"HighpassFilter": {"CutoffFrequency": float(lo)}, "LowpassFilter": {"CutoffFrequency": float(hi)}}
                except (TypeError, ValueError):
                    pass
    return "n/a"


def clean_json(d):
    out = {}
    for k, v in d.items():
        if v == "" or v == [] or v is None:
            continue
        out[k] = v
    return out


def read_tsv(p):
    with open(p, encoding="utf-8", errors="replace") as f:
        return list(csv.DictReader(f, delimiter="\t"))


def edf_scrub(p):
    """anonymise the EDF header in place: patient field -> 'X X X X', start date day -> 01, 'Startdate dd-MMM-yyyy' -> 01."""
    with open(p, "r+b") as f:
        h = bytearray(f.read(256))
        nsig = int(h[252:256].decode("ascii", "replace").strip() or 0)
        pat0 = h[8:88].decode("latin-1").strip(); rec0 = h[88:168].decode("latin-1").strip(); date0 = h[168:176].decode("latin-1")
        pat = "X X X X".ljust(80).encode()
        rec = re.sub(r"(Startdate\s+)\d{1,2}(-[A-Za-z]{3}-\d{4})", r"\g<1>01\2", rec0)
        rec, _ = scrub_dates(rec)
        date = "01" + date0[2:] if re.fullmatch(r"\d\d\.\d\d\.\d\d", date0) else date0
        h[8:88] = pat; h[88:168] = rec.ljust(80)[:80].encode("latin-1", "replace"); h[168:176] = date.encode("latin-1")
        f.seek(0); f.write(h)
        edfplus = h[192:197] == b"EDF+C" or h[192:197] == b"EDF+D"
        f.seek(256); labels = [f.read(16).decode("latin-1").strip() for _ in range(nsig)]
    return dict(patient_field_before_len=len(pat0), patient_field_was_anonymous=pat0 in ("", "X X X X", "X"),
                recording_changed=rec != rec0, startdate_day_before=date0[:2], edfplus=edfplus,
                annotation_signal="EDF Annotations" in labels, n_signals=nsig)


def convert(pid):
    REL = releases()
    rel = REL[pid]; ver = int(rel["ver"]); name = rel["name"]; sub = f"sub-{name}"
    st = f"{STAGE}/{pid}"; src = f"{RAW}/{pid}/files"
    if os.path.exists(f"{CONV}/{pid}.CONVERTED"):
        return json.load(open(f"{CONV}/{pid}.json"))
    ok, why = fetch_complete(pid, ver)
    if not ok:
        raise Hold("NOTREADY " + why)
    if os.path.isdir(st):
        n = rollback(st)
        print(f"[{pid}] previous unfinished attempt: {n} file(s) moved back to raw/", flush=True)
        shutil.rmtree(st)
    os.makedirs(st)
    mover = Mover(st)
    log = open(f"{st}/convert_log.txt", "a")
    def say(*a):
        s = f"[{pid} {name}] " + " ".join(map(str, a)); print(s, flush=True); log.write(s + "\n"); log.flush()
    say("fetch gate:", why)
    prim = f"{src}/files/primary/{sub}"
    if not os.path.isdir(prim):
        cands = sorted(glob.glob(f"{src}/files/primary/sub-*/"))
        raise Hold(f"primary/{sub} missing (have {[os.path.basename(c.rstrip('/')) for c in cands]})")
    mefdirs = sorted(glob.glob(f"{prim}/ses-*/ieeg/*_ieeg-mef"))
    if not mefdirs:
        raise Hold("no *_ieeg-mef directory")
    moved_to_bids = set()
    summary = dict(pid=pid, ver=ver, name=name, sub=sub, doi=rel["doi"], recordings=[], privacy={}, notes=[])
    T = f"{st}/{sub}"
    for md in mefdirs:
        stem = os.path.basename(md)[:-len("_ieeg-mef")]
        ses = re.search(r"_(ses-[A-Za-z0-9]+)_", stem).group(1)
        if not stem.startswith(sub + "_"):
            raise Hold(f"MEF directory stem {stem} does not match {sub}")
        mefs = sorted(glob.glob(f"{md}/*.mef"), key=lambda p: natkey(os.path.basename(p)))
        names = [os.path.basename(m)[:-4] for m in mefs]
        dd = f"{DUMP}/{pid}/{stem}"; os.makedirs(dd, exist_ok=True)
        t0 = time.time()
        with cf.ThreadPoolExecutor(PAR) as ex:
            res = list(ex.map(dump_one, [(m, f"{dd}/{n}") for m, n in zip(mefs, names)]))
        bad = [r for r in res if r[1] != 0]
        say(f"{stem}: decoded {len(res)} channels in {time.time() - t0:.0f}s; failures {len(bad)}")
        if bad:
            raise Hold(f"decode failure ({bad[0][1]}: {bad[0][2][:200]}) in {len(bad)} channel(s)" + (" ENCRYPTED" if bad[0][1] == 3 else ""))
        hdrs = {n: json.load(open(f"{dd}/{n}.hdr.json")) for n in names}
        # privacy of the MEF headers (values never printed)
        flagged = collections.Counter()
        for n, h in hdrs.items():
            for k in PRIV_FIELDS:
                if (h.get(k) or "").strip() not in PRIV_OK:
                    flagged[k] += 1
        if flagged:
            raise Hold(f"PRIVACY MEF header fields not empty: {dict(flagged)}")
        rec0s = {h["recording_start_time"] for h in hdrs.values()}
        d0 = [dt.datetime.fromtimestamp(x / 1e6, dt.timezone.utc) for x in rec0s]
        if not all(d.year == 2000 and d.month == 1 for d in d0):
            raise Hold(f"PRIVACY recording start not in the IEEG.org epoch month (years {sorted({d.year for d in d0})})")
        summary["privacy"][stem] = dict(mef_name_id_text_fields="all empty", recording_start_days=sorted({d.day for d in d0}),
                                        recording_start_epoch="IEEG.org de-identification epoch (2000-01)")
        fss = {h["sampling_frequency"] for h in hdrs.values()}
        if len(fss) != 1:
            raise Hold(f"mixed sampling frequencies {sorted(fss)}")
        fs = fss.pop()
        segs, total = segments(names, dd, fs)
        rec0 = min(rec0s)
        conv = [hdrs[n]["voltage_conversion_factor"] for n in names]
        if any(c == 0 for c in conv):
            raise Hold("voltage_conversion_factor 0 in some channel")
        mm = [np.memmap(f"{dd}/{n}.raw32", dtype="<i4", mode="r") for n in names]
        for n, m in zip(names, mm):
            if m.shape[0] != total:
                raise Hold(f"channel {n}: {m.shape[0]} decoded samples, block table says {total}")
        # release sidecars
        ij_p = f"{md[:-len('-mef')]}.json"
        rel_ieeg = json.load(open(ij_p)) if os.path.exists(ij_p) else {}
        ch_p = f"{os.path.dirname(md)}/{stem}_channels.tsv"
        rel_ch = {r["name"]: r for r in read_tsv(ch_p)} if os.path.exists(ch_p) else {}
        types, refs, groups = [], [], []
        missing = []
        for n in names:
            r = rel_ch.get(n)
            if r is None:
                missing.append(n)
                ty = "ECG" if re.match(r"(?i)(EKG|ECG)", n) else "MISC"
                types.append(ty); refs.append("n/a"); groups.append("n/a")
            else:
                ty = (r.get("type") or "MISC").upper()
                types.append(ty if ty in BIDS_TYPES else "MISC"); refs.append(r.get("reference") or "n/a")
                groups.append(r.get("group") or "n/a")
        if missing:
            summary["notes"].append(f"{stem}: {len(missing)} MEF channel(s) not in the release channels.tsv: {missing[:20]}")
        not_in_mef = sorted(set(rel_ch) - set(names), key=natkey)
        if not_in_mef:
            summary["notes"].append(f"{stem}: {len(not_in_mef)} release channels.tsv row(s) without a MEF file: {not_in_mef[:20]}")
        out = f"{T}/{ses}/ieeg"; os.makedirs(out, exist_ok=True)
        w = max(2, len(str(len(segs))))
        scans = []
        zl = segs[0] if segs and segs[0]["n"] <= ZERO_LEAD_MAX and not any(np.any(m[segs[0]["s0"]:segs[0]["s1"]]) for m in mm) else None
        if zl is not None:
            nxt = round((segs[1]["t0"] - zl["t0"]) / 1e6, 3) if len(segs) > 1 else None
            summary.setdefault("zero_lead", []).append(dict(stem=stem, samples=zl["n"], next_run_after_s=nxt, skipped=SKIP_ZERO_LEAD, switch=SKIP_ZERO_LEAD_SRC))
            say(f"{stem}: leading segment = {zl['n']} all-zero sample(s), next segment {nxt}s later" + (" -> not written (kept in sourcedata MEF)" if SKIP_ZERO_LEAD else " -> written as run-01 (SKIP_ZERO_LEAD=0)"))
        for k, sg in enumerate(segs, 1):
            if k == 1 and zl is not None and SKIP_ZERO_LEAD:
                continue
            base = f"{stem}_run-{k:0{w}d}"
            p = f"{out}/{base}"
            nch = len(names)
            with open(p + "_ieeg.eeg", "wb") as o:
                for i in range(sg["s0"], sg["s1"], CHUNK):
                    j = min(i + CHUNK, sg["s1"])
                    blk = np.empty((j - i, nch), dtype="<i4")
                    for c, m in enumerate(mm):
                        blk[:, c] = m[i:j]
                    o.write(blk.tobytes())
            back = np.memmap(p + "_ieeg.eeg", dtype="<i4", mode="r").reshape(-1, nch)
            if back.shape[0] != sg["n"]:
                raise Hold(f"{base}: wrote {back.shape[0]} samples, expected {sg['n']}")
            for i in range(0, sg["n"], CHUNK):
                j = min(i + CHUNK, sg["n"])
                blk = np.asarray(back[i:j])
                for c, m in enumerate(mm):
                    if not np.array_equal(blk[:, c], m[sg["s0"] + i:sg["s0"] + j]):
                        raise Hold(f"ROUNDTRIP mismatch {base} channel {names[c]} at sample {i}")
            del back
            with open(p + "_ieeg.vhdr", "w", encoding="utf-8") as o:
                o.write("Brain Vision Data Exchange Header File Version 1.0\n; Data written by b3w8_convert_pennepi.py from MEF 2.1 (NEMAR conversion; lossless integer counts)\n\n"
                        f"[Common Infos]\nCodepage=UTF-8\nDataFile={base}_ieeg.eeg\nMarkerFile={base}_ieeg.vmrk\nDataFormat=BINARY\n"
                        f"DataOrientation=MULTIPLEXED\nNumberOfChannels={nch}\nSamplingInterval={1e6 / fs:.10g}\n\n"
                        "[Binary Infos]\nBinaryFormat=INT_32\n\n[Channel Infos]\n")
                for i, (n, cv) in enumerate(zip(names, conv)):
                    o.write(f"Ch{i + 1}={bv_name(n)},,{cv:.10g},µV\n")
            with open(p + "_ieeg.vmrk", "w", encoding="utf-8") as o:
                o.write(f"Brain Vision Data Exchange Marker File Version 1.0\n\n[Common Infos]\nCodepage=UTF-8\nDataFile={base}_ieeg.eeg\n\n[Marker Infos]\nMk1=New Segment,,1,1,0\n")
            with open(p + "_channels.tsv", "w", encoding="utf-8") as o:
                o.write("name\ttype\tunits\tlow_cutoff\thigh_cutoff\treference\tgroup\tsampling_frequency\tnotch\tstatus\n")
                for n, ty, rf, gr in zip(names, types, refs, groups):
                    o.write(f"{n}\t{ty}\tµV\tn/a\tn/a\t{rf}\t{gr}\t{fs:g}\tn/a\tn/a\n")
            ij = clean_json({k: v for k, v in rel_ieeg.items() if k not in ("SamplingFrequency", "RecordingDuration", "RecordingType", "HardwareFilters") and not k.endswith("ChannelCount")})
            ij.setdefault("TaskName", re.search(r"_task-([A-Za-z0-9]+)", stem).group(1))
            ij.update({"SamplingFrequency": fs, "RecordingDuration": round(sg["n"] / fs, 6), "RecordingType": "continuous",
                       "HardwareFilters": hw_filters(rel_ieeg), "SoftwareFilters": rel_ieeg.get("SoftwareFilters") or "n/a",
                       "PowerLineFrequency": rel_ieeg.get("PowerLineFrequency") or 60,
                       "iEEGReference": rel_ieeg.get("iEEGReference") or "n/a"})
            cnt = collections.Counter(COUNT_KEYS[t] for t in types if t in COUNT_KEYS)
            for key in sorted(set(COUNT_KEYS.values())):
                ij[key] = cnt.get(key, 0)
            json.dump(ij, open(p + "_ieeg.json", "w"), indent=2)
            scans.append((f"ieeg/{base}_ieeg.vhdr", round((sg["t0"] - rec0) / 1e6, 6), sg["n"]))
            say(f"run {k}/{len(segs)}: {sg['n']} samples ({sg['n'] / fs / 3600:.2f} h) offset {(sg['t0'] - rec0) / 1e6:.0f}s round-trip OK")
        summary["recordings"].append(dict(stem=stem, fs=fs, nch=len(names), runs=len(scans), segments=len(segs), samples=total,
                                          hours=total / fs / 3600, max_jitter_us=max(s["jitter_us"] for s in segs),
                                          gaps_s=[round((segs[i + 1]["t0"] - (segs[i]["t0"] + segs[i]["n"] * 1e6 / fs)) / 1e6, 3) for i in range(len(segs) - 1)][:50],
                                          types=dict(collections.Counter(types)),
                                          conv_factors=dict(collections.Counter(f"{c:.10g}" for c in conv)),
                                          bytes_bv=int(total) * len(names) * 4, roundtrip="every sample equal"))
        with open(f"{T}/{ses}/{sub}_{ses}_scans.tsv", "a") as o:
            if o.tell() == 0:
                o.write("filename\tacq_time\tstart_offset_s\tn_samples\n")
            for f_, off, n in scans:
                o.write(f"{f_}\tn/a\t{off}\t{n}\n")
        json.dump({"acq_time": {"Description": "Not released: the MEF recording start is the IEEG.org de-identification epoch (2000-01), not a calendar date"},
                   "start_offset_s": {"Description": "Start of the run in seconds after the start of the MEF recording (runs are split at the discontinuities flagged in the MEF block headers)" + ("; the leading all-zero placeholder segment of the MEF (run-01, one sample) is not written as a run, it remains in the MEF in sourcedata" if (SKIP_ZERO_LEAD and zl is not None) else ""), "Units": "s"},
                   "n_samples": {"Description": "Samples per channel in the run"}},
                  open(f"{T}/{ses}/{sub}_{ses}_scans.json", "w"), indent=2)
        del mm
        # electrodes + coordsystem (verbatim; enrichment columns appended)
        el_p = f"{os.path.dirname(md)}/{sub}_{ses}_space-MNI152NLin6ASym_electrodes.tsv"
        cs_p = f"{os.path.dirname(md)}/{sub}_{ses}_space-MNI152NLin6ASym_coordsystem.json"
        if os.path.exists(el_p) and os.path.exists(cs_p):
            lines = open(el_p, encoding="utf-8").read().rstrip("\n").split("\n")
            enr = {}
            ep = f"{ENR}/electrodes_draft/{sub}_electrodes.tsv"
            if os.path.exists(ep):
                enr = {r["name"]: r for r in read_tsv(ep)}
            hdr = lines[0].split("\t")
            outl = ["\t".join(hdr + ["region_coarse", "atlas_label_aal3_coarse"])] if enr else [lines[0]]
            for ln in lines[1:]:
                nm = ln.split("\t")[0]
                if enr:
                    e = enr.get(nm, {})
                    ln = ln + "\t" + (e.get("region_coarse") or "n/a") + "\t" + (e.get("atlas_label_aal3_coarse") or "n/a")
                outl.append(ln)
            open(f"{out}/{os.path.basename(el_p)}", "w", encoding="utf-8").write("\n".join(outl) + "\n")
            ejson = {"roi": {"Description": "Anatomical label of the contact from the release (iEEG-recon module 3, FreeSurfer aseg/Desikan-Killiany names)"},
                     "hemisphere": {"Description": "Hemisphere, from the release"}, "dimension": {"Description": "Electrode contact layout, from the release"},
                     "group": {"Description": "Electrode (lead) name, from the release"}, "manufacturer": {"Description": "Electrode manufacturer, from the release"},
                     "type": {"Description": "Contact type, from the release"}}
            if enr:
                ejson["region_coarse"] = {"Description": "Coarse region derived from roi by the NEMAR enrichment lane (report/ieeg-atlas/build/regionmap.py map_label; parahippocampal -> mtl_ctx fix)"}
                ejson["atlas_label_aal3_coarse"] = {"Description": "AAL3 atlas lookup of x/y/z treated as MNI152 (report/ieeg-atlas/build/coord_regions.py), coarse region; derived, not part of the release"}
            json.dump(ejson, open(f"{out}/{os.path.basename(el_p)[:-4]}.json", "w"), indent=2)
            cs = json.load(open(cs_p))
            if "IntendedFor" in cs:
                summary["notes"].append(f"coordsystem IntendedFor '{cs['IntendedFor']}' removed (target is in sourcedata/.../files/derivatives/, not in the BIDS tree)")
                cs.pop("IntendedFor")
            json.dump(cs, open(f"{out}/{os.path.basename(cs_p)}", "w"), indent=2)
            summary["electrodes"] = dict(n=len(lines) - 1, space="MNI152NLin6ASym", enriched=bool(enr))
        elif os.path.exists(el_p):
            summary["notes"].append("electrodes.tsv without coordsystem.json in the release: kept in sourcedata only")
    # defaced anatomical MRI -> BIDS anat
    for f in sorted(glob.glob(f"{prim}/ses-*/anat/*")):
        b = os.path.basename(f)
        nb = re.sub(r"_acq-([A-Za-z0-9]+)_defaced_", r"_acq-\1defaced_", b)
        if not re.fullmatch(rf"{sub}_ses-[A-Za-z0-9]+_acq-[A-Za-z0-9]*defaced_(T1w|T2w)\.(nii\.gz|json)", nb):
            continue
        ses = re.search(r"_(ses-[A-Za-z0-9]+)_", nb).group(1)
        dst = f"{T}/{ses}/anat/{nb}"
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        if nb.endswith(".json"):
            txt, _ = scrub_dates(open(f, encoding="utf-8").read())
            json.dump(clean_json(json.loads(txt)), open(dst, "w"), indent=2)
        else:
            mover.mv(f, dst)
        moved_to_bids.add(f)
    # sessions.tsv
    ses_present = sorted(os.path.basename(d) for d in glob.glob(f"{T}/ses-*"))
    sp = glob.glob(f"{prim}/{sub}_sessions.tsv") + glob.glob(f"{src}/files/primary/{sub}_sessions.tsv")
    rows = {}
    if sp:
        for r in read_tsv(sp[0]):
            sid = r.get("session_id", "").split("/")[0]
            rows.setdefault(sid, r)
    with open(f"{T}/{sub}_sessions.tsv", "w") as o:
        o.write("session_id\tsession_description\tsubject_age_session\n")
        for s in ses_present:
            r = rows.get(s, {})
            age = (r.get("subject_age_session") or "n/a").strip() or "n/a"
            try:
                if float(age) > 89:
                    age = "89+"
            except ValueError:
                pass
            o.write(f"{s}\t{(r.get('session_description') or 'n/a').strip() or 'n/a'}\t{age}\n")
    json.dump({"session_description": {"Description": "From the release sessions.tsv"},
               "subject_age_session": {"Description": "Age at the session, from the release sessions.tsv", "Units": "year"}},
              open(f"{T}/{sub}_sessions.json", "w"), indent=2)
    # participants row + readme crosswalk (kept in the summary: sourcedata content may be dropped locally later)
    pt = f"{src}/files/participants.tsv"
    prow = next((r for r in read_tsv(pt) if r.get("participant_id") == sub), {}) if os.path.exists(pt) else {}
    summary["participant"] = prow
    readme = open(f"{src}/readme.md", encoding="utf-8", errors="replace").read() if os.path.exists(f"{src}/readme.md") else ""
    m = re.search(r"ieeg\.org as ([A-Za-z0-9_\-]+)", readme)
    summary["ieeg_org_id_readme"] = m.group(1) if m else None
    summary["readme"] = readme.strip()
    # sourcedata: everything else
    SD = f"{st}/sourcedata/pennsieve-{pid}-v{ver}"
    scrub, edf = [], []
    for p in sorted(glob.glob(f"{src}/**/*", recursive=True)):
        if not os.path.isfile(p) or p in moved_to_bids:
            continue
        relp = os.path.relpath(p, src); dst = f"{SD}/{relp}"
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        if p.lower().endswith(TEXT_EXT) and os.path.getsize(p) < 64 << 20:
            raw = open(p, "rb").read()
            try:
                txt = raw.decode("utf-8")
            except UnicodeDecodeError:
                txt = None
            if txt is not None:
                txt2, n = scrub_dates(txt)
                open(dst, "w", encoding="utf-8").write(txt2)
                if n:
                    scrub.append((relp, n))
                continue
        mover.mv(p, dst)
        if p.lower().endswith(".edf"):
            edf.append((relp, edf_scrub(dst)))
    for f_ in (f"pennsieve_{pid}_v{ver}_listing.tsv", f"pennsieve_{pid}_v{ver}_fetch.tsv"):
        if os.path.exists(f"{RAW}/{pid}/{f_}"):
            shutil.copy2(f"{RAW}/{pid}/{f_}", f"{SD}/{f_.replace(f'pennsieve_{pid}_v{ver}_', 'pennsieve_')}")
    with open(f"{SD}/date_scrub.tsv", "w") as o:
        o.write("file\tdates_set_to_day_01\n")
        for a, n in scrub:
            o.write(f"{a}\t{n}\n")
    if edf:
        with open(f"{SD}/edf_scrub.tsv", "w") as o:
            o.write("file\t" + "\t".join(edf[0][1]) + "\n")
            for a, d in edf:
                o.write(a + "\t" + "\t".join(str(v) for v in d.values()) + "\n")
    with open(f"{SD}/promoted_to_bids.tsv", "w") as o:
        o.write("release_file\tbids_file\n")
        for f in sorted(moved_to_bids):
            relp = os.path.relpath(f, src)
            sesx = re.search(r"(ses-[A-Za-z0-9]+)", relp).group(1)
            nbx = re.sub(r"_acq-([A-Za-z0-9]+)_defaced_", r"_acq-\1defaced_", os.path.basename(f))
            o.write(f"{relp}\t{sub}/{sesx}/anat/{nbx}\n")
    summary["date_scrub_files"] = len(scrub); summary["date_scrub_total"] = sum(n for _, n in scrub)
    summary["edf"] = [dict(file=a, **d) for a, d in edf]
    summary["anat_promoted"] = len([f for f in moved_to_bids if f.endswith(".nii.gz")])
    summary["bytes_stage"] = sum(os.path.getsize(os.path.join(dp, f)) for dp, _, fs_ in os.walk(st) for f in fs_)
    summary["converted_at"] = dt.datetime.utcnow().isoformat() + "Z"
    json.dump(summary, open(f"{CONV}/{pid}.json", "w"), indent=1, default=str)
    shutil.rmtree(f"{DUMP}/{pid}", ignore_errors=True)
    open(f"{CONV}/{pid}.CONVERTED", "w").write(summary["converted_at"] + "\n")
    if os.path.exists(f"{CONV}/{pid}.HOLD"):
        os.remove(f"{CONV}/{pid}.HOLD")
    say("CONVERTED", json.dumps({k: summary[k] for k in ("recordings", "anat_promoted", "date_scrub_total", "notes")}, default=str)[:3000])
    return summary


def run(pid):
    try:
        s = convert(pid)
        return pid, "CONVERTED", ""
    except Hold as e:
        msg = str(e)
        if not msg.startswith("NOTREADY"):
            open(f"{CONV}/{pid}.HOLD", "w").write(dt.datetime.utcnow().isoformat() + "Z " + msg + "\n")
            st = f"{STAGE}/{pid}"
            if os.path.isdir(st):
                rollback(st); shutil.rmtree(st, ignore_errors=True)
            shutil.rmtree(f"{DUMP}/{pid}", ignore_errors=True)
        return pid, ("NOTREADY" if msg.startswith("NOTREADY") else "HOLD"), msg
    except Exception:
        tb = traceback.format_exc()
        st = f"{STAGE}/{pid}"
        if os.path.isdir(st):
            rollback(st)
        return pid, "ERROR", tb[-1500:]


def main():
    pids = [int(x) for x in sys.argv[1:]]
    print(f"SKIP_ZERO_LEAD={int(SKIP_ZERO_LEAD)} ({SKIP_ZERO_LEAD_SRC})", flush=True)
    n = int(os.environ.get("NSUBJ", "1"))
    out = []
    with cf.ProcessPoolExecutor(n) as ex:
        for pid, status, msg in ex.map(run, pids):
            print(f"RESULT {pid} {status} {msg}", flush=True)
            out.append((pid, status, msg))
    bad = [o for o in out if o[1] == "ERROR"]
    print("SUMMARY", json.dumps(out)[:4000], flush=True)
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
