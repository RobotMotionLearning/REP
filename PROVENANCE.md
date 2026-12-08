# Data, model and code provenance

The release was prepared from the user's A1 REP comparison project and its selected handoff files on 2026-12-08. It contains TROT expert recordings and REP models from that project. It does not contain RALpayload models, RED rewards, PPO policy weights, real-robot deployment code, unrelated robots, other gaits or training logs.

All 48 expert recordings matched the source dataset byte for byte at handoff. File hashes are recorded in `manifest.json`. The original handoff recorded 95,808 windows. The release verifier reads the actual recordings again.

The supplied network and calibration checkpoints are preserved numerically. Publication removes historical private machine paths from metadata; normalized file hashes and the paired network hashes are recorded in `models/rep/model_pair.json` and the manifest. These release hashes identify the shipped pair; historical artifacts did not record network hashes at calibration time.

Framework patches were compared against the exact official commits in `upstream.lock.json`, not against a local backup or an unpinned latest version. A1 URDF and mesh resources are obtained from the pinned official legged_gym checkout.

The source project builds on legged_gym, rsl_rl and OpenRobotLab HIMLoco. Runtime implementations retaining HIM class names are included in the project patch; this does not remove their original attribution. Retained source headers and license texts accompany the release.

Upstream references:

- legged_gym: https://github.com/leggedrobotics/legged_gym
- rsl_rl: https://github.com/leggedrobotics/rsl_rl
- HIMLoco: https://github.com/OpenRobotLab/HIMLoco
- Isaac Gym Preview 4: https://developer.nvidia.com/isaac-gym

HIMLoco reference: Long et al., "Hybrid Internal Model: Learning Agile Legged Locomotion with Simulated Robot Response," ICLR 2024. REP paper citation details should be added when the corresponding bibliographic record is available.
