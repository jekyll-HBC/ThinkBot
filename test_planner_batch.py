from planner.llm_client import get_plan
from planner.parser import parse_plan, PlanParseError

TEST_CASES = [
    # Simple single-step
    ("A red apple is on the table. A basket is on the floor.", "Put the apple in the basket."),
    ("A blue cup is on the desk. A shelf is on the wall.", "Move the cup to the shelf."),
    ("A book is on the chair. A box is on the floor.", "Place the book in the box."),
    ("A ball is on the floor. A bin is in the corner.", "Push the ball into the bin."),
    ("A bottle is on the counter. A tray is next to it.", "Move the bottle onto the tray."),
    ("A pen is on the table. A drawer is below the table.", "Put the pen in the drawer."),
    ("A toy is on the floor. A shelf is on the wall.", "Place the toy on the shelf."),

    # Medium multi-step
    ("A red apple and a banana are on the table. A basket is on the floor.", "Put all fruits in the basket."),
    ("A cup and a plate are on the counter. A tray is on the table.", "Move the cup and plate onto the tray."),
    ("A book is on the floor. A pencil is on the chair. A box is on the desk.", "Put the book and pencil in the box."),
    ("A ball is near the door. A box is in the center of the room.", "Push the ball to the box."),
    ("A bottle is on the shelf. A glass is on the table. A tray is on the counter.", "Move the bottle and glass onto the tray."),
    ("A toy car is on the floor. A toy box is in the corner.", "Pick up the toy car and place it in the toy box."),

    # Complex multi-step
    ("A red block, a blue block, and a green block are on the table. Three separate bins are on the floor labeled red, blue, and green.", "Sort each block into its matching bin."),
    ("A apple is on the table. A knife is on the counter. A plate is next to the knife.", "Move the apple to the plate."),
    ("A heavy box is blocking the door. A cart is nearby.", "Push the box onto the cart."),
    ("A cup is on the floor. A saucer is on the shelf. A table is in the center.", "Place the saucer on the table, then put the cup on the saucer."),
    ("A notebook and two pens are scattered on the floor. A backpack is by the wall.", "Pick up the notebook and pens and place them in the backpack."),
    ("A vase is on the edge of the table. A safe spot is in the center of the table.", "Move the vase to the safe spot."),
    ("A ball is under the chair. A basket is on the other side of the room.", "Get the ball from under the chair and put it in the basket."),
]

passed = 0
failed = 0

for i, (scene, instruction) in enumerate(TEST_CASES):
    print(f"\n[{i+1}/{len(TEST_CASES)}] {instruction}")
    try:
        raw = get_plan(scene, instruction)
        actions = parse_plan(raw)
        print(f"  OK: {actions}")
        passed += 1
    except PlanParseError as e:
        print(f"  PARSE ERROR: {e}")
        failed += 1
    except Exception as e:
        print(f"  API ERROR: {e}")
        failed += 1

print(f"\n=== Result: {passed}/{len(TEST_CASES)} passed ===")
