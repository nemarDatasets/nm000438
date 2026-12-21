# PennEPI: Penn Epilepsy Center multimodal intracranial EEG (IEEG.org migration)

## Overview
Long-term clinical intracranial EEG (mostly stereo-EEG, some grids/strips) from patients with medication-resistant
focal epilepsy evaluated at the Penn Epilepsy Center (Hospital of the University of Pennsylvania), with electrode
localisation (iEEG-recon, MNI152 coordinates and FreeSurfer labels per contact), clinical
and outcome variables. The source is 103 single-subject releases "PennEPI000xx" on Pennsieve Discover / Epilepsy.Science
(publisher: The University of Pennsylvania; creator Nishant Sinha; contributors Erin C. Conrad, Kathryn A. Davis, Joost
B. Wagenaar, Brian Litt; licence "Creative Commons Attribution" = CC-BY-4.0). Release readme: "Previously published on
ieeg.org, this dataset has been supplemented with metadata, imaging, derivatives and republished on Epilepsy.Science
using semi-automated migration methods."

This NEMAR dataset is filled in subject batches; this version holds 103 subject(s), 2779 runs, 21261 h of iEEG.

## Imaging is not redistributed in this copy (from Version 1.0.5, 2026-11-28)
The Pennsieve releases also contain MRI, CT and imaging derivatives (iEEG-recon registration volumes, QA images and
HTML viewers; FreeSurfer volumes and surfaces). None of them is part of the NEMAR copy from Version 1.0.5 on. Reason:
in the releases checked, the iEEG-recon MNI-registered MRI and its QA renders show the head with the face intact, the
post-surgery T1w, DWI, field maps and BOLD are not labelled defaced, and the "defaced" post-implant CT of one of the two
patients checked still contains the facial skeleton. To keep one rule, the defaced pre-implant T1w/T2w that Versions up
to 1.0.4 carried under `ses-preimplant/anat/` (8 subjects) are removed as well. The NEMAR copy keeps the intracranial
EEG, the electrode coordinates and labels (BIDS electrodes.tsv; iEEG-recon tables in sourcedata) and the clinical
tables. For imaging, use the original releases: the PennEPI collection on Epilepsy.Science / Pennsieve Discover,
doi:10.26275/atmf-s8kb (per-patient DOIs in participants.tsv `pennsieve_doi`).
`sourcedata/pennsieve-<id>-v<ver>/pennsieve_listing.tsv` still lists every release file with its checksum, including
the files not redistributed here.

## Relation to OpenNeuro ds004100, in short
7 of the 103 patients (participants.tsv `ds004100_participant`) also appear in OpenNeuro ds004100, which holds short
ictal and interictal clips of them. This dataset holds their continuous monitoring, and 96 further patients. Details
in 'Overlap with OpenNeuro ds004100' below.

| participant | Pennsieve release | channels | Hz | runs | hours | defaced MRI in release | IEEG.org id |
|---|---|---|---|---|---|---|---|
| sub-PennEPI00004 | 591 v1 (doi:10.26275/ohk1-qwbz) | 116 | 500 | 12 | 140.8 | 0 | n/a |
| sub-PennEPI00005 | 580 v1 (doi:10.26275/yku7-tnny) | 76 | 500 | 34 | 275.8 | 0 | n/a |
| sub-PennEPI00006 | 592 v1 (doi:10.26275/1lcq-s2og) | 102 | 500 | 32 | 278.3 | 0 | n/a |
| sub-PennEPI00007 | 518 v2 (doi:10.26275/jorx-ino0) | 127 | 500 | 11 | 158.2 | 0 | n/a |
| sub-PennEPI00008 | 593 v1 (doi:10.26275/p1w2-cxdc) | 61 | 500 | 47 | 522.1 | 0 | n/a |
| sub-PennEPI00010 | 594 v1 (doi:10.26275/npwp-ccrp) | 120 | 500 | 22 | 303.3 | 0 | n/a |
| sub-PennEPI00011 | 595 v1 (doi:10.26275/e99l-2jm3) | 70 | 500 | 15 | 144.3 | 0 | n/a |
| sub-PennEPI00013 | 596 v1 (doi:10.26275/tzvf-l0gy) | 127 | 500 | 21 | 232.4 | 0 | n/a |
| sub-PennEPI00014 | 564 v1 (doi:10.26275/bqfv-kfqd) | 86 | 500 | 9 | 88.1 | 0 | n/a |
| sub-PennEPI00018 | 597 v1 (doi:10.26275/5rah-70tj) | 113 | 500 | 14 | 159.1 | 0 | n/a |
| sub-PennEPI00019 | 598 v1 (doi:10.26275/wedh-jf5c) | 128 | 1024 | 25 | 124.3 | 0 | n/a |
| sub-PennEPI00020 | 599 v1 (doi:10.26275/tlbo-bmon) | 64 | 1024 | 17 | 123.7 | 0 | n/a |
| sub-PennEPI00021 | 581 v1 (doi:10.26275/ephg-k2x6) | 80 | 512 | 31 | 185.8 | 0 | n/a |
| sub-PennEPI00023 | 600 v1 (doi:10.26275/mhkr-bmzb) | 105 | 512 | 21 | 197.6 | 0 | n/a |
| sub-PennEPI00024 | 601 v1 (doi:10.26275/iruw-7x9c) | 122 | 1024 | 30 | 169.9 | 0 | n/a |
| sub-PennEPI00026 | 602 v1 (doi:10.26275/u7tx-tyhg) | 117 | 512 | 15 | 144.9 | 0 | n/a |
| sub-PennEPI00027 | 603 v1 (doi:10.26275/ew5o-ngba) | 116 | 512 | 40 | 310.4 | 0 | n/a |
| sub-PennEPI00028 | 604 v1 (doi:10.26275/ipj8-tm7i) | 124 | 1024 | 20 | 233.9 | 0 | n/a |
| sub-PennEPI00029 | 605 v1 (doi:10.26275/9wmh-uw4c) | 122 | 512 | 22 | 163.3 | 0 | n/a |
| sub-PennEPI00030 | 606 v1 (doi:10.26275/ev1u-nwhv) | 116 | 512 | 32 | 261.3 | 0 | n/a |
| sub-PennEPI00031 | 607 v1 (doi:10.26275/gx12-rwmv) | 128 | 1024 | 38 | 343.0 | 0 | n/a |
| sub-PennEPI00032 | 608 v1 (doi:10.26275/qcbs-zoo9) | 96 | 512 | 10 | 113.3 | 0 | n/a |
| sub-PennEPI00033 | 609 v1 (doi:10.26275/yzct-olex) | 180 | 512 | 22 | 186.6 | 0 | n/a |
| sub-PennEPI00034 | 610 v1 (doi:10.26275/ufqv-uedh) | 188 | 512 | 13 | 69.1 | 0 | n/a |
| sub-PennEPI00035 | 611 v1 (doi:10.26275/7o52-v1ke) | 200 | 512 | 19 | 171.6 | 0 | n/a |
| sub-PennEPI00036 | 612 v1 (doi:10.26275/59vf-jkur) | 172 | 1024 | 14 | 190.1 | 0 | n/a |
| sub-PennEPI00037 | 613 v1 (doi:10.26275/zm8u-bo15) | 232 | 512 | 12 | 169.0 | 0 | n/a |
| sub-PennEPI00038 | 614 v1 (doi:10.26275/lpmw-blx8) | 118 | 1024 | 35 | 334.6 | 0 | n/a |
| sub-PennEPI00039 | 615 v1 (doi:10.26275/kydf-28e2) | 196 | 512 | 23 | 279.5 | 0 | n/a |
| sub-PennEPI00040 | 616 v1 (doi:10.26275/vng7-niqj) | 190 | 1024 | 29 | 302.3 | 0 | n/a |
| sub-PennEPI00041 | 582 v1 (doi:10.26275/ayxx-sus2) | 164 | 1024 | 26 | 293.4 | 0 | n/a |
| sub-PennEPI00042 | 583 v1 (doi:10.26275/yyoy-ewsc) | 180 | 1024 | 18 | 161.4 | 0 | n/a |
| sub-PennEPI00043 | 617 v1 (doi:10.26275/p0pu-nsxz) | 192 | 1024 | 41 | 457.5 | 0 | n/a |
| sub-PennEPI00044 | 584 v1 (doi:10.26275/mty4-mtpi) | 172 | 1024 | 15 | 163.5 | 0 | n/a |
| sub-PennEPI00045 | 618 v1 (doi:10.26275/6wr2-5lzz) | 144 | 512 | 14 | 210.9 | 0 | n/a |
| sub-PennEPI00046 | 619 v1 (doi:10.26275/gvec-ddvn) | 228 | 512 | 16 | 140.8 | 0 | n/a |
| sub-PennEPI00047 | 620 v1 (doi:10.26275/vtvb-kfvg) | 163 | 512 | 40 | 282.7 | 0 | n/a |
| sub-PennEPI00048 | 621 v1 (doi:10.26275/1xle-8woa) | 136 | 512 | 20 | 237.7 | 0 | n/a |
| sub-PennEPI00049 | 458 v5 (doi:10.26275/zhx9-8ltk) | 126 | 256 | 24 | 236.4 | 2 | HUP173_phaseII |
| sub-PennEPI00050 | 622 v1 (doi:10.26275/qmmc-2gkh) | 188 | 512 | 28 | 258.4 | 0 | n/a |
| sub-PennEPI00051 | 623 v1 (doi:10.26275/emjx-1cm7) | 140 | 512 | 6 | 47.9 | 0 | n/a |
| sub-PennEPI00052 | 585 v1 (doi:10.26275/nhe2-tltb) | 144 | 512 | 25 | 313.1 | 0 | n/a |
| sub-PennEPI00053 | 624 v1 (doi:10.26275/chof-alci) | 186 | 512 | 17 | 190.5 | 0 | n/a |
| sub-PennEPI00054 | 625 v1 (doi:10.26275/ice6-ncki) | 160 | 512 | 12 | 184.8 | 0 | n/a |
| sub-PennEPI00055 | 626 v1 (doi:10.26275/yvra-vigv) | 221 | 512 | 23 | 248.2 | 0 | n/a |
| sub-PennEPI00056 | 627 v1 (doi:10.26275/ynnq-d7mi) | 157 | 1024 | 31 | 316.9 | 0 | n/a |
| sub-PennEPI00057 | 628 v1 (doi:10.26275/vfh8-y5il) | 80 | 512 | 18 | 136.6 | 0 | n/a |
| sub-PennEPI00058 | 629 v1 (doi:10.26275/sxts-z9h5) | 126 | 512 | 13 | 217.6 | 0 | n/a |
| sub-PennEPI00059 | 630 v1 (doi:10.26275/8a8b-bw97) | 138 | 512 | 17 | 212.8 | 0 | n/a |
| sub-PennEPI00060 | 631 v1 (doi:10.26275/cpi4-oiie) | 109 | 512 | 14 | 174.1 | 0 | n/a |
| sub-PennEPI00061 | 586 v1 (doi:10.26275/tvog-zqut) | 174 | 512 | 11 | 139.1 | 0 | n/a |
| sub-PennEPI00063 | 632 v1 (doi:10.26275/vpgi-ebgi) | 162 | 1024 | 35 | 305.9 | 0 | n/a |
| sub-PennEPI00064 | 633 v1 (doi:10.26275/g2db-xewr) | 150 | 512 | 15 | 206.6 | 0 | n/a |
| sub-PennEPI00065 | 634 v1 (doi:10.26275/hhwt-v49r) | 174 | 1024 | 18 | 176.1 | 0 | n/a |
| sub-PennEPI00066 | 635 v1 (doi:10.26275/oq8r-wntd) | 150 | 512 | 15 | 143.4 | 0 | n/a |
| sub-PennEPI00067 | 636 v1 (doi:10.26275/h2nj-iapw) | 128 | 512 | 16 | 166.2 | 0 | n/a |
| sub-PennEPI00069 | 637 v1 (doi:10.26275/gim2-ujin) | 117 | 512 | 12 | 116.0 | 0 | n/a |
| sub-PennEPI00070 | 638 v1 (doi:10.26275/lyxm-tkel) | 154 | 512 | 17 | 175.8 | 0 | n/a |
| sub-PennEPI00071 | 639 v1 (doi:10.26275/shqe-6osg) | 165 | 512 | 28 | 330.9 | 0 | n/a |
| sub-PennEPI00074 | 640 v1 (doi:10.26275/wwfb-lxxk) | 246 | 512 | 12 | 192.3 | 0 | n/a |
| sub-PennEPI00075 | 641 v1 (doi:10.26275/swqm-wema) | 122 | 1024 | 23 | 184.0 | 0 | n/a |
| sub-PennEPI00077 | 642 v1 (doi:10.26275/tjzd-8otg) | 133 | 1024 | 16 | 60.7 | 0 | n/a |
| sub-PennEPI00078 | 643 v1 (doi:10.26275/ygs7-ob9z) | 138 | 1024 | 16 | 138.2 | 0 | n/a |
| sub-PennEPI00080 | 650 v1 (doi:10.26275/r0iz-klaz) | 238 | 1024 | 19 | 144.8 | 0 | n/a |
| sub-PennEPI00081 | 649 v1 (doi:10.26275/apyx-xccs) | 181 | 1024 | 11 | 168.8 | 0 | n/a |
| sub-PennEPI00082 | 549 v1 (doi:10.26275/iqgp-3b0i) | 226 | 1024 | 959 | 316.3 | 1 | n/a |
| sub-PennEPI00083 | 550 v1 (doi:10.26275/dlmu-465o) | 147 | 1024 | 13 | 113.0 | 1 | n/a |
| sub-PennEPI00084 | 648 v1 (doi:10.26275/zx21-idgn) | 114 | 1024 | 14 | 162.5 | 0 | n/a |
| sub-PennEPI00086 | 551 v1 (doi:10.26275/syt8-qasv) | 117 | 1024 | 9 | 139.9 | 0 | n/a |
| sub-PennEPI00087 | 552 v1 (doi:10.26275/x77b-qofr) | 134 | 1024 | 13 | 280.2 | 1 | n/a |
| sub-PennEPI00088 | 553 v1 (doi:10.26275/ttus-bgkl) | 102 | 1024 | 9 | 189.7 | 1 | n/a |
| sub-PennEPI00089 | 647 v1 (doi:10.26275/gndx-fsuh) | 166 | 1024 | 16 | 340.3 | 0 | n/a |
| sub-PennEPI00090 | 554 v1 (doi:10.26275/shoh-f2r8) | 246 | 1024 | 10 | 143.8 | 1 | n/a |
| sub-PennEPI00091 | 555 v1 (doi:10.26275/hsw2-jfhf) | 145 | 1024 | 9 | 171.5 | 1 | n/a |
| sub-PennEPI00093 | 556 v1 (doi:10.26275/uxqa-epr2) | 102 | 1024 | 8 | 148.4 | 1 | n/a |
| sub-PennEPI00095 | 557 v1 (doi:10.26275/jjv4-0awi) | 129 | 1024 | 13 | 289.3 | 0 | n/a |
| sub-PennEPI00096 | 558 v1 (doi:10.26275/tbdm-jj1w) | 68 | 1024 | 11 | 163.4 | 0 | n/a |
| sub-PennEPI00097 | 646 v1 (doi:10.26275/wgbs-crov) | 170 | 1024 | 14 | 191.9 | 0 | n/a |
| sub-PennEPI00098 | 559 v1 (doi:10.26275/odty-geri) | 186 | 1024 | 7 | 146.6 | 0 | n/a |
| sub-PennEPI00099 | 560 v1 (doi:10.26275/kjjk-wzzu) | 178 | 1024 | 9 | 146.2 | 0 | n/a |
| sub-PennEPI00102 | 561 v1 (doi:10.26275/jb2c-ulmo) | 202 | 1024 | 10 | 144.8 | 0 | n/a |
| sub-PennEPI00103 | 565 v1 (doi:10.26275/g7wk-ofgm) | 110 | 1024 | 8 | 115.9 | 0 | n/a |
| sub-PennEPI00105 | 571 v1 (doi:10.26275/zmcz-x3hh) | 132 | 1024 | 15 | 309.1 | 0 | n/a |
| sub-PennEPI00106 | 566 v1 (doi:10.26275/kwdv-ho7s) | 183 | 1024 | 11 | 188.7 | 0 | n/a |
| sub-PennEPI00107 | 567 v1 (doi:10.26275/2yrx-wfzi) | 126 | 1024 | 11 | 138.9 | 0 | n/a |
| sub-PennEPI00108 | 568 v1 (doi:10.26275/urxl-wlej) | 186 | 1024 | 23 | 283.3 | 0 | n/a |
| sub-PennEPI00110 | 569 v1 (doi:10.26275/ij7d-w8ww) | 126 | 1024 | 10 | 137.8 | 0 | n/a |
| sub-PennEPI00113 | 570 v1 (doi:10.26275/mtiq-oc15) | 226 | 1024 | 8 | 142.1 | 0 | n/a |
| sub-PennEPI00125 | 572 v1 (doi:10.26275/e1gl-pwx5) | 154 | 1024 | 9 | 176.2 | 0 | n/a |
| sub-PennEPI00127 | 573 v1 (doi:10.26275/kpad-b7m0) | 186 | 1024 | 12 | 185.2 | 0 | n/a |
| sub-PennEPI00128 | 574 v1 (doi:10.26275/ubng-wgg1) | 234 | 1024 | 8 | 139.1 | 0 | n/a |
| sub-PennEPI00129 | 575 v1 (doi:10.26275/ucfl-txrb) | 154 | 1024 | 25 | 499.8 | 0 | n/a |
| sub-PennEPI00130 | 576 v1 (doi:10.26275/kha6-mden) | 162 | 1024 | 9 | 141.4 | 0 | n/a |
| sub-PennEPI00131 | 577 v1 (doi:10.26275/7t8s-tvea) | 110 | 1024 | 12 | 185.1 | 0 | n/a |
| sub-PennEPI00134 | 578 v1 (doi:10.26275/f8ji-7h8k) | 192 | 1024 | 24 | 454.7 | 0 | n/a |
| sub-PennEPI00135 | 589 v1 (doi:10.26275/u4ga-1mag) | 151 | 1024 | 16 | 255.8 | 0 | n/a |
| sub-PennEPI00136 | 579 v1 (doi:10.26275/dyj6-ppin) | 181 | 1024 | 8 | 145.9 | 0 | n/a |
| sub-PennEPI00137 | 562 v1 (doi:10.26275/gwbh-jbac) | 162 | 1024 | 5 | 89.4 | 0 | n/a |
| sub-PennEPI00138 | 563 v1 (doi:10.26275/rvrl-nghk) | 166 | 1024 | 29 | 522.8 | 0 | n/a |
| sub-PennEPI00163 | 645 v1 (doi:10.26275/izbo-syxe) | 102 | 512 | 12 | 167.4 | 0 | n/a |
| sub-PennEPI00211 | 587 v1 (doi:10.26275/mzs6-jvvy) | 93 | 512 | 9 | 116.7 | 0 | n/a |
| sub-PennEPI00212 | 588 v1 (doi:10.26275/tltq-p1i4) | 125 | 1024 | 11 | 112.8 | 0 | n/a |
| sub-PennEPI00214 | 644 v1 (doi:10.26275/y8rq-pfiw) | 121 | 512 | 13 | 154.4 | 0 | n/a |

## Overlap with OpenNeuro ds004100 / NEMAR on004100
ds004100 ("HUP iEEG Epilepsy Dataset", Bernabei et al.) holds short ictal and interictal EDF clips (minutes) of 58 HUP
patients. PennEPI holds the full continuous monitoring of IEEG.org recordings (the releases also hold imaging, which is not redistributed here). The releases state their
IEEG.org name only for PennEPI00049 ("Previously published on ieeg.org as HUP173_phaseII"); sub-HUP173 is in ds004100,
so sub-PennEPI00049 is the same patient (participants.tsv `ieeg_org_id`, `ds004100_participant`). The other releases do
not state their IEEG.org id; further overlap was checked from the signal (below). Decision recorded by
the depositor (Oct 2026): upload as new content with the overlap documented.

**Signal identity check (Oct 2026).** An external review reported that sub-PennEPI00021, 00032, 00041, 00042, 00044 and
00061 are ds004100 participants. We checked it from the signal. Each subject's candidate is the ds004100 participant
whose channel names match best (Jaccard 0.95 to 0.99; the next best is at most 0.84). We then read the PennEPI recording
from this dataset's storage in 10 s windows every 280 s and correlated each window with the candidate's ds004100 EDF clips
(OpenNeuro ds004100 v1.1.3, doi:10.18112/openneuro.ds004100.v1.1.3, CC0). The run holding a match was then read in full, and
its checksum was verified against the annex key. The rules were set before the check:
- **Same recording.** A clip lies inside the PennEPI recording when the normalised cross-correlation (NCC) peak is >= 0.9
  over >= 10 s.
- **Confirmed contact**, judged over the whole overlap at 4 to 30 Hz:
  - its correlation with the ds004100 channel of the same name is >= 0.8;
  - that channel is its best match;
  - the margin over the second-best match is >= 0.05.
- **Rejected lead.** If any contact on a lead is contradicted, every contact on that lead is rejected.

Identity is confirmed when at least one clip lies inside the recording and confirmed contacts outnumber contradicted ones.
Result:
  - sub-PennEPI00021 = ds004100 sub-HUP133: 1 clip(s) aligned (NCC 1.000), 78 of 78 compared channels correlate >= 0.8 with the channel of the same name; 59 of 78 contacts filled
  - sub-PennEPI00032 = ds004100 sub-HUP150: 3 clip(s) aligned (NCC 1.000), 94 of 94 compared channels correlate >= 0.8 with the channel of the same name; 58 of 94 contacts filled
  - sub-PennEPI00041 = ds004100 sub-HUP163: 1 clip(s) aligned (NCC 1.000), 143 of 143 compared channels correlate >= 0.8 with the channel of the same name; 79 of 162 contacts filled
  - sub-PennEPI00042 = ds004100 sub-HUP164: 1 clip(s) aligned (NCC 1.000), 175 of 175 compared channels correlate >= 0.8 with the channel of the same name; 94 of 178 contacts filled
  - sub-PennEPI00044 = ds004100 sub-HUP166: 1 clip(s) aligned (NCC 1.000), 166 of 166 compared channels correlate >= 0.8 with the channel of the same name; 113 of 170 contacts filled
  - sub-PennEPI00061 = ds004100 sub-HUP188: 3 clip(s) aligned (NCC 1.000), 172 of 172 compared channels correlate >= 0.8 with the channel of the same name; 86 of 166 contacts filled

The clips are exact copies of stretches of these recordings: the NCC is 1.000 at the predicted lag, no contact was
contradicted, and every compared channel has the same signal under the same name. As a control, the clips of the
participant with the second-best name match never reached 0.9 against any window (highest 0.84). Most remaining contacts sit inside a
lead, where the neighbouring contact correlates within 0.05 of the contact itself, so the margin rule does not confirm
them; their positions stay n/a. The ds004100 participant id is in participants.tsv `ds004100_participant`. These
6 subjects are the same patients in both datasets (count them once). Positions were copied for 489 of their
848 contacts from ds004100's space-fsaverage electrodes.tsv into electrodes.tsv; coordsystem.json gives the space
fsaverage with units mm. ds004100's coordsystem says units 'm', but its values and its own description
(256x256x256 mm^3 volume) are in mm. Since 2026-12-21 sub-PennEPI00032 carries the MNI coordinates and labels of its
own release instead (see 'Positions' below), so 431 of the 754 contacts of the other 5 subjects keep fsaverage
positions. Channel types were not changed: ds004100 types every channel of a file the same
way, so its types do not describe single contacts. Code and per-clip numbers: code/nm000438_ds004100_identity.py,
code/nm000438_apply_positions.py, code/nm000438_ds004100_identity.json.

## Notes from an external review (Oct 2026)

- **Short runs.** 828 of the 2,779 runs are shorter than 1 s (750 of them in sub-PennEPI00082). They are the MEF
  segments between discontinuities flagged in the MEF block headers (see Data: one run per continuous MEF segment) and are
  kept so that every MEF sample is in the BIDS tree; `scans.tsv` gives each run's offset. Skip them if you need
  continuous signal.
- **No seizure annotations.** The Pennsieve releases contain no event, annotation or seizure-time files, so this dataset
  has no seizure annotations (task `clinical`: long-term clinical monitoring). Seizure-onset information is limited to the
  release `participants.tsv` columns (e.g. `ieeg_isFocal`).
- **Scalp channel types.** In 9 subjects (sub-PennEPI00082, 00087, 00088, 00090, 00091, 00095, 00096, 00102, 00106)
  the scalp channels `Fz` and `Cz` (and `Fp1` or `Fp2` in 00091, 00095, 00106) were typed `MISC`, although the release `channels.tsv` types them `EEG`:
  the release writes the names in capitals (`FZ`, `CZ`, `FP1`, `FP2`), the MEF channel names are mixed case, and the
  conversion matched names case-sensitively and fell back to `MISC`. In sub-PennEPI00086 the release types `ROC` (right
  outer canthus) `EEG` where every other release types it `EOG`; sub-PennEPI00004's release types `FP1`/`FP2` `ECOG`; both
  are the releases' own types and are kept. Corrected Oct 2026: the case-mismatched names now carry the release type `EEG`
  (2,123 channels.tsv rows in the 9 subjects, `_ieeg.json` channel counts recounted; script
  code/nm000438_scalp_types.py).
- **Positions.** 15 of the 103 participants have no electrodes.tsv in their release. Two of them, sub-PennEPI00032 and
  sub-PennEPI00097, have the release's own iEEG-recon tables in sourcedata
  (`files/derivatives/ieeg_recon/module4/electrodes2ROI_mni.csv`). Since 2026-12-21 their electrodes.tsv carries the
  MNI coordinates (`mm_x`, `mm_y`, `mm_z`) and `roi` labels of that table (the release electrodes.tsv of the other 88
  subjects holds the values of the same table, some rounded) and the same coordsystem.json, for 93 of 94 and 160 of
  162 contacts (RH12, RPV12 and RT08 are not in the table and stay n/a). An external review reported that 6 of the 15
  (sub-PennEPI00021, 00032, 00041, 00042, 00044, 00061) are ds004100 participants. Checked from the signal (Oct 2026):
  6 of the 6 are confirmed; the 5 other than sub-PennEPI00032 have fsaverage positions from ds004100 for 431 contacts
  and no labels (see 'Overlap with OpenNeuro ds004100'). Coverage: 90 subjects have MNI coordinates and `roi` labels, 5 have partial fsaverage
  coordinates from ds004100 and no labels, and 8 (sub-PennEPI00005, 00007, 00014, 00052, 00102, 00108, 00211, 00212)
  have no localisation (coordinates n/a).

## Data
- `sub-*/ses-postimplant/ieeg/*_task-clinical_run-NN_ieeg.vhdr/.eeg/.vmrk`: BrainVision INT_32, the MEF integer samples
  unchanged; per channel resolution = MEF voltage_conversion_factor in µV per count, written with its sign
  (92 subject(s) have a negative factor in the MEF headers, i.e. inverted polarity as stored; readers that apply
  the resolution recover the same µV values as MEF readers). One run per continuous MEF segment: runs start at the
  discontinuities flagged in the MEF block headers; `ses-postimplant/*_scans.tsv` gives each run's offset in seconds from
  the start of the recording (calendar times are not released; see Privacy).
- `_ieeg.json`: fields from the release `_ieeg.json` (Natus Quantum, Penn Medicine, AD-TECH electrodes, iEEGReference,
  iEEGGround, TaskDescription), with SamplingFrequency from the MEF headers, RecordingDuration per run in seconds,
  RecordingType continuous per run, and HardwareFilters from the release "Hardware bandwidth filter" min/max.
- `_channels.tsv`: type, reference and group from the release `_channels.tsv`. The release lists `high_cutoff` 0.01 and
  `low_cutoff` n/a (the high-pass value in the low-pass column); per-channel cut-offs are therefore written n/a and the
  amplifier band is in `_ieeg.json` HardwareFilters. Status is not stated in the source (n/a); `bad` rows come from
  the 2026-10-28 and 2026-11-22 QC (Known issues).
- `_events.tsv` (1,365 runs) + `task-clinical_events.json`: `artifact` rows from the 2026-10-29 and 2026-11-22 QC
  (Known issues).
- `_space-MNI152NLin6Asym_electrodes.tsv` + `_coordsystem.json`: from the release (iEEG-recon, Lucas et al.
  2024, Epilepsia, doi:10.1111/epi.17863), plus two derived columns from the NEMAR enrichment lane (`region_coarse`,
  `atlas_label_aal3_coarse`; see electrodes.json). The release writes the space as "MNI152NLin6ASym", which is not a
  BIDS label; it is written here as the BIDS template label "MNI152NLin6Asym" (case only, file names and
  iEEGCoordinateSystem). Source inconsistency kept as released: the description says "Transformation of electrodes to
  MNI152NLin2009cAsym standard space". Subjects whose release has no electrodes.tsv get an electrodes.tsv with
  the iEEG contacts of the channel list and coordinates n/a (coordsystem "Other"; see the notes per subject), except
  the ds004100 subjects (fsaverage, see 'Overlap with OpenNeuro ds004100') and sub-PennEPI00032 and sub-PennEPI00097,
  whose coordinates and labels come from the release's iEEG-recon module4 table with the coordsystem.json above (file
  names without the space entity; see 'Positions');
  electrode names in electrodes.tsv may drop the leading zero of the channel names (LD1 vs LD01). The coordsystem
  `IntendedFor` (bids::derivatives/freesurfer/mri/T1.nii.gz) is removed because that file is not in the BIDS tree (from Version 1.0.5 it is not redistributed at all).
- Imaging: none from Version 1.0.5 (see 'Imaging is not redistributed in this copy'). The scalp EEG EDF and the
  non-imaging derivatives (iEEG-recon electrode tables, transforms and logs; voxtool) are in sourcedata (not BIDS-valid
  as released); the FreeSurfer label maps (`label/*.annot`) are not included.
- `participants.tsv`: the release participants.tsv columns (population, sex, MRI lesion, focality, age and type of
  intervention, Engel outcome at 12/24 months, 5-SENSE score), Pennsieve id/version/DOI, the IEEG.org crosswalk, and
  enrichment columns (implant type/hemisphere, contacts, localised contacts, regions sampled).
- `sourcedata/pennsieve-<id>-v<ver>/`: the release without its imaging (MEF 2.1 originals byte-identical under
  `files/primary/.../*_ieeg-mef/`, release sidecars, non-imaging derivatives, metadata models, readme, manifest, the
  Pennsieve file listing with checksums `pennsieve_listing.tsv` and the fetch log). `promoted_to_bids.tsv` lists the
  files that moved into the BIDS tree, `date_scrub.tsv` / `edf_scrub.tsv` the privacy edits (see Privacy), and
  `nemar_convert_log.txt` the conversion log.

## Notes per subject (from the conversion)
- sub-PennEPI00004: coordsystem IntendedFor 'bids::derivatives/freesurfer/mri/T1.nii.gz' removed (target is in sourcedata/.../files/derivatives/, not in the BIDS tree)
- sub-PennEPI00004: coordsystem: release iEEGCoordinateSystem 'MNI152NLin6ASym' (and the file space label) written as the BIDS template label 'MNI152NLin6Asym' (case only); the release description naming MNI152NLin2009cAsym is kept verbatim
- sub-PennEPI00005: no electrodes.tsv/coordsystem.json in the release: electrodes.tsv lists the 74 iEEG contacts of the channel list with coordinates n/a (coordsystem Other, units n/a)
- sub-PennEPI00006: coordsystem IntendedFor 'bids::derivatives/freesurfer/mri/T1.nii.gz' removed (target is in sourcedata/.../files/derivatives/, not in the BIDS tree)
- sub-PennEPI00006: coordsystem: release iEEGCoordinateSystem 'MNI152NLin6ASym' (and the file space label) written as the BIDS template label 'MNI152NLin6Asym' (case only); the release description naming MNI152NLin2009cAsym is kept verbatim
- sub-PennEPI00007: no electrodes.tsv/coordsystem.json in the release: electrodes.tsv lists the 125 iEEG contacts of the channel list with coordinates n/a (coordsystem Other, units n/a)
- sub-PennEPI00008: coordsystem IntendedFor 'bids::derivatives/freesurfer/mri/T1.nii.gz' removed (target is in sourcedata/.../files/derivatives/, not in the BIDS tree)
- sub-PennEPI00008: coordsystem: release iEEGCoordinateSystem 'MNI152NLin6ASym' (and the file space label) written as the BIDS template label 'MNI152NLin6Asym' (case only); the release description naming MNI152NLin2009cAsym is kept verbatim
- sub-PennEPI00010: coordsystem IntendedFor 'bids::derivatives/freesurfer/mri/T1.nii.gz' removed (target is in sourcedata/.../files/derivatives/, not in the BIDS tree)
- sub-PennEPI00010: coordsystem: release iEEGCoordinateSystem 'MNI152NLin6ASym' (and the file space label) written as the BIDS template label 'MNI152NLin6Asym' (case only); the release description naming MNI152NLin2009cAsym is kept verbatim
- sub-PennEPI00011: coordsystem IntendedFor 'bids::derivatives/freesurfer/mri/T1.nii.gz' removed (target is in sourcedata/.../files/derivatives/, not in the BIDS tree)
- sub-PennEPI00011: coordsystem: release iEEGCoordinateSystem 'MNI152NLin6ASym' (and the file space label) written as the BIDS template label 'MNI152NLin6Asym' (case only); the release description naming MNI152NLin2009cAsym is kept verbatim
- sub-PennEPI00013: coordsystem IntendedFor 'bids::derivatives/freesurfer/mri/T1.nii.gz' removed (target is in sourcedata/.../files/derivatives/, not in the BIDS tree)
- sub-PennEPI00013: coordsystem: release iEEGCoordinateSystem 'MNI152NLin6ASym' (and the file space label) written as the BIDS template label 'MNI152NLin6Asym' (case only); the release description naming MNI152NLin2009cAsym is kept verbatim
- sub-PennEPI00014: no electrodes.tsv/coordsystem.json in the release: electrodes.tsv lists the 84 iEEG contacts of the channel list with coordinates n/a (coordsystem Other, units n/a)
- sub-PennEPI00018: coordsystem IntendedFor 'bids::derivatives/freesurfer/mri/T1.nii.gz' removed (target is in sourcedata/.../files/derivatives/, not in the BIDS tree)
- sub-PennEPI00018: coordsystem: release iEEGCoordinateSystem 'MNI152NLin6ASym' (and the file space label) written as the BIDS template label 'MNI152NLin6Asym' (case only); the release description naming MNI152NLin2009cAsym is kept verbatim
- sub-PennEPI00019: coordsystem IntendedFor 'bids::derivatives/freesurfer/mri/T1.nii.gz' removed (target is in sourcedata/.../files/derivatives/, not in the BIDS tree)
- sub-PennEPI00019: coordsystem: release iEEGCoordinateSystem 'MNI152NLin6ASym' (and the file space label) written as the BIDS template label 'MNI152NLin6Asym' (case only); the release description naming MNI152NLin2009cAsym is kept verbatim
- sub-PennEPI00020: coordsystem IntendedFor 'bids::derivatives/freesurfer/mri/T1.nii.gz' removed (target is in sourcedata/.../files/derivatives/, not in the BIDS tree)
- sub-PennEPI00020: coordsystem: release iEEGCoordinateSystem 'MNI152NLin6ASym' (and the file space label) written as the BIDS template label 'MNI152NLin6Asym' (case only); the release description naming MNI152NLin2009cAsym is kept verbatim
- sub-PennEPI00021: no electrodes.tsv/coordsystem.json in the release: electrodes.tsv lists the 78 iEEG contacts of the channel list with coordinates n/a (coordsystem Other, units n/a); Oct 2026: 59 contacts filled from ds004100 sub-HUP133 (fsaverage, mm; signal identity, see 'Overlap with OpenNeuro ds004100')
- sub-PennEPI00023: coordsystem IntendedFor 'bids::derivatives/freesurfer/mri/T1.nii.gz' removed (target is in sourcedata/.../files/derivatives/, not in the BIDS tree)
- sub-PennEPI00023: coordsystem: release iEEGCoordinateSystem 'MNI152NLin6ASym' (and the file space label) written as the BIDS template label 'MNI152NLin6Asym' (case only); the release description naming MNI152NLin2009cAsym is kept verbatim
- sub-PennEPI00024: coordsystem IntendedFor 'bids::derivatives/freesurfer/mri/T1.nii.gz' removed (target is in sourcedata/.../files/derivatives/, not in the BIDS tree)
- sub-PennEPI00024: coordsystem: release iEEGCoordinateSystem 'MNI152NLin6ASym' (and the file space label) written as the BIDS template label 'MNI152NLin6Asym' (case only); the release description naming MNI152NLin2009cAsym is kept verbatim
- sub-PennEPI00026: coordsystem IntendedFor 'bids::derivatives/freesurfer/mri/T1.nii.gz' removed (target is in sourcedata/.../files/derivatives/, not in the BIDS tree)
- sub-PennEPI00026: coordsystem: release iEEGCoordinateSystem 'MNI152NLin6ASym' (and the file space label) written as the BIDS template label 'MNI152NLin6Asym' (case only); the release description naming MNI152NLin2009cAsym is kept verbatim
- sub-PennEPI00027: coordsystem IntendedFor 'bids::derivatives/freesurfer/mri/T1.nii.gz' removed (target is in sourcedata/.../files/derivatives/, not in the BIDS tree)
- sub-PennEPI00027: coordsystem: release iEEGCoordinateSystem 'MNI152NLin6ASym' (and the file space label) written as the BIDS template label 'MNI152NLin6Asym' (case only); the release description naming MNI152NLin2009cAsym is kept verbatim
- sub-PennEPI00028: coordsystem IntendedFor 'bids::derivatives/freesurfer/mri/T1.nii.gz' removed (target is in sourcedata/.../files/derivatives/, not in the BIDS tree)
- sub-PennEPI00028: coordsystem: release iEEGCoordinateSystem 'MNI152NLin6ASym' (and the file space label) written as the BIDS template label 'MNI152NLin6Asym' (case only); the release description naming MNI152NLin2009cAsym is kept verbatim
- sub-PennEPI00029: coordsystem IntendedFor 'bids::derivatives/freesurfer/mri/T1.nii.gz' removed (target is in sourcedata/.../files/derivatives/, not in the BIDS tree)
- sub-PennEPI00029: coordsystem: release iEEGCoordinateSystem 'MNI152NLin6ASym' (and the file space label) written as the BIDS template label 'MNI152NLin6Asym' (case only); the release description naming MNI152NLin2009cAsym is kept verbatim
- sub-PennEPI00030: coordsystem IntendedFor 'bids::derivatives/freesurfer/mri/T1.nii.gz' removed (target is in sourcedata/.../files/derivatives/, not in the BIDS tree)
- sub-PennEPI00030: coordsystem: release iEEGCoordinateSystem 'MNI152NLin6ASym' (and the file space label) written as the BIDS template label 'MNI152NLin6Asym' (case only); the release description naming MNI152NLin2009cAsym is kept verbatim
- sub-PennEPI00031: coordsystem IntendedFor 'bids::derivatives/freesurfer/mri/T1.nii.gz' removed (target is in sourcedata/.../files/derivatives/, not in the BIDS tree)
- sub-PennEPI00031: coordsystem: release iEEGCoordinateSystem 'MNI152NLin6ASym' (and the file space label) written as the BIDS template label 'MNI152NLin6Asym' (case only); the release description naming MNI152NLin2009cAsym is kept verbatim
- sub-PennEPI00032: no electrodes.tsv/coordsystem.json in the release: electrodes.tsv lists the 94 iEEG contacts of the channel list with coordinates n/a (coordsystem Other, units n/a); Oct 2026: 58 contacts filled from ds004100 sub-HUP150 (fsaverage, mm; signal identity, see 'Overlap with OpenNeuro ds004100'); 2026-12-21: replaced by x/y/z and roi from the release's iEEG-recon table sourcedata/pennsieve-608-v1/files/derivatives/ieeg_recon/module4/electrodes2ROI_mni.csv for 93 of 94 contacts (RH12 is not in the table), coordsystem.json as for the release-localised subjects (MNI152NLin6Asym)
- sub-PennEPI00033: coordsystem IntendedFor 'bids::derivatives/freesurfer/mri/T1.nii.gz' removed (target is in sourcedata/.../files/derivatives/, not in the BIDS tree)
- sub-PennEPI00033: coordsystem: release iEEGCoordinateSystem 'MNI152NLin6ASym' (and the file space label) written as the BIDS template label 'MNI152NLin6Asym' (case only); the release description naming MNI152NLin2009cAsym is kept verbatim
- sub-PennEPI00034: coordsystem IntendedFor 'bids::derivatives/freesurfer/mri/T1.nii.gz' removed (target is in sourcedata/.../files/derivatives/, not in the BIDS tree)
- sub-PennEPI00034: coordsystem: release iEEGCoordinateSystem 'MNI152NLin6ASym' (and the file space label) written as the BIDS template label 'MNI152NLin6Asym' (case only); the release description naming MNI152NLin2009cAsym is kept verbatim
- sub-PennEPI00035: coordsystem IntendedFor 'bids::derivatives/freesurfer/mri/T1.nii.gz' removed (target is in sourcedata/.../files/derivatives/, not in the BIDS tree)
- sub-PennEPI00035: coordsystem: release iEEGCoordinateSystem 'MNI152NLin6ASym' (and the file space label) written as the BIDS template label 'MNI152NLin6Asym' (case only); the release description naming MNI152NLin2009cAsym is kept verbatim
- sub-PennEPI00036: coordsystem IntendedFor 'bids::derivatives/freesurfer/mri/T1.nii.gz' removed (target is in sourcedata/.../files/derivatives/, not in the BIDS tree)
- sub-PennEPI00036: coordsystem: release iEEGCoordinateSystem 'MNI152NLin6ASym' (and the file space label) written as the BIDS template label 'MNI152NLin6Asym' (case only); the release description naming MNI152NLin2009cAsym is kept verbatim
- sub-PennEPI00037: coordsystem IntendedFor 'bids::derivatives/freesurfer/mri/T1.nii.gz' removed (target is in sourcedata/.../files/derivatives/, not in the BIDS tree)
- sub-PennEPI00037: coordsystem: release iEEGCoordinateSystem 'MNI152NLin6ASym' (and the file space label) written as the BIDS template label 'MNI152NLin6Asym' (case only); the release description naming MNI152NLin2009cAsym is kept verbatim
- sub-PennEPI00038: coordsystem IntendedFor 'bids::derivatives/freesurfer/mri/T1.nii.gz' removed (target is in sourcedata/.../files/derivatives/, not in the BIDS tree)
- sub-PennEPI00038: coordsystem: release iEEGCoordinateSystem 'MNI152NLin6ASym' (and the file space label) written as the BIDS template label 'MNI152NLin6Asym' (case only); the release description naming MNI152NLin2009cAsym is kept verbatim
- sub-PennEPI00039: coordsystem IntendedFor 'bids::derivatives/freesurfer/mri/T1.nii.gz' removed (target is in sourcedata/.../files/derivatives/, not in the BIDS tree)
- sub-PennEPI00039: coordsystem: release iEEGCoordinateSystem 'MNI152NLin6ASym' (and the file space label) written as the BIDS template label 'MNI152NLin6Asym' (case only); the release description naming MNI152NLin2009cAsym is kept verbatim
- sub-PennEPI00040: coordsystem IntendedFor 'bids::derivatives/freesurfer/mri/T1.nii.gz' removed (target is in sourcedata/.../files/derivatives/, not in the BIDS tree)
- sub-PennEPI00040: coordsystem: release iEEGCoordinateSystem 'MNI152NLin6ASym' (and the file space label) written as the BIDS template label 'MNI152NLin6Asym' (case only); the release description naming MNI152NLin2009cAsym is kept verbatim
- sub-PennEPI00041: no electrodes.tsv/coordsystem.json in the release: electrodes.tsv lists the 162 iEEG contacts of the channel list with coordinates n/a (coordsystem Other, units n/a); Oct 2026: 79 contacts filled from ds004100 sub-HUP163 (fsaverage, mm; signal identity, see 'Overlap with OpenNeuro ds004100')
- sub-PennEPI00042: no electrodes.tsv/coordsystem.json in the release: electrodes.tsv lists the 178 iEEG contacts of the channel list with coordinates n/a (coordsystem Other, units n/a); Oct 2026: 94 contacts filled from ds004100 sub-HUP164 (fsaverage, mm; signal identity, see 'Overlap with OpenNeuro ds004100')
- sub-PennEPI00043: coordsystem IntendedFor 'bids::derivatives/freesurfer/mri/T1.nii.gz' removed (target is in sourcedata/.../files/derivatives/, not in the BIDS tree)
- sub-PennEPI00043: coordsystem: release iEEGCoordinateSystem 'MNI152NLin6ASym' (and the file space label) written as the BIDS template label 'MNI152NLin6Asym' (case only); the release description naming MNI152NLin2009cAsym is kept verbatim
- sub-PennEPI00044: no electrodes.tsv/coordsystem.json in the release: electrodes.tsv lists the 170 iEEG contacts of the channel list with coordinates n/a (coordsystem Other, units n/a); Oct 2026: 113 contacts filled from ds004100 sub-HUP166 (fsaverage, mm; signal identity, see 'Overlap with OpenNeuro ds004100')
- sub-PennEPI00045: coordsystem IntendedFor 'bids::derivatives/freesurfer/mri/T1.nii.gz' removed (target is in sourcedata/.../files/derivatives/, not in the BIDS tree)
- sub-PennEPI00045: coordsystem: release iEEGCoordinateSystem 'MNI152NLin6ASym' (and the file space label) written as the BIDS template label 'MNI152NLin6Asym' (case only); the release description naming MNI152NLin2009cAsym is kept verbatim
- sub-PennEPI00046: coordsystem IntendedFor 'bids::derivatives/freesurfer/mri/T1.nii.gz' removed (target is in sourcedata/.../files/derivatives/, not in the BIDS tree)
- sub-PennEPI00046: coordsystem: release iEEGCoordinateSystem 'MNI152NLin6ASym' (and the file space label) written as the BIDS template label 'MNI152NLin6Asym' (case only); the release description naming MNI152NLin2009cAsym is kept verbatim
- sub-PennEPI00047: coordsystem IntendedFor 'bids::derivatives/freesurfer/mri/T1.nii.gz' removed (target is in sourcedata/.../files/derivatives/, not in the BIDS tree)
- sub-PennEPI00047: coordsystem: release iEEGCoordinateSystem 'MNI152NLin6ASym' (and the file space label) written as the BIDS template label 'MNI152NLin6Asym' (case only); the release description naming MNI152NLin2009cAsym is kept verbatim
- sub-PennEPI00048: coordsystem IntendedFor 'bids::derivatives/freesurfer/mri/T1.nii.gz' removed (target is in sourcedata/.../files/derivatives/, not in the BIDS tree)
- sub-PennEPI00048: coordsystem: release iEEGCoordinateSystem 'MNI152NLin6ASym' (and the file space label) written as the BIDS template label 'MNI152NLin6Asym' (case only); the release description naming MNI152NLin2009cAsym is kept verbatim
- sub-PennEPI00049: coordsystem IntendedFor 'bids::derivatives/freesurfer/mri/T1.nii.gz' removed (target is in sourcedata/.../files/derivatives/, not in the BIDS tree)
- sub-PennEPI00049: coordsystem: release iEEGCoordinateSystem 'MNI152NLin6ASym' (and the file space label) written as the BIDS template label 'MNI152NLin6Asym' (case only); the release description naming MNI152NLin2009cAsym is kept verbatim
- sub-PennEPI00050: coordsystem IntendedFor 'bids::derivatives/freesurfer/mri/T1.nii.gz' removed (target is in sourcedata/.../files/derivatives/, not in the BIDS tree)
- sub-PennEPI00050: coordsystem: release iEEGCoordinateSystem 'MNI152NLin6ASym' (and the file space label) written as the BIDS template label 'MNI152NLin6Asym' (case only); the release description naming MNI152NLin2009cAsym is kept verbatim
- sub-PennEPI00051: coordsystem IntendedFor 'bids::derivatives/freesurfer/mri/T1.nii.gz' removed (target is in sourcedata/.../files/derivatives/, not in the BIDS tree)
- sub-PennEPI00051: coordsystem: release iEEGCoordinateSystem 'MNI152NLin6ASym' (and the file space label) written as the BIDS template label 'MNI152NLin6Asym' (case only); the release description naming MNI152NLin2009cAsym is kept verbatim
- sub-PennEPI00052: no electrodes.tsv/coordsystem.json in the release: electrodes.tsv lists the 142 iEEG contacts of the channel list with coordinates n/a (coordsystem Other, units n/a)
- sub-PennEPI00053: coordsystem IntendedFor 'bids::derivatives/freesurfer/mri/T1.nii.gz' removed (target is in sourcedata/.../files/derivatives/, not in the BIDS tree)
- sub-PennEPI00053: coordsystem: release iEEGCoordinateSystem 'MNI152NLin6ASym' (and the file space label) written as the BIDS template label 'MNI152NLin6Asym' (case only); the release description naming MNI152NLin2009cAsym is kept verbatim
- sub-PennEPI00054: coordsystem IntendedFor 'bids::derivatives/freesurfer/mri/T1.nii.gz' removed (target is in sourcedata/.../files/derivatives/, not in the BIDS tree)
- sub-PennEPI00054: coordsystem: release iEEGCoordinateSystem 'MNI152NLin6ASym' (and the file space label) written as the BIDS template label 'MNI152NLin6Asym' (case only); the release description naming MNI152NLin2009cAsym is kept verbatim
- sub-PennEPI00055: coordsystem IntendedFor 'bids::derivatives/freesurfer/mri/T1.nii.gz' removed (target is in sourcedata/.../files/derivatives/, not in the BIDS tree)
- sub-PennEPI00055: coordsystem: release iEEGCoordinateSystem 'MNI152NLin6ASym' (and the file space label) written as the BIDS template label 'MNI152NLin6Asym' (case only); the release description naming MNI152NLin2009cAsym is kept verbatim
- sub-PennEPI00056: coordsystem IntendedFor 'bids::derivatives/freesurfer/mri/T1.nii.gz' removed (target is in sourcedata/.../files/derivatives/, not in the BIDS tree)
- sub-PennEPI00056: coordsystem: release iEEGCoordinateSystem 'MNI152NLin6ASym' (and the file space label) written as the BIDS template label 'MNI152NLin6Asym' (case only); the release description naming MNI152NLin2009cAsym is kept verbatim
- sub-PennEPI00057: coordsystem IntendedFor 'bids::derivatives/freesurfer/mri/T1.nii.gz' removed (target is in sourcedata/.../files/derivatives/, not in the BIDS tree)
- sub-PennEPI00057: coordsystem: release iEEGCoordinateSystem 'MNI152NLin6ASym' (and the file space label) written as the BIDS template label 'MNI152NLin6Asym' (case only); the release description naming MNI152NLin2009cAsym is kept verbatim
- sub-PennEPI00058: coordsystem IntendedFor 'bids::derivatives/freesurfer/mri/T1.nii.gz' removed (target is in sourcedata/.../files/derivatives/, not in the BIDS tree)
- sub-PennEPI00058: coordsystem: release iEEGCoordinateSystem 'MNI152NLin6ASym' (and the file space label) written as the BIDS template label 'MNI152NLin6Asym' (case only); the release description naming MNI152NLin2009cAsym is kept verbatim
- sub-PennEPI00059: coordsystem IntendedFor 'bids::derivatives/freesurfer/mri/T1.nii.gz' removed (target is in sourcedata/.../files/derivatives/, not in the BIDS tree)
- sub-PennEPI00059: coordsystem: release iEEGCoordinateSystem 'MNI152NLin6ASym' (and the file space label) written as the BIDS template label 'MNI152NLin6Asym' (case only); the release description naming MNI152NLin2009cAsym is kept verbatim
- sub-PennEPI00060: coordsystem IntendedFor 'bids::derivatives/freesurfer/mri/T1.nii.gz' removed (target is in sourcedata/.../files/derivatives/, not in the BIDS tree)
- sub-PennEPI00060: coordsystem: release iEEGCoordinateSystem 'MNI152NLin6ASym' (and the file space label) written as the BIDS template label 'MNI152NLin6Asym' (case only); the release description naming MNI152NLin2009cAsym is kept verbatim
- sub-PennEPI00061: no electrodes.tsv/coordsystem.json in the release: electrodes.tsv lists the 166 iEEG contacts of the channel list with coordinates n/a (coordsystem Other, units n/a); Oct 2026: 86 contacts filled from ds004100 sub-HUP188 (fsaverage, mm; signal identity, see 'Overlap with OpenNeuro ds004100')
- sub-PennEPI00063: coordsystem IntendedFor 'bids::derivatives/freesurfer/mri/T1.nii.gz' removed (target is in sourcedata/.../files/derivatives/, not in the BIDS tree)
- sub-PennEPI00063: coordsystem: release iEEGCoordinateSystem 'MNI152NLin6ASym' (and the file space label) written as the BIDS template label 'MNI152NLin6Asym' (case only); the release description naming MNI152NLin2009cAsym is kept verbatim
- sub-PennEPI00064: coordsystem IntendedFor 'bids::derivatives/freesurfer/mri/T1.nii.gz' removed (target is in sourcedata/.../files/derivatives/, not in the BIDS tree)
- sub-PennEPI00064: coordsystem: release iEEGCoordinateSystem 'MNI152NLin6ASym' (and the file space label) written as the BIDS template label 'MNI152NLin6Asym' (case only); the release description naming MNI152NLin2009cAsym is kept verbatim
- sub-PennEPI00065: coordsystem IntendedFor 'bids::derivatives/freesurfer/mri/T1.nii.gz' removed (target is in sourcedata/.../files/derivatives/, not in the BIDS tree)
- sub-PennEPI00065: coordsystem: release iEEGCoordinateSystem 'MNI152NLin6ASym' (and the file space label) written as the BIDS template label 'MNI152NLin6Asym' (case only); the release description naming MNI152NLin2009cAsym is kept verbatim
- sub-PennEPI00066: coordsystem IntendedFor 'bids::derivatives/freesurfer/mri/T1.nii.gz' removed (target is in sourcedata/.../files/derivatives/, not in the BIDS tree)
- sub-PennEPI00066: coordsystem: release iEEGCoordinateSystem 'MNI152NLin6ASym' (and the file space label) written as the BIDS template label 'MNI152NLin6Asym' (case only); the release description naming MNI152NLin2009cAsym is kept verbatim
- sub-PennEPI00067: coordsystem IntendedFor 'bids::derivatives/freesurfer/mri/T1.nii.gz' removed (target is in sourcedata/.../files/derivatives/, not in the BIDS tree)
- sub-PennEPI00067: coordsystem: release iEEGCoordinateSystem 'MNI152NLin6ASym' (and the file space label) written as the BIDS template label 'MNI152NLin6Asym' (case only); the release description naming MNI152NLin2009cAsym is kept verbatim
- sub-PennEPI00069: coordsystem IntendedFor 'bids::derivatives/freesurfer/mri/T1.nii.gz' removed (target is in sourcedata/.../files/derivatives/, not in the BIDS tree)
- sub-PennEPI00069: coordsystem: release iEEGCoordinateSystem 'MNI152NLin6ASym' (and the file space label) written as the BIDS template label 'MNI152NLin6Asym' (case only); the release description naming MNI152NLin2009cAsym is kept verbatim
- sub-PennEPI00070: coordsystem IntendedFor 'bids::derivatives/freesurfer/mri/T1.nii.gz' removed (target is in sourcedata/.../files/derivatives/, not in the BIDS tree)
- sub-PennEPI00070: coordsystem: release iEEGCoordinateSystem 'MNI152NLin6ASym' (and the file space label) written as the BIDS template label 'MNI152NLin6Asym' (case only); the release description naming MNI152NLin2009cAsym is kept verbatim
- sub-PennEPI00071: coordsystem IntendedFor 'bids::derivatives/freesurfer/mri/T1.nii.gz' removed (target is in sourcedata/.../files/derivatives/, not in the BIDS tree)
- sub-PennEPI00071: coordsystem: release iEEGCoordinateSystem 'MNI152NLin6ASym' (and the file space label) written as the BIDS template label 'MNI152NLin6Asym' (case only); the release description naming MNI152NLin2009cAsym is kept verbatim
- sub-PennEPI00074: coordsystem IntendedFor 'bids::derivatives/freesurfer/mri/T1.nii.gz' removed (target is in sourcedata/.../files/derivatives/, not in the BIDS tree)
- sub-PennEPI00074: coordsystem: release iEEGCoordinateSystem 'MNI152NLin6ASym' (and the file space label) written as the BIDS template label 'MNI152NLin6Asym' (case only); the release description naming MNI152NLin2009cAsym is kept verbatim
- sub-PennEPI00075: coordsystem IntendedFor 'bids::derivatives/freesurfer/mri/T1.nii.gz' removed (target is in sourcedata/.../files/derivatives/, not in the BIDS tree)
- sub-PennEPI00075: coordsystem: release iEEGCoordinateSystem 'MNI152NLin6ASym' (and the file space label) written as the BIDS template label 'MNI152NLin6Asym' (case only); the release description naming MNI152NLin2009cAsym is kept verbatim
- sub-PennEPI00077: coordsystem IntendedFor 'bids::derivatives/freesurfer/mri/T1.nii.gz' removed (target is in sourcedata/.../files/derivatives/, not in the BIDS tree)
- sub-PennEPI00077: coordsystem: release iEEGCoordinateSystem 'MNI152NLin6ASym' (and the file space label) written as the BIDS template label 'MNI152NLin6Asym' (case only); the release description naming MNI152NLin2009cAsym is kept verbatim
- sub-PennEPI00078: coordsystem IntendedFor 'bids::derivatives/freesurfer/mri/T1.nii.gz' removed (target is in sourcedata/.../files/derivatives/, not in the BIDS tree)
- sub-PennEPI00078: coordsystem: release iEEGCoordinateSystem 'MNI152NLin6ASym' (and the file space label) written as the BIDS template label 'MNI152NLin6Asym' (case only); the release description naming MNI152NLin2009cAsym is kept verbatim
- sub-PennEPI00080: coordsystem IntendedFor 'bids::derivatives/freesurfer/mri/T1.nii.gz' removed (target is in sourcedata/.../files/derivatives/, not in the BIDS tree)
- sub-PennEPI00080: coordsystem: release iEEGCoordinateSystem 'MNI152NLin6ASym' (and the file space label) written as the BIDS template label 'MNI152NLin6Asym' (case only); the release description naming MNI152NLin2009cAsym is kept verbatim
- sub-PennEPI00080: sub-PennEPI00080_ses-postimplant_task-clinical: 2 MEF channel(s) not in the release channels.tsv: ['Cz', 'Fz']
- sub-PennEPI00080: sub-PennEPI00080_ses-postimplant_task-clinical: 2 release channels.tsv row(s) without a MEF file: ['CZ', 'FZ']
- sub-PennEPI00081: coordsystem IntendedFor 'bids::derivatives/freesurfer/mri/T1.nii.gz' removed (target is in sourcedata/.../files/derivatives/, not in the BIDS tree)
- sub-PennEPI00081: coordsystem: release iEEGCoordinateSystem 'MNI152NLin6ASym' (and the file space label) written as the BIDS template label 'MNI152NLin6Asym' (case only); the release description naming MNI152NLin2009cAsym is kept verbatim
- sub-PennEPI00081: sub-PennEPI00081_ses-postimplant_task-clinical: 25 MEF channel(s) not in the release channels.tsv: ['Fp1', 'ROf01', 'ROf02', 'ROf03', 'ROf04', 'ROf05', 'ROf06', 'ROf07', 'ROf08', 'ROf09', 'ROf10', 'ROf11', 'ROf12', 'RPc01', 'RPc02', 'RPc03', 'RPc04', 'RPc05', 'RPc06', 'RPc07']
- sub-PennEPI00081: sub-PennEPI00081_ses-postimplant_task-clinical: 25 release channels.tsv row(s) without a MEF file: ['FP1', 'ROF01', 'ROF02', 'ROF03', 'ROF04', 'ROF05', 'ROF06', 'ROF07', 'ROF08', 'ROF09', 'ROF10', 'ROF11', 'ROF12', 'RPC01', 'RPC02', 'RPC03', 'RPC04', 'RPC05', 'RPC06', 'RPC07']
- sub-PennEPI00082: coordsystem IntendedFor 'bids::derivatives/freesurfer/mri/T1.nii.gz' removed (target is in sourcedata/.../files/derivatives/, not in the BIDS tree)
- sub-PennEPI00082: coordsystem: release iEEGCoordinateSystem 'MNI152NLin6ASym' (and the file space label) written as the BIDS template label 'MNI152NLin6Asym' (case only); the release description naming MNI152NLin2009cAsym is kept verbatim
- sub-PennEPI00082: sub-PennEPI00082_ses-postimplant_task-clinical: 2 MEF channel(s) not in the release channels.tsv: ['Cz', 'Fz']
- sub-PennEPI00082: sub-PennEPI00082_ses-postimplant_task-clinical: 2 release channels.tsv row(s) without a MEF file: ['CZ', 'FZ']
- sub-PennEPI00083: coordsystem IntendedFor 'bids::derivatives/freesurfer/mri/T1.nii.gz' removed (target is in sourcedata/.../files/derivatives/, not in the BIDS tree)
- sub-PennEPI00083: coordsystem: release iEEGCoordinateSystem 'MNI152NLin6ASym' (and the file space label) written as the BIDS template label 'MNI152NLin6Asym' (case only); the release description naming MNI152NLin2009cAsym is kept verbatim
- sub-PennEPI00084: coordsystem IntendedFor 'bids::derivatives/freesurfer/mri/T1.nii.gz' removed (target is in sourcedata/.../files/derivatives/, not in the BIDS tree)
- sub-PennEPI00084: coordsystem: release iEEGCoordinateSystem 'MNI152NLin6ASym' (and the file space label) written as the BIDS template label 'MNI152NLin6Asym' (case only); the release description naming MNI152NLin2009cAsym is kept verbatim
- sub-PennEPI00086: coordsystem IntendedFor 'bids::derivatives/freesurfer/mri/T1.nii.gz' removed (target is in sourcedata/.../files/derivatives/, not in the BIDS tree)
- sub-PennEPI00086: coordsystem: release iEEGCoordinateSystem 'MNI152NLin6ASym' (and the file space label) written as the BIDS template label 'MNI152NLin6Asym' (case only); the release description naming MNI152NLin2009cAsym is kept verbatim
- sub-PennEPI00087: coordsystem IntendedFor 'bids::derivatives/freesurfer/mri/T1.nii.gz' removed (target is in sourcedata/.../files/derivatives/, not in the BIDS tree)
- sub-PennEPI00087: coordsystem: release iEEGCoordinateSystem 'MNI152NLin6ASym' (and the file space label) written as the BIDS template label 'MNI152NLin6Asym' (case only); the release description naming MNI152NLin2009cAsym is kept verbatim
- sub-PennEPI00087: sub-PennEPI00087_ses-postimplant_task-clinical: 2 MEF channel(s) not in the release channels.tsv: ['Cz', 'Fz']
- sub-PennEPI00087: sub-PennEPI00087_ses-postimplant_task-clinical: 2 release channels.tsv row(s) without a MEF file: ['CZ', 'FZ']
- sub-PennEPI00088: coordsystem IntendedFor 'bids::derivatives/freesurfer/mri/T1.nii.gz' removed (target is in sourcedata/.../files/derivatives/, not in the BIDS tree)
- sub-PennEPI00088: coordsystem: release iEEGCoordinateSystem 'MNI152NLin6ASym' (and the file space label) written as the BIDS template label 'MNI152NLin6Asym' (case only); the release description naming MNI152NLin2009cAsym is kept verbatim
- sub-PennEPI00088: sub-PennEPI00088_ses-postimplant_task-clinical: 2 MEF channel(s) not in the release channels.tsv: ['Cz', 'Fz']
- sub-PennEPI00088: sub-PennEPI00088_ses-postimplant_task-clinical: 2 release channels.tsv row(s) without a MEF file: ['CZ', 'FZ']
- sub-PennEPI00089: coordsystem IntendedFor 'bids::derivatives/freesurfer/mri/T1.nii.gz' removed (target is in sourcedata/.../files/derivatives/, not in the BIDS tree)
- sub-PennEPI00089: coordsystem: release iEEGCoordinateSystem 'MNI152NLin6ASym' (and the file space label) written as the BIDS template label 'MNI152NLin6Asym' (case only); the release description naming MNI152NLin2009cAsym is kept verbatim
- sub-PennEPI00089: sub-PennEPI00089_ses-postimplant_task-clinical: 2 MEF channel(s) not in the release channels.tsv: ['Cz', 'Fz']
- sub-PennEPI00089: sub-PennEPI00089_ses-postimplant_task-clinical: 2 release channels.tsv row(s) without a MEF file: ['CZ', 'FZ']
- sub-PennEPI00090: coordsystem IntendedFor 'bids::derivatives/freesurfer/mri/T1.nii.gz' removed (target is in sourcedata/.../files/derivatives/, not in the BIDS tree)
- sub-PennEPI00090: coordsystem: release iEEGCoordinateSystem 'MNI152NLin6ASym' (and the file space label) written as the BIDS template label 'MNI152NLin6Asym' (case only); the release description naming MNI152NLin2009cAsym is kept verbatim
- sub-PennEPI00090: sub-PennEPI00090_ses-postimplant_task-clinical: 2 MEF channel(s) not in the release channels.tsv: ['Cz', 'Fz']
- sub-PennEPI00090: sub-PennEPI00090_ses-postimplant_task-clinical: 2 release channels.tsv row(s) without a MEF file: ['CZ', 'FZ']
- sub-PennEPI00091: coordsystem IntendedFor 'bids::derivatives/freesurfer/mri/T1.nii.gz' removed (target is in sourcedata/.../files/derivatives/, not in the BIDS tree)
- sub-PennEPI00091: coordsystem: release iEEGCoordinateSystem 'MNI152NLin6ASym' (and the file space label) written as the BIDS template label 'MNI152NLin6Asym' (case only); the release description naming MNI152NLin2009cAsym is kept verbatim
- sub-PennEPI00091: sub-PennEPI00091_ses-postimplant_task-clinical: 3 MEF channel(s) not in the release channels.tsv: ['Cz', 'Fp2', 'Fz']
- sub-PennEPI00091: sub-PennEPI00091_ses-postimplant_task-clinical: 3 release channels.tsv row(s) without a MEF file: ['CZ', 'FP2', 'FZ']
- sub-PennEPI00093: coordsystem IntendedFor 'bids::derivatives/freesurfer/mri/T1.nii.gz' removed (target is in sourcedata/.../files/derivatives/, not in the BIDS tree)
- sub-PennEPI00093: coordsystem: release iEEGCoordinateSystem 'MNI152NLin6ASym' (and the file space label) written as the BIDS template label 'MNI152NLin6Asym' (case only); the release description naming MNI152NLin2009cAsym is kept verbatim
- sub-PennEPI00095: coordsystem IntendedFor 'bids::derivatives/freesurfer/mri/T1.nii.gz' removed (target is in sourcedata/.../files/derivatives/, not in the BIDS tree)
- sub-PennEPI00095: coordsystem: release iEEGCoordinateSystem 'MNI152NLin6ASym' (and the file space label) written as the BIDS template label 'MNI152NLin6Asym' (case only); the release description naming MNI152NLin2009cAsym is kept verbatim
- sub-PennEPI00095: sub-PennEPI00095_ses-postimplant_task-clinical: 3 MEF channel(s) not in the release channels.tsv: ['Cz', 'Fp2', 'Fz']
- sub-PennEPI00095: sub-PennEPI00095_ses-postimplant_task-clinical: 3 release channels.tsv row(s) without a MEF file: ['CZ', 'FP2', 'FZ']
- sub-PennEPI00096: coordsystem IntendedFor 'bids::derivatives/freesurfer/mri/T1.nii.gz' removed (target is in sourcedata/.../files/derivatives/, not in the BIDS tree)
- sub-PennEPI00096: coordsystem: release iEEGCoordinateSystem 'MNI152NLin6ASym' (and the file space label) written as the BIDS template label 'MNI152NLin6Asym' (case only); the release description naming MNI152NLin2009cAsym is kept verbatim
- sub-PennEPI00096: sub-PennEPI00096_ses-postimplant_task-clinical: 2 MEF channel(s) not in the release channels.tsv: ['Cz', 'Fz']
- sub-PennEPI00096: sub-PennEPI00096_ses-postimplant_task-clinical: 2 release channels.tsv row(s) without a MEF file: ['CZ', 'FZ']
- sub-PennEPI00097: no electrodes.tsv/coordsystem.json in the release: electrodes.tsv lists the 162 iEEG contacts of the channel list with coordinates n/a (coordsystem Other, units n/a); 2026-12-21: x/y/z and roi from the release's iEEG-recon table sourcedata/pennsieve-646-v1/files/derivatives/ieeg_recon/module4/electrodes2ROI_mni.csv for 160 of 162 contacts (RPV12 and RT08 are not in the table), coordsystem.json as for the release-localised subjects (MNI152NLin6Asym)
- sub-PennEPI00098: coordsystem IntendedFor 'bids::derivatives/freesurfer/mri/T1.nii.gz' removed (target is in sourcedata/.../files/derivatives/, not in the BIDS tree)
- sub-PennEPI00098: coordsystem: release iEEGCoordinateSystem 'MNI152NLin6ASym' (and the file space label) written as the BIDS template label 'MNI152NLin6Asym' (case only); the release description naming MNI152NLin2009cAsym is kept verbatim
- sub-PennEPI00099: coordsystem IntendedFor 'bids::derivatives/freesurfer/mri/T1.nii.gz' removed (target is in sourcedata/.../files/derivatives/, not in the BIDS tree)
- sub-PennEPI00099: coordsystem: release iEEGCoordinateSystem 'MNI152NLin6ASym' (and the file space label) written as the BIDS template label 'MNI152NLin6Asym' (case only); the release description naming MNI152NLin2009cAsym is kept verbatim
- sub-PennEPI00102: no electrodes.tsv/coordsystem.json in the release: electrodes.tsv lists the 194 iEEG contacts of the channel list with coordinates n/a (coordsystem Other, units n/a)
- sub-PennEPI00102: sub-PennEPI00102_ses-postimplant_task-clinical: 2 MEF channel(s) not in the release channels.tsv: ['Cz', 'Fz']
- sub-PennEPI00102: sub-PennEPI00102_ses-postimplant_task-clinical: 2 release channels.tsv row(s) without a MEF file: ['CZ', 'FZ']
- sub-PennEPI00103: coordsystem IntendedFor 'bids::derivatives/freesurfer/mri/T1.nii.gz' removed (target is in sourcedata/.../files/derivatives/, not in the BIDS tree)
- sub-PennEPI00103: coordsystem: release iEEGCoordinateSystem 'MNI152NLin6ASym' (and the file space label) written as the BIDS template label 'MNI152NLin6Asym' (case only); the release description naming MNI152NLin2009cAsym is kept verbatim
- sub-PennEPI00105: coordsystem IntendedFor 'bids::derivatives/freesurfer/mri/T1.nii.gz' removed (target is in sourcedata/.../files/derivatives/, not in the BIDS tree)
- sub-PennEPI00105: coordsystem: release iEEGCoordinateSystem 'MNI152NLin6ASym' (and the file space label) written as the BIDS template label 'MNI152NLin6Asym' (case only); the release description naming MNI152NLin2009cAsym is kept verbatim
- sub-PennEPI00106: coordsystem IntendedFor 'bids::derivatives/freesurfer/mri/T1.nii.gz' removed (target is in sourcedata/.../files/derivatives/, not in the BIDS tree)
- sub-PennEPI00106: coordsystem: release iEEGCoordinateSystem 'MNI152NLin6ASym' (and the file space label) written as the BIDS template label 'MNI152NLin6Asym' (case only); the release description naming MNI152NLin2009cAsym is kept verbatim
- sub-PennEPI00106: sub-PennEPI00106_ses-postimplant_task-clinical: 3 MEF channel(s) not in the release channels.tsv: ['Cz', 'Fp1', 'Fz']
- sub-PennEPI00106: sub-PennEPI00106_ses-postimplant_task-clinical: 3 release channels.tsv row(s) without a MEF file: ['CZ', 'FP1', 'FZ']
- sub-PennEPI00107: coordsystem IntendedFor 'bids::derivatives/freesurfer/mri/T1.nii.gz' removed (target is in sourcedata/.../files/derivatives/, not in the BIDS tree)
- sub-PennEPI00107: coordsystem: release iEEGCoordinateSystem 'MNI152NLin6ASym' (and the file space label) written as the BIDS template label 'MNI152NLin6Asym' (case only); the release description naming MNI152NLin2009cAsym is kept verbatim
- sub-PennEPI00108: no electrodes.tsv/coordsystem.json in the release: electrodes.tsv lists the 178 iEEG contacts of the channel list with coordinates n/a (coordsystem Other, units n/a)
- sub-PennEPI00110: coordsystem IntendedFor 'bids::derivatives/freesurfer/mri/T1.nii.gz' removed (target is in sourcedata/.../files/derivatives/, not in the BIDS tree)
- sub-PennEPI00110: coordsystem: release iEEGCoordinateSystem 'MNI152NLin6ASym' (and the file space label) written as the BIDS template label 'MNI152NLin6Asym' (case only); the release description naming MNI152NLin2009cAsym is kept verbatim
- sub-PennEPI00113: coordsystem IntendedFor 'bids::derivatives/freesurfer/mri/T1.nii.gz' removed (target is in sourcedata/.../files/derivatives/, not in the BIDS tree)
- sub-PennEPI00113: coordsystem: release iEEGCoordinateSystem 'MNI152NLin6ASym' (and the file space label) written as the BIDS template label 'MNI152NLin6Asym' (case only); the release description naming MNI152NLin2009cAsym is kept verbatim
- sub-PennEPI00125: coordsystem IntendedFor 'bids::derivatives/freesurfer/mri/T1.nii.gz' removed (target is in sourcedata/.../files/derivatives/, not in the BIDS tree)
- sub-PennEPI00125: coordsystem: release iEEGCoordinateSystem 'MNI152NLin6ASym' (and the file space label) written as the BIDS template label 'MNI152NLin6Asym' (case only); the release description naming MNI152NLin2009cAsym is kept verbatim
- sub-PennEPI00127: coordsystem IntendedFor 'bids::derivatives/freesurfer/mri/T1.nii.gz' removed (target is in sourcedata/.../files/derivatives/, not in the BIDS tree)
- sub-PennEPI00127: coordsystem: release iEEGCoordinateSystem 'MNI152NLin6ASym' (and the file space label) written as the BIDS template label 'MNI152NLin6Asym' (case only); the release description naming MNI152NLin2009cAsym is kept verbatim
- sub-PennEPI00128: coordsystem IntendedFor 'bids::derivatives/freesurfer/mri/T1.nii.gz' removed (target is in sourcedata/.../files/derivatives/, not in the BIDS tree)
- sub-PennEPI00128: coordsystem: release iEEGCoordinateSystem 'MNI152NLin6ASym' (and the file space label) written as the BIDS template label 'MNI152NLin6Asym' (case only); the release description naming MNI152NLin2009cAsym is kept verbatim
- sub-PennEPI00129: coordsystem IntendedFor 'bids::derivatives/freesurfer/mri/T1.nii.gz' removed (target is in sourcedata/.../files/derivatives/, not in the BIDS tree)
- sub-PennEPI00129: coordsystem: release iEEGCoordinateSystem 'MNI152NLin6ASym' (and the file space label) written as the BIDS template label 'MNI152NLin6Asym' (case only); the release description naming MNI152NLin2009cAsym is kept verbatim
- sub-PennEPI00130: coordsystem IntendedFor 'bids::derivatives/freesurfer/mri/T1.nii.gz' removed (target is in sourcedata/.../files/derivatives/, not in the BIDS tree)
- sub-PennEPI00130: coordsystem: release iEEGCoordinateSystem 'MNI152NLin6ASym' (and the file space label) written as the BIDS template label 'MNI152NLin6Asym' (case only); the release description naming MNI152NLin2009cAsym is kept verbatim
- sub-PennEPI00131: coordsystem IntendedFor 'bids::derivatives/freesurfer/mri/T1.nii.gz' removed (target is in sourcedata/.../files/derivatives/, not in the BIDS tree)
- sub-PennEPI00131: coordsystem: release iEEGCoordinateSystem 'MNI152NLin6ASym' (and the file space label) written as the BIDS template label 'MNI152NLin6Asym' (case only); the release description naming MNI152NLin2009cAsym is kept verbatim
- sub-PennEPI00134: coordsystem IntendedFor 'bids::derivatives/freesurfer/mri/T1.nii.gz' removed (target is in sourcedata/.../files/derivatives/, not in the BIDS tree)
- sub-PennEPI00134: coordsystem: release iEEGCoordinateSystem 'MNI152NLin6ASym' (and the file space label) written as the BIDS template label 'MNI152NLin6Asym' (case only); the release description naming MNI152NLin2009cAsym is kept verbatim
- sub-PennEPI00135: coordsystem IntendedFor 'bids::derivatives/freesurfer/mri/T1.nii.gz' removed (target is in sourcedata/.../files/derivatives/, not in the BIDS tree)
- sub-PennEPI00135: coordsystem: release iEEGCoordinateSystem 'MNI152NLin6ASym' (and the file space label) written as the BIDS template label 'MNI152NLin6Asym' (case only); the release description naming MNI152NLin2009cAsym is kept verbatim
- sub-PennEPI00136: coordsystem IntendedFor 'bids::derivatives/freesurfer/mri/T1.nii.gz' removed (target is in sourcedata/.../files/derivatives/, not in the BIDS tree)
- sub-PennEPI00136: coordsystem: release iEEGCoordinateSystem 'MNI152NLin6ASym' (and the file space label) written as the BIDS template label 'MNI152NLin6Asym' (case only); the release description naming MNI152NLin2009cAsym is kept verbatim
- sub-PennEPI00137: coordsystem IntendedFor 'bids::derivatives/freesurfer/mri/T1.nii.gz' removed (target is in sourcedata/.../files/derivatives/, not in the BIDS tree)
- sub-PennEPI00137: coordsystem: release iEEGCoordinateSystem 'MNI152NLin6ASym' (and the file space label) written as the BIDS template label 'MNI152NLin6Asym' (case only); the release description naming MNI152NLin2009cAsym is kept verbatim
- sub-PennEPI00138: coordsystem IntendedFor 'bids::derivatives/freesurfer/mri/T1.nii.gz' removed (target is in sourcedata/.../files/derivatives/, not in the BIDS tree)
- sub-PennEPI00138: coordsystem: release iEEGCoordinateSystem 'MNI152NLin6ASym' (and the file space label) written as the BIDS template label 'MNI152NLin6Asym' (case only); the release description naming MNI152NLin2009cAsym is kept verbatim
- sub-PennEPI00163: coordsystem IntendedFor 'bids::derivatives/freesurfer/mri/T1.nii.gz' removed (target is in sourcedata/.../files/derivatives/, not in the BIDS tree)
- sub-PennEPI00163: coordsystem: release iEEGCoordinateSystem 'MNI152NLin6ASym' (and the file space label) written as the BIDS template label 'MNI152NLin6Asym' (case only); the release description naming MNI152NLin2009cAsym is kept verbatim
- sub-PennEPI00211: no electrodes.tsv/coordsystem.json in the release: electrodes.tsv lists the 90 iEEG contacts of the channel list with coordinates n/a (coordsystem Other, units n/a)
- sub-PennEPI00212: no electrodes.tsv/coordsystem.json in the release: electrodes.tsv lists the 123 iEEG contacts of the channel list with coordinates n/a (coordsystem Other, units n/a)
- sub-PennEPI00214: coordsystem IntendedFor 'bids::derivatives/freesurfer/mri/T1.nii.gz' removed (target is in sourcedata/.../files/derivatives/, not in the BIDS tree)
- sub-PennEPI00214: coordsystem: release iEEGCoordinateSystem 'MNI152NLin6ASym' (and the file space label) written as the BIDS template label 'MNI152NLin6Asym' (case only); the release description naming MNI152NLin2009cAsym is kept verbatim

## Enrichment (NEMAR batch-3 enrichment lane)

**Task / paradigm.** "IEEG monitoring for diagnostic clinical purposes, secondary use of clinical data for research purposes" (TaskDescription in each *_task-clinical_ieeg.json); RecordingType discontinuous. Releases were migrated from IEEG.org and supplemented with metadata, imaging and derivatives on Epilepsy.Science (PennEPI00049 readme.md: "Previously published on ieeg.org as HUP173_phaseII").

**Recording system.** Natus Quantum in 103/103 releases with an ieeg.json; SamplingFrequency 1024 Hz (55), 512 Hz (37), 500 Hz (10), 256 Hz (1); hardware bandwidth e.g. 0.01-4000 Hz (PennEPI00049); PowerLineFrequency 60 Hz (*_ieeg.json). Median 130 iEEG channels per subject.

**Reference scheme.** Per subject in iEEGReference / iEEGGround (e.g. PennEPI00049: reference LE10, ground RE06) (*_ieeg.json).

**Electrode types.** Mostly SEEG (11954 of 12763 localised contacts), plus grid (368), strip (333) and depth (96) contacts; ElectrodeManufacturer e.g. AD-TECH (electrodes.tsv, ieeg.json).

**Localisation method.** iEEG-recon (Lucas et al. 2024, Epilepsia, doi:10.1111/epi.17863): CT-to-T1 coregistration, FreeSurfer labels (roi), MNI152 transformation (module4). 88 of 104 releases ship primary/.../*_space-MNI152NLin6ASym_electrodes.tsv (name, x, y, z, size, manufacturer, group, hemisphere, type, dimension, roi) and derivatives/ieeg_recon/module3/electrodes2ROI.csv (native mm/vox + roi) and module4/electrodes2ROI_mni.csv.

## Privacy
MEF headers: subject name, subject id, anonymised-name, institution and comment fields are empty in every channel of
every converted subject (checked by the converter; a non-empty value stops the subject); recording start times are in
January 2000, the IEEG.org de-identification epoch, not calendar dates; data unencrypted. Text files of the releases
(JSON/TSV/CSV/JSONL/logs) are copied with every calendar date set to day 01 (`date_scrub.tsv`; the unedited copies are
not part of this deposit). The scalp EEG EDF header has its patient field set to "X X X X" and its start date day set to
01 (`edf_scrub.tsv`). Ages are as released (age at intervention / at session, years). Imaging is not
redistributed from Version 1.0.5 (see 'Imaging is not redistributed in this copy').

## Ethics approval
University of Pennsylvania Human Research Protections Program, Institutional Review Boards (Protocol 703979, 811097, and/or 821778) (release dataset_description.json).

## Funding
National Institue of Neurological Disorders and Stroke of the National Institutes of Health K99NS138680; National Institue of Neurological Disorders and Stroke of the National Institutes of Health K23NS121401; National Institue of Neurological Disorders and Stroke of the National Institutes of Health R01NS125137; National Institue of Neurological Disorders and Stroke of the National Institutes of Health R01NS116504; National Institue of Neurological Disorders and Stroke of the National Institutes of Health U24NS134536; National Institue of Neurological Disorders and Stroke of the National Institutes of Health U24NS063930; National Institue of Neurological Disorders and Stroke of the National Institutes of Health R61NS125568; National Institue of Neurological Disorders and Stroke of the National Institutes of Health DP1NS122038; The Burroughs Welcome Fund.

## Licence
CC-BY-4.0 (Pennsieve licence "Creative Commons Attribution"; release dataset_description.json "CC-BY").

## Conversion
MEF 2.1 decoded with mef_lib_2_1 (github.com/benbrinkmann/mef_lib_2_1, Apache-2.0; block CRCs validated on the
compressed bytes). All channels of a recording share the same segment boundaries (checked). Every written sample was
compared with the decoded MEF sample (exact equality).

## Known issues / changes
- 2026-10-17 (QC): every PennEPI MEF recording begins with a placeholder block of one all-zero sample, flagged as a discontinuity in the MEF export; the conversion had written it as a 1-sample `run-01`. These `run-01` files and their `scans.tsv` rows were removed. Run numbering is unchanged, so these recordings start at `run-02`. The sample is still in the MEF originals in `sourcedata/`, and later batches skip it at conversion.
- 2026-10-28 (QC): 7,259 channels in 363 runs (19 subjects) are constant at int32 count 8388544, 8388607 or 8388480
  (|count| >= 8,388,000) for more than half of the run. A channel held at one value is not physiological, whatever the
  cause, so these channels are marked `bad` in `channels.tsv`, with the value and the fraction of samples in a new
  `status_description` column. The values are the MEF samples (see Conversion), so they are in the source. No release or
  format document states that they are amplifier saturation (documents checked: see the receipt), so they are not
  described as such. 234 of these runs are shorter than 1 s; in the long runs a few contacts are constant run after run
  (e.g. sub-PennEPI00138 RP08-RP10 in runs 08-30). A sample counts as constant if it equals the sample before or after
  it; fractions use every sample of runs up to 51,200 samples and 200 evenly spaced 256-sample windows otherwise (refined
  to 5,000 windows of 128 samples, or every sample, for channels at 25-75%). In 12 one-sample runs (sub-PennEPI00043
  run 17; sub-PennEPI00082 runs 182, 184, 321, 367, 405, 455, 525, 689, 758, 838, 948), 99-128 channels have their only
  sample at |count| >= 8,388,000; one sample cannot show a constant channel, so they are not marked. Method and
  per-channel values: `code/receipts/2026-10-22_constant-extreme-channels.md`.

| subject | runs affected | bad channels per run | runs |
|---|---|---|---|
| sub-PennEPI00006 | 1 of 32 | 71 | 02 |
| sub-PennEPI00023 | 4 of 21 | 5-25 | 02, 20-22 |
| sub-PennEPI00024 | 22 of 30 | 1-24 | 02, 11-31 |
| sub-PennEPI00026 | 15 of 15 | 1-8 | 02-16 |
| sub-PennEPI00028 | 2 of 20 | 26 | 02-03 |
| sub-PennEPI00031 | 1 of 38 | 4 | 02 |
| sub-PennEPI00034 | 1 of 13 | 188 | 04 |
| sub-PennEPI00035 | 2 of 19 | 9 | 02-03 |
| sub-PennEPI00038 | 13 of 35 | 4 | 24-36 |
| sub-PennEPI00039 | 17 of 23 | 7 | 08-24 |
| sub-PennEPI00043 | 1 of 41 | 2 | 02 |
| sub-PennEPI00082 | 246 of 959 | 1-129 | 011-014, 022, 025-027, 035-037, 043-073, 077-086, 088, 090, 093-106, 110-115, 117, 119, 121-124, 130, 134, 141, 143-144, 146, 171, 180, 183, 186, 194-195, 204-208, 213, 216, 218, 241-242, 258-259, 274, 276-286, 293-295, 297, 329, 333, 342, 347, 360-363, 380-385, 407-414, 442, 453-454, 456, 468-469, 471-472, 474-478, 507, 524, 530, 545-560, 577, 583, 586, 588-592, 599-600, 602-608, 615, 624-626, 628, 636, 642, 683, 709-711, 715, 728, 730, 736-740, 762-764, 775, 779, 790, 807, 813, 830, 843-844, 846, 856, 858, 860, 864, 874, 886-887, 899, 908, 913, 915, 917-918, 921-924, 939-940, 944-945, 947, 959-960 |
| sub-PennEPI00096 | 6 of 11 | 2 | 02-07 |
| sub-PennEPI00107 | 1 of 11 | 1 | 12 |
| sub-PennEPI00108 | 2 of 23 | 1-127 | 14-15 |
| sub-PennEPI00131 | 1 of 12 | 110 | 03 |
| sub-PennEPI00134 | 1 of 24 | 2 | 02 |
| sub-PennEPI00135 | 2 of 16 | 7-128 | 09, 12 |
| sub-PennEPI00138 | 25 of 29 | 3-141 | 04-05, 08-30 |

- 2026-10-29 (QC): channels also hold one int32 count with |count| >= 8,388,000 (8388607, 8388544 or 8388480) on
  consecutive samples in shorter stretches. Every stretch of at least 1 s is an `artifact` row in the run's events.tsv
  (onset, duration, sample, channel, held value; columns in task-clinical_events.json): 631,968 rows on 22,713 channels
  in 894 runs of 61 subjects, 5,862.9 channel-hours, of which 525.2 on channels not marked `bad`; the 3,176 stretches of
  at least 10 s hold 5,462.6 channel-hours. Shorter stretches are not listed. Every sample of every run was read; with
  all samples, the `bad` channels above are exactly the channels in a stretch for more than half of their run. As for
  those channels, the held values are the MEF samples and no source states their cause. Per-subject and per-run
  counts: `code/receipts/2026-10-29_pinned-stretches.md`.
- 2026-11-22 (QC): the 32 subjects of batches b09-b12 were converted without the two QC steps above; both are now
  applied with the same rules, from one read of every int32 sample of their 585 runs. 1,907 channels in 33 runs of
  14 subjects are in a held stretch for more than half of their run and are `bad`, with the value(s) and fraction in
  `status_description` (14 of these runs are shorter than 1 s). 191,445 stretches of at least 1 s on 13,782 channels
  in 471 runs of the 32 subjects are `artifact` rows in events.tsv: 624.1 channel-hours, of which 155.1 on channels
  not `bad`; the 1,072 stretches of at least 10 s hold 499.6 channel-hours. Method and per-subject counts:
  `code/receipts/2026-11-22_held-stretches-b09-b12.md`.

| subject | runs affected | bad channels per run | runs |
|---|---|---|---|
| sub-PennEPI00047 | 1 of 40 | 19 | 02 |
| sub-PennEPI00050 | 1 of 28 | 24 | 02 |
| sub-PennEPI00053 | 1 of 17 | 1 | 17 |
| sub-PennEPI00055 | 6 of 23 | 31-95 | 19-24 |
| sub-PennEPI00059 | 1 of 17 | 12 | 03 |
| sub-PennEPI00065 | 5 of 18 | 10 | 02-06 |
| sub-PennEPI00069 | 2 of 12 | 9 | 02-03 |
| sub-PennEPI00070 | 1 of 17 | 28 | 02 |
| sub-PennEPI00071 | 1 of 28 | 9 | 02 |
| sub-PennEPI00075 | 4 of 23 | 62-120 | 06-09 |
| sub-PennEPI00077 | 2 of 16 | 7-8 | 08-09 |
| sub-PennEPI00080 | 5 of 19 | 96-238 | 03, 07-08, 11-12 |
| sub-PennEPI00084 | 2 of 14 | 1-2 | 07, 09 |
| sub-PennEPI00097 | 1 of 14 | 126 | 07 |

## Citation and contact

Nishant Sinha, Erin C. Conrad, Kathryn A. Davis, Joost B. Wagenaar, Brian Litt. "PennEPI: Penn Epilepsy Center multimodal intracranial EEG (IEEG.org migration)". https://epilepsy.science/collections/590/version/2. This deposit is a converted from upstream recordings BIDS conversion of that release.

## Licence and ethics status (2026-12-02)

- Licence recorded for this deposit: CC-BY-4.0.
- Ethics approvals recorded in dataset_description.json: University of Pennsylvania Human Research Protections Program, Institutional Review Boards (Protocol 703979, 811097, and/or 821778).

## At a glance

- 103 participant(s); task(s): EEG, clinical (conversion is converted from upstream recordings).
