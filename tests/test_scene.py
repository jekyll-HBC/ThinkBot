from unittest.mock import patch, MagicMock
import sys


@patch.dict(sys.modules, {"gymnasium": MagicMock(), "gym": MagicMock()})
def test_make_scene_returns_env(mock_env):
    import env.scene
    with patch("env.scene.gym") as mock_gym:
        mock_gym.make.return_value = mock_env
        result = env.scene.make_scene(seed=0)
        assert hasattr(result, "objects")


@patch.dict(sys.modules, {"gymnasium": MagicMock(), "gym": MagicMock()})
def test_description_is_string(mock_env):
    import env.scene
    with patch("env.scene.gym") as mock_gym:
        mock_gym.make.return_value = mock_env
        scene = env.scene.make_scene(seed=0)
        desc = env.scene.get_scene_description(scene)
        assert isinstance(desc, str) and len(desc) > 0


@patch.dict(sys.modules, {"gymnasium": MagicMock(), "gym": MagicMock()})
def test_description_contains_names(mock_env):
    import env.scene
    with patch("env.scene.gym") as mock_gym:
        mock_gym.make.return_value = mock_env
        scene = env.scene.make_scene(seed=0)
        desc = env.scene.get_scene_description(scene)
        assert "red_cube" in desc and "blue_plate" in desc
