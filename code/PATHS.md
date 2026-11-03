# Absolute paths in `code/` (close-out, 3 Nov 2026)

The conversion scripts were run on Voyager (SDSC) inside Kubernetes Jobs and keep the paths of that environment. They are listed here instead of being edited, so the scripts stay exactly as run. To re-run a script, replace each path with the location named in the last column.

| file | line | path as written | what it is / what to use |
|---|---|---|---|
| `code/jfb1030_nm000438_ds004100_identity.py` | 45 | `/voyager/ceph/groups/sdp190/bpinto/ieeg-nemar-20261005/harness/laneB_nemar/node_modules/nemar-cli/package.json` | campaign tooling, not shipped here (not needed to read the data) |
| `code/b3w8_convert_pennepi.py` | 27 | `/voyager/ceph/groups/sdp190/bpinto/ieeg-nemar-20261005` | campaign root on Voyager (`$R`/`W`); replace with your own working directory |
| `code/b3w8_convert_pennepi.py` | 28 | `/work/c-pennepi` | scratch directory inside the Kubernetes Job (emptyDir); any temporary directory works |
| `code/b3w8_convert_pennepi.py` | 45 | `/work/c-pennepi/chain/SKIP_ZERO_LEAD` | scratch directory inside the Kubernetes Job (emptyDir); any temporary directory works |
