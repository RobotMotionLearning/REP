# Release changes

- Fixed official dependencies in `upstream.lock.json`; distributable patches include project implementations without requiring a HIMLoco checkout.
- Limited task registration to A1. Removed terrain/velocity statistics managers, disabled BO imports and rollout statistics branches, and the inactive two-frame style network/reward.
- Preserved active reward coefficients, observations, control parameters, policy architecture, REP history, joint reorder and scoring behavior.
- Replaced source-machine absolute paths with release-relative resources and explicit arguments. Added explicit PPO checkpoint selection, preserved CLI headless/resume settings, and saved run/evaluation configuration.
- Adapted official `BaseTask.reset()` to the project's seven-value step API.
- Fixed checkpoint iteration bookkeeping: a checkpoint now records completed PPO iterations, so resume continues at the next iteration. Checkpoint state-dict keys are unchanged; loading is strict and maps to the requested device.
- Unified the calibration script's default minimum score from -50 to -20 to match the supplied calibration and environment. Supplied calibration anchors are preserved.
- Added hash binding between supplied networks and calibration. This records the distributed pair; it does not establish previously unrecorded historical calibration hashes.
- English-only filenames, comments, diagnostics and documentation. Historical machine paths in model metadata are normalized for publication; all parameter tensors and calibration values are retained. The exact normalization and tensor verification are recorded in validation results.
- Compared the supplied A1 URDF to the pinned official version: its contents match. No robot mesh or URDF patch is needed; all five referenced meshes come from the official dependency.

Logging is reduced to standard PPO and episode metrics. The existing active early-stop criterion is retained. No claim is made that historical training randomness or final performance is reproduced by these maintenance changes.
