from unittest.mock import MagicMock, patch
import sys

INSTRUCTIONS = [
    {"instruction": "pick the red cube", "difficulty": "simple"},
    {"instruction": "place red cube on blue plate", "difficulty": "medium"},
]


def test_evaluate_returns_metrics(mock_env):
    # Mock the modules before importing evaluate
    mock_scene_module = MagicMock()
    mock_runner_module = MagicMock()

    sys.modules["env.scene"] = mock_scene_module
    sys.modules["pipeline.runner"] = mock_runner_module

    mock_scene_module.make_scene.return_value = mock_env
    mock_scene_module.get_scene_description.return_value = "scene"
    mock_runner_module.run_instruction.return_value = {"success": True, "retries": 0, "steps_executed": 1, "instruction": "test"}

    from pipeline.evaluator import evaluate
    m = evaluate(INSTRUCTIONS, MagicMock(), system_prompt="sys")
    assert "success_rate" in m and m["total"] == 2

    # Cleanup
    del sys.modules["env.scene"]
    del sys.modules["pipeline.runner"]


def test_success_rate_in_range(mock_env):
    mock_scene_module = MagicMock()
    mock_runner_module = MagicMock()

    sys.modules["env.scene"] = mock_scene_module
    sys.modules["pipeline.runner"] = mock_runner_module

    mock_scene_module.make_scene.return_value = mock_env
    mock_scene_module.get_scene_description.return_value = "scene"
    mock_runner_module.run_instruction.return_value = {"success": True, "retries": 0, "steps_executed": 1, "instruction": "test"}

    from pipeline.evaluator import evaluate
    m = evaluate(INSTRUCTIONS, MagicMock(), system_prompt="sys")
    assert 0.0 <= m["success_rate"] <= 1.0

    del sys.modules["env.scene"]
    del sys.modules["pipeline.runner"]


def test_has_per_difficulty_breakdown(mock_env):
    mock_scene_module = MagicMock()
    mock_runner_module = MagicMock()

    sys.modules["env.scene"] = mock_scene_module
    sys.modules["pipeline.runner"] = mock_runner_module

    mock_scene_module.make_scene.return_value = mock_env
    mock_scene_module.get_scene_description.return_value = "scene"
    mock_runner_module.run_instruction.return_value = {"success": False, "retries": 2, "steps_executed": 0, "instruction": "test"}

    from pipeline.evaluator import evaluate
    m = evaluate(INSTRUCTIONS, MagicMock(), system_prompt="sys")
    assert "by_difficulty" in m

    del sys.modules["env.scene"]
    del sys.modules["pipeline.runner"]
