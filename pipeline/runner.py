from env.primitives import pick, place, push
from planner.prompt import build_user_message, PlanParseError

_ACTION_MAP = {"pick": pick, "place": place, "push": push}


def _execute_step(env, step: dict) -> tuple:
    action = step.get("action")
    fn = _ACTION_MAP.get(action)
    if fn is None:
        return False, f"Unknown action: {action}"
    if action == "pick":
        ok = fn(env, step.get("object", ""))
    elif action == "place":
        ok = fn(env, step.get("object", ""), step.get("target", ""))
    elif action == "push":
        ok = fn(env, step.get("object", ""), step.get("direction", ""))
    else:
        ok = False
    return (True, "") if ok else (False, f"{action} failed on '{step.get('object')}'")


def run_instruction(env, client, instruction: str, system_prompt: str,
                    scene_description: str, max_retries: int = 2, seed: int = 0) -> dict:
    user_msg = build_user_message(instruction, scene_description)
    failure_context = None
    retries = 0
    steps_executed = 0
    for attempt in range(max_retries + 1):
        if attempt > 0:
            env.reset(seed=seed)  # Reset environment before each retry
        try:
            plan = client.plan(system_prompt, user_msg, failure_context=failure_context)
        except PlanParseError as e:
            print(f"[Attempt {attempt+1}] PlanParseError: {e}")
            if attempt < max_retries:
                failure_context = f"Your previous response was not valid JSON: {e}"
                retries += 1
                continue
            print(f"[FINAL FAILURE] All {max_retries+1} attempts failed due to parse errors")
            return {"success": False, "retries": retries,
                    "steps_executed": steps_executed, "instruction": instruction}
        except Exception as e:
            print(f"[Attempt {attempt+1}] Unexpected error: {type(e).__name__}: {e}")
            if attempt < max_retries:
                failure_context = f"Error occurred: {e}"
                retries += 1
                continue
            print(f"[FINAL FAILURE] All {max_retries+1} attempts failed")
            return {"success": False, "retries": retries,
                    "steps_executed": steps_executed, "instruction": instruction}
        steps_executed = 0
        failed = False
        fail_reason = ""
        for step in plan["steps"]:
            ok, reason = _execute_step(env, step)
            print(f"[STEP] {step} -> ok={ok}, reason={reason}")
            if ok:
                steps_executed += 1
            else:
                failed = True
                fail_reason = reason
                break
        if not failed:
            return {"success": True, "retries": retries,
                    "steps_executed": steps_executed, "instruction": instruction}
        if attempt < max_retries:
            failure_context = fail_reason
            retries += 1
    return {"success": False, "retries": retries,
            "steps_executed": steps_executed, "instruction": instruction}
