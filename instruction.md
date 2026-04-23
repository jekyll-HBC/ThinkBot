● ThinkBot 使用说明

  每次启动

  # 1. 打开 Windows Terminal，进入 WSL2
  wsl

  # 2. 进入项目目录
  cd /mnt/d/ThinkBot

  # 3. 激活虚拟环境
  source venv/bin/activate

  # 4. 确认环境变量（DeepSeek API Key）
  echo $DEEPSEEK_API_KEY
  # 如果为空，需要设置：
  export DEEPSEEK_API_KEY="你的key"

  ---
  基本用法

  执行单条指令（不录像）
  python main.py --instruction "Pick up the red cube"

  执行指令 + 录像
  python main.py --instruction "Pick up the red cube" --record
  视频保存在 D:\ThinkBot\episode-episode-0.mp4，Windows 文件管理器直接打开。

  批量评估（30条指令）
  python main.py --evaluate
  结果保存到 eval_results.json，图表保存到 metrics.png。

  指定随机种子（复现场景）
  python main.py --instruction "Pick up the red cube" --seed 42

  启用 GPU 物理（原生 Linux 或修复 CUDA 后）
  python main.py --instruction "Pick up the red cube" --sim-backend gpu

  ---
  支持的指令类型

  机器人能理解三种动作，LLM 会把自然语言拆解成这些步骤：

  ┌───────────────┬──────────────────────────────────┐
  │     动作      │             示例指令             │
  ├───────────────┼──────────────────────────────────┤
  │ pick（抓取）  │ "Pick up the red cube"           │
  ├───────────────┼──────────────────────────────────┤
  │ place（放置） │ "Place the red cube on the goal" │
  ├───────────────┼──────────────────────────────────┤
  │ push（推动）  │ "Push the red cube to the left"  │
  └───────────────┴──────────────────────────────────┘

  方向支持：left / right / forward / backward

  场景里固定有两个对象：red_cube（红色方块）和 goal（目标位置）。

  ---
  输出解读

  Scene:
  Objects in the scene:
    - red_cube (red) at position (x=-0.00, y=0.05, z=0.02)   ← 方块当前坐标
    - goal (none) at position (x=0.03, y=-0.00, z=0.29)       ← 目标点坐标

  Result: SUCCESS          ← 动作执行成功
  Steps executed: 1        ← LLM 规划了几步
  Retries: 0               ← 失败重试次数（最多2次）

  ---
  常见问题

  API 余额不足
  openai.APIStatusError: Error code: 402 - Insufficient Balance
  去 https://platform.deepseek.com 充值。

  CUDA 报错（不影响正常使用）
  UserWarning: Deprecated member. Use Frame.parentJoint instead.
  这是 sapien 库的无害警告，忽略即可。

  视频没生成
  确认装了 moviepy：
  pip install moviepy
