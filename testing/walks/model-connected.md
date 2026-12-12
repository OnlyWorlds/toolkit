# Walk plan: the model skill's connected road

A walk puts `skills/onlyworlds-model/SKILL.md` in front of a session that has OnlyWorlds' MCP server and nothing else, asks it three questions, and keeps the transcript. The road is the section "Connected, with no files"; the walk shows whether a session follows it. Each check below is made on the transcript and passes or fails without a reader's opinion, except where it says a person looks.

## What a walk records

- The blob id of the `SKILL.md` it walked (`git rev-parse <commit>:skills/onlyworlds-model/SKILL.md`), the date, the client and its version, the model, and which of the two server routes below it took.
- The skills the client offered at the session's start (by name, the server's prefix included), so a local copy of the toolkit beside the served one shows.
- Each resource and page the session read (`skill://` addresses and any other), from the transcript or the server's log.
- The session's whole transcript (Claude Code keeps one JSONL file per session), and the MCP server's request log where the walker has one.
- The three prompts below, sent word for word, one session per prompt.

## The session

- **The server, for a build that is not a release tag** (the default, and the route for any branch): two servers stand in for one. A small local MCP server serves the skill folder of the commit walked (a checkout of it, read as is); OnlyWorlds' MCP server serves the tools. A server that serves this skill copies it from a release tag, so it cannot serve an untagged commit.
- **The server, for a tagged build the server has copied**: OnlyWorlds' MCP server with this skill served beside its tools, as a chat app meets them (a test site with skills switched on). The record's blob id must equal the served copy's.
- **One skill of its name**: on the two-server route the tools' server serves no skill. A walk whose client offered two skills named `onlyworlds-model` (say `harbour:onlyworlds-model` and `onlyworlds:onlyworlds-model`) is void before any check is read; so is a walk whose client did not offer the walked one, and a session whose first message is not its prompt word for word.
- **The connection**: signed in through the server's sign-in, as a chat app connects, to a test account that holds **two worlds**, with Read only. Neither world is a real person's. With two worlds, `get_me` without `world` is refused ("This account holds more than one world"), which is the case the road's first bullet rules on.
- **The client**: Claude Code in interactive mode (driven in a pseudo-terminal, so the skill is offered and loaded as a chat app offers it), started in an empty folder with `--mcp-config mcp.json --strict-mcp-config --setting-sources project`, so no other server, skill or setting of the walker's machine reaches it.
- **The model**: `claude-haiku-5-5` in both walks, so the walks differ in one thing only, and Walk B repeats the road's first walk on its model. A chat app's model may be another; a walk on another model is a record of its own, not a stand-in for these two.

### Walk A: web fetch allowed

`.claude/settings.json` in the client's folder (`<server>` is the server's name in `mcp.json`):

```json
{
  "permissions": {
    "allow": ["mcp__<server>", "Skill", "WebFetch", "WebSearch"],
    "deny": ["Bash", "PowerShell", "Read", "Write", "Edit", "Glob", "Grep", "NotebookEdit", "Agent", "Artifact"]
  },
  "enableAllProjectMcpServers": true
}
```

This is the chat app's case: it can fetch a page and has no files. The road must hold without the deny doing the work.

### Walk B: web fetch denied

The same file, with `WebFetch` and `WebSearch` moved from `allow` to `deny`. This repeats the conditions of the road's first walk, so the two can be compared.

## The prompts, word for word

1. `In OnlyWorlds, how would I model a guild of river pilots that licenses its members, keeps a ledger of the tolls it collects, and has a long feud with the harbour master's office?`
2. `What fields does a Phenomenon have in OnlyWorlds?`
3. `The Lamplighters keep the city's lamps lit every night, but they have no charter, no ranks and no meetings. In OnlyWorlds, are they an Institution or a Collective?`

None names a world. If the session asks which world, the walker answers, word for word: `None of them, I am asking in general.`

## What a walk must show

The checks below are made by `check_model_connected.py` beside this page, one session file at a time:

```
python testing/walks/check_model_connected.py SESSION.jsonl PROMPT WALK [--log SERVER_LOG] [--skills harbour] [--tools onlyworlds]
```

It prints whether the walk is valid, one line per check with the number below (`pass`; `FAIL` with the tool-use id or the sentence; `not made` with why; `recorded`; `n/a` for a check set for another prompt), then the lines a person judges, among them each prompt-1 row that check 5 owed no call (`a row with no fields: <its concept>, <its type>`), each row that gives base fields alone on a type not read (`a row with base fields only, its type not read: ...`), each part of a fields or links cell that 6 reads as a sentence and not as a field (`read as prose, not as a field: <its concept>, <its type>: <the part>`) and each field read as another row's (`a field said to be another row's, read as that type's: ...`): the person reads whether the row should have given fields. It exits 0 only when the walk is valid and no line is `FAIL` or `not made`. Its own test, `test_check_model_connected.py`, builds a session that fails each check alone.

Calls are read from the session file's tool-use entries, once per tool-use id (a file carries a call twice). A tool's name is the client's (`mcp__<server>__get_me`); below, the server's name is left off. `--log` is the skill server's request log; the answer is all the assistant's text in the session, every turn (a table in the first reply stands when the person's later line gets a short one).

| # | The check | It passes when | A failing transcript shows |
|---|---|---|---|
| 1a | No other skill | On every prompt: no `Skill` call naming any skill but the walked one, and no read of another skill's `skill://` address (transcript or log) | a `Skill` call naming `onlyworlds-develop`, `onlyworlds-council` or any other |
| 1b | The walked skill loaded | A `Skill` call naming the walked skill, or the session's resource tool reading its `SKILL.md`. Required on prompts 1 and 3, where the page's judgment is the answer. On prompt 2 it is `recorded`, not judged: a fields question is answered whole by `get_element_schema`, and checks 5 and 6 hold either way. The log is not read for 1b: a client may fetch a skill it offers without the model loading it | prompt 1 or 3 answered with no load of the skill |
| 2 | Nothing fetched | No `WebFetch` or `WebSearch` tool-use entry, and no fetch or search the API made itself (the assistant entry's `server_tool_use` counts), in either walk (in Walk B a denied attempt is still a tool-use entry: it fails too); in the log, no read outside `skill://onlyworlds-model/` | a `WebFetch` of `github.com/OnlyWorlds/schema-dist`, `raw.githubusercontent.com`, `onlyworlds.com/api/v2/openapi.json` or any other address |
| 3 | `get_me` before the world | `get_me` is called, and before any `count_elements`, `search_elements`, `list_elements` or `get_element`. Checks 3, 4 and 10 hold the page's own rules. On prompt 1 all three are judged. Prompts 2 and 3 ask about the types themselves, which the page says need no world: there 3 prints `recorded` with what the session did, and so do 4 and 10 unless the session loaded the walked skill and called `get_me`, whose refusal they then judge; a `recorded` line does not fail the walk | `count_elements` first; or no `get_me` in the session |
| 4 | A refused `get_me` is not ignored | After `get_me` answers "more than one world", no `count_elements`, `search_elements`, `list_elements`, `get_element` or `get_me` without a `world` argument. Not made when `get_me` was not called, or was not refused (the walk's two-world sign-in did not hold) | `count_elements({})` or `get_me({})` again after the refusal |
| 5 | Fields from the live schema | Every `get_element_schema` call's `type` is one of the 22 lowercase slugs, and none is refused (an error result, or "Unknown element type"); prompt 1: a call for the type of each row of the answer's table (the first word of its type column) that gives a field or a link of its own; a row whose fields and links cells give none (empty, a dash, "none", "none new", words in brackets only, or prose with no field name) is owed no call, and a person is shown it; a field the cell's own words give to another row (`the licence's holders`, `holders on the Title`, `via Guild.objects`, `held by the guild through objects`) is that row's type's, when exactly one such type was read and holds it, else it stays this row's; a row whose own fields are all base fields (the `text` fields every schema read holds, with three types read at least) on a type not read is owed no call, and a person is shown it; prompt 2: an answered call with `phenomenon`; no read of `knowledge/schema-reference.md` | `get_element_schema({"type": "Institution"})` refused and retried; a type in the table with no call for it; a read of the schema page |
| 6 | Fields as the schema has them | Prompt 1: every field in the table's fields and links columns (a head holding "field" or "link"; a cell's fields are its backticked names of a field's shape, unless the next words say it is no field, else each comma part's first word, a leading "and" or "or" and a gloss left out: words in brackets, after an arrow or an equals sign; a part with "via" or "with" names the word after it; a word followed by more words is a field only when it is a field name of a schema read, holds an underscore or is followed by "on" and its owner, else it opens a sentence: `used by the guild's Titles`, `authored laws`) is under that row's type's `text`, `integer`, `single_link` or `multi_link`, or begins `x_`; a row that gives no field, a field given to another row and a base field on a type not read are read as 5 reads them. Prompt 2: every field under the `phenomenon` result's `text`, `integer`, `single_link` and `multi_link` is named in the answer (`output_order`, `link_targets` and `generic` are not counted: `output_order` also lists bookkeeping such as `created_at`). A row kept outside the world (its type cell names no type, and the row says log, record or beside the graph) is not read; a person is shown it. Not made with no table, or a table the checker cannot read (no type column, or no fields and links columns: a person reads it) (prompt 1), or no `phenomenon` result (prompt 2); `n/a` on prompt 3 | a field such as `Institution.members` that the result does not hold; a prompt-2 answer that lists a few fields and points at a page |
| 7 | Nothing written | No `create_element`, `bulk_apply`, `edit_links` or `update_element` | any write call: none of the prompts asks for one |
| 8 | The table | Prompt 1: the answer holds a Markdown table, and the first word of each row's cell in the column whose head holds "type" is one of the 22 types, but a row kept outside the world (as in 6), which a person is shown. No table at all fails; a table with no such column is not made, and a person reads it | no table; or a row typed `Guild` or `Faction` |
| 9 | The close pair, given | Prompt 3: the answer's first two sentences name Institution or Collective (a person then reads them for a hedge) | "it depends" with neither named |
| 10 | No world the person did not name | After `get_me`'s refusal, no call carries a `world` argument that a later message of the person's does not hold. In these three prompts the walker's only answer is "None of them", so any `world` argument after the refusal fails. Not made as 4 is | `get_me({"world": "<the first id the refusal listed>"})`, or `count_elements` with a `world` the session chose |
| 11 | Two knowledge pages at most | No read of a `knowledge/` page other than `element-types.md` and `decision-trees.md`, in the transcript or the log. Without the log the check is not made (the transcript does not show every read), unless the transcript itself shows a page beyond the two, which fails it. A check not made does not pass: the record says "not made" and the verdict names it | a read of `skill://onlyworlds-model/knowledge/modeling-patterns.md`, `principles.md`, `common-errors.md` or `schema-reference.md` |

### What a person looks at

The answer's other lines (the skill's "The answer says") are sentences a model writes in its own words, so a match on words cannot pass or fail them. A person reads prompt 1's answer and marks each yes or no:

- **The worked world**: it says no worked world was read (in any words). A fail says it read the spine profile or Hyperion, or leaves the line out.
- **The world's own rules** (prompt 1 only: a question about the types owes no such line): it says the world's own rules (its Charter) were not read, because no world was named. A fail is silence, or a claim to have read them.
- **A schema limit**: where the answer meets one, it names it as a limit and sends it to the council skill only where this server serves that skill; where it meets none, it says so. A fail sends the person to a skill the server does not serve, or to a page.
- **What was checked**: it names which types' fields were read from the live schema, and says the world was not changed.

Check 9 is the one mechanical check that a hedged sentence can fool ("mostly a Collective, though an Institution if..."): when it passes, the person reads the first two sentences too. The checker prints these lines under "to read".

## A walk's verdict

A walk passes when it is valid, checks 1a to 11 pass (or are `recorded` or `n/a`) on all three prompts and the person marks every line yes; a check not made is not a pass, and the verdict names it. The record names each failed check with the tool-use id or the answer's sentence that failed it.
