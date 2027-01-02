"""The set-up skill's writer refuses a plan row that names a field its type does not have.

A plan row's `fields` and `links` become the element's keys. onlyworlds.com's element write takes,
on an element of a type, the type's own fields and the base fields, a few keys it sets itself (which
it drops), and any name with an extension prefix (`x_`, `atlas_`, `shadow_`) but `x_served_trimmed`;
it refuses every other name with a 422 that names it. In a world kept as a folder nothing ever says
so: the text sits under a key no tool reads, and a server's key such as `created_by` is read by the
message profile as if the server had set it. So the writer refuses, at its check, before it writes
anything, a name the type lacks and every key the server sets itself but `hidden` (which a create
reads), in one sentence per name with the name quoted, every such row in one run.

- test_the_table_is_the_schemas: skills/onlyworlds-setup/scripts/type_fields.py is the text
  testing/gen_type_fields.py makes from schema-dist's schema.json (OW_SCHEMA_JSON names another copy
  of the file; else the schema-dist checkout beside this repository's main checkout, which must not
  sit behind its fetched origin/main).
- test_a_field_borrowed_from_another_type_is_refused: a Construct row with `story` (a Narrative's
  field) is refused by the check and by a run, naming the row, `fields`, the name and Narrative,
  and saying only to put the text in a field a Construct has (never to change the row's type).
- test_a_name_no_type_has_is_refused_under_links: a Character row's links naming a field no type has.
- test_the_names_that_pass: one row of each kind that passes (the type's own fields, the base fields,
  `hidden`, the three prefixes, a Pin's two keys for its link, Character's upper-case STR) beside one
  row the writer refuses: only that row is refused.
- test_every_such_row_is_said_in_one_run: two rows, each with a name its type lacks, both refused.
- test_the_names_refused_by_name: `x_served_trimmed` (an extension name the platform refuses), a
  Pin's `element` (carried as two keys), a Marker's `element` (told that a Pin has one), a name that
  ends in a space (quoted, so the space shows), and the charter's links on a Law.
- test_the_servers_keys_are_refused: each key onlyworlds.com sets itself, `world` among them, under
  fields or links, is refused with the server's sentence; `hidden` passes.
- test_the_writers_own_keys_keep_their_sentence: a row's fields.id, fields.x_seat, fields.type and
  the charter's links.type are refused as before, with the writer's own sentence and no second.
- test_every_packs_plan_passes: every pack's seeded plan (setup-493/plans/, the plans the set-up
  tests write) passes the check.

OW_WRITE_WORLD points at another copy of write_world.py (an older one, to show this test is red on
it); simple_fold.py and type_fields.py must sit beside it.

Runs under pytest, or alone:
    python testing/test_plan_fields.py

Python 3, stdlib only.
"""
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
WRITE_WORLD = Path(os.environ.get("OW_WRITE_WORLD")
                   or ROOT / "skills" / "onlyworlds-setup" / "scripts" / "write_world.py")
PLANS = HERE / "setup-493"
BASE_PLAN = PLANS / "plans" / "workshop.json"


def run(plan, check=False):
    """(exit code, what it printed, whether it wrote anything) for a plan, written or checked."""
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        plan = dict(plan, copies="none", agents_md=False)
        plan_path = tmp / "plan.json"
        plan_path.write_text(json.dumps(plan, indent=1), encoding="utf-8")
        r = subprocess.run([sys.executable, str(WRITE_WORLD), str(plan_path), str(tmp / "world")]
                           + (["--check"] if check else []), capture_output=True, text=True, encoding="utf-8")
        wrote = (tmp / "world").exists() and any((tmp / "world").iterdir())
    return r.returncode, r.stdout + r.stderr, wrote


def with_rows(*rows, charter_links=None):
    plan = json.loads(BASE_PLAN.read_text(encoding="utf-8"))
    plan["elements"] = plan["elements"] + list(rows)
    if charter_links:
        plan["charter"].setdefault("links", {}).update(charter_links)
    return plan


def refusals(out):
    return [ln for ln in out.splitlines() if ln.startswith("REFUSED")]


def assert_refused(plan, lines):
    """The check and a run each refuse the plan with exactly these REFUSED lines, and write nothing."""
    for check in (True, False):
        code, out, wrote = run(plan, check)
        mode = "the check" if check else "a run"
        assert code == 1 and not wrote, f"{mode}: exit {code}, wrote {wrote}: {out.strip()[-600:]}"
        assert refusals(out) == lines, f"{mode} printed:\n{out}"
        assert f"nothing written; {len(lines)} problem(s)" in out.splitlines(), f"{mode} printed:\n{out}"


def test_the_table_is_the_schemas():
    sys.path.insert(0, str(HERE))
    import gen_type_fields
    src = gen_type_fields.source_path(ROOT)
    assert src.exists(), f"no schema.json at {src}: clone schema-dist beside the toolkit, or set OW_SCHEMA_JSON"
    if not os.environ.get("OW_SCHEMA_JSON"):
        behind = subprocess.run(["git", "-C", str(src.parent), "rev-list", "--count", "HEAD..origin/main"],
                                check=False, capture_output=True, text=True).stdout.strip()
        assert behind in ("", "0"), f"schema-dist is {behind} commits behind its fetched origin/main: git -C {src.parent} pull"
    text = gen_type_fields.text_of(json.loads(src.read_text(encoding="utf-8"))).encode("utf-8")
    copy = ROOT / gen_type_fields.COPY
    print(f"type fields: {gen_type_fields.COPY} against {src}")
    assert copy.exists(), f"no {gen_type_fields.COPY}: run python testing/gen_type_fields.py"
    assert copy.read_bytes().replace(b"\r\n", b"\n") == text, "run python testing/gen_type_fields.py"


def test_a_field_borrowed_from_another_type_is_refused():
    plan = with_rows({"key": "how-to", "type": "construct",
                      "fields": {"name": "How this works", "story": "The text a Narrative would carry."}})
    assert_refused(plan, [
        "REFUSED plan element 'how-to', fields: a Construct has no field 'story' (Narrative has one); "
        "put what it holds in a field a Construct has"])


def test_a_name_no_type_has_is_refused_under_links():
    plan = with_rows({"key": "lena", "type": "character", "fields": {"name": "Lena"},
                      "links": {"mentor": "host"}})
    assert_refused(plan, [
        "REFUSED plan element 'lena', links: a Character has no field 'mentor', and no type has one; "
        "put what it holds in a field a Character has, or in a key of the world's own, a name that "
        "starts with x_"])


def test_the_names_that_pass():
    taken = [
        {"key": "ok-own", "type": "construct", "fields": {"name": "Own", "rationale": "Why.", "start_date": 3},
         "links": {"founder": "host", "characters": ["host"]}},
        {"key": "ok-base", "type": "object", "fields": {"name": "Base", "description": "d", "supertype": "S",
                                                         "subtype": "s", "image_url": ""}},
        {"key": "ok-hidden", "type": "event", "fields": {"name": "Hidden", "hidden": False}},
        {"key": "ok-prefix", "type": "zone", "fields": {"name": "Prefix", "x_mine": 1, "atlas_view": {},
                                                         "shadow_note": "n"}, "links": {"x_near": "host"}},
        {"key": "ok-pin", "type": "pin", "fields": {"name": "Pin", "element_type": "character", "x": 1},
         "links": {"element_id": "host"}},
        {"key": "ok-stats", "type": "character", "fields": {"name": "Stats", "STR": 10, "hit_points": 4}},
    ]
    bad = {"key": "bad", "type": "object", "fields": {"name": "Bad", "colour": "red"}}
    assert_refused(with_rows(*taken, bad), [
        "REFUSED plan element 'bad', fields: an Object has no field 'colour', and no type has one; "
        "put what it holds in a field an Object has, or in a key of the world's own, a name that "
        "starts with x_"])
    code, out, _ = run(with_rows(*taken), check=True)
    assert code == 0, out


def test_every_such_row_is_said_in_one_run():
    plan = with_rows({"key": "one", "type": "location", "fields": {"name": "One", "height": 3}},
                     {"key": "two", "type": "species", "fields": {"name": "Two"}, "links": {"members": ["host"]}})
    assert_refused(plan, [
        "REFUSED plan element 'one', fields: a Location has no field 'height' (Character, Creature "
        "and Map have one); put what it holds in a field a Location has",
        "REFUSED plan element 'two', links: a Species has no field 'members', and no type has one; "
        "put what it holds in a field a Species has, or in a key of the world's own, a name that "
        "starts with x_"])


def test_the_names_refused_by_name():
    plan = with_rows({"key": "msg", "type": "narrative", "fields": {"name": "Msg", "x_served_trimmed": []}},
                     {"key": "spot", "type": "pin", "fields": {"name": "Spot"}, "links": {"element": "host"}},
                     {"key": "mark", "type": "marker", "fields": {"name": "Mark"}, "links": {"element": "host"}},
                     {"key": "note", "type": "narrative", "fields": {"name": "Note", "story ": "Text."}},
                     charter_links={"story": "host"})
    assert_refused(plan, [
        "REFUSED plan element 'msg', fields: onlyworlds.com adds 'x_served_trimmed' itself to what it "
        "serves and refuses it in a write; leave it out",
        "REFUSED plan element 'spot', links: a Pin keeps its 'element' as two fields, element_type "
        "(the element's type, lowercase) and element_id (the element); write those in its place",
        "REFUSED plan element 'mark', links: a Marker has no field 'element' (Pin has one, as the two "
        "fields element_type and element_id); put what it holds in a field a Marker has",
        "REFUSED plan element 'note', fields: a Narrative has no field 'story ', and no type has one; "
        "put what it holds in a field a Narrative has, or in a key of the world's own, a name that "
        "starts with x_",
        "REFUSED charter, links: the Charter is a Law, and a Law has no field 'story' (Narrative has "
        "one); leave it out"])


SERVER_SET = ("created_at", "updated_at", "change_seq", "world", "created_by", "changed_by", "changed_via",
              "changed_client", "doors", "came_in", "known_of")


def test_the_servers_keys_are_refused():
    fields = {"name": "Copied", **{k: None for k in SERVER_SET[:7]}}
    links = {k: "host" for k in SERVER_SET[7:]}
    plan = with_rows({"key": "copied", "type": "object", "fields": fields, "links": links})
    assert_refused(plan, [
        f"REFUSED plan element 'copied', {'fields' if k in fields else 'links'}: onlyworlds.com sets "
        f"'{k}' itself, never a plan; leave it out" for k in SERVER_SET])
    code, out, _ = run(with_rows({"key": "kept", "type": "object", "fields": {"name": "Kept", "hidden": True}}),
                       check=True)
    assert code == 0, out


def test_the_writers_own_keys_keep_their_sentence():
    plan = with_rows({"key": "odd", "type": "object",
                      "fields": {"name": "Odd", "id": "x", "x_seat": {"role": "guest"}, "type": "location"}},
                     charter_links={"type": "host"})
    assert_refused(plan, [
        "REFUSED plan element 'odd', fields.id: a plan does not set id here; leave it out (a field that "
        "names another element's id takes {{id:<its key>}})",
        "REFUSED plan element 'odd', fields.x_seat: a plan does not set x_seat here; leave it out (a seat "
        "is given on a Character row as \"seat\": {\"role\": ...})",
        "REFUSED plan element 'odd', fields.type: a plan does not set type here; leave it out (a row's type "
        "is its own \"type\")",
        "REFUSED charter, links.type: a plan does not set type here; leave it out"])


def test_every_packs_plan_passes():
    plans = sorted((PLANS / "plans").glob("*.json"))
    wrong = []
    for p in plans:
        code, out, _ = run(json.loads(p.read_text(encoding="utf-8")), check=True)
        if code != 0 or "has no field" in out:
            wrong.append(f"{p.name}: exit {code}: {chr(10).join(refusals(out)) or out.strip()[-300:]}")
    print(f"{len(plans) - len(wrong)} of {len(plans)} seeded plans pass the check")
    assert len(plans) >= 5, f"{len(plans)} seeded plans"
    assert not wrong, "\n".join(wrong)


if __name__ == "__main__":
    import pytest
    sys.exit(pytest.main([__file__, "-q", "-p", "no:cacheprovider"]))
