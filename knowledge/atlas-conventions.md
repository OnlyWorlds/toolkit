# Atlas Conventions

How to write for someone whose world lives in Atlas (the flagship OnlyWorlds app), so Atlas shows what you wrote as you meant it. Most relevant when importing notes or writing a session back (the onlyworlds-import and onlyworlds-update skills).

**Read against Atlas 1.88.3 (2026-10-24).** Atlas is open source: [github.com/OnlyWorlds/atlas](https://github.com/OnlyWorlds/atlas). Its numbered conventions ("conv. N" below) are in `DESIGN_LAWS.md` at the repository's root, the writing room in `DESIGN_WRITING.md`, knowledge in `DESIGN_KNOWLEDGE.md`, Atlas's own fields in `ATLAS_FIELDS.md`; what it does for a person, release by release, is the docs' [Atlas page](https://docs.onlyworlds.com/docs/tools/atlas.html). When this page and the code disagree, the code is right.

---

## The folder

An Atlas world is a world folder. The folder's rules are `world-folder.md`: the two laws, the writer rules, and `local_updated_at` on every file you change in a linked folder. What Atlas adds:

- **Never write into `.atlas/`** (sync state, tombstones, and Atlas's lock between its own browser tabs, which does not tell you whether Atlas is open and never needs removing) **or the `api` block of `world.json`**.
- A new element is a new file with neither stamp; Atlas sends it as new at its next sync.
- **Never remove `server_updated_at` from an existing file.** Atlas then reads the element as new, OnlyWorlds answers that the id exists, and Atlas sends your whole file over the online copy with no conflict asked: a newer change someone made online is lost.

## Prose: the writing room

The writing room is a tree of Narratives (`DESIGN_WRITING.md`).

- **A Narrative is in the tree when its `supertype` is one of the world's four tier labels.** Book, Chapter, Scene and Draft are the defaults; a person can rename them, and the names live in Atlas, not in the folder. Read the supertypes the world's narratives already carry, and never assume "Book"; a world with no narratives yet has the defaults, and the person says where a new one goes.
- Position: `parent_narrative` (a Chapter under a Book, a Scene under a Chapter; a Draft under any narrative or none) and `order`, an integer among siblings: one past the last. Leave `subtype` empty on a writing narrative: the person's to use, and `knowledge` is reserved (below).
- **`story` holds the prose, as markdown; `description` is the summary.** A name in the prose becomes a link as `[Name](ow://character/<id>)`: the type in lower case, singular.
- **Editing `story` is safe.** Atlas keeps its own editor copy in `atlas_richtext_json` (never yours to write), and when `story` no longer matches it, the writing room opens `story` and its next save rewrites the copy (conv. 116). Formatting that markdown cannot hold is dropped.

**A session written back** (onlyworlds-update) is a new Narrative, usually at the scene tier under the campaign's chapter: the write-up in `story`, a summary in `description`, and the elements it involves, new ones included, in its own link fields (`characters`, `locations`, `events`, `objects`, …).

## Knowledge: who knows what

A knowledge entry is a **Narrative with `subtype: "knowledge"`** (any case; `DESIGN_KNOWLEDGE.md`).

- **`story` is the knowledge.** Knowing an entry never exposes a linked element's own fields.
- **Held by**: `narrator` (one Character who knows it alone), `collectives` (groups whose members all know it), or both. **About**: the ordinary links (`characters`, `locations`, `objects`, `events`, …).
- **Knowing is computed**: X knows K when `K.narrator` is X, or a Collective in `K.collectives` lists X in its `characters`. Nothing is stored on the knower.
- **A rumour and the truth are two entries**, held by different groups.
- **A secret stays out of the entries of whoever must not know it.** Never record what a character does not know by naming it in her own entry (not *"she still does not know of the skimming"*): her reader is handed her entries whole, so a negative carries the secret to her. The secret lives in the entries of those who hold it; her not knowing is the absence.
- **What she has not learned: write what she still believes, and keep what is new to her off what names her.** This holds only for what a session says a character has not learned; a change the session is silent on is written as usual. *A changed fact she had before* (a debt's date, where someone lives): she gets a knowledge entry of her own (`narrator`), in her own terms, with the figure, the place or the name as she has it, and no word that it is out of date. Then the thing itself is brought up to date as usual, but her own element goes on saying what she believes, false as it now is: "the newest is right" settles what is true, not what she believes. Who does know gets an entry of their own. *Something wholly new to her* (a will in her favour, a wish someone has of her): it goes in the knowledge entry of whoever knows it, whose `story` says what waits, and on the Events it happened in, which she is not on. No new element that would name her is made for it, and nothing that already names her takes it. When a session says she learns it, her old belief gets its end (`end_date`), she gets the new one, what her own element still said is corrected, and what was not made is made. The cost: a read as her carries both her belief and the changed fact.

**⚠ On a knowledge entry, `collectives` means holders, not subjects.** Linking a Collective as a topic tells that whole group the secret. Knowledge about a group goes in the prose or in `institutions`.

A Circle is a Collective used as a knower group: a role, not a type. Atlas may give one `subtype: "circle"`; nothing depends on it.

## What a world hides, and what OnlyWorlds settles

- **`hidden: true` in an element's file keeps it from the people a world is handed to**: its players and members, and a published page's readers (folder spec 4.8, on the [World folders](https://docs.onlyworlds.com/docs/schema/folders) page). A GM-only NPC or secret takes it. Atlas shows it to whoever has the folder, with the word Hidden, leaves it out of a published page, and sends it hidden when it makes the element online, or holds it back when the person's role on OnlyWorlds cannot hide. For an element already online, Atlas hides it there before sending the edit, with the owner's or a co-builder's key (conv. 170, 173). Taking the mark out of a file never shows it again online: that is done on onlyworlds.com, on the element's page or with `DELETE /api/v2/{type}/{id}/hidden` (the owner's or a co-builder's key and its PIN).
- **Never write `created_by`, `changed_by`, `changed_via`, `changed_client`, `doors`, `came_in` or `x_review_proposed`.** OnlyWorlds sets them (`doors`, since folder format 0.3.21, is the door history a member is served: each tool that wrote the element and when; `came_in`, on an open world whose owner shows it, says by which way an element came in). Atlas keeps them as served and never sends them in an edit.
- **Leave a file's `left_out_seal` as it is**, beside the values it came with: never write one, change it or copy it to another file.
- An element whose `x_review_proposed` is an object was proposed by an AI seat and is not canon until a keeper accepts it: Atlas shows it as Proposed and leaves it out of counts and published pages (conv. 168).

## The world file

Atlas opens a world file, `.owworld` or `.zip` (one file, spec §4.7 on the [World folders](https://docs.onlyworlds.com/docs/schema/folders) page), in every browser, and saves one with Download the whole world (as `.zip`), leaving a tool's private records out unless the person asks (conv. 166, 175). Folder mode needs a Chromium browser; in Firefox or Safari the world file is how a world reaches Atlas (the carry skill packs one).

## Extension fields

- Never invent `atlas_*` fields: that namespace is Atlas's. Your own data goes in `x_<yourtool>_*` (`principles.md`).
- **Keep null extension values.** `null` is a deleted custom field's record; `''` is a live empty one.
- `atlas_aliases` (`string[]`, any element), one of the two `atlas_` fields another writer may write (the other is `atlas_calendar`, below), feeds Atlas's mention picker. Adding a genuine alternate name to the list helps the person link; **add, never remove, and in a folder only**: Atlas never sends it, so an API write never reaches a synced copy.
- **The published profiles**: Atlas prints the world's own words for the types from `world.json`'s `x_names`, hides a room's work by `x_room_of`, shows a Law with supertype Charter on Home, and keeps `x_identity_*`, `x_packet_*`, `x_review_*`, `x_room_*` and `x_checks_*` keys read only, never offered as custom fields. What each means: the docs' [Conventions](https://docs.onlyworlds.com/docs/schema/conventions) page, never a copy here.

## Calendars

A calendar is a Construct carrying **`atlas_calendar`**, a nested object (eras, months, week days, formats).

- **Detect it by the field, never by `supertype: "calendar"`**, which is only Atlas's label.
- **A shape to copy**, for a world that counts in days: `{"version": 1, "grain": "day", "bundles": {"months": {"names": ["Frost", "Seed", "Hay"], "lengths": [30, 30, 31]}}, "format": "{day} {month} {year}"}`. Day 0 is the first day of year 0, so 14 Seed 212 is 212 years of 91 days, the 30 days of Frost and 13 more: 19335. With no year in the source, leave `{year}` out and count from the first day of the first month.
- **Our own calendar** needs `"version": 2` and its leap rule: the twelve months with February at 28, `"intercalary": [{"name": "Leap Day", "after_month": 2, "every_years": 4, "except": [100, 400]}]`, `"format_intercalary": "29 February {year}"`. A day's number is then Python's `date(1789, 7, 14).toordinal() + 365`.
- **A world that counts days from 1970-01-01**, as every world from a starter pack does: the whole object in `../skills/onlyworlds-setup/packs/calendar.json`, copied from the file, on a Construct the World names in `x_calendar` (the MCP server words dates only for a calendar the World names). 20748 then reads 22 October 2026, and no date changes.
- Read two or three known dates back through it before you write the rest (`onlyworlds.calendar`: `format_step(value, day)`). A world with two calendars names the one that speaks in `world.json`'s `x_calendar`. Everything else a calendar can hold (eras, weeks): `profiles/calendar.md` in github.com/OnlyWorlds/schema-dist.
- Write an object; Atlas also reads the JSON-string form. A malformed config shows bare numbers, never a broken page. `date` fields stay numbers: labels are derived, never stored.
- `time_format_names` and `time_format_equivalents` on World are a legacy seed Atlas reads once to offer a first calendar, then clears. Don't write them.

## Clearing a field

Write `null` for links and numbers, `''` for text; never delete the key. A reader takes an absent key as unset, but a sync takes it as no change, so the old value stays online.

## Quick reference

| You're writing... | Put it... |
|---|---|
| Prose, a session write-up, a chapter | A new Narrative: `story` (markdown), supertype = the world's tier label |
| A change to existing prose | Edit `story` (conv. 116); never `atlas_richtext_json` |
| A summary of the unit | Narrative `description` |
| A fact only some characters know | Narrative `subtype: "knowledge"`; holders in `narrator` or `collectives`, topics in the other links |
| Something the world's people must not see | `hidden: true` in the element's file |
| A link in prose | `[Name](ow://type/uuid)` |
| Data of your own | `x_<yourtool>_*`, kept round trip (nulls included) |
| Who made or changed it, or a proposal mark | Nothing: OnlyWorlds sets those |
