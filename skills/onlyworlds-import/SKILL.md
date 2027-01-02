---
name: onlyworlds-import
description: "Import notes, a manuscript, PDFs, a campaign bible, a wiki or old session notes into a structured world, once, or batch by batch into an existing world. Use when the user says 'import my notes', 'turn this book into a world', 'structure my lore', 'parse this', 'make a world folder from these files'. Writes a world folder Atlas opens, or reconciles into an existing world. Invents no fields; no account needed. An export from another worldbuilding app is carry's."
---

# OnlyWorlds Import

Turn existing material into structured world elements: the parse. The source is canon that already exists (a book, a bible, a module, a stack of notes); the job is to capture it faithfully. The repeating after-each-session update is the update skill, which uses this skill's extraction rules for anything new a session introduces.

Shared rules (identity, field kinds, propose-review-apply, checking your work) live in `knowledge/principles.md`.

## Quick Reference

| Situation | Approach |
|---|---|
| A short text (under ~2k words) | One pass; the extraction file doubles as the registry |
| Several documents | One document at a time, into a registry on disk |
| A novel, a module, a large corpus | A parse project: source inventory + world rules file, then document by document |
| Messy notes with contradictions | Parse what is decided; report the rest (Step 3) |
| PDFs | Read in page ranges; scanned pages need OCR first; report unreadable pages |
| Someone else's book, or history mixed with fiction | Your own words, a basis label per element, attribution (Step 2, sources) |
| No account | Output a world folder (opens in Atlas; Step 7 says which browsers) |
| The source marks something GM-only (a secret, a twist, a stat block) | `hidden: true` in that element's file (Step 3) |
| An existing world (folder or API) | Reconcile before writing (Step 5) |
| Campaigns or stories in a parsed world | Commit the parsed world as canon (never a folder linked to an account), branch per campaign (`knowledge/world-folder.md`, keeping history in git), then the update skill after each session |
| After each played session | The update skill |
| An export from World Anvil, LegendKeeper, Kanka, Campfire, CartoVox or Notion | The carry skill (Step 1) |
| Designing a system the text only implies | The model skill |

## Key Rules

1. **World-specific only.** "A sword" and "wolves" get no element; "a Voidsteel blade" and "the Marsh Saurians" do.
2. **Schema-strict.** Only fields listed under that type in `knowledge/schema-reference.md`; custom data goes in `x_<name>` fields (principles §4).
3. **Fields before elements.** A physical description is `physicality`, not a Trait called "Tall".
4. **Decompose.** One concept often needs several linked types (Step 3).
5. **A stub is cheap, a skip is forever.** Create an element for anything the source canonically introduces, even with only a name and a line. Ask "does the source introduce it?", never "is it important enough?"
6. **Revise, don't pile up.** When later material corrects an earlier reading, update the element and note it. When the world itself changes over time (a death, a new ruler, a city razed), follow the field's kind instead: replace current state, append a dated line to history, retire rather than delete (principles §4).
7. **Faithful to the source.** Keep tables, procedures, lists and numbers near-verbatim in the element's own text fields (a Law's `declaration`, a Construct's `rationale`); the summary goes in `description`. Where the source's words matter as a text of their own (a prophecy, a song, a rules block), give them a Narrative and put them in its `story`, the only type with that field. Someone else's published work is the exception: facts in your own words (Step 2, sources).
8. **Cite and log.** Every element's registry row carries a source pointer (chapter, section, page); to keep it in the world too, write it to `x_source`, never into `description` (a world that already holds the key, or a Charter's source rule, sets the form: principles §4). Naming a published work the world rests on is attribution, not a pointer, and readers should see it (Step 2, sources). Every report lists what was not extracted and why.
9. **Code keeps the books.** The registry, the id index, and the coverage table live in files, not in the model's memory (principles §2).
10. **Propose, then write.** Nothing is written into an existing world until the user has ruled on the change list. A new world folder is itself the proposal: write it, report, and let the user review it before anything builds on it.
11. **The source is only read.** An import never edits, moves, renames or deletes the user's notes or files.

## Instructions

### Step 1: Diagnose

Ask only what isn't visible: What are the sources (kind, count, size, order)? Where should the world live (nowhere yet, a folder, an account world)? What is it for (reference, running a game, writing, a tool)? Is the source one person's canon, or several that may disagree, and which wins a conflict? When is the world's "now" (the end of the last book, a chosen chapter, the start of a campaign)?

**Another app's export? Hand it to carry.** An export from another worldbuilding app (World Anvil, LegendKeeper, Kanka, Campfire, CartoVox, Notion), an `.owworld` file or a backup is already structured: the carry skill converts or unpacks it into a world folder, and nothing is re-read as text. If that folder then joins an existing world, it comes back here for Step 5, never a merge by name. Mixed material (an export plus loose notes) goes both ways: carry for the export, this skill for the notes.

An account world is reached through start's Connect an account (`../onlyworlds-start/SKILL.md`) first; without its local copy, Step 5 has nothing to reconcile against and the parse creates duplicates.

State the plan in one line and proceed; ask more only when the source is large and ambiguous.

### Step 2: Plan (skip for a short text)

**The source inventory.** A file listing every source with its size, reading order, and status (not read / extracted / checked). It becomes the coverage table in Step 6: a document that contributed nothing is visible, never silently skipped.

**The world rules file** (for anything bigger than a few documents). The schema says what the 22 types are; this file says how THIS world uses them. Keep it as `world-rules.md` in the root of the world folder, next to `world.json` (outside `elements/`), with the inventory and the registry, so all of them share the world's git history; the update skill and later parses read it first. The format's own files are `world.json` and `elements/`; these working files ride along beside them. Start it small and add to it as the parse makes decisions:
- **What counts as an element here**: the filter, with this world's examples ("a ship is an Object, the deck aboard it a Location", "a named spell is an Ability, a school of magic a Construct").
- **The taxonomy**: the supertype and subtype values this world uses, per type, so the same kind of thing is labelled the same way every time.
- **Naming**: how titles, aliases, epithets and translations are handled; when a descriptor ("the old man") becomes an element.
- **Conventions**: recurring shapes and how they are modeled (deaths, ranks, factions within factions).
- **Time**: the calendar and units, and the point in the source that counts as now. A date field holds one whole number in the world's time unit; a source date finer than the unit (a day in a world counted in years) goes in the text.
- **Open questions**: rulings not yet made.

Write a rule when the same call has come up twice. Stop changing the rules once a round of new material no longer breaks earlier output; from then on they can guide other hands (a helper agent, a later parse) without drifting. A helper agent takes documents that do not lean on each other's order (the pages of a wiki, not the chapters of a novel) and writes one thing: its own extraction file, links by name, a source pointer on every row. The registry, the ids and the world folder stay yours: you add its rows to the registry yourself, each through the identity check (Step 4). For a short text with no rules file: use the source's own words for names, and report any name you coin. For very large sources, a short **source map** per document first (cast, places, events, in order) makes the extraction faster and easier to check.

**Sources that are not one author's canon.**
- **Research is a source.** Histories, reference works and web pages go in the inventory like any document (for a web page, the date it was read) and are cited per element in `x_source`.
- **Mixed kinds of source** (history and a novel, published canon and the user's own additions): label each element's basis in an extension field such as `x_basis`, with values the world rules fix (`history`, `novel`, `history+novel`), so a reader and a script can tell them apart. A fact of the other kind inside an element says so in its sentence ("In the novel, ...").
- **Someone else's published work** (a novel, a module, a game's lore): capture facts in your own words, never copied passages. Quote only what must stay verbatim, briefly and attributed, in a Narrative's `story`. Check it by script: list every run of six or more words that an element's text shares with the source; each hit becomes an attributed quote or is rewritten.
- **Attribution goes where readers see it.** Name the work the world rests on in `world.json`'s `description`, and in the `description` of an element whose content follows one work closely ("after Gibbon's account of the fall of Rome"). Page and chapter pointers stay in `x_source`.
- **What it grew from**, written unasked, with no question and no line in the report: in a new world's `world.json`, `x_grew_from`, a list with one entry per source, `[{ "what": "a novel, The Time Machine", "by": "H. G. Wells, a person" }]`. `what` is a few words that stand alone, never a file name, a path or anything the source keeps private. `by` only when the source or the person names whose it is: never "the user", nor a name from the account or the computer. In a world that exists, the list goes on each element created from the new source instead, beside its `x_source`, and its row in the change list shows both; one made out of another element of that world has the entry `{ "at": "ow://character/<id>" }`, with nothing beside it.

### Step 3: Extract

Work one document at a time, a unit you can read whole (a chapter, or a book taken chapter by chapter), or in passes for a long single source (beings and places, then groups and things, then events and connections, then a sweep). Add every element to the **registry file**: name, type, aliases, id once minted, source pointer.

- **Type**: from the definitions in `knowledge/element-types.md`; for close calls, `knowledge/decision-trees.md`; for this world, the world rules file.
- **Decompose** what the text describes as one thing: a tradition practitioners learn is a Construct plus an Ability per technique; a ruled territory is a Zone plus an Institution; a treaty is a Law plus the Event of its signing; a kind of creature is a Species, a named one a Creature.
- **Link by name** at this stage (names become ids in Step 7). Only link what is stated or clearly implied. If a link field does not exist on one side, check the other side (the schema reference's Link Direction Summary shows who holds each link).
- **What lasts.** An element's own page holds what is true of it beyond the day. A cold, a bad mood, a swollen ankle or a sleepless night belongs to the Event it happened in (its `description`, or `consequences` when something came of it), also when you can date it; "she never forgives a debt" goes on her page.
- **Who knows of it.** An Event's `characters` are the people who were there, noticed it as it happened, or had a hand in it. Whoever is told of it later belongs to the Event of the telling; whoever is only talked about, remembered or awaited is named in the text and not linked.
- **When.** Every Event the source lets you date gets its `start_date` (and `end_date` when it lasts), also one you have to work out ("nine days before the fair"; the report gives the sum). Count in years, with a finer date in the text, unless the story runs by days, as most scenes and sessions do. Then the world counts in days (`time_basic_unit` "Day" in `world.json`): every date field and length is in days, what is known only to the year stands on that year's first day and says so in its text, and a Construct carries the calendar, so that a tool shows "14 Seed 212" and not 19335 (`knowledge/atlas-conventions.md`, Calendars, has the shape to copy). A world that exists keeps its unit, its day 0 and its calendar.
- **Told twice, one Event.** Before making an Event, look at those with the same people around the same day. Where two tellers in the story differ, its text keeps both, each with whose it is.
- **Not yet.** What is only announced (a feast to come, a visitor expected) or only may happen (a module's encounter, "if the players ...") is never written as having happened. It stands with whoever plans or awaits it, or on the Location where it waits; one with a date or details of its own may be an Event whose `description` opens with "Planned:" or "Possible:".
- **No summaries.** An arc the source doesn't name, a theme, "the story so far", or a heading that only divides the author's notes gets no element.
- **Tables**: read a table with its legend and its remarks column. A mark for "nothing known" (`?`, `-`, `tbd`, a `0` where nothing was counted) is an empty field, never a name or a number; a struck row is reported and not parsed.
- **Messy sources**: parse what the author decided ("going with", "this is canon now", plain statements); report brainstorming ("maybe", "what if", "???") separately. When sources contradict and the author never settled it, keep both versions for the user's ruling. The thing a question is about may still be an element even if its details are open.
- **Revise**: when a later passage changes an earlier element (a "battle" turns out to be a massacre), update the element and note it.
- **GM-only**: what the source marks GM-only (a secret, a twist, a stat block the players never see) goes `hidden: true` in the element's file, the folder format's `hidden` mark. The holder sees it; a published page and every member but the keepers and the member who made it do not.

### Step 4: Check

The structure check by script runs on the written folder (Step 7, read back); these are the checks it cannot see, and the way to work without it.

- **Schema, by type**: every field exists under that element's own type (a whole-file search passes `status` on Character because Creature has it). Known traps: `knowledge/common-errors.md`.
- **Links**: every name in a link field matches an element; create the missing one or drop the link.
- **Identity** (principles §3), within the parse and against any existing world: near-spellings, sound-alikes, the same person under a title and a name, two things sharing a name, a new element that duplicates the job of an existing one.
- **Events, one line each** (by script where there is a shell): name, `start_date`, the names linked. Read the list beside the source: for each name, the sentence that puts them in it (none: unlink it); for each empty day, whether the source gives one after all; for two lines with the same people around one day, whether they are one happening.
- **People, one line each**: every statement in their `physicality` and `mentality`. One that wouldn't hold next month moves to its Event.
- **Against the source, both ways.** A clean schema check says nothing about a wrong fact or a missed one.
  - *Numbers and names, by script*: list every number in the elements' text and date fields (not the `x_` keys), and every element name, that stands nowhere in the sources. A hit is a question, not a fault: most are the source's own value in another form (a number in words, a name in another case or with its title, a day count, which is compared as its calendar reads it). What is left is a value you worked out (report it with its sum), a name you coined (report it), or a fault (mend it). With no shell, do it by reading and say so (principles §2).
  - *Statements, by reading*: for about fifteen elements the script draws, spread over the types (every element of a short parse; with no shell, every Nth row of the registry), open the source again at the element's pointer and read the two side by side. A statement the source does not make, or two things made one that the world rules did not rule so, is mended, and its kind is looked for in the other elements of that type. The report names the elements read.
  - *What the source says*: take one section at random from a source already extracted and list what on it is not in the world (a stub counts as in).
  - Where a helper agent can be started, the two readings go to one that did not do the parse, with the sources, the elements, the registry and the world rules file, and without your reasons for any one element.
  - For large sources, also run a second independent pass and compare; the differences show where to read again.

### Step 5: Reconcile with an existing world

Skip for a new world: a world this parse is building stays new until the user has reviewed it or someone else has edited it; after that, every further document goes through this step. Otherwise, for a folder, index every `elements/*/*.json` by id and name; for an API world, use the local copy start's Connect an account keeps. Snapshot first (commit the folder in git unless it is linked to an account, or export an account world to a folder: `knowledge/world-folder.md`).

Write the change list in the same row format the update skill uses (`../onlyworlds-update/SKILL.md`), one line per change: **create** · **update** (in the field's own kind: replace a current-state field, append a dated line to a history field, never touch identity fields without a ruling) · **link** · **no change** (with a short reason) · **flag** (conflicts and identity questions, with both versions). A name match is a candidate until type plus one anchor (place, holder, role) agree. Then stop: the user rules on the list, and only approved rows are applied. In a folder, apply them per the world-folder writer rules (in a folder linked to an account, each edited file gets a fresh `local_updated_at`).

### Step 6: Report

- **Coverage**: per source, what it contributed (counts by type), and anything unreadable.
- **Not extracted**: generic things, speculation, connections no schema field can hold (schema-gap candidates).
- **Judgment calls**: type decisions at close boundaries, with reasons; rules added to the world rules file.
- **Conflicts and low-confidence elements.**

### Step 7: Output

1. **Resolve names to ids.** Mint a UUID per new element (v7 recommended). Resolve every link name to an id, searching only the link's target type. A name with no match, or more than one, goes back to the user; never guess.
2. **Write**:
   - **World folder** (the default, no account needed): `world.json`, with what the world grew from (Step 2), + one file per element, per `knowledge/world-folder.md`. It opens in Atlas; folder mode needs a Chromium browser, and in Firefox or Safari Atlas opens the world as one `.owworld` file (the carry skill makes it).
   - **Account world**: a new world bound for an account is a world folder first: written, put through the folder check (3 below) and reviewed by the user (Key Rule 10), and only then sent up, by the carry skill's road for a new folder (`../onlyworlds-carry/SKILL.md`, its table). Into an account world that exists, new elements go through develop's Bulk Upload (`../onlyworlds-develop/references/writing.md`); an existing element is updated by PATCH or the links route, never resent in a batch (Bulk Upload says why).
   - **Grouped JSON with names** is only a review form; it is not uploadable as is.
3. **Read back** what landed and compare it with the approved change list, or for a new folder with the extraction file (principles §5). A world folder's read-back starts with schema-dist's folder check through the Python package, `python -m onlyworlds.lint <folder>` after `pip install onlyworlds` (how, and the clone when pip is not there: `knowledge/world-folder.md`, the check paragraph), never a checker found on the disk. It catches invented fields, unresolved or mistyped links and wrong value shapes in one pass, and its last line is the count it checked.

## Example (Hyperion, the opening pages)

Source: the Consul, on his ship, receives a fatline message from Meina Gladstone on Tau Ceti Center: he has been chosen by the Church of the Shrike for the Shrike Pilgrimage, because the Time Tombs on Hyperion show signs of opening.

| Extracted | Type | Why |
|---|---|---|
| The Consul | Character | named only by his office |
| Consul | Title, held by the Consul | the office is its own element |
| The Consul's ship | Object, and a Location aboard it linked to the ship | he lives aboard: `Character.location` points at the Location |
| Meina Gladstone | Character | |
| The Hegemony | Institution + Zone (its territory, "the Web") | a ruled territory: the power and its ground |
| Tau Ceti Center | Location | |
| Church of the Shrike | Institution | |
| The Shrike Pilgrimage | Collective (the seven chosen) + Event (the journey) | one phrase, two things |
| The Time Tombs | Location | the condition they are in (opening) goes in the description, dated |
| Fatline | Construct | a technology, not a physical object |

A ship is an Object (it is made, owned, sunk) and the place aboard it is a Location linked to it; Hyperion as published keeps the ship as the Object the Steinway's `parent_object` names. The Steinway and the Rachmaninov prelude are a choice: extracted when the world keeps a ship's fittings, as Hyperion does (the Steinway an Object inside the ship, the prelude a Construct), left out when it does not; the world rules file records which. Not extracted: the glass of Scotch (generic). Stubbed: the Shrike, as a Creature for now (named and feared, nature not yet given); its type is a judgment call listed in the report. The report also gives the counts by type, the registry's source pointer for every row (the opening pages), the folder check's count line, and the credit: `world.json`'s description names the novel the world rests on.

## The answer says

Whatever else it holds, the answer to a request through this skill carries these lines; a line that does not apply is said not to apply, never left out silently.

- Coverage per source: counts by type, and anything unreadable (Step 6).
- What was not extracted, and why (Step 6; Key Rule 8).
- Judgment calls with their reasons, conflicts and low-confidence elements, and any name you coined (Step 6; Step 2).
- A source pointer for every element, in the registry (Key Rule 8).
- The credit to a published work the world rests on, and where it was written (Step 2, sources).
- Into an existing world, the change list, and nothing applied before the user rules (Step 5).
- The source check: the numbers and names found in no source and what each was, which elements were read against their source and what was wrong, and what the random section held that the world did not (Step 4).
- The folder check's count line (Step 7, 3); what else was checked and how (principles §5).

## References

- `knowledge/common-errors.md`: invented fields and other traps
- `knowledge/schema-reference.md` · `knowledge/element-types.md` · `knowledge/decision-trees.md` · `knowledge/world-folder.md` · `knowledge/atlas-conventions.md` (when the user will write or keep knowledge entries in Atlas; opening a folder in Atlas does not need it)
- The update skill (the after-each-session loop) · the model skill (systems the text only implies) · read's links report (`../onlyworlds-read/SKILL.md`) (enriching links in an existing world) · the carry skill (another app's export, an `.owworld`) · develop's Bulk Upload (`../onlyworlds-develop/references/writing.md`) (sending a new world up)
