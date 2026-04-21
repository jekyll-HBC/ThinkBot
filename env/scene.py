try:
    import gymnasium as gym
except ImportError:
    import gym  # type: ignore


def make_scene(seed: int = 0):
    env = gym.make(
        "PickCube-v1",
        obs_mode="state_dict",
        control_mode="pd_ee_delta_pose",
        render_mode="rgb_array",
    )
    env.reset(seed=seed)
    return env


def get_scene_description(env) -> str:
    lines = ["Objects in the scene:"]
    for name, obj in env.objects.items():
        x, y, z = obj.pose.p[0], obj.pose.p[1], obj.pose.p[2]
        lines.append(
            f"  - {name} ({obj.color}) at position (x={x:.2f}, y={y:.2f}, z={z:.2f})"
        )
    return "\n".join(lines)
