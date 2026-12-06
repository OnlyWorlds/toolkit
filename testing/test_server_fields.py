"""The set-up skill's writer holds the standard's list of the keys the server adds.

schema-dist's `server_fields.json` (serial 153) lists the keys the server adds to an element it
serves, the marks it sets on one and the extension prefixes; none of the keys or marks is a field
of the world. write_world.py refuses a plan row that names one, keeping its own copy of the names
(SERVER_SET, SERVED_ONLY, PASSES, EXTENSION_PREFIXES, and `type` among WRITERS_KEYS).

The files are read as they stand, so a later serial that adds a key, a mark or a case reds this
test by what it adds, never by a reworded label.

- test_the_writer_holds_every_server_key_and_mark: every server key and every mark the file lists
  is refused by the writer, but `hidden`, which it passes on purpose: onlyworlds.com reads it on a
  create, and a folder keeps it (folder spec 4.8). Its prefixes are the file's.
- test_the_own_fields_cases: the standard's own-fields cases (14 at serial 153,
  `fixtures/folder-reader/own-fields.cases.json`) run through the writer's decider, a key counted
  a field when the writer would take it under a row's fields (`id` counted, the writer minting
  it; `type` not, the server's). Each gives the case's list, but a case with `hidden`, which gives
  it with `hidden` added, the writer's own answer for the reason above (at serial 153: 12 and 2).

OW_SERVER_FIELDS and OW_OWN_FIELDS_CASES point at other copies of the two files; else
schema-dist's beside the toolkit's main checkout (from a worktree too), which must not sit
behind its fetched origin/main. OW_WRITE_WORLD points at another copy of write_world.py;
simple_fold.py and type_fields.py must sit beside it.

Runs under pytest, or alone:
    python testing/test_server_fields.py

Python 3, stdlib only.
"""
import importlib.util
import json
import os
import subprocess
import sys
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
WRITE_WORLD = Path(os.environ.get("OW_WRITE_WORLD")
                   or ROOT / "skills" / "onlyworlds-setup" / "scripts" / "write_world.py")

# Each file's path in schema-dist, and the variable that names another copy.
FILES = {
    "server_fields.json": "OW_SERVER_FIELDS",
    "fixtures/folder-reader/own-fields.cases.json": "OW_OWN_FIELDS_CASES",
}
# The one mark the writer takes from a plan, and why.
PASSED_ON_PURPOSE = {"hidden": "onlyworlds.com reads it on a create, and a folder keeps it"}


def writer():
    sys.path.insert(0, str(WRITE_WORLD.parent))
    try:
        spec = importlib.util.spec_from_file_location("write_world_under_test", WRITE_WORLD)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
    finally:
        sys.path.remove(str(WRITE_WORLD.parent))
    return mod


def dist_file(rel):
    """One of the two files: the path its variable names, else schema-dist's beside the toolkit's
    main checkout. Loud when there is none, and loud when that checkout sits behind its own
    fetched origin/main."""
    var = FILES[rel]
    if os.environ.get(var):
        path = Path(os.environ[var])
        assert path.exists(), f"{var} names a file that is not there: {path}"
        return path
    roots = [ROOT]
    common = subprocess.run(["git", "-C", str(ROOT), "rev-parse", "--path-format=absolute", "--git-common-dir"],
                            check=False, capture_output=True, text=True).stdout.strip()
    if common:
        roots.insert(0, Path(common).parent)
    path = next((p for p in (r.parent / "schema-dist" / rel for r in roots) if p.exists()), None)
    assert path is not None, (f"no schema-dist checkout beside {ROOT.parent}: clone it there, "
                              f"or set {var} to its {rel}")
    repo = path.parents[len(Path(rel).parts) - 1]
    behind = subprocess.run(["git", "-C", str(repo), "rev-list", "--count", "HEAD..origin/main"],
                            check=False, capture_output=True, text=True).stdout.strip()
    assert behind in ("", "0"), f"schema-dist is {behind} commits behind its fetched origin/main: git -C {repo} pull"
    return path


def load(rel):
    return json.loads(dist_file(rel).read_bytes().decode("utf-8"))


def test_the_writer_holds_every_server_key_and_mark():
    ww = writer()
    sf = load("server_fields.json")
    keys = [k["name"] for k in sf["server_fields"]]
    marks = [m["name"] for m in sf["marks"]]
    assert keys and marks, "the file lists no server key or no mark"
    refused = set(ww.SERVER_SET) | set(ww.SERVED_ONLY) | {"type"} & set(ww.WRITERS_KEYS)
    missed = [k for k in keys + marks if k not in refused and k not in PASSED_ON_PURPOSE]
    assert not missed, f"the writer takes these from a plan: {missed}"
    assert tuple(ww.PASSES) == tuple(PASSED_ON_PURPOSE), ww.PASSES
    for k in PASSED_ON_PURPOSE:
        assert k in marks, f"{k} is no longer a mark the file lists"
    assert tuple(ww.EXTENSION_PREFIXES) == tuple(sf["extension_prefixes"]), ww.EXTENSION_PREFIXES
    print(f"{len(keys)} server keys and {len(marks)} marks: every one refused but "
          f"{', '.join(PASSED_ON_PURPOSE)}")


def own_fields(ww, t, body):
    """The keys of `body` the writer would take as fields of a `t` row, in the body's order."""
    out = []
    for k in body:
        if k == "id":
            out.append(k)
        elif not ww.writers_key(k) and ww.field_lacked("case", "fields", t, k) is None:
            out.append(k)
    return out


def test_the_own_fields_cases():
    ww = writer()
    cases = load("fixtures/folder-reader/own-fields.cases.json")["cases"]
    assert cases, "the fixture holds no case"
    same, own_answer, wrong = 0, 0, []
    for c in cases:
        got = own_fields(ww, c["type"], c["body"])
        if got == c["own_fields"]:
            same += 1
            continue
        passed = [k for k in c["body"] if k in PASSED_ON_PURPOSE]
        if passed and got == [k for k in c["body"] if k in c["own_fields"] or k in passed]:
            own_answer += 1
            continue
        wrong.append(f"{c['name']}: gave {got}, the case says {c['own_fields']}")
    print(f"{same} of {len(cases)} cases give the case's list; {own_answer} give it with "
          f"{', '.join(PASSED_ON_PURPOSE)} added, on purpose")
    assert not wrong, "\n".join(wrong)
    with_passed = sum(1 for c in cases if any(k in PASSED_ON_PURPOSE for k in c["body"]))
    assert own_answer == with_passed, (own_answer, with_passed)


if __name__ == "__main__":
    import pytest
    sys.exit(pytest.main([__file__, "-q", "-p", "no:cacheprovider"]))
