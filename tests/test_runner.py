from unittest.mock import MagicMock


def _client(steps):
    c = MagicMock()
    c.plan.return_value = {"steps": steps, "reasoning": "test"}
    return c


def test_run_single_pick_succeeds(mock_env):
    from pipeline.runner import run_instruction
    r = run_instruction(mock_env, _client([{"action": "pick", "object": "red_cube"}]), "pick", "sys", "scene")
    assert r["success"] is True and r["retries"] == 0


def test_run_returns_steps_executed(mock_env):
    from pipeline.runner import run_instruction
    steps = [
        {"action": "pick", "object": "red_cube"},
        {"action": "place", "object": "red_cube", "target": "blue_plate"},
    ]
    r = run_instruction(mock_env, _client(steps), "place", "sys", "scene")
    assert r["steps_executed"] == 2


def test_run_unknown_object_triggers_retry(mock_env):
    from pipeline.runner import run_instruction
    client = MagicMock()
    client.plan.side_effect = [
        {"steps": [{"action": "pick", "object": "ghost"}], "reasoning": "bad"},
        {"steps": [{"action": "pick", "object": "red_cube"}], "reasoning": "ok"},
    ]
    r = run_instruction(mock_env, client, "pick", "sys", "scene")
    assert r["retries"] == 1


def test_run_max_retries_respected(mock_env):
    from pipeline.runner import run_instruction
    client = MagicMock()
    client.plan.return_value = {"steps": [{"action": "pick", "object": "ghost"}], "reasoning": "bad"}
    r = run_instruction(mock_env, client, "pick ghost", "sys", "scene")
    assert r["success"] is False and r["retries"] == 2


def test_run_result_has_required_keys(mock_env):
    from pipeline.runner import run_instruction
    r = run_instruction(mock_env, _client([{"action": "pick", "object": "red_cube"}]), "pick", "sys", "scene")
    for k in ("success", "retries", "steps_executed", "instruction"):
        assert k in r
