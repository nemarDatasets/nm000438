# Conversion code

## Shipped helpers and provenance (close-out, 3 Nov 2026)

Conversion scripts: `code/b3w8_convert_pennepi.py`.

Files added in this commit, copied byte-identically from the campaign harness (no code was edited; origin paths: `W` = `<WORK_ROOT>` on Voyager, `P` = `projects/ieeg-nemar-handoff` in the campaign workspace):

| file | origin | sha256 | why |
|---|---|---|---|
| `code/b3w8_convert_pennepi.py` | `P/harness/b3w8_convert_pennepi.py` | `610e4d0e943e46eb6ff070342652916224f4fdcce59870db310a92b38f2c84c8` | conversion script (named in dataset_description.json GeneratedBy) |

On 2026-12-21 (NEMAR admin edit) the machine-specific paths in the scripts were replaced by placeholders, so the sha256 above is that of the file as added, not of the current file. The helper copies are the harness versions as of 3 Nov 2026. A helper may have been edited after this dataset was converted; the dataset files, not a re-run, are the reference.

Third-party Python packages imported (not shipped): `mne`, `numpy`, `requests`, `scipy`. Every other import resolves to the Python standard library or to a file in this `code/` folder.

The machine-specific paths of the conversion environment are written as placeholders; `PATHS.md` lists each one and what to use instead. Apart from those placeholders and the file names, the scripts are as run.
