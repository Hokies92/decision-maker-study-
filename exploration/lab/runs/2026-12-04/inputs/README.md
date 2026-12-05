# Inputs carried into the 2026-12-04 run

`from_2026-12-03/` holds unchanged copies of files from the earlier lab run, which is not merged to `main`
(branch `explore/lab-2026-12-03`, commit `c6821744992e6ca3a6711699babc1f4b0b3a5eaf`, PR #67). They are read only by
`scripts/L10_lm04_meta_matrix.py`, which compares today's outputs with earlier ones. None of them was accepted by Scott
(no verdict comments on PR #67), so none is an accepted output; they are earlier outputs used for pattern search only.

`inputs_manifest.csv` records each file's source path, commit and SHA-256; `scripts/run_all.py` re-checks the hashes.
