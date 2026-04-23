import pytest


def test_pick_known_returns_true(mock_env):
    from env.primitives import pick
    assert pick(mock_env, "red_cube") is True


def test_pick_unknown_returns_false(mock_env):
    from env.primitives import pick
    assert pick(mock_env, "ghost") is False


def test_place_known_returns_true(mock_env):
    from env.primitives import place
    assert place(mock_env, "red_cube", "blue_plate") is True


def test_place_unknown_object_returns_false(mock_env):
    from env.primitives import place
    assert place(mock_env, "ghost", "blue_plate") is False


def test_place_unknown_target_returns_false(mock_env):
    from env.primitives import place
    assert place(mock_env, "red_cube", "ghost") is False


def test_push_valid_returns_true(mock_env):
    from env.primitives import push
    assert push(mock_env, "green_block", "left") is True


def test_push_invalid_direction_returns_false(mock_env):
    from env.primitives import push
    assert push(mock_env, "green_block", "diagonal") is False


def test_push_unknown_object_returns_false(mock_env):
    from env.primitives import push
    assert push(mock_env, "ghost", "left") is False
