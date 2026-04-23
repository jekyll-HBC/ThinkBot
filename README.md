# ThinkBot

机器人学课程期末项目：用 LLM（DeepSeek V3）驱动 ManiSkill3 仿真环境完成桌面操作任务。

## 项目结构

```
ThinkBot/
├── env/
│   ├── scene.py        # ManiSkill3 场景初始化 + get_scene_description()
│   └── primitives.py   # pick / place / push 原语动作
├── planner/
│   ├── client.py       # DeepSeek V3 API 封装
│   └── prompt.py       # 系统提示词 + JSON 解析
├── pipeline/
│   ├── runner.py       # 感知→规划→执行→重试主循环
│   └── evaluator.py    # 批量评估 30 条指令
├── demo/
│   └── recorder.py     # MP4 录制 + matplotlib 图表
├── tests/              # 所有单元测试（34 个，全部通过）
├── main.py             # 入口
└── requirements.txt
```

## 快速开始

### 1. 安装依赖

```bash
pip install -r requirements.txt
```

ManiSkill3 需要 CUDA GPU，单独安装：

```bash
pip install mani-skill
```

### 2. 配置 API Key

```bash
cp .env.example .env
# 编辑 .env，填入你的 DeepSeek API key
export DEEPSEEK_API_KEY=你的key
```

DeepSeek API key 申请地址：https://platform.deepseek.com

### 3. 运行

**单条指令：**
```bash
python main.py --instruction "Put the red cube on the blue plate"
```

**批量评估（30 条指令）：**
```bash
python main.py --evaluate
```

**运行测试（不需要 GPU 和 API key）：**
```bash
pytest tests/ -v
```

## 数据流

```
自然语言指令 + 场景描述
    → DeepSeek V3（JSON 动作序列）
    → 解析 & 验证
    → ManiSkill3 执行
    → 失败时最多重试 2 次
    → 记录结果
```

## LLM 输出格式

```json
{
  "steps": [
    {"action": "pick",  "object": "red_cube"},
    {"action": "place", "object": "red_cube", "target": "blue_plate"},
    {"action": "push",  "object": "green_block", "direction": "left"}
  ],
  "reasoning": "先拿起红色方块，放到蓝色盘子上..."
}
```

## 注意事项

- **不要把 API key 写进代码**，始终用环境变量 `DEEPSEEK_API_KEY`
- ManiSkill3 仿真只能在有 CUDA GPU 的机器上运行（联想拯救者）
- 所有测试用 mock，可以在 Mac 上直接跑
