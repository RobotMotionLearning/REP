# REP: Random Expert Prediction for Quadruped Locomotion

This release contains the A1 REP training extensions, 48 TROT expert recordings, and the frozen target, predictor and score-calibration models. PPO policy checkpoints and deployment code are not included.

The official frameworks are downloaded separately at pinned commits. Only project changes are distributed as patches. HIMLoco and the Isaac Gym SDK are not bundled or required as source repositories; Isaac Gym Preview 4 must be installed separately from NVIDIA.

## Installation

Use Linux with an NVIDIA GPU, Python 3.8, PyTorch 1.13.1+cu117 and Isaac Gym Preview 4. The validation environment and results are recorded in [VALIDATION.md](VALIDATION.md). Windows can prepare the release but cannot run this Isaac Gym simulation.

```bash
conda create -n rep python=3.8 -y
conda activate rep
pip install torch==1.13.1+cu117 --extra-index-url https://download.pytorch.org/whl/cu117
# Download Isaac Gym Preview 4 from NVIDIA, then install its Python package:
pip install -e /path/to/isaacgym/python
pip install -r requirements.txt
export LD_LIBRARY_PATH="$CONDA_PREFIX/lib:${LD_LIBRARY_PATH:-}"
python tools/setup_dependencies.py
python tools/verify_release.py --check-models
```

Run all following commands from the release root. `tools/run.py` uses the prepared checkouts in `_deps` and the bundled REP models. It does not read another research project's source directory.

## REP network training and calibration

The bundled models can be used directly for PPO training. To train a new REP pair:

```bash
python tools/run.py rep-train --dataset-dir data/trot --output-dir outputs/my_rep --epochs 800 --batch-size 1024 --learning-rate 0.0005 --seed 1
python tools/run.py calibrate --dataset-dir data/trot --model-dir outputs/my_rep --error 0.1 --seed 1
```

Existing weights and calibrations are never overwritten. For experiments, use a fresh output directory. To use a newly calibrated pair for PPO, explicitly change the three `joint_rep_*_path` fields in `_deps/legged_gym/legged_gym/envs/a1/a1_config.py` together. New calibration JSON files embed both network hashes; the supplied legacy calibration uses `models/rep/model_pair.json`.

## PPO training and resume

```bash
python tools/run.py train --task a1 --headless --num_envs 4096 --seed 1 --max_iterations 10000
python tools/run.py train --task a1 --headless --num_envs 4096 --seed 1 --resume --checkpoint-path /path/to/model_10000.pt --max_iterations 1000
```

`--max_iterations` specifies additional iterations on resume. Checkpoints and the full run configuration are saved under `_deps/legged_gym/logs/rough_a1/`. Actor and critic dimensions are 270 and 238. Policy architecture and state-dict keys are preserved. The source early-stop condition (frequency 2.0–3.5 Hz and terrain level above 6.5, when those diagnostics exist) is preserved.

See [METHOD.md](METHOD.md), [PROVENANCE.md](PROVENANCE.md), [CHANGES.md](CHANGES.md) and [LICENSES.md](LICENSES.md) for method, sources, compatibility changes and retained licenses.
