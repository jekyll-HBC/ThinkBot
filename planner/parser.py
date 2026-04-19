import json


class PlanParseError(Exception):
    pass


def parse_plan(raw_response: str) -> list[dict]:
    """Parse LLM response into a list of action dicts.

    Returns:
        [{"action": "pick", "args": ["apple"]}, ...]

    Raises:
        PlanParseError: if the response is not valid JSON or missing required fields
    """
    try:
        data = json.loads(raw_response.strip())
    except json.JSONDecodeError as e:
        raise PlanParseError(f"Invalid JSON: {e}\nRaw response:\n{raw_response}")

    if "actions" not in data:
        raise PlanParseError(f"Missing 'actions' key in response: {data}")

    actions = data["actions"]
    if not isinstance(actions, list):
        raise PlanParseError(f"'actions' must be a list, got: {type(actions)}")

    valid_actions = {"pick", "place", "push"}
    for i, step in enumerate(actions):
        if "action" not in step or "args" not in step:
            raise PlanParseError(f"Step {i} missing 'action' or 'args': {step}")
        if step["action"] not in valid_actions:
            raise PlanParseError(f"Step {i} has unknown action '{step['action']}'")

    return actions
