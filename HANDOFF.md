# ThinkBot — AI 交接文档

## 项目状态（2026-04-21）

代码框架已完整实现，34 个单元测试全部通过。**尚未在真实 ManiSkill3 环境中运行过**，因为需要 CUDA GPU（联想拯救者）。

## 已完成的工作

| 模块 | 文件 | 状态 |
|------|------|------|
| 环境封装 | `env/scene.py`, `env/primitives.py` | ✅ 完成，测试通过 |
| LLM 规划器 | `planner/prompt.py`, `planner/client.py` | ✅ 完成，测试通过 |
| 执行管道 | `pipeline/runner.py`, `pipeline/evaluator.py` | ✅ 完成，测试通过 |
| 演示录制 | `demo/recorder.py` | ✅ 完成，测试通过 |
| 入口 | `main.py` | ✅ 完成 |

## 下一步：在拯救者上跑通

### 第一步：安装环境

```bash
# 在联想拯救者上（Windows WSL2 或 Linux）
pip install -r requirements.txt
pip install mani-skill

# 验证 ManiSkill3
python -c "import mani_skill; print('OK')"
```

### 第二步：设置 API Key

```bash
export DEEPSEEK_API_KEY=<从队友处获取>
```

### 第三步：跑通单条指令

```bash
python main.py --instruction "Pick up the red cube"
```

**预期输出：**
```
Scene:
Objects in the scene:
  - red_cube (red) at position (x=0.10, y=0.20, z=0.05)
  ...

Result: SUCCESS
Steps executed: 1, Retries: 0
```

### 第四步：如果 ManiSkill3 接口不匹配

`env/scene.py` 和 `env/primitives.py` 是最可能需要调整的地方。

**`env/scene.py` 的问题：**
- `make_scene()` 用的是 `PickCube-v1` 任务，实际场景可能需要换成其他任务名
- `get_scene_description()` 假设 `env.objects` 是一个字典，键为物体名，值有 `.color` 和 `.pose.p` 属性。如果 ManiSkill3 的实际 API 不同，需要修改这里

**`env/primitives.py` 的问题：**
- `pick/place/push` 目前调用 `env.robot.grasp/place/push`，这是占位符
- 需要替换成 ManiSkill3 实际的控制 API（查阅 ManiSkill3 文档中的 `step()` 接口）

### 第五步：录制演示视频

在 `pipeline/runner.py` 的 `run_instruction` 中，每执行一步后调用：

```python
frame = env.render()  # 返回 RGB numpy array
frames.append(frame)
```

然后用 `demo/recorder.save_episode_video(frames, "episode.mp4")` 保存。

### 第六步：批量评估

```bash
python main.py --evaluate
```

输出 `metrics.png`（成功率图表）和 `eval_results.json`（原始数据）。

## 关键接口说明

### `run_instruction` 返回值

```python
{
    "success": bool,
    "retries": int,        # 重试次数（0-2）
    "steps_executed": int, # 成功执行的步骤数
    "instruction": str,    # 原始指令
}
```

### `evaluate` 返回值

```python
{
    "total": int,
    "successes": int,
    "success_rate": float,
    "avg_retries": float,
    "avg_steps": float,
    "elapsed_s": float,
    "by_difficulty": {"simple": {...}, "medium": {...}, "complex": {...}},
    "raw": [...]  # 每条指令的 run_instruction 结果
}
```

### DeepSeekClient

```python
from planner.client import DeepSeekClient
from planner.prompt import build_system_prompt, build_user_message

client = DeepSeekClient()  # 读取 DEEPSEEK_API_KEY 环境变量
plan = client.plan(
    system_prompt=build_system_prompt(),
    user_message=build_user_message("pick the red cube", scene_desc),
    failure_context=None,  # 重试时传入上次失败原因
)
# plan = {"steps": [...], "reasoning": "..."}
```

## 常见问题

**Q: `import mani_skill` 报错**
A: ManiSkill3 需要 CUDA，确认在有 GPU 的机器上安装。

**Q: `DEEPSEEK_API_KEY not set` 报错**
A: `export DEEPSEEK_API_KEY=你的key`，或者在 `.env` 文件里设置后 `source .env`。

**Q: LLM 返回的 JSON 解析失败**
A: `planner/prompt.py` 的 `parse_plan()` 会抛出 `PlanParseError`，`runner.py` 会把这次当作失败并重试。如果频繁失败，检查系统提示词是否需要调整。

**Q: 测试怎么跑**
A: `pytest tests/ -v`，不需要 GPU 和 API key，全部用 mock。

## 代码风格

- 无注释（除非逻辑非常不直观）
- 函数签名清晰，靠命名表达意图
- 测试用 `unittest.mock`，不依赖真实环境
