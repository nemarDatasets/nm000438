#!/usr/bin/env python3
"""jfb1030 final lane (Oct 2026), nm000438 Julien #6 / coordinator decision 9: are sub-PennEPI00021, 00032, 00041, 00042, 00044,
00061 the same patients as OpenNeuro ds004100 participants (signal identity)? Runs INSIDE a Voyager Job, READ-ONLY on NEMAR S3.

Candidates (pre-stated): the ds004100 participant whose iEEG channel-name set is closest (Jaccard) to the PennEPI subject's;
runner-up = negative control.

Phase 1 (locate, byte ranges only): every PennEPI run (BrainVision INT_32 multiplexed, annexed .eeg on NEMAR S3) is read in 10 s
windows every 280 s (ds004100 interictal clips are 300 s, so any clip lying inside a run is hit at least once). Each window is the
template: 4 common channels with the largest SD (no pinned counts), normalised cross-correlation (NCC, same function as nm000450
code/receipts/2026-10-22_units-na-ds004100.py) against every ds004100 EDF of the candidate (and the runner-up's ictal EDFs).
A window is a HIT when the mean NCC peak >= 0.9 AND the median same-label correlation (4-30 Hz) of all common channels over the
window at that lag is >= 0.8 (locate guard added after the first run: a 0.914 template peak in an artefact window of 00041 had
same-label median r 0.007; every window with NCC >= 0.9 is listed in the report with its guard value). Runs are scanned smallest first; a subject stops after hits on 2 distinct clips.
Phase 2 (verdict, sha256-verified): the smallest run with a hit is streamed in full; its sha256 must equal the annex key. From
these verified bytes, for every hit clip in that run: template = first 10 s of the predicted overlap (4 top-SD common channels),
NCC against the clip -> ALIGNED when peak >= 0.9 and overlap >= 10 s (fixall-C rule). Per-label rule over the whole overlap,
4-30 Hz: label L CONFIRMED if r(L, ds L) >= 0.8, ds L is its best match, margin over the 2nd best >= 0.05; CONTRADICTED if its
best match (r >= 0.8) has another label. Identity CONFIRMED for the subject when >= 1 clip is ALIGNED and confirmed labels
outnumber contradicted ones (report gives every number). Contacts accepted = confirmed and not contradicted, minus every lead
(label prefix) with any contradicted contact.
Credentials: NEMAR download-credentials (fallback upload-credentials), same call as nemar-cli, kept in memory only; objects are
read with presigned GET URLs (aws s3 presign, local signing). GET only; never printed; no S3 write.
Usage: nm438_ds004100_identity.py <clone> <vhdr_dir(c-pennepi bids)> <ds_dir1,ds_dir2> <ds_meta_dir> <out.json>
"""
import csv, glob, hashlib, json, math, os, re, subprocess, sys, time, urllib.request
from concurrent.futures import ThreadPoolExecutor
import numpy as np, scipy.signal, scipy.fft, requests, mne

C, VH, DSD, META, OUT = sys.argv[1:6]
DSD = DSD.split(",")
mne.set_log_level("ERROR")
NM = "nm000438"
ALIGN, R_OK, MARGIN, WIN_S, STRIDE_S = 0.9, 0.8, 0.05, 10.0, 280.0
PINNED = 8388000
PAIRS = {"sub-PennEPI00021": ("sub-HUP133", "sub-HUP139"), "sub-PennEPI00032": ("sub-HUP150", "sub-HUP135"),
         "sub-PennEPI00041": ("sub-HUP163", "sub-HUP188"), "sub-PennEPI00042": ("sub-HUP164", "sub-HUP166"),
         "sub-PennEPI00044": ("sub-HUP166", "sub-HUP164"), "sub-PennEPI00061": ("sub-HUP188", "sub-HUP163")}
ONLY = os.environ.get("ONLY_SUBS", "")
if ONLY:
    PAIRS = {k: v for k, v in PAIRS.items() if k in ONLY.split(",")}

cfg = json.load(open(os.path.expanduser("~/.config/nemar/config.json")))
acc = cfg["accounts"][cfg["activeAccount"]]; API = (acc.get("apiUrl") or "https://api.nemar.org").rstrip("/")
VER = json.load(open("/voyager/ceph/groups/sdp190/bpinto/ieeg-nemar-20261005/harness/laneB_nemar/node_modules/nemar-cli/package.json"))["version"]


def find(d, *keys):
    if isinstance(d, dict):
        for k in keys:
            if k in d and d[k]:
                return d[k]
        for v in d.values():
            r = find(v, *keys)
            if r:
                return r
    return None


import threading
_cred = {"t": 0}
_lock = threading.Lock()


def creds():
    with _lock:
        return _creds()


def _creds():
    if time.time() - _cred["t"] < 2400:
        return _cred["env"], _cred["bucket"]
    why = []
    for route in ("download-credentials", "upload-credentials"):
        try:
            req = urllib.request.Request(f"{API}/datasets/{NM}/{route}", data=json.dumps({"duration_seconds": 3600}).encode(), method="POST",
                                         headers={"Authorization": f"Bearer {acc['apiKey']}", "Content-Type": "application/json", "X-CLI-Version": VER})
            with urllib.request.urlopen(req, timeout=60) as r:
                d = json.loads(r.read())
            ak = find(d, "access_key_id", "accessKeyId", "AccessKeyId"); sk = find(d, "secret_access_key", "secretAccessKey", "SecretAccessKey")
            tk = find(d, "session_token", "sessionToken", "SessionToken")
            if ak and sk and tk:
                env = dict(os.environ, AWS_ACCESS_KEY_ID=ak, AWS_SECRET_ACCESS_KEY=sk, AWS_SESSION_TOKEN=tk, AWS_DEFAULT_REGION=find(d, "region") or "us-east-2")
                for k in ("AWS_PROFILE", "AWS_DEFAULT_PROFILE", "AWS_ENDPOINT_URL", "AWS_ENDPOINT_URL_S3"):
                    env.pop(k, None)
                _cred.update(t=time.time(), env=env, bucket=find(d, "bucket") or "nemar")
                print("CREDS_OK route", route, flush=True)
                return env, _cred["bucket"]
            why.append(f"{route}: incomplete")
        except Exception as e:
            why.append(f"{route}: {type(e).__name__} {str(e)[:80]}")
    raise SystemExit(f"CREDS_FAIL {why}")


_url = {}


def url(key):
    if key in _url and time.time() - _url[key][1] < 2400:
        return _url[key][0]
    env, bucket = creds()
    r = subprocess.run(["aws", "s3", "presign", f"s3://{bucket}/{NM}/objects/{key}", "--expires-in", "3000"], env=env, capture_output=True, text=True)
    if r.returncode:
        raise SystemExit(f"PRESIGN_FAIL {key[:40]}")
    _url[key] = (r.stdout.strip(), time.time())
    return _url[key][0]


def get_range(key, a, n):
    for i in range(5):
        try:
            r = requests.get(url(key), headers={"Range": f"bytes={a}-{a + n - 1}"}, timeout=120)
            if r.status_code == 206 and len(r.content) == n:
                return r.content
            err = f"HTTP {r.status_code} len {len(r.content)}"
        except Exception as e:
            err = type(e).__name__
        time.sleep(3 * (i + 1)); _url.pop(key, None)
    raise RuntimeError(f"RANGE_FAIL {key[:40]} {err}")


def canon(n):
    t = re.sub(r"^(EEG|POL)\s+", "", n.strip(), flags=re.I); t = re.sub(r"-ref$", "", t, flags=re.I).replace(" ", "")
    m = re.match(r"^([A-Za-z'_]+?)0*(\d+)$", t)
    return (m.group(1).upper() + str(int(m.group(2)))) if m else t.upper()


def rtsv(p):
    return list(csv.DictReader(open(p, encoding="utf-8-sig"), delimiter="\t"))


def ncc(x, tpl):
    w = len(tpl); x = x - x.mean(); tpl = tpl - tpl.mean()
    num = scipy.signal.fftconvolve(x, tpl[::-1], mode="valid")
    s1 = scipy.signal.fftconvolve(x, np.ones(w), mode="valid"); s2 = scipy.signal.fftconvolve(x ** 2, np.ones(w), mode="valid")
    return num / (np.sqrt(np.maximum(s2 - s1 ** 2 / w, 1e-12)) * max(np.linalg.norm(tpl), 1e-12))


def sha_file(p):
    h = hashlib.sha256(); h.update(open(p, "rb").read()); return h.hexdigest()


def vhdr_info(sub, vh_rel, key):
    p = os.path.join(VH, vh_rel)
    assert os.path.getsize(p) == int(re.search(r"-s(\d+)--", key).group(1)) and sha_file(p) == re.search(r"--([0-9a-f]{64})", key).group(1), f"vhdr sha mismatch {p}"
    names, res, sec, nch, fmt, orient, si = [], [], None, None, None, None, None
    for line in open(p, encoding="utf-8"):
        line = line.strip()
        if line.startswith("["):
            sec = line
        elif line.startswith("NumberOfChannels="):
            nch = int(line.split("=")[1])
        elif line.startswith("BinaryFormat="):
            fmt = line.split("=")[1]
        elif line.startswith("DataOrientation="):
            orient = line.split("=")[1]
        elif line.startswith("SamplingInterval="):
            si = float(line.split("=")[1])
        elif sec == "[Channel Infos]" and re.match(r"Ch\d+=", line):
            f = line.split("=", 1)[1].split(",")
            names.append(f[0]); res.append(float(f[2]) if len(f) > 2 and f[2] else 1.0)
    assert fmt == "INT_32" and orient == "MULTIPLEXED" and nch == len(names), (fmt, orient, nch)
    return dict(names=names, res=np.array(res), nch=nch, fs=1e6 / si)


def load_clips(hup, ictal_only=False):
    out = []
    pats = ["*task-ictal*_ieeg.edf"] if ictal_only else ["*_ieeg.edf"]
    seen = set()
    for d in DSD:
        for pat in pats:
            for e in sorted(glob.glob(f"{d}/{hup}/*/ieeg/{pat}")):
                b = os.path.basename(e)
                if b in seen:
                    continue
                seen.add(b)
                rr = mne.io.read_raw_edf(e, preload=True)
                y = rr.get_data(units="uV").astype(np.float64)
                out.append(dict(hup=hup, edf=b, fs=rr.info["sfreq"], names=[canon(n) for n in rr.ch_names], y=y))
    return out


_cache = {}


def ncc_cached(ci, y, name, tpl):
    """same values as ncc(y, tpl), with the clip-side FFT and local norms cached (phase 1 speed)."""
    w = len(tpl); key = (ci, name, w)
    if key not in _cache:
        yy = y - y.mean(); nfft = scipy.fft.next_fast_len(len(yy) + w)
        s1 = scipy.signal.fftconvolve(yy, np.ones(w), mode="valid"); s2 = scipy.signal.fftconvolve(yy ** 2, np.ones(w), mode="valid")
        _cache[key] = (scipy.fft.rfft(yy, nfft), np.sqrt(np.maximum(s2 - s1 ** 2 / w, 1e-12)), nfft, len(yy))
    Y, den, nfft, L = _cache[key]
    t = tpl - tpl.mean()
    num = scipy.fft.irfft(Y * np.conj(scipy.fft.rfft(t, nfft)), nfft, workers=8)[:L - w + 1]
    return num / (den * max(np.linalg.norm(t), 1e-12))


def window_ncc(xw, xnames, fs, clips):
    """xw: [ch, w] µV of PennEPI window; returns best (peak, clip idx, lag) per clip."""
    res = []
    for ci, cl in enumerate(clips):
        common = [n for n in xnames if n in cl["names"] and xnames.count(n) == 1 and cl["names"].count(n) == 1 and "EKG" not in n and "ECG" not in n]
        if len(common) < 4:
            res.append(None); continue
        xs = xw[[xnames.index(n) for n in common]]
        if round(cl["fs"]) != round(fs):
            g = math.gcd(int(cl["fs"]), int(round(fs))); xs = scipy.signal.resample_poly(xs, int(cl["fs"]) // g, int(round(fs)) // g, axis=1)
        sd = xs.std(1); top = [i for i in np.argsort(sd)[::-1] if sd[i] > 0][:4]
        if len(top) < 4 or xs.shape[1] > cl["y"].shape[1]:
            res.append(None); continue
        cc = np.mean([ncc_cached(ci, cl["y"][cl["names"].index(common[i])], common[i], xs[i]) for i in top], axis=0)
        k = int(np.argmax(cc)); lab = None
        if cc[k] >= ALIGN:  # locate guard: same-label correlation of ALL common channels over the window (4-30 Hz)
            okc = [i for i in range(len(common)) if sd[i] > 0]
            sos = scipy.signal.butter(4, (4, 30), "bandpass", fs=cl["fs"], output="sos")
            a = scipy.signal.sosfiltfilt(sos, xs[okc], axis=1)
            b = scipy.signal.sosfiltfilt(sos, cl["y"][[cl["names"].index(common[i]) for i in okc], k:k + xs.shape[1]], axis=1)
            a = (a - a.mean(1, keepdims=True)) / np.maximum(a.std(1, keepdims=True), 1e-12); b = (b - b.mean(1, keepdims=True)) / np.maximum(b.std(1, keepdims=True), 1e-12)
            lab = float(np.median((a * b).mean(1)))
        res.append((float(cc[k]), k, float(cc.min()), [common[i] for i in top], lab))
    return res


def run_list(sub):
    sc = rtsv(glob.glob(f"{C}/{sub}/*/{sub}_*_scans.tsv")[0])
    runs = []
    for r in sc:
        vh = f"{sub}/ses-postimplant/{r['filename']}"
        ek = open(f"{C}/{vh[:-5]}.eeg").read().strip().split("/")[-1]; vk = open(f"{C}/{vh}").read().strip().split("/")[-1]
        runs.append(dict(vhdr=vh, eeg_key=ek, vhdr_key=vk, size=int(re.search(r"-s(\d+)--", ek).group(1)), n_samples=int(r["n_samples"])))
    return runs


def stream_verify(key, ranges):
    """full GET of the object; sha256 checked; returns the bytes of the requested (a, n) ranges."""
    size = int(re.search(r"-s(\d+)--", key).group(1)); dig = re.search(r"--([0-9a-f]{64})", key).group(1)
    bufs = [bytearray(n) for a, n in ranges]; h = hashlib.sha256(); pos = 0; t0 = time.time()
    with requests.get(url(key), stream=True, timeout=300) as r:
        r.raise_for_status()
        for ch in r.iter_content(1 << 24):
            h.update(ch); L = len(ch)
            for (a, n), b in zip(ranges, bufs):
                lo, hi = max(a, pos), min(a + n, pos + L)
                if lo < hi:
                    b[lo - a:hi - a] = ch[lo - pos:hi - pos]
            pos += L
    ok = pos == size and h.hexdigest() == dig
    return ok, pos, round(time.time() - t0, 1), [bytes(b) for b in bufs]


rep = {"params": dict(align=ALIGN, r=R_OK, margin=MARGIN, win_s=WIN_S, stride_s=STRIDE_S), "subjects": {}}
if os.path.exists(OUT):
    rep = json.load(open(OUT))
for sub, (hup, ctrl) in PAIRS.items():
    if rep["subjects"].get(sub, {}).get("done"):
        continue
    t0 = time.time(); _cache.clear()
    clips = load_clips(hup) + load_clips(ctrl, ictal_only=True)
    print("SUB", sub, hup, "ctrl", ctrl, "clips", [(c["hup"], c["edf"][-38:], c["y"].shape) for c in clips], flush=True)
    runs = sorted(run_list(sub), key=lambda r: r["size"])
    first = [x for x in os.environ.get("FIRST_RUNS", "").split(",") if x]  # optional scan order hint (runs scanned first; same rules)
    runs = [r for r in runs if any(f"_{x}_" in r["vhdr"] for x in first)] + [r for r in runs if not any(f"_{x}_" in r["vhdr"] for x in first)]
    S = dict(candidate=hup, control=ctrl, clips=[(c["hup"], c["edf"]) for c in clips], windows=0, bytes_ranged=0, hits=[], ctrl_max=-1.0,
             cand_max=-1.0, runs_scanned=[])
    hit_clips = set()
    for run in runs:
        vi = vhdr_info(sub, run["vhdr"], run["vhdr_key"]); fs, nch = vi["fs"], vi["nch"]; names = [canon(n) for n in vi["names"]]
        w = int(WIN_S * fs); st = int(STRIDE_S * fs)
        starts = list(range(0, run["n_samples"] - w + 1, st))
        if not starts:
            continue
        assert run["size"] == run["n_samples"] * nch * 4, ("size", run)

        def fetch(s0):
            b = get_range(run["eeg_key"], s0 * nch * 4, w * nch * 4)
            return s0, np.frombuffer(b, "<i4").reshape(w, nch).T

        with ThreadPoolExecutor(16) as ex:
            for s0, cnt in ex.map(fetch, starts):
                S["windows"] += 1; S["bytes_ranged"] += w * nch * 4
                okch = ~(np.abs(cnt) >= PINNED).any(1)
                xw = cnt.astype(np.float64) * vi["res"][:, None]
                xw[~okch] = 0.0
                res = window_ncc(xw, names, fs, clips)
                for ci, rr_ in enumerate(res):
                    if rr_ is None:
                        continue
                    pk = rr_[0]
                    if clips[ci]["hup"] == hup:
                        S["cand_max"] = max(S["cand_max"], pk)
                    else:
                        S["ctrl_max"] = max(S["ctrl_max"], pk)
                    if pk >= ALIGN:
                        S.setdefault("ncc_ge_0p9_windows", []).append(dict(run=run["vhdr"].split("/")[-1], s0=s0, hup=clips[ci]["hup"], edf=clips[ci]["edf"], peak=round(pk, 4), label_median_r=rr_[4]))
                    if pk >= ALIGN and rr_[4] is not None and rr_[4] >= R_OK:
                        S["hits"].append(dict(run=run["vhdr"], eeg_key=run["eeg_key"], size=run["size"], s0=s0, t0_s=round(s0 / fs, 2), clip=ci,
                                              hup=clips[ci]["hup"], edf=clips[ci]["edf"], peak=round(pk, 4), lag=rr_[1], chans=rr_[3]))
                        if clips[ci]["hup"] == hup:
                            hit_clips.add(ci)
        S["runs_scanned"].append(run["vhdr"].split("/")[-1])
        print(f"  {sub} {run['vhdr'][-26:]} {len(starts)} win, cand_max {S['cand_max']:.3f} ctrl_max {S['ctrl_max']:.3f} hits {len(S['hits'])} clips_hit {sorted(hit_clips)} {time.time()-t0:.0f}s", flush=True)
        if len(hit_clips) >= int(os.environ.get("STOP_AT", "2")):
            break
    # phase 2: verified full read of the smallest run with a candidate hit
    ch = [h for h in S["hits"] if h["hup"] == hup]
    if ch:
        vrun = min(ch, key=lambda h: h["size"])["run"]
        run = [r for r in runs if r["vhdr"] == vrun][0]
        vi = vhdr_info(sub, run["vhdr"], run["vhdr_key"]); fs, nch = vi["fs"], vi["nch"]; names = [canon(n) for n in vi["names"]]
        segs = {}
        for h in [h for h in ch if h["run"] == vrun]:
            cl = clips[h["clip"]]
            a = h["s0"] - h["lag"]; n = cl["y"].shape[1]; lo = max(a, 0); hi = min(a + n, run["n_samples"])
            segs.setdefault(h["clip"], (lo, hi, lo - a))
        ranges = [(lo * nch * 4, (hi - lo) * nch * 4) for lo, hi, off in segs.values()]
        ok, nbytes, secs, bufs = stream_verify(run["eeg_key"], ranges)
        S["verified_run"] = dict(run=vrun, key=run["eeg_key"], bytes=nbytes, sha256_ok=ok, seconds=secs)
        print("  VERIFY", sub, vrun.split("/")[-1], "sha256_ok", ok, nbytes, secs, "s", flush=True)
        S["clip_results"] = []
        conf, contra = {}, set()
        if ok:
            for (ci, (lo, hi, off)), b in zip(segs.items(), bufs):
                cl = clips[ci]
                cnt = np.frombuffer(b, "<i4").reshape(hi - lo, nch).T
                okch = ~(np.abs(cnt) >= PINNED).any(1)
                x = cnt.astype(np.float64) * vi["res"][:, None]
                common = [nn for i, nn in enumerate(names) if okch[i] and nn in cl["names"] and names.count(nn) == 1 and cl["names"].count(nn) == 1 and "EKG" not in nn and "ECG" not in nn]
                xs = x[[names.index(nn) for nn in common]]
                w = int(WIN_S * fs)
                sd = xs[:, :w].std(1); top = [i for i in np.argsort(sd)[::-1] if sd[i] > 0][:4]
                yfull = cl["y"]
                cc = np.mean([ncc(yfull[cl["names"].index(common[i])], xs[i, :w]) for i in top], axis=0); k = int(np.argmax(cc))
                n = min(xs.shape[1], yfull.shape[1] - k); ov = n / fs
                aligned = bool(cc[k] >= ALIGN and ov >= 10 and abs(k - off) <= 2)
                yn_idx = [i for i, nn in enumerate(cl["names"]) if "EKG" not in nn and "ECG" not in nn]; yn = [cl["names"][i] for i in yn_idx]
                sos = scipy.signal.butter(4, (4, 30), "bandpass", fs=fs, output="sos")
                A = scipy.signal.sosfiltfilt(sos, xs[:, :n], axis=1); B = scipy.signal.sosfiltfilt(sos, yfull[yn_idx, k:k + n], axis=1)
                za = (A - A.mean(1, keepdims=True)) / np.maximum(A.std(1, keepdims=True), 1e-12)
                zb = (B - B.mean(1, keepdims=True)) / np.maximum(B.std(1, keepdims=True), 1e-12)
                R = za @ zb.T / n
                nconf = ncon = 0; same_r = []
                for i, c in enumerate(common):
                    order = np.argsort(R[i])[::-1]; j1, j2 = order[0], order[1]
                    if c in yn:
                        js = yn.index(c); same_r.append(float(R[i, js]))
                        if aligned and j1 == js and R[i, js] >= R_OK and R[i, js] - R[i, j2] >= MARGIN:
                            conf[c] = conf.get(c, 0) + 1; nconf += 1
                    if aligned and R[i, j1] >= R_OK and yn[j1] != c:
                        contra.add(c); ncon += 1
                cr = dict(edf=cl["edf"], peak=round(float(cc[k]), 4), lag=k, expected_lag=off, overlap_s=round(ov, 1), aligned=aligned,
                          n_common=len(common), n_confirmed=nconf, n_contradicted=ncon, median_same_label_r=round(float(np.median(same_r)), 3) if same_r else None,
                          n_same_label_r_ge_0p8=int(sum(r >= R_OK for r in same_r)), pennepi_run_offset_s=round(lo / fs, 2))
                S["clip_results"].append(cr); print("  CLIP", sub, json.dumps(cr), flush=True)
        lead = lambda c: re.match(r"^(.*?)(\d*)$", c).group(1)
        bad_leads = sorted({lead(c) for c in contra})
        acc_ = sorted(c for c in conf if c not in contra and lead(c) not in bad_leads)
        S.update(confirmed_labels=sorted(conf), contradicted=sorted(contra), bad_leads=bad_leads, accepted=acc_,
                 identity_confirmed=bool(ok and any(c["aligned"] for c in S["clip_results"]) and len(conf) > len(contra)))
    else:
        S.update(identity_confirmed=False, accepted=[], reason="no window reached NCC >= 0.9 against the candidate's clips")
    S["done"] = True; S["seconds"] = round(time.time() - t0)
    rep["subjects"][sub] = S
    json.dump(rep, open(OUT, "w"), indent=1, default=str)
    print("RESULT", sub, hup, "identity_confirmed", S["identity_confirmed"], "accepted", len(S["accepted"]), "cand_max", round(S["cand_max"], 3),
          "ctrl_max", round(S["ctrl_max"], 3), "windows", S["windows"], "GB_ranged", round(S["bytes_ranged"] / 1e9, 2), flush=True)
print("NM438_IDENTITY_DONE")
