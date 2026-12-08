# Validation

The release was prepared and uploaded on 2026-12-08. Further terrain evaluation was stopped at the owner's request; uploading the prepared files was prioritized.

Completed checks: official dependency reconstruction and patch application; all 48 data files and 95,808 REP windows; strict REP model loading; reward history/reset and score mapping; five A1 mesh references; a two-update GPU PPO training run; strict checkpoint resume to update three; a one-epoch REP training smoke run; sampled score calibration; and an import/read audit showing zero accesses to the original source tree during the isolated resume test.

All numerical model and calibration values were preserved when historical metadata paths were normalized. See `validation/metadata_normalization.json` and `validation/source_invariants.json`.

The full two-terrain benchmark and single-robot viewer acceptance are not claimed complete. The smoke policy was not converged and is not distributed. No research-performance reproduction is claimed.
