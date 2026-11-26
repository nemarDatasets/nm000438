# Held-sample marking for the subjects of batches b09-b12

**Claim**: the 32 subjects added in batches b09-b12 (585 runs) have no held-sample marking at `origin/main`: no
`status_description` column and no events.tsv. With every int32 sample read, 1,907 channels in 33 runs of 14 of them
are in a held stretch for more than 50% of their run (`bad`, with value(s) and fraction in `status_description`), and
191,445 stretches of at least 1 s on 13,782 channels in 471 runs of all 32 are `artifact` rows in events.tsv (624.1
channel-hours, 155.1 on channels not `bad`; 1,072 stretches of at least 10 s hold 499.6 channel-hours). The cause is
not claimed, as in `2026-10-22_constant-extreme-channels.md` and `2026-10-29_pinned-stretches.md`.

**Source**
- Data: NEMAR copy of `origin/main` `3d046182e67259b910b172e523e63d6b34a967f2` (batch b12 included). The sha256 of each
  of the 1,170 files read (585 `.vhdr`, 585 `.eeg`, 9.97 TB), computed over the same bytes as the scan, equals its
  SHA256E git-annex key at `3d046182`.
- Data commit `510e62604f05ce77ac1db9dddbc8e19e6e4439e3` (33 channels.tsv changed, 471 events.tsv added); this receipt
  is the next commit, with README, CHANGES and `dataset_description.json` Version 1.0.3.
- Subjects: those listed in CHANGES for batches b09 (sub-PennEPI00045-00057, 10), b10 and b11 (00058-00069, 9) and b12
  (13). At `origin/main` none of them has an events.tsv or a channels.tsv with `status_description`; every other subject
  was covered by the 2026-10-22 and 2026-10-29 receipts.

**Method**
- `scan` is `2026-10-29_pinned-stretches.py`'s code, copied verbatim (constants, `read_vhdr`, `scan_run`, the
  scheduler): numpy on the BrainVision INT_32 counts, read sequentially in 64 MiB blocks, every sample of every run. A
  stretch is a maximal run of >= 2 consecutive samples of one channel with the same value v, |v| >= 8,388,000.
- `bad` (`channels_text`): a channel with more than 50% of its run's samples in stretches, the 2026-10-22 rule. That
  receipt estimated the share from sampled windows; `2026-10-29_pinned-stretches.md` showed that with every sample the
  set is the same, so the full-read share is used here. `status_description` uses the 2026-10-22 wording: "constant at
  int32 count(s) <values, ascending, joined by 'or'> in <share, 1 decimal>% of samples". The column is added only to
  the channels.tsv of runs with a `bad` channel, as in 1.0.1. One-sample runs cannot hold a stretch.
- events.tsv (`events_text`, verbatim): one `artifact` row per stretch of at least 1 s, as in 1.0.1; columns in the
  unchanged `task-clinical_events.json`.
- `report`: every run scanned, annex keys, every expected file at the checkout equal to the script output, and no other
  file under `sub-*` changed.
- Runs: Slurm arrays 16284448 (b09-b11, through a view of their 19 subject folders) and 16290721 (all 32; runs already
  written are skipped), 20 tasks of 4 CPUs each, 13.3 CPU-hours allocated in all; `write` and `report` on the login
  node. Script sha256 `7c4bd7a6281e848f1442d0a50f9b0eb78b49622579b28e91e890647e9449ba1e`.

**Output of `report`** (clone at the data commit):

checkout 510e62604f05ce77ac1db9dddbc8e19e6e4439e3, origin/main 3d046182e67259b910b172e523e63d6b34a967f2

32 subjects, 585 runs; at origin/main they have 0 events.tsv or channels.tsv with status_description.
Every int32 sample of the 585 runs (6338.3 h) was read; the sha256 of 1170 of 1170 files read (9.97 TB) equals its git-annex key at origin/main.
At the checkout, 504 of 504 expected files equal this receipt's output; the checkout changes 504 files under sub-*, all of them expected: True.

`bad`: 1907 channels in 33 runs of 14 subjects are in a stretch for more than 50% of their run's samples (14 of these runs are shorter than 1 s).
`artifact`: 191445 stretches of at least 1 s on 13782 channels in 471 runs of 32 subjects, 624.1 channel-hours, of which 155.1 on channels not `bad`; 1072 of them >= 10 s (499.6 channel-hours).

| subject | runs with `bad` channels | bad channels per run | runs | runs with `artifact` rows | rows | channel-hours |
|---|---|---|---|---|---:|---:|
| sub-PennEPI00045 | 0 of 14 |  |  | 13 of 14 | 5989 | 3.85 |
| sub-PennEPI00046 | 0 of 16 |  |  | 12 of 16 | 5028 | 3.38 |
| sub-PennEPI00047 | 1 of 40 | 19 | 02 | 25 of 40 | 4551 | 3.38 |
| sub-PennEPI00048 | 0 of 20 |  |  | 17 of 20 | 21052 | 15.01 |
| sub-PennEPI00050 | 1 of 28 | 24 | 02 | 16 of 28 | 3457 | 11.49 |
| sub-PennEPI00053 | 1 of 17 | 1 | 17 | 14 of 17 | 13989 | 11.05 |
| sub-PennEPI00054 | 0 of 12 |  |  | 9 of 12 | 1272 | 1.07 |
| sub-PennEPI00055 | 6 of 23 | 31-95 | 19-24 | 18 of 23 | 4293 | 409.87 |
| sub-PennEPI00056 | 0 of 31 |  |  | 28 of 31 | 10223 | 6.41 |
| sub-PennEPI00057 | 0 of 18 |  |  | 12 of 18 | 924 | 0.60 |
| sub-PennEPI00058 | 0 of 13 |  |  | 11 of 13 | 3546 | 2.52 |
| sub-PennEPI00059 | 1 of 17 | 12 | 03 | 13 of 17 | 14173 | 8.68 |
| sub-PennEPI00060 | 0 of 14 |  |  | 13 of 14 | 7566 | 3.89 |
| sub-PennEPI00063 | 0 of 35 |  |  | 25 of 35 | 5911 | 4.17 |
| sub-PennEPI00064 | 0 of 15 |  |  | 15 of 15 | 6372 | 3.86 |
| sub-PennEPI00065 | 5 of 18 | 10 | 02-06 | 15 of 18 | 953 | 15.79 |
| sub-PennEPI00066 | 0 of 15 |  |  | 15 of 15 | 12598 | 9.60 |
| sub-PennEPI00067 | 0 of 16 |  |  | 14 of 16 | 6251 | 3.72 |
| sub-PennEPI00069 | 2 of 12 | 9 | 02-03 | 12 of 12 | 5687 | 46.31 |
| sub-PennEPI00070 | 1 of 17 | 28 | 02 | 15 of 17 | 5533 | 17.40 |
| sub-PennEPI00071 | 1 of 28 | 9 | 02 | 22 of 28 | 2012 | 3.31 |
| sub-PennEPI00074 | 0 of 12 |  |  | 10 of 12 | 5135 | 6.47 |
| sub-PennEPI00075 | 4 of 23 | 62-120 | 06-09 | 16 of 23 | 9274 | 7.54 |
| sub-PennEPI00077 | 2 of 16 | 7-8 | 08-09 | 11 of 16 | 1025 | 0.96 |
| sub-PennEPI00078 | 0 of 16 |  |  | 13 of 16 | 3287 | 2.35 |
| sub-PennEPI00080 | 5 of 19 | 96-238 | 03, 07-08, 11-12 | 15 of 19 | 6925 | 6.38 |
| sub-PennEPI00081 | 0 of 11 |  |  | 9 of 11 | 1766 | 1.31 |
| sub-PennEPI00084 | 2 of 14 | 1-2 | 07, 09 | 11 of 14 | 4398 | 2.61 |
| sub-PennEPI00089 | 0 of 16 |  |  | 16 of 16 | 6208 | 3.51 |
| sub-PennEPI00097 | 1 of 14 | 126 | 07 | 12 of 14 | 8045 | 5.05 |
| sub-PennEPI00163 | 0 of 12 |  |  | 11 of 12 | 1677 | 1.10 |
| sub-PennEPI00214 | 0 of 13 |  |  | 13 of 13 | 2325 | 1.48 |

Subjects with neither: none.

Python 3.12.15, numpy 2.5.5
