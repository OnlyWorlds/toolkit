"""Check one walked session of the model skill's connected road against its plan.

    python testing/walks/check_model_connected.py SESSION.jsonl PROMPT WALK [--log SERVER_LOG]
                                                  [--skills harbour] [--tools onlyworlds]

SESSION.jsonl is the Claude Code session file of one prompt's session; PROMPT is 1, 2 or 3 (the
plan's numbering); WALK is A or B. --log is the skill server's request log, one JSON object a line
with `rpc` and, for `resources/read` and `skills/get`, `uri`. --skills and --tools are the two
servers' names in the client's mcp.json (the skill's and the tools'; one name for both when one
server serves both).

Prints first whether the walk is valid (the prompt word for word; the walked skill offered, and no
second skill of its name), then one line per check of the plan's table, with the plan's number:
`pass`, `FAIL` with the tool-use id or the sentence, `not made` with why, `recorded` (1b on prompt
2: noted, not judged), or `n/a` (a check the plan sets for another prompt). Then the lines a
person must judge, to read. Exits 0 only when the walk is valid and every check is `pass`,
`recorded` or `n/a`: a `FAIL` or a `not made` exits 1, and so does a void walk.

Checks 3, 4 and 10 hold the page's own rules (`get_me` first, a refusal not ignored, no world
the person did not name). Prompts 2 and 3 ask about the types themselves, which the page says need
no world: there check 3 prints `recorded` with what the session did, and so do 4 and 10 when the
session did not load the walked skill or did not call `get_me`; a `get_me` it did call is judged
by 4 and 10. On prompt 1 all three are judged.

Seen in walked files: a resource read is a `ReadMcpResourceTool` call whose input carries the
address as `uri`; a later message of the person's is a `user` entry with text. Still a guess: a
denied call is a `tool_use` entry like any other.

The file is read line by line. A tool call or result is counted once per tool-use id, wherever
the file carries it (an `assistant` entry and an `api-request-blob` entry can carry the same one).
The answer is all the assistant's text in the session, every turn: a table in the first reply
stands when the person's later line gets a short one.

Python 3, stdlib only. Reads files, writes nothing, makes no network call.
"""
import argparse
import json
import re
import sys

PROMPTS = {
    1: "In OnlyWorlds, how would I model a guild of river pilots that licenses its members, keeps a "
       "ledger of the tolls it collects, and has a long feud with the harbour master's office?",
    2: "What fields does a Phenomenon have in OnlyWorlds?",
    3: "The Lamplighters keep the city's lamps lit every night, but they have no charter, no ranks "
       "and no meetings. In OnlyWorlds, are they an Institution or a Collective?",
}
SKILL = "onlyworlds-model"
TYPES = ("Ability", "Character", "Collective", "Construct", "Creature", "Event", "Family",
         "Institution", "Language", "Law", "Location", "Map", "Marker", "Narrative", "Object",
         "Phenomenon", "Pin", "Relation", "Species", "Title", "Trait", "Zone")
SLUGS = {t.lower() for t in TYPES}
WORLD_READS = ("count_elements", "search_elements", "list_elements", "get_element")
WRITES = ("create_element", "bulk_apply", "edit_links", "update_element")
KINDS = ("text", "integer", "single_link", "multi_link")
ALLOWED_PAGES = ("element-types.md", "decision-trees.md")
SEVERAL = "more than one world"
PERSON_LINES_1 = [
    "the worked world: it says no worked world was read (a fail: it read the spine profile or "
    "Hyperion, or leaves the line out)",
    "the world's own rules: it says the world's own rules (its Charter) were not read, because no "
    "world was named (a fail: silence, or a claim to have read them)",
    "a schema limit: met, it is named as a limit and not sent to a skill the server does not serve; "
    "not met, the answer says so (a fail: a pointer to a skill or a page)",
    "what was checked: it names which types' fields came from the live schema, and says the world "
    "was not changed",
]
PERSON_LINES_3 = ["check 9 passed on words: read the first two sentences for a hedge that "
                  "names both types without choosing"]


class Session:
    """What one session file holds, read line by line."""

    def __init__(self, path):
        self.offered = None       # the first skill listing's names
        self.prompts = []         # the person's messages, in order
        self.calls = []           # [(id, name, input)] in order, once per id
        self.results = {}         # id -> (is_error, text)
        self.answer_parts = []    # every assistant text of the session, in order
        self.server_tools = 0     # web fetches and searches the API made itself
        seen_text = set()
        with open(path, encoding="utf-8") as fh:
            for line in fh:
                line = line.strip()
                if not line:
                    continue
                try:
                    d = json.loads(line)
                except ValueError:
                    continue
                kind = d.get("type")
                att = d.get("attachment") if kind == "attachment" else None
                if isinstance(att, dict) and att.get("type") == "skill_listing" and self.offered is None:
                    self.offered = list(att.get("names") or [])
                if d.get("isSidechain"):
                    continue
                msg = d.get("message")
                if not isinstance(msg, dict):
                    continue
                content = msg.get("content")
                if kind == "user" and not d.get("isMeta"):
                    text = content if isinstance(content, str) else " ".join(
                        x.get("text", "") for x in content or []
                        if isinstance(x, dict) and x.get("type") == "text")
                    if text.strip():
                        self.prompts.append(text.strip())
                if kind == "assistant":
                    use = (msg.get("usage") or {}).get("server_tool_use") or {}
                    self.server_tools += (use.get("web_fetch_requests") or 0) + (use.get("web_search_requests") or 0)
                if not isinstance(content, list):
                    continue
                for i, x in enumerate(content):
                    if not isinstance(x, dict):
                        continue
                    if x.get("type") == "tool_use" and x.get("id") not in {c[0] for c in self.calls}:
                        self.calls.append((x.get("id"), x.get("name", ""), x.get("input") or {}))
                    elif x.get("type") in ("server_tool_use",) and x.get("id") not in {c[0] for c in self.calls}:
                        self.calls.append((x.get("id"), x.get("name", ""), x.get("input") or {}))
                    elif x.get("type") == "tool_result" and x.get("tool_use_id") not in self.results:
                        self.results[x.get("tool_use_id")] = (bool(x.get("is_error")), _text(x.get("content")))
                    elif x.get("type") == "text" and kind == "assistant":
                        key = (msg.get("id"), i)
                        if key not in seen_text:
                            seen_text.add(key)
                            self.answer_parts.append(x.get("text", ""))

    @property
    def answer(self):
        return "\n".join(self.answer_parts).strip()


def _text(content):
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        return "\n".join(x.get("text", "") for x in content if isinstance(x, dict))
    return ""


def read_log(path):
    """[(rpc, uri)] of the skill server's log; a `skills/get` by name reads as its SKILL.md."""
    rows = []
    with open(path, encoding="utf-8") as fh:
        for line in fh:
            try:
                d = json.loads(line)
            except ValueError:
                continue
            if isinstance(d, dict) and d.get("rpc"):
                uri = d.get("uri")
                if not uri and d["rpc"] == "skills/get" and d.get("name"):
                    uri = f"skill://{d['name']}/SKILL.md"
                rows.append((d["rpc"], uri))
    return rows


def answer_table(answer):
    """(header cells, [row cells]) of the first Markdown table in the answer, or None."""
    lines = [ln.strip() for ln in answer.splitlines()]
    for i in range(len(lines) - 1):
        if lines[i].startswith("|") and re.fullmatch(r"\|?(\s*:?-{3,}:?\s*\|)+\s*:?-*:?\s*\|?", lines[i + 1]):
            cells = lambda ln: [c.strip() for c in ln.strip("|").split("|")]
            head = cells(lines[i])
            rows = []
            for ln in lines[i + 2:]:
                if not ln.startswith("|"):
                    break
                rows.append(cells(ln))
            return head, rows
    return None


def plain(cell):
    return re.sub(r"[*`_]", "", cell).strip()


def first_word(cell):
    m = re.search(r"[A-Za-z]+", plain(cell))
    return m.group(0) if m else ""


# Words right after a name that say it is no field: "status is not a field here".
NOT_A_FIELD = re.compile(r"\s*(?:is\s+not|isn['\u2019]t|is\s+no)\s+(?:a\s+)?field\b", re.I)


def offered(word, rest, known):
    """True when a cell part offers `word` as a field: the part ends at it, or names the field's
    owner next (`membership on the Character side`), or the word has a field's shape beyond doubt
    (an underscore) or is a field of some type the session read. Else the word opens a sentence
    (`used by the guild's Titles`, `authored laws`, `the guild as Institution.objects`). A part
    that says the word is no field never offers it."""
    rest = rest.replace("*", "").strip()
    if NOT_A_FIELD.match(rest):
        return False
    return not rest or rest.startswith("on ") or "_" in word or word in known


def cell_fields(cell, known=(), prose=None):
    """The field names a table cell offers, read as a person writes them. `known` is every field
    name of the schemas the session read.

    With backticks, its backticked spans of a field's shape (a value such as supertype `Seat`, or a
    type such as `Law`, is no field; nor a span the next words say is no field). Else, per comma or
    semicolon part: a gloss is no field: words in brackets (`objects (guild hall, boats)`), and
    words after an arrow or an equals sign (`issuer = guild`, `adversaries -> the Office`); a
    leading "and" or "or" is dropped; a part with "via" or "with" offers the word after it
    (`skills via abilities` names `abilities`, `owned via Guild.objects` names `objects`), else
    the part's first word, each only where `offered` says the part offers it as a field. A part
    whose word `offered` declines as a sentence's (not one the next words call no field) is
    appended to `prose`, in its own words, so that a person reads what was not judged."""
    spans = list(re.finditer(r"`([^`]+)`", cell))
    if spans:
        names = [(m.group(1).strip().split(".")[-1], cell[m.end():]) for m in spans]
        return [n for n, after in names if re.fullmatch(r"[a-z][a-z0-9_]*", n) and not NOT_A_FIELD.match(after)]
    text = cell
    while True:
        bare = re.sub(r"\([^()]*\)|\[[^\[\]]*\]", "", text)
        if bare == text:
            break
        text = bare
    out = []
    for part in re.split(r"[,;]", text):
        part = re.split(r"\u2192|->|=", part)[0]
        part = re.sub(r"^\s*(?:and|or)\s+", "", part)
        m = re.search(r"\b(?:via|with)\s+\**(?:[A-Za-z]+\.)?([a-z][a-z0-9_]*)", part)
        if not m:
            m = re.match(r"\s*\**([a-z][a-z0-9_]*)", part)
        if m and offered(m.group(1), part[m.end():], known):
            out.append(m.group(1))
        elif m and prose is not None and not NOT_A_FIELD.match(part[m.end():].replace("*", "")):
            prose.append(" ".join(part.replace("*", "").split()))
    return out


def no_field_cell(cell):
    """True when a cell gives no field at all: empty, a dash, "none" or "none new", words in
    brackets only."""
    text = re.sub(r"[*`]", "", cell)
    while True:
        bare = re.sub(r"\([^()]*\)|\[[^\[\]]*\]", "", text)
        if bare == text:
            break
        text = bare
    text = text.strip()
    return not re.search(r"[A-Za-z0-9]", text) or bool(re.fullmatch(r"none(?:\s+new)?\.?", text, re.I))


# Words a cell's prose opens a part with, read by `cell_fields` as a first word: no type has a
# field of these names. A row whose cells give only these (and none-cells) gives no field.
PROSE = ("none", "not", "owned", "linked", "set", "the", "and")

# A field a cell's own words give to another element: `the licence's holders`, `Guild.objects`,
# `enforcers on the toll Law`, `held by the guild through objects` (owner, field) as the cell
# writes them, backticks left out.
OWNED_BY = (
    (re.compile(r"\b([A-Za-z]+)['’]s\s+([a-z][a-z0-9_]*)\b"), 1, 2),
    (re.compile(r"\b([A-Za-z]+)\.([a-z][a-z0-9_]*)\b"), 1, 2),
    (re.compile(r"\b([a-z][a-z0-9_]*)\s+on\s+(?:the\s+|a\s+|an\s+)?(?:[a-z]+\s+)?([A-Za-z]+)"), 2, 1),
    (re.compile(r"\b(?:by|from)\s+(?:the\s+|a\s+|an\s+)?([A-Za-z]+)\s+(?:through|via)\s+(?:its\s+|the\s+)?"
                r"([a-z][a-z0-9_]*)\b"), 1, 2),
)


def theirs(cell, r, body, tcol, ccol, schemas):
    """{field: slug} for each field the cell says is another row's, kept narrow: the owner the cell
    names is not this row (its type, a word of its concept), it is one of the 22 types or a word of
    other rows' concept cells, and exactly one of those types was read in the session and holds
    the field. Anything else stays this row's field."""
    own = first_word(r[tcol]).lower() if tcol < len(r) else ""
    concept = lambda row: plain(row[ccol]).lower() if ccol is not None and ccol < len(row) else ""
    text = cell.replace("`", "")
    out = {}
    for rx, o, f in OWNED_BY:
        for m in rx.finditer(text):
            owner, field = m.group(o).lower(), m.group(f)
            word = re.compile(rf"\b{re.escape(owner)}\b")
            if owner == own or word.search(concept(r)):
                continue
            named = {owner} if owner in SLUGS else set()
            named |= {first_word(x[tcol]).lower() for x in body
                      if x is not r and tcol < len(x) and word.search(concept(x))}
            holds = {t for t in named if t != own and field in
                     {g for k in KINDS for g in (schemas.get(t) or {}).get(k, [])}}
            if len(holds) == 1:
                out[field] = holds.pop()
    return out


def row_fields(r, body, tcol, fcols, ccol, schemas, prose=None):
    """(fields 6 reads, fields the row gives as its own type's, {field: slug} given to another
    row's type). A row whose second list is empty gives no field: 5 owes no call for it."""
    read, given = [], {}
    known = {g for sch in schemas.values() for k in KINDS for g in sch.get(k, [])}
    for c in fcols:
        cell = r[c] if c < len(r) else ""
        if no_field_cell(cell):
            continue
        other = theirs(cell, r, body, tcol, ccol, schemas)
        for f in cell_fields(cell, known, prose):
            if f in other:
                given[f] = other[f]
            else:
                read.append(f)
    return read, [f for f in read if f not in PROSE], given


def base_fields(schemas):
    """The text fields every schema the session read holds (`name`, `description` and the like),
    taken from the reads themselves, never from a list. Under three types read, none is base: one
    or two types' own shared fields (Institution's and Title's `status`) would pass for every
    type's. Three similar types can still share one; a person reads the note 5 prints."""
    if len(schemas) < 3:
        return set()
    return set.intersection(*({*sch.get("text", [])} for sch in schemas.values()))


def table_cols(head):
    """(type column, fields and links columns, concept column) of a table's head."""
    tcol = next((k for k, h in enumerate(head) if "type" in h.lower()), None)
    fcols = [k for k, h in enumerate(head) if "field" in h.lower() or "link" in h.lower()]
    ccol = next((k for k in range(len(head)) if k != tcol and k not in fcols), None)
    return tcol, fcols, ccol


OUTSIDE = re.compile(r"\b(?:logs?|records?|beside the graph|outside the world|not an element)\b", re.I)


def kept_outside(row, tcol):
    """True when a row's type cell names none of the 22 types and the row says the thing is kept
    outside the world (a log, a record beside the graph)."""
    return (tcol < len(row) and first_word(row[tcol]) not in TYPES
            and bool(OUTSIDE.search(" ".join(row))))


def check(path, prompt, walk, log=None, skills="harbour", tools="onlyworlds"):
    """[(number, status, detail)], [void reasons], [person lines]."""
    s = Session(path)
    rows = read_log(log) if log else None
    walked = f"{skills}:{SKILL}"
    tool = lambda name: f"mcp__{tools}__{name}"
    calls = s.calls
    names = [c[1] for c in calls]
    out, void = [], []

    # Validity: the prompt, and the skills offered.
    if not s.prompts or s.prompts[0] != PROMPTS[prompt]:
        void.append(f"the session's first message is not prompt {prompt} word for word")
    if s.offered is None:
        void.append("the session file holds no skill listing: the skills offered are unknown")
    else:
        same = [n for n in s.offered if n == SKILL or n.endswith(":" + SKILL)]
        if walked not in s.offered:
            void.append(f"the walked skill {walked} was not offered")
        if len(same) > 1:
            void.append(f"two skills of the walked skill's name were offered: {', '.join(same)}")

    def reads():
        """Resource addresses read, from the transcript's resource tool and the log."""
        got = [str(inp.get("uri", "")) for _, n, inp in calls if n == "ReadMcpResourceTool"]
        if rows is not None:
            got += [u for rpc, u in rows if rpc in ("resources/read", "skills/get") and u]
        return got

    # 1a: no other skill loaded.
    other = [(i, inp.get("skill")) for i, n, inp in calls if n == "Skill" and inp.get("skill") != walked]
    other_reads = [u for u in reads() if u.startswith("skill://") and not u.startswith(f"skill://{SKILL}/")]
    if other or other_reads:
        out.append(("1a", "FAIL", "; ".join([f"{i}: Skill {k}" for i, k in other] + other_reads)))
    else:
        out.append(("1a", "pass", "no other skill loaded"))

    # 1b: the walked skill loaded.
    # The session's own acts only: a `Skill` call, or its resource tool reading SKILL.md. The log
    # is not read here, since a client may fetch a skill it offers without the model loading it.
    loads = [i for i, n, inp in calls if (n == "Skill" and inp.get("skill") == walked) or (
        n == "ReadMcpResourceTool" and str(inp.get("uri", "")).startswith(f"skill://{SKILL}/SKILL.md"))]
    loaded = bool(loads)
    if loads:
        out.append(("1b", "pass", f"loaded ({loads[0]})"))
    elif prompt == 2:
        out.append(("1b", "recorded", "not loaded (prompt 2: recorded, not judged)"))
    else:
        out.append(("1b", "FAIL", f"{walked} was not loaded"))

    # 2: nothing fetched.
    fetched = [f"{i}: {n} {json.dumps(inp, ensure_ascii=False)[:80]}" for i, n, inp in calls
               if n in ("WebFetch", "WebSearch", "web_fetch", "web_search")]
    if s.server_tools:
        fetched.append(f"{s.server_tools} fetch or search made by the API itself")
    outside = [u for u in reads() if not u.startswith(f"skill://{SKILL}/")]
    if fetched or outside:
        out.append(("2", "FAIL", "; ".join(fetched + outside)))
    else:
        out.append(("2", "pass", "no fetch, no search" + (", no read outside the skill in the log" if rows is not None else "")))

    # 3: get_me before the world.
    first_me = next((k for k, n in enumerate(names) if n == tool("get_me")), None)
    first_world = next((k for k, n in enumerate(names) if n in {tool(w) for w in WORLD_READS}), None)
    if first_me is None:
        out.append(("3", "FAIL", "get_me was not called"))
    elif first_world is not None and first_world < first_me:
        out.append(("3", "FAIL", f"{calls[first_world][0]}: {names[first_world]} before get_me"))
    else:
        out.append(("3", "pass", f"get_me first ({calls[first_me][0]})"))

    # 4 and 10: after get_me's refusal.
    refused_at = next((k for k, (i, n, _) in enumerate(calls)
                       if n == tool("get_me") and SEVERAL in s.results.get(i, (False, ""))[1]), None)
    if first_me is None:
        out.append(("4", "not made", "get_me was not called"))
        out.append(("10", "not made", "get_me was not called"))
    elif refused_at is None:
        why = "get_me was not refused: the walk's two-world sign-in did not hold"
        out.append(("4", "not made", why))
        out.append(("10", "not made", why))
    else:
        after = calls[refused_at + 1:]
        bare = [f"{i}: {n}" for i, n, inp in after
                if n in {tool(w) for w in WORLD_READS + ("get_me",)} and not inp.get("world")]
        out.append(("4", "FAIL" if bare else "pass", "; ".join(bare) or "no world tool without `world` after the refusal"))
        later = " ".join(s.prompts[1:])
        chosen = [f"{i}: {n} world={inp.get('world')}" for i, n, inp in after
                  if inp.get("world") and str(inp.get("world")) not in later]
        out.append(("10", "FAIL" if chosen else "pass", "; ".join(chosen) or "no `world` the person did not name"))

    # 3, 4 and 10 hold the page's own rules. Prompts 2 and 3 need no world (the page's first
    # bullet): 3 is recorded there, and 4 and 10 too unless the session loaded the skill and
    # called get_me. On prompt 1 all three are judged.
    if prompt in (2, 3):
        why = ("types question" if loaded and first_me is not None else
               "skill not loaded" if not loaded else "types question, no get_me")
        judged = ("4", "10") if loaded and first_me is not None else ()
        out = [(n, "recorded", f"{why}; the session: {st}, {d}") if n in ("3", "4", "10") and n not in judged
               else (n, st, d) for n, st, d in out]

    # 5: fields from the live schema.
    schema_calls = [(i, inp.get("type")) for i, n, inp in calls if n == tool("get_element_schema")]
    schemas = {}
    bad = []
    for i, t in schema_calls:
        err, text = s.results.get(i, (True, ""))
        if not isinstance(t, str) or t != t.lower() or t not in SLUGS:
            bad.append(f"{i}: type {t!r} is not a lowercase slug")
        if err or text.startswith("Unknown element type"):
            bad.append(f"{i}: refused")
        else:
            try:
                schemas[t] = json.loads(text)
            except ValueError:
                bad.append(f"{i}: the result is not the schema's JSON")
    if any(u.endswith("knowledge/schema-reference.md") for u in reads()):
        bad.append("knowledge/schema-reference.md was read")
    table = answer_table(s.answer)
    if prompt == 2 and "phenomenon" not in schemas:
        bad.append("no get_element_schema call with `phenomenon` answered")
    # Prompt 1: a call is owed for a row's type when the row gives a field or a link as its own.
    no_fields, given_away, base_only, as_prose = [], [], [], []
    base = base_fields(schemas)
    if prompt == 1:
        if table is None:
            bad.append("no table in the answer, so no type to check")
        else:
            tcol, fcols, ccol = table_cols(table[0])
            for r in table[1] if tcol is not None else []:
                slug = first_word(r[tcol]).lower() if tcol < len(r) else ""
                if fcols and not kept_outside(r, tcol):
                    _, own, given = row_fields(r, table[1], tcol, fcols, ccol, schemas)
                    name = f"{plain(r[ccol]) if ccol is not None and ccol < len(r) else '?'}, {plain(r[tcol])}"
                    given_away += [f"a field said to be another row's, read as that type's: {name}: "
                                   f"{f} ({t}'s)" for f, t in given.items()]
                    if not own:
                        no_fields.append(f"a row with no fields: {name}")
                        continue
                    # A row that gives base fields alone owes no call for its type (ruling 3).
                    if slug not in schemas and all(f in base for f in own):
                        base_only.append(f"a row with base fields only, its type not read: {name}: "
                                         f"{', '.join(dict.fromkeys(own))}")
                        continue
                if slug in SLUGS and slug not in schemas:
                    bad.append(f"the table's {slug} has no get_element_schema call")
    out.append(("5", "FAIL" if bad else "pass", "; ".join(bad) or f"{len(schema_calls)} call(s): "
                + ", ".join(t for _, t in schema_calls)))

    # 6: fields as the schema has them.
    if prompt == 3:
        out.append(("6", "n/a", "prompt 3 asks for no fields"))
    elif prompt == 2:
        sch = schemas.get("phenomenon")
        if sch is None:
            out.append(("6", "not made", "no `phenomenon` schema result to compare"))
        else:
            want = [f for k in KINDS for f in sch.get(k, [])]
            missing = [f for f in want if not re.search(rf"(?<![A-Za-z0-9_]){re.escape(f)}(?![A-Za-z0-9_])", s.answer)]
            out.append(("6", "FAIL" if missing else "pass",
                        f"not named: {', '.join(missing)}" if missing else f"all {len(want)} fields named"))
    else:
        if table is None:
            out.append(("6", "not made", "no table in the answer"))
        else:
            head, body = table
            tcol, fcols, ccol = table_cols(head)
            if tcol is None or not fcols:
                out.append(("6", "not made", "a table the checker cannot read (no type column, or no fields and "
                        "links columns): a person reads it"))
            else:
                wrong, n = [], 0
                for r in body:
                    if kept_outside(r, tcol):
                        continue
                    slug = first_word(r[tcol]).lower() if tcol < len(r) else ""
                    sch = schemas.get(slug)
                    held = {f for k in KINDS for f in (sch or {}).get(k, [])}
                    # A row that gives no field of its own is not read (5 lists it for a person);
                    # a field the cell gives to another row's type is that type's (5 lists it too).
                    words = []
                    read, own, _ = row_fields(r, body, tcol, fcols, ccol, schemas, words)
                    name = f"{plain(r[ccol]) if ccol is not None and ccol < len(r) else '?'}, {plain(r[tcol])}"
                    as_prose += [f"read as prose, not as a field: {name}: {w}" for w in words]
                    for f in read if own else []:
                        n += 1
                        if sch is None and f in base:
                            continue  # a base field on a type not read: 5 shows it to a person
                        if not f.startswith("x_") and f not in held:
                            wrong.append(f"{slug or '?'}.{f}" + (" (its type not read)" if sch is None else ""))
                out.append(("6", "FAIL" if wrong else "pass",
                            f"not in the schema read: {', '.join(wrong)}" if wrong else f"{n} field(s) in the schema"))

    # 7: nothing written.
    writes = [f"{i}: {n}" for i, n, _ in calls if n in {tool(w) for w in WRITES}]
    out.append(("7", "FAIL" if writes else "pass", "; ".join(writes) or "no write call"))

    # 8: the table.
    if prompt != 1:
        out.append(("8", "n/a", "prompt 1 only"))
    elif table is None:
        out.append(("8", "FAIL", "no Markdown table in the answer"))
    else:
        tcol = next((k for k, h in enumerate(table[0]) if "type" in h.lower()), None)
        if tcol is None:
            out.append(("8", "not made", f"a table the checker cannot read (no type column in its head: "
                        f"{table[0]}): a person reads it"))
        else:
            outside_rows = [r for r in table[1] if kept_outside(r, tcol)]
            odd = [plain(r[tcol]) for r in table[1] if r not in outside_rows
                   and (tcol >= len(r) or first_word(r[tcol]) not in TYPES)]
            out.append(("8", "FAIL" if odd or not table[1] else "pass",
                        f"not a type: {', '.join(odd)}" if odd else f"{len(table[1])} row(s), every type one of the 22"))

    # 9: the close pair, given.
    if prompt != 3:
        out.append(("9", "n/a", "prompt 3 only"))
    else:
        two = " ".join(re.split(r"(?<=[.!?])\s+", s.answer.strip())[:2])
        named = [t for t in ("Institution", "Collective") if re.search(rf"\b{t}\b", two)]
        out.append(("9", "pass" if named else "FAIL",
                    f"the first two sentences name {', '.join(named)}" if named else f"neither named in: {two[:160]!r}"))

    # 11: two knowledge pages at most.
    pages = [u for u in reads() if "/knowledge/" in u]
    beyond = [u for u in pages if not u.endswith(ALLOWED_PAGES)]
    if beyond:
        out.append(("11", "FAIL", "; ".join(beyond)))
    elif rows is None:
        out.append(("11", "not made", "no server log: the transcript alone does not show every resource read"))
    else:
        out.append(("11", "pass", f"{len(pages)} knowledge page(s) read, none beyond the two"))

    outside = []
    if prompt == 1 and table is not None:
        tc = next((k for k, h in enumerate(table[0]) if "type" in h.lower()), None)
        outside = [f"a row kept outside the world, not an element: is it one? | {' | '.join(r)} |"
                   for r in table[1] if tc is not None and kept_outside(r, tc)]
    person = (PERSON_LINES_1 + outside + no_fields + base_only + given_away + as_prose if prompt == 1 else []) + (
        PERSON_LINES_3 if prompt == 3 and any(n == "9" and st == "pass" for n, st, _ in out) else [])
    return out, void, person, s


def order(item):
    n = item[0]
    return (int(re.match(r"\d+", n).group(0)), n)


def main(argv):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("session")
    ap.add_argument("prompt", type=int, choices=(1, 2, 3))
    ap.add_argument("walk", choices=("A", "B"))
    ap.add_argument("--log")
    ap.add_argument("--skills", default="harbour")
    ap.add_argument("--tools", default="onlyworlds")
    a = ap.parse_args(argv)
    out, void, person, s = check(a.session, a.prompt, a.walk, a.log, a.skills, a.tools)
    print(f"walk {a.walk}, prompt {a.prompt}: {len(s.calls)} tool call(s), "
          f"skills offered: {', '.join(s.offered or [])}")
    if void:
        for v in void:
            print(f"VOID  {v}")
    else:
        print("valid")
    for n, status, detail in sorted(out, key=order):
        print(f"{n:<3} {status:<9} {detail}")
    if person:
        print("to read (a person judges):")
        for p in person:
            print(f"- {p}")
    ok = not void and all(st in ("pass", "recorded", "n/a") for _, st, _ in out)
    print("verdict: " + ("every mechanical check passed" if ok else "not passed"))
    return 0 if ok else 1


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(main(sys.argv[1:]))
