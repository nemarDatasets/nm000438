# Annotate stretches held at an extreme int32 count as `artifact` rows in events.tsv

**Claim**: besides the 7,259 `bad` channels (receipt `2026-10-22_constant-extreme-channels`), channels hold one int32
count with |count| >= 8,388,000 on consecutive samples in shorter stretches. Every stretch of at least 1 s is an
`artifact` row in its run's events.tsv: 631,968 rows on 22,713 channels in 894 runs of 61 subjects (5,862.9
channel-hours, 525.2 on channels not `bad`; 3,176 stretches of at least 10 s hold 5,462.6 channel-hours). With every
sample read, the `bad` channels are exactly the channels in a stretch for more than 50% of their run's samples. The
cause is not claimed.

**Source**
- PR nemarDatasets/nm000438#1, data commit `5aa7ab8730b58720d29e0ad52fac1e7a2a415a81` (events.tsv,
  task-clinical_events.json, README, CHANGES); this receipt is the next commit. Data: NEMAR copy of `origin/main`
  `1ea335ff1f75086fe088b2714b1f56022a092580`, all 2,194 runs. The sha256 of each of the 4,388 files read (2,194 `.vhdr`,
  2,194 `.eeg`, 26.81 TB), computed over the same bytes as the scan, equals its SHA256E git-annex key at `1ea335ff`.
- Upstream: the PennEPI MEF 2.1 recordings of the Pennsieve Discover releases, mirrored in `sourcedata/`; the `.eeg`
  int32 values are the decoded MEF samples (README "Conversion").
- Documentation on the values: the documents listed in `2026-10-22_constant-extreme-channels.md` (Natus Quantum 510(k)
  K180181 and user manual, MEF 2.1 specification, the PennEPI releases, the IEEG.org documentation); not re-read for this
  receipt. None states why these values occur; MEF 2.1 defines +(2^23 - 1) = 8388607 as positive infinity.

**Method**
- Reader: numpy on the BrainVision INT_32 counts, read sequentially in 64 MiB blocks (no MNE, no scaling); every sample
  of every run.
- Stretch: maximal run of >= 2 consecutive samples of one channel with the same value v, |v| >= 8,388,000, i.e. the
  samples the 2026-10-22 rule counts as constant at the extreme (equal to a neighbour, |count| >= 8,388,000), here with
  every sample. Per run and channel: number and samples of stretches per value, and a log2 histogram of their lengths
  (all stretches); the stretches of at least 0.1 s are kept with their start and length.
- events.tsv (`write`): one row per stretch of at least 1 s (length >= SamplingFrequency samples), ordered by onset then
  channel order: `onset` = start / SamplingFrequency, `duration` = length / SamplingFrequency (6 decimals), `trial_type`
  `artifact`, `sample` = 0-based start, `channel`, `int32_value` = the held count. Runs without such a stretch get no
  events.tsv. The 1-s minimum is this PR's choice, not taken from a source; 8,388,000 only groups the three held values
  found, as in the 2026-10-22 rule.
- `report`: every run scanned; annex keys; each events.tsv and task-clinical_events.json at the checkout compared with
  the `write` output; `bad` status at the checkout against the share of each channel's samples in a stretch (> 50%).
- Runs: Slurm job arrays 14043660 (28 of 200 tasks, then cancelled) and 14048484 (50 tasks) for `scan` (runs already
  written are skipped; about 35 CPU-hours), 14050618 for `write`, 14056056 for `report` with the clone at the data
  commit. `scan` ran from an earlier revision of this file (sha256
  04787cf8162505b74f9a904c6f110ab705b55afa1e992bc3ce36218542cf185e) whose scan code (constants, `read_vhdr`,
  `scan_run`, `runs`, `scan`) is identical to this one; later edits added `write`, the events and `bad` checks, and
  report lines.

**Result** (`report` output at the data commit, unedited)

checkout 5aa7ab8730b58720d29e0ad52fac1e7a2a415a81, origin/main 1ea335ff1f75086fe088b2714b1f56022a092580

2194 runs (14923.1 h, 6.702e+12 samples x channels), every int32 sample read; sha256 of 4388 of 4388 files read (26.81 TB) equals its git-annex key at origin/main.
All stretches (>= 2 samples): 860156804 on 78188 channels, 6905.4 channel-hours; length histogram (samples, count): 2-3: 790061339, 4-7: 50233766, 8-15: 9026301, 16-31: 2612448, 32-63: 2782408, 64-127: 2238292, 128-255: 1395119, 256-511: 772171, 512-1023: 474448, 1024-2047: 314085, 2048-4095: 198514, 4096-8191: 41678, 8192-16383: 4924, 16384-32767: 185, 32768-65535: 293, 65536-131071: 60, 131072-262143: 162, 262144-524287: 100, 524288-1048575: 73, 1048576-2097151: 8, 2097152-4194303: 71, 4194304-8388607: 25, 8388608-16777215: 56, 16777216-33554431: 77, 33554432-67108863: 109, 67108864-134217727: 92.
Stretch values (share of stretch samples): 8388607 (78.20%), 8388544 (21.77%), 8388480 (0.04%).
With every sample read, 7259 of the 7259 channels `bad` in channels.tsv at the checkout are in a stretch for more than 50% of their run's samples, and 0 other channels are.
events.tsv at the checkout: 894 of 894 expected files equal (631968 artifact rows), 0 other events.tsv; task-clinical_events.json as written by `write`: True.
Stretches >= 1 s: 631968 on 22713 channels in 894 runs of 61 subjects, 5862.9 channel-hours, of which 525.2 on channels not `bad` in channels.tsv at the checkout; 3176 of them >= 10 s (5462.6 channel-hours).

| subject | runs with a stretch >= 1 s | stretches | channel-hours | hours with >= 1 non-bad channel in a stretch |
|---|---|---:|---:|---:|
| sub-PennEPI00006 | 2 of 32 | 73 | 0.84 | 0.26 |
| sub-PennEPI00019 | 7 of 25 | 681 | 0.32 | 0.09 |
| sub-PennEPI00020 | 6 of 17 | 1743 | 1.10 | 0.18 |
| sub-PennEPI00021 | 15 of 31 | 8944 | 5.02 | 0.24 |
| sub-PennEPI00023 | 14 of 21 | 14591 | 136.33 | 0.64 |
| sub-PennEPI00024 | 25 of 30 | 3685 | 763.49 | 2.23 |
| sub-PennEPI00026 | 14 of 15 | 5280 | 148.65 | 2.91 |
| sub-PennEPI00027 | 29 of 40 | 8079 | 6.53 | 5.43 |
| sub-PennEPI00028 | 13 of 20 | 2934 | 3.72 | 1.84 |
| sub-PennEPI00029 | 14 of 22 | 2781 | 1.70 | 1.26 |
| sub-PennEPI00030 | 28 of 32 | 10428 | 6.23 | 3.68 |
| sub-PennEPI00031 | 32 of 38 | 6421 | 7.47 | 3.68 |
| sub-PennEPI00032 | 8 of 10 | 827 | 0.67 | 0.33 |
| sub-PennEPI00033 | 16 of 22 | 3027 | 9.83 | 0.74 |
| sub-PennEPI00034 | 8 of 13 | 1720 | 0.85 | 0.25 |
| sub-PennEPI00035 | 18 of 19 | 5679 | 6.53 | 3.33 |
| sub-PennEPI00036 | 11 of 14 | 20469 | 20.49 | 2.93 |
| sub-PennEPI00037 | 10 of 12 | 21889 | 15.22 | 13.10 |
| sub-PennEPI00038 | 29 of 35 | 4041 | 585.08 | 2.03 |
| sub-PennEPI00039 | 19 of 23 | 3940 | 1859.76 | 2.15 |
| sub-PennEPI00040 | 23 of 29 | 16199 | 9.32 | 1.97 |
| sub-PennEPI00041 | 21 of 26 | 7920 | 4.92 | 4.50 |
| sub-PennEPI00042 | 13 of 18 | 1366 | 1.35 | 0.74 |
| sub-PennEPI00043 | 31 of 41 | 5426 | 4.22 | 3.70 |
| sub-PennEPI00044 | 14 of 15 | 16869 | 13.14 | 10.62 |
| sub-PennEPI00049 | 15 of 24 | 1013 | 1.71 | 1.38 |
| sub-PennEPI00051 | 3 of 6 | 520 | 0.49 | 0.27 |
| sub-PennEPI00052 | 25 of 25 | 46864 | 31.85 | 25.44 |
| sub-PennEPI00061 | 7 of 11 | 2521 | 2.52 | 0.73 |
| sub-PennEPI00082 | 88 of 959 | 42693 | 222.89 | 20.38 |
| sub-PennEPI00083 | 11 of 13 | 13739 | 8.76 | 7.69 |
| sub-PennEPI00086 | 8 of 9 | 4571 | 2.71 | 2.16 |
| sub-PennEPI00087 | 13 of 13 | 5255 | 3.13 | 1.81 |
| sub-PennEPI00088 | 8 of 9 | 7685 | 4.74 | 4.56 |
| sub-PennEPI00090 | 9 of 10 | 4542 | 3.48 | 1.82 |
| sub-PennEPI00091 | 8 of 9 | 2833 | 2.52 | 1.55 |
| sub-PennEPI00093 | 7 of 8 | 994 | 0.93 | 0.35 |
| sub-PennEPI00095 | 13 of 13 | 9582 | 5.84 | 5.56 |
| sub-PennEPI00096 | 10 of 11 | 897 | 189.48 | 5.89 |
| sub-PennEPI00098 | 7 of 7 | 3675 | 13.34 | 1.94 |
| sub-PennEPI00099 | 9 of 9 | 31985 | 28.98 | 5.50 |
| sub-PennEPI00102 | 9 of 10 | 5385 | 4.83 | 1.61 |
| sub-PennEPI00103 | 4 of 8 | 493 | 0.32 | 0.09 |
| sub-PennEPI00105 | 14 of 15 | 7085 | 3.69 | 3.24 |
| sub-PennEPI00106 | 10 of 11 | 31205 | 18.45 | 16.85 |
| sub-PennEPI00107 | 9 of 11 | 7298 | 4.77 | 3.96 |
| sub-PennEPI00108 | 19 of 23 | 12478 | 8.78 | 8.20 |
| sub-PennEPI00110 | 10 of 10 | 20044 | 11.92 | 8.75 |
| sub-PennEPI00113 | 8 of 8 | 21296 | 12.58 | 10.63 |
| sub-PennEPI00125 | 8 of 9 | 14557 | 9.78 | 7.98 |
| sub-PennEPI00127 | 12 of 12 | 25938 | 53.87 | 15.45 |
| sub-PennEPI00128 | 8 of 8 | 361 | 0.26 | 0.25 |
| sub-PennEPI00129 | 24 of 25 | 20581 | 15.55 | 10.55 |
| sub-PennEPI00130 | 8 of 9 | 3451 | 2.89 | 2.29 |
| sub-PennEPI00131 | 8 of 12 | 2924 | 1.87 | 1.20 |
| sub-PennEPI00134 | 24 of 24 | 28831 | 20.91 | 5.77 |
| sub-PennEPI00135 | 13 of 16 | 11931 | 8.34 | 2.25 |
| sub-PennEPI00136 | 8 of 8 | 3495 | 11.44 | 4.24 |
| sub-PennEPI00137 | 5 of 5 | 2513 | 1.62 | 1.37 |
| sub-PennEPI00138 | 29 of 29 | 57334 | 1534.64 | 26.72 |
| sub-PennEPI00212 | 3 of 11 | 387 | 0.29 | 0.11 |

<details><summary>Per run (894 runs)</summary>

| run | duration (s) | channels | channels with a stretch | of which bad | stretches | on non-bad channels | channel-seconds | s with >= 1 channel in a stretch | s with >= 1 non-bad channel in a stretch |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| sub-PennEPI00006_ses-postimplant_task-clinical_run-02 | 15.9 | 102 | 71 | 71 | 71 | 0 | 1126.1 | 15.9 | 0.0 |
| sub-PennEPI00006_ses-postimplant_task-clinical_run-03 | 51266.1 | 102 | 2 | 0 | 2 | 2 | 1898.2 | 949.1 | 949.1 |
| sub-PennEPI00019_ses-postimplant_task-clinical_run-04 | 7792.5 | 128 | 1 | 0 | 1 | 1 | 1.1 | 1.1 | 1.1 |
| sub-PennEPI00019_ses-postimplant_task-clinical_run-05 | 6092.3 | 128 | 128 | 0 | 585 | 585 | 976.1 | 156.8 | 156.8 |
| sub-PennEPI00019_ses-postimplant_task-clinical_run-06 | 34625.2 | 128 | 1 | 0 | 4 | 4 | 6.1 | 6.1 | 6.1 |
| sub-PennEPI00019_ses-postimplant_task-clinical_run-09 | 61666.5 | 128 | 1 | 0 | 37 | 37 | 66.7 | 66.7 | 66.7 |
| sub-PennEPI00019_ses-postimplant_task-clinical_run-10 | 24701.3 | 128 | 1 | 0 | 12 | 12 | 24.9 | 24.9 | 24.9 |
| sub-PennEPI00019_ses-postimplant_task-clinical_run-11 | 83838.9 | 128 | 1 | 0 | 4 | 4 | 11.0 | 11.0 | 11.0 |
| sub-PennEPI00019_ses-postimplant_task-clinical_run-26 | 34091.1 | 128 | 30 | 0 | 38 | 38 | 67.3 | 41.3 | 41.3 |
| sub-PennEPI00020_ses-postimplant_task-clinical_run-04 | 9865.0 | 64 | 64 | 0 | 1571 | 1571 | 3439.0 | 434.0 | 434.0 |
| sub-PennEPI00020_ses-postimplant_task-clinical_run-05 | 7715.5 | 64 | 2 | 0 | 6 | 6 | 20.9 | 20.9 | 20.9 |
| sub-PennEPI00020_ses-postimplant_task-clinical_run-07 | 25475.5 | 64 | 1 | 0 | 1 | 1 | 1.4 | 1.4 | 1.4 |
| sub-PennEPI00020_ses-postimplant_task-clinical_run-08 | 84539.3 | 64 | 64 | 0 | 134 | 134 | 337.6 | 25.2 | 25.2 |
| sub-PennEPI00020_ses-postimplant_task-clinical_run-09 | 70154.4 | 64 | 2 | 0 | 6 | 6 | 26.4 | 23.4 | 23.4 |
| sub-PennEPI00020_ses-postimplant_task-clinical_run-15 | 7216.6 | 64 | 4 | 0 | 25 | 25 | 141.3 | 136.0 | 136.0 |
| sub-PennEPI00021_ses-postimplant_task-clinical_run-02 | 76200.7 | 80 | 74 | 0 | 277 | 277 | 490.4 | 136.9 | 136.9 |
| sub-PennEPI00021_ses-postimplant_task-clinical_run-03 | 5720.8 | 80 | 1 | 0 | 8 | 8 | 13.2 | 13.2 | 13.2 |
| sub-PennEPI00021_ses-postimplant_task-clinical_run-05 | 51112.4 | 80 | 3 | 0 | 20 | 20 | 36.4 | 36.4 | 36.4 |
| sub-PennEPI00021_ses-postimplant_task-clinical_run-09 | 38850.8 | 80 | 80 | 0 | 291 | 291 | 1251.1 | 69.9 | 69.9 |
| sub-PennEPI00021_ses-postimplant_task-clinical_run-10 | 15121.4 | 80 | 3 | 0 | 16 | 16 | 36.0 | 35.5 | 35.5 |
| sub-PennEPI00021_ses-postimplant_task-clinical_run-11 | 27452.5 | 80 | 1 | 0 | 3 | 3 | 3.9 | 3.9 | 3.9 |
| sub-PennEPI00021_ses-postimplant_task-clinical_run-13 | 78517.2 | 80 | 80 | 0 | 7824 | 7824 | 14972.5 | 247.5 | 247.5 |
| sub-PennEPI00021_ses-postimplant_task-clinical_run-14 | 32442.6 | 80 | 28 | 0 | 44 | 44 | 125.0 | 18.6 | 18.6 |
| sub-PennEPI00021_ses-postimplant_task-clinical_run-15 | 21472.0 | 80 | 1 | 0 | 6 | 6 | 12.6 | 12.6 | 12.6 |
| sub-PennEPI00021_ses-postimplant_task-clinical_run-22 | 13862.2 | 80 | 2 | 0 | 5 | 5 | 7.2 | 7.2 | 7.2 |
| sub-PennEPI00021_ses-postimplant_task-clinical_run-23 | 56092.2 | 80 | 1 | 0 | 18 | 18 | 38.5 | 38.5 | 38.5 |
| sub-PennEPI00021_ses-postimplant_task-clinical_run-24 | 84192.3 | 80 | 80 | 0 | 175 | 175 | 540.4 | 136.4 | 136.4 |
| sub-PennEPI00021_ses-postimplant_task-clinical_run-26 | 20933.9 | 80 | 23 | 0 | 23 | 23 | 84.6 | 5.2 | 5.2 |
| sub-PennEPI00021_ses-postimplant_task-clinical_run-28 | 2862.0 | 80 | 2 | 0 | 3 | 3 | 18.8 | 10.0 | 10.0 |
| sub-PennEPI00021_ses-postimplant_task-clinical_run-29 | 22896.5 | 80 | 72 | 0 | 231 | 231 | 426.2 | 106.7 | 106.7 |
| sub-PennEPI00023_ses-postimplant_task-clinical_run-02 | 83.8 | 105 | 25 | 25 | 25 | 0 | 2093.8 | 83.8 | 0.0 |
| sub-PennEPI00023_ses-postimplant_task-clinical_run-03 | 12646.7 | 105 | 105 | 0 | 3069 | 3069 | 19981.8 | 696.6 | 696.6 |
| sub-PennEPI00023_ses-postimplant_task-clinical_run-04 | 9812.0 | 105 | 105 | 0 | 9548 | 9548 | 15598.8 | 163.3 | 163.3 |
| sub-PennEPI00023_ses-postimplant_task-clinical_run-07 | 86378.0 | 105 | 105 | 0 | 404 | 404 | 1458.6 | 26.1 | 26.1 |
| sub-PennEPI00023_ses-postimplant_task-clinical_run-09 | 86070.0 | 105 | 2 | 0 | 5 | 5 | 8.6 | 8.6 | 8.6 |
| sub-PennEPI00023_ses-postimplant_task-clinical_run-10 | 86371.5 | 105 | 105 | 0 | 106 | 106 | 185.4 | 6.9 | 6.9 |
| sub-PennEPI00023_ses-postimplant_task-clinical_run-12 | 84586.3 | 105 | 2 | 0 | 22 | 22 | 40.6 | 40.6 | 40.6 |
| sub-PennEPI00023_ses-postimplant_task-clinical_run-13 | 51745.1 | 105 | 2 | 0 | 14 | 14 | 24.4 | 24.4 | 24.4 |
| sub-PennEPI00023_ses-postimplant_task-clinical_run-15 | 43703.9 | 105 | 43 | 0 | 59 | 59 | 117.4 | 10.9 | 10.9 |
| sub-PennEPI00023_ses-postimplant_task-clinical_run-18 | 40789.9 | 105 | 1 | 0 | 912 | 912 | 1238.7 | 1238.7 | 1238.7 |
| sub-PennEPI00023_ses-postimplant_task-clinical_run-19 | 7803.0 | 105 | 2 | 0 | 31 | 31 | 44.1 | 44.1 | 44.1 |
| sub-PennEPI00023_ses-postimplant_task-clinical_run-20 | 78559.1 | 105 | 9 | 5 | 354 | 4 | 304921.4 | 61445.0 | 30.6 |
| sub-PennEPI00023_ses-postimplant_task-clinical_run-21 | 25912.8 | 105 | 23 | 5 | 37 | 32 | 129607.7 | 25912.8 | 27.9 |
| sub-PennEPI00023_ses-postimplant_task-clinical_run-22 | 3094.1 | 105 | 5 | 5 | 5 | 0 | 15470.5 | 3094.1 | 0.0 |
| sub-PennEPI00024_ses-postimplant_task-clinical_run-02 | 46.5 | 122 | 24 | 24 | 24 | 0 | 1116.6 | 46.5 | 0.0 |
| sub-PennEPI00024_ses-postimplant_task-clinical_run-03 | 34905.6 | 122 | 122 | 0 | 466 | 466 | 17390.9 | 908.4 | 908.4 |
| sub-PennEPI00024_ses-postimplant_task-clinical_run-08 | 2024.2 | 122 | 115 | 0 | 116 | 116 | 139.7 | 4.2 | 4.2 |
| sub-PennEPI00024_ses-postimplant_task-clinical_run-10 | 29169.4 | 122 | 122 | 0 | 485 | 485 | 3263.4 | 2095.8 | 2095.8 |
| sub-PennEPI00024_ses-postimplant_task-clinical_run-11 | 51531.3 | 122 | 1 | 1 | 1 | 0 | 51531.3 | 51531.3 | 0.0 |
| sub-PennEPI00024_ses-postimplant_task-clinical_run-12 | 992.6 | 122 | 1 | 1 | 1 | 0 | 992.6 | 992.6 | 0.0 |
| sub-PennEPI00024_ses-postimplant_task-clinical_run-13 | 18634.0 | 122 | 122 | 1 | 127 | 126 | 19104.7 | 18634.0 | 15.1 |
| sub-PennEPI00024_ses-postimplant_task-clinical_run-14 | 17182.3 | 122 | 1 | 1 | 1 | 0 | 17182.3 | 17182.3 | 0.0 |
| sub-PennEPI00024_ses-postimplant_task-clinical_run-15 | 50545.4 | 122 | 1 | 1 | 1 | 0 | 50545.4 | 50545.4 | 0.0 |
| sub-PennEPI00024_ses-postimplant_task-clinical_run-16 | 40236.0 | 122 | 13 | 1 | 38 | 37 | 40305.3 | 40236.0 | 45.4 |
| sub-PennEPI00024_ses-postimplant_task-clinical_run-17 | 7942.8 | 122 | 1 | 1 | 1 | 0 | 7942.8 | 7942.8 | 0.0 |
| sub-PennEPI00024_ses-postimplant_task-clinical_run-18 | 558.0 | 122 | 7 | 1 | 7 | 6 | 570.4 | 558.0 | 3.4 |
| sub-PennEPI00024_ses-postimplant_task-clinical_run-19 | 37187.8 | 122 | 1 | 1 | 1 | 0 | 37187.8 | 37187.8 | 0.0 |
| sub-PennEPI00024_ses-postimplant_task-clinical_run-20 | 22958.3 | 122 | 22 | 1 | 48 | 47 | 47273.8 | 22958.3 | 3139.7 |
| sub-PennEPI00024_ses-postimplant_task-clinical_run-21 | 10116.6 | 122 | 10 | 9 | 13 | 4 | 91053.6 | 10116.6 | 4.5 |
| sub-PennEPI00024_ses-postimplant_task-clinical_run-22 | 8125.7 | 122 | 9 | 9 | 9 | 0 | 73131.2 | 8125.7 | 0.0 |
| sub-PennEPI00024_ses-postimplant_task-clinical_run-23 | 10021.3 | 122 | 9 | 9 | 9 | 0 | 90191.8 | 10021.3 | 0.0 |
| sub-PennEPI00024_ses-postimplant_task-clinical_run-24 | 32924.7 | 122 | 9 | 9 | 9 | 0 | 296321.9 | 32924.7 | 0.0 |
| sub-PennEPI00024_ses-postimplant_task-clinical_run-25 | 22045.3 | 122 | 10 | 9 | 12 | 3 | 198413.2 | 22045.3 | 5.4 |
| sub-PennEPI00024_ses-postimplant_task-clinical_run-26 | 3.1 | 122 | 9 | 9 | 9 | 0 | 28.1 | 3.1 | 0.0 |
| sub-PennEPI00024_ses-postimplant_task-clinical_run-27 | 54892.4 | 122 | 16 | 9 | 29 | 20 | 494077.0 | 54892.4 | 36.5 |
| sub-PennEPI00024_ses-postimplant_task-clinical_run-28 | 7563.2 | 122 | 10 | 9 | 13 | 4 | 68077.1 | 7563.2 | 8.6 |
| sub-PennEPI00024_ses-postimplant_task-clinical_run-29 | 32245.1 | 122 | 76 | 9 | 107 | 98 | 290471.8 | 32245.1 | 75.5 |
| sub-PennEPI00024_ses-postimplant_task-clinical_run-30 | 53979.2 | 122 | 12 | 9 | 28 | 19 | 485847.2 | 53979.2 | 34.6 |
| sub-PennEPI00024_ses-postimplant_task-clinical_run-31 | 40294.4 | 122 | 83 | 9 | 2130 | 2121 | 366401.9 | 40294.4 | 1663.3 |
| sub-PennEPI00026_ses-postimplant_task-clinical_run-02 | 56.5 | 117 | 8 | 8 | 8 | 0 | 451.8 | 56.5 | 0.0 |
| sub-PennEPI00026_ses-postimplant_task-clinical_run-03 | 7113.8 | 117 | 117 | 1 | 516 | 509 | 9072.4 | 4446.4 | 704.2 |
| sub-PennEPI00026_ses-postimplant_task-clinical_run-04 | 55843.6 | 117 | 4 | 1 | 161 | 160 | 56230.5 | 55843.6 | 387.0 |
| sub-PennEPI00026_ses-postimplant_task-clinical_run-05 | 86365.2 | 117 | 3 | 1 | 72 | 71 | 86505.2 | 86365.2 | 140.0 |
| sub-PennEPI00026_ses-postimplant_task-clinical_run-06 | 31949.9 | 117 | 1 | 1 | 1 | 0 | 31949.9 | 31949.9 | 0.0 |
| sub-PennEPI00026_ses-postimplant_task-clinical_run-08 | 29382.9 | 117 | 1 | 1 | 1 | 0 | 29382.9 | 29382.9 | 0.0 |
| sub-PennEPI00026_ses-postimplant_task-clinical_run-09 | 22708.0 | 117 | 1 | 1 | 1 | 0 | 22708.0 | 22708.0 | 0.0 |
| sub-PennEPI00026_ses-postimplant_task-clinical_run-10 | 70491.8 | 117 | 3 | 1 | 9 | 8 | 70510.7 | 70491.8 | 18.9 |
| sub-PennEPI00026_ses-postimplant_task-clinical_run-11 | 15880.7 | 117 | 1 | 1 | 1 | 0 | 15880.7 | 15880.7 | 0.0 |
| sub-PennEPI00026_ses-postimplant_task-clinical_run-12 | 74934.2 | 117 | 4 | 1 | 124 | 123 | 75332.0 | 74934.2 | 397.9 |
| sub-PennEPI00026_ses-postimplant_task-clinical_run-13 | 144.8 | 117 | 1 | 1 | 1 | 0 | 144.8 | 144.8 | 0.0 |
| sub-PennEPI00026_ses-postimplant_task-clinical_run-14 | 9723.7 | 117 | 1 | 1 | 1 | 0 | 9723.7 | 9723.7 | 0.0 |
| sub-PennEPI00026_ses-postimplant_task-clinical_run-15 | 86379.7 | 117 | 5 | 1 | 1068 | 1067 | 89008.4 | 86379.7 | 2604.0 |
| sub-PennEPI00026_ses-postimplant_task-clinical_run-16 | 30741.8 | 117 | 114 | 1 | 3316 | 3315 | 38229.3 | 30741.8 | 6239.4 |
| sub-PennEPI00027_ses-postimplant_task-clinical_run-02 | 70145.1 | 116 | 100 | 0 | 190 | 190 | 441.4 | 178.8 | 178.8 |
| sub-PennEPI00027_ses-postimplant_task-clinical_run-03 | 28088.4 | 116 | 12 | 0 | 38 | 38 | 80.2 | 74.3 | 74.3 |
| sub-PennEPI00027_ses-postimplant_task-clinical_run-05 | 48656.9 | 116 | 2 | 0 | 3 | 3 | 7.0 | 6.8 | 6.8 |
| sub-PennEPI00027_ses-postimplant_task-clinical_run-09 | 35685.3 | 116 | 1 | 0 | 6 | 6 | 20.1 | 20.1 | 20.1 |
| sub-PennEPI00027_ses-postimplant_task-clinical_run-10 | 5703.6 | 116 | 1 | 0 | 15 | 15 | 60.9 | 60.9 | 60.9 |
| sub-PennEPI00027_ses-postimplant_task-clinical_run-11 | 44918.1 | 116 | 1 | 0 | 46 | 46 | 164.1 | 164.1 | 164.1 |
| sub-PennEPI00027_ses-postimplant_task-clinical_run-12 | 33133.5 | 116 | 1 | 0 | 4 | 4 | 19.2 | 19.2 | 19.2 |
| sub-PennEPI00027_ses-postimplant_task-clinical_run-14 | 22519.8 | 116 | 2 | 0 | 3 | 3 | 5.5 | 5.5 | 5.5 |
| sub-PennEPI00027_ses-postimplant_task-clinical_run-15 | 41862.4 | 116 | 2 | 0 | 395 | 395 | 936.7 | 886.9 | 886.9 |
| sub-PennEPI00027_ses-postimplant_task-clinical_run-16 | 27196.0 | 116 | 2 | 0 | 378 | 378 | 1333.1 | 1313.7 | 1313.7 |
| sub-PennEPI00027_ses-postimplant_task-clinical_run-17 | 17286.9 | 116 | 2 | 0 | 135 | 135 | 379.9 | 357.4 | 357.4 |
| sub-PennEPI00027_ses-postimplant_task-clinical_run-18 | 14162.6 | 116 | 2 | 0 | 340 | 340 | 942.7 | 890.8 | 890.8 |
| sub-PennEPI00027_ses-postimplant_task-clinical_run-20 | 62969.6 | 116 | 2 | 0 | 1778 | 1778 | 5255.5 | 5190.0 | 5190.0 |
| sub-PennEPI00027_ses-postimplant_task-clinical_run-21 | 9185.3 | 116 | 2 | 0 | 16 | 16 | 53.4 | 53.4 | 53.4 |
| sub-PennEPI00027_ses-postimplant_task-clinical_run-22 | 85821.6 | 116 | 3 | 0 | 331 | 331 | 1057.2 | 1034.9 | 1034.9 |
| sub-PennEPI00027_ses-postimplant_task-clinical_run-23 | 26060.4 | 116 | 2 | 0 | 207 | 207 | 699.9 | 687.9 | 687.9 |
| sub-PennEPI00027_ses-postimplant_task-clinical_run-25 | 60286.9 | 116 | 2 | 0 | 332 | 332 | 1017.3 | 993.1 | 993.1 |
| sub-PennEPI00027_ses-postimplant_task-clinical_run-26 | 35585.3 | 116 | 2 | 0 | 140 | 140 | 426.2 | 421.9 | 421.9 |
| sub-PennEPI00027_ses-postimplant_task-clinical_run-27 | 14306.9 | 116 | 2 | 0 | 231 | 231 | 681.8 | 658.0 | 658.0 |
| sub-PennEPI00027_ses-postimplant_task-clinical_run-28 | 36458.6 | 116 | 2 | 0 | 146 | 146 | 384.7 | 374.6 | 374.6 |
| sub-PennEPI00027_ses-postimplant_task-clinical_run-29 | 14835.3 | 116 | 2 | 0 | 136 | 136 | 374.5 | 347.0 | 347.0 |
| sub-PennEPI00027_ses-postimplant_task-clinical_run-31 | 8567.2 | 116 | 2 | 0 | 45 | 45 | 105.4 | 102.2 | 102.2 |
| sub-PennEPI00027_ses-postimplant_task-clinical_run-33 | 24310.7 | 116 | 2 | 0 | 650 | 650 | 1781.8 | 1717.0 | 1717.0 |
| sub-PennEPI00027_ses-postimplant_task-clinical_run-35 | 1408.6 | 116 | 1 | 0 | 35 | 35 | 114.0 | 114.0 | 114.0 |
| sub-PennEPI00027_ses-postimplant_task-clinical_run-36 | 36963.5 | 116 | 2 | 0 | 117 | 117 | 328.2 | 320.3 | 320.3 |
| sub-PennEPI00027_ses-postimplant_task-clinical_run-37 | 86366.4 | 116 | 2 | 0 | 295 | 295 | 812.2 | 811.1 | 811.1 |
| sub-PennEPI00027_ses-postimplant_task-clinical_run-38 | 86363.6 | 116 | 6 | 0 | 419 | 419 | 972.1 | 936.4 | 936.4 |
| sub-PennEPI00027_ses-postimplant_task-clinical_run-39 | 10687.0 | 116 | 49 | 0 | 493 | 493 | 2316.4 | 1607.0 | 1607.0 |
| sub-PennEPI00027_ses-postimplant_task-clinical_run-41 | 1879.8 | 116 | 100 | 0 | 1155 | 1155 | 2734.3 | 197.0 | 197.0 |
| sub-PennEPI00028_ses-postimplant_task-clinical_run-02 | 35.2 | 124 | 26 | 26 | 26 | 0 | 915.0 | 35.2 | 0.0 |
| sub-PennEPI00028_ses-postimplant_task-clinical_run-03 | 44.7 | 124 | 26 | 26 | 26 | 0 | 1162.1 | 44.7 | 0.0 |
| sub-PennEPI00028_ses-postimplant_task-clinical_run-04 | 48944.4 | 124 | 124 | 0 | 378 | 378 | 5106.4 | 1587.3 | 1587.3 |
| sub-PennEPI00028_ses-postimplant_task-clinical_run-05 | 86376.6 | 124 | 1 | 0 | 1 | 1 | 2.9 | 2.9 | 2.9 |
| sub-PennEPI00028_ses-postimplant_task-clinical_run-11 | 67174.0 | 124 | 2 | 0 | 57 | 57 | 121.5 | 121.5 | 121.5 |
| sub-PennEPI00028_ses-postimplant_task-clinical_run-12 | 86372.5 | 124 | 1 | 0 | 79 | 79 | 218.5 | 218.5 | 218.5 |
| sub-PennEPI00028_ses-postimplant_task-clinical_run-13 | 86074.2 | 124 | 2 | 0 | 342 | 342 | 947.5 | 914.7 | 914.7 |
| sub-PennEPI00028_ses-postimplant_task-clinical_run-14 | 86375.8 | 124 | 3 | 0 | 728 | 728 | 1821.9 | 1776.3 | 1776.3 |
| sub-PennEPI00028_ses-postimplant_task-clinical_run-15 | 58573.7 | 124 | 3 | 0 | 88 | 88 | 162.7 | 157.8 | 157.8 |
| sub-PennEPI00028_ses-postimplant_task-clinical_run-16 | 27639.5 | 124 | 1 | 0 | 14 | 14 | 26.8 | 26.8 | 26.8 |
| sub-PennEPI00028_ses-postimplant_task-clinical_run-17 | 71106.1 | 124 | 2 | 0 | 396 | 396 | 990.8 | 977.7 | 977.7 |
| sub-PennEPI00028_ses-postimplant_task-clinical_run-20 | 86368.0 | 124 | 104 | 0 | 269 | 269 | 610.9 | 81.7 | 81.7 |
| sub-PennEPI00028_ses-postimplant_task-clinical_run-21 | 16230.1 | 124 | 121 | 0 | 530 | 530 | 1307.0 | 754.5 | 754.5 |
| sub-PennEPI00029_ses-postimplant_task-clinical_run-02 | 13521.5 | 122 | 122 | 0 | 666 | 666 | 1195.2 | 234.0 | 234.0 |
| sub-PennEPI00029_ses-postimplant_task-clinical_run-03 | 49768.2 | 122 | 1 | 0 | 21 | 21 | 98.0 | 98.0 | 98.0 |
| sub-PennEPI00029_ses-postimplant_task-clinical_run-04 | 43262.3 | 122 | 2 | 0 | 23 | 23 | 90.1 | 90.1 | 90.1 |
| sub-PennEPI00029_ses-postimplant_task-clinical_run-05 | 32931.4 | 122 | 9 | 0 | 75 | 75 | 167.8 | 150.2 | 150.2 |
| sub-PennEPI00029_ses-postimplant_task-clinical_run-06 | 10170.5 | 122 | 4 | 0 | 5 | 5 | 10.1 | 7.9 | 7.9 |
| sub-PennEPI00029_ses-postimplant_task-clinical_run-08 | 12221.6 | 122 | 7 | 0 | 30 | 30 | 111.0 | 100.1 | 100.1 |
| sub-PennEPI00029_ses-postimplant_task-clinical_run-09 | 31493.2 | 122 | 6 | 0 | 22 | 22 | 72.5 | 66.5 | 66.5 |
| sub-PennEPI00029_ses-postimplant_task-clinical_run-14 | 86368.7 | 122 | 7 | 0 | 20 | 20 | 31.6 | 25.5 | 25.5 |
| sub-PennEPI00029_ses-postimplant_task-clinical_run-16 | 18363.6 | 122 | 1 | 0 | 36 | 36 | 104.9 | 104.9 | 104.9 |
| sub-PennEPI00029_ses-postimplant_task-clinical_run-17 | 67491.7 | 122 | 4 | 0 | 499 | 499 | 1247.5 | 1226.5 | 1226.5 |
| sub-PennEPI00029_ses-postimplant_task-clinical_run-18 | 3562.0 | 122 | 6 | 0 | 104 | 104 | 196.7 | 191.4 | 191.4 |
| sub-PennEPI00029_ses-postimplant_task-clinical_run-19 | 45785.7 | 122 | 13 | 0 | 711 | 711 | 1784.2 | 1690.7 | 1690.7 |
| sub-PennEPI00029_ses-postimplant_task-clinical_run-20 | 12877.0 | 122 | 97 | 0 | 566 | 566 | 1017.7 | 540.9 | 540.9 |
| sub-PennEPI00029_ses-postimplant_task-clinical_run-23 | 8293.2 | 122 | 1 | 0 | 3 | 3 | 3.9 | 3.9 | 3.9 |
| sub-PennEPI00030_ses-postimplant_task-clinical_run-02 | 60057.7 | 116 | 116 | 0 | 5510 | 5510 | 10632.1 | 1973.4 | 1973.4 |
| sub-PennEPI00030_ses-postimplant_task-clinical_run-03 | 86368.0 | 116 | 2 | 0 | 1210 | 1210 | 3017.7 | 2963.9 | 2963.9 |
| sub-PennEPI00030_ses-postimplant_task-clinical_run-04 | 86343.7 | 116 | 3 | 0 | 1274 | 1274 | 3128.6 | 3061.8 | 3061.8 |
| sub-PennEPI00030_ses-postimplant_task-clinical_run-06 | 57498.7 | 116 | 4 | 0 | 364 | 364 | 885.0 | 871.7 | 871.7 |
| sub-PennEPI00030_ses-postimplant_task-clinical_run-07 | 28370.2 | 116 | 3 | 0 | 182 | 182 | 442.4 | 441.2 | 441.2 |
| sub-PennEPI00030_ses-postimplant_task-clinical_run-08 | 4525.1 | 116 | 1 | 0 | 8 | 8 | 24.6 | 24.6 | 24.6 |
| sub-PennEPI00030_ses-postimplant_task-clinical_run-09 | 17169.2 | 116 | 5 | 0 | 106 | 106 | 238.4 | 234.2 | 234.2 |
| sub-PennEPI00030_ses-postimplant_task-clinical_run-10 | 29169.6 | 116 | 3 | 0 | 14 | 14 | 34.5 | 34.5 | 34.5 |
| sub-PennEPI00030_ses-postimplant_task-clinical_run-11 | 56406.9 | 116 | 3 | 0 | 87 | 87 | 210.8 | 210.8 | 210.8 |
| sub-PennEPI00030_ses-postimplant_task-clinical_run-14 | 44654.7 | 116 | 2 | 0 | 121 | 121 | 316.8 | 313.7 | 313.7 |
| sub-PennEPI00030_ses-postimplant_task-clinical_run-15 | 28929.4 | 116 | 3 | 0 | 46 | 46 | 129.3 | 129.3 | 129.3 |
| sub-PennEPI00030_ses-postimplant_task-clinical_run-16 | 42944.9 | 116 | 6 | 0 | 6 | 6 | 17.8 | 6.4 | 6.4 |
| sub-PennEPI00030_ses-postimplant_task-clinical_run-17 | 14474.3 | 116 | 1 | 0 | 2 | 2 | 5.2 | 5.2 | 5.2 |
| sub-PennEPI00030_ses-postimplant_task-clinical_run-18 | 12519.2 | 116 | 1 | 0 | 30 | 30 | 100.9 | 100.9 | 100.9 |
| sub-PennEPI00030_ses-postimplant_task-clinical_run-19 | 15742.4 | 116 | 2 | 0 | 15 | 15 | 39.0 | 39.0 | 39.0 |
| sub-PennEPI00030_ses-postimplant_task-clinical_run-20 | 17708.6 | 116 | 2 | 0 | 8 | 8 | 19.5 | 19.5 | 19.5 |
| sub-PennEPI00030_ses-postimplant_task-clinical_run-22 | 23735.8 | 116 | 2 | 0 | 183 | 183 | 391.7 | 390.1 | 390.1 |
| sub-PennEPI00030_ses-postimplant_task-clinical_run-23 | 15653.1 | 116 | 2 | 0 | 69 | 69 | 142.7 | 142.7 | 142.7 |
| sub-PennEPI00030_ses-postimplant_task-clinical_run-24 | 120.3 | 116 | 1 | 0 | 1 | 1 | 2.4 | 2.4 | 2.4 |
| sub-PennEPI00030_ses-postimplant_task-clinical_run-25 | 383.7 | 116 | 1 | 0 | 1 | 1 | 3.3 | 3.3 | 3.3 |
| sub-PennEPI00030_ses-postimplant_task-clinical_run-26 | 796.5 | 116 | 3 | 0 | 19 | 19 | 44.0 | 42.1 | 42.1 |
| sub-PennEPI00030_ses-postimplant_task-clinical_run-27 | 68.8 | 116 | 1 | 0 | 1 | 1 | 2.0 | 2.0 | 2.0 |
| sub-PennEPI00030_ses-postimplant_task-clinical_run-28 | 99238.0 | 116 | 4 | 0 | 249 | 249 | 637.6 | 625.0 | 625.0 |
| sub-PennEPI00030_ses-postimplant_task-clinical_run-29 | 75436.7 | 116 | 2 | 0 | 262 | 262 | 564.9 | 563.2 | 563.2 |
| sub-PennEPI00030_ses-postimplant_task-clinical_run-30 | 40672.7 | 116 | 2 | 0 | 241 | 241 | 481.4 | 481.4 | 481.4 |
| sub-PennEPI00030_ses-postimplant_task-clinical_run-31 | 128.4 | 116 | 1 | 0 | 2 | 2 | 5.9 | 5.9 | 5.9 |
| sub-PennEPI00030_ses-postimplant_task-clinical_run-32 | 39851.9 | 116 | 2 | 0 | 176 | 176 | 378.6 | 377.3 | 377.3 |
| sub-PennEPI00030_ses-postimplant_task-clinical_run-33 | 19686.8 | 116 | 100 | 0 | 241 | 241 | 541.8 | 165.0 | 165.0 |
| sub-PennEPI00031_ses-postimplant_task-clinical_run-02 | 53.8 | 128 | 4 | 4 | 4 | 0 | 215.4 | 53.8 | 0.0 |
| sub-PennEPI00031_ses-postimplant_task-clinical_run-03 | 3207.6 | 128 | 4 | 0 | 4 | 4 | 1713.7 | 428.4 | 428.4 |
| sub-PennEPI00031_ses-postimplant_task-clinical_run-04 | 5653.7 | 128 | 126 | 0 | 490 | 490 | 996.9 | 210.3 | 210.3 |
| sub-PennEPI00031_ses-postimplant_task-clinical_run-05 | 51528.3 | 128 | 128 | 0 | 1301 | 1301 | 14007.0 | 2786.5 | 2786.5 |
| sub-PennEPI00031_ses-postimplant_task-clinical_run-06 | 86377.9 | 128 | 3 | 0 | 488 | 488 | 1318.7 | 1311.4 | 1311.4 |
| sub-PennEPI00031_ses-postimplant_task-clinical_run-07 | 86370.9 | 128 | 2 | 0 | 582 | 582 | 1487.3 | 1474.7 | 1474.7 |
| sub-PennEPI00031_ses-postimplant_task-clinical_run-08 | 85993.4 | 128 | 2 | 0 | 851 | 851 | 1903.9 | 1903.9 | 1903.9 |
| sub-PennEPI00031_ses-postimplant_task-clinical_run-09 | 24412.4 | 128 | 1 | 0 | 229 | 229 | 492.4 | 492.4 | 492.4 |
| sub-PennEPI00031_ses-postimplant_task-clinical_run-11 | 5693.0 | 128 | 1 | 0 | 61 | 61 | 110.8 | 110.8 | 110.8 |
| sub-PennEPI00031_ses-postimplant_task-clinical_run-13 | 25727.9 | 128 | 2 | 0 | 231 | 231 | 459.1 | 459.1 | 459.1 |
| sub-PennEPI00031_ses-postimplant_task-clinical_run-15 | 30286.0 | 128 | 1 | 0 | 124 | 124 | 310.6 | 310.6 | 310.6 |
| sub-PennEPI00031_ses-postimplant_task-clinical_run-16 | 61787.9 | 128 | 13 | 0 | 391 | 391 | 874.6 | 842.1 | 842.1 |
| sub-PennEPI00031_ses-postimplant_task-clinical_run-17 | 14771.0 | 128 | 1 | 0 | 90 | 90 | 212.6 | 212.6 | 212.6 |
| sub-PennEPI00031_ses-postimplant_task-clinical_run-18 | 9476.1 | 128 | 1 | 0 | 17 | 17 | 40.2 | 40.2 | 40.2 |
| sub-PennEPI00031_ses-postimplant_task-clinical_run-19 | 23379.4 | 128 | 6 | 0 | 33 | 33 | 99.2 | 81.8 | 81.8 |
| sub-PennEPI00031_ses-postimplant_task-clinical_run-20 | 62839.2 | 128 | 2 | 0 | 30 | 30 | 37.9 | 37.9 | 37.9 |
| sub-PennEPI00031_ses-postimplant_task-clinical_run-21 | 66410.9 | 128 | 4 | 0 | 242 | 242 | 442.9 | 439.9 | 439.9 |
| sub-PennEPI00031_ses-postimplant_task-clinical_run-23 | 19133.3 | 128 | 2 | 0 | 11 | 11 | 12.9 | 12.9 | 12.9 |
| sub-PennEPI00031_ses-postimplant_task-clinical_run-24 | 8110.4 | 128 | 2 | 0 | 23 | 23 | 29.0 | 29.0 | 29.0 |
| sub-PennEPI00031_ses-postimplant_task-clinical_run-25 | 78242.2 | 128 | 2 | 0 | 213 | 213 | 346.1 | 346.1 | 346.1 |
| sub-PennEPI00031_ses-postimplant_task-clinical_run-26 | 14768.9 | 128 | 2 | 0 | 83 | 83 | 123.9 | 122.5 | 122.5 |
| sub-PennEPI00031_ses-postimplant_task-clinical_run-27 | 8424.1 | 128 | 2 | 0 | 87 | 87 | 135.6 | 133.3 | 133.3 |
| sub-PennEPI00031_ses-postimplant_task-clinical_run-28 | 13912.9 | 128 | 2 | 0 | 59 | 59 | 94.4 | 92.9 | 92.9 |
| sub-PennEPI00031_ses-postimplant_task-clinical_run-29 | 72076.7 | 128 | 8 | 0 | 225 | 225 | 387.1 | 374.5 | 374.5 |
| sub-PennEPI00031_ses-postimplant_task-clinical_run-30 | 8063.7 | 128 | 1 | 0 | 12 | 12 | 17.5 | 17.5 | 17.5 |
| sub-PennEPI00031_ses-postimplant_task-clinical_run-32 | 50038.2 | 128 | 7 | 0 | 224 | 224 | 392.3 | 381.7 | 381.7 |
| sub-PennEPI00031_ses-postimplant_task-clinical_run-33 | 28185.6 | 128 | 2 | 0 | 20 | 20 | 27.4 | 27.4 | 27.4 |
| sub-PennEPI00031_ses-postimplant_task-clinical_run-34 | 86362.8 | 128 | 4 | 0 | 120 | 120 | 276.8 | 273.8 | 273.8 |
| sub-PennEPI00031_ses-postimplant_task-clinical_run-35 | 20285.7 | 128 | 2 | 0 | 7 | 7 | 13.5 | 13.5 | 13.5 |
| sub-PennEPI00031_ses-postimplant_task-clinical_run-36 | 65679.1 | 128 | 2 | 0 | 42 | 42 | 82.4 | 82.4 | 82.4 |
| sub-PennEPI00031_ses-postimplant_task-clinical_run-37 | 86370.8 | 128 | 6 | 0 | 119 | 119 | 209.9 | 202.7 | 202.7 |
| sub-PennEPI00031_ses-postimplant_task-clinical_run-38 | 27532.1 | 128 | 2 | 0 | 8 | 8 | 11.3 | 11.3 | 11.3 |
| sub-PennEPI00032_ses-postimplant_task-clinical_run-02 | 11497.8 | 96 | 96 | 0 | 522 | 522 | 1501.0 | 286.2 | 286.2 |
| sub-PennEPI00032_ses-postimplant_task-clinical_run-04 | 75138.8 | 96 | 1 | 0 | 71 | 71 | 212.3 | 212.3 | 212.3 |
| sub-PennEPI00032_ses-postimplant_task-clinical_run-05 | 11216.6 | 96 | 1 | 0 | 33 | 33 | 115.9 | 115.9 | 115.9 |
| sub-PennEPI00032_ses-postimplant_task-clinical_run-06 | 61739.1 | 96 | 2 | 0 | 35 | 35 | 80.1 | 80.1 | 80.1 |
| sub-PennEPI00032_ses-postimplant_task-clinical_run-07 | 24598.1 | 96 | 1 | 0 | 9 | 9 | 42.5 | 42.5 | 42.5 |
| sub-PennEPI00032_ses-postimplant_task-clinical_run-08 | 24029.0 | 96 | 1 | 0 | 4 | 4 | 21.4 | 21.4 | 21.4 |
| sub-PennEPI00032_ses-postimplant_task-clinical_run-09 | 62327.4 | 96 | 2 | 0 | 49 | 49 | 159.1 | 159.1 | 159.1 |
| sub-PennEPI00032_ses-postimplant_task-clinical_run-10 | 85104.4 | 96 | 1 | 0 | 104 | 104 | 286.2 | 286.2 | 286.2 |
| sub-PennEPI00033_ses-postimplant_task-clinical_run-02 | 3783.4 | 180 | 143 | 0 | 275 | 275 | 23585.6 | 975.2 | 975.2 |
| sub-PennEPI00033_ses-postimplant_task-clinical_run-03 | 732.5 | 180 | 180 | 0 | 273 | 273 | 5065.1 | 106.7 | 106.7 |
| sub-PennEPI00033_ses-postimplant_task-clinical_run-04 | 3341.9 | 180 | 66 | 0 | 151 | 151 | 488.3 | 392.6 | 392.6 |
| sub-PennEPI00033_ses-postimplant_task-clinical_run-05 | 32181.5 | 180 | 24 | 0 | 57 | 57 | 163.4 | 135.5 | 135.5 |
| sub-PennEPI00033_ses-postimplant_task-clinical_run-06 | 8576.1 | 180 | 1 | 0 | 8 | 8 | 18.5 | 18.5 | 18.5 |
| sub-PennEPI00033_ses-postimplant_task-clinical_run-07 | 6296.8 | 180 | 1 | 0 | 13 | 13 | 44.2 | 44.2 | 44.2 |
| sub-PennEPI00033_ses-postimplant_task-clinical_run-08 | 49498.2 | 180 | 1 | 0 | 32 | 32 | 85.4 | 85.4 | 85.4 |
| sub-PennEPI00033_ses-postimplant_task-clinical_run-10 | 46354.9 | 180 | 3 | 0 | 16 | 16 | 56.4 | 54.9 | 54.9 |
| sub-PennEPI00033_ses-postimplant_task-clinical_run-11 | 39591.2 | 180 | 3 | 0 | 65 | 65 | 200.3 | 200.3 | 200.3 |
| sub-PennEPI00033_ses-postimplant_task-clinical_run-12 | 55658.5 | 180 | 2 | 0 | 17 | 17 | 53.4 | 51.8 | 51.8 |
| sub-PennEPI00033_ses-postimplant_task-clinical_run-14 | 86364.8 | 180 | 180 | 0 | 1660 | 1660 | 4393.3 | 256.4 | 256.4 |
| sub-PennEPI00033_ses-postimplant_task-clinical_run-15 | 86179.2 | 180 | 4 | 0 | 55 | 55 | 153.8 | 144.7 | 144.7 |
| sub-PennEPI00033_ses-postimplant_task-clinical_run-17 | 85786.4 | 180 | 13 | 0 | 14 | 14 | 62.8 | 25.7 | 25.7 |
| sub-PennEPI00033_ses-postimplant_task-clinical_run-21 | 43903.5 | 180 | 2 | 0 | 8 | 8 | 14.2 | 14.2 | 14.2 |
| sub-PennEPI00033_ses-postimplant_task-clinical_run-22 | 9495.8 | 180 | 2 | 0 | 18 | 18 | 35.9 | 35.9 | 35.9 |
| sub-PennEPI00033_ses-postimplant_task-clinical_run-23 | 3863.7 | 180 | 158 | 0 | 365 | 365 | 954.4 | 135.2 | 135.2 |
| sub-PennEPI00034_ses-postimplant_task-clinical_run-02 | 2821.7 | 188 | 43 | 0 | 49 | 49 | 83.7 | 42.6 | 42.6 |
| sub-PennEPI00034_ses-postimplant_task-clinical_run-03 | 301.1 | 188 | 182 | 0 | 763 | 763 | 1086.3 | 37.2 | 37.2 |
| sub-PennEPI00034_ses-postimplant_task-clinical_run-06 | 9421.4 | 188 | 42 | 0 | 170 | 170 | 424.9 | 321.0 | 321.0 |
| sub-PennEPI00034_ses-postimplant_task-clinical_run-07 | 52294.6 | 188 | 25 | 0 | 56 | 56 | 161.3 | 156.6 | 156.6 |
| sub-PennEPI00034_ses-postimplant_task-clinical_run-09 | 26791.1 | 188 | 4 | 0 | 6 | 6 | 12.5 | 12.5 | 12.5 |
| sub-PennEPI00034_ses-postimplant_task-clinical_run-11 | 44691.8 | 188 | 7 | 0 | 20 | 20 | 60.5 | 51.1 | 51.1 |
| sub-PennEPI00034_ses-postimplant_task-clinical_run-12 | 86365.4 | 188 | 3 | 0 | 63 | 63 | 238.1 | 237.1 | 237.1 |
| sub-PennEPI00034_ses-postimplant_task-clinical_run-14 | 10919.8 | 188 | 154 | 0 | 593 | 593 | 978.1 | 56.4 | 56.4 |
| sub-PennEPI00035_ses-postimplant_task-clinical_run-02 | 49.6 | 200 | 9 | 9 | 9 | 0 | 446.0 | 49.6 | 0.0 |
| sub-PennEPI00035_ses-postimplant_task-clinical_run-03 | 422.8 | 200 | 9 | 9 | 9 | 0 | 3805.4 | 422.8 | 0.0 |
| sub-PennEPI00035_ses-postimplant_task-clinical_run-04 | 5072.0 | 200 | 200 | 0 | 824 | 824 | 6423.8 | 847.2 | 847.2 |
| sub-PennEPI00035_ses-postimplant_task-clinical_run-05 | 80.3 | 200 | 130 | 0 | 132 | 132 | 827.0 | 19.1 | 19.1 |
| sub-PennEPI00035_ses-postimplant_task-clinical_run-06 | 54790.7 | 200 | 33 | 0 | 142 | 142 | 476.0 | 473.1 | 473.1 |
| sub-PennEPI00035_ses-postimplant_task-clinical_run-07 | 86361.9 | 200 | 4 | 0 | 387 | 387 | 1236.2 | 1166.3 | 1166.3 |
| sub-PennEPI00035_ses-postimplant_task-clinical_run-08 | 26575.1 | 200 | 4 | 0 | 206 | 206 | 562.3 | 530.1 | 530.1 |
| sub-PennEPI00035_ses-postimplant_task-clinical_run-09 | 140.2 | 200 | 1 | 0 | 1 | 1 | 5.1 | 5.1 | 5.1 |
| sub-PennEPI00035_ses-postimplant_task-clinical_run-10 | 57603.9 | 200 | 7 | 0 | 399 | 399 | 1084.4 | 1055.3 | 1055.3 |
| sub-PennEPI00035_ses-postimplant_task-clinical_run-11 | 86359.0 | 200 | 6 | 0 | 723 | 723 | 1794.0 | 1708.4 | 1708.4 |
| sub-PennEPI00035_ses-postimplant_task-clinical_run-12 | 86366.5 | 200 | 10 | 0 | 1482 | 1482 | 3612.0 | 3436.4 | 3436.4 |
| sub-PennEPI00035_ses-postimplant_task-clinical_run-13 | 62196.5 | 200 | 8 | 0 | 560 | 560 | 1451.9 | 1376.6 | 1376.6 |
| sub-PennEPI00035_ses-postimplant_task-clinical_run-14 | 23764.6 | 200 | 2 | 0 | 73 | 73 | 172.5 | 169.6 | 169.6 |
| sub-PennEPI00035_ses-postimplant_task-clinical_run-15 | 65.7 | 200 | 1 | 0 | 1 | 1 | 3.2 | 3.2 | 3.2 |
| sub-PennEPI00035_ses-postimplant_task-clinical_run-16 | 3018.5 | 200 | 1 | 0 | 10 | 10 | 26.5 | 26.5 | 26.5 |
| sub-PennEPI00035_ses-postimplant_task-clinical_run-17 | 83063.6 | 200 | 5 | 0 | 350 | 350 | 863.6 | 862.0 | 862.0 |
| sub-PennEPI00035_ses-postimplant_task-clinical_run-18 | 21280.0 | 200 | 129 | 0 | 246 | 246 | 534.3 | 308.0 | 308.0 |
| sub-PennEPI00035_ses-postimplant_task-clinical_run-20 | 20473.9 | 200 | 72 | 0 | 125 | 125 | 189.3 | 4.2 | 4.2 |
| sub-PennEPI00036_ses-postimplant_task-clinical_run-02 | 64213.3 | 172 | 172 | 0 | 18080 | 18080 | 67633.9 | 5122.7 | 5122.7 |
| sub-PennEPI00036_ses-postimplant_task-clinical_run-03 | 86360.2 | 172 | 4 | 0 | 792 | 792 | 2142.9 | 2139.9 | 2139.9 |
| sub-PennEPI00036_ses-postimplant_task-clinical_run-04 | 86358.1 | 172 | 8 | 0 | 515 | 515 | 1240.8 | 1233.4 | 1233.4 |
| sub-PennEPI00036_ses-postimplant_task-clinical_run-05 | 34935.7 | 172 | 6 | 0 | 116 | 116 | 215.3 | 212.5 | 212.5 |
| sub-PennEPI00036_ses-postimplant_task-clinical_run-06 | 50663.1 | 172 | 11 | 0 | 159 | 159 | 446.4 | 395.1 | 395.1 |
| sub-PennEPI00036_ses-postimplant_task-clinical_run-07 | 25155.1 | 172 | 3 | 0 | 53 | 53 | 153.7 | 153.7 | 153.7 |
| sub-PennEPI00036_ses-postimplant_task-clinical_run-10 | 12528.4 | 172 | 1 | 0 | 14 | 14 | 63.6 | 63.6 | 63.6 |
| sub-PennEPI00036_ses-postimplant_task-clinical_run-11 | 86362.3 | 172 | 3 | 0 | 233 | 233 | 641.7 | 641.7 | 641.7 |
| sub-PennEPI00036_ses-postimplant_task-clinical_run-12 | 86021.7 | 172 | 1 | 0 | 6 | 6 | 17.6 | 17.6 | 17.6 |
| sub-PennEPI00036_ses-postimplant_task-clinical_run-13 | 86362.9 | 172 | 3 | 0 | 8 | 8 | 17.6 | 17.6 | 17.6 |
| sub-PennEPI00036_ses-postimplant_task-clinical_run-15 | 11294.5 | 172 | 140 | 0 | 493 | 493 | 1199.5 | 547.2 | 547.2 |
| sub-PennEPI00037_ses-postimplant_task-clinical_run-04 | 67504.3 | 232 | 229 | 0 | 3869 | 3869 | 8954.1 | 5362.9 | 5362.9 |
| sub-PennEPI00037_ses-postimplant_task-clinical_run-05 | 85467.1 | 232 | 12 | 0 | 5118 | 5118 | 14104.6 | 12721.0 | 12721.0 |
| sub-PennEPI00037_ses-postimplant_task-clinical_run-06 | 86313.7 | 232 | 11 | 0 | 1995 | 1995 | 5864.8 | 5340.7 | 5340.7 |
| sub-PennEPI00037_ses-postimplant_task-clinical_run-07 | 97426.2 | 232 | 14 | 0 | 2659 | 2659 | 6853.1 | 6212.7 | 6212.7 |
| sub-PennEPI00037_ses-postimplant_task-clinical_run-08 | 77964.4 | 232 | 17 | 0 | 2511 | 2511 | 5893.7 | 5413.4 | 5413.4 |
| sub-PennEPI00037_ses-postimplant_task-clinical_run-09 | 8976.0 | 232 | 6 | 0 | 364 | 364 | 754.6 | 742.1 | 742.1 |
| sub-PennEPI00037_ses-postimplant_task-clinical_run-10 | 77285.3 | 232 | 11 | 0 | 2219 | 2219 | 4944.9 | 4497.8 | 4497.8 |
| sub-PennEPI00037_ses-postimplant_task-clinical_run-11 | 49564.4 | 232 | 14 | 0 | 1842 | 1842 | 4468.6 | 4097.8 | 4097.8 |
| sub-PennEPI00037_ses-postimplant_task-clinical_run-12 | 36374.0 | 232 | 7 | 0 | 890 | 890 | 1903.4 | 1792.0 | 1792.0 |
| sub-PennEPI00037_ses-postimplant_task-clinical_run-13 | 20333.7 | 232 | 4 | 0 | 422 | 422 | 1039.0 | 977.9 | 977.9 |
| sub-PennEPI00038_ses-postimplant_task-clinical_run-04 | 54515.6 | 118 | 116 | 0 | 591 | 591 | 1008.3 | 421.5 | 421.5 |
| sub-PennEPI00038_ses-postimplant_task-clinical_run-05 | 14896.4 | 118 | 2 | 0 | 56 | 56 | 134.0 | 134.0 | 134.0 |
| sub-PennEPI00038_ses-postimplant_task-clinical_run-06 | 13403.9 | 118 | 1 | 0 | 58 | 58 | 119.9 | 119.9 | 119.9 |
| sub-PennEPI00038_ses-postimplant_task-clinical_run-07 | 72431.7 | 118 | 1 | 0 | 123 | 123 | 268.4 | 268.4 | 268.4 |
| sub-PennEPI00038_ses-postimplant_task-clinical_run-08 | 86371.4 | 118 | 3 | 0 | 53 | 53 | 92.6 | 92.6 | 92.6 |
| sub-PennEPI00038_ses-postimplant_task-clinical_run-09 | 66861.0 | 118 | 3 | 0 | 10 | 10 | 17.5 | 17.5 | 17.5 |
| sub-PennEPI00038_ses-postimplant_task-clinical_run-10 | 19237.1 | 118 | 1 | 0 | 4 | 4 | 6.3 | 6.3 | 6.3 |
| sub-PennEPI00038_ses-postimplant_task-clinical_run-11 | 55160.2 | 118 | 1 | 0 | 5 | 5 | 6.0 | 6.0 | 6.0 |
| sub-PennEPI00038_ses-postimplant_task-clinical_run-12 | 31209.9 | 118 | 1 | 0 | 13 | 13 | 16.1 | 16.1 | 16.1 |
| sub-PennEPI00038_ses-postimplant_task-clinical_run-13 | 79137.8 | 118 | 7 | 0 | 561 | 561 | 1058.0 | 1052.6 | 1052.6 |
| sub-PennEPI00038_ses-postimplant_task-clinical_run-15 | 1405.9 | 118 | 2 | 0 | 6 | 6 | 12.6 | 10.7 | 10.7 |
| sub-PennEPI00038_ses-postimplant_task-clinical_run-16 | 580.9 | 118 | 1 | 0 | 3 | 3 | 7.8 | 7.8 | 7.8 |
| sub-PennEPI00038_ses-postimplant_task-clinical_run-18 | 3277.4 | 118 | 2 | 0 | 5 | 5 | 10.9 | 9.5 | 9.5 |
| sub-PennEPI00038_ses-postimplant_task-clinical_run-21 | 86376.6 | 118 | 4 | 0 | 832 | 832 | 1860.7 | 1826.1 | 1826.1 |
| sub-PennEPI00038_ses-postimplant_task-clinical_run-22 | 86371.1 | 118 | 7 | 0 | 1012 | 1012 | 2211.1 | 2126.0 | 2126.0 |
| sub-PennEPI00038_ses-postimplant_task-clinical_run-23 | 6710.5 | 118 | 4 | 0 | 75 | 75 | 120.9 | 112.9 | 112.9 |
| sub-PennEPI00038_ses-postimplant_task-clinical_run-24 | 79482.8 | 118 | 8 | 4 | 305 | 298 | 315024.6 | 78624.8 | 528.4 |
| sub-PennEPI00038_ses-postimplant_task-clinical_run-25 | 86369.3 | 118 | 15 | 4 | 71 | 67 | 345615.8 | 86369.3 | 138.7 |
| sub-PennEPI00038_ses-postimplant_task-clinical_run-26 | 3512.5 | 118 | 5 | 4 | 5 | 1 | 14051.1 | 3512.5 | 1.1 |
| sub-PennEPI00038_ses-postimplant_task-clinical_run-27 | 11097.6 | 118 | 4 | 4 | 4 | 0 | 44390.3 | 11097.6 | 0.0 |
| sub-PennEPI00038_ses-postimplant_task-clinical_run-28 | 58.2 | 118 | 4 | 4 | 4 | 0 | 233.0 | 58.2 | 0.0 |
| sub-PennEPI00038_ses-postimplant_task-clinical_run-29 | 71382.6 | 118 | 13 | 4 | 42 | 38 | 285594.9 | 71382.6 | 64.6 |
| sub-PennEPI00038_ses-postimplant_task-clinical_run-30 | 7316.6 | 118 | 5 | 4 | 9 | 5 | 29274.9 | 7316.6 | 8.4 |
| sub-PennEPI00038_ses-postimplant_task-clinical_run-31 | 79051.9 | 118 | 7 | 4 | 63 | 59 | 316323.8 | 79051.9 | 116.3 |
| sub-PennEPI00038_ses-postimplant_task-clinical_run-32 | 86371.5 | 118 | 5 | 4 | 6 | 2 | 345488.4 | 86371.5 | 2.3 |
| sub-PennEPI00038_ses-postimplant_task-clinical_run-33 | 62040.4 | 118 | 36 | 4 | 63 | 59 | 248366.5 | 62040.4 | 173.0 |
| sub-PennEPI00038_ses-postimplant_task-clinical_run-34 | 24183.7 | 118 | 4 | 4 | 4 | 0 | 96734.9 | 24183.7 | 0.0 |
| sub-PennEPI00038_ses-postimplant_task-clinical_run-35 | 13892.5 | 118 | 44 | 4 | 53 | 49 | 55648.3 | 13892.5 | 32.3 |
| sub-PennEPI00038_ses-postimplant_task-clinical_run-36 | 649.7 | 118 | 5 | 4 | 5 | 1 | 2600.0 | 649.7 | 1.2 |
| sub-PennEPI00039_ses-postimplant_task-clinical_run-06 | 47459.1 | 196 | 70 | 0 | 519 | 519 | 1075.4 | 884.4 | 884.4 |
| sub-PennEPI00039_ses-postimplant_task-clinical_run-07 | 690.2 | 196 | 70 | 0 | 220 | 220 | 319.2 | 23.0 | 23.0 |
| sub-PennEPI00039_ses-postimplant_task-clinical_run-08 | 76792.9 | 196 | 11 | 7 | 911 | 904 | 536146.1 | 76316.6 | 1877.8 |
| sub-PennEPI00039_ses-postimplant_task-clinical_run-09 | 86342.1 | 196 | 11 | 7 | 648 | 641 | 605915.9 | 86342.1 | 1503.8 |
| sub-PennEPI00039_ses-postimplant_task-clinical_run-10 | 86177.2 | 196 | 11 | 7 | 287 | 280 | 603917.5 | 86177.2 | 673.9 |
| sub-PennEPI00039_ses-postimplant_task-clinical_run-11 | 48797.4 | 196 | 9 | 7 | 181 | 174 | 341985.0 | 48797.4 | 403.3 |
| sub-PennEPI00039_ses-postimplant_task-clinical_run-12 | 42.9 | 196 | 7 | 7 | 7 | 0 | 300.0 | 42.9 | 0.0 |
| sub-PennEPI00039_ses-postimplant_task-clinical_run-13 | 40.3 | 196 | 7 | 7 | 7 | 0 | 282.4 | 40.3 | 0.0 |
| sub-PennEPI00039_ses-postimplant_task-clinical_run-14 | 37131.5 | 196 | 7 | 7 | 7 | 0 | 259920.7 | 37131.5 | 0.0 |
| sub-PennEPI00039_ses-postimplant_task-clinical_run-15 | 86372.7 | 196 | 8 | 7 | 37 | 30 | 604709.9 | 86372.7 | 100.8 |
| sub-PennEPI00039_ses-postimplant_task-clinical_run-16 | 34828.7 | 196 | 9 | 7 | 213 | 206 | 244245.0 | 34828.7 | 439.7 |
| sub-PennEPI00039_ses-postimplant_task-clinical_run-17 | 51493.7 | 196 | 10 | 7 | 226 | 219 | 360960.2 | 51493.7 | 499.3 |
| sub-PennEPI00039_ses-postimplant_task-clinical_run-18 | 59827.6 | 196 | 39 | 7 | 102 | 95 | 419047.8 | 59827.6 | 128.7 |
| sub-PennEPI00039_ses-postimplant_task-clinical_run-19 | 19983.5 | 196 | 27 | 7 | 208 | 201 | 140353.8 | 19983.5 | 410.9 |
| sub-PennEPI00039_ses-postimplant_task-clinical_run-20 | 86375.6 | 196 | 10 | 7 | 114 | 107 | 604887.4 | 86375.6 | 258.0 |
| sub-PennEPI00039_ses-postimplant_task-clinical_run-21 | 86362.1 | 196 | 8 | 7 | 50 | 43 | 604605.3 | 86362.1 | 70.4 |
| sub-PennEPI00039_ses-postimplant_task-clinical_run-22 | 86111.2 | 196 | 8 | 7 | 45 | 38 | 602834.5 | 86111.2 | 56.1 |
| sub-PennEPI00039_ses-postimplant_task-clinical_run-23 | 86361.5 | 196 | 29 | 7 | 137 | 130 | 605048.8 | 86361.5 | 390.6 |
| sub-PennEPI00039_ses-postimplant_task-clinical_run-24 | 22651.0 | 196 | 9 | 7 | 21 | 14 | 158585.7 | 22651.0 | 28.9 |
| sub-PennEPI00040_ses-postimplant_task-clinical_run-02 | 8405.4 | 190 | 190 | 0 | 13141 | 13141 | 26552.9 | 360.1 | 360.1 |
| sub-PennEPI00040_ses-postimplant_task-clinical_run-03 | 46621.6 | 190 | 6 | 0 | 58 | 58 | 96.4 | 92.6 | 92.6 |
| sub-PennEPI00040_ses-postimplant_task-clinical_run-05 | 64892.5 | 190 | 21 | 0 | 110 | 110 | 276.4 | 247.6 | 247.6 |
| sub-PennEPI00040_ses-postimplant_task-clinical_run-06 | 75052.3 | 190 | 7 | 0 | 92 | 92 | 125.3 | 113.8 | 113.8 |
| sub-PennEPI00040_ses-postimplant_task-clinical_run-07 | 11084.7 | 190 | 3 | 0 | 7 | 7 | 9.2 | 9.2 | 9.2 |
| sub-PennEPI00040_ses-postimplant_task-clinical_run-08 | 59096.8 | 190 | 18 | 0 | 163 | 163 | 365.9 | 320.1 | 320.1 |
| sub-PennEPI00040_ses-postimplant_task-clinical_run-09 | 27241.4 | 190 | 4 | 0 | 113 | 113 | 338.3 | 337.1 | 337.1 |
| sub-PennEPI00040_ses-postimplant_task-clinical_run-10 | 86355.6 | 190 | 15 | 0 | 798 | 798 | 1938.9 | 1895.6 | 1895.6 |
| sub-PennEPI00040_ses-postimplant_task-clinical_run-12 | 85160.6 | 190 | 9 | 0 | 394 | 394 | 981.0 | 966.3 | 966.3 |
| sub-PennEPI00040_ses-postimplant_task-clinical_run-13 | 50460.0 | 190 | 4 | 0 | 148 | 148 | 366.3 | 365.3 | 365.3 |
| sub-PennEPI00040_ses-postimplant_task-clinical_run-14 | 35870.0 | 190 | 4 | 0 | 10 | 10 | 16.1 | 16.1 | 16.1 |
| sub-PennEPI00040_ses-postimplant_task-clinical_run-15 | 39627.9 | 190 | 6 | 0 | 58 | 58 | 141.3 | 137.2 | 137.2 |
| sub-PennEPI00040_ses-postimplant_task-clinical_run-16 | 46089.2 | 190 | 4 | 0 | 32 | 32 | 72.1 | 72.1 | 72.1 |
| sub-PennEPI00040_ses-postimplant_task-clinical_run-17 | 27984.6 | 190 | 4 | 0 | 23 | 23 | 36.6 | 35.3 | 35.3 |
| sub-PennEPI00040_ses-postimplant_task-clinical_run-18 | 58347.9 | 190 | 2 | 0 | 6 | 6 | 7.9 | 7.9 | 7.9 |
| sub-PennEPI00040_ses-postimplant_task-clinical_run-19 | 78024.1 | 190 | 2 | 0 | 9 | 9 | 19.9 | 19.9 | 19.9 |
| sub-PennEPI00040_ses-postimplant_task-clinical_run-22 | 86358.2 | 190 | 3 | 0 | 248 | 248 | 548.9 | 548.9 | 548.9 |
| sub-PennEPI00040_ses-postimplant_task-clinical_run-23 | 65153.7 | 190 | 7 | 0 | 303 | 303 | 602.6 | 599.2 | 599.2 |
| sub-PennEPI00040_ses-postimplant_task-clinical_run-24 | 11437.4 | 190 | 1 | 0 | 19 | 19 | 46.4 | 46.4 | 46.4 |
| sub-PennEPI00040_ses-postimplant_task-clinical_run-25 | 9738.5 | 190 | 1 | 0 | 32 | 32 | 69.6 | 69.6 | 69.6 |
| sub-PennEPI00040_ses-postimplant_task-clinical_run-26 | 706.1 | 190 | 1 | 0 | 3 | 3 | 9.1 | 9.1 | 9.1 |
| sub-PennEPI00040_ses-postimplant_task-clinical_run-28 | 21700.3 | 190 | 7 | 0 | 130 | 130 | 308.0 | 303.8 | 303.8 |
| sub-PennEPI00040_ses-postimplant_task-clinical_run-29 | 61483.2 | 190 | 69 | 0 | 302 | 302 | 615.0 | 523.8 | 523.8 |
| sub-PennEPI00041_ses-postimplant_task-clinical_run-02 | 2355.5 | 164 | 164 | 0 | 311 | 311 | 743.3 | 150.8 | 150.8 |
| sub-PennEPI00041_ses-postimplant_task-clinical_run-03 | 55485.8 | 164 | 59 | 0 | 762 | 762 | 1767.6 | 1723.0 | 1723.0 |
| sub-PennEPI00041_ses-postimplant_task-clinical_run-04 | 86364.2 | 164 | 3 | 0 | 572 | 572 | 1117.8 | 1117.8 | 1117.8 |
| sub-PennEPI00041_ses-postimplant_task-clinical_run-07 | 85926.0 | 164 | 6 | 0 | 625 | 625 | 1265.9 | 1254.2 | 1254.2 |
| sub-PennEPI00041_ses-postimplant_task-clinical_run-08 | 86356.2 | 164 | 6 | 0 | 346 | 346 | 707.8 | 701.3 | 701.3 |
| sub-PennEPI00041_ses-postimplant_task-clinical_run-09 | 3165.8 | 164 | 2 | 0 | 5 | 5 | 13.4 | 13.4 | 13.4 |
| sub-PennEPI00041_ses-postimplant_task-clinical_run-10 | 82966.4 | 164 | 3 | 0 | 637 | 637 | 1306.1 | 1295.3 | 1295.3 |
| sub-PennEPI00041_ses-postimplant_task-clinical_run-11 | 86196.6 | 164 | 5 | 0 | 475 | 475 | 1003.1 | 990.2 | 990.2 |
| sub-PennEPI00041_ses-postimplant_task-clinical_run-12 | 86361.8 | 164 | 6 | 0 | 228 | 228 | 487.8 | 486.2 | 486.2 |
| sub-PennEPI00041_ses-postimplant_task-clinical_run-14 | 22388.2 | 164 | 4 | 0 | 54 | 54 | 131.9 | 131.5 | 131.5 |
| sub-PennEPI00041_ses-postimplant_task-clinical_run-15 | 9049.0 | 164 | 2 | 0 | 48 | 48 | 121.1 | 121.1 | 121.1 |
| sub-PennEPI00041_ses-postimplant_task-clinical_run-16 | 52744.0 | 164 | 4 | 0 | 363 | 363 | 861.1 | 854.0 | 854.0 |
| sub-PennEPI00041_ses-postimplant_task-clinical_run-17 | 86356.5 | 164 | 4 | 0 | 237 | 237 | 476.7 | 476.7 | 476.7 |
| sub-PennEPI00041_ses-postimplant_task-clinical_run-18 | 53472.0 | 164 | 6 | 0 | 369 | 369 | 838.9 | 820.0 | 820.0 |
| sub-PennEPI00041_ses-postimplant_task-clinical_run-19 | 784.8 | 164 | 2 | 0 | 7 | 7 | 14.4 | 14.4 | 14.4 |
| sub-PennEPI00041_ses-postimplant_task-clinical_run-20 | 212.0 | 164 | 2 | 0 | 5 | 5 | 8.9 | 8.9 | 8.9 |
| sub-PennEPI00041_ses-postimplant_task-clinical_run-21 | 18880.6 | 164 | 6 | 0 | 237 | 237 | 635.9 | 575.9 | 575.9 |
| sub-PennEPI00041_ses-postimplant_task-clinical_run-22 | 12456.1 | 164 | 3 | 0 | 39 | 39 | 112.7 | 112.7 | 112.7 |
| sub-PennEPI00041_ses-postimplant_task-clinical_run-23 | 86360.6 | 164 | 40 | 0 | 1302 | 1302 | 3048.7 | 2826.2 | 2826.2 |
| sub-PennEPI00041_ses-postimplant_task-clinical_run-24 | 86356.4 | 164 | 15 | 0 | 945 | 945 | 2281.8 | 2173.2 | 2173.2 |
| sub-PennEPI00041_ses-postimplant_task-clinical_run-27 | 49637.8 | 164 | 148 | 0 | 353 | 353 | 758.2 | 345.4 | 345.4 |
| sub-PennEPI00042_ses-postimplant_task-clinical_run-02 | 2123.0 | 180 | 3 | 0 | 5 | 5 | 7.4 | 6.0 | 6.0 |
| sub-PennEPI00042_ses-postimplant_task-clinical_run-03 | 463.6 | 180 | 49 | 0 | 54 | 54 | 105.2 | 42.5 | 42.5 |
| sub-PennEPI00042_ses-postimplant_task-clinical_run-04 | 33121.5 | 180 | 180 | 0 | 436 | 436 | 1204.2 | 145.5 | 145.5 |
| sub-PennEPI00042_ses-postimplant_task-clinical_run-05 | 27758.7 | 180 | 1 | 0 | 7 | 7 | 8.7 | 8.7 | 8.7 |
| sub-PennEPI00042_ses-postimplant_task-clinical_run-06 | 86342.3 | 180 | 1 | 0 | 10 | 10 | 17.0 | 17.0 | 17.0 |
| sub-PennEPI00042_ses-postimplant_task-clinical_run-09 | 83122.3 | 180 | 130 | 0 | 145 | 145 | 1138.3 | 68.4 | 68.4 |
| sub-PennEPI00042_ses-postimplant_task-clinical_run-10 | 86361.7 | 180 | 1 | 0 | 47 | 47 | 174.5 | 174.5 | 174.5 |
| sub-PennEPI00042_ses-postimplant_task-clinical_run-11 | 43325.1 | 180 | 4 | 0 | 168 | 168 | 504.1 | 486.0 | 486.0 |
| sub-PennEPI00042_ses-postimplant_task-clinical_run-12 | 42956.6 | 180 | 4 | 0 | 60 | 60 | 198.1 | 195.2 | 195.2 |
| sub-PennEPI00042_ses-postimplant_task-clinical_run-13 | 53263.9 | 180 | 2 | 0 | 43 | 43 | 175.2 | 175.2 | 175.2 |
| sub-PennEPI00042_ses-postimplant_task-clinical_run-14 | 33077.2 | 180 | 2 | 0 | 19 | 19 | 57.8 | 57.8 | 57.8 |
| sub-PennEPI00042_ses-postimplant_task-clinical_run-15 | 8380.8 | 180 | 1 | 0 | 1 | 1 | 4.6 | 4.6 | 4.6 |
| sub-PennEPI00042_ses-postimplant_task-clinical_run-19 | 74763.9 | 180 | 3 | 0 | 371 | 371 | 1274.1 | 1273.8 | 1273.8 |
| sub-PennEPI00043_ses-postimplant_task-clinical_run-02 | 57.0 | 192 | 2 | 2 | 2 | 0 | 114.0 | 57.0 | 0.0 |
| sub-PennEPI00043_ses-postimplant_task-clinical_run-03 | 2242.4 | 192 | 2 | 0 | 2 | 2 | 972.1 | 486.0 | 486.0 |
| sub-PennEPI00043_ses-postimplant_task-clinical_run-04 | 65942.5 | 192 | 85 | 0 | 453 | 453 | 1188.1 | 975.0 | 975.0 |
| sub-PennEPI00043_ses-postimplant_task-clinical_run-05 | 86367.3 | 192 | 1 | 0 | 432 | 432 | 1326.0 | 1326.0 | 1326.0 |
| sub-PennEPI00043_ses-postimplant_task-clinical_run-06 | 86360.9 | 192 | 3 | 0 | 339 | 339 | 840.0 | 840.0 | 840.0 |
| sub-PennEPI00043_ses-postimplant_task-clinical_run-07 | 86100.2 | 192 | 3 | 0 | 213 | 213 | 567.0 | 567.0 | 567.0 |
| sub-PennEPI00043_ses-postimplant_task-clinical_run-11 | 70045.4 | 192 | 4 | 0 | 29 | 29 | 59.0 | 59.0 | 59.0 |
| sub-PennEPI00043_ses-postimplant_task-clinical_run-13 | 86360.5 | 192 | 4 | 0 | 57 | 57 | 204.4 | 199.8 | 199.8 |
| sub-PennEPI00043_ses-postimplant_task-clinical_run-14 | 75490.9 | 192 | 2 | 0 | 7 | 7 | 23.9 | 23.9 | 23.9 |
| sub-PennEPI00043_ses-postimplant_task-clinical_run-16 | 81740.7 | 192 | 1 | 0 | 164 | 164 | 546.2 | 546.2 | 546.2 |
| sub-PennEPI00043_ses-postimplant_task-clinical_run-18 | 4619.2 | 192 | 1 | 0 | 1 | 1 | 3.0 | 3.0 | 3.0 |
| sub-PennEPI00043_ses-postimplant_task-clinical_run-19 | 54052.2 | 192 | 3 | 0 | 216 | 216 | 514.1 | 514.1 | 514.1 |
| sub-PennEPI00043_ses-postimplant_task-clinical_run-20 | 32310.3 | 192 | 4 | 0 | 124 | 124 | 318.3 | 318.3 | 318.3 |
| sub-PennEPI00043_ses-postimplant_task-clinical_run-21 | 23166.0 | 192 | 4 | 0 | 160 | 160 | 378.5 | 376.9 | 376.9 |
| sub-PennEPI00043_ses-postimplant_task-clinical_run-22 | 62845.4 | 192 | 5 | 0 | 186 | 186 | 511.9 | 511.9 | 511.9 |
| sub-PennEPI00043_ses-postimplant_task-clinical_run-23 | 86356.3 | 192 | 4 | 0 | 232 | 232 | 548.7 | 548.7 | 548.7 |
| sub-PennEPI00043_ses-postimplant_task-clinical_run-24 | 40475.3 | 192 | 2 | 0 | 179 | 179 | 555.7 | 544.4 | 544.4 |
| sub-PennEPI00043_ses-postimplant_task-clinical_run-25 | 44868.5 | 192 | 2 | 0 | 234 | 234 | 698.7 | 698.0 | 698.0 |
| sub-PennEPI00043_ses-postimplant_task-clinical_run-26 | 37741.0 | 192 | 4 | 0 | 123 | 123 | 361.1 | 359.8 | 359.8 |
| sub-PennEPI00043_ses-postimplant_task-clinical_run-27 | 48577.1 | 192 | 2 | 0 | 97 | 97 | 284.5 | 284.5 | 284.5 |
| sub-PennEPI00043_ses-postimplant_task-clinical_run-28 | 86365.2 | 192 | 2 | 0 | 296 | 296 | 884.2 | 880.2 | 880.2 |
| sub-PennEPI00043_ses-postimplant_task-clinical_run-32 | 52024.4 | 192 | 16 | 0 | 221 | 221 | 672.1 | 627.3 | 627.3 |
| sub-PennEPI00043_ses-postimplant_task-clinical_run-33 | 4585.8 | 192 | 1 | 0 | 11 | 11 | 29.1 | 29.1 | 29.1 |
| sub-PennEPI00043_ses-postimplant_task-clinical_run-34 | 28082.6 | 192 | 3 | 0 | 34 | 34 | 100.9 | 100.9 | 100.9 |
| sub-PennEPI00043_ses-postimplant_task-clinical_run-35 | 87263.1 | 192 | 4 | 0 | 184 | 184 | 486.0 | 482.6 | 482.6 |
| sub-PennEPI00043_ses-postimplant_task-clinical_run-36 | 33435.3 | 192 | 4 | 0 | 70 | 70 | 194.6 | 194.6 | 194.6 |
| sub-PennEPI00043_ses-postimplant_task-clinical_run-37 | 52884.4 | 192 | 1 | 0 | 185 | 185 | 400.5 | 400.5 | 400.5 |
| sub-PennEPI00043_ses-postimplant_task-clinical_run-39 | 86048.6 | 192 | 3 | 0 | 364 | 364 | 679.1 | 679.1 | 679.1 |
| sub-PennEPI00043_ses-postimplant_task-clinical_run-40 | 86367.8 | 192 | 4 | 0 | 213 | 213 | 389.8 | 389.8 | 389.8 |
| sub-PennEPI00043_ses-postimplant_task-clinical_run-41 | 19956.4 | 192 | 182 | 0 | 534 | 534 | 1191.1 | 361.9 | 361.9 |
| sub-PennEPI00043_ses-postimplant_task-clinical_run-42 | 8559.5 | 192 | 64 | 0 | 64 | 64 | 147.7 | 3.1 | 3.1 |
| sub-PennEPI00044_ses-postimplant_task-clinical_run-02 | 62533.1 | 172 | 172 | 0 | 1614 | 1614 | 9543.0 | 2190.1 | 2190.1 |
| sub-PennEPI00044_ses-postimplant_task-clinical_run-03 | 86367.5 | 172 | 5 | 0 | 2166 | 2166 | 5647.6 | 5483.1 | 5483.1 |
| sub-PennEPI00044_ses-postimplant_task-clinical_run-04 | 37384.8 | 172 | 3 | 0 | 519 | 519 | 1156.5 | 1095.6 | 1095.6 |
| sub-PennEPI00044_ses-postimplant_task-clinical_run-05 | 109.2 | 172 | 1 | 0 | 2 | 2 | 4.8 | 4.8 | 4.8 |
| sub-PennEPI00044_ses-postimplant_task-clinical_run-06 | 20873.8 | 172 | 3 | 0 | 110 | 110 | 257.2 | 254.6 | 254.6 |
| sub-PennEPI00044_ses-postimplant_task-clinical_run-07 | 27473.0 | 172 | 3 | 0 | 238 | 238 | 482.4 | 475.5 | 475.5 |
| sub-PennEPI00044_ses-postimplant_task-clinical_run-09 | 85253.6 | 172 | 5 | 0 | 1347 | 1347 | 3014.2 | 2890.4 | 2890.4 |
| sub-PennEPI00044_ses-postimplant_task-clinical_run-10 | 43307.1 | 172 | 4 | 0 | 1600 | 1600 | 4505.1 | 4437.4 | 4437.4 |
| sub-PennEPI00044_ses-postimplant_task-clinical_run-11 | 42863.2 | 172 | 5 | 0 | 2526 | 2526 | 6167.4 | 6062.8 | 6062.8 |
| sub-PennEPI00044_ses-postimplant_task-clinical_run-12 | 86366.1 | 172 | 11 | 0 | 3513 | 3513 | 8778.9 | 8200.2 | 8200.2 |
| sub-PennEPI00044_ses-postimplant_task-clinical_run-13 | 28237.0 | 172 | 9 | 0 | 936 | 936 | 2253.0 | 2117.2 | 2117.2 |
| sub-PennEPI00044_ses-postimplant_task-clinical_run-14 | 58124.1 | 172 | 16 | 0 | 1785 | 1785 | 4353.6 | 4042.8 | 4042.8 |
| sub-PennEPI00044_ses-postimplant_task-clinical_run-15 | 141.1 | 172 | 3 | 0 | 5 | 5 | 7.6 | 5.7 | 5.7 |
| sub-PennEPI00044_ses-postimplant_task-clinical_run-16 | 8506.9 | 172 | 5 | 0 | 508 | 508 | 1137.1 | 984.3 | 984.3 |
| sub-PennEPI00049_ses-postimplant_task-clinical_run-02 | 55081.3 | 126 | 125 | 0 | 380 | 380 | 1199.5 | 237.0 | 237.0 |
| sub-PennEPI00049_ses-postimplant_task-clinical_run-03 | 86377.4 | 126 | 2 | 0 | 11 | 11 | 34.2 | 34.2 | 34.2 |
| sub-PennEPI00049_ses-postimplant_task-clinical_run-05 | 22526.8 | 126 | 1 | 0 | 1 | 1 | 2.4 | 2.4 | 2.4 |
| sub-PennEPI00049_ses-postimplant_task-clinical_run-07 | 55898.0 | 126 | 2 | 0 | 43 | 43 | 112.3 | 112.3 | 112.3 |
| sub-PennEPI00049_ses-postimplant_task-clinical_run-08 | 86376.3 | 126 | 5 | 0 | 22 | 22 | 3593.3 | 3568.6 | 3568.6 |
| sub-PennEPI00049_ses-postimplant_task-clinical_run-09 | 42424.8 | 126 | 2 | 0 | 36 | 36 | 88.0 | 88.0 | 88.0 |
| sub-PennEPI00049_ses-postimplant_task-clinical_run-14 | 40788.6 | 126 | 3 | 0 | 51 | 51 | 112.0 | 112.0 | 112.0 |
| sub-PennEPI00049_ses-postimplant_task-clinical_run-15 | 86375.7 | 126 | 4 | 0 | 21 | 21 | 45.1 | 45.1 | 45.1 |
| sub-PennEPI00049_ses-postimplant_task-clinical_run-18 | 56858.9 | 126 | 2 | 0 | 3 | 3 | 8.7 | 8.7 | 8.7 |
| sub-PennEPI00049_ses-postimplant_task-clinical_run-19 | 59774.1 | 126 | 2 | 0 | 2 | 2 | 4.5 | 4.5 | 4.5 |
| sub-PennEPI00049_ses-postimplant_task-clinical_run-20 | 26591.2 | 126 | 2 | 0 | 4 | 4 | 5.5 | 4.3 | 4.3 |
| sub-PennEPI00049_ses-postimplant_task-clinical_run-22 | 19865.3 | 126 | 1 | 0 | 1 | 1 | 1.2 | 1.2 | 1.2 |
| sub-PennEPI00049_ses-postimplant_task-clinical_run-23 | 42761.9 | 126 | 2 | 0 | 22 | 22 | 35.6 | 35.6 | 35.6 |
| sub-PennEPI00049_ses-postimplant_task-clinical_run-24 | 86372.2 | 126 | 36 | 0 | 238 | 238 | 614.2 | 520.2 | 520.2 |
| sub-PennEPI00049_ses-postimplant_task-clinical_run-25 | 22107.4 | 126 | 84 | 0 | 178 | 178 | 290.3 | 180.8 | 180.8 |
| sub-PennEPI00051_ses-postimplant_task-clinical_run-03 | 22302.8 | 140 | 8 | 0 | 20 | 20 | 66.4 | 54.0 | 54.0 |
| sub-PennEPI00051_ses-postimplant_task-clinical_run-05 | 86363.4 | 140 | 34 | 0 | 110 | 110 | 436.9 | 332.8 | 332.8 |
| sub-PennEPI00051_ses-postimplant_task-clinical_run-07 | 19607.3 | 140 | 122 | 0 | 390 | 390 | 1264.9 | 574.8 | 574.8 |
| sub-PennEPI00052_ses-postimplant_task-clinical_run-02 | 16962.1 | 144 | 2 | 0 | 48 | 48 | 180.3 | 180.3 | 180.3 |
| sub-PennEPI00052_ses-postimplant_task-clinical_run-03 | 40588.4 | 144 | 1 | 0 | 1 | 1 | 1.4 | 1.4 | 1.4 |
| sub-PennEPI00052_ses-postimplant_task-clinical_run-04 | 26076.6 | 144 | 1 | 0 | 5 | 5 | 11.4 | 11.4 | 11.4 |
| sub-PennEPI00052_ses-postimplant_task-clinical_run-05 | 58776.2 | 144 | 4 | 0 | 24 | 24 | 46.9 | 46.9 | 46.9 |
| sub-PennEPI00052_ses-postimplant_task-clinical_run-06 | 54047.8 | 144 | 3 | 0 | 693 | 693 | 1956.9 | 1954.5 | 1954.5 |
| sub-PennEPI00052_ses-postimplant_task-clinical_run-07 | 32295.5 | 144 | 2 | 0 | 676 | 676 | 2012.8 | 2011.6 | 2011.6 |
| sub-PennEPI00052_ses-postimplant_task-clinical_run-08 | 86141.5 | 144 | 15 | 0 | 930 | 930 | 2697.6 | 2661.3 | 2661.3 |
| sub-PennEPI00052_ses-postimplant_task-clinical_run-09 | 86368.2 | 144 | 7 | 0 | 2577 | 2577 | 6721.8 | 6099.3 | 6099.3 |
| sub-PennEPI00052_ses-postimplant_task-clinical_run-10 | 7877.8 | 144 | 3 | 0 | 394 | 394 | 958.4 | 795.0 | 795.0 |
| sub-PennEPI00052_ses-postimplant_task-clinical_run-11 | 149.9 | 144 | 3 | 0 | 3 | 3 | 7.7 | 6.3 | 6.3 |
| sub-PennEPI00052_ses-postimplant_task-clinical_run-12 | 267.8 | 144 | 2 | 0 | 28 | 28 | 81.8 | 76.6 | 76.6 |
| sub-PennEPI00052_ses-postimplant_task-clinical_run-13 | 77529.3 | 144 | 7 | 0 | 4953 | 4953 | 12511.1 | 10316.3 | 10316.3 |
| sub-PennEPI00052_ses-postimplant_task-clinical_run-14 | 86368.3 | 144 | 142 | 0 | 8531 | 8531 | 20524.0 | 13365.8 | 13365.8 |
| sub-PennEPI00052_ses-postimplant_task-clinical_run-15 | 34202.3 | 144 | 9 | 0 | 3732 | 3732 | 8740.5 | 5842.9 | 5842.9 |
| sub-PennEPI00052_ses-postimplant_task-clinical_run-16 | 51870.6 | 144 | 119 | 0 | 2842 | 2842 | 7570.6 | 5916.5 | 5916.5 |
| sub-PennEPI00052_ses-postimplant_task-clinical_run-17 | 86362.8 | 144 | 25 | 0 | 6192 | 6192 | 15105.2 | 12111.6 | 12111.6 |
| sub-PennEPI00052_ses-postimplant_task-clinical_run-18 | 34950.4 | 144 | 9 | 0 | 2506 | 2506 | 6257.8 | 5177.4 | 5177.4 |
| sub-PennEPI00052_ses-postimplant_task-clinical_run-19 | 15581.1 | 144 | 8 | 0 | 2388 | 2388 | 5484.1 | 4136.1 | 4136.1 |
| sub-PennEPI00052_ses-postimplant_task-clinical_run-20 | 35553.5 | 144 | 11 | 0 | 1532 | 1532 | 3532.4 | 3049.3 | 3049.3 |
| sub-PennEPI00052_ses-postimplant_task-clinical_run-21 | 57046.7 | 144 | 25 | 0 | 2236 | 2236 | 5539.2 | 4975.3 | 4975.3 |
| sub-PennEPI00052_ses-postimplant_task-clinical_run-22 | 29020.8 | 144 | 7 | 0 | 918 | 918 | 1939.8 | 1760.0 | 1760.0 |
| sub-PennEPI00052_ses-postimplant_task-clinical_run-23 | 86374.8 | 144 | 15 | 0 | 3460 | 3460 | 7514.7 | 6858.0 | 6858.0 |
| sub-PennEPI00052_ses-postimplant_task-clinical_run-24 | 61244.6 | 144 | 3 | 0 | 1001 | 1001 | 2406.9 | 2391.4 | 2391.4 |
| sub-PennEPI00052_ses-postimplant_task-clinical_run-25 | 25004.2 | 144 | 2 | 0 | 353 | 353 | 763.3 | 760.1 | 760.1 |
| sub-PennEPI00052_ses-postimplant_task-clinical_run-26 | 36668.1 | 144 | 133 | 0 | 841 | 841 | 2109.7 | 1073.3 | 1073.3 |
| sub-PennEPI00061_ses-postimplant_task-clinical_run-02 | 44208.4 | 174 | 174 | 0 | 1224 | 1224 | 5764.8 | 360.9 | 360.9 |
| sub-PennEPI00061_ses-postimplant_task-clinical_run-03 | 86381.5 | 174 | 22 | 0 | 53 | 53 | 193.1 | 177.9 | 177.9 |
| sub-PennEPI00061_ses-postimplant_task-clinical_run-04 | 67836.8 | 174 | 4 | 0 | 191 | 191 | 615.4 | 608.6 | 608.6 |
| sub-PennEPI00061_ses-postimplant_task-clinical_run-08 | 76524.7 | 174 | 172 | 0 | 351 | 351 | 762.8 | 428.9 | 428.9 |
| sub-PennEPI00061_ses-postimplant_task-clinical_run-10 | 86370.5 | 174 | 3 | 0 | 157 | 157 | 368.8 | 368.8 | 368.8 |
| sub-PennEPI00061_ses-postimplant_task-clinical_run-11 | 86375.8 | 174 | 32 | 0 | 277 | 277 | 708.2 | 620.4 | 620.4 |
| sub-PennEPI00061_ses-postimplant_task-clinical_run-12 | 24563.6 | 174 | 173 | 0 | 268 | 268 | 652.3 | 58.5 | 58.5 |
| sub-PennEPI00082_ses-postimplant_task-clinical_run-002 | 18792.3 | 226 | 99 | 0 | 99 | 99 | 288.5 | 2.9 | 2.9 |
| sub-PennEPI00082_ses-postimplant_task-clinical_run-003 | 56971.7 | 226 | 226 | 0 | 1799 | 1799 | 3321.8 | 883.1 | 883.1 |
| sub-PennEPI00082_ses-postimplant_task-clinical_run-004 | 86367.7 | 226 | 2 | 0 | 20 | 20 | 59.8 | 59.8 | 59.8 |
| sub-PennEPI00082_ses-postimplant_task-clinical_run-005 | 86364.6 | 226 | 3 | 0 | 17 | 17 | 46.6 | 46.6 | 46.6 |
| sub-PennEPI00082_ses-postimplant_task-clinical_run-006 | 86363.9 | 226 | 4 | 0 | 440 | 440 | 1138.4 | 1111.5 | 1111.5 |
| sub-PennEPI00082_ses-postimplant_task-clinical_run-007 | 12958.3 | 226 | 2 | 0 | 78 | 78 | 210.0 | 210.0 | 210.0 |
| sub-PennEPI00082_ses-postimplant_task-clinical_run-008 | 57.4 | 226 | 2 | 0 | 5 | 5 | 14.6 | 14.6 | 14.6 |
| sub-PennEPI00082_ses-postimplant_task-clinical_run-015 | 370.2 | 226 | 2 | 0 | 30 | 30 | 79.1 | 75.6 | 75.6 |
| sub-PennEPI00082_ses-postimplant_task-clinical_run-021 | 840.3 | 226 | 2 | 0 | 105 | 105 | 248.3 | 243.3 | 243.3 |
| sub-PennEPI00082_ses-postimplant_task-clinical_run-024 | 2999.8 | 226 | 2 | 0 | 96 | 96 | 285.1 | 279.7 | 279.7 |
| sub-PennEPI00082_ses-postimplant_task-clinical_run-034 | 32.5 | 226 | 1 | 0 | 3 | 3 | 4.7 | 4.7 | 4.7 |
| sub-PennEPI00082_ses-postimplant_task-clinical_run-037 | 19.2 | 226 | 2 | 1 | 5 | 1 | 13.8 | 12.2 | 2.5 |
| sub-PennEPI00082_ses-postimplant_task-clinical_run-038 | 27.4 | 226 | 2 | 0 | 3 | 3 | 9.5 | 9.5 | 9.5 |
| sub-PennEPI00082_ses-postimplant_task-clinical_run-044 | 4.5 | 226 | 1 | 1 | 1 | 0 | 2.2 | 2.2 | 0.0 |
| sub-PennEPI00082_ses-postimplant_task-clinical_run-087 | 21.7 | 226 | 1 | 0 | 2 | 2 | 3.4 | 3.4 | 3.4 |
| sub-PennEPI00082_ses-postimplant_task-clinical_run-104 | 1.5 | 226 | 1 | 1 | 1 | 0 | 1.0 | 1.0 | 0.0 |
| sub-PennEPI00082_ses-postimplant_task-clinical_run-115 | 2.7 | 226 | 1 | 1 | 1 | 0 | 2.6 | 2.6 | 0.0 |
| sub-PennEPI00082_ses-postimplant_task-clinical_run-134 | 5.4 | 226 | 1 | 1 | 1 | 0 | 1.0 | 1.0 | 0.0 |
| sub-PennEPI00082_ses-postimplant_task-clinical_run-145 | 154.3 | 226 | 2 | 0 | 30 | 30 | 60.0 | 54.3 | 54.3 |
| sub-PennEPI00082_ses-postimplant_task-clinical_run-147 | 523.6 | 226 | 1 | 0 | 4 | 4 | 10.9 | 10.9 | 10.9 |
| sub-PennEPI00082_ses-postimplant_task-clinical_run-152 | 6318.3 | 226 | 2 | 0 | 60 | 60 | 145.6 | 145.6 | 145.6 |
| sub-PennEPI00082_ses-postimplant_task-clinical_run-153 | 4.2 | 226 | 1 | 0 | 1 | 1 | 1.2 | 1.2 | 1.2 |
| sub-PennEPI00082_ses-postimplant_task-clinical_run-154 | 1245.4 | 226 | 2 | 0 | 14 | 14 | 34.6 | 34.6 | 34.6 |
| sub-PennEPI00082_ses-postimplant_task-clinical_run-155 | 519.2 | 226 | 2 | 0 | 3 | 3 | 5.8 | 5.8 | 5.8 |
| sub-PennEPI00082_ses-postimplant_task-clinical_run-187 | 8.1 | 226 | 1 | 0 | 1 | 1 | 2.5 | 2.5 | 2.5 |
| sub-PennEPI00082_ses-postimplant_task-clinical_run-188 | 22.7 | 226 | 1 | 0 | 1 | 1 | 1.0 | 1.0 | 1.0 |
| sub-PennEPI00082_ses-postimplant_task-clinical_run-200 | 45.0 | 226 | 1 | 0 | 2 | 2 | 5.6 | 5.6 | 5.6 |
| sub-PennEPI00082_ses-postimplant_task-clinical_run-202 | 21.6 | 226 | 1 | 0 | 4 | 4 | 7.7 | 7.7 | 7.7 |
| sub-PennEPI00082_ses-postimplant_task-clinical_run-203 | 33.0 | 226 | 1 | 0 | 4 | 4 | 11.8 | 11.8 | 11.8 |
| sub-PennEPI00082_ses-postimplant_task-clinical_run-205 | 1.1 | 226 | 1 | 1 | 1 | 0 | 1.1 | 1.1 | 0.0 |
| sub-PennEPI00082_ses-postimplant_task-clinical_run-208 | 3.5 | 226 | 1 | 1 | 1 | 0 | 3.1 | 3.1 | 0.0 |
| sub-PennEPI00082_ses-postimplant_task-clinical_run-210 | 78.7 | 226 | 1 | 0 | 4 | 4 | 8.4 | 8.4 | 8.4 |
| sub-PennEPI00082_ses-postimplant_task-clinical_run-211 | 12.5 | 226 | 1 | 0 | 2 | 2 | 3.6 | 3.6 | 3.6 |
| sub-PennEPI00082_ses-postimplant_task-clinical_run-213 | 20.8 | 226 | 1 | 1 | 5 | 0 | 11.4 | 11.4 | 0.0 |
| sub-PennEPI00082_ses-postimplant_task-clinical_run-243 | 39.1 | 226 | 1 | 0 | 3 | 3 | 6.2 | 6.2 | 6.2 |
| sub-PennEPI00082_ses-postimplant_task-clinical_run-254 | 19.7 | 226 | 1 | 0 | 1 | 1 | 2.2 | 2.2 | 2.2 |
| sub-PennEPI00082_ses-postimplant_task-clinical_run-277 | 1.7 | 226 | 1 | 1 | 1 | 0 | 1.7 | 1.7 | 0.0 |
| sub-PennEPI00082_ses-postimplant_task-clinical_run-287 | 6.5 | 226 | 1 | 0 | 1 | 1 | 1.7 | 1.7 | 1.7 |
| sub-PennEPI00082_ses-postimplant_task-clinical_run-306 | 19.3 | 226 | 1 | 0 | 1 | 1 | 2.3 | 2.3 | 2.3 |
| sub-PennEPI00082_ses-postimplant_task-clinical_run-308 | 68.2 | 226 | 1 | 0 | 3 | 3 | 7.1 | 7.1 | 7.1 |
| sub-PennEPI00082_ses-postimplant_task-clinical_run-310 | 17.3 | 226 | 1 | 0 | 2 | 2 | 4.8 | 4.8 | 4.8 |
| sub-PennEPI00082_ses-postimplant_task-clinical_run-325 | 59.4 | 226 | 1 | 0 | 3 | 3 | 6.8 | 6.8 | 6.8 |
| sub-PennEPI00082_ses-postimplant_task-clinical_run-327 | 23.5 | 226 | 1 | 0 | 1 | 1 | 2.2 | 2.2 | 2.2 |
| sub-PennEPI00082_ses-postimplant_task-clinical_run-337 | 84.3 | 226 | 1 | 0 | 4 | 4 | 7.0 | 7.0 | 7.0 |
| sub-PennEPI00082_ses-postimplant_task-clinical_run-338 | 8.0 | 226 | 1 | 0 | 1 | 1 | 1.9 | 1.9 | 1.9 |
| sub-PennEPI00082_ses-postimplant_task-clinical_run-339 | 10.4 | 226 | 1 | 0 | 1 | 1 | 1.6 | 1.6 | 1.6 |
| sub-PennEPI00082_ses-postimplant_task-clinical_run-341 | 70.8 | 226 | 1 | 0 | 2 | 2 | 4.5 | 4.5 | 4.5 |
| sub-PennEPI00082_ses-postimplant_task-clinical_run-345 | 32.3 | 226 | 1 | 0 | 1 | 1 | 4.8 | 4.8 | 4.8 |
| sub-PennEPI00082_ses-postimplant_task-clinical_run-348 | 595.2 | 226 | 2 | 0 | 17 | 17 | 32.4 | 32.4 | 32.4 |
| sub-PennEPI00082_ses-postimplant_task-clinical_run-351 | 549.1 | 226 | 2 | 0 | 16 | 16 | 33.8 | 32.3 | 32.3 |
| sub-PennEPI00082_ses-postimplant_task-clinical_run-356 | 931.2 | 226 | 2 | 0 | 19 | 19 | 40.6 | 39.5 | 39.5 |
| sub-PennEPI00082_ses-postimplant_task-clinical_run-396 | 38.1 | 226 | 1 | 0 | 1 | 1 | 2.9 | 2.9 | 2.9 |
| sub-PennEPI00082_ses-postimplant_task-clinical_run-404 | 124.2 | 226 | 1 | 0 | 2 | 2 | 4.0 | 4.0 | 4.0 |
| sub-PennEPI00082_ses-postimplant_task-clinical_run-433 | 127.5 | 226 | 1 | 0 | 1 | 1 | 2.2 | 2.2 | 2.2 |
| sub-PennEPI00082_ses-postimplant_task-clinical_run-440 | 87.1 | 226 | 1 | 0 | 2 | 2 | 3.7 | 3.7 | 3.7 |
| sub-PennEPI00082_ses-postimplant_task-clinical_run-451 | 151.3 | 226 | 1 | 0 | 2 | 2 | 4.8 | 4.8 | 4.8 |
| sub-PennEPI00082_ses-postimplant_task-clinical_run-453 | 1.2 | 226 | 1 | 1 | 1 | 0 | 1.2 | 1.2 | 0.0 |
| sub-PennEPI00082_ses-postimplant_task-clinical_run-480 | 23.6 | 226 | 1 | 0 | 1 | 1 | 2.5 | 2.5 | 2.5 |
| sub-PennEPI00082_ses-postimplant_task-clinical_run-481 | 652.4 | 226 | 1 | 0 | 1 | 1 | 3.4 | 3.4 | 3.4 |
| sub-PennEPI00082_ses-postimplant_task-clinical_run-484 | 65.1 | 226 | 1 | 0 | 1 | 1 | 2.4 | 2.4 | 2.4 |
| sub-PennEPI00082_ses-postimplant_task-clinical_run-485 | 90.7 | 226 | 1 | 0 | 3 | 3 | 6.9 | 6.9 | 6.9 |
| sub-PennEPI00082_ses-postimplant_task-clinical_run-490 | 49.0 | 226 | 1 | 0 | 1 | 1 | 2.3 | 2.3 | 2.3 |
| sub-PennEPI00082_ses-postimplant_task-clinical_run-531 | 2.9 | 226 | 1 | 0 | 1 | 1 | 1.2 | 1.2 | 1.2 |
| sub-PennEPI00082_ses-postimplant_task-clinical_run-536 | 21.7 | 226 | 1 | 0 | 1 | 1 | 1.8 | 1.8 | 1.8 |
| sub-PennEPI00082_ses-postimplant_task-clinical_run-583 | 4.2 | 226 | 1 | 1 | 1 | 0 | 2.7 | 2.7 | 0.0 |
| sub-PennEPI00082_ses-postimplant_task-clinical_run-594 | 347.9 | 226 | 2 | 0 | 3 | 3 | 10.7 | 8.7 | 8.7 |
| sub-PennEPI00082_ses-postimplant_task-clinical_run-598 | 8.1 | 226 | 1 | 0 | 1 | 1 | 1.9 | 1.9 | 1.9 |
| sub-PennEPI00082_ses-postimplant_task-clinical_run-627 | 37.6 | 226 | 2 | 0 | 3 | 3 | 7.8 | 7.8 | 7.8 |
| sub-PennEPI00082_ses-postimplant_task-clinical_run-630 | 8.4 | 226 | 1 | 0 | 1 | 1 | 2.1 | 2.1 | 2.1 |
| sub-PennEPI00082_ses-postimplant_task-clinical_run-651 | 26.1 | 226 | 1 | 0 | 1 | 1 | 1.4 | 1.4 | 1.4 |
| sub-PennEPI00082_ses-postimplant_task-clinical_run-654 | 27.3 | 226 | 1 | 0 | 2 | 2 | 2.8 | 2.8 | 2.8 |
| sub-PennEPI00082_ses-postimplant_task-clinical_run-698 | 11.4 | 226 | 1 | 0 | 1 | 1 | 1.3 | 1.3 | 1.3 |
| sub-PennEPI00082_ses-postimplant_task-clinical_run-703 | 4.7 | 226 | 1 | 0 | 1 | 1 | 1.2 | 1.2 | 1.2 |
| sub-PennEPI00082_ses-postimplant_task-clinical_run-761 | 22.2 | 226 | 1 | 0 | 2 | 2 | 3.0 | 3.0 | 3.0 |
| sub-PennEPI00082_ses-postimplant_task-clinical_run-810 | 26.7 | 226 | 1 | 0 | 1 | 1 | 2.0 | 2.0 | 2.0 |
| sub-PennEPI00082_ses-postimplant_task-clinical_run-813 | 2.0 | 226 | 1 | 1 | 1 | 0 | 1.2 | 1.2 | 0.0 |
| sub-PennEPI00082_ses-postimplant_task-clinical_run-874 | 2.6 | 226 | 1 | 1 | 1 | 0 | 1.6 | 1.6 | 0.0 |
| sub-PennEPI00082_ses-postimplant_task-clinical_run-950 | 49550.2 | 226 | 4 | 0 | 550 | 550 | 1084.0 | 1073.4 | 1073.4 |
| sub-PennEPI00082_ses-postimplant_task-clinical_run-951 | 86366.7 | 226 | 3 | 0 | 950 | 950 | 2172.1 | 2115.2 | 2115.2 |
| sub-PennEPI00082_ses-postimplant_task-clinical_run-952 | 86366.4 | 226 | 4 | 0 | 5972 | 5972 | 14424.1 | 12980.3 | 12980.3 |
| sub-PennEPI00082_ses-postimplant_task-clinical_run-953 | 86364.1 | 226 | 9 | 0 | 2870 | 2870 | 5421.4 | 5255.8 | 5255.8 |
| sub-PennEPI00082_ses-postimplant_task-clinical_run-954 | 86367.8 | 226 | 10 | 0 | 2765 | 2765 | 4990.6 | 4582.5 | 4582.5 |
| sub-PennEPI00082_ses-postimplant_task-clinical_run-955 | 49145.5 | 226 | 10 | 0 | 3169 | 3169 | 5762.5 | 5058.7 | 5058.7 |
| sub-PennEPI00082_ses-postimplant_task-clinical_run-956 | 37219.9 | 226 | 9 | 0 | 995 | 995 | 1857.4 | 1478.2 | 1478.2 |
| sub-PennEPI00082_ses-postimplant_task-clinical_run-957 | 86351.3 | 226 | 14 | 0 | 6811 | 6811 | 13642.7 | 10110.2 | 10110.2 |
| sub-PennEPI00082_ses-postimplant_task-clinical_run-958 | 86366.3 | 226 | 20 | 0 | 8498 | 8498 | 17440.2 | 13286.8 | 13286.8 |
| sub-PennEPI00082_ses-postimplant_task-clinical_run-959 | 86366.2 | 226 | 84 | 6 | 5977 | 5971 | 546024.3 | 86366.2 | 11681.9 |
| sub-PennEPI00082_ses-postimplant_task-clinical_run-960 | 30119.7 | 226 | 12 | 6 | 1179 | 1173 | 183302.8 | 30119.7 | 2262.2 |
| sub-PennEPI00083_ses-postimplant_task-clinical_run-02 | 49226.7 | 147 | 9 | 0 | 1806 | 1806 | 4566.4 | 4246.8 | 4246.8 |
| sub-PennEPI00083_ses-postimplant_task-clinical_run-05 | 6389.6 | 147 | 6 | 0 | 254 | 254 | 638.7 | 582.5 | 582.5 |
| sub-PennEPI00083_ses-postimplant_task-clinical_run-06 | 9369.0 | 147 | 9 | 0 | 133 | 133 | 300.9 | 270.6 | 270.6 |
| sub-PennEPI00083_ses-postimplant_task-clinical_run-07 | 371.5 | 147 | 2 | 0 | 3 | 3 | 6.1 | 6.1 | 6.1 |
| sub-PennEPI00083_ses-postimplant_task-clinical_run-08 | 54269.1 | 147 | 10 | 0 | 1505 | 1505 | 3741.1 | 3390.2 | 3390.2 |
| sub-PennEPI00083_ses-postimplant_task-clinical_run-09 | 817.6 | 147 | 6 | 0 | 11 | 11 | 24.6 | 14.9 | 14.9 |
| sub-PennEPI00083_ses-postimplant_task-clinical_run-10 | 21159.7 | 147 | 11 | 0 | 486 | 486 | 1158.7 | 997.2 | 997.2 |
| sub-PennEPI00083_ses-postimplant_task-clinical_run-11 | 86356.3 | 147 | 14 | 0 | 2247 | 2247 | 5360.0 | 4807.2 | 4807.2 |
| sub-PennEPI00083_ses-postimplant_task-clinical_run-12 | 86362.4 | 147 | 33 | 0 | 3296 | 3296 | 7207.8 | 6069.6 | 6069.6 |
| sub-PennEPI00083_ses-postimplant_task-clinical_run-13 | 86366.6 | 147 | 145 | 0 | 3834 | 3834 | 8137.1 | 6948.7 | 6948.7 |
| sub-PennEPI00083_ses-postimplant_task-clinical_run-14 | 6175.1 | 147 | 10 | 0 | 164 | 164 | 388.0 | 349.9 | 349.9 |
| sub-PennEPI00086_ses-postimplant_task-clinical_run-02 | 59328.4 | 117 | 117 | 0 | 1466 | 1466 | 3562.3 | 1582.9 | 1582.9 |
| sub-PennEPI00086_ses-postimplant_task-clinical_run-03 | 86361.5 | 117 | 1 | 0 | 2011 | 2011 | 4097.2 | 4097.2 | 4097.2 |
| sub-PennEPI00086_ses-postimplant_task-clinical_run-04 | 86369.3 | 117 | 2 | 0 | 926 | 926 | 1777.8 | 1777.8 | 1777.8 |
| sub-PennEPI00086_ses-postimplant_task-clinical_run-05 | 52765.0 | 117 | 2 | 0 | 16 | 16 | 30.1 | 30.1 | 30.1 |
| sub-PennEPI00086_ses-postimplant_task-clinical_run-07 | 38619.1 | 117 | 2 | 0 | 61 | 61 | 116.9 | 116.9 | 116.9 |
| sub-PennEPI00086_ses-postimplant_task-clinical_run-08 | 79475.6 | 117 | 4 | 0 | 71 | 71 | 132.9 | 123.8 | 123.8 |
| sub-PennEPI00086_ses-postimplant_task-clinical_run-09 | 86360.4 | 117 | 2 | 0 | 17 | 17 | 25.1 | 25.1 | 25.1 |
| sub-PennEPI00086_ses-postimplant_task-clinical_run-10 | 14515.2 | 117 | 1 | 0 | 3 | 3 | 6.1 | 6.1 | 6.1 |
| sub-PennEPI00087_ses-postimplant_task-clinical_run-02 | 58824.9 | 134 | 134 | 0 | 1817 | 1817 | 3749.2 | 328.5 | 328.5 |
| sub-PennEPI00087_ses-postimplant_task-clinical_run-03 | 86363.9 | 134 | 125 | 0 | 540 | 540 | 1134.0 | 80.4 | 80.4 |
| sub-PennEPI00087_ses-postimplant_task-clinical_run-04 | 86358.8 | 134 | 1 | 0 | 40 | 40 | 87.8 | 87.8 | 87.8 |
| sub-PennEPI00087_ses-postimplant_task-clinical_run-05 | 86364.7 | 134 | 3 | 0 | 21 | 21 | 36.9 | 36.9 | 36.9 |
| sub-PennEPI00087_ses-postimplant_task-clinical_run-06 | 86360.6 | 134 | 1 | 0 | 3 | 3 | 6.5 | 6.5 | 6.5 |
| sub-PennEPI00087_ses-postimplant_task-clinical_run-07 | 86365.7 | 134 | 7 | 0 | 1145 | 1145 | 2571.9 | 2426.9 | 2426.9 |
| sub-PennEPI00087_ses-postimplant_task-clinical_run-08 | 86364.6 | 134 | 5 | 0 | 1337 | 1337 | 2929.6 | 2785.9 | 2785.9 |
| sub-PennEPI00087_ses-postimplant_task-clinical_run-09 | 26761.4 | 134 | 4 | 0 | 26 | 26 | 47.1 | 47.1 | 47.1 |
| sub-PennEPI00087_ses-postimplant_task-clinical_run-10 | 59403.7 | 134 | 5 | 0 | 49 | 49 | 84.4 | 79.8 | 79.8 |
| sub-PennEPI00087_ses-postimplant_task-clinical_run-11 | 86363.7 | 134 | 3 | 0 | 9 | 9 | 19.0 | 19.0 | 19.0 |
| sub-PennEPI00087_ses-postimplant_task-clinical_run-12 | 86362.6 | 134 | 8 | 0 | 45 | 45 | 117.4 | 113.6 | 113.6 |
| sub-PennEPI00087_ses-postimplant_task-clinical_run-13 | 86361.5 | 134 | 6 | 0 | 123 | 123 | 282.0 | 278.7 | 278.7 |
| sub-PennEPI00087_ses-postimplant_task-clinical_run-14 | 86365.0 | 134 | 3 | 0 | 100 | 100 | 209.3 | 209.3 | 209.3 |
| sub-PennEPI00088_ses-postimplant_task-clinical_run-03 | 70627.8 | 102 | 102 | 0 | 1292 | 1292 | 3179.8 | 2905.4 | 2905.4 |
| sub-PennEPI00088_ses-postimplant_task-clinical_run-04 | 86364.7 | 102 | 3 | 0 | 935 | 935 | 2428.2 | 2354.5 | 2354.5 |
| sub-PennEPI00088_ses-postimplant_task-clinical_run-05 | 86356.6 | 102 | 3 | 0 | 725 | 725 | 1727.7 | 1698.5 | 1698.5 |
| sub-PennEPI00088_ses-postimplant_task-clinical_run-06 | 86353.9 | 102 | 3 | 0 | 522 | 522 | 1214.0 | 1211.7 | 1211.7 |
| sub-PennEPI00088_ses-postimplant_task-clinical_run-07 | 86362.0 | 102 | 4 | 0 | 629 | 629 | 1292.5 | 1282.9 | 1282.9 |
| sub-PennEPI00088_ses-postimplant_task-clinical_run-08 | 86367.2 | 102 | 14 | 0 | 1281 | 1281 | 2420.9 | 2308.1 | 2308.1 |
| sub-PennEPI00088_ses-postimplant_task-clinical_run-09 | 86367.5 | 102 | 6 | 0 | 1309 | 1309 | 2587.9 | 2497.5 | 2497.5 |
| sub-PennEPI00088_ses-postimplant_task-clinical_run-10 | 86368.5 | 102 | 6 | 0 | 992 | 992 | 2214.9 | 2145.0 | 2145.0 |
| sub-PennEPI00090_ses-postimplant_task-clinical_run-02 | 59254.2 | 246 | 246 | 0 | 471 | 471 | 946.2 | 296.4 | 296.4 |
| sub-PennEPI00090_ses-postimplant_task-clinical_run-03 | 86367.3 | 246 | 22 | 0 | 135 | 135 | 291.6 | 284.0 | 284.0 |
| sub-PennEPI00090_ses-postimplant_task-clinical_run-04 | 86363.6 | 246 | 5 | 0 | 85 | 85 | 224.4 | 222.9 | 222.9 |
| sub-PennEPI00090_ses-postimplant_task-clinical_run-05 | 86367.9 | 246 | 3 | 0 | 190 | 190 | 535.3 | 534.6 | 534.6 |
| sub-PennEPI00090_ses-postimplant_task-clinical_run-06 | 79403.0 | 246 | 3 | 0 | 811 | 811 | 2030.8 | 2016.6 | 2016.6 |
| sub-PennEPI00090_ses-postimplant_task-clinical_run-07 | 37722.8 | 246 | 33 | 0 | 977 | 977 | 3447.1 | 2585.5 | 2585.5 |
| sub-PennEPI00090_ses-postimplant_task-clinical_run-08 | 8217.7 | 246 | 3 | 0 | 40 | 40 | 70.4 | 70.4 | 70.4 |
| sub-PennEPI00090_ses-postimplant_task-clinical_run-09 | 37245.0 | 246 | 3 | 0 | 32 | 32 | 71.8 | 71.8 | 71.8 |
| sub-PennEPI00090_ses-postimplant_task-clinical_run-10 | 36887.6 | 246 | 240 | 0 | 1801 | 1801 | 4898.3 | 481.6 | 481.6 |
| sub-PennEPI00091_ses-postimplant_task-clinical_run-02 | 65209.3 | 145 | 94 | 0 | 218 | 218 | 3522.2 | 225.4 | 225.4 |
| sub-PennEPI00091_ses-postimplant_task-clinical_run-04 | 86373.6 | 145 | 1 | 0 | 114 | 114 | 254.8 | 254.8 | 254.8 |
| sub-PennEPI00091_ses-postimplant_task-clinical_run-05 | 86368.7 | 145 | 1 | 0 | 76 | 76 | 133.3 | 133.3 | 133.3 |
| sub-PennEPI00091_ses-postimplant_task-clinical_run-06 | 1419.0 | 145 | 2 | 0 | 4 | 4 | 6.0 | 5.1 | 5.1 |
| sub-PennEPI00091_ses-postimplant_task-clinical_run-07 | 78206.2 | 145 | 7 | 0 | 516 | 516 | 1237.3 | 1202.3 | 1202.3 |
| sub-PennEPI00091_ses-postimplant_task-clinical_run-08 | 86369.4 | 145 | 25 | 0 | 856 | 856 | 1848.4 | 1736.0 | 1736.0 |
| sub-PennEPI00091_ses-postimplant_task-clinical_run-09 | 86371.4 | 145 | 5 | 0 | 874 | 874 | 1753.3 | 1722.4 | 1722.4 |
| sub-PennEPI00091_ses-postimplant_task-clinical_run-10 | 40836.6 | 145 | 5 | 0 | 175 | 175 | 318.9 | 306.7 | 306.7 |
| sub-PennEPI00093_ses-postimplant_task-clinical_run-02 | 77334.3 | 102 | 102 | 0 | 712 | 712 | 2001.7 | 316.9 | 316.9 |
| sub-PennEPI00093_ses-postimplant_task-clinical_run-03 | 86360.6 | 102 | 1 | 0 | 13 | 13 | 39.1 | 39.1 | 39.1 |
| sub-PennEPI00093_ses-postimplant_task-clinical_run-04 | 86361.3 | 102 | 3 | 0 | 39 | 39 | 85.2 | 84.0 | 84.0 |
| sub-PennEPI00093_ses-postimplant_task-clinical_run-05 | 86368.9 | 102 | 1 | 0 | 19 | 19 | 46.1 | 46.1 | 46.1 |
| sub-PennEPI00093_ses-postimplant_task-clinical_run-06 | 86360.4 | 102 | 1 | 0 | 1 | 1 | 2.3 | 2.3 | 2.3 |
| sub-PennEPI00093_ses-postimplant_task-clinical_run-07 | 14078.2 | 102 | 14 | 0 | 107 | 107 | 624.6 | 425.3 | 425.3 |
| sub-PennEPI00093_ses-postimplant_task-clinical_run-08 | 72226.0 | 102 | 10 | 0 | 103 | 103 | 538.8 | 348.7 | 348.7 |
| sub-PennEPI00095_ses-postimplant_task-clinical_run-02 | 71101.8 | 129 | 129 | 0 | 563 | 563 | 1497.9 | 701.7 | 701.7 |
| sub-PennEPI00095_ses-postimplant_task-clinical_run-03 | 86361.7 | 129 | 5 | 0 | 835 | 835 | 2355.0 | 2320.3 | 2320.3 |
| sub-PennEPI00095_ses-postimplant_task-clinical_run-04 | 86351.9 | 129 | 6 | 0 | 1311 | 1311 | 2956.2 | 2926.1 | 2926.1 |
| sub-PennEPI00095_ses-postimplant_task-clinical_run-05 | 86362.1 | 129 | 5 | 0 | 1392 | 1392 | 2873.7 | 2852.1 | 2852.1 |
| sub-PennEPI00095_ses-postimplant_task-clinical_run-06 | 86356.3 | 129 | 8 | 0 | 790 | 790 | 1709.6 | 1693.0 | 1693.0 |
| sub-PennEPI00095_ses-postimplant_task-clinical_run-07 | 86355.5 | 129 | 7 | 0 | 349 | 349 | 793.1 | 793.1 | 793.1 |
| sub-PennEPI00095_ses-postimplant_task-clinical_run-08 | 86360.3 | 129 | 4 | 0 | 21 | 21 | 33.3 | 31.7 | 31.7 |
| sub-PennEPI00095_ses-postimplant_task-clinical_run-09 | 86360.9 | 129 | 8 | 0 | 325 | 325 | 617.2 | 615.7 | 615.7 |
| sub-PennEPI00095_ses-postimplant_task-clinical_run-10 | 86354.4 | 129 | 8 | 0 | 288 | 288 | 582.2 | 579.7 | 579.7 |
| sub-PennEPI00095_ses-postimplant_task-clinical_run-11 | 89960.4 | 129 | 7 | 0 | 66 | 66 | 118.5 | 118.5 | 118.5 |
| sub-PennEPI00095_ses-postimplant_task-clinical_run-12 | 85930.4 | 129 | 8 | 0 | 703 | 703 | 1427.7 | 1411.0 | 1411.0 |
| sub-PennEPI00095_ses-postimplant_task-clinical_run-13 | 86361.8 | 129 | 10 | 0 | 2617 | 2617 | 5409.4 | 5376.2 | 5376.2 |
| sub-PennEPI00095_ses-postimplant_task-clinical_run-14 | 17126.2 | 129 | 4 | 0 | 322 | 322 | 632.9 | 582.1 | 582.1 |
| sub-PennEPI00096_ses-postimplant_task-clinical_run-02 | 452.8 | 68 | 2 | 2 | 2 | 0 | 905.5 | 452.8 | 0.0 |
| sub-PennEPI00096_ses-postimplant_task-clinical_run-03 | 30.7 | 68 | 2 | 2 | 2 | 0 | 61.4 | 30.7 | 0.0 |
| sub-PennEPI00096_ses-postimplant_task-clinical_run-04 | 59259.0 | 68 | 68 | 2 | 293 | 291 | 119770.1 | 59259.0 | 213.2 |
| sub-PennEPI00096_ses-postimplant_task-clinical_run-05 | 86369.0 | 68 | 13 | 2 | 19 | 17 | 172783.2 | 86369.0 | 36.8 |
| sub-PennEPI00096_ses-postimplant_task-clinical_run-06 | 86367.0 | 68 | 4 | 2 | 6 | 4 | 172739.4 | 86367.0 | 5.4 |
| sub-PennEPI00096_ses-postimplant_task-clinical_run-07 | 86368.7 | 68 | 3 | 2 | 5 | 3 | 172743.5 | 86368.7 | 6.1 |
| sub-PennEPI00096_ses-postimplant_task-clinical_run-08 | 86368.2 | 68 | 4 | 0 | 8 | 8 | 40751.9 | 20379.6 | 20379.6 |
| sub-PennEPI00096_ses-postimplant_task-clinical_run-09 | 86368.4 | 68 | 65 | 0 | 451 | 451 | 1898.5 | 207.9 | 207.9 |
| sub-PennEPI00096_ses-postimplant_task-clinical_run-10 | 27005.6 | 68 | 2 | 0 | 11 | 11 | 25.1 | 25.1 | 25.1 |
| sub-PennEPI00096_ses-postimplant_task-clinical_run-11 | 59356.8 | 68 | 21 | 0 | 100 | 100 | 435.6 | 313.9 | 313.9 |
| sub-PennEPI00098_ses-postimplant_task-clinical_run-02 | 69434.6 | 186 | 182 | 0 | 520 | 520 | 37481.3 | 2784.0 | 2784.0 |
| sub-PennEPI00098_ses-postimplant_task-clinical_run-03 | 86352.9 | 186 | 183 | 0 | 739 | 739 | 3849.0 | 369.3 | 369.3 |
| sub-PennEPI00098_ses-postimplant_task-clinical_run-04 | 86355.9 | 186 | 10 | 0 | 193 | 193 | 434.9 | 415.7 | 415.7 |
| sub-PennEPI00098_ses-postimplant_task-clinical_run-05 | 86361.3 | 186 | 5 | 0 | 289 | 289 | 803.6 | 769.9 | 769.9 |
| sub-PennEPI00098_ses-postimplant_task-clinical_run-06 | 86357.1 | 186 | 7 | 0 | 885 | 885 | 1863.2 | 1797.9 | 1797.9 |
| sub-PennEPI00098_ses-postimplant_task-clinical_run-07 | 86355.1 | 186 | 183 | 0 | 911 | 911 | 3312.4 | 555.2 | 555.2 |
| sub-PennEPI00098_ses-postimplant_task-clinical_run-08 | 26561.9 | 186 | 4 | 0 | 138 | 138 | 292.4 | 280.5 | 280.5 |
| sub-PennEPI00099_ses-postimplant_task-clinical_run-02 | 70132.2 | 178 | 178 | 0 | 25504 | 25504 | 87656.3 | 3550.7 | 3550.7 |
| sub-PennEPI00099_ses-postimplant_task-clinical_run-03 | 86357.4 | 178 | 4 | 0 | 1382 | 1382 | 3519.9 | 3490.6 | 3490.6 |
| sub-PennEPI00099_ses-postimplant_task-clinical_run-04 | 86351.2 | 178 | 8 | 0 | 1438 | 1438 | 3576.3 | 3556.7 | 3556.7 |
| sub-PennEPI00099_ses-postimplant_task-clinical_run-05 | 3452.4 | 178 | 4 | 0 | 88 | 88 | 215.8 | 212.7 | 212.7 |
| sub-PennEPI00099_ses-postimplant_task-clinical_run-06 | 82760.3 | 178 | 7 | 0 | 1229 | 1229 | 3199.5 | 3154.6 | 3154.6 |
| sub-PennEPI00099_ses-postimplant_task-clinical_run-07 | 6201.6 | 178 | 2 | 0 | 89 | 89 | 238.6 | 227.9 | 227.9 |
| sub-PennEPI00099_ses-postimplant_task-clinical_run-08 | 79639.2 | 178 | 7 | 0 | 1357 | 1357 | 3396.2 | 3200.4 | 3200.4 |
| sub-PennEPI00099_ses-postimplant_task-clinical_run-09 | 86354.2 | 178 | 6 | 0 | 736 | 736 | 2017.7 | 1902.5 | 1902.5 |
| sub-PennEPI00099_ses-postimplant_task-clinical_run-10 | 25243.3 | 178 | 6 | 0 | 162 | 162 | 511.1 | 490.4 | 490.4 |
| sub-PennEPI00102_ses-postimplant_task-clinical_run-02 | 56940.3 | 202 | 201 | 0 | 828 | 828 | 2291.2 | 1228.6 | 1228.6 |
| sub-PennEPI00102_ses-postimplant_task-clinical_run-03 | 17452.8 | 202 | 1 | 0 | 81 | 81 | 215.9 | 215.9 | 215.9 |
| sub-PennEPI00102_ses-postimplant_task-clinical_run-04 | 68899.9 | 202 | 3 | 0 | 473 | 473 | 1107.1 | 1107.1 | 1107.1 |
| sub-PennEPI00102_ses-postimplant_task-clinical_run-05 | 86346.0 | 202 | 2 | 0 | 492 | 492 | 1037.0 | 1036.6 | 1036.6 |
| sub-PennEPI00102_ses-postimplant_task-clinical_run-06 | 86361.5 | 202 | 2 | 0 | 309 | 309 | 655.6 | 655.6 | 655.6 |
| sub-PennEPI00102_ses-postimplant_task-clinical_run-07 | 6221.9 | 202 | 1 | 0 | 16 | 16 | 54.9 | 54.9 | 54.9 |
| sub-PennEPI00102_ses-postimplant_task-clinical_run-09 | 79434.2 | 202 | 201 | 0 | 1279 | 1279 | 5221.5 | 663.3 | 663.3 |
| sub-PennEPI00102_ses-postimplant_task-clinical_run-10 | 86358.2 | 202 | 201 | 0 | 1857 | 1857 | 6689.9 | 734.4 | 734.4 |
| sub-PennEPI00102_ses-postimplant_task-clinical_run-11 | 32837.9 | 202 | 2 | 0 | 50 | 50 | 114.4 | 114.4 | 114.4 |
| sub-PennEPI00103_ses-postimplant_task-clinical_run-02 | 31883.8 | 110 | 108 | 0 | 348 | 348 | 598.4 | 176.8 | 176.8 |
| sub-PennEPI00103_ses-postimplant_task-clinical_run-05 | 86366.1 | 110 | 36 | 0 | 134 | 134 | 539.1 | 114.0 | 114.0 |
| sub-PennEPI00103_ses-postimplant_task-clinical_run-06 | 86352.7 | 110 | 3 | 0 | 6 | 6 | 11.9 | 11.9 | 11.9 |
| sub-PennEPI00103_ses-postimplant_task-clinical_run-07 | 86356.7 | 110 | 2 | 0 | 5 | 5 | 11.8 | 11.8 | 11.8 |
| sub-PennEPI00105_ses-postimplant_task-clinical_run-03 | 70998.6 | 132 | 75 | 0 | 138 | 138 | 291.6 | 198.0 | 198.0 |
| sub-PennEPI00105_ses-postimplant_task-clinical_run-04 | 86362.7 | 132 | 45 | 0 | 164 | 164 | 331.7 | 60.8 | 60.8 |
| sub-PennEPI00105_ses-postimplant_task-clinical_run-05 | 86365.6 | 132 | 4 | 0 | 30 | 30 | 58.6 | 47.9 | 47.9 |
| sub-PennEPI00105_ses-postimplant_task-clinical_run-06 | 86367.1 | 132 | 4 | 0 | 15 | 15 | 41.1 | 35.5 | 35.5 |
| sub-PennEPI00105_ses-postimplant_task-clinical_run-07 | 86361.0 | 132 | 2 | 0 | 75 | 75 | 171.7 | 171.7 | 171.7 |
| sub-PennEPI00105_ses-postimplant_task-clinical_run-08 | 86365.7 | 132 | 51 | 0 | 453 | 453 | 1050.1 | 748.0 | 748.0 |
| sub-PennEPI00105_ses-postimplant_task-clinical_run-09 | 86361.6 | 132 | 132 | 0 | 474 | 474 | 1015.6 | 832.5 | 832.5 |
| sub-PennEPI00105_ses-postimplant_task-clinical_run-10 | 86365.0 | 132 | 127 | 0 | 350 | 350 | 601.6 | 257.2 | 257.2 |
| sub-PennEPI00105_ses-postimplant_task-clinical_run-11 | 86363.9 | 132 | 4 | 0 | 227 | 227 | 341.3 | 340.3 | 340.3 |
| sub-PennEPI00105_ses-postimplant_task-clinical_run-12 | 86365.3 | 132 | 3 | 0 | 405 | 405 | 622.2 | 622.2 | 622.2 |
| sub-PennEPI00105_ses-postimplant_task-clinical_run-13 | 86362.0 | 132 | 3 | 0 | 2240 | 2240 | 3821.2 | 3816.6 | 3816.6 |
| sub-PennEPI00105_ses-postimplant_task-clinical_run-14 | 86362.1 | 132 | 4 | 0 | 1182 | 1182 | 2108.9 | 2080.5 | 2080.5 |
| sub-PennEPI00105_ses-postimplant_task-clinical_run-15 | 86368.0 | 132 | 41 | 0 | 1272 | 1272 | 2696.4 | 2380.7 | 2380.7 |
| sub-PennEPI00105_ses-postimplant_task-clinical_run-16 | 3072.7 | 132 | 39 | 0 | 60 | 60 | 116.1 | 64.4 | 64.4 |
| sub-PennEPI00106_ses-postimplant_task-clinical_run-02 | 15029.6 | 183 | 183 | 0 | 1020 | 1020 | 2321.0 | 987.8 | 987.8 |
| sub-PennEPI00106_ses-postimplant_task-clinical_run-04 | 48551.2 | 183 | 7 | 0 | 601 | 601 | 1509.9 | 1259.9 | 1259.9 |
| sub-PennEPI00106_ses-postimplant_task-clinical_run-05 | 83158.8 | 183 | 11 | 0 | 1015 | 1015 | 2113.4 | 1818.4 | 1818.4 |
| sub-PennEPI00106_ses-postimplant_task-clinical_run-06 | 86361.9 | 183 | 12 | 0 | 1751 | 1751 | 3969.4 | 3761.6 | 3761.6 |
| sub-PennEPI00106_ses-postimplant_task-clinical_run-07 | 86340.7 | 183 | 15 | 0 | 5311 | 5311 | 10963.4 | 9658.5 | 9658.5 |
| sub-PennEPI00106_ses-postimplant_task-clinical_run-08 | 86359.8 | 183 | 17 | 0 | 4648 | 4648 | 8361.0 | 7951.2 | 7951.2 |
| sub-PennEPI00106_ses-postimplant_task-clinical_run-09 | 86331.9 | 183 | 18 | 0 | 5015 | 5015 | 10789.6 | 10604.3 | 10604.3 |
| sub-PennEPI00106_ses-postimplant_task-clinical_run-10 | 86355.2 | 183 | 19 | 0 | 4556 | 4556 | 10191.9 | 9886.2 | 9886.2 |
| sub-PennEPI00106_ses-postimplant_task-clinical_run-11 | 86349.0 | 183 | 41 | 0 | 6447 | 6447 | 14448.1 | 13068.5 | 13068.5 |
| sub-PennEPI00106_ses-postimplant_task-clinical_run-12 | 14622.9 | 183 | 13 | 0 | 841 | 841 | 1767.4 | 1653.8 | 1653.8 |
| sub-PennEPI00107_ses-postimplant_task-clinical_run-02 | 63658.6 | 126 | 126 | 0 | 808 | 808 | 1899.2 | 1370.5 | 1370.5 |
| sub-PennEPI00107_ses-postimplant_task-clinical_run-03 | 86355.1 | 126 | 125 | 0 | 1861 | 1861 | 4611.8 | 2685.3 | 2685.3 |
| sub-PennEPI00107_ses-postimplant_task-clinical_run-04 | 86361.2 | 126 | 8 | 0 | 901 | 901 | 1927.7 | 1859.7 | 1859.7 |
| sub-PennEPI00107_ses-postimplant_task-clinical_run-05 | 86352.0 | 126 | 7 | 0 | 1369 | 1369 | 3045.3 | 2966.4 | 2966.4 |
| sub-PennEPI00107_ses-postimplant_task-clinical_run-06 | 86358.9 | 126 | 16 | 0 | 1429 | 1429 | 3097.7 | 2995.6 | 2995.6 |
| sub-PennEPI00107_ses-postimplant_task-clinical_run-07 | 12792.2 | 126 | 8 | 0 | 143 | 143 | 386.5 | 379.3 | 379.3 |
| sub-PennEPI00107_ses-postimplant_task-clinical_run-10 | 72243.2 | 126 | 16 | 0 | 614 | 614 | 1779.8 | 1653.0 | 1653.0 |
| sub-PennEPI00107_ses-postimplant_task-clinical_run-11 | 5999.0 | 126 | 33 | 0 | 172 | 172 | 412.0 | 359.7 | 359.7 |
| sub-PennEPI00107_ses-postimplant_task-clinical_run-12 | 12.7 | 126 | 1 | 1 | 1 | 0 | 2.3 | 2.3 | 0.0 |
| sub-PennEPI00108_ses-postimplant_task-clinical_run-02 | 70770.6 | 186 | 186 | 0 | 479 | 479 | 1200.6 | 345.1 | 345.1 |
| sub-PennEPI00108_ses-postimplant_task-clinical_run-03 | 86368.5 | 186 | 5 | 0 | 2181 | 2181 | 6113.5 | 6087.0 | 6087.0 |
| sub-PennEPI00108_ses-postimplant_task-clinical_run-04 | 46804.9 | 186 | 5 | 0 | 2177 | 2177 | 6180.4 | 6140.7 | 6140.7 |
| sub-PennEPI00108_ses-postimplant_task-clinical_run-07 | 1981.9 | 186 | 1 | 0 | 13 | 13 | 24.5 | 24.5 | 24.5 |
| sub-PennEPI00108_ses-postimplant_task-clinical_run-08 | 37069.2 | 186 | 5 | 0 | 238 | 238 | 537.3 | 530.0 | 530.0 |
| sub-PennEPI00108_ses-postimplant_task-clinical_run-09 | 86369.8 | 186 | 4 | 0 | 594 | 594 | 1531.7 | 1467.1 | 1467.1 |
| sub-PennEPI00108_ses-postimplant_task-clinical_run-10 | 89669.2 | 186 | 3 | 0 | 1560 | 1560 | 3736.6 | 3535.6 | 3535.6 |
| sub-PennEPI00108_ses-postimplant_task-clinical_run-11 | 76481.2 | 186 | 4 | 0 | 913 | 913 | 2211.6 | 2170.1 | 2170.1 |
| sub-PennEPI00108_ses-postimplant_task-clinical_run-12 | 29428.7 | 186 | 3 | 0 | 210 | 210 | 527.9 | 492.0 | 492.0 |
| sub-PennEPI00108_ses-postimplant_task-clinical_run-13 | 6984.1 | 186 | 4 | 0 | 32 | 32 | 73.4 | 70.9 | 70.9 |
| sub-PennEPI00108_ses-postimplant_task-clinical_run-16 | 55526.6 | 186 | 6 | 0 | 375 | 375 | 912.7 | 890.6 | 890.6 |
| sub-PennEPI00108_ses-postimplant_task-clinical_run-17 | 78305.3 | 186 | 5 | 0 | 387 | 387 | 803.0 | 799.0 | 799.0 |
| sub-PennEPI00108_ses-postimplant_task-clinical_run-18 | 21046.0 | 186 | 4 | 0 | 166 | 166 | 337.8 | 337.8 | 337.8 |
| sub-PennEPI00108_ses-postimplant_task-clinical_run-19 | 65231.8 | 186 | 42 | 0 | 937 | 937 | 2753.0 | 2167.4 | 2167.4 |
| sub-PennEPI00108_ses-postimplant_task-clinical_run-20 | 44888.1 | 186 | 11 | 0 | 139 | 139 | 461.3 | 353.5 | 353.5 |
| sub-PennEPI00108_ses-postimplant_task-clinical_run-21 | 41319.9 | 186 | 3 | 0 | 177 | 177 | 366.1 | 361.8 | 361.8 |
| sub-PennEPI00108_ses-postimplant_task-clinical_run-22 | 86358.2 | 186 | 7 | 0 | 984 | 984 | 2138.8 | 2101.4 | 2101.4 |
| sub-PennEPI00108_ses-postimplant_task-clinical_run-23 | 86378.1 | 186 | 10 | 0 | 841 | 841 | 1539.9 | 1492.2 | 1492.2 |
| sub-PennEPI00108_ses-postimplant_task-clinical_run-24 | 8841.8 | 186 | 4 | 0 | 75 | 75 | 144.1 | 139.6 | 139.6 |
| sub-PennEPI00110_ses-postimplant_task-clinical_run-02 | 69824.3 | 126 | 126 | 0 | 6367 | 6367 | 12708.3 | 2649.8 | 2649.8 |
| sub-PennEPI00110_ses-postimplant_task-clinical_run-03 | 86383.2 | 126 | 36 | 0 | 1263 | 1263 | 3150.1 | 2685.7 | 2685.7 |
| sub-PennEPI00110_ses-postimplant_task-clinical_run-04 | 86378.3 | 126 | 4 | 0 | 2070 | 2070 | 4017.3 | 4012.0 | 4012.0 |
| sub-PennEPI00110_ses-postimplant_task-clinical_run-05 | 86383.2 | 126 | 7 | 0 | 3133 | 3133 | 6629.1 | 6590.8 | 6590.8 |
| sub-PennEPI00110_ses-postimplant_task-clinical_run-06 | 42527.0 | 126 | 7 | 0 | 1465 | 1465 | 3328.8 | 3290.4 | 3290.4 |
| sub-PennEPI00110_ses-postimplant_task-clinical_run-07 | 1500.5 | 126 | 2 | 0 | 17 | 17 | 39.1 | 39.1 | 39.1 |
| sub-PennEPI00110_ses-postimplant_task-clinical_run-08 | 31253.5 | 126 | 5 | 0 | 536 | 536 | 1264.4 | 1241.9 | 1241.9 |
| sub-PennEPI00110_ses-postimplant_task-clinical_run-09 | 22613.3 | 126 | 32 | 0 | 1436 | 1436 | 3415.7 | 3127.4 | 3127.4 |
| sub-PennEPI00110_ses-postimplant_task-clinical_run-10 | 63675.8 | 126 | 33 | 0 | 3545 | 3545 | 7888.9 | 7416.1 | 7416.1 |
| sub-PennEPI00110_ses-postimplant_task-clinical_run-11 | 5522.2 | 126 | 4 | 0 | 212 | 212 | 473.4 | 452.7 | 452.7 |
| sub-PennEPI00113_ses-postimplant_task-clinical_run-02 | 16896.7 | 226 | 226 | 0 | 1462 | 1462 | 3218.2 | 518.8 | 518.8 |
| sub-PennEPI00113_ses-postimplant_task-clinical_run-03 | 43698.2 | 226 | 5 | 0 | 219 | 219 | 469.9 | 465.4 | 465.4 |
| sub-PennEPI00113_ses-postimplant_task-clinical_run-04 | 86379.9 | 226 | 8 | 0 | 2704 | 2704 | 5494.4 | 5437.5 | 5437.5 |
| sub-PennEPI00113_ses-postimplant_task-clinical_run-05 | 86380.4 | 226 | 11 | 0 | 2114 | 2114 | 4478.2 | 4369.3 | 4369.3 |
| sub-PennEPI00113_ses-postimplant_task-clinical_run-06 | 86358.8 | 226 | 6 | 0 | 3220 | 3220 | 6834.5 | 6708.6 | 6708.6 |
| sub-PennEPI00113_ses-postimplant_task-clinical_run-07 | 86375.9 | 226 | 93 | 0 | 5441 | 5441 | 12282.0 | 10511.4 | 10511.4 |
| sub-PennEPI00113_ses-postimplant_task-clinical_run-08 | 86374.5 | 226 | 33 | 0 | 4874 | 4874 | 10007.0 | 7916.0 | 7916.0 |
| sub-PennEPI00113_ses-postimplant_task-clinical_run-09 | 19211.6 | 226 | 8 | 0 | 1262 | 1262 | 2507.7 | 2323.8 | 2323.8 |
| sub-PennEPI00125_ses-postimplant_task-clinical_run-03 | 69479.1 | 154 | 144 | 0 | 644 | 644 | 1870.8 | 1248.7 | 1248.7 |
| sub-PennEPI00125_ses-postimplant_task-clinical_run-04 | 86373.0 | 154 | 11 | 0 | 828 | 828 | 2405.3 | 2364.6 | 2364.6 |
| sub-PennEPI00125_ses-postimplant_task-clinical_run-05 | 86376.0 | 154 | 10 | 0 | 1246 | 1246 | 2800.6 | 2646.2 | 2646.2 |
| sub-PennEPI00125_ses-postimplant_task-clinical_run-06 | 76039.2 | 154 | 152 | 0 | 3380 | 3380 | 8919.5 | 5162.2 | 5162.2 |
| sub-PennEPI00125_ses-postimplant_task-clinical_run-07 | 50401.2 | 154 | 10 | 0 | 1586 | 1586 | 4426.8 | 3982.4 | 3982.4 |
| sub-PennEPI00125_ses-postimplant_task-clinical_run-08 | 86373.2 | 154 | 10 | 0 | 3312 | 3312 | 7259.3 | 6314.6 | 6314.6 |
| sub-PennEPI00125_ses-postimplant_task-clinical_run-09 | 86371.7 | 154 | 8 | 0 | 1729 | 1729 | 3766.7 | 3544.8 | 3544.8 |
| sub-PennEPI00125_ses-postimplant_task-clinical_run-10 | 86366.8 | 154 | 17 | 0 | 1832 | 1832 | 3754.3 | 3448.8 | 3448.8 |
| sub-PennEPI00127_ses-postimplant_task-clinical_run-02 | 8390.5 | 186 | 43 | 0 | 43 | 43 | 133606.5 | 3107.1 | 3107.1 |
| sub-PennEPI00127_ses-postimplant_task-clinical_run-03 | 27123.9 | 186 | 186 | 0 | 1184 | 1184 | 2635.3 | 1337.9 | 1337.9 |
| sub-PennEPI00127_ses-postimplant_task-clinical_run-04 | 32458.7 | 186 | 5 | 0 | 725 | 725 | 1995.9 | 1836.4 | 1836.4 |
| sub-PennEPI00127_ses-postimplant_task-clinical_run-05 | 86379.7 | 186 | 40 | 0 | 2019 | 2019 | 5371.7 | 4976.0 | 4976.0 |
| sub-PennEPI00127_ses-postimplant_task-clinical_run-06 | 86373.6 | 186 | 9 | 0 | 3256 | 3256 | 7662.7 | 6881.4 | 6881.4 |
| sub-PennEPI00127_ses-postimplant_task-clinical_run-07 | 86373.7 | 186 | 11 | 0 | 4038 | 4038 | 9207.7 | 8138.9 | 8138.9 |
| sub-PennEPI00127_ses-postimplant_task-clinical_run-08 | 18166.9 | 186 | 9 | 0 | 903 | 903 | 2066.1 | 1859.4 | 1859.4 |
| sub-PennEPI00127_ses-postimplant_task-clinical_run-09 | 65962.5 | 186 | 13 | 0 | 3982 | 3982 | 9254.2 | 8352.3 | 8352.3 |
| sub-PennEPI00127_ses-postimplant_task-clinical_run-10 | 86378.5 | 186 | 18 | 0 | 3577 | 3577 | 8322.7 | 7175.0 | 7175.0 |
| sub-PennEPI00127_ses-postimplant_task-clinical_run-11 | 86366.0 | 186 | 16 | 0 | 3689 | 3689 | 7837.1 | 6896.5 | 6896.5 |
| sub-PennEPI00127_ses-postimplant_task-clinical_run-12 | 21253.5 | 186 | 43 | 0 | 1101 | 1101 | 2778.8 | 2182.5 | 2182.5 |
| sub-PennEPI00127_ses-postimplant_task-clinical_run-13 | 61605.5 | 186 | 12 | 0 | 1421 | 1421 | 3203.9 | 2893.8 | 2893.8 |
| sub-PennEPI00128_ses-postimplant_task-clinical_run-02 | 67619.9 | 234 | 68 | 0 | 154 | 154 | 390.2 | 361.5 | 361.5 |
| sub-PennEPI00128_ses-postimplant_task-clinical_run-03 | 43201.5 | 234 | 2 | 0 | 4 | 4 | 22.9 | 22.9 | 22.9 |
| sub-PennEPI00128_ses-postimplant_task-clinical_run-04 | 42856.8 | 234 | 2 | 0 | 29 | 29 | 110.9 | 110.9 | 110.9 |
| sub-PennEPI00128_ses-postimplant_task-clinical_run-05 | 86379.8 | 234 | 3 | 0 | 16 | 16 | 47.1 | 47.1 | 47.1 |
| sub-PennEPI00128_ses-postimplant_task-clinical_run-06 | 86381.4 | 234 | 1 | 0 | 11 | 11 | 21.8 | 21.8 | 21.8 |
| sub-PennEPI00128_ses-postimplant_task-clinical_run-07 | 86379.1 | 234 | 2 | 0 | 35 | 35 | 79.0 | 79.0 | 79.0 |
| sub-PennEPI00128_ses-postimplant_task-clinical_run-08 | 86378.7 | 234 | 1 | 0 | 110 | 110 | 261.7 | 261.7 | 261.7 |
| sub-PennEPI00128_ses-postimplant_task-clinical_run-09 | 1479.1 | 234 | 1 | 0 | 2 | 2 | 3.9 | 3.9 | 3.9 |
| sub-PennEPI00129_ses-postimplant_task-clinical_run-02 | 69653.5 | 154 | 154 | 0 | 4346 | 4346 | 16989.5 | 982.5 | 982.5 |
| sub-PennEPI00129_ses-postimplant_task-clinical_run-03 | 86364.9 | 154 | 5 | 0 | 141 | 141 | 311.3 | 303.1 | 303.1 |
| sub-PennEPI00129_ses-postimplant_task-clinical_run-04 | 86369.3 | 154 | 6 | 0 | 411 | 411 | 721.6 | 715.1 | 715.1 |
| sub-PennEPI00129_ses-postimplant_task-clinical_run-05 | 86374.1 | 154 | 8 | 0 | 352 | 352 | 592.4 | 574.1 | 574.1 |
| sub-PennEPI00129_ses-postimplant_task-clinical_run-06 | 86379.7 | 154 | 8 | 0 | 285 | 285 | 634.6 | 604.3 | 604.3 |
| sub-PennEPI00129_ses-postimplant_task-clinical_run-07 | 86376.3 | 154 | 154 | 0 | 598 | 598 | 1885.8 | 607.6 | 607.6 |
| sub-PennEPI00129_ses-postimplant_task-clinical_run-08 | 86373.7 | 154 | 5 | 0 | 421 | 421 | 886.0 | 877.8 | 877.8 |
| sub-PennEPI00129_ses-postimplant_task-clinical_run-09 | 86378.1 | 154 | 10 | 0 | 1063 | 1063 | 2066.7 | 2042.4 | 2042.4 |
| sub-PennEPI00129_ses-postimplant_task-clinical_run-10 | 86376.1 | 154 | 8 | 0 | 673 | 673 | 1465.4 | 1448.4 | 1448.4 |
| sub-PennEPI00129_ses-postimplant_task-clinical_run-11 | 86379.3 | 154 | 8 | 0 | 566 | 566 | 1295.2 | 1275.1 | 1275.1 |
| sub-PennEPI00129_ses-postimplant_task-clinical_run-12 | 89392.9 | 154 | 11 | 0 | 818 | 818 | 1943.2 | 1923.8 | 1923.8 |
| sub-PennEPI00129_ses-postimplant_task-clinical_run-13 | 78400.3 | 154 | 11 | 0 | 2191 | 2191 | 4641.4 | 4596.4 | 4596.4 |
| sub-PennEPI00129_ses-postimplant_task-clinical_run-14 | 86379.6 | 154 | 8 | 0 | 933 | 933 | 2804.8 | 2757.4 | 2757.4 |
| sub-PennEPI00129_ses-postimplant_task-clinical_run-15 | 86376.0 | 154 | 10 | 0 | 1981 | 1981 | 5844.2 | 5742.2 | 5742.2 |
| sub-PennEPI00129_ses-postimplant_task-clinical_run-16 | 86378.5 | 154 | 10 | 0 | 1259 | 1259 | 3416.4 | 3352.5 | 3352.5 |
| sub-PennEPI00129_ses-postimplant_task-clinical_run-17 | 86367.3 | 154 | 11 | 0 | 434 | 434 | 1172.2 | 1107.9 | 1107.9 |
| sub-PennEPI00129_ses-postimplant_task-clinical_run-18 | 86363.8 | 154 | 11 | 0 | 316 | 316 | 836.9 | 816.6 | 816.6 |
| sub-PennEPI00129_ses-postimplant_task-clinical_run-19 | 86380.5 | 154 | 13 | 0 | 785 | 785 | 1814.7 | 1759.7 | 1759.7 |
| sub-PennEPI00129_ses-postimplant_task-clinical_run-20 | 9418.4 | 154 | 6 | 0 | 139 | 139 | 329.8 | 318.0 | 318.0 |
| sub-PennEPI00129_ses-postimplant_task-clinical_run-22 | 1416.5 | 154 | 3 | 0 | 33 | 33 | 55.7 | 55.7 | 55.7 |
| sub-PennEPI00129_ses-postimplant_task-clinical_run-23 | 75454.6 | 154 | 11 | 0 | 466 | 466 | 969.7 | 937.1 | 937.1 |
| sub-PennEPI00129_ses-postimplant_task-clinical_run-24 | 86377.6 | 154 | 12 | 0 | 944 | 944 | 2335.2 | 2293.8 | 2293.8 |
| sub-PennEPI00129_ses-postimplant_task-clinical_run-25 | 86378.1 | 154 | 12 | 0 | 1303 | 1303 | 2707.5 | 2651.3 | 2651.3 |
| sub-PennEPI00129_ses-postimplant_task-clinical_run-26 | 7130.5 | 154 | 5 | 0 | 123 | 123 | 246.9 | 234.6 | 234.6 |
| sub-PennEPI00130_ses-postimplant_task-clinical_run-03 | 22608.2 | 162 | 162 | 0 | 638 | 638 | 1972.2 | 615.3 | 615.3 |
| sub-PennEPI00130_ses-postimplant_task-clinical_run-04 | 50369.8 | 162 | 3 | 0 | 336 | 336 | 1005.4 | 946.0 | 946.0 |
| sub-PennEPI00130_ses-postimplant_task-clinical_run-05 | 86381.9 | 162 | 14 | 0 | 347 | 347 | 1222.3 | 1150.8 | 1150.8 |
| sub-PennEPI00130_ses-postimplant_task-clinical_run-06 | 86372.6 | 162 | 5 | 0 | 355 | 355 | 1139.9 | 1096.3 | 1096.3 |
| sub-PennEPI00130_ses-postimplant_task-clinical_run-07 | 86384.6 | 162 | 3 | 0 | 337 | 337 | 1130.3 | 1125.1 | 1125.1 |
| sub-PennEPI00130_ses-postimplant_task-clinical_run-08 | 86380.4 | 162 | 6 | 0 | 419 | 419 | 1275.0 | 1261.1 | 1261.1 |
| sub-PennEPI00130_ses-postimplant_task-clinical_run-09 | 86380.9 | 162 | 162 | 0 | 931 | 931 | 2416.6 | 1826.9 | 1826.9 |
| sub-PennEPI00130_ses-postimplant_task-clinical_run-10 | 2271.3 | 162 | 3 | 0 | 88 | 88 | 227.8 | 218.2 | 218.2 |
| sub-PennEPI00131_ses-postimplant_task-clinical_run-05 | 86383.5 | 110 | 110 | 0 | 1357 | 1357 | 3192.6 | 818.9 | 818.9 |
| sub-PennEPI00131_ses-postimplant_task-clinical_run-07 | 70903.4 | 110 | 1 | 0 | 6 | 6 | 33.3 | 33.3 | 33.3 |
| sub-PennEPI00131_ses-postimplant_task-clinical_run-08 | 86381.9 | 110 | 1 | 0 | 17 | 17 | 77.2 | 77.2 | 77.2 |
| sub-PennEPI00131_ses-postimplant_task-clinical_run-09 | 86384.0 | 110 | 5 | 0 | 126 | 126 | 388.1 | 379.2 | 379.2 |
| sub-PennEPI00131_ses-postimplant_task-clinical_run-10 | 86381.3 | 110 | 4 | 0 | 46 | 46 | 71.2 | 67.0 | 67.0 |
| sub-PennEPI00131_ses-postimplant_task-clinical_run-11 | 86381.8 | 110 | 3 | 0 | 427 | 427 | 899.7 | 877.5 | 877.5 |
| sub-PennEPI00131_ses-postimplant_task-clinical_run-12 | 86376.3 | 110 | 5 | 0 | 833 | 833 | 1826.0 | 1815.1 | 1815.1 |
| sub-PennEPI00131_ses-postimplant_task-clinical_run-13 | 2300.0 | 110 | 1 | 0 | 112 | 112 | 260.5 | 260.5 | 260.5 |
| sub-PennEPI00134_ses-postimplant_task-clinical_run-02 | 943.2 | 192 | 38 | 2 | 38 | 36 | 14521.6 | 943.2 | 351.0 |
| sub-PennEPI00134_ses-postimplant_task-clinical_run-03 | 2733.8 | 192 | 2 | 0 | 2 | 2 | 236.9 | 118.5 | 118.5 |
| sub-PennEPI00134_ses-postimplant_task-clinical_run-04 | 63143.9 | 192 | 162 | 0 | 496 | 496 | 1336.4 | 867.1 | 867.1 |
| sub-PennEPI00134_ses-postimplant_task-clinical_run-05 | 86379.2 | 192 | 45 | 0 | 188 | 188 | 602.9 | 545.2 | 545.2 |
| sub-PennEPI00134_ses-postimplant_task-clinical_run-06 | 86384.8 | 192 | 2 | 0 | 148 | 148 | 499.7 | 499.7 | 499.7 |
| sub-PennEPI00134_ses-postimplant_task-clinical_run-07 | 86379.1 | 192 | 3 | 0 | 60 | 60 | 159.1 | 159.1 | 159.1 |
| sub-PennEPI00134_ses-postimplant_task-clinical_run-08 | 4448.7 | 192 | 1 | 0 | 1 | 1 | 3.4 | 3.4 | 3.4 |
| sub-PennEPI00134_ses-postimplant_task-clinical_run-09 | 81362.1 | 192 | 1 | 0 | 3 | 3 | 4.0 | 4.0 | 4.0 |
| sub-PennEPI00134_ses-postimplant_task-clinical_run-10 | 86377.5 | 192 | 5 | 0 | 845 | 845 | 1994.6 | 1993.8 | 1993.8 |
| sub-PennEPI00134_ses-postimplant_task-clinical_run-11 | 86376.6 | 192 | 3 | 0 | 300 | 300 | 772.6 | 770.5 | 770.5 |
| sub-PennEPI00134_ses-postimplant_task-clinical_run-12 | 86383.1 | 192 | 191 | 0 | 905 | 905 | 1589.1 | 556.0 | 556.0 |
| sub-PennEPI00134_ses-postimplant_task-clinical_run-13 | 3985.8 | 192 | 2 | 0 | 13 | 13 | 34.3 | 34.3 | 34.3 |
| sub-PennEPI00134_ses-postimplant_task-clinical_run-14 | 82378.2 | 192 | 5 | 0 | 368 | 368 | 962.7 | 959.9 | 959.9 |
| sub-PennEPI00134_ses-postimplant_task-clinical_run-15 | 86386.1 | 192 | 5 | 0 | 312 | 312 | 824.0 | 817.3 | 817.3 |
| sub-PennEPI00134_ses-postimplant_task-clinical_run-16 | 86385.4 | 192 | 5 | 0 | 444 | 444 | 1034.8 | 1025.8 | 1025.8 |
| sub-PennEPI00134_ses-postimplant_task-clinical_run-17 | 86374.9 | 192 | 5 | 0 | 672 | 672 | 1589.2 | 1550.6 | 1550.6 |
| sub-PennEPI00134_ses-postimplant_task-clinical_run-18 | 86379.5 | 192 | 133 | 0 | 1741 | 1741 | 3327.3 | 2743.7 | 2743.7 |
| sub-PennEPI00134_ses-postimplant_task-clinical_run-19 | 86379.9 | 192 | 192 | 0 | 13253 | 13253 | 22708.3 | 1319.0 | 1319.0 |
| sub-PennEPI00134_ses-postimplant_task-clinical_run-20 | 86379.4 | 192 | 192 | 0 | 3727 | 3727 | 10646.7 | 705.0 | 705.0 |
| sub-PennEPI00134_ses-postimplant_task-clinical_run-21 | 86385.5 | 192 | 3 | 0 | 537 | 537 | 1251.7 | 1251.7 | 1251.7 |
| sub-PennEPI00134_ses-postimplant_task-clinical_run-22 | 86375.3 | 192 | 192 | 0 | 2068 | 2068 | 5488.4 | 1625.2 | 1625.2 |
| sub-PennEPI00134_ses-postimplant_task-clinical_run-23 | 86380.8 | 192 | 191 | 0 | 1440 | 1440 | 2940.2 | 1595.1 | 1595.1 |
| sub-PennEPI00134_ses-postimplant_task-clinical_run-24 | 86381.7 | 192 | 192 | 0 | 1225 | 1225 | 2626.4 | 1177.3 | 1177.3 |
| sub-PennEPI00134_ses-postimplant_task-clinical_run-25 | 15998.5 | 192 | 11 | 0 | 45 | 45 | 114.1 | 109.4 | 109.4 |
| sub-PennEPI00135_ses-postimplant_task-clinical_run-02 | 57866.2 | 151 | 151 | 0 | 362 | 362 | 943.6 | 384.1 | 384.1 |
| sub-PennEPI00135_ses-postimplant_task-clinical_run-03 | 86382.1 | 151 | 4 | 0 | 56 | 56 | 129.3 | 127.3 | 127.3 |
| sub-PennEPI00135_ses-postimplant_task-clinical_run-04 | 86380.6 | 151 | 4 | 0 | 65 | 65 | 123.5 | 121.1 | 121.1 |
| sub-PennEPI00135_ses-postimplant_task-clinical_run-05 | 86385.2 | 151 | 7 | 0 | 54 | 54 | 95.0 | 86.3 | 86.3 |
| sub-PennEPI00135_ses-postimplant_task-clinical_run-06 | 86382.2 | 151 | 7 | 0 | 98 | 98 | 172.7 | 145.9 | 145.9 |
| sub-PennEPI00135_ses-postimplant_task-clinical_run-07 | 86383.7 | 151 | 144 | 0 | 7429 | 7429 | 21278.1 | 332.4 | 332.4 |
| sub-PennEPI00135_ses-postimplant_task-clinical_run-08 | 66519.6 | 151 | 18 | 0 | 141 | 141 | 266.9 | 222.1 | 222.1 |
| sub-PennEPI00135_ses-postimplant_task-clinical_run-11 | 369.0 | 151 | 2 | 0 | 3 | 3 | 5.8 | 5.8 | 5.8 |
| sub-PennEPI00135_ses-postimplant_task-clinical_run-13 | 20011.2 | 151 | 15 | 0 | 40 | 40 | 88.1 | 49.4 | 49.4 |
| sub-PennEPI00135_ses-postimplant_task-clinical_run-14 | 85090.9 | 151 | 8 | 0 | 415 | 415 | 652.7 | 639.6 | 639.6 |
| sub-PennEPI00135_ses-postimplant_task-clinical_run-15 | 86382.3 | 151 | 13 | 0 | 743 | 743 | 1450.3 | 1406.6 | 1406.6 |
| sub-PennEPI00135_ses-postimplant_task-clinical_run-16 | 86382.1 | 151 | 14 | 0 | 1472 | 1472 | 2805.2 | 2657.8 | 2657.8 |
| sub-PennEPI00135_ses-postimplant_task-clinical_run-17 | 86382.5 | 151 | 15 | 0 | 1053 | 1053 | 2018.1 | 1933.3 | 1933.3 |
| sub-PennEPI00136_ses-postimplant_task-clinical_run-02 | 70803.1 | 181 | 132 | 0 | 372 | 372 | 33978.5 | 8591.4 | 8591.4 |
| sub-PennEPI00136_ses-postimplant_task-clinical_run-03 | 86376.9 | 181 | 6 | 0 | 660 | 660 | 1629.3 | 1554.6 | 1554.6 |
| sub-PennEPI00136_ses-postimplant_task-clinical_run-04 | 86383.2 | 181 | 4 | 0 | 473 | 473 | 1113.8 | 1079.0 | 1079.0 |
| sub-PennEPI00136_ses-postimplant_task-clinical_run-05 | 86379.1 | 181 | 5 | 0 | 359 | 359 | 772.0 | 767.5 | 767.5 |
| sub-PennEPI00136_ses-postimplant_task-clinical_run-06 | 16808.0 | 181 | 3 | 0 | 45 | 45 | 106.3 | 106.3 | 106.3 |
| sub-PennEPI00136_ses-postimplant_task-clinical_run-07 | 68914.6 | 181 | 8 | 0 | 478 | 478 | 1079.1 | 1042.2 | 1042.2 |
| sub-PennEPI00136_ses-postimplant_task-clinical_run-08 | 86379.7 | 181 | 11 | 0 | 801 | 801 | 1604.5 | 1421.1 | 1421.1 |
| sub-PennEPI00136_ses-postimplant_task-clinical_run-09 | 23129.7 | 181 | 34 | 0 | 307 | 307 | 908.9 | 697.6 | 697.6 |
| sub-PennEPI00137_ses-postimplant_task-clinical_run-02 | 59892.1 | 162 | 162 | 0 | 2012 | 2012 | 4790.8 | 4020.9 | 4020.9 |
| sub-PennEPI00137_ses-postimplant_task-clinical_run-03 | 86367.1 | 162 | 26 | 0 | 375 | 375 | 761.2 | 629.1 | 629.1 |
| sub-PennEPI00137_ses-postimplant_task-clinical_run-04 | 86379.4 | 162 | 3 | 0 | 48 | 48 | 107.1 | 107.1 | 107.1 |
| sub-PennEPI00137_ses-postimplant_task-clinical_run-05 | 86372.0 | 162 | 4 | 0 | 63 | 63 | 147.3 | 147.3 | 147.3 |
| sub-PennEPI00137_ses-postimplant_task-clinical_run-06 | 2871.3 | 162 | 2 | 0 | 15 | 15 | 39.3 | 39.3 | 39.3 |
| sub-PennEPI00138_ses-postimplant_task-clinical_run-02 | 2349.4 | 166 | 166 | 0 | 527 | 527 | 1069.6 | 119.0 | 119.0 |
| sub-PennEPI00138_ses-postimplant_task-clinical_run-03 | 1035.2 | 166 | 166 | 0 | 3031 | 3031 | 5808.5 | 70.8 | 70.8 |
| sub-PennEPI00138_ses-postimplant_task-clinical_run-04 | 84.0 | 166 | 166 | 141 | 2244 | 50 | 4083.0 | 36.1 | 12.7 |
| sub-PennEPI00138_ses-postimplant_task-clinical_run-05 | 219.0 | 166 | 154 | 138 | 1888 | 25 | 4676.3 | 44.9 | 28.4 |
| sub-PennEPI00138_ses-postimplant_task-clinical_run-06 | 29812.9 | 166 | 59 | 0 | 190 | 190 | 575.4 | 414.4 | 414.4 |
| sub-PennEPI00138_ses-postimplant_task-clinical_run-07 | 15823.5 | 166 | 1 | 0 | 10 | 10 | 25.9 | 25.9 | 25.9 |
| sub-PennEPI00138_ses-postimplant_task-clinical_run-08 | 86356.2 | 166 | 166 | 3 | 370 | 352 | 168456.6 | 55805.2 | 50.0 |
| sub-PennEPI00138_ses-postimplant_task-clinical_run-09 | 86348.9 | 166 | 6 | 3 | 252 | 249 | 259468.8 | 86348.9 | 420.2 |
| sub-PennEPI00138_ses-postimplant_task-clinical_run-10 | 86349.8 | 166 | 9 | 3 | 331 | 328 | 259521.2 | 86349.8 | 466.6 |
| sub-PennEPI00138_ses-postimplant_task-clinical_run-11 | 86355.9 | 166 | 5 | 3 | 207 | 204 | 259343.3 | 86355.9 | 275.5 |
| sub-PennEPI00138_ses-postimplant_task-clinical_run-12 | 86351.8 | 166 | 5 | 3 | 38 | 35 | 259097.7 | 86351.8 | 42.4 |
| sub-PennEPI00138_ses-postimplant_task-clinical_run-13 | 86356.3 | 166 | 3 | 3 | 3 | 0 | 259068.8 | 86356.3 | 0.0 |
| sub-PennEPI00138_ses-postimplant_task-clinical_run-14 | 86354.3 | 166 | 8 | 3 | 243 | 240 | 259473.8 | 86354.3 | 408.0 |
| sub-PennEPI00138_ses-postimplant_task-clinical_run-15 | 86349.5 | 166 | 8 | 3 | 1743 | 1740 | 262408.4 | 86349.5 | 3344.4 |
| sub-PennEPI00138_ses-postimplant_task-clinical_run-16 | 86360.0 | 166 | 7 | 3 | 5646 | 5643 | 272584.0 | 86360.0 | 13479.7 |
| sub-PennEPI00138_ses-postimplant_task-clinical_run-17 | 86347.4 | 166 | 6 | 3 | 3310 | 3307 | 267317.4 | 86347.4 | 8206.2 |
| sub-PennEPI00138_ses-postimplant_task-clinical_run-18 | 86339.5 | 166 | 9 | 3 | 2036 | 2033 | 262257.1 | 86339.5 | 3164.0 |
| sub-PennEPI00138_ses-postimplant_task-clinical_run-19 | 86355.1 | 166 | 8 | 3 | 2574 | 2571 | 263299.5 | 86355.1 | 4215.9 |
| sub-PennEPI00138_ses-postimplant_task-clinical_run-20 | 86351.2 | 166 | 10 | 3 | 1977 | 1974 | 262664.2 | 86351.2 | 3586.5 |
| sub-PennEPI00138_ses-postimplant_task-clinical_run-21 | 86353.9 | 166 | 9 | 3 | 3082 | 3079 | 265055.6 | 86353.9 | 5769.2 |
| sub-PennEPI00138_ses-postimplant_task-clinical_run-22 | 12223.1 | 166 | 7 | 3 | 413 | 410 | 37456.5 | 12223.1 | 778.8 |
| sub-PennEPI00138_ses-postimplant_task-clinical_run-23 | 74063.3 | 166 | 10 | 3 | 2737 | 2734 | 227802.9 | 74063.3 | 5309.8 |
| sub-PennEPI00138_ses-postimplant_task-clinical_run-24 | 86362.6 | 166 | 11 | 3 | 4287 | 4284 | 267323.8 | 86362.6 | 7891.7 |
| sub-PennEPI00138_ses-postimplant_task-clinical_run-25 | 86351.3 | 166 | 13 | 3 | 4181 | 4178 | 267950.5 | 86351.3 | 7727.0 |
| sub-PennEPI00138_ses-postimplant_task-clinical_run-26 | 86357.8 | 166 | 13 | 3 | 3877 | 3874 | 267179.7 | 86357.8 | 7485.0 |
| sub-PennEPI00138_ses-postimplant_task-clinical_run-27 | 86352.1 | 166 | 11 | 3 | 3143 | 3140 | 265843.1 | 86352.1 | 5727.0 |
| sub-PennEPI00138_ses-postimplant_task-clinical_run-28 | 86346.9 | 166 | 13 | 3 | 4403 | 4400 | 268020.7 | 86346.9 | 8624.2 |
| sub-PennEPI00138_ses-postimplant_task-clinical_run-29 | 86353.9 | 166 | 10 | 3 | 3731 | 3728 | 266593.7 | 86353.9 | 7075.7 |
| sub-PennEPI00138_ses-postimplant_task-clinical_run-30 | 19490.2 | 166 | 16 | 3 | 860 | 857 | 60290.5 | 19490.2 | 1469.0 |
| sub-PennEPI00212_ses-postimplant_task-clinical_run-02 | 4564.0 | 125 | 125 | 0 | 317 | 317 | 895.6 | 242.3 | 242.3 |
| sub-PennEPI00212_ses-postimplant_task-clinical_run-03 | 58931.5 | 125 | 1 | 0 | 16 | 16 | 25.0 | 25.0 | 25.0 |
| sub-PennEPI00212_ses-postimplant_task-clinical_run-09 | 81581.9 | 125 | 23 | 0 | 54 | 54 | 122.9 | 120.5 | 120.5 |

</details>

Python 3.12.15, numpy 2.5.4

**Coverage**: 2,194 of 2,194 runs, every sample of every channel; 894 of 894 events.tsv equal to the script output.

Reproduce: `python code/receipts/2026-10-29_pinned-stretches.py scan <nm000438 root> <task> <n_tasks> <out dir>` for
every task, then `... write <nm000438 root> <out dir> <target dir>` and `... report <nm000438 root> <nm000438 git clone>
<out dir>` (Python 3.12.15, numpy 2.5.4).
