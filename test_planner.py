from planner.llm_client import get_plan
from planner.parser import parse_plan, PlanParseError

scene = "There is a red apple on the table and a basket on the floor."
instruction = "Put the apple in the basket."

raw = get_plan(scene, instruction)
print("Raw response:", raw)

try:
    actions = parse_plan(raw)
    print("Parsed actions:", actions)
except PlanParseError as e:
    print(f"Parse failed: {e}")
