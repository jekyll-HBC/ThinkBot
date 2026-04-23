import os
import numpy as np
import mani_skill.envs
import gymnasium as gym


class _Obj:
    def __init__(self, name, color, xyz):
        self.name = name
        self.color = color
        self.pose = type("Pose", (), {"p": xyz})()


class _RenderFix(gym.Wrapper):
    """Converts ManiSkill's torch.Tensor render output to numpy for RecordVideo."""
    def render(self):
        frame = self.env.render()
        if frame is not None and hasattr(frame, 'numpy'):
            arr = frame.numpy()
            if arr.ndim == 4:
                arr = arr[0]
            return arr
        return frame


class _SceneWrapper:
    """Exposes .objects dict updated from obs each step."""

    def __init__(self, env):
        self._env = env
        self.last_obs = None
        self.objects = {}

    def _refresh(self, obs):
        self.last_obs = obs
        extra = obs["extra"]
        xyz = extra["obj_pose"][0, :3].tolist()
        goal = extra["goal_pos"][0].tolist()
        self.objects = {
            "red_cube": _Obj("red_cube", "red", xyz),
            "goal":     _Obj("goal",     "none", goal),
        }

    def reset(self, seed=0):
        obs, info = self._env.reset(seed=seed)
        self._refresh(obs)
        return obs, info

    def step(self, action):
        obs, reward, terminated, truncated, info = self._env.step(action)
        self._refresh(obs)
        return obs, reward, terminated, truncated, info

    def render(self):
        return self._env.render()

    def __getattr__(self, name):
        return getattr(self._env, name)


def make_scene(seed: int = 0, record: bool = False, video_path: str = "episode.mp4"):
    sim_backend = os.environ.get("MANISKILL_SIM_BACKEND", "cpu")

    raw_env = gym.make(
        "PickCube-v1",
        obs_mode="state_dict",
        control_mode="pd_ee_delta_pose",
        render_mode="rgb_array" if record else None,
        render_backend="cpu" if record else "none",
        sim_backend=sim_backend,
    )

    if record:
        from gymnasium.wrappers import RecordVideo
        video_dir = os.path.dirname(os.path.abspath(video_path)) or "."
        name_prefix = os.path.splitext(os.path.basename(video_path))[0]
        raw_env = _RenderFix(raw_env)
        raw_env = RecordVideo(raw_env, video_folder=video_dir,
                              name_prefix=name_prefix,
                              episode_trigger=lambda _: True)

    env = _SceneWrapper(raw_env)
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
