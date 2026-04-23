# ThinkBot 设计文档

**日期：** 2026-04-21  
**项目：** 机器人学课程期末项目  
**目标：** 用 LLM 驱动 ManiSkill3 仿真环境完成桌面操作任务

---

## 背景与动机

课程要求构建一个 LLM 驱动的机器人操作系统，能够接收自然语言指令，规划动作序列，并在仿真环境中执行。评估标准包括成功率、多步骤任务处理能力和演示效果。

---

## 架构

```
ThinkBot/
├── env/
│   ├── scene.py        # ManiSkill3 场景初始化，随机放置物体
│   └── primitives.py   # pick / place / push 原语动作
├── planner/
│   ├── client.py       # DeepSeek V3 API 封装（OpenAI 兼容接口）
│   └── prompt.py       # 系统提示词 + JSON 解析
├── pipeline/
│   ├── runner.py       # 感知→规划→执行→重试主循环
│   └── evaluator.py    # 批量评估 30 条指令
├── demo/
│   └── recorder.py     # MP4 录制 + matplotlib 图表
├── report/             # 最终报告资源
└── main.py             # 入口
```

### 数据流

```
自然语言指令 + 场景描述
    → DeepSeek V3（JSON 动作序列）
    → 解析 & 验证
    → ManiSkill3 执行
    → 成功/失败 → 最多重试 2 次
    → 记录结果
```

---

## 模块设计

### env 模块

- `scene.py`：初始化 ManiSkill3 桌面场景，随机放置 3-5 个物体（方块、圆柱、盘子等）；暴露 `get_scene_description() -> str` 返回当前场景的文字描述（物体名称、位置、颜色）
- `primitives.py`：实现三个原语动作
  - `pick(object_name) -> bool`
  - `place(object_name, target) -> bool`
  - `push(object_name, direction) -> bool`
  - 每个动作返回成功/失败布尔值

### planner 模块

- `client.py`：封装 DeepSeek V3 API（`https://api.deepseek.com`，OpenAI 兼容），处理请求/响应
- `prompt.py`：系统提示词要求模型输出固定 JSON 格式；解析并验证响应

**LLM 输出格式：**
```json
{
  "steps": [
    {"action": "pick", "object": "red_cube"},
    {"action": "place", "object": "red_cube", "target": "blue_plate"},
    {"action": "push", "object": "green_block", "direction": "left"}
  ],
  "reasoning": "先拿起红色方块，放到蓝色盘子上..."
}
```

### pipeline 模块

- `runner.py`：主执行循环
  1. 获取场景描述
  2. 调用 LLM 获取动作序列
  3. 逐步执行动作
  4. 失败时将失败原因加入上下文，重新请求 LLM（最多 2 次）
- `evaluator.py`：批量运行 30 条测试指令（10 简单 / 10 中等 / 10 复杂），记录成功率、平均步骤数、平均重试次数、耗时

---

## 技术栈

| 组件 | 选型 | 原因 |
|------|------|------|
| 仿真环境 | ManiSkill3 | 课程指定 |
| LLM | DeepSeek V3 | 低价（$0.27/M tokens），国内稳定 |
| Python | 3.10+ | ManiSkill3 要求 |
| 运行平台 | 联想拯救者（CUDA GPU）| ManiSkill3 需要 GPU 渲染 |

---

## 开发里程碑

| 日期 | 目标 |
|------|------|
| 4月21日 | 环境跑通；单条指令产出有效计划并执行 |
| 4月25日 | 主循环端到端跑通单步任务 |
| 4月28日 | 多步骤任务工作；准备演示 |
| 5月3日 | 评估数据就绪；图表和报告开始 |
| 5月10日 | 最终报告提交 |

---

## 验证方式

1. **环境验证：** `python -c "import mani_skill; print('OK')"` 无报错
2. **单指令验证：** `python main.py --instruction "把红色方块放到盘子上"` 输出有效 JSON 并执行
3. **批量评估：** `python -m pipeline.evaluator` 输出成功率表格
4. **演示：** 录制 MP4，叠加 LLM 输出文字
