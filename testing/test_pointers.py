"""A path written in a skill's page opens the file it names, from where the page is.

A reader meets a skill's page in its folder on disk (the plugin, or a skills folder after
`npx skills add`) or at its raw address on GitHub, with no harness to find files for it. Either
way a path in the page is taken relative to the page's own folder, so a pointer into another
skill's folder is written `../onlyworlds-<skill>/...`.

- test_skill_pointers_resolve: in every Markdown file under `skills/`, outside fenced code, a
  path that ends in `.md` or `.py` (an `#anchor` dropped) and is not a web address resolves from
  the folder of the file that names it, when it is a link's target, when it is written relative
  (`./`, `../`), or when it holds a slash and names a file the skills ship (its last parts are
  the last parts of a file under `skills/`). Not checked: a bare file name (`graph.py`, used as
  a name), a span holding a space or a placeholder (`<`, `{`, `*`), and paths that name files
  the toolkit does not ship (`AGENTS.md`, the standard's `profiles/charter.md`).
- test_methods_page_addresses: every address of this repository's raw files
  (`https://raw.githubusercontent.com/OnlyWorlds/toolkit/main/...`) in METHODS.md and README.md
  names a file in the tree.
- test_methods_page_has_every_skill: METHODS.md gives at least one page of each skill.

Runs under pytest, or alone:
    python testing/test_pointers.py

Python 3, stdlib only.
"""
import re
import sys
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
SKILLS = ROOT / "skills"
RAW = "https://raw.githubusercontent.com/OnlyWorlds/toolkit/main/"

SPAN = re.compile(r"`([^`\n]+)`")
LINK = re.compile(r"\]\(([^)\s]+)\)")
ENDS = re.compile(r"\.(md|py)$")
PLACEHOLDER = re.compile(r"[\s<>{}*]")
FENCE = re.compile(r"^\s*(?:[-*+]\s+|\d+\.\s+)?```")  # a fence may open inside a list item


def _shipped_tails():
    """Every file under skills/ as a posix path relative to skills/."""
    return [p.relative_to(SKILLS).as_posix() for p in SKILLS.rglob("*") if p.is_file()
            and "__pycache__" not in p.parts]


def _ships(path, shipped):
    tail = re.sub(r"^(\./|\.\./)+", "", path)
    return any(s == tail or s.endswith("/" + tail) for s in shipped)


def _pointers(md):
    """(line number, kind, path) for each candidate path outside fenced code."""
    fenced = False
    for i, line in enumerate(md.read_text(encoding="utf-8").splitlines(), 1):
        if FENCE.match(line):
            fenced = not fenced
            continue
        if fenced:
            continue
        for kind, rx in (("link", LINK), ("span", SPAN)):
            for m in rx.finditer(line):
                path = m.group(1).strip().split("#")[0]
                if "://" in path or path.startswith("mailto:") or not ENDS.search(path):
                    continue
                yield i, kind, path
    if fenced:
        yield i, "fence", ""


def unresolved():
    shipped = _shipped_tails()
    found = []
    checked = 0
    for md in sorted(SKILLS.rglob("*.md")):
        for i, kind, path in _pointers(md):
            if kind == "fence":
                found.append(f"{md.relative_to(ROOT).as_posix()}:{i}: a code fence is never closed")
                continue
            if kind == "span":
                if PLACEHOLDER.search(path):
                    continue
                relative = path.startswith(("./", "../"))
                if not relative and not ("/" in path and _ships(path, shipped)):
                    continue
            checked += 1
            if not (md.parent / path).resolve().is_file():
                found.append(f"{md.relative_to(ROOT).as_posix()}:{i}: {kind} {path}")
    return checked, found


def test_skill_pointers_resolve():
    checked, found = unresolved()
    print(f"{checked} pointers checked")
    assert checked > 0, "no pointer found under skills/: the walk read nothing"
    assert not found, f"{len(found)} pointer(s) do not resolve from their page:\n" + "\n".join(found)


def _raw_addresses(page):
    text = page.read_text(encoding="utf-8")
    return re.findall(re.escape(RAW) + r"([A-Za-z0-9_./-]+)", text)


def test_methods_page_addresses():
    methods = ROOT / "METHODS.md"
    assert methods.is_file(), "METHODS.md is missing at the repository's root"
    addresses = _raw_addresses(methods) + _raw_addresses(ROOT / "README.md")
    print(f"{len(addresses)} raw addresses checked")
    assert addresses, "no raw address found in METHODS.md or README.md"
    missing = sorted({a for a in addresses if not (ROOT / a.rstrip(".")).is_file()})
    assert not missing, "raw addresses that name no file in the tree:\n" + "\n".join(missing)


def test_methods_page_has_every_skill():
    methods = ROOT / "METHODS.md"
    assert methods.is_file(), "METHODS.md is missing at the repository's root"
    named = {a.split("/")[1] for a in _raw_addresses(methods) if a.startswith("skills/")}
    skills = sorted(p.name for p in SKILLS.iterdir() if (p / "SKILL.md").is_file())
    assert len(skills) == 11, f"expected eleven skills, found {len(skills)}"
    missing = [s for s in skills if s not in named]
    assert not missing, f"METHODS.md gives no page of: {', '.join(missing)}"


if __name__ == "__main__":
    failed = 0
    for name, fn in sorted(globals().items()):
        if name.startswith("test_") and callable(fn):
            try:
                fn()
                print(f"ok   {name}")
            except AssertionError as e:
                failed += 1
                print(f"FAIL {name}: {e}")
    sys.exit(1 if failed else 0)
