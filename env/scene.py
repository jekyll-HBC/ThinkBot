import os
import numpy as np
import mani_skill.envs
import env.thinkbot_env  # register ThinkBot-v1
import gymnasium as gym


class _Obj:
    def __init__(self, name, color, xyz):
        self.name = name
        self.color = color
        self.pose = type("Pose", (), {"p": xyz})()


class _SceneWrapper:
    """Exposes .objects dict updated from obs each step. Optionally records frames."""

    def __init__(self, env, record=False):
        self._env = env
        self.last_obs = None
        self.objects = {}
        self._record = record
        self._frames = []

    def _refresh(self, obs):
        self.last_obs = obs
        extra = obs["extra"]
        cube_xyz  = extra["cube_pose"][0, :3].tolist()
        plate_xyz = extra["plate_pose"][0, :3].tolist()
        self.objects = {
            "red_cube":  _Obj("red_cube",  "red",  cube_xyz),
            "blue_plate": _Obj("blue_plate", "blue", plate_xyz),
        }

    def _capture(self):
        if self._record:
            frame = self._env.render()
            if frame is not None:
                if hasattr(frame, "numpy"):
                    frame = frame.numpy()
                if frame.ndim == 4:
                    frame = frame[0]
                self._frames.append(frame)

    def reset(self, seed=0):
        obs, info = self._env.reset(seed=seed)
        self._refresh(obs)
        self._capture()
        return obs, info

    def step(self, action):
        obs, reward, terminated, truncated, info = self._env.step(action)
        self._refresh(obs)
        self._capture()
        if self._record:
            print(f"[frame {len(self._frames)}] terminated={terminated} truncated={truncated}")
        return obs, reward, terminated, truncated, info

    def step_force(self, action):
        """Step without stopping on terminated — for place descent phase."""
        obs, reward, terminated, truncated, info = self._env.step(action)
        self._refresh(obs)
        self._capture()
        return obs, reward, terminated, truncated, info

    def render(self):
        return self._env.render()

    def close(self):
        self._env.close()

    def save_video(self, path: str):
        if not self._frames:
            print("[RecordVideo] No frames captured")
            return
        import cv2
        h, w = self._frames[0].shape[:2]
        os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
        out = cv2.VideoWriter(path, cv2.VideoWriter_fourcc(*"mp4v"), 30, (w, h))
        for frame in self._frames:
            out.write(cv2.cvtColor(frame, cv2.COLOR_RGB2BGR))
        out.release()
        print(f"[RecordVideo] Saved {len(self._frames)} frames to {path}")

    def __getattr__(self, name):
        return getattr(self._env, name)


def make_scene(seed: int = 0, record: bool = False, video_path: str = "episode.mp4"):
    sim_backend = os.environ.get("MANISKILL_SIM_BACKEND", "cpu")

    raw_env = gym.make(
        "ThinkBot-v1",
        obs_mode="state_dict",
        control_mode="pd_joint_delta_pos",
        render_mode="rgb_array" if record else None,
        render_backend="cpu" if record else "none",
        sim_backend=sim_backend,
    )

    env = _SceneWrapper(raw_env, record=record)
    env.reset(seed=seed)
    env._video_path = video_path
    return env


def get_scene_description(env) -> str:
    lines = ["Objects in the scene:"]
    for name, obj in env.objects.items():
        x, y, z = obj.pose.p[0], obj.pose.p[1], obj.pose.p[2]
        lines.append(
            f"  - {name} ({obj.color}) at position (x={x:.2f}, y={y:.2f}, z={z:.2f})"
        )
    return "\n".join(lines)
