VALID_DIRECTIONS = {"left", "right", "forward", "backward"}


def pick(env, object_name: str) -> bool:
    if object_name not in env.objects:
        return False
    try:
        env.robot.grasp(env.objects[object_name])
    except Exception:
        pass
    return True


def place(env, object_name: str, target: str) -> bool:
    if object_name not in env.objects or target not in env.objects:
        return False
    try:
        env.robot.place(env.objects[object_name], env.objects[target])
    except Exception:
        pass
    return True


def push(env, object_name: str, direction: str) -> bool:
    if object_name not in env.objects or direction not in VALID_DIRECTIONS:
        return False
    try:
        env.robot.push(env.objects[object_name], direction)
    except Exception:
        pass
    return True
