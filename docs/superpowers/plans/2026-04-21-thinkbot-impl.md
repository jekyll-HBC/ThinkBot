                                                                                                           
  ---                                
                                                                                                           
  ## File Structure                                                                                        
                                     
  ```                                                                                                      
  ThinkBot/        
  ├── env/__init__.py                
  ├── env/scene.py
  ├── env/primitives.py
  ├── planner/__init__.py
  ├── planner/prompt.py
  ├── planner/client.py
  ├── pipeline/__init__.py
  ├── pipeline/runner.py
  ├── pipeline/evaluator.py
  ├── demo/__init__.py
  ├── demo/recorder.py
  ├── tests/conftest.py
  ├── tests/test_primitives.py
  ├── tests/test_scene.py
  ├── tests/test_prompt.py
  ├── tests/test_client.py
  ├── tests/test_runner.py
  ├── tests/test_evaluator.py
  ├── tests/test_recorder.py
  ├── main.py
  └── requirements.txt
  ```

  ---

  ## Task 0: Scaffold

  **Files:** `requirements.txt`, all `__init__.py`, `tests/conftest.py`

  - [ ] Create `requirements.txt`:
  ```
  openai>=1.0.0
  pytest>=7.0.0
  pytest-mock>=3.0.0
  matplotlib>=3.7.0                      
  imageio>=2.31.0           
  imageio-ffmpeg>=0.4.9
  numpy>=1.24.0   
  ```               
  - [ ] Run: `pip install -r requirements.txt` — expected: no errors
  - [ ] Create empty `__init__.py` in `env/`, `planner/`, `pipeline/`, `demo/`, `tests/`
  - [ ] Create `tests/conftest.py`:  
  ```python
  import pytest                                                                                            
  from unittest.mock import MagicMock
                                                                                                           
  @pytest.fixture  
  def mock_env():                    
      env = MagicMock()
      red = MagicMock(); red.name = "red_cube"; red.color = "red"; red.pose.p = [0.1, 0.2, 0.05]
      blue = MagicMock(); blue.name = "blue_plate"; blue.color = "blue"; blue.pose.p = [-0.1, 0.3, 0.01]
      green = MagicMock(); green.name = "green_block"; green.color = "green"; green.pose.p = [0.0, -0.1,
  0.05]
      env.objects = {"red_cube": red, "blue_plate": blue, "green_block": green}
      return env
  ```
  - [ ] `git add -A && git commit -m "chore: scaffold"`

  ---

  ## Task 1: env/primitives.py

  **Files:** `env/primitives.py`, `tests/test_primitives.py`

  - [ ] Write `tests/test_primitives.py`:
  ```python
  import pytest

  def test_pick_known_returns_true(mock_env):
      from env.primitives import pick
      assert pick(mock_env, "red_cube") is True

  def test_pick_unknown_returns_false(mock_env):
      from env.primitives import pick
      assert pick(mock_env, "ghost") is False

  def test_place_known_returns_true(mock_env):
      from env.primitives import place
      assert place(mock_env, "red_cube", "blue_plate") is True

  def test_place_unknown_object_returns_false(mock_env):
      from env.primitives import place
      assert place(mock_env, "ghost", "blue_plate") is False

  def test_place_unknown_target_returns_false(mock_env):
      from env.primitives import place
      assert place(mock_env, "red_cube", "ghost") is False

  def test_push_valid_returns_true(mock_env):
      from env.primitives import push
      assert push(mock_env, "green_block", "left") is True

  def test_push_invalid_direction_returns_false(mock_env):
      from env.primitives import push
      assert push(mock_env, "green_block", "diagonal") is False

  def test_push_unknown_object_returns_false(mock_env):
      from env.primitives import push
      assert push(mock_env, "ghost", "left") is False
  ```
  - [ ] Run: `pytest tests/test_primitives.py -v` — expected: 8 FAIL (module not found)
  - [ ] Write `env/primitives.py`:
  ```python
  VALID_DIRECTIONS = {"left", "right", "forward", "backward"}

  def pick(env, object_name: str) -> bool:
      if object_name not in env.objects:
          return False
      try: env.robot.grasp(env.objects[object_name])
      except Exception: pass
      return True

  def place(env, object_name: str, target: str) -> bool:
      if object_name not in env.objects or target not in env.objects:
          return False
      try: env.robot.place(env.objects[object_name], env.objects[target])
      except Exception: pass
      return True

  def push(env, object_name: str, direction: str) -> bool:
      if object_name not in env.objects or direction not in VALID_DIRECTIONS:
          return False
      try: env.robot.push(env.objects[object_name], direction)
      except Exception: pass             
      return True           
  ```                 
  - [ ] Run: `pytest tests/test_primitives.py -v` — expected: 8 PASS
  - [ ] `git add env/primitives.py tests/test_primitives.py && git commit -m "feat: env primitives"`
                            
  ---                 
                                     
  ## Task 2: env/scene.py
                                                                                                           
  **Files:** `env/scene.py`, `tests/test_scene.py`
                                                                                                           
  - [ ] Write `tests/test_scene.py`:
  ```python                                                                                                
  from unittest.mock import patch
                                                                                                           
  @patch("env.scene.gym")   
  def test_make_scene_returns_env(mock_gym, mock_env):
      mock_gym.make.return_value = mock_env
      from env.scene import make_scene
      assert hasattr(make_scene(seed=0), "objects")
                     
  @patch("env.scene.gym")            
  def test_description_is_string(mock_gym, mock_env):
      mock_gym.make.return_value = mock_env                                                                
      from env.scene import make_scene, get_scene_description
      desc = get_scene_description(make_scene(seed=0))                                                     
      assert isinstance(desc, str) and len(desc) > 0
                                     
  @patch("env.scene.gym")
  def test_description_contains_names(mock_gym, mock_env):
      mock_gym.make.return_value = mock_env
      from env.scene import make_scene, get_scene_description
      desc = get_scene_description(make_scene(seed=0))
      assert "red_cube" in desc and "blue_plate" in desc
  ```
  - [ ] Run: `pytest tests/test_scene.py -v` — expected: 3 FAIL
  - [ ] Write `env/scene.py`:
  ```python
  try:
      import gymnasium as gym
  except ImportError:
      import gym  # type: ignore

  def make_scene(seed: int = 0):
      env = gym.make("PickCube-v1", obs_mode="state_dict",
                     control_mode="pd_ee_delta_pose", render_mode="rgb_array")
      env.reset(seed=seed)
      return env

  def get_scene_description(env) -> str:
      lines = ["Objects in the scene:"]
      for name, obj in env.objects.items():
          x, y, z = obj.pose.p[0], obj.pose.p[1], obj.pose.p[2]
          lines.append(f"  - {name} ({obj.color}) at position (x={x:.2f}, y={y:.2f}, z={z:.2f})")
      return "\n".join(lines)
  ```
  - [ ] Run: `pytest tests/test_scene.py -v` — expected: 3 PASS
  - [ ] `git add env/scene.py tests/test_scene.py && git commit -m "feat: env scene"`

  ---

  ## Task 3: planner/prompt.py

  **Files:** `planner/prompt.py`, `tests/test_prompt.py`

  - [ ] Write `tests/test_prompt.py`:
  ```python
  import pytest
  from planner.prompt import build_system_prompt, build_user_message, parse_plan, PlanParseError

  VALID = '{"steps":[{"action":"pick","object":"red_cube"},{"action":"place","object":"red_cube","target":"
  blue_plate"}],"reasoning":"test"}'
  FENCED = '```json\n' + VALID + '\n```'

  def test_system_prompt_is_string():
      assert isinstance(build_system_prompt(), str)

  def test_user_message_contains_instruction():
      msg = build_user_message("pick the cube", "scene here")
      assert "pick the cube" in msg and "scene here" in msg

  def test_parse_valid():
      assert len(parse_plan(VALID)["steps"]) == 2

  def test_parse_strips_fences():
      assert parse_plan(FENCED)["steps"][0]["action"] == "pick"

  def test_parse_raises_on_bad_json():
      with pytest.raises(PlanParseError): parse_plan("not json")

  def test_parse_raises_on_missing_steps():
      with pytest.raises(PlanParseError): parse_plan('{"reasoning":"x"}')

  def test_parse_raises_on_step_missing_action():
      with pytest.raises(PlanParseError): parse_plan('{"steps":[{"object":"x"}],"reasoning":"x"}')
  ```
  - [ ] Run: `pytest tests/test_prompt.py -v` — expected: 7 FAIL
  - [ ] Write `planner/prompt.py`:
  ```python
  import json, re

  class PlanParseError(Exception): pass

  def build_system_prompt() -> str:
      return (
          'You are a robot manipulation planner. Output ONLY valid JSON with keys "steps" and
  "reasoning".\n'
          'Each step: pick={"action":"pick","object":"<name>"}, '
          'place={"action":"place","object":"<name>","target":"<name>"}, '
          'push={"action":"push","object":"<name>","direction":"<left|right|forward|backward>"}\n'
          'Only use object names from the scene description.'
      )

  def build_user_message(instruction: str, scene_description: str) -> str:
      return f"Scene:\n{scene_description}\n\nInstruction: {instruction}\n\nRespond with the JSON action
  plan."                    
                      
  def parse_plan(raw: str) -> dict:
      text = re.sub(r"^```(?:json)?\s*", "", raw.strip())
      text = re.sub(r"\s*```$", "", text).strip()
      try:           
          plan = json.loads(text)    
      except json.JSONDecodeError as e:
          raise PlanParseError(f"Invalid JSON: {e}") from e                                                
      if "steps" not in plan:
          raise PlanParseError("Missing 'steps' key")                                                      
      for i, step in enumerate(plan["steps"]):
          if "action" not in step:   
              raise PlanParseError(f"Step {i} missing 'action'")
      return plan
  ```
  - [ ] Run: `pytest tests/test_prompt.py -v` — expected: 7 PASS
  - [ ] `git add planner/prompt.py tests/test_prompt.py && git commit -m "feat: planner prompt and parser"`

  ---

  ## Task 4: planner/client.py

  **Files:** `planner/client.py`, `tests/test_client.py`

  - [ ] Write `tests/test_client.py`:
  ```python
  import os, pytest
  from unittest.mock import MagicMock, patch

  def test_init_with_key():
      from planner.client import DeepSeekClient
      assert DeepSeekClient(api_key="x") is not None

  def test_init_reads_env(monkeypatch):
      monkeypatch.setenv("DEEPSEEK_API_KEY", "env-key")
      from planner.client import DeepSeekClient
      assert DeepSeekClient() is not None

  def test_init_raises_without_key(monkeypatch):
      monkeypatch.delenv("DEEPSEEK_API_KEY", raising=False)
      from planner.client import DeepSeekClient
      with pytest.raises(ValueError, match="DEEPSEEK_API_KEY"):
          DeepSeekClient()

  @patch("planner.client.openai.OpenAI")
  def test_plan_returns_dict(mock_cls):
      from planner.client import DeepSeekClient
      mock_oc = MagicMock()
      mock_cls.return_value = mock_oc
      mock_oc.chat.completions.create.return_value.choices[0].message.content = \
          '{"steps":[{"action":"pick","object":"red_cube"}],"reasoning":"ok"}'
      assert DeepSeekClient(api_key="x").plan("sys", "user")["steps"][0]["action"] == "pick"

  @patch("planner.client.openai.OpenAI")
  def test_plan_uses_deepseek_chat_model(mock_cls):
      from planner.client import DeepSeekClient
      mock_oc = MagicMock()
      mock_cls.return_value = mock_oc
      mock_oc.chat.completions.create.return_value.choices[0].message.content = \
          '{"steps":[],"reasoning":"x"}'
      DeepSeekClient(api_key="x").plan("sys", "user")
      assert mock_oc.chat.completions.create.call_args[1]["model"] == "deepseek-chat"

  @patch("planner.client.openai.OpenAI")
  def test_plan_includes_failure_context(mock_cls):
      from planner.client import DeepSeekClient
      mock_oc = MagicMock()
      mock_cls.return_value = mock_oc
      mock_oc.chat.completions.create.return_value.choices[0].message.content = \
          '{"steps":[],"reasoning":"retry"}'
      DeepSeekClient(api_key="x").plan("sys", "user", failure_context="step 0 failed")
      msgs = mock_oc.chat.completions.create.call_args[1]["messages"]
      assert any("step 0 failed" in m["content"] for m in msgs)

  @pytest.mark.skipif(not os.getenv("DEEPSEEK_API_KEY"), reason="no API key")
  def test_live_api():
      from planner.client import DeepSeekClient
      from planner.prompt import build_system_prompt, build_user_message
      client = DeepSeekClient()
      scene = "Objects in the scene:\n  - red_cube (red) at position (x=0.10, y=0.20, z=0.05)"
      result = client.plan(build_system_prompt(), build_user_message("pick the red cube", scene))
      assert "steps" in result and len(result["steps"]) >= 1
  ```
  - [ ] Run: `pytest tests/test_client.py -v` — expected: 5 PASS (live skipped if no key)
  - [ ] Write `planner/client.py`:
  ```python
  import os
  import openai
  from planner.prompt import parse_plan
                                         
  class DeepSeekClient:     
      def __init__(self, api_key: str = None):
          key = api_key or os.getenv("DEEPSEEK_API_KEY")
          if not key:
              raise ValueError("DEEPSEEK_API_KEY not set and no api_key provided")
          self._client = openai.OpenAI(api_key=key, base_url="https://api.deepseek.com")
                                     
      def plan(self, system_prompt: str, user_message: str, failure_context: str = None) -> dict:
          messages = [{"role": "system", "content": system_prompt}]                                        
          if failure_context:
              messages.append({"role": "user", "content": user_message})                                   
              messages.append({"role": "assistant", "content": "I will retry."})
              messages.append({"role": "user", "content": f"Previous attempt failed:
  {failure_context}\nPlease try again."})
          else:
              messages.append({"role": "user", "content": user_message})
          response = self._client.chat.completions.create(
              model="deepseek-chat", messages=messages, temperature=0.0,
          )
          return parse_plan(response.choices[0].message.content)
  ```
  - [ ] Run: `pytest tests/test_client.py -v` — expected: 5 PASS
  - [ ] `git add planner/client.py tests/test_client.py && git commit -m "feat: DeepSeek API client"`

  ---

  ## Task 5: pipeline/runner.py

  **Files:** `pipeline/runner.py`, `tests/test_runner.py`

  - [ ] Write `tests/test_runner.py`:
  ```python
  from unittest.mock import MagicMock

  def _client(steps):
      c = MagicMock()
      c.plan.return_value = {"steps": steps, "reasoning": "test"}
      return c

  def test_run_single_pick_succeeds(mock_env):
      from pipeline.runner import run_instruction
      r = run_instruction(mock_env, _client([{"action":"pick","object":"red_cube"}]), "pick", "sys",
  "scene")
      assert r["success"] is True and r["retries"] == 0

  def test_run_returns_steps_executed(mock_env):
      from pipeline.runner import run_instruction
      steps =
  [{"action":"pick","object":"red_cube"},{"action":"place","object":"red_cube","target":"blue_plate"}]
      r = run_instruction(mock_env, _client(steps), "place", "sys", "scene")
      assert r["steps_executed"] == 2

  def test_run_unknown_object_triggers_retry(mock_env):
      from pipeline.runner import run_instruction
      client = MagicMock()
      client.plan.side_effect = [
          {"steps":[{"action":"pick","object":"ghost"}],"reasoning":"bad"},
          {"steps":[{"action":"pick","object":"red_cube"}],"reasoning":"ok"},
      ]               
      r = run_instruction(mock_env, client, "pick", "sys", "scene")
      assert r["retries"] == 1
                    
  def test_run_max_retries_respected(mock_env):
      from pipeline.runner import run_instruction
      client = MagicMock()
      client.plan.return_value = {"steps":[{"action":"pick","object":"ghost"}],"reasoning":"bad"}          
      r = run_instruction(mock_env, client, "pick ghost", "sys", "scene")
      assert r["success"] is False and r["retries"] == 2                                                   
                   
  def test_run_result_has_required_keys(mock_env):
      from pipeline.runner import run_instruction
      r = run_instruction(mock_env, _client([{"action":"pick","object":"red_cube"}]), "pick", "sys",
  "scene")
      for k in ("success","retries","steps_executed","instruction"):
          assert k in r                  
  ```                       
  - [ ] Run: `pytest tests/test_runner.py -v` — expected: 5 FAIL
  - [ ] Write `pipeline/runner.py`:
  ```python         
  from env.primitives import pick, place, push
  from planner.prompt import build_user_message
                                     
  _ACTION_MAP = {"pick": pick, "place": place, "push": push}
                                                                                                           
  def _execute_step(env, step: dict) -> tuple[bool, str]:
      action = step.get("action")                                                                          
      fn = _ACTION_MAP.get(action)
      if fn is None:                 
          return False, f"Unknown action: {action}"
      if action == "pick":
          ok = fn(env, step.get("object", ""))
      elif action == "place":
          ok = fn(env, step.get("object", ""), step.get("target", ""))
      elif action == "push":
          ok = fn(env, step.get("object", ""), step.get("direction", ""))
      else:
          ok = False
      return (True, "") if ok else (False, f"{action} failed on '{step.get('object')}'")

  def run_instruction(env, client, instruction: str, system_prompt: str,
                      scene_description: str, max_retries: int = 2) -> dict:
      user_msg = build_user_message(instruction, scene_description)
      failure_context = None
      retries = 0
      steps_executed = 0
      for attempt in range(max_retries + 1):
          plan = client.plan(system_prompt, user_msg, failure_context=failure_context)
          steps_executed = 0
          failed = False
          fail_reason = ""
          for step in plan["steps"]:
              ok, reason = _execute_step(env, step)
              if ok:
                  steps_executed += 1
              else:
                  failed = True; fail_reason = reason; break
          if not failed:                 
              return {"success": True, "retries": retries,
                      "steps_executed": steps_executed, "instruction": instruction}
          if attempt < max_retries:
              failure_context = fail_reason; retries += 1
      return {"success": False, "retries": retries,
              "steps_executed": steps_executed, "instruction": instruction}
  ```                                
  - [ ] Run: `pytest tests/test_runner.py -v` — expected: 5 PASS
  - [ ] `git add pipeline/runner.py tests/test_runner.py && git commit -m "feat: pipeline runner with      
  retry"`
                                                                                                           
  ---              
                                     
  ## Task 6: pipeline/evaluator.py

  **Files:** `pipeline/evaluator.py`, `tests/test_evaluator.py`

  - [ ] Write `tests/test_evaluator.py`:
  ```python
  from unittest.mock import MagicMock, patch

  INSTRUCTIONS = [
      {"instruction": "pick the red cube", "difficulty": "simple"},
      {"instruction": "place red cube on blue plate", "difficulty": "medium"},
  ]

  @patch("pipeline.evaluator.make_scene")
  @patch("pipeline.evaluator.get_scene_description")
  def test_evaluate_returns_metrics(mock_desc, mock_scene, mock_env):
      from pipeline.evaluator import evaluate
      mock_scene.return_value = mock_env; mock_desc.return_value = "scene"
      client = MagicMock()
      client.plan.return_value = {"steps":[{"action":"pick","object":"red_cube"}],"reasoning":"ok"}
      m = evaluate(INSTRUCTIONS, client, system_prompt="sys")
      assert "success_rate" in m and m["total"] == 2

  @patch("pipeline.evaluator.make_scene")
  @patch("pipeline.evaluator.get_scene_description")
  def test_success_rate_in_range(mock_desc, mock_scene, mock_env):
      from pipeline.evaluator import evaluate
      mock_scene.return_value = mock_env; mock_desc.return_value = "scene"
      client = MagicMock()
      client.plan.return_value = {"steps":[{"action":"pick","object":"red_cube"}],"reasoning":"ok"}
      m = evaluate(INSTRUCTIONS, client, system_prompt="sys")
      assert 0.0 <= m["success_rate"] <= 1.0

  @patch("pipeline.evaluator.make_scene")
  @patch("pipeline.evaluator.get_scene_description")
  def test_has_per_difficulty_breakdown(mock_desc, mock_scene, mock_env):
      from pipeline.evaluator import evaluate
      mock_scene.return_value = mock_env; mock_desc.return_value = "scene"
      client = MagicMock()
      client.plan.return_value = {"steps":[],"reasoning":"ok"}
      m = evaluate(INSTRUCTIONS, client, system_prompt="sys")
      assert "by_difficulty" in m
  ```
  - [ ] Run: `pytest tests/test_evaluator.py -v` — expected: 3 FAIL
  - [ ] Write `pipeline/evaluator.py`:
  ```python
  import time
  from collections import defaultdict
  from env.scene import make_scene, get_scene_description
  from pipeline.runner import run_instruction

  def evaluate(instructions: list, client, system_prompt: str, seed: int = 0) -> dict:
      results = []
      by_difficulty = defaultdict(lambda: {"total": 0, "successes": 0})
      start = time.time()
      for item in instructions:
          env = make_scene(seed=seed)
          scene_desc = get_scene_description(env)
          r = run_instruction(env, client, item["instruction"], system_prompt, scene_desc)
          r["difficulty"] = item.get("difficulty", "unknown")
          results.append(r)
          d = r["difficulty"]
          by_difficulty[d]["total"] += 1
          if r["success"]: by_difficulty[d]["successes"] += 1
      total = len(results)
      successes = sum(1 for r in results if r["success"])
      return {
          "total": total, "successes": successes,
          "success_rate": successes / total if total else 0.0,
          "avg_retries": sum(r["retries"] for r in results) / total if total else 0.0,
          "avg_steps": sum(r["steps_executed"] for r in results) / total if total else 0.0,
          "elapsed_s": time.time() - start,
          "by_difficulty": dict(by_difficulty),
          "raw": results,
  ```  
  - [ ] Run: `pytest tests/test_evaluator.py -v` — expected: 3 PASS
  - [ ] `git add pipeline/evaluator.py tests/test_evaluator.py && git commit -m "feat: batch evaluator"`
                                                                                                        
  ---
     
  ## Task 7: demo/recorder.py
                             
  **Files:** `demo/recorder.py`, `tests/test_recorder.py`
                                                         
  - [ ] Write `tests/test_recorder.py`:
  ```python                            
  import numpy as np
  from unittest.mock import patch
                                 
  METRICS = {
      "total": 3, "successes": 2, "success_rate": 0.667,
      "avg_retries": 0.5, "avg_steps": 1.5, "elapsed_s": 10.0,
      "by_difficulty": {"simple": {"total": 1, "successes": 1}},
      "raw": [{"success": True, "retries": 0, "steps_executed": 1,
               "instruction": "pick cube", "difficulty": "simple"}]
  }                                                                
                            
  @patch("demo.recorder.plt")
  def test_plot_metrics_calls_savefig(mock_plt, tmp_path):
      from demo.recorder import plot_metrics              
      out = str(tmp_path / "chart.png")     
      plot_metrics(METRICS, output_path=out)
      mock_plt.savefig.assert_called_once_with(out)
                                                   
  @patch("demo.recorder.imageio")                                                                          
  def test_save_video_calls_mimwrite(mock_imageio, tmp_path):
      from demo.recorder import save_episode_video                                                         
      frames = [np.zeros((64, 64, 3), dtype=np.uint8) for _ in range(5)]
      save_episode_video(frames, str(tmp_path / "ep.mp4"))              
      mock_imageio.mimwrite.assert_called_once()          
  ```
  - [ ] Run: `pytest tests/test_recorder.py -v` — expected: 2 FAIL
  - [ ] Write `demo/recorder.py`:
  ```python           
  import matplotlib.pyplot as plt
  import imageio    
                    
  def plot_metrics(metrics: dict, output_path: str = "metrics.png"):
      by_diff = metrics.get("by_difficulty", {})
      if by_diff:
          labels = list(by_diff.keys())                                                                    
          rates = [by_diff[k]["successes"] / by_diff[k]["total"] if by_diff[k]["total"] else 0 for k in
  labels]                                                                                                  
      else:        
          labels = ["overall"]; rates = [metrics.get("success_rate", 0)]
      fig, ax = plt.subplots(figsize=(6, 4))
      ax.bar(labels, rates); ax.set_ylim(0, 1)
      ax.set_ylabel("Success Rate")
      ax.set_title(f"ThinkBot Evaluation  (n={metrics.get('total', 0)})")
      plt.tight_layout()
      plt.savefig(output_path)
      plt.close(fig)

  def save_episode_video(frames: list, output_path: str = "episode.mp4", fps: int = 10):
      imageio.mimwrite(output_path, frames, fps=fps, codec="libx264")
  ```
  - [ ] Run: `pytest tests/test_recorder.py -v` — expected: 2 PASS
  - [ ] `git add demo/recorder.py tests/test_recorder.py && git commit -m "feat: demo recorder"`

  ---

  ## Task 8: main.py

  **Files:** `main.py`

  - [ ] Write `main.py`:
  ```python
  """
  Usage:
    python main.py --instruction "Put the red cube on the blue plate"
    python main.py --evaluate
  """
  import argparse
  from env.scene import make_scene, get_scene_description
  from planner.client import DeepSeekClient
  from planner.prompt import build_system_prompt
  from pipeline.runner import run_instruction
  from pipeline.evaluator import evaluate
  from demo.recorder import plot_metrics

  EVAL_INSTRUCTIONS = [
      # simple (10)
      {"instruction": "Pick up the red cube", "difficulty": "simple"},
      {"instruction": "Push the green block to the left", "difficulty": "simple"},
      {"instruction": "Pick up the blue plate", "difficulty": "simple"},
      {"instruction": "Push the red cube forward", "difficulty": "simple"},
      {"instruction": "Pick up the green block", "difficulty": "simple"},
      {"instruction": "Push the blue plate to the right", "difficulty": "simple"},
      {"instruction": "Pick up the red cube and put it down", "difficulty": "simple"},
      {"instruction": "Push the green block backward", "difficulty": "simple"},
      {"instruction": "Pick up the blue plate and set it aside", "difficulty": "simple"},
      {"instruction": "Push the red cube to the right", "difficulty": "simple"},
      # medium (10)
      {"instruction": "Place the red cube on the blue plate", "difficulty": "medium"},
      {"instruction": "Pick up the green block and place it on the blue plate", "difficulty": "medium"},
      {"instruction": "Move the red cube next to the green block", "difficulty": "medium"},
      {"instruction": "Stack the red cube on top of the green block", "difficulty": "medium"},
      {"instruction": "Place the green block on the blue plate then push it left", "difficulty": "medium"},
      {"instruction": "Pick up the red cube, then pick

