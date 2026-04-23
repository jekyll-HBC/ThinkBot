import json
import re


class PlanParseError(Exception):
    pass


def build_system_prompt() -> str:
    return (
        'You are a robot manipulation planner. Output ONLY valid JSON with keys "steps" and "reasoning".\n'
        'Each step: pick={"action":"pick","object":"<name>"}, '
        'place={"action":"place","object":"<name>","target":"<name>"}, '
        'push={"action":"push","object":"<name>","direction":"<left|right|forward|backward>"}\n'
        "Only use object names from the scene description."
    )


def build_user_message(instruction: str, scene_description: str) -> str:
    return f"Scene:\n{scene_description}\n\nInstruction: {instruction}\n\nRespond with the JSON action plan."


def parse_plan(raw: str) -> dict:
    text = re.sub(r"^```(?:json)?\s*", "", raw.strip())
    text = re.sub(r"\s*```$", "", text).strip()
    try:
        plan = json.loads(text)
    except json.JSONDecodeError as e:
        raise PlanParseError(f"Invalid JSON: {e}") from e
    if "steps" not in plan:
        raise PlanParseError("Missing 'steps' key")
    for i, step in enumerate(plan["steps"]):
        if "action" not in step:
            raise PlanParseError(f"Step {i} missing 'action'")
    return plan
