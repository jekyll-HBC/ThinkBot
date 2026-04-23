import pytest
from planner.prompt import build_system_prompt, build_user_message, parse_plan, PlanParseError

VALID = '{"steps":[{"action":"pick","object":"red_cube"},{"action":"place","object":"red_cube","target":"blue_plate"}],"reasoning":"test"}'
FENCED = '```json\n' + VALID + '\n```'


def test_system_prompt_is_string():
    assert isinstance(build_system_prompt(), str)


def test_user_message_contains_instruction():
    msg = build_user_message("pick the cube", "scene here")
    assert "pick the cube" in msg and "scene here" in msg


def test_parse_valid():
    assert len(parse_plan(VALID)["steps"]) == 2


def test_parse_strips_fences():
    assert parse_plan(FENCED)["steps"][0]["action"] == "pick"


def test_parse_raises_on_bad_json():
    with pytest.raises(PlanParseError):
        parse_plan("not json")


def test_parse_raises_on_missing_steps():
    with pytest.raises(PlanParseError):
        parse_plan('{"reasoning":"x"}')


def test_parse_raises_on_step_missing_action():
    with pytest.raises(PlanParseError):
        parse_plan('{"steps":[{"object":"x"}],"reasoning":"x"}')
