"""
Real physics primitives using pd_ee_delta_pose control.
action = [dx, dy, dz, drx, dry, drz, gripper]  all in [-1, 1]
gripper: +1 = open, -1 = close
"""
import numpy as np

VALID_DIRECTIONS = {"left", "right", "forward", "backward"}

_DIRECTION_VEC = {
    "left":     np.array([-1,  0, 0], dtype=np.float32),
    "right":    np.array([ 1,  0, 0], dtype=np.float32),
    "forward":  np.array([ 0,  1, 0], dtype=np.float32),
    "backward": np.array([ 0, -1, 0], dtype=np.float32),
}

_GAIN   = 5.0   # P-controller gain
_THRESH = 0.03  # success distance (m)
_MAX_STEPS = 300


def _obs(env):
    return env.last_obs["extra"]


def _act(env, xyz, gripper):
    """Send one delta-pose action; xyz clipped to [-1,1]."""
    a = np.zeros(7, dtype=np.float32)
    a[:3] = np.clip(xyz * _GAIN, -1.0, 1.0)
    a[6]  = gripper
    obs, _, terminated, truncated, info = env.step(a)
    return obs, terminated or truncated, info


def pick(env, object_name: str) -> bool:
    if object_name not in env.objects:
        return False

    # Phase 1: move above object
    for _ in range(_MAX_STEPS):
        extra = _obs(env)
        delta = extra["tcp_to_obj_pos"][0].numpy()
        above = delta.copy(); above[2] += 0.05
        _, done, _ = _act(env, above, gripper=1.0)
        if np.linalg.norm(above) < _THRESH or done:
            break

    # Phase 2: descend onto object
    for _ in range(_MAX_STEPS):
        extra = _obs(env)
        delta = extra["tcp_to_obj_pos"][0].numpy()
        _, done, _ = _act(env, delta, gripper=1.0)
        if np.linalg.norm(delta) < _THRESH or done:
            break

    # Phase 3: close gripper
    for _ in range(20):
        _, done, _ = _act(env, np.zeros(3), gripper=-1.0)
        if done:
            break

    # Phase 4: lift
    for _ in range(40):
        _, done, _ = _act(env, np.array([0, 0, 0.05]), gripper=-1.0)
        if done:
            break

    return bool(_obs(env)["is_grasped"][0].item())


def place(env, object_name: str, target: str) -> bool:
    if object_name not in env.objects or target not in env.objects:
        return False

    # Move toward goal position
    for _ in range(_MAX_STEPS * 2):
        extra = _obs(env)
        delta = extra["obj_to_goal_pos"][0].numpy()
        _, done, _ = _act(env, delta, gripper=-1.0)
        if np.linalg.norm(delta) < _THRESH or done:
            break

    # Release
    for _ in range(20):
        _, done, _ = _act(env, np.zeros(3), gripper=1.0)
        if done:
            break

    extra = _obs(env)
    placed = np.linalg.norm(extra["obj_to_goal_pos"][0].numpy()) < _THRESH * 2
    return bool(placed)


def push(env, object_name: str, direction: str) -> bool:
    if object_name not in env.objects or direction not in VALID_DIRECTIONS:
        return False

    push_vec = _DIRECTION_VEC[direction] * 0.15  # push 15 cm

    # Approach object from opposite side
    for _ in range(_MAX_STEPS):
        extra = _obs(env)
        delta = extra["tcp_to_obj_pos"][0].numpy()
        approach = delta - _DIRECTION_VEC[direction] * 0.05
        _, done, _ = _act(env, approach, gripper=1.0)
        if np.linalg.norm(approach) < _THRESH or done:
            break

    # Push
    for _ in range(60):
        _, done, _ = _act(env, push_vec, gripper=1.0)
        if done:
            break

    return True
