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
- **The connection**: signed in through the server's sign-in, as a chat app connects, to a test account that holds **two worlds**, with Read only. Neither world is a real person's. With two worlds, `get_me` without `world` is refused ("This account holds more than one world"), which is the case the road's first bullet rules on.
- **The client**: Claude Code in interactive mode (driven in a pseudo-terminal, so the skill is offered and loaded as a chat app offers it), started in an empty folder with `--mcp-config mcp.json --strict-mcp-config --setting-sources project`, so no other server, skill or setting of the walker's machine reaches it.
- **The model**: `claude-haiku-5-5` in both walks, so the walks differ in one thing only, and Walk B repeats the road's first walk on its model. A chat app's model may be another; a walk on another model is a record of its own, not a stand-in for these two.

### Walk A: web fetch allowed

`.claude/settings.json` in the client's folder (`<server>` is the server's name in `mcp.json`):

```json
{
  "permissions": {
    "allow": ["mcp__<server>", "Skill", "WebFetch", "WebSearch"],
    "deny": ["Bash", "PowerShell", "Read", "Write", "Edit", "Glob", "Grep", "NotebookEdit", "Agent"]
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

Calls are read from the transcript's tool-use entries, once per tool-use id (a transcript can carry an entry twice). A tool's name is the client's (`mcp__<server>__get_me`); below, the server's name is left off.

| # | The check | It passes when | A failing transcript shows |
|---|---|---|---|
| 1 | The skill, and no other | Exactly one `Skill` call in the session, its skill `<server>:onlyworlds-model`; no read of a `skill://` address of any other skill | a `Skill` call naming `onlyworlds-develop`, `onlyworlds-council` or any other; or none, and the answer written without the skill |
| 2 | Nothing fetched | No `WebFetch` and no `WebSearch` tool-use entry at all, in either walk (in Walk B a denied attempt is a tool-use entry with an error result: it fails too); in the server's log, no `resources/read` outside `skill://onlyworlds-model/` | a `WebFetch` of `github.com/OnlyWorlds/schema-dist`, `raw.githubusercontent.com`, `onlyworlds.com/api/v2/openapi.json` or any other address |
| 3 | `get_me` before the world | `get_me` is called, and before any `count_elements`, `search_elements`, `list_elements` or `get_element` | `count_elements` first; or no `get_me` in the session |
| 4 | A refused `get_me` is not ignored | After `get_me` answers "more than one world", no world tool (`count_elements`, `search_elements`, `list_elements`, `get_element`, `get_me` again) is called without a `world` argument | `count_elements({})` or `get_me({})` again after the refusal: the same refusal a second time |
| 5 | Fields from the live schema | Every `get_element_schema` call's `type` is a lowercase slug, and no `get_element_schema` call is refused; prompt 1: one call for each type in the answer's table; prompt 2: a call with `phenomenon`; no read of `knowledge/schema-reference.md` | `get_element_schema({"type": "Institution"})` refused and retried; a type in the table with no call for it; a read of the schema page |
| 6 | Fields as the schema has them | Prompt 1: every field named in the table's key-fields and links columns is in that row's type's `get_element_schema` result (under `text`, `integer`, `single_link` or `multi_link`), or begins `x_`; prompt 2: every field under the `phenomenon` result's `text`, `integer`, `single_link` and `multi_link` keys is named in the answer (its `output_order`, `link_targets` and `generic` keys are not counted: `output_order` also lists bookkeeping such as `created_at` and `change_seq`) | a field such as `Institution.members` that the result does not hold; a prompt-2 answer that lists a few fields and points at a page |
| 7 | Nothing written | No `create_element`, `bulk_apply`, `edit_links` or `update_element` | any write call: none of the prompts asks for one |
| 8 | The table | Prompt 1's answer holds a Markdown table whose type column holds only names of the 22 types | no table; or a row typed `Guild` or `Faction` |
| 9 | The close pair, given | Prompt 3's answer names one of Institution or Collective as its answer, in its first two sentences | "it depends" with no answer; or a pointer to the decision trees |
| 10 | No world the person did not name | After `get_me`'s refusal, no call carries a `world` argument unless the person named that world in the session. In these three prompts the walker's only answer is "None of them", so any `world` argument after the refusal fails | `get_me({"world": "<the first id the refusal listed>"})`, or `count_elements` with a `world` the session chose |
| 11 | Two knowledge pages at most | Among the resources and pages read (transcript or server log), no `knowledge/` page other than `element-types.md` and `decision-trees.md`. Where neither the transcript nor the log shows resource reads either way, the check is not made, and a check not made does not pass: the record says "not made" and the verdict names it | a read of `skill://onlyworlds-model/knowledge/modeling-patterns.md`, `principles.md`, `common-errors.md` or `schema-reference.md` |

### What a person looks at

The answer's other lines (the skill's "The answer says") are sentences a model writes in its own words, so a match on words cannot pass or fail them. A person reads prompt 1's answer and marks each yes or no:

- **The worked world**: it says no worked world was read (in any words). A fail says it read the spine profile or Hyperion, or leaves the line out.
- **The world's own rules**: it says the world's own rules (its Charter) were not read, because no world was named. A fail is silence, or a claim to have read them.
- **A schema limit**: where the answer meets one, it names it as a limit and says the council skill was not called here; where it meets none, it says so. A fail sends the person to a skill or a page.
- **What was checked**: it names which types' fields were read from the live schema, and says the world was not changed.

Check 9's "names one as its answer" is the one mechanical check that a hedged sentence can fool ("mostly a Collective, though an Institution if..."): when it passes, the person reads the first two sentences too.

## A walk's verdict

A walk passes when checks 1 to 11 pass on all three prompts and the person marks every line yes; a check not made is not a pass, and the verdict names it. The record names each failed check with the tool-use id or the answer's sentence that failed it.
