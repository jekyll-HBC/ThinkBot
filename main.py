"""
Usage:
  python main.py --instruction "Put the red cube on the blue plate"
  python main.py --evaluate
"""
import mani_skill.envs
import argparse
import os
import json
from env.scene import make_scene, get_scene_description
from planner.client import DeepSeekClient
from planner.prompt import build_system_prompt
from pipeline.runner import run_instruction
from pipeline.evaluator import evaluate
from demo.recorder import plot_metrics

EVAL_INSTRUCTIONS = [
    # simple (10)
    {"instruction": "Pick up the red cube", "difficulty": "simple"},
    {"instruction": "Push the green block to the left", "difficulty": "simple"},
    {"instruction": "Pick up the blue plate", "difficulty": "simple"},
    {"instruction": "Push the red cube forward", "difficulty": "simple"},
    {"instruction": "Pick up the green block", "difficulty": "simple"},
    {"instruction": "Push the blue plate to the right", "difficulty": "simple"},
    {"instruction": "Pick up the red cube and put it down", "difficulty": "simple"},
    {"instruction": "Push the green block backward", "difficulty": "simple"},
    {"instruction": "Pick up the blue plate and set it aside", "difficulty": "simple"},
    {"instruction": "Push the red cube to the right", "difficulty": "simple"},
    # medium (10)
    {"instruction": "Place the red cube on the blue plate", "difficulty": "medium"},
    {"instruction": "Pick up the green block and place it on the blue plate", "difficulty": "medium"},
    {"instruction": "Move the red cube next to the green block", "difficulty": "medium"},
    {"instruction": "Stack the red cube on top of the green block", "difficulty": "medium"},
    {"instruction": "Place the green block on the blue plate then push it left", "difficulty": "medium"},
    {"instruction": "Pick up the red cube then place it on the green block", "difficulty": "medium"},
    {"instruction": "Push the blue plate forward then place the red cube on it", "difficulty": "medium"},
    {"instruction": "Pick up the green block, place it on the blue plate, then push left", "difficulty": "medium"},
    {"instruction": "Move the blue plate to the right then place the red cube on it", "difficulty": "medium"},
    {"instruction": "Pick up the red cube, push the green block left, then place the cube on the plate", "difficulty": "medium"},
    # complex (10)
    {"instruction": "Pick up the red cube, place it on the blue plate, then push the green block toward the plate", "difficulty": "complex"},
    {"instruction": "Stack all objects: place green block on blue plate, then red cube on green block", "difficulty": "complex"},
    {"instruction": "Clear the left side: push all objects to the right", "difficulty": "complex"},
    {"instruction": "Arrange objects in a line from left to right: blue plate, green block, red cube", "difficulty": "complex"},
    {"instruction": "Pick up the red cube, push the blue plate forward, place the cube where the plate was", "difficulty": "complex"},
    {"instruction": "Place the red cube on the blue plate, then push the green block to touch the plate", "difficulty": "complex"},
    {"instruction": "Move all objects to the center of the table", "difficulty": "complex"},
    {"instruction": "Pick up the green block, place it on the blue plate, pick up the red cube, place it on the green block", "difficulty": "complex"},
    {"instruction": "Push the red cube and green block to opposite sides, then place the blue plate in the center", "difficulty": "complex"},
    {"instruction": "Create a stack: blue plate on the table, green block on the plate, red cube on the green block", "difficulty": "complex"},
]


def main():
    parser = argparse.ArgumentParser(description="ThinkBot: LLM-driven robot manipulation")
    parser.add_argument("--instruction", type=str, help="Single instruction to execute")
    parser.add_argument("--evaluate", action="store_true", help="Run full evaluation on 30 instructions")
    parser.add_argument("--seed", type=int, default=0, help="Random seed for scene")
    parser.add_argument("--sim-backend", default="cpu", choices=["cpu", "gpu"],
                        help="Physics simulation backend (default: cpu, safe for WSL2)")
    parser.add_argument("--record", action="store_true",
                        help="Record episode to videos/episode_<timestamp>.mp4")
    args = parser.parse_args()

    os.environ["MANISKILL_SIM_BACKEND"] = args.sim_backend

    # Initialize client and test connection BEFORE creating environment
    client = DeepSeekClient()
    system_prompt = build_system_prompt()

    # Test API connection early
    print("Testing API connection...")
    try:
        test_plan = client.plan(
            system_prompt,
            "Scene:\nObjects in the scene:\n  - test_obj (red) at position (x=0.00, y=0.00, z=0.00)\n\nInstruction: Pick up test_obj\n\nRespond with the JSON action plan.",
            failure_context=None
        )
        print("API connection OK\n")
    except Exception as e:
        print(f"API connection FAILED: {e}\n")
        return

    if args.instruction:
        from datetime import datetime
        video_path = f"videos/episode_{datetime.now().strftime('%Y%m%d_%H%M%S')}.mp4" if args.record else "episode.mp4"
        env = make_scene(seed=args.seed, record=args.record, video_path=video_path)
        scene_desc = get_scene_description(env)
        print(f"Scene:\n{scene_desc}\n")
        result = run_instruction(env, client, args.instruction, system_prompt, scene_desc, seed=args.seed)
        if args.record:
            env.save_video(video_path)
        env.close()
        print(f"Result: {'SUCCESS' if result['success'] else 'FAILED'}")
        print(f"Steps executed: {result['steps_executed']}, Retries: {result['retries']}")

    elif args.evaluate:
        print(f"Running evaluation on {len(EVAL_INSTRUCTIONS)} instructions...")
        metrics = evaluate(EVAL_INSTRUCTIONS, client, system_prompt=system_prompt, seed=args.seed)
        print(f"\nResults:")
        print(f"  Success rate: {metrics['success_rate']:.1%} ({metrics['successes']}/{metrics['total']})")
        print(f"  Avg retries:  {metrics['avg_retries']:.2f}")
        print(f"  Avg steps:    {metrics['avg_steps']:.2f}")
        print(f"  Total time:   {metrics['elapsed_s']:.1f}s")
        print(f"\nBy difficulty:")
        for diff, stats in metrics["by_difficulty"].items():
            rate = stats["successes"] / stats["total"] if stats["total"] else 0
            print(f"  {diff}: {rate:.1%} ({stats['successes']}/{stats['total']})")
        plot_metrics(metrics, output_path="metrics.png")
        print("\nChart saved to metrics.png")
        with open("eval_results.json", "w") as f:
            json.dump({k: v for k, v in metrics.items() if k != "raw"}, f, indent=2)
        print("Results saved to eval_results.json")

    else:
        parser.print_help()


if __name__ == "__main__":
    main()
