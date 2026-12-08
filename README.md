# REP: Random Expert Prediction for Quadruped Locomotion

REP is an auxiliary reward for **legged_gym**. Add the REP score to the environment's reward function and configure its reward coefficient.

## REP reward

REP takes five consecutive frames of joint states. Each frame contains 12 absolute joint positions and 12 joint velocities scaled by 0.05, giving a 120-dimensional input.

The target and predictor are `120 → 512 → 512 → 32` MLPs with ELU hidden layers and linear outputs. The target is randomly initialized and frozen. The predictor is fitted to the target's features on expert motion. Their mean squared feature error is converted into the REP score using the supplied calibration.

Calibration maps the ideal expert distance and the median distances of one-to-four-leg perturbations to scores `[1, 0.5, 0, -0.5, -1]`. The mapping is piecewise linear, extends the final segment and clips the score to `[-20, 1]`.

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
