"""
Primitive actions using pd_joint_delta_pos control.
action = [dq0..dq6, gripper]  all in [-1, 1]
gripper: +1 = open, -1 = close

Uses a Jacobian pseudo-inverse to convert Cartesian xyz errors into
joint deltas. Pre-computed for ThinkBot-v1 / pd_joint_delta_pos at seed=0.
"""
import numpy as np

VALID_DIRECTIONS = {"left", "right", "forward", "backward"}

_DIRECTION_VEC = {
    "left":     np.array([-1,  0, 0], dtype=np.float32),
    "right":    np.array([ 1,  0, 0], dtype=np.float32),
    "forward":  np.array([ 0,  1, 0], dtype=np.float32),
    "backward": np.array([ 0, -1, 0], dtype=np.float32),
}

_THRESH    = 0.03   # success distance (m)
_MAX_STEPS = 400

# Jacobian pseudo-inverse (7x3) pre-computed for pd_joint_delta_pos at seed=0.
# Columns: [dx, dy, dz] -> joint deltas [dq0..dq6]
_Jpinv = np.array([
    [-1.47660752e+00,  3.53362459e+01, -2.46259460e-01],
    [ 5.10396093e+01,  3.92595053e+00, -7.19929641e+01],
    [-2.97206003e+00,  4.29178697e+01,  1.08115896e+00],
    [ 5.50191988e+01,  4.01947883e+00,  3.06496730e+00],
    [ 5.07955293e-02,  1.23943345e+01, -1.43570119e-01],
    [ 4.89949168e+01,  2.41154923e+00, -1.83415801e+01],
    [ 1.23802116e-03,  1.42914470e-01,  3.28403240e-02],
], dtype=np.float32)


def _obs(env):
    return env.last_obs["extra"]


def _act(env, xyz_error, gripper):
    """Convert a Cartesian xyz error to joint deltas and step the env."""
    dq = _Jpinv @ xyz_error
    a = np.zeros(8, dtype=np.float32)
    a[:7] = np.clip(dq, -1.0, 1.0)
    a[7]  = gripper
    obs, _, terminated, truncated, info = env.step(a)
    return obs, terminated or truncated, info


def pick(env, object_name: str) -> bool:
    if object_name not in env.objects:
        return False

    # Phase 1: move above cube
    for _ in range(_MAX_STEPS):
        extra = _obs(env)
        delta = extra["tcp_to_cube_pos"][0].numpy()
        above = delta.copy()
        above[2] += 0.08
        _, done, _ = _act(env, above, gripper=1.0)
        if np.linalg.norm(above) < _THRESH or done:
            break

    # Phase 2: descend onto cube
    for _ in range(_MAX_STEPS):
        extra = _obs(env)
        delta = extra["tcp_to_cube_pos"][0].numpy()
        _, done, _ = _act(env, delta, gripper=1.0)
        if np.linalg.norm(delta) < _THRESH or done:
            break

    # Phase 3: close gripper
    for _ in range(30):
        _, done, _ = _act(env, np.zeros(3), gripper=-1.0)
        if done:
            break

    # Phase 4: lift
    for _ in range(60):
        _, done, _ = _act(env, np.array([0, 0, 0.05]), gripper=-1.0)
        if done:
            break

    return bool(_obs(env)["is_grasped"][0].item())


def _act_small(env, xyz_error, gripper, scale=0.3):
    """Same as _act but scales down the error for more precise control."""
    dq = _Jpinv @ (xyz_error * scale)
    a = np.zeros(8, dtype=np.float32)
    a[:7] = np.clip(dq, -1.0, 1.0)
    a[7]  = gripper
    obs, _, terminated, truncated, info = env.step(a)
    return obs, terminated or truncated, info


def place(env, object_name: str, target: str) -> bool:
    if object_name not in env.objects or target not in env.objects:
        return False

    # Phase 1: move TCP to above plate (ignore terminated to always complete)
    for _ in range(_MAX_STEPS * 6):
        extra = _obs(env)
        delta = extra["tcp_to_plate_pos"][0].numpy()
        above = delta.copy()
        above[2] += 0.10          # hover 10 cm above plate
        dq = _Jpinv @ (above * 0.5)
        a = np.zeros(8, dtype=np.float32)
        a[:7] = np.clip(dq, -1.0, 1.0)
        a[7] = -1.0
        env.step_force(a)
        if np.linalg.norm(above) < _THRESH:
            break

    # Phase 2: descend and release.
    # Target tcp_to_plate[2] = -0.018 (cube resting on plate).
    # Stop when norm < threshold OR norm stops decreasing (cube hit plate).
    prev_norm = float("inf")
    stall_count = 0
    for _ in range(_MAX_STEPS * 2):
        extra = _obs(env)
        delta = extra["tcp_to_plate_pos"][0].numpy()
        descend = delta.copy()
        descend[2] -= 0.018
        norm = np.linalg.norm(descend)
        if norm < _THRESH:
            break
        if norm >= prev_norm - 0.001:
            stall_count += 1
            if stall_count >= 5:   # norm not improving for 5 steps → cube hit plate
                break
        else:
            stall_count = 0
        prev_norm = norm
        dq = _Jpinv @ (descend * 0.5)
        a = np.zeros(8, dtype=np.float32)
        a[:7] = np.clip(dq, -1.0, 1.0)
        a[7] = -1.0
        env.step_force(a)

    # Phase 3: release gripper and let cube settle
    for _ in range(30):
        _, done, _ = _act(env, np.zeros(3), gripper=1.0)
        if done:
            break

    # Phase 4: retract TCP upward so cube can fall freely onto plate
    for _ in range(60):
        _, done, _ = _act(env, np.array([0, 0, 0.05]), gripper=1.0)
        if done:
            break

    extra = _obs(env)
    placed = np.linalg.norm(extra["cube_to_plate_pos"][0].numpy()[:2]) < 0.07
    return bool(placed)


def push(env, object_name: str, direction: str) -> bool:
    if object_name not in env.objects or direction not in VALID_DIRECTIONS:
        return False

    push_vec = _DIRECTION_VEC[direction] * 0.15  # push 15 cm

    # Approach cube from opposite side at cube height
    for _ in range(_MAX_STEPS):
        extra = _obs(env)
        delta = extra["tcp_to_cube_pos"][0].numpy()
        approach = delta - _DIRECTION_VEC[direction] * 0.05
        _, done, _ = _act(env, approach, gripper=1.0)
        if np.linalg.norm(approach) < _THRESH or done:
            break

    # Push
    for _ in range(80):
        _, done, _ = _act(env, push_vec, gripper=1.0)
        if done:
            break

    return True
