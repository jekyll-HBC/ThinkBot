# ThinkBot — Team Collaboration Guide

## Repository Structure

```
thinkbot/
├── env/                  # Member A: ManiSkill3 simulation
│   ├── scene.py          # Scene initialization
│   └── primitives.py     # pick / place / push primitives
├── planner/              # Member B: LLM planner
│   ├── prompt.py         # System prompt design
│   ├── llm_client.py     # API call wrapper
│   └── parser.py         # Parse LLM output to action sequence
├── pipeline/             # Member C: Integration + evaluation
│   ├── runner.py         # Main loop (perceive → plan → execute)
│   └── eval.py           # Batch testing + success rate stats
├── demo/                 # Member D: Visualization + presentation
│   ├── recorder.py       # Record execution video
│   └── visualizer.py     # Real-time display of LLM output
├── data/
│   └── instructions.json # Test instruction set
├── report/               # Final report and slides
└── README.md
```

## Git Workflow

- `main` — stable, runnable code only; managed by Member C
- Each member works on their own branch:
  - `feat/env` — Member A
  - `feat/planner` — Member B
  - `feat/eval` — Member C
  - `feat/demo` — Member D
- Push at the end of each day; don't let local changes pile up
- Open a Pull Request to merge into `main`; Member C reviews and merges

---

## Member Roles

### Member A — Simulation Environment (`env/`)

**Goal:** Provide clean, callable functions so other members don't need to understand ManiSkill3 internals.

**Tasks:**
1. Install and configure ManiSkill3; write `requirements.txt` and setup instructions
2. `scene.py` — initialize a tabletop scene with N randomly placed objects (color/shape configurable); expose `reset()` and `get_scene_description()` methods
3. `primitives.py` — implement `pick(obj_name)`, `place(obj_name, target)`, `push(obj_name, direction)`; each returns a success/failure status
4. `test_env.py` — verify the environment runs and actions execute correctly

**Working with Claude Code:**
- Paste ManiSkill3 official examples into Claude and ask it to adapt them to your scene
- When you hit a physics engine error, paste the full traceback and ask Claude to locate the root cause
- Example prompt: *"I want to create a tabletop scene in ManiSkill3 with 3 colored blocks. Write scene.py with a reset() method and a get_scene_description() method that returns a text description of object positions."*

---

### Member B — LLM Planner (`planner/`)

**Goal:** Given a natural language instruction + scene description, reliably output a parseable action sequence.

**Tasks:**
1. `llm_client.py` — wrap Claude / GPT-4o API calls behind a unified interface
2. `prompt.py` — design the system prompt; define primitive action format; constrain output to JSON
3. `parser.py` — parse LLM JSON output into `[{"action": "pick", "obj": "red_block"}, ...]`; handle malformed responses gracefully
4. Test at least 20 different instructions; document which are stable and which fail

**Working with Claude Code:**
- Iterate on your prompt with Claude; after each change, ask it to run test cases and check output stability
- Ask Claude to write edge-case handling in the parser (LLM output is sometimes malformed)
- Example prompt: *"Design a system prompt so the LLM receives a scene description (object names and positions) and a user instruction, and outputs only a JSON array where each element is {action, obj, target} and action is one of pick / place / push."*

---

### Member C — Integration & Evaluation (`pipeline/`)

**Goal:** Connect A and B into a working pipeline and produce experimental results.

**Tasks:**
1. `runner.py` — main loop: call `get_scene_description()` → call LLM planner → execute actions step by step → on failure, re-perceive and re-plan (max 2 retries)
2. `eval.py` — read `data/instructions.json`, run batch tests, output a success-rate table
3. Design the test instruction set: 10 simple / 10 medium / 10 complex instructions
4. Own the `main` branch; review and merge PRs from A, B, and D

**Working with Claude Code:**
- Ask Claude to write the glue code connecting A and B; focus on matching function signatures
- Ask Claude to help design the instruction set to cover edge cases
- Example prompt: *"Write runner.py with this flow: 1) get scene description 2) call llm_plan(instruction, scene) 3) execute each action in sequence 4) if a step fails, re-fetch the scene and re-plan, max 2 retries."*

---

### Member D — Demo & Report (`demo/`, `report/`)

**Goal:** Maximize presentation impact; write a clear and convincing final report.

**Tasks:**
1. `recorder.py` — record simulation execution as mp4; overlay the current LLM-generated instruction as on-screen text
2. `visualizer.py` — real-time terminal or simple GUI showing the full flow: user input → LLM plan → execution steps
3. Use matplotlib to turn Member C's experiment data into charts (success-rate bar charts, complexity comparison)
4. Write the final report (expand from the proposal) and prepare slides

**Working with Claude Code:**
- Ask Claude to write the recording and visualization scripts
- Give Claude the raw experiment data (CSV or JSON) and ask it to generate matplotlib chart code directly
- Ask Claude to proofread report English and check logical flow
- Example prompt: *"Write a script that overlays text on ManiSkill3 rendered frames showing the current action being executed and the raw LLM output, then saves the result as an mp4."*

---

## Timeline

| Date | Milestone |
|------|-----------|
| Apr 18 | Submit proposal; create GitHub repo; everyone clones |
| Apr 21 | A: environment runs; B: single instruction produces valid plan |
| Apr 25 | C: main loop runs end-to-end on single-step tasks |
| Apr 28 | Multi-step tasks working; prepare for Apr 29 presentation |
| May 3  | Evaluation data ready; D starts charts and report |
| May 10 | Final report submitted |

---

## Daily Sync (recommended)

At the end of each day, post your module's current function signatures in the group chat. Member C checks for interface compatibility. Catch mismatches early — don't wait until integration week.
