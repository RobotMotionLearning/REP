# Method and data format

Each frame contains 12 absolute joint positions followed by 12 joint velocities multiplied by 0.05. Five consecutive frames, ordered oldest to newest, form a 120-dimensional input. Windows never cross recording boundaries.

Canonical joint order: FR hip, thigh, calf; FL hip, thigh, calf; RR hip, thigh, calf; RL hip, thigh, calf. The full names end in `_joint`. Named recordings are reordered before window construction, and simulator joints are gathered into the checkpoint's order.

Both networks are MLPs with dimensions 120 → 512 → 512 → 32, ELU hidden activations and a linear output. The random target is frozen; only the predictor is optimized. Defaults: 800 epochs, batch 1024, learning rate 0.0005, REP seed 1. PPO seed is an independent parameter.

Distance is mean squared feature error. Calibration independently adds either +0.1 or -0.1 to every selected feature in every frame for all combinations of one to four legs. Position perturbation is ±0.1 rad; scaled-velocity perturbation corresponds to ±2 rad/s of unscaled velocity. The ideal expert distance anchor is zero. Perturbed medians define the remaining anchors. Scores are [1.0, 0.5, 0.0, -0.5, -1.0]; piecewise linear interpolation continues with the last segment and clips to [-20, 1].

The environment uses an external REP coefficient of 0.5, multiplied by the existing unified environment dt scaling. Histories are cleared on reset; no REP score is emitted before five valid frames. Target and predictor run frozen during PPO training.

The 48 `data/trot/*.npz` recordings produce 95,808 five-frame windows. The loader supports either a numeric `states` matrix with 30 columns (position columns 6:18, velocity columns 18:30), or separate `joint_positions`, `joint_velocities` and `joint_names` arrays. Use `allow_pickle=False` when reading recordings.
