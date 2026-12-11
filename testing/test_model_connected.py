"""The model skill's connected road sends a session to no outside page and no skill it cannot load.

A session that has OnlyWorlds' MCP server's tools and no shell and no folder reads the section
`## Connected, with no files` of skills/onlyworlds-model/SKILL.md, and the rest of the page as read
through it (the section says so). What it reads, then: the section, every line of SKILL.md outside
it, and the `knowledge/` pages the section names, but the schema page it says not to load.

- test_section_holds_no_address: the section itself holds no web address (a scheme, `www.`, or a
  host with a path such as `github.com/...`). A file's name (`schema.json`) is not an address.
- test_every_outside_page_is_ruled: every outside page the rest points at (a web address, a
  `schema.json`, a schema-dist path such as `profiles/lens.md` or `example/hyperion/`) is one RULED
  knows, and the section carries the name RULED gives it. An address RULED does not know fails:
  a new outside page on the page needs its ruling in the section first.
- test_every_skill_named_is_ruled: every other skill of this toolkit the rest names
  (`../onlyworlds-<s>/...`, "the <s> skill", "the **<s>** skill") is named in the section.
- test_the_road_is_taken_by_what_it_has: the section's first paragraph does not make the road
  depend on a lack of fetch: "fetch" comes there only as "whether or not it can fetch".
- test_load_bearing_clauses: each clause in PINNED stands in the section word for word, so a
  rewording of what the section says of a name (not only whether it names it) turns this red, and
  whoever rewords one changes PINNED in the same commit, on purpose.

Not seen: a sentence added beside a pinned clause that undoes it ("Fetch `schema.json` first."
after the rule); a skill named in other words ("ask council"); an address split across a line or
written in prose without a slash ("the schema-dist repository"); and the knowledge pages the
section does not name (principles, modeling-patterns, common-errors, world-folder), which the
section's own rule covers in words but this test does not read.

Runs under pytest, or alone:
    python testing/test_model_connected.py

Python 3, stdlib only.
"""
import re
import sys
from pathlib import Path

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parent.parent
SKILLS = ROOT / "skills"
MODEL = SKILLS / "onlyworlds-model"
HEAD = "## Connected, with no files"
NOT_LOADED = "Do not load `knowledge/schema-reference.md`"

# An outside page as the rest of the page writes it, and the name the section must carry for it.
# Checked in order; the first pattern a found address matches is its ruling.
RULED = (
    (re.compile(r"openapi", re.I), "OpenAPI"),
    (re.compile(r"profiles/spine\.md"), "spine profile"),
    (re.compile(r"example/hyperion"), "Hyperion"),
    (re.compile(r"profiles/"), "profiles"),
    (re.compile(r"schema\.json"), "`schema.json`"),
    (re.compile(r"schema-dist"), "schema-dist"),
)
# What counts as an outside address in the rest of the page.
ADDRESS = re.compile(
    r"https?://[^\s`)]+"                                   # a scheme
    r"|\b(?:www\.)?[a-z0-9-]+(?:\.[a-z0-9-]+)*\.(?:com|org|io|net|dev)/[^\s`),;]*"  # host + path
    r"|\bschema\.json\b"                                   # schema-dist's file, no copy in the skill
    r"|\b(?:profiles|example)/[a-z0-9_-]+(?:\.md|/)?"      # schema-dist's folders
)
# The clauses the road stands on, word for word: what the section says of each name and tool.
PINNED = (
    "whether or not it can fetch a web page",
    "With a shell and files, skip this section.",
    "To model anything, call `get_me` first. Its `front_door`",
    "where they say how this world models a thing, they win.",
    "pass its `id` from the refusal's list as `world` to `get_me` and every world tool after",
    "and the question is about one of the person's worlds, take the one the person named, "
    "else ask which of those it lists, never one you pick",
    "Modelling with no world read goes on, and its answer says the world's own rules were not read.",
    "A question about the types themselves (a close pair, a type's fields) needs no world.",
    "read `get_element_schema` for the types in question instead: a link is held by the type "
    "whose schema lists it, and a field it does not list is no field",
    "Before the answer gives a field or a link of a type, call `get_element_schema(type)` for that type",
    "(the type as its lowercase slug: `character`)",
    "A field's meaning comes from the two pages below or is not given.",
    "The schema needs no world.",
    "**Two pages at most**",
    "the Quick Reference above carries the answer",
    "the one section of `knowledge/decision-trees.md` for a close pair",
    "**The world before the proposal**, in a world read:",
    "Do not load `knowledge/schema-reference.md`.",
    "**Creating, after the person's yes**, in a world read, with `get_me`'s `scope` at `write`.",
    "each new element with an `id` you make (a UUID), and `atomic: true` and `create_only: true`",
    "a multi link through `edit_links`, a single link through `update_element`",
    "Where an answer says `proposed`, or a new element carries `x_review_proposed`",
    "is not fetched, even where a line says \"fetch\" and even when you can",
    "no file, folder or script outside this skill is opened",
    "is called unless this server serves you that skill",
    "the worked-world line says none was read",
    "goes to the council skill only where this server serves it",
    "and whether the world was changed",
)
# What may not stand in the section at all.
SECTION_ADDRESS = re.compile(r"://|\bwww\.|\.(?:com|org|io|net|dev)/|github\.com")


def read(path):
    return path.read_text(encoding="utf-8")


def split_page():
    """(section, rest) of the model SKILL.md: the section from its heading to the next `## `."""
    text = read(MODEL / "SKILL.md")
    start = text.find("\n" + HEAD + "\n")
    assert start >= 0, f"the model page has no {HEAD!r}"
    end = text.find("\n## ", start + 1)
    assert end > start, "the section has no next heading after it"
    return text[start:end], text[:start] + text[end:]


def pages_left_open(section):
    """The knowledge pages the section names, but the schema page it says not to load."""
    names = sorted(set(re.findall(r"`knowledge/([a-z0-9-]+\.md)`", section)))
    if NOT_LOADED in section:
        names = [n for n in names if n != "schema-reference.md"]
    assert names, "the section names no knowledge page: the list it leaves open is empty"
    for n in names:
        assert (MODEL / "knowledge" / n).is_file(), f"the section names knowledge/{n}, not in the skill"
    return names


def in_force():
    """[(where, text)]: what a connected session reads beside the section."""
    section, rest = split_page()
    texts = [("SKILL.md, outside the section", rest)]
    for n in pages_left_open(section):
        texts.append((f"knowledge/{n}", read(MODEL / "knowledge" / n)))
    return section, texts


def other_skills():
    names = sorted(p.parent.name.removeprefix("onlyworlds-")
                   for p in SKILLS.glob("onlyworlds-*/SKILL.md"))
    assert len(names) > 1 and "model" in names, f"skills read wrongly: {names}"
    return [n for n in names if n != "model"]


def test_section_holds_no_address():
    section, _ = split_page()
    found = [m.group(0) for m in SECTION_ADDRESS.finditer(section)]
    assert not found, f"the section holds a web address: {found}"
    print(f"section: {len(section)} characters, 0 addresses")


def test_every_outside_page_is_ruled():
    section, texts = in_force()
    checked, problems = 0, []
    for where, text in texts:
        for m in ADDRESS.finditer(text):
            checked += 1
            token = m.group(0)
            name = next((n for pattern, n in RULED if pattern.search(token)), None)
            if name is None:
                problems.append(f"{where}: {token!r} is an address the section does not rule on")
            elif name not in section:
                problems.append(f"{where}: {token!r} needs {name!r} named in the section")
    assert checked, "no outside address found at all: the scan is broken or the page changed"
    print(f"outside addresses: {checked} checked in {len(texts)} texts")
    assert not problems, "\n".join(problems)


def test_every_skill_named_is_ruled():
    section, texts = in_force()
    skills = other_skills()
    alt = "|".join(skills)
    named = re.compile(rf"onlyworlds-({alt})\b|\b({alt})\*{{0,2}}(?:'s)?\s+skill\b")
    found, problems = set(), []
    for where, text in texts:
        for m in named.finditer(text):
            s = m.group(1) or m.group(2)
            found.add(s)
            if not re.search(rf"\b{s}\b", section):
                problems.append(f"{where}: the {s} skill is named, and the section does not rule on it")
    assert found, "no other skill found at all: the scan is broken or the page changed"
    print(f"skills named: {sorted(found)}")
    assert not problems, "\n".join(problems)


def test_the_road_is_taken_by_what_it_has():
    section, _ = split_page()
    first = section.split("\n\n")[1]
    for m in re.finditer(r"fetch", first):
        before = first[max(0, m.start() - 22):m.start()]
        assert before == "whether or not it can ", (
            f"the road's opening sentence turns on fetching: ...{first[max(0, m.start() - 40):m.end() + 20]}...")


def test_load_bearing_clauses():
    section, _ = split_page()
    flat = " ".join(section.split())
    missing = [c for c in PINNED if c not in flat]
    print(f"pinned clauses: {len(PINNED) - len(missing)} of {len(PINNED)} stand")
    assert not missing, "the section no longer says, word for word:\n" + "\n".join(missing)


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    tests = [v for k, v in sorted(globals().items()) if k.startswith("test_")]
    failed = 0
    for t in tests:
        try:
            t()
            print(f"ok   {t.__name__}")
        except AssertionError as e:
            failed += 1
            print(f"FAIL {t.__name__}: {e}")
    print(f"{len(tests) - failed} passed, {failed} failed")
    sys.exit(1 if failed else 0)
