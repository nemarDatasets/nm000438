# Paths in `code/`

The conversion scripts were run on Voyager (SDSC) inside Kubernetes Jobs. The machine-specific absolute paths in them were
replaced by placeholders on 2026-12-21 (NEMAR admin edit). To re-run a script, replace each placeholder with the location
named in the last column.

| file | line | path as written | what it is / what to use |
|---|---|---|---|
| `code/jfb1030_nm000438_ds004100_identity.py` | 45 | `<WORK_ROOT>/harness/laneB_nemar/node_modules/nemar-cli/package.json` | campaign tooling, not shipped here (not needed to read the data) |
| `code/b3w8_convert_pennepi.py` | 27 | `<WORK_ROOT>` | campaign root on Voyager (`R`); replace with your own working directory |
| `code/b3w8_convert_pennepi.py` | 28 | `{R}/work/c-pennepi` | campaign work directory (`W`) under `<WORK_ROOT>` |
| `code/b3w8_convert_pennepi.py` | 45 | `{R}/work/c-pennepi/chain/SKIP_ZERO_LEAD` | flag file under the campaign work directory (`W`); set env `SKIP_ZERO_LEAD` instead |
