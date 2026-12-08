# REP: Random Expert Prediction for Quadruped Locomotion

REP uses predictor–target feature error to score agreement with expert motion and supplies that score as an auxiliary reward for A1 locomotion training. This repository provides the REP code changes, 48 TROT expert recordings, target and predictor weights, and score calibration.

## How REP works

- **Input:** five consecutive frames, each containing 12 absolute joint positions and 12 joint velocities scaled by 0.05. The flattened input has 120 dimensions. Windows never cross recording boundaries.
- **Networks:** target and predictor both use a `120 → 512 → 512 → 32` MLP with ELU hidden layers and a linear output. The target is randomly initialized and frozen; the predictor is trained on expert motion to match its features.
- **Distance:** mean squared error between the predictor and target features.
- **Calibration:** independently perturb selected joint features by ±0.1 for all combinations of one to four legs. The ideal expert distance is fixed at zero; perturbed median distances define the remaining anchors. Scores `[1, 0.5, 0, -0.5, -1]` are mapped by piecewise linear interpolation, with the final segment extended and clipped to `[-20, 1]`.
- **Policy reward:** both networks remain frozen. The A1 configuration uses a REP reward coefficient of 0.5 with the environment's existing dt scaling. Histories are cleared on reset, and scoring starts after five valid frames.

The official frameworks are downloaded separately at pinned commits. Only project changes are distributed as patches. HIMLoco and the Isaac Gym SDK are not bundled or required as source repositories; Isaac Gym Preview 4 must be installed separately from NVIDIA.

## Download dependencies manually

| Dependency | Official download | Version used by this release |
| --- | --- | --- |
| legged_gym | [leggedrobotics/legged_gym](https://github.com/leggedrobotics/legged_gym) | Commit [`8fa29acc6fd1910c3d9659eef6310bdd301cde0a`](https://github.com/leggedrobotics/legged_gym/commit/8fa29acc6fd1910c3d9659eef6310bdd301cde0a) |
| rsl_rl | [leggedrobotics/rsl_rl](https://github.com/leggedrobotics/rsl_rl) | v1.0.2, commit [`2ad79cf0caa85b91721abfe358105f869a784121`](https://github.com/leggedrobotics/rsl_rl/commit/2ad79cf0caa85b91721abfe358105f869a784121) |
| Isaac Gym | [NVIDIA Isaac Gym](https://developer.nvidia.com/isaac-gym) | Preview 4; download and install separately |

Download the framework source directories yourself using the official links above and the specified commits. Place them under the REP repository root as shown below. If you download ZIP archives, extract and rename their top-level directories to these names:

```text
REP/
  _deps/
    legged_gym/
    rsl_rl/
  data/
  models/
  patches/
  tools/
```

The exact source versions are also recorded in [upstream.lock.json](upstream.lock.json).

## Installation

Use Linux with an NVIDIA GPU, Python 3.8, PyTorch 1.13.1+cu117 and Isaac Gym Preview 4. After installing PyTorch and Isaac Gym in your environment and downloading the framework sources, run these commands yourself from the REP repository root:

```bash
git -C _deps/legged_gym apply ../../patches/legged_gym.patch
git -C _deps/rsl_rl apply ../../patches/rsl_rl.patch
pip install -r requirements.txt
pip install --no-deps -e _deps/rsl_rl
pip install --no-deps -e _deps/legged_gym
```

Run all following commands from the REP repository root. `tools/run.py` uses your patched framework sources in `_deps` and the bundled REP models.

## REP network training and calibration

The bundled models can be used directly for PPO training. To train a new REP pair:

```bash
python tools/run.py rep-train --dataset-dir data/trot --output-dir outputs/my_rep --epochs 800 --batch-size 1024 --learning-rate 0.0005 --seed 1
python tools/run.py calibrate --dataset-dir data/trot --model-dir outputs/my_rep --error 0.1 --seed 1
```

Existing weights and calibrations are never overwritten. For experiments, use a fresh output directory. To use a newly calibrated pair for PPO, explicitly change the three `joint_rep_*_path` fields in `_deps/legged_gym/legged_gym/envs/a1/a1_config.py` together. New calibration JSON files embed both network hashes; the supplied legacy calibration uses `models/rep/model_pair.json`.

## Train an A1 policy with REP

```bash
python tools/run.py train --task a1 --headless --num_envs 4096 --seed 1 --max_iterations 10000
```

The default configuration uses the bundled REP models. PPO policy checkpoints are not included.

REP data layout and calibration details are in [METHOD.md](METHOD.md). Artifact sources and component licenses are documented in [PROVENANCE.md](PROVENANCE.md) and [LICENSES.md](LICENSES.md).
