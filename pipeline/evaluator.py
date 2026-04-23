import time
from collections import defaultdict


def evaluate(instructions: list, client, system_prompt: str, seed: int = 0) -> dict:
    from env.scene import make_scene, get_scene_description
    from pipeline.runner import run_instruction

    results = []
    by_difficulty = defaultdict(lambda: {"total": 0, "successes": 0})
    start = time.time()
    for item in instructions:
        env = make_scene(seed=seed)
        scene_desc = get_scene_description(env)
        r = run_instruction(env, client, item["instruction"], system_prompt, scene_desc)
        r["difficulty"] = item.get("difficulty", "unknown")
        results.append(r)
        d = r["difficulty"]
        by_difficulty[d]["total"] += 1
        if r["success"]:
            by_difficulty[d]["successes"] += 1
    total = len(results)
    successes = sum(1 for r in results if r["success"])
    return {
        "total": total,
        "successes": successes,
        "success_rate": successes / total if total else 0.0,
        "avg_retries": sum(r["retries"] for r in results) / total if total else 0.0,
        "avg_steps": sum(r["steps_executed"] for r in results) / total if total else 0.0,
        "elapsed_s": time.time() - start,
        "by_difficulty": dict(by_difficulty),
        "raw": results,
    }

