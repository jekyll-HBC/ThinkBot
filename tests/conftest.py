import pytest
from unittest.mock import MagicMock


@pytest.fixture
def mock_env():
    env = MagicMock()
    red = MagicMock()
    red.name = "red_cube"
    red.color = "red"
    red.pose.p = [0.1, 0.2, 0.05]
    blue = MagicMock()
    blue.name = "blue_plate"
    blue.color = "blue"
    blue.pose.p = [-0.1, 0.3, 0.01]
    green = MagicMock()
    green.name = "green_block"
    green.color = "green"
    green.pose.p = [0.0, -0.1, 0.05]
    env.objects = {"red_cube": red, "blue_plate": blue, "green_block": green}
    return env
