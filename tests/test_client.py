import os
import pytest
from unittest.mock import MagicMock, patch


def test_init_with_key():
    from planner.client import DeepSeekClient
    assert DeepSeekClient(api_key="x") is not None


def test_init_reads_env(monkeypatch):
    monkeypatch.setenv("DEEPSEEK_API_KEY", "env-key")
    from planner.client import DeepSeekClient
    assert DeepSeekClient() is not None


def test_init_raises_without_key(monkeypatch):
    monkeypatch.delenv("DEEPSEEK_API_KEY", raising=False)
    from planner.client import DeepSeekClient
    with pytest.raises(ValueError, match="DEEPSEEK_API_KEY"):
        DeepSeekClient()


@patch("planner.client.openai.OpenAI")
def test_plan_returns_dict(mock_cls):
    from planner.client import DeepSeekClient
    mock_oc = MagicMock()
    mock_cls.return_value = mock_oc
    mock_oc.chat.completions.create.return_value.choices[0].message.content = \
        '{"steps":[{"action":"pick","object":"red_cube"}],"reasoning":"ok"}'
    assert DeepSeekClient(api_key="x").plan("sys", "user")["steps"][0]["action"] == "pick"


@patch("planner.client.openai.OpenAI")
def test_plan_uses_deepseek_chat_model(mock_cls):
    from planner.client import DeepSeekClient
    mock_oc = MagicMock()
    mock_cls.return_value = mock_oc
    mock_oc.chat.completions.create.return_value.choices[0].message.content = \
        '{"steps":[],"reasoning":"x"}'
    DeepSeekClient(api_key="x").plan("sys", "user")
    assert mock_oc.chat.completions.create.call_args[1]["model"] == "deepseek-chat"


@patch("planner.client.openai.OpenAI")
def test_plan_includes_failure_context(mock_cls):
    from planner.client import DeepSeekClient
    mock_oc = MagicMock()
    mock_cls.return_value = mock_oc
    mock_oc.chat.completions.create.return_value.choices[0].message.content = \
        '{"steps":[],"reasoning":"retry"}'
    DeepSeekClient(api_key="x").plan("sys", "user", failure_context="step 0 failed")
    msgs = mock_oc.chat.completions.create.call_args[1]["messages"]
    assert any("step 0 failed" in m["content"] for m in msgs)


@pytest.mark.skipif(not os.getenv("DEEPSEEK_API_KEY"), reason="no API key")
def test_live_api():
    from planner.client import DeepSeekClient
    from planner.prompt import build_system_prompt, build_user_message
    client = DeepSeekClient()
    scene = "Objects in the scene:\n  - red_cube (red) at position (x=0.10, y=0.20, z=0.05)"
    result = client.plan(build_system_prompt(), build_user_message("pick the red cube", scene))
    assert "steps" in result and len(result["steps"]) >= 1
