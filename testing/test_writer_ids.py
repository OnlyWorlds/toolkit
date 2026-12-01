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
  same eight characters, made counting down, counting up, or neither (2, 0, 1); two or three
  Objects named Twin. The spec (3.2, the writer collision rule): fall back to the full id, "with an
  id-ascending tie-break, compared by code point", the full id taking the tail's place after the
  name (Atlas's elementFilenameFullId). So the Twin with the smallest id keeps twin--<tail>.json, whichever row
  it is, and each other Twin is written twin--<its full id>.json. In each case every id the maker
  made but the world's is in exactly one element file, so no Twin is written over another.
- test_a_key_given_twice_is_refused: two Object rows with one key would be written under one id,
  two files for one element; the run is refused, names the key, and writes nothing.
- test_a_key_the_writer_sets_is_refused: a plan sets no key the writer sets itself on that element.
  A row's fields.id or links.id would put an id in the file that its name and every link to it do
  not carry; links.x_charter_of would mark an element that is no reading aid; fields.type would
  make the body declare another type than its folder; the charter's links.id or links.name would
  overwrite what the writer gave the Charter. Each run is refused, names the row (or the charter)
  and the key, and writes nothing.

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
# The writer run with its id maker replaced: ids that share their last eight, the n-th made from the
# n-th number of NUMBERS (comma-separated); every id made is written to LOG.
#     python -c FORCED WRITE_WORLD NUMBERS LOG PLAN OUT
FORCED = """
import importlib.util, pathlib, sys
path, numbers, log = sys.argv[1], sys.argv[2].split(","), pathlib.Path(sys.argv[3])
sys.path.insert(0, str(pathlib.Path(path).parent))
spec = importlib.util.spec_from_file_location("write_world", path)
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)
made, given = iter(int(n) for n in numbers), []
def uuid7():
    given.append(f"0695db83-0000-7000-8000-{next(made):04x}0000ab0e")
    log.write_text(" ".join(given), encoding="utf-8")
    return given[-1]
mod.uuid7 = uuid7
sys.exit(mod.main(sys.argv[4:]))
"""


def write(tmp, plan, prefix=None, code=0):
    """(world folder, plan text, what the run printed) for a plan written into the empty folder tmp;
    the run's exit is `code` (None: any). `prefix` stands in for the writer's path (python -c FORCED ...)."""
    tmp = Path(tmp)
    plan = dict(plan, copies="none", agents_md=False)
    plan_path = tmp / "plan.json"
    plan_path.write_text(json.dumps(plan, indent=1), encoding="utf-8")
    run = (prefix or [str(WRITE_WORLD)]) + [str(plan_path), str(tmp / "world")]
    r = subprocess.run([sys.executable] + run, capture_output=True, text=True, encoding="utf-8")
    assert code is None or r.returncode == code, r.stdout + r.stderr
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
    base = json.loads(PLAN.read_text(encoding="utf-8"))
    wrong = []
    rows_before = len(base["elements"])
    # The Twins' ids by the order they are made in: down, up, and neither (made 2, 0, 1: the smallest
    # is neither the first nor the last made). The plan's other rows count up before them, the world's,
    # the Charter's and the skills' after them.
    for case, order in (("two, counting down", (1, 0)), ("two, counting up", (0, 1)),
                        ("three, counting down", (2, 1, 0)), ("three, counting up", (0, 1, 2)),
                        ("three, made 2, 0, 1", (2, 0, 1))):
        rows = len(order)
        numbers = ([0x8000 + n for n in range(rows_before)] + [0x9000 + n for n in order]
                   + [0xa000 + n for n in range(20)])
        plan = dict(base, elements=base["elements"] + [
            {"key": f"twin-{n}", "type": "object", "fields": {"name": "Twin", "description": f"Row {n}."}}
            for n in range(rows)])
        with tempfile.TemporaryDirectory() as tmp:
            log = Path(tmp) / "made.txt"
            world, _, _ = write(tmp, plan, ["-c", FORCED, str(WRITE_WORLD), ",".join(map(str, numbers)), str(log)])
            files = [(p.name, body["id"], body.get("name")) for p, body in element_files(world)]
            made = log.read_text(encoding="utf-8").split()
            world_id = json.loads((world / "world.json").read_text(encoding="utf-8"))["id"]
        if sorted(i for _, i, _ in files) != sorted(i for i in made if i != world_id):
            wrong.append(f"{case}: {len(files)} element files for {len(made) - 1} ids made but the world's; "
                         f"each id made belongs in exactly one file")
        twins = sorted((i, name) for name, i, n in files if n == "Twin")
        want = [(i, f"twin--{i[-8:]}.json" if k == 0 else f"twin--{i}.json") for k, (i, _) in enumerate(twins)]
        if len(twins) != rows or twins != want:
            wrong.append(f"{case}: {len(twins)} of {rows} Twins written, as {[n for _, n in twins]}; for those "
                         f"ids the spec gives {[n for _, n in want]}")
    assert not wrong, "\n".join(wrong)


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


def test_a_key_the_writer_sets_is_refused():
    base = json.loads(PLAN.read_text(encoding="utf-8"))
    odd = {"key": "odd", "type": "object", "fields": {"name": "Odd"}}
    # (case, where the plan sets it, the key, its value, the refusal's ending after "<where>.<key>: ").
    sets = "the writer sets {k} itself, so a plan's {k} is not written; leave {k} out"
    cases = (("a row's fields.id", "fields", "id", "../x", sets.format(k="id")
              + " (a field that names another element's id takes {{id:<its key>}})"),
             ("a row's links.id", "links", "id", "host", sets.format(k="id")
              + " (a field that names another element's id takes {{id:<its key>}})"),
             ("a row's links.x_charter_of", "links", "x_charter_of", "host", sets.format(k="x_charter_of")),
             ("a row's fields.type", "fields", "type", "location",
              "an element's file holds no type, since its type is its row's own \"type\" ('object'); leave type out"),
             ("a row's fields.x_seat", "fields", "x_seat", {"role": "guest"},
              "a plan's x_seat is not written, since the writer writes it from a Character row's \"seat\"; give "
              "that row \"seat\": {\"role\": ...} and leave x_seat out"),
             ("the charter's links.id", "charter", "id", "host", sets.format(k="id")
              + " (a field that names another element's id takes {{id:<its key>}})"),
             ("the charter's links.name", "charter", "name", "host", sets.format(k="name")))
    wrong = []
    for case, part, key, value, ending in cases:
        plan = json.loads(json.dumps(base))
        if part == "charter":
            plan["charter"].setdefault("links", {})[key] = value
            where = "charter, links"
        else:
            row = json.loads(json.dumps(odd))
            row.setdefault(part, {})[key] = value
            plan["elements"].append(row)
            where = f"plan element 'odd', {part}"
        line = f"REFUSED {where}.{key}: {ending}"
        with tempfile.TemporaryDirectory() as tmp:
            world, _, out = write(tmp, plan, code=None)
            wrote = world.exists() and any(world.iterdir())
        if line not in out or wrote:
            wrong.append(f"{case}: {'files were written; ' if wrote else ''}the run printed {out.strip()[-300:]!r}")
    assert not wrong, "\n".join(wrong)


if __name__ == "__main__":
    import pytest
    sys.exit(pytest.main([__file__, "-q", "-p", "no:cacheprovider"]))
