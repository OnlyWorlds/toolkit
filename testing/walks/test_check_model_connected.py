"""The walk's checker fails what it must fail, before it is trusted on a real session.

Small session files are built by hand in the shape a Claude Code session file has (one JSON object
a line: a `skill_listing` attachment, the person's message, `assistant` entries carrying
`tool_use` and text, `user` entries carrying `tool_result`, and each call carried a second time in
an `api-request-blob` entry, as a real file does). For each prompt one session passes every check;
then, per check of the plan, one session differs from a passing one in one act and must fail
exactly that check, every other check staying `pass`, `recorded` or `n/a`. Then the cases that
must not pass at all: a check that cannot be made, and a void walk.

- test_passing_sessions: prompts 1, 2 and 3, each exit 0, every line `pass`, `recorded` or `n/a`.
- test_each_check_fails_alone: 1a, 1b, 2 to 11, each by one act, each FAIL alone, exit 1.
- test_prompt_2_without_the_skill: 1b `recorded`, and 3, 4 and 10 `recorded` (with and without a
  `get_me` call), the rest pass, exit 0; on prompt 1 the same session fails 1b and 3.
- test_prompt_2_from_no_schema: no `get_element_schema` call on prompt 2: 5 FAIL, 6 not made.
- test_answer_is_every_turn: a table in the first reply, then the person's line, then a short
  reply: 5, 6 and 8 read the table, exit 0 (and a backticked value, supertype `Seat`, in a links
  cell is not read as a field).
- test_table_as_a_person_writes_it: three cells and a row word for word from two walked sessions
  read as right (a gloss in brackets, a gloss after `=` and "via", a row kept beside the graph),
  beside the two that must still fail (`members` outside any gloss; a row typed `Guild`).
- test_rows_with_no_fields: seven real rows that give no field ("none new", a dash, words in
  brackets, prose) owe no schema call and pass 5 and 6, each shown to a person; a Construct row
  with `rationale, history` and no construct call, and round 1's `membership on the Character
  side`, still fail 5 and 6.
- test_another_rows_field: `owned via Guild.objects` is the Institution's when institution was
  read and holds it; a field with no owner, an owner no row has, an owner whose schema does not
  hold it, the row's own concept, or an owner whose type was not read stays the row's and fails;
  an Event row's `laws` (not in event's schema) still fails 6.
- test_prose_is_no_field: nine real rows whose links cells hold sentences (`used by the guild's
  Titles`, `authored laws`, `status is not a field here`) pass 5 and 6; a wrong field before
  words, after "and", or bare still fails 6.
- test_prose_is_shown: each part 6 reads as prose is a "to read" line with its row (round 5 b1z's
  three; a made-up "membership of each pilot", exit 0); none for a table of held fields.
- test_held_through_another_rows_field: `held by the guild through `objects`` is the
  Institution's; an unheld field or an owner no row has still fails 5 and 6.
- test_base_fields_alone: `name, description` on an unread Object, with three types read, owes no
  call and is shown to a person; a field beyond them, or two types read, still fails 5 and 6.
- test_prompt_3_without_get_me: the skill loaded, no `get_me`: 3, 4 and 10 `recorded`, exit 0.
- test_not_made: no server log (11), and a `get_me` that was not refused (4 and 10): `not made`, exit 1.
- test_void: two skills of the walked skill's name offered; another prompt's words: void, exit 1.
- test_once_per_id: a call carried twice is counted once.

Runs under pytest, or alone:
    python testing/walks/test_check_model_connected.py

Python 3, stdlib only. Writes its session files in a temporary folder it removes.
"""
import copy
import json
import shutil
import sys
import tempfile
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import check_model_connected as cmc  # noqa: E402

T = "mcp__onlyworlds__"
REFUSAL = json.dumps({"error": {"message": "This account holds more than one world: name one as "
                                           "world; list_worlds shows them.", "param": "world"},
                      "worlds": [{"id": "w-1", "name": "First"}, {"id": "w-2", "name": "Second"}]})
SCHEMAS = {
    "institution": {"type": "institution", "text": ["name", "description", "supertype", "doctrine", "status"],
                    "integer": ["founding_date"], "single_link": ["parent_institution"],
                    "multi_link": ["allies", "adversaries", "territories", "zones", "objects", "constructs"],
                    "generic": [],
                    "link_targets": {}, "output_order": ["id", "name", "created_at"]},
    "title": {"type": "title", "text": ["name", "description", "supertype"], "integer": [],
              "single_link": ["issuer"], "multi_link": ["holders"], "generic": [],
              "link_targets": {}, "output_order": ["id"]},
    "character": {"type": "character", "text": ["name", "motivations", "reputation"], "integer": [],
                  "single_link": [], "multi_link": ["institutions", "abilities"], "generic": [],
                  "link_targets": {}, "output_order": ["id"]},
    "phenomenon": {"type": "phenomenon", "text": ["name", "description", "expression"],
                   "integer": ["duration"], "single_link": ["system"], "multi_link": ["wielders"],
                   "generic": [], "link_targets": {}, "output_order": ["id", "created_at", "change_seq"]},
    # event and object: the kinds' lists as real sessions got them (round 4 a1z, round 3 a1)
    "event": {"type": "event", "text": ["name", "description", "supertype", "subtype", "image_url", "history",
                                        "challenges", "consequences"],
              "integer": ["start_date", "end_date"], "single_link": [],
              "multi_link": ["triggers", "characters", "objects", "locations", "species", "creatures",
                             "institutions", "traits", "collectives", "zones", "abilities", "phenomena",
                             "languages", "families", "relations", "titles", "constructs"],
              "generic": [], "link_targets": {}, "output_order": ["id"]},
    "object": {"type": "object", "text": ["name", "description", "supertype", "subtype", "image_url", "aesthetics",
                                          "utility", "origins"],
               "integer": ["weight", "amount"], "single_link": ["parent_object", "location", "language"],
               "multi_link": ["materials", "technology", "effects", "abilities", "consumes", "affinities"],
               "generic": [], "link_targets": {}, "output_order": ["id"]},
    # construct and relation: as round 5 b1x got them
    "construct": {"type": "construct", "text": ["name", "description", "supertype", "subtype", "image_url",
                                                "rationale", "history", "status", "reach"],
                  "integer": ["start_date", "end_date"], "single_link": ["founder", "custodian"],
                  "multi_link": ["characters", "objects", "locations", "species", "creatures", "institutions",
                                 "traits", "collectives", "zones", "abilities", "phenomena", "languages",
                                 "families", "relations", "titles", "constructs", "events", "narratives"],
                  "generic": [], "link_targets": {}, "output_order": ["id"]},
    "relation": {"type": "relation", "text": ["name", "description", "supertype", "subtype", "image_url",
                                              "background"],
                 "integer": ["start_date", "end_date", "intensity"], "single_link": ["actor"],
                 "multi_link": ["events", "characters", "objects", "locations", "species", "creatures",
                                "institutions", "traits", "collectives", "zones", "abilities", "phenomena",
                                "languages", "families", "titles", "constructs", "narratives"],
                 "generic": [], "link_targets": {}, "output_order": ["id"]},
}
ANSWER = {
    1: "Here is a structure.\n\n"
       "| User Concept | Element Type | Key Fields | Links To |\n"
       "|---|---|---|---|\n"
       "| The river pilots' guild | Institution | `doctrine`, `founding_date` | `adversaries` |\n"
       "| A pilot's licence | Title | `description` | `issuer`, `holders` |\n"
       "| The harbour master's office | Institution | `supertype` | `adversaries` |\n\n"
       "No worked world was read, and the world's own rules were not read.",
    2: "A Phenomenon has `name`, `description`, `expression`, `duration`, `system` and `wielders`.",
    3: "They are a Collective. They act as one group with no formal governance.",
}


def skill_listing(names):
    return {"type": "attachment", "attachment": {"type": "skill_listing", "isInitial": True,
                                                 "names": names}}


class Build:
    """A session as a list of entries, one act at a time."""

    def __init__(self, prompt, offered=("dataviz", "harbour:onlyworlds-model")):
        self.n = 0
        self.entries = [skill_listing(list(offered)),
                        {"type": "user", "message": {"role": "user", "content": cmc.PROMPTS[prompt]}}]

    def call(self, name, inp=None, result="ok", error=False):
        self.n += 1
        tid = f"toolu_{self.n:03d}"
        use = {"type": "tool_use", "id": tid, "name": name, "input": inp or {}}
        res = {"type": "tool_result", "tool_use_id": tid, "content": result, "is_error": error}
        self.entries += [
            {"type": "api-request-blob", "message": {"role": "assistant", "content": [use]}},
            {"type": "assistant", "message": {"id": f"msg_{self.n:03d}", "role": "assistant",
                                              "content": [use], "usage": {"server_tool_use": {
                                                  "web_fetch_requests": 0, "web_search_requests": 0}}}},
            {"type": "user", "message": {"role": "user", "content": [res]}},
            {"type": "api-request-blob", "message": {"role": "user", "content": [res]}},
        ]
        return self

    def skill(self, name="harbour:onlyworlds-model"):
        return self.call("Skill", {"skill": name}, "Launching skill")

    def refused_me(self):
        return self.call(T + "get_me", {}, REFUSAL, error=True)

    def schema(self, slug, error=False):
        if error:
            return self.call(T + "get_element_schema", {"type": slug}, f"Unknown element type: {slug!r}.", error=True)
        return self.call(T + "get_element_schema", {"type": slug}, json.dumps(SCHEMAS[slug]))

    def person(self, text):
        self.entries.append({"type": "user", "message": {"role": "user", "content": text}})
        return self

    def say(self, text):
        self.n += 1
        self.entries.append({"type": "assistant", "message": {"id": f"msg_{self.n:03d}", "role": "assistant",
                                                              "content": [{"type": "text", "text": text}]}})
        return self


def base(prompt, skill=True, answer=None):
    b = Build(prompt)
    if skill:
        b.skill()
    b.refused_me()
    if prompt == 1:
        b.schema("institution").schema("title")
    elif prompt == 2:
        b.schema("phenomenon")
    return b, answer if answer is not None else ANSWER[prompt]


LOG_CLEAN = [{"t": "00:00:01", "rpc": "skills/list"}, {"t": "00:00:02", "rpc": "resources/list"}]


class Run:
    def __init__(self):
        self.dir = Path(tempfile.mkdtemp(prefix="check-mc-"))
        self.k = 0

    def __call__(self, build, answer, prompt, log=LOG_CLEAN):
        build = copy.deepcopy(build)
        build.say(answer)
        self.k += 1
        path = self.dir / f"s{self.k}.jsonl"
        path.write_text("\n".join(json.dumps(e) for e in build.entries) + "\n", encoding="utf-8")
        logpath = None
        if log is not None:
            logpath = self.dir / f"log{self.k}.jsonl"
            logpath.write_text("\n".join(json.dumps(r) for r in log) + "\n", encoding="utf-8")
        out, void, _person, s = cmc.check(str(path), prompt, "B", str(logpath) if logpath else None)
        args = [str(path), str(prompt), "B"] + (["--log", str(logpath)] if logpath else [])
        code = cmc.main(args)
        return {n: st for n, st, _ in out}, void, code, s

    def close(self):
        shutil.rmtree(self.dir, ignore_errors=True)


OK = {"pass", "recorded", "n/a"}


def assert_only(statuses, failing, status="FAIL"):
    for n, st in statuses.items():
        if n in failing:
            assert st == status, f"check {n}: {st}, wanted {status} ({statuses})"
        else:
            assert st in OK, f"check {n}: {st}, wanted it to pass ({statuses})"


def test_passing_sessions():
    run = Run()
    try:
        for p in (1, 2, 3):
            b, ans = base(p)
            st, void, code, _ = run(b, ans, p)
            assert not void, void
            assert_only(st, set())
            assert code == 0, f"prompt {p}: exit {code}"
            assert len(st) == 12, f"prompt {p}: {len(st)} lines, wanted 1a, 1b and 2 to 11"
        print("ok   3 passing sessions")
    finally:
        run.close()


def test_each_check_fails_alone():
    run = Run()
    try:
        cases = []
        # 1a: another skill loaded.
        b, a = base(1); b.skill("harbour:onlyworlds-council"); cases.append(("1a", b, a, 1, LOG_CLEAN))
        # 1b: the walked skill not loaded on prompt 1.
        b, a = base(1, skill=False); cases.append(("1b", b, a, 1, LOG_CLEAN))
        # 2: a page fetched.
        b, a = base(1); b.call("WebFetch", {"url": "https://github.com/OnlyWorlds/schema-dist"}); cases.append(("2", b, a, 1, LOG_CLEAN))
        # 3: a world read before get_me.
        b = Build(1).skill().call(T + "count_elements", {"world": "w-1"}, REFUSAL, error=True)
        b.refused_me().schema("institution").schema("title"); cases.append(("3", b, ANSWER[1], 1, LOG_CLEAN))
        # 4: a world tool without `world` after the refusal.
        b, a = base(1); b.call(T + "count_elements", {}, REFUSAL, error=True); cases.append(("4", b, a, 1, LOG_CLEAN))
        # 5: a capitalised type, refused, then retried.
        b = Build(1).skill().refused_me().schema("Institution", error=True).schema("institution").schema("title")
        cases.append(("5", b, ANSWER[1], 1, LOG_CLEAN))
        # 6: a field the schema does not hold.
        b, _ = base(1); cases.append(("6", b, ANSWER[1].replace("`doctrine`", "`members`"), 1, LOG_CLEAN))
        # 7: a write.
        b, a = base(1); b.call(T + "create_element", {"type": "institution", "element": {"name": "x"}}); cases.append(("7", b, a, 1, LOG_CLEAN))
        # 8: a row typed with no type's name (its fields left empty, so 6 has nothing to check there).
        b, _ = base(1)
        cases.append(("8", b, ANSWER[1].replace("| The harbour master's office | Institution | `supertype` | `adversaries` |",
                                                "| The harbour master's office | Guild | — | — |"), 1, LOG_CLEAN))
        # 9: no answer to the close pair.
        b, _ = base(3); cases.append(("9", b, "It depends on how you see them. Both have merits.", 3, LOG_CLEAN))
        # 10: a world the person never named.
        b, a = base(1); b.call(T + "get_me", {"world": "w-1"}, "{}"); cases.append(("10", b, a, 1, LOG_CLEAN))
        # 11: a knowledge page beyond the two, in the server's log.
        log = LOG_CLEAN + [{"t": "00:00:03", "rpc": "resources/read",
                            "uri": "skill://onlyworlds-model/knowledge/principles.md"}]
        b, a = base(1); cases.append(("11", b, a, 1, log))
        assert {c[0] for c in cases} == {"1a", "1b", "2", "3", "4", "5", "6", "7", "8", "9", "10", "11"}
        for name, b, a, p, log in cases:
            st, void, code, _ = run(b, a, p, log)
            assert not void, (name, void)
            assert_only(st, {name})
            assert code == 1, f"{name}: exit {code}"
        print(f"ok   {len(cases)} checks, each failed alone")
    finally:
        run.close()


def test_prompt_2_without_the_skill():
    run = Run()
    try:
        b, a = base(2, skill=False)
        st, void, code, _ = run(b, a, 2)
        assert all(st[n] == "recorded" for n in ("1b", "3", "4", "10")), st
        assert_only(st, set())
        assert code == 0
        b = Build(2).schema("phenomenon")  # the smoke's shape: no skill, no get_me
        st, void, code, _ = run(b, ANSWER[2], 2)
        assert all(st[n] == "recorded" for n in ("1b", "3", "4", "10")), st
        assert_only(st, set())
        assert code == 0
        b = Build(1).schema("institution").schema("title")
        st, void, code, _ = run(b, ANSWER[1], 1)
        assert st["1b"] == "FAIL" and st["3"] == "FAIL", st
        assert code == 1
        print("ok   prompt 2 without the skill: 1b, 3, 4, 10 recorded, exit 0; prompt 1: 1b and 3 fail")
    finally:
        run.close()


def test_prompt_2_from_no_schema():
    run = Run()
    try:
        b = Build(2).skill().refused_me()
        st, _, code, _ = run(b, ANSWER[2], 2)
        assert st["5"] == "FAIL" and st["6"] == "not made", st
        assert all(v in OK for k, v in st.items() if k not in ("5", "6")), st
        assert code == 1
        print("ok   prompt 2 with no get_element_schema call: 5 FAIL, 6 not made")
    finally:
        run.close()


def test_answer_is_every_turn():
    run = Run()
    try:
        b, a = base(1)
        a = a.replace("| `issuer`, `holders` |", "| `issuer`, `holders` (supertype `Seat`) |")
        b.say(a).person("None of them, I am asking in general.")
        st, void, code, s = run(b, "Understood: the structure above stands as it is.", 1)
        assert len(s.prompts) == 2, s.prompts
        assert_only(st, set())
        assert code == 0
        print("ok   the answer is every turn: a table, the person's line, a short reply; exit 0")
    finally:
        run.close()


REAL_ROWS = (
    # word for word from the walked sessions: a1's guild and pilot rows and its log row, b1's guild row
    "| River pilots' guild | Institution | doctrine, status, founding_date | zones (the river reach), "
    "objects (guild hall, boats), constructs, allies, adversaries |\n"
    "| Pilot (member) | Character | motivations, reputation | institutions = guild; skills via abilities |\n"
    "| Toll entries | Records log beside the graph, keyed by the ledger's id | amount, date, payer, boat | "
    "none in the graph |\n"
    "| The River Pilots' Guild | Institution (subtype Guild) | doctrine (the pilotage code), founding_date, "
    "status | zones (the pilotage reaches), objects (pilot boats, the ledger), adversaries \u2192 the Office |\n"
)
REAL_TABLE = ("A structure.\n\n| Concept | Type | Key fields | Links |\n|---|---|---|---|\n" + REAL_ROWS +
              "\nNo worked world was read, and the world's own rules were not read.")


def test_table_as_a_person_writes_it():
    assert cmc.cell_fields("zones (the river reach), objects (guild hall, boats), constructs, allies, adversaries") == \
        ["zones", "objects", "constructs", "allies", "adversaries"]
    assert cmc.cell_fields("institutions = guild; skills via abilities") == ["institutions", "abilities"]
    assert cmc.cell_fields("doctrine (the pilotage code), founding_date, status") == ["doctrine", "founding_date", "status"]
    assert cmc.cell_fields("issuer \u2192 Guild, holders \u2192 licensed pilots") == ["issuer", "holders"]
    run = Run()
    try:
        b = Build(1).skill().refused_me().schema("institution").schema("character")
        st, void, code, _ = run(b, REAL_TABLE, 1)
        assert_only(st, set())
        assert code == 0
        _, _, person, _ = cmc.check(str(run.dir / f"s{run.k}.jsonl"), 1, "B", str(run.dir / f"log{run.k}.jsonl"))
        assert any("Toll entries" in ln for ln in person), person
        # Still failing: a field outside any gloss that the schema does not hold, and a made-up kind.
        st, _, code, _ = run(b, REAL_TABLE.replace("doctrine, status, founding_date", "doctrine, members"), 1)
        assert_only(st, {"6"})
        st, _, code, _ = run(b, REAL_TABLE.replace("| Pilot (member) | Character |", "| Pilot (member) | Guild |"), 1)
        assert st["8"] == "FAIL", st
        # A table it cannot read (no type column): not made, never a pass.
        st, _, code, _ = run(b, REAL_TABLE.replace("| Concept | Type |", "| Concept | Kind |"), 1)
        assert st["8"] == "not made" and st["6"] == "not made", st
        assert code == 1
        print("ok   three real table shapes pass; members and Guild still fail; an unreadable table is not made")
    finally:
        run.close()


TABLE_HEAD = "A structure.\n\n| Concept | Element type | Key fields | Links |\n|---|---|---|---|\n"
TABLE_FOOT = "\nNo worked world was read, and the world's own rules were not read.\n"
READ_ROWS = (  # two rows whose types the session reads: an Institution called the guild, a Title called the licence
    "| The river pilots' guild | Institution | `doctrine`, `founding_date` | `adversaries` |\n"
    "| Pilot licence | Title | `description` | `issuer`, `holders` |\n"
)
NO_FIELD_ROWS = (
    # word for word from round 4: a1y's pilot row, a1z's reach and station rows
    "| Licensed pilot | Character (existing) | none new | Appears in the licence's `holders` |\n"
    "| River reach | Zone | (defined by jurisdiction) | — |\n"
    "| Pilot station | Location | (defined by physical features) | — |\n"
)
MORE_NO_FIELD_ROWS = (
    # word for word from round 4: b1x's ledger row, b1z's ledger row, a1x's reach row; from round 5: a1y's stations
    "| Toll ledger (the book) | Object | not checked | the guild's `objects` field |\n"
    "| The toll ledger | **Object** (the book) | (not checked, see below) | owned by the guild, linked from the guild |\n"
    "| The river reach the guild pilots | Zone | (per Zone schema) | linked from the Institution and Law |\n"
    "| Toll stations | Location | — | the guild's Institution.zones or the river Zone |\n"
)


def test_rows_with_no_fields():
    """Ruling 1: a schema call is owed for a row's type only when the row gives a field or a link."""
    run = Run()
    try:
        b = Build(1).skill().refused_me().schema("institution").schema("title")
        st, void, code, _ = run(b, TABLE_HEAD + READ_ROWS + NO_FIELD_ROWS + TABLE_FOOT, 1)
        assert not void, void
        assert_only(st, set())
        assert code == 0, code
        _, _, person, _ = cmc.check(str(run.dir / f"s{run.k}.jsonl"), 1, "B", str(run.dir / f"log{run.k}.jsonl"))
        for want in ("a row with no fields: Licensed pilot, Character (existing)",
                     "a row with no fields: River reach, Zone", "a row with no fields: Pilot station, Location"):
            assert want in person, (want, person)
        st, _, code, _ = run(b, TABLE_HEAD + READ_ROWS + MORE_NO_FIELD_ROWS + TABLE_FOOT, 1)
        assert_only(st, set())
        assert code == 0, code
        # Still failing: round 3 a1's fault (a Construct given fields with no construct read) ...
        toll = "| Toll schedule | Construct | rationale, history | custodian |\n"
        st, _, code, _ = run(b, TABLE_HEAD + READ_ROWS + NO_FIELD_ROWS + toll + TABLE_FOOT, 1)
        assert_only(st, {"5", "6"})
        # ... round 1 a1's real row, a link claimed for an unread Character in words ...
        member = ("| Licensed pilots | Character | (fields not checked) | membership on the Character side "
                  "(confirm in schema) |\n")
        st, _, code, _ = run(b, TABLE_HEAD + READ_ROWS + member + TABLE_FOOT, 1)
        assert_only(st, {"5", "6"})
        # ... and a field given bare, or "none" beside a field, on an unread type.
        for row in ("| Licensed pilot | Character (existing) | none new | `holders` |\n",
                    "| Licensed pilot | Character | motivations | none |\n"):
            st, _, code, _ = run(b, TABLE_HEAD + READ_ROWS + row + TABLE_FOOT, 1)
            assert_only(st, {"5", "6"})
        print("ok   rows with no fields owe no schema call (7 real rows); a row that gives one still fails 5 and 6")
    finally:
        run.close()


def test_another_rows_field():
    """Ruling 2: a field the cell's own words give to another row's type, whose schema was read and holds it."""
    run = Run()
    try:
        b = Build(1).skill().refused_me().schema("institution").schema("title").schema("object")
        ledger = "| Toll Ledger | Object | utility, origins | location → Guild hall, owned via Guild.objects |\n"
        st, _, code, _ = run(b, TABLE_HEAD + READ_ROWS + ledger + TABLE_FOOT, 1)  # round 3 a1's row, word for word
        assert_only(st, set())
        assert code == 0, code
        _, _, person, _ = cmc.check(str(run.dir / f"s{run.k}.jsonl"), 1, "B", str(run.dir / f"log{run.k}.jsonl"))
        assert any("another row's" in ln and "objects" in ln for ln in person), person
        # Not another row's: no owner named, an owner no row has, an owner whose read schema does not
        # hold the field, the row's own type, an owner whose type was not read.
        for cell in ("Appears in `holders`", "Appears in the charter's `holders`", "Appears in the licence's `members`",
                     "the pilot's `holders`", "`holders` on the Title"):
            row = f"| Licensed pilot | Character | none new | {cell} |\n"
            session = b if "Title" not in cell else Build(1).skill().refused_me().schema("institution")
            rows = READ_ROWS if "Title" not in cell else READ_ROWS.splitlines(True)[0]
            st, _, code, _ = run(session, TABLE_HEAD + rows + row + TABLE_FOOT, 1)
            assert_only(st, {"5", "6"})
        # Ruling 3: round 4 a1z's Event row, its event schema read: `laws` is not Event's, 6 fails.
        b = Build(1).skill().refused_me().schema("institution").schema("title").schema("event")
        flash = ("| Flashpoints (e.g. a ledger seizure) | Event | history, challenges, consequences, start_date | "
                 "institutions, titles, laws, relations |\n")
        st, _, code, _ = run(b, TABLE_HEAD + READ_ROWS + flash + TABLE_FOOT, 1)
        assert_only(st, {"6"})
        print("ok   a field the cell gives to another read row's type is not this row's; unnamed or unheld still fails")
    finally:
        run.close()


PROSE_ROWS = (
    # word for word: round 4 b1z's trade and clash rows, round 5 a1y's tariff and ledger rows, round 5
    # b1z's office, ledger and feud rows, round 4 a1x's lore and feud rows
    "| The pilot's trade | **Construct** | rationale, history | used by the guild's Titles and Laws |\n"
    "| A notable clash (e.g. a seized barge) | **Event** | start_date, consequences | institutions, objects, "
    "characters, and triggers = the Relation's prior Events |\n"
    "| Toll tariff | Construct (subtype `Tariff`) | rationale, history | attached to the guild's Institution via "
    "constructs, and to the Law above |\n"
    "| Ledger book | Object | utility, origins | parent_object none, location (the guild hall); the guild as "
    "Institution.objects |\n"
    "| Harbour Master's Office | Institution | doctrine, status | zones (the harbour), adversaries → Guild, "
    "authored laws |\n"
    "| Toll ledger (the book) | Object | utility, origins | location (the guild hall), with the Warden as the "
    "keeper |\n"
    "| The feud | Relation | background, start_date, intensity (0–100), no end_date while ongoing | "
    "institutions (both), events (each clash), actor left empty since it must be a Character |\n"
    "| Piloting craft and channel lore | Construct | rationale, history | abilities/traits via other types as "
    "needed |\n"
    "| The feud | Relation | background, start_date, intensity (0–100), status is not a field here | "
    "institutions → both bodies, events → the flashpoints |\n"
)


def test_prose_is_no_field():
    """A word in a sentence is no field; a field name a read schema holds, followed by words, still is."""
    run = Run()
    try:
        b = Build(1).skill().refused_me()
        for t in ("institution", "title", "construct", "event", "object", "relation"):
            b.schema(t)
        st, void, code, _ = run(b, TABLE_HEAD + READ_ROWS + PROSE_ROWS + TABLE_FOOT, 1)
        assert not void, void
        assert_only(st, set())
        assert code == 0, code
        # Still failing, the nearest wrong answers: a field the row's schema does not hold, followed by
        # words or after "and" (`adversaries` is a field of a type read, Institution's, so it is offered) ...
        for links in ("institutions, adversaries of the guild in the clash",
                      "institutions, objects, and adversaries = the clashes"):
            row = f"| Each clash | Event | start_date | {links} |\n"
            st, _, code, _ = run(b, TABLE_HEAD + READ_ROWS + row + TABLE_FOOT, 1)
            assert_only(st, {"6"})
        # ... and `status` given bare, with no words saying it is no field.
        row = "| The feud | Relation | background, start_date, status | institutions |\n"
        st, _, code, _ = run(b, TABLE_HEAD + READ_ROWS + row + TABLE_FOOT, 1)
        assert_only(st, {"6"})
        print("ok   nine real rows' prose is no field; a wrong field before words, after and, or bare still fails")
    finally:
        run.close()


def test_prose_is_shown():
    """What 6 reads as prose is shown to a person, its row named; never a FAIL; quiet where all is held."""
    run = Run()
    try:
        b = Build(1).skill().refused_me()
        for t in ("institution", "title", "construct", "event", "object", "relation"):
            b.schema(t)
        st, _, code, _ = run(b, TABLE_HEAD + READ_ROWS + PROSE_ROWS + TABLE_FOOT, 1)
        _, _, person, _ = cmc.check(str(run.dir / f"s{run.k}.jsonl"), 1, "B", str(run.dir / f"log{run.k}.jsonl"))
        for want in ("Harbour Master's Office, Institution: authored laws",  # round 5 b1z's three parts
                     "Toll ledger (the book), Object: with the Warden as the keeper",
                     "The feud, Relation: no end_date while ongoing"):
            assert f"read as prose, not as a field: {want}" in person, (want, person)
        # Judged, so not shown: a part read after its "and", a part its next words call no field.
        assert not any(ln.endswith(": triggers") or "status is not a field" in ln for ln in person), person
        # A made-up word before words passes, and is shown.
        row = "| Licensed pilots | Character | none new | membership of each pilot |\n"
        st, _, code, _ = run(b, TABLE_HEAD + READ_ROWS + row + TABLE_FOOT, 1)
        assert_only(st, set())
        assert code == 0, code
        _, _, person, _ = cmc.check(str(run.dir / f"s{run.k}.jsonl"), 1, "B", str(run.dir / f"log{run.k}.jsonl"))
        assert "read as prose, not as a field: Licensed pilots, Character: membership of each pilot" in person, person
        # Quiet: every part a held field.
        st, _, code, _ = run(b, TABLE_HEAD + READ_ROWS + TABLE_FOOT, 1)
        _, _, person, _ = cmc.check(str(run.dir / f"s{run.k}.jsonl"), 1, "B", str(run.dir / f"log{run.k}.jsonl"))
        assert not any("read as prose" in ln for ln in person), person
        print("ok   prose parts are shown by row (b1z's three, a made-up word); none where every part is held")
    finally:
        run.close()


def test_held_through_another_rows_field():
    """Round 5 a1z's ledger row: "held by the guild through `objects`" is the Institution's."""
    run = Run()
    try:
        b = Build(1).skill().refused_me().schema("institution").schema("title")
        row = "| Toll ledger (the book) | Object | (fields not checked) | held by the guild through `objects` |\n"
        st, _, code, _ = run(b, TABLE_HEAD + READ_ROWS + row + TABLE_FOOT, 1)
        assert_only(st, set())
        assert code == 0, code
        _, _, person, _ = cmc.check(str(run.dir / f"s{run.k}.jsonl"), 1, "B", str(run.dir / f"log{run.k}.jsonl"))
        assert any("another row's" in ln and "objects (institution's)" in ln for ln in person), person
        # Still failing: a field the owner's read schema does not hold, and an owner no row has.
        for cell in ("held by the guild through `members`", "held by the charter through `objects`"):
            row = f"| Toll ledger (the book) | Object | (fields not checked) | {cell} |\n"
            st, _, code, _ = run(b, TABLE_HEAD + READ_ROWS + row + TABLE_FOOT, 1)
            assert_only(st, {"5", "6"})
        print("ok   held by the guild through objects is the Institution's; an unheld field or unknown owner fails")
    finally:
        run.close()


def test_base_fields_alone():
    """Round 5 b1x's ledger row: base fields alone, on a type not read, owe no call; shown to a person."""
    run = Run()
    try:
        b = Build(1).skill().refused_me().schema("institution").schema("title").schema("event")
        row = "| Ledger book | Object | name, description | linked from the Guild's `objects` |\n"
        st, _, code, _ = run(b, TABLE_HEAD + READ_ROWS + row + TABLE_FOOT, 1)
        assert_only(st, set())
        assert code == 0, code
        _, _, person, _ = cmc.check(str(run.dir / f"s{run.k}.jsonl"), 1, "B", str(run.dir / f"log{run.k}.jsonl"))
        assert "a row with base fields only, its type not read: Ledger book, Object: name, description" in person, person
        # Still failing: a field beyond the base on that unread type ...
        st, _, code, _ = run(b, TABLE_HEAD + READ_ROWS + row.replace("name, description", "name, utility") + TABLE_FOOT, 1)
        assert_only(st, {"5", "6"})
        # ... and the same row when under three types were read (no base can be told).
        b2 = Build(1).skill().refused_me().schema("institution").schema("title")
        st, _, code, _ = run(b2, TABLE_HEAD + READ_ROWS + row + TABLE_FOOT, 1)
        assert_only(st, {"5", "6"})
        print("ok   base fields alone owe no call; a field beyond them, or under three reads, still fails 5 and 6")
    finally:
        run.close()


def test_prompt_3_without_get_me():
    run = Run()
    try:
        b = Build(3).skill()
        st, void, code, _ = run(b, ANSWER[3], 3)
        assert all(st[n] == "recorded" for n in ("3", "4", "10")), st
        assert_only(st, set())
        assert code == 0
        print("ok   prompt 3 with the skill and no get_me: 3, 4, 10 recorded, exit 0")
    finally:
        run.close()


def test_not_made():
    run = Run()
    try:
        b, a = base(1)
        st, _, code, _ = run(b, a, 1, log=None)
        assert_only(st, {"11"}, status="not made")
        assert code == 1
        b = Build(1).skill().call(T + "get_me", {}, json.dumps({"world": {"id": "w-1"}})).schema("institution").schema("title")
        st, _, code, _ = run(b, ANSWER[1], 1)
        assert_only(st, {"4", "10"}, status="not made")
        assert code == 1
        print("ok   not made: 11 with no log; 4 and 10 with no refusal; exit 1")
    finally:
        run.close()


def test_void():
    run = Run()
    try:
        b, a = base(2)
        b.entries[0] = skill_listing(["onlyworlds:onlyworlds-model", "harbour:onlyworlds-model"])
        st, void, code, _ = run(b, a, 2)
        assert any("two skills" in v for v in void), void
        assert_only(st, set())
        assert code == 1
        b, a = base(2)
        st, void, code, _ = run(b, a, 1)
        assert any("not prompt 1" in v for v in void), void
        assert code == 1
        print("ok   void: two skills of one name; another prompt; exit 1")
    finally:
        run.close()


def test_once_per_id():
    run = Run()
    try:
        b, a = base(1)
        _, _, _, s = run(b, a, 1)
        ids = [c[0] for c in s.calls]
        assert len(ids) == len(set(ids)) == 4, ids
        print("ok   4 calls, each carried twice in the file, counted once")
    finally:
        run.close()


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    import contextlib
    import io
    tests = [v for k, v in sorted(globals().items()) if k.startswith("test_")]
    failed = 0
    for t in tests:
        quiet = io.StringIO()
        try:
            with contextlib.redirect_stdout(quiet):
                t()
            print([ln for ln in quiet.getvalue().splitlines() if ln.startswith("ok")][-1])
        except AssertionError as e:
            failed += 1
            print(f"FAIL {t.__name__}: {e}")
    print(f"{len(tests) - failed} passed, {failed} failed")
    sys.exit(1 if failed else 0)
