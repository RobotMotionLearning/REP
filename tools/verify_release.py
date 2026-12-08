"""Verify release integrity, English-only materials and optional CPU behavior."""
import argparse
import ast
import hashlib
import importlib.util
import json
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[1]
CJK = re.compile(r'[\u3400-\u9fff]')

def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def load_module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check-models', action='store_true')
    args = parser.parse_args()
    manifest = json.loads((ROOT / 'manifest.json').read_text(encoding='utf-8'))
    for name, expected in manifest['files'].items():
        path = ROOT / name
        assert path.is_file(), name
        assert sha256(path) == expected, 'Hash mismatch: ' + name
        assert not CJK.search(name), name
        if path.suffix not in ('.pt', '.npz', '.png', '.jpg', '.jpeg', '.gif'):
            assert not CJK.search(path.read_text(encoding='utf-8')), 'Non-English text: ' + name
        if path.suffix == '.py':
            ast.parse(path.read_text(encoding='utf-8'))
    result = {'manifest_files': len(manifest['files']), 'english_text_and_filenames': True}
    if args.check_models:
        import numpy as np
        import torch
        scripts = ROOT / '_deps/legged_gym/legged_gym/scripts'
        sys.path.insert(0, str(scripts))
        train = load_module('train_joint_rep', scripts / 'train_joint_rep.py')
        sys.modules['train_joint_rep'] = train
        cal = load_module('calibrate_joint_rep_score', scripts / 'calibrate_joint_rep_score.py')
        paths = load_module('rep_release', ROOT / '_deps/legged_gym/legged_gym/utils/rep_release.py')
        paths.verify_model_pair(ROOT/'models/rep/rep_score_calibration.pt', ROOT/'models/rep/rep_target_network.pt', ROOT/'models/rep/rep_predictor_network.pt')
        target, _ = cal.load_network(ROOT/'models/rep/rep_target_network.pt', 'rep_random_target', 'cpu')
        predictor, _ = cal.load_network(ROOT/'models/rep/rep_predictor_network.pt', 'rep_predictor', 'cpu')
        files, samples = train.load_dataset(ROOT / 'data/trot')
        assert len(files) == 48
        assert samples.shape == (95808, 120), samples.shape
        for path in files:
            with np.load(path, allow_pickle=False) as data:
                for key in data.files:
                    assert not CJK.search(key)
                    if data[key].dtype.kind in 'US':
                        assert not any(CJK.search(str(value)) for value in data[key].reshape(-1))
        with torch.no_grad():
            output = predictor(torch.from_numpy(samples[:32]))
            assert output.shape == (32, 32) and torch.isfinite(output).all()
        metadata = torch.load(ROOT/'models/rep/rep_score_calibration.pt', map_location='cpu')
        assert metadata['minimum_score'] == cal.MINIMUM_SCORE == -20.0
        anchors = torch.tensor(metadata['anchors'], dtype=torch.float64)
        scores = cal.distance_to_score(anchors, metadata['anchors'])
        assert torch.allclose(scores, torch.tensor(metadata['anchor_scores'], dtype=torch.float64))
        assert cal.distance_to_score(torch.tensor([1e10]), metadata['anchors']).item() == -20.0
        def check_metadata(value):
            if isinstance(value, dict):
                for key, item in value.items():
                    assert not CJK.search(str(key))
                    check_metadata(item)
            elif isinstance(value, (tuple, list)):
                for item in value:
                    check_metadata(item)
            elif isinstance(value, str):
                assert not CJK.search(value), 'Non-English model metadata'
        for checkpoint in (ROOT/'models/rep').glob('*.pt'):
            check_metadata(torch.load(checkpoint, map_location='cpu'))
        # Load only the reward class and its network, avoiding the simulator and
        # testing the actual shipped reward implementation against the source.
        tree = ast.parse((ROOT/'_deps/legged_gym/legged_gym/envs/base/legged_robot.py').read_text(encoding='utf-8'))
        methods = {'_reward_joint_rep_score', '_joint_rep_distance_to_score'}
        robot = next(n for n in tree.body if isinstance(n, ast.ClassDef) and n.name == 'LeggedRobot')
        minimal = ast.ClassDef(name='RewardHarness', bases=[], keywords=[], body=[n for n in robot.body if isinstance(n, ast.FunctionDef) and n.name in methods], decorator_list=[])
        namespace = {'torch': torch}
        exec(compile(ast.fix_missing_locations(ast.Module(body=[minimal], type_ignores=[])), '<reward>', 'exec'), namespace)
        harness = namespace['RewardHarness']()
        from types import SimpleNamespace
        harness.num_envs = 2
        harness.device = 'cpu'
        harness.joint_rep_dof_indices = torch.arange(12)
        harness.joint_rep_velocity_scale = 0.05
        harness.joint_rep_window_size = 5
        harness.joint_rep_history = torch.zeros(2, 5, 24)
        harness.joint_rep_history_lengths = torch.zeros(2, dtype=torch.long)
        harness.joint_rep_prediction_error = torch.zeros(2)
        harness.joint_rep_raw_score = torch.zeros(2)
        harness.joint_rep_target_network = target
        harness.joint_rep_predictor_network = predictor
        harness.joint_rep_anchors = anchors.float()
        harness.joint_rep_anchor_scores = torch.tensor(metadata['anchor_scores'])
        harness.joint_rep_minimum_score = -20.0
        harness.cfg = SimpleNamespace(rewards=SimpleNamespace(joint_rep_anchor_scores=metadata['anchor_scores']))
        harness.reset_buf = torch.zeros(2, dtype=torch.bool)
        for frame in range(5):
            harness.dof_pos = torch.full((2, 12), frame * 0.01)
            harness.dof_vel = torch.full((2, 12), frame * 0.1)
            score = harness._reward_joint_rep_score()
            assert torch.isfinite(score).all()
            if frame < 4:
                assert (score == 0).all()
        assert harness.joint_rep_history_lengths.tolist() == [5, 5]
        assert torch.allclose(harness.joint_rep_history[0, :, 0], torch.arange(5)*0.01)
        assert torch.allclose(harness.joint_rep_history[0, :, 12], torch.arange(5)*0.005)
        reset = next(n for n in robot.body if isinstance(n, ast.FunctionDef) and n.name == 'reset_idx')
        reset_history = next(n for n in reset.body if isinstance(n, ast.If)
                             and 'joint_rep_history' in ast.dump(n.test))
        harness.joint_rep_history[0] = 1
        reset_namespace = {'self': harness, 'env_ids': torch.tensor([0])}
        exec(compile(ast.fix_missing_locations(ast.Module(body=[reset_history], type_ignores=[])), '<reset-history>', 'exec'), reset_namespace)
        assert (harness.joint_rep_history[0] == 0).all()
        harness.reset_buf[0] = True
        harness._reward_joint_rep_score()
        assert harness.joint_rep_history_lengths.tolist() == [0, 5]
        assert harness.joint_rep_raw_score[0] == 0
        result.update(data_files=48, windows=len(samples), strict_model_loading=True,
                      reward_history_and_mapping=True, minimum_score=-20.0)
        import xml.etree.ElementTree as ET
        asset = ROOT/'_deps/legged_gym/resources/robots/a1/urdf/a1.urdf'
        meshes = {node.attrib['filename'] for node in ET.parse(asset).iter('mesh')}
        for mesh in meshes:
            assert (asset.parent/mesh).resolve().is_file(), mesh
        result['a1_mesh_references_resolved'] = len(meshes)
    print(json.dumps(result, indent=2))

if __name__ == '__main__':
    main()
