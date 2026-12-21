"""A write made through these skills says `toolkit`; a tool a person builds says its own name.

onlyworlds.com reads who wrote from the header X-OW-Client. A session copies its headers from a
skill's page, so the pages are held here by their text:

- test_the_header_lines_name_the_toolkit: each `W=(...)` line, the headers a session copies for its
  writes, carries X-OW-Client: toolkit beside the PIN, in the develop skill and in the read skill.
- test_every_write_example_takes_the_header_line: a curl example that writes to /api/v2 takes its
  headers from that line and spells none of the credentials itself.
- test_carry_names_its_push: the carry skill's push goes through a Client named toolkit, and its one
  raw POST names the header.
- test_a_built_tool_is_never_told_to_say_toolkit: the page on building a tool gives no line that
  passes `toolkit` as the client's name, and its SDK example passes a name that is a valid one.
- test_the_packs_name_no_client: a pack's world skill is an AI seat's own page, and its writes are
  already recorded as a seat's; it sends no client name.

talk_answerer.py's header is held by test_talk_answerer.py.

Runs under pytest, or alone:
    python testing/test_client_name.py

Python 3, stdlib only.
"""
import re
import sys
from pathlib import Path

sys.dont_write_bytecode = True
SKILLS = Path(__file__).resolve().parent.parent / "skills"
HEADER = "X-OW-Client: toolkit"
W_LINE = re.compile(r"^W=\((.*?)\)", re.M)
WRITES = re.compile(r"curl [^\n]*-X (?:POST|PUT|PATCH|DELETE)[^\n]*")
RULE = re.compile(r"[a-z0-9-]{1,32}")                         # the platform's value rule


def page(rel):
    return (SKILLS / rel).read_text(encoding="utf-8")


def test_the_header_lines_name_the_toolkit():
    found = {p.relative_to(SKILLS).as_posix(): W_LINE.findall(p.read_text(encoding="utf-8"))
             for p in SKILLS.rglob("*.md")}
    found = {rel: lines for rel, lines in found.items() if lines}
    assert sorted(found) == ["onlyworlds-develop/SKILL.md", "onlyworlds-read/SKILL.md"], found
    for rel, lines in found.items():
        assert len(lines) == 1, (rel, lines)
        assert f'-H "{HEADER}"' in lines[0], (rel, lines[0])
        assert '"X-OW-Agent: 1"' in lines[0], (rel, lines[0])


def test_every_write_example_takes_the_header_line():
    seen = 0
    for rel in ("onlyworlds-develop/SKILL.md", "onlyworlds-develop/references/writing.md",
                "onlyworlds-read/SKILL.md"):
        text = page(rel).replace("\\\n", " ")                 # a command over several lines is one
        for line in WRITES.findall(text):
            seen += 1
            assert '"${W[@]}"' in line, (rel, line)
            assert "API-Key" not in line and "X-OW-" not in line, (rel, line)
    assert seen == 7, f"{seen} write examples found: a new one is counted here once it takes the line"


def test_carry_names_its_push():
    text = page("onlyworlds-carry/SKILL.md")
    assert 'push(baseline, folder, client=Client(key, pin, client="toolkit"), log_path=...)' in text
    handover = next(ln for ln in text.splitlines() if "worlds/handover" in ln)
    assert HEADER in handover, handover


def test_a_built_tool_is_never_told_to_say_toolkit():
    for rel in ("references/building.md", "references/agents.md", "knowledge/scaffold.md",
                "knowledge/deployment.md"):
        text = page("onlyworlds-develop/" + rel)
        assert not re.search(r"""(?:client\s*[:=]\s*['"]|X-OW-Client:\s*)toolkit""", text), rel
    names = re.findall(r"^\s*client: '([^']*)'", page("onlyworlds-develop/references/building.md"), re.M)
    assert len(names) == 1 and RULE.fullmatch(names[0]), names


def test_the_packs_name_no_client():
    packs = sorted((SKILLS / "onlyworlds-setup" / "packs").rglob("*.md"))
    assert packs
    assert [p.name for p in packs if "X-OW-Client" in p.read_text(encoding="utf-8")] == []


if __name__ == "__main__":
    for name, fn in list(globals().items()):
        if name.startswith("test_") and callable(fn):
            fn()
            print("ok", name)
