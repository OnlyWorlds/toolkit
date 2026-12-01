"""The set-up skill's writer puts only ids it made into file names, and parts a tail collision by the spec.

The folder format's writer rules (folder spec 3.2, 0.3.26) bound the ids a writer is handed: the
tail's unit and its dash rule, the ids it never puts in a file name, and the names that are one once
case-folded. write_world.py is handed none: every element id in a file name is one its uuid7()
made, so those rules cannot fire, and the folder may say 0.3.26. The one rule its own ids can meet
is the collision rule, by chance: two elements of one type with one name whose ids share their last
eight characters.

- test_every_id_in_a_file_name_is_one_the_writer_made: the workshop pack's plan, written. Every
  element file's id is in uuid7's shape, ^[0-9a-f]{8}-[0-9a-f]{4}-7[0-9a-f]{3}-[89ab][0-9a-f]{3}-
  [0-9a-f]{12}$, and stands nowhere in the plan; its file name is <name part>--<the id's last
  eight>.json, <id>.json, or the pack's own (charter.json, <slug>-skill.json, which hold no id).
  Why the shape keeps the rules from firing: lower-case hex and dashes only, so no upper case (no
  pair the fold joins that is not already one name), no / or \\, no ., never empty, no reserved or
  control character, and no Windows device name (each holds a letter past f); 36 characters whose
  last twelve are hex, so the last eight hold no dash and are eight code points by any count.
  When this test fails, an id the writer did not make has reached a file name. Then the writer
  rules of folder spec 3.2 for handed ids must be built before the folder's 0.3.26 stamp stands.
- test_a_tail_collision_is_named_by_the_spec: uuid7 replaced by a maker whose ids all end in the
  same eight characters, each made smaller than the one before; two Objects named Twin. The spec
  (3.2, the writer collision rule): fall back to the full id, "with an id-ascending tie-break,
  compared by code point", the full id taking the tail's place after the name (Atlas's
  elementFilenameFullId). So the later row, whose id is smaller, keeps twin--<tail>.json, and the
  first row is written twin--<its full id>.json.
- test_a_key_given_twice_is_refused: two Object rows with one key would be written under one id,
  two files for one element; the run is refused, names the key, and writes nothing.
- test_an_id_in_a_rows_fields_is_refused: a row's fields holding id would write an id in the file
  that its name and every link to it do not carry; the run is refused, names the row, and writes
  nothing.

OW_WRITE_WORLD points at another copy of write_world.py (an older one, to show this test is red on
it); simple_fold.py must sit beside it.

Runs under pytest, or alone:
    python testing/test_writer_ids.py

Python 3, stdlib only.
"""
import json
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
WRITE_WORLD = Path(os.environ.get("OW_WRITE_WORLD")
                   or ROOT / "skills" / "onlyworlds-setup" / "scripts" / "write_world.py")
PLAN = HERE / "setup-493" / "plans" / "workshop.json"
UUID7 = re.compile(r"^[0-9a-f]{8}-[0-9a-f]{4}-7[0-9a-f]{3}-[89ab][0-9a-f]{3}-[0-9a-f]{12}$")
# The writer run with its id maker replaced: ids that share their last eight, each smaller than the last.
FORCED = """
import importlib.util, sys
path = sys.argv[1]
sys.path.insert(0, str(__import__("pathlib").Path(path).parent))
spec = importlib.util.spec_from_file_location("write_world", path)
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)
made = iter(range(0xffff, 0, -1))
mod.uuid7 = lambda: f"0695db83-0000-7000-8000-{next(made):04x}0000ab0e"
sys.exit(mod.main(sys.argv[2:]))
"""


def write(tmp, plan, prefix=None, code=0):
    """(world folder, plan text, what the run printed) for a plan written into the empty folder tmp;
    the run's exit is `code`."""
    tmp = Path(tmp)
    plan = dict(plan, copies="none", agents_md=False)
    plan_path = tmp / "plan.json"
    plan_path.write_text(json.dumps(plan, indent=1), encoding="utf-8")
    run = (prefix or []) + [str(WRITE_WORLD), str(plan_path), str(tmp / "world")]
    r = subprocess.run([sys.executable] + run, capture_output=True, text=True, encoding="utf-8")
    assert r.returncode == code, r.stdout + r.stderr
    return tmp / "world", plan_path.read_text(encoding="utf-8"), r.stdout + r.stderr


def element_files(world):
    for p in sorted((world / "elements").glob("*/*.json")):
        yield p, json.loads(p.read_text(encoding="utf-8"))


def test_every_id_in_a_file_name_is_one_the_writer_made():
    with tempfile.TemporaryDirectory() as tmp:
        world, plan_text, _ = write(tmp, json.loads(PLAN.read_text(encoding="utf-8")))
        files = list(element_files(world))
    wrong, seen = [], 0
    for p, body in files:
        i, stem = body["id"], p.stem
        seen += 1
        if not UUID7.match(i) or i in plan_text:
            wrong.append(f"{p.name}: id {i!r} is not one the writer made")
        elif not (stem == i or stem.endswith("--" + i[-8:]) or stem == "charter" or stem.endswith("-skill")):
            wrong.append(f"{p.name}: its name holds no part of its id {i!r} the writer made")
        elif (stem == "charter" or stem.endswith("-skill")) and re.search(r"[0-9a-f]{8}", stem) and i not in stem:
            wrong.append(f"{p.name}: a pack's own file name holds an id that is not its own")
    print(f"{seen - len(wrong)} of {seen} element files name only ids the writer made")
    assert seen >= 8, f"the workshop world holds {seen} element files"
    assert not wrong, "\n".join(wrong)


def test_a_tail_collision_is_named_by_the_spec():
    plan = json.loads(PLAN.read_text(encoding="utf-8"))
    plan["elements"] = plan["elements"] + [
        {"key": "twin-a", "type": "object", "fields": {"name": "Twin", "description": "Made first."}},
        {"key": "twin-b", "type": "object", "fields": {"name": "Twin", "description": "Made second."}}]
    with tempfile.TemporaryDirectory() as tmp:
        world, _, _ = write(tmp, plan, ["-c", FORCED])
        twins = {body["description"]: (p.name, body["id"]) for p, body in element_files(world)
                 if body.get("name") == "Twin"}
    (a_name, a_id), (b_name, b_id) = twins["Made first."], twins["Made second."]
    assert b_id < a_id and a_id[-8:] == b_id[-8:], (a_id, b_id)
    assert b_name == f"twin--{b_id[-8:]}.json", b_name
    assert a_name == f"twin--{a_id}.json", a_name



def refused(plan):
    """What a plain run printed for a plan it refuses; it wrote nothing."""
    with tempfile.TemporaryDirectory() as tmp:
        world, _, out = write(tmp, plan, code=1)
        assert not world.exists() or not any(world.iterdir()), "a refused plan wrote files"
    return out


def test_a_key_given_twice_is_refused():
    plan = json.loads(PLAN.read_text(encoding="utf-8"))
    plan["elements"] = plan["elements"] + [
        {"key": "twin", "type": "object", "fields": {"name": "Twin A"}},
        {"key": "twin", "type": "object", "fields": {"name": "Twin B"}}]
    out = refused(plan)
    assert ("REFUSED plan element 'twin': the key is given to 2 rows (object, object), which could not each "
            "have an id of their own; give each row its own key") in out, out


def test_an_id_in_a_rows_fields_is_refused():
    plan = json.loads(PLAN.read_text(encoding="utf-8"))
    plan["elements"] = plan["elements"] + [
        {"key": "odd", "type": "object", "fields": {"id": "../x", "name": "Odd"}}]
    out = refused(plan)
    assert ("REFUSED plan element 'odd', fields: an id is not taken from a plan, since the writer makes every "
            "element's id; leave id out of the row's fields") in out, out


if __name__ == "__main__":
    import pytest
    sys.exit(pytest.main([__file__, "-q", "-p", "no:cacheprovider"]))
