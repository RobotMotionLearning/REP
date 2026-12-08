# REP: Random Expert Prediction for Quadruped Locomotion

REP is an auxiliary reward for **legged_gym**. Add the REP score to the environment's reward function and configure its reward coefficient.

## REP reward

REP takes five consecutive frames of joint states. Each frame contains 12 absolute joint positions and 12 joint velocities scaled by 0.05, giving a 120-dimensional input.

The target and predictor are `120 → 512 → 512 → 32` MLPs with ELU hidden layers and linear outputs. The target is randomly initialized and frozen. The predictor is fitted to the target's features on expert motion. Their mean squared feature error is converted into the REP score using the supplied calibration.

Calibration maps the ideal expert distance and the median distances of one-to-four-leg perturbations to scores `[1, 0.5, 0, -0.5, -1]`. The mapping is piecewise linear, extends the final segment and clips the score to `[-20, 1]`.

## REP network training

The bundled REP models can be used directly. To fit a new predictor on the expert recordings, run from the repository root:

```bash
python tools/run.py rep-train --dataset-dir data/trot --output-dir outputs/my_rep --epochs 800 --batch-size 1024 --learning-rate 0.0005 --seed 1
```

The target is randomly initialized and frozen throughout this stage. Only the predictor is optimized to minimize its mean squared feature error against the target. The defaults are 800 epochs, batch size 1024, learning rate 0.0005 and REP seed 1.

The command saves `rep_target_network.pt` and `rep_predictor_network.pt` in `outputs/my_rep/`.

## REP score calibration

After fitting the predictor, calibrate the matching network pair:

```bash
python tools/run.py calibrate --dataset-dir data/trot --model-dir outputs/my_rep --error 0.1 --seed 1
```

Calibration independently adds either +0.1 or -0.1 to every selected feature in each frame, covering all combinations of one to four legs. Position perturbations are ±0.1 rad; scaled-velocity perturbations correspond to ±2 rad/s of unscaled velocity. No additional network is fitted during calibration.

The command saves `rep_score_calibration.pt` and `rep_score_calibration.json` alongside the target and predictor. The JSON records the score anchors and matching network hashes. Existing weights and calibrations are not overwritten; use a fresh output directory for each experiment.

## Add REP to legged_gym rewards

Use `_reward_joint_rep_score()` as a reward term in `legged_gym` and set its weight through `joint_rep_score` in the reward scales. The supplied configuration uses a weight of `0.5`; the environment's existing dt scaling applies.

Load the matching frozen target, predictor and calibration. Reorder simulator joints into the model's joint order, keep a five-frame history for each environment, and clear that history on reset. Emit the REP score only after five valid frames are available.

## REP materials

| Path | Content |
| --- | --- |
| `data/trot/` | 48 TROT expert recordings |
| `models/rep/` | Target, predictor, score calibration and model-pair hashes |
| `patches/legged_gym.patch` | REP reward implementation and supporting environment changes |
| `patches/rsl_rl.patch` | Supporting framework changes from the source project |
| `METHOD.md` | REP input layout, network and calibration details |

## Official dependencies

- [legged_gym](https://github.com/leggedrobotics/legged_gym)
- [rsl_rl](https://github.com/leggedrobotics/rsl_rl)
- [Isaac Gym Preview 4](https://developer.nvidia.com/isaac-gym)

Dependency source versions are recorded in `upstream.lock.json`.
