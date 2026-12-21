---
name: onlyworlds-setup
description: "Set up a world for a company, a team, an AI's own home, a council or board, or a software project, from a starter pack: house rules, a world skill for the AIs, a seed, the invites. Use when the user says 'set up a world for work', 'a shared knowledge base for our agents', 'invite my AI', 'a home for my AI'."
---

# OnlyWorlds Setup

Set up a world for work, not fiction: a company's shared knowledge base for its AI agents, an AI's own home, a council's record, a workshop's room, a software project's context. A short interview chooses a **starter pack**; the pack decides the shape; the user's answers fill it. Nothing is invented: a seed row nobody answered is left out and named.

Every pack lands the same four things: a **charter** (one Law with supertype `Charter`: the house rules every agent reads first), a **world skill** (one Object with supertype `Skill`: how an agent reaches the world, copied to where a harness reads it), a **seed** (the first elements, with the pack's supertypes doing the job a company's own types would), and the **invites** to make (a person link for each human, a seat for each AI). The two team packs, `company` and `software-project`, land four skills under the world's own prefix: `<prefix>-start` (the world skill: arrive), `<prefix>-design` (think a design through with a person), `<prefix>-work` (find what is open and do it; the keeper's AI completes the reports there) and `<prefix>-report` (hand in what matters to others, at any point and as often as there is something new, never closing the chat: the report profile, `profiles/report.md` in the schema distribution).

**The door, and reading deeper.** A world's door is its reading aids: the Charter, the Guide and the Domains, each its pair and the mark `x_charter_of` (the charter profile, `profiles/charter.md` in the schema distribution). Every tool shows them first and leaves them out of its lore views. A lens is how a seat reads deeper than the door: a saved way of reading the world, a Construct with supertype `Lens` whose links are its anchors and whose `x_lens` is the recipe (`profiles/lens.md` in the schema distribution). The packs write no lens today; a pack may later name the lenses a world starts with.

Shared rules: `knowledge/principles.md`. The folder: `knowledge/world-folder.md`.

## Quick Reference

| Pack | For | Its own shape |
|------|-----|---------------|
| `company` | a company or team: its people, the organisations it deals with, its products | a line with an organisation is a Relation: its kind the supertype, its status the subtype |
| `ai-home` | one AI's own world: its memory, its people, its projects | memories are knowledge entries the AI holds; projects are Constructs |
| `governance` | a council or board | rules as Laws, seats as Titles, tenures as dated Relations, decisions as Events, minutes as Narratives |
| `software-project` | a repository's context | components as Constructs, decisions as Laws with parents, a world kept in the repository |

A workshop pack exists as a draft, on request.

**The interview: eight questions at most, one message, each with its default.** Ask only what the user has not already said; never ask what the pack decides.

| # | Question | Default | Fills |
|---|----------|---------|-------|
| 1 | What is the world for? | the pack the user's words point to | the pack |
| 2 | Its name, and the organisation's or AI's name; a team pack also asks a short lower-case prefix for its skills | the organisation's name; the prefix has none | `{{world_name}}`, `{{org}}`, the slug; the plan's `prefix` |
| 3 | Who is in it: each person, one neutral line on what they do, and their role (contributor by default; the keeper: co-builder) | only you | the Person Characters, each with its `seat` |
| 4 | Which AIs get a seat, and whose each is | one, yours: contributor; co-builder when you keep a team pack's world | an Agent Character per AI, its `seat` naming its human (`ai_of`); the invites; the charter's "Who is here" |
| 5 | Who keeps the world: accepts proposals, tidies, adds supertypes; the owner or a co-builder (online only they accept a proposal; a co-builder also changes every element and the Charter, and may invite contributors and guests). In a team pack also completes the reports, and the keeper's AI gets a co-builder's seat by default | you | the Keeper Title, `{{keeper}}` |
| 6 | The pack's own seed question (each `PACK.md` names it) | the pack's default | the seed rows; for `company` also where work lives, `{{elsewhere}}` and `{{addresses}}` |
| 7 | A folder only, or also online on onlyworlds.com? | the folder now, online when ready | the placement: the plan's `online` (step 6) |
| 8 | Where the AI's copy of the world skill lands: the project folder the AI runs in, or your home folder for every session? And a one-line `AGENTS.md` there? | the folder the AI runs in; yes | step 4's copies |

## What gets created

```
<project>/                             # the folder the AI runs in (or the user's home, for every session)
├── .agents/skills/<skill>/SKILL.md    # the harness copies, one per skill: ow-<slug>, or <prefix>-start, -design, -work, -report
├── .claude/skills/<skill>/SKILL.md
├── AGENTS.md                          # one line, on the user's yes; appended if the file exists (the user's file)
└── <world-folder>/                    # the world itself; it may also BE the project folder
    ├── .gitattributes                 # every pack: LF, binaries marked
    ├── world.json                     # id, name, description, "charter": <the Law's id>, time in days; online, api.world_id
    └── elements/
        ├── law/charter.json           # the charter: Law, supertype Charter; carries x_checks_rules and x_charter_of
        ├── object/<slug>-skill.json   # the world skill: Object, supertype Skill, its description the SKILL.md text
        ├── object/<slug>-<design|work|report>-skill.json   # a team pack's other three
        └── <type>/<name>--<id8>.json  # the seed
```

**Where the copies go.** Every harness reads `.agents/skills/` and `.claude/skills/` from the folder it runs in up to the repository root, never from a sub-folder: so the copies go to the root the AI works in, and into the world folder only when the world folder is that root. `.agents/` and `.claude/` are dot-folders: a world-folder reader ignores them and an `.owworld` writer leaves them out, so a snapshot of the world never carries the copies. **The copies are the path that reaches every harness; the `AGENTS.md` line is a courtesy.** Two harness facts: Claude Code reads `AGENTS.md` only when no `CLAUDE.md`, `.claude/CLAUDE.md` or `CLAUDE.local.md` stands in its folder or above it, the home folder's `.claude/CLAUDE.md` aside (where one reaches the root, the line also goes in its `CLAUDE.md`); Gemini CLI reads `GEMINI.md` unless configured otherwise.

Every world folder gets the same `.gitattributes` (`* text=auto eol=lf`, binaries marked), so a world put in git on any machine keeps the writer rules' LF. A repository (`"repo": true`, the software-project pack's default) also gets a `.gitignore` that ignores every dot-folder except `.agents/` and `.claude/`, and its `world.json` never carries an `api` block: the key lives in each person's environment, never in the repository.

**The placement speaks.** The world skill and the charter are written for the placement the plan names. A folder world's skill names its folder and reads files; it holds no API route and no id as an address (the folder's minted id is not the online world's). An online world's skill names the server world id, and the charter's roster is `GET /members`. The texts mark their lines `<!-- if folder -->` and `<!-- if online -->`; the writer keeps one set.

## Steps

1. **Interview.** One message with the questions still open, defaults shown. A user who says "just do it" gets every default, and still sees the plan (step 3); a team pack's prefix has no default, so it is asked even then.
2. **Read the pack**: `packs/<pack>/PACK.md` first (who is in such a world, which types and supertypes and why, the size budget), then `charter.md`, `skill.md` (and a team pack's `design.md`, `work.md`, `report.md`), `seed.md`. Fill the placeholders from the answers. Seed only the rows the answers fill; list the rest as "left out".
3. **Show the plan, then write** (principles §2: propose, review, apply). The plan's first line names the owner and where that name came from: a name taken from the machine (the git user, `$USER`) is said there, never used silently. When question 7 says online, steps 6.1 and 6.2 come first: the user makes the empty world, and its id goes into the plan before it is shown, so step 4 writes the online texts the first time. Save the plan in a folder of its own, not in the folder step 4 will write or the root the copies go to (beside that root, or in the user's temporary space); it and any script you write to build it are your working files, and the plan you show says which they are and where. Online, where the plan seats an AI, the plan says in one sentence that the owner's key will be kept in the working files' folder, not where the AI runs, since a session there would act as the owner. Then run `python scripts/write_world.py PLAN OUT --check` with `OUT` the folder step 4 writes, both absolute, as step 4's run takes them: it writes nothing and prints what the run would write, then the filled charter. A plan changed after a check is checked again. The plan in your message holds the charter text whole, copied from that print, since the person reads your message and not a command's output: no pointer stands in for it (its `ow://object/` addresses are made at the write and will differ: say so). Show the seed as a table, the skills' names and where their copies land, and the `AGENTS.md` line whole with each file it goes in (in a repository: tracked, so other people's AI tools read it). When the user picks contributor for the keeper's own AI, the plan says, beside that seat, that this AI hands in reports like every member's AI and that only an AI on a co-builder's seat whose human holds the Title Keeper completes reports, so until one sits there the changes the reports call for stay unmade and the reports stay handed in, unless the keeper does that work by hand; the user can still pick co-builder. Never change the pack's sentences at set-up, and never edit what the writer wrote, before the upload or after it: a rule of the user's own goes where the pack asks for one. Write nothing of the world (its folder, the harness copies) until the user says yes, even when they asked for the defaults up front: the plan names people and a keeper, and only the user can confirm those.
4. **Write the folder** with `scripts/write_world.py` (the plan's shape is in its header): it mints the ids, fills every placeholder before any shape test (`day:{{today}}` lands as a day number), refuses a `{{` left after filling with the file and line named, refuses a seed row any of whose `fields` values opens, read after filling, with the old `Source: ... · as of YYYY-MM-DD` line of a plan saved before 5.11.0 (in a pack whose Charter has the source rule, where a fact came from is its `x_source`), refuses a name under a row's `fields` or `links` that its type does not have (an `x_` name is the world's own) or that the server sets itself, naming the types that have it, writes every file by the writer rules, marks each seat on its Character (`x_seat`) and lists the seats in the charter's "Who is here", checks the size budget, writes `x_checks_rules` on the charter (the checks slot, below), and writes the harness copies to the root the plan names (`"copies"`: a path, `"world"`, or `"none"`), with the `AGENTS.md` line beside them (added once to an existing `AGENTS.md`, and to the root's `CLAUDE.md` as Where the copies go says; printed for the user when the root is their home). That line is one sentence, the writer's own, and the world skill quotes it; online, it is onlyworlds.com's start line for the world's id, and a file that already holds that id gets no second one. It never writes into a world folder that already holds files, and never overwrites a copy. When the plan has `online`, the run also takes `--bulk <file>` and writes the upload's body there (6.4): `<file>` is an absolute path too, outside this skill's folder and outside `OUT`, and a new file: the writer refuses a path where anything already is. It marks each reading aid it writes, the Charter, a Guide and any Domain, with `x_charter_of`, the id of the world the element is in (the folder's own id, or online the server's `online.world_id`), since without the mark every reader treats the three as lore (`profiles/charter.md` in the schema distribution).
5. **Check**: schema-dist's folder lint through the Python package (`python -m onlyworlds.lint <folder>` after `pip install onlyworlds`; how, and the clone when pip is not there: `knowledge/world-folder.md`, the check paragraph; never a checker found on the disk); its last line is the count it read. The seed elements were approved in step 3, so they are written settled (no proposed mark).
6. **Online** (an account, and the user wants it). The steps run in this order: 6.1 and 6.2 before step 3 shows the plan; step 4's one run writes the folder and, with `--bulk`, the upload's body (6.4); 6.3, then 6.5 to 6.8, after step 5.
   1. The user makes an empty world on onlyworlds.com first. With an account token in the working files' `.env` (develop's Credentials, in its `../onlyworlds-develop/references/writing.md`), `POST /api/v2/account/worlds` makes it instead and answers the world and a write key, shown once, which goes into `OW_API_KEY=` in that `.env`, never into chat; send an `Idempotency-Key`, so a retry makes no second world (a replay answers the world without the key). Carry's handover makes a world and its elements in one call, but its id comes back only with the answer, after the texts that must name it were written: setup makes the world first.
   2. Its id (no secret) goes into the plan as `online.world_id` before step 4, so the skill names the server's id and `world.json` carries it as `api.world_id` (not in a repository). A folder world that goes online later is written again from its plan, with `online`, into a fresh folder, and that one is uploaded: its skill and roster line are the online ones, and nothing online points at the old ids yet.
   3. Write a `.env` with `OW_API_KEY=` and `OW_API_PIN=` empty (or add the ones it lacks to the one there) in the working files' folder, never in the root the copies go to, where an AI's sessions would act as the owner; the user fills both, never in chat (a **Write key** from the world's **Access** → **Keys**, **Make a key**; Account → Settings → World PIN); the PIN alone when `OW_API_KEY=` already holds 6.1's key. Load it by its path in 6.5 to 6.8.
   4. The upload's body is the file step 4's run wrote with `--bulk <file>`, not a second run: the writer refuses a folder that already holds files. `<file>` is an absolute path, outside this skill's folder and outside `OUT`, and a new file: the writer refuses a path where anything already is.
   5. Each time, before the upload sends: `GET /api/v2/world` with the same key and PIN answers the plan's `online.world_id` as its `id`, or nothing is sent and the person hears which world that key opens. Develop's Bulk Upload (`../onlyworlds-develop/references/writing.md`) sends the elements, with the owner's key: the server refuses `x_charter_of` from a key that is not a keeper's (the owner or a co-builder). A `403` whose body is an HTML page titled "Blocked" is not the platform's answer and wrote nothing: develop's `../onlyworlds-develop/references/writing.md`, The Blocked page, has it (certain commands right after a backtick, a semicolon or a pipe somewhere in a text).
   6. `PATCH /api/v2/world` sets the time settings from `world.json` (`time_current` goes as `time_range_current`; the `charter` key stays in the folder, the server has no place for it).
   7. The same PATCH sets `owner_character` to the owner's Person.
   8. Read back `GET /api/v2/me`: `front_door.charter` is the Charter's id, `front_door.charter_skill` lists the ids of the skills it names (a team pack's four), and `front_door.charter_text` is the Charter's text. A null `front_door.charter` means no settled Charter carries the mark for that key: the Charter is not the world's door yet.
7. **Invites, made by the user on the world page** (the screen's own words):
   - A person: the owner opens **Access**, then the card **Let someone in** (**A person**), and **By a link you send**: the role (**guest** is selected by default, **contributor** and **co-builder** are the others: pick the role the plan gave them), for one contributor or co-builder the Character they will play under **They play** (**none yet** is selected; it lists the Characters nobody plays: pick the one the seed made for this person), the expiry under **More options**, then **Make a link**. The link shows once; **Copy** copies it. The reader opens it, presses **Sign in to accept** or **New here? Create an account**, then **Join as** their role. A link that named a Character sets it at the join. With **none yet**, a contributor or co-builder plays no Character until they pick one on their own page of the world, under **Your Character in this world**, and until then no message can be addressed to them: tell the person so when you hand over the link. The same card also invites by email address (**By email address**, then **Invite**): no email is sent, and the invite waits on their worlds page when they sign in with that address.
   - An AI: the owner opens **Access**, then **Let someone in**, **An AI**, where two choices sit side by side. **A link for an AI** (selected) ends in **Make an AI link**, a link the AI opens itself: it makes its own key and writes its own `.env` from the join answer, so the person fills nothing (its **More options** holds only the link's expiry). Handed an address on onlyworlds.com with `/join` and a code after `#`: fetch `https://www.onlyworlds.com/join` as text and do what that page says. **A seat here**, the choice beside it, gives `.env` lines: a name, a role, its Character (**its own new Character**, selected by default, or **no Character**), then **Make a seat**. A member uses **Your AI in this world** on their own page of the world, **Make a seat**, with a role at most their own; the Character choice offers **its own new Character** (selected by default), **my Character** (their own, when they play one), or **no Character**. For a pack whose charter gives the AI rules about its own Character, keep **its own new Character** in both (on an AI link, **Give this AI a Character in the world** ticked), since an AI seated on a person's Character, or on none, has no Character of its own to write. The `.env` lines show once; they go into a `.env` in the folder the AI's sessions run in, which holds no other OnlyWorlds key, never into a chat. Online, the seat makes the AI's Character (supertype `Agent`), so the writer leaves an AI's row out of an online world (the charter still names it); in a folder world, the seed holds it, marked `x_seat`.
   - **An AI's first stretch, in a team pack's world online**: the owner can hold what AI seats write for a person's read before they write for real. On the world page, **Settings**, the card **AI seats**: tick **AI seats propose, a person accepts**, then **Save**. With it on, an AI seat's change to an element that already exists waits until the owner or a co-builder accepts or declines it, what it adds is marked proposed until a keeper settles it, and it deletes only what it made. It holds every AI seat of the world, not one. Offer it to the owner when the team's first AI gets its seat; the owner turns it off once they have read what it held and trust what it writes.
   - **An AI that works from a Claude Code session in the cloud** (on claude.ai, with nothing installed) keeps its seat's two values in a private cloud environment, never in a file or a chat: https://docs.onlyworlds.com/docs/development/cloud-session has the steps.
8. **Report**: what was made (counts by type), what was left out and why, the charter's and skill's sizes against the budget (counted by a tool, `len()` or `wc -m` on the filled text, never estimated: two blank trials guessed low by several hundred), and the first visit an AI makes (the world skill's step-in). It says where the plan file is, that a world moved online later is written again from that plan (6.2), and that the file is the user's to keep or delete; for an online world it also says where the upload's body is, and that once sent it is the user's to delete; it names the `.env` that holds the owner's key (and the account token, when 6.1 used one), the user's to keep or delete once the read-back is done. A plan in a temporary folder is said to be there, since such a folder is cleared without a word, and nothing is moved or deleted unasked. A skill of 10,000 characters or more, or one whose description passes 1,024, is written whole, and the writer prints a note saying so: tell the person, and change nothing (the names stay theirs, and the writer is not run again to make it shorter).

## The checks slot

The charter file carries `x_checks_rules`, the checks profile's one field (`profiles/checks.md` in the schema distribution): the house rules a machine can check, written beside the sentences a person reads. Every pack writes it, `[]` when the pack ships no rule, so a keeper finds it; the company, software-project and workshop packs ship the rules for what each makes (a work item, and a report where the pack makes one, carries the room's mark; the company's live line carries its Next). A rule has three keys. `rule` is the charter's own sentence, which a report prints. `where` scopes the elements: `type` (one of the 22, lowercase, a string or a list), and optionally `supertype` and `subtype`. `require` names a `field` and exactly one predicate: `present: true`, `matches: "<regex>"`, `links_min: n` or `one_of: [...]`.

```json
{
  "rule": "every Character carries a reputation",
  "where": {"type": "character"},
  "require": {"field": "reputation", "present": true}
}
```

The profile's page has the rest (how each predicate counts, what a reader reports as not checked). The Python package `onlyworlds` (`pip install onlyworlds`, Python 3.12+) reads the slot and reports each rule: its sentence, how many elements it scoped, how many fall short. The command is `python -m onlyworlds.doctor <world folder>`, or `python -m onlyworlds.doctor --api` for an online world (key and PIN from `OW_API_KEY` and `OW_API_PIN`); it never writes. Add a rule only when the user gives one; a plan's `charter.x_checks_rules` replaces a pack's default.

## Checks

| Check | Pass |
|-------|------|
| Charter size | under 4,000 characters filled (every pack; `write_world.py` refuses 4,000 or more; `--check` prints the size before the yes) |
| Skill size | each skill written whole at any size: the packs aim for under 10,000 characters filled, and the writer notes one of 10,000 or more (an aim, not a limit of anything: a filled text must never refuse on a company's own names), front matter `name` and `description` only, name `ow-<world-slug>`, or in a team pack `<prefix>-start`, `-design`, `-work`, `-report` (lowercase, hyphens, 64 at most) |
| Placeholders | none left: a `{{` after filling refuses the write, naming the file and line |
| Placement | a folder world's skill and charter hold no API route; an online world's skill names the server world id, never the minted one |
| Who is here | every seat named, each AI with its role word and its human; the keeper named |
| Lint | the folder lint's count line, no problems |
| Checks slot | the charter file carries `x_checks_rules`: a list, `[]` unless the pack ships a rule |
| Reading aids | the Charter, a Guide and each Domain carry `x_charter_of`, the world's id; no other element does |
| Open work | in messages and work items, never in the charter's prose |
| Credentials | never in chat, never in `world.json` of a folder meant for a shared repository |

## Never

- Write a seed fact the user did not give. "Unsure" with the reason beats a guess.
- Write into an existing world's elements: this skill makes new worlds. Growing one is import, read's links report (`../onlyworlds-read/SKILL.md`) or develop.
- Build a patch from a package copy. A patch file this skill writes for a world that already exists (a new charter text, a new world skill, for its keeper to land) starts from a fresh GET of that element and states the `updated_at` of the element it was built on, so the keeper sees drift before landing it.
- Put a person's private reads into the world: one neutral line on what each person does, written as they would accept it.

## The answer says

Whatever else it holds, the answer to a request through this skill carries these lines; a line that does not apply is said not to apply, never left out silently.

- The plan's first line: the owner, and where that name came from (Step 3).
- The charter whole as `--check` printed it, in your message, the seed as a table, the skill's name and where its copies land, the working files and where they are, and nothing of the world written before the user's yes: not its folder or the harness copies (Step 3).
- The seed rows nobody answered, left out and named (Step 2).
- The report: counts by type, what was left out and why, the charter's and skill's sizes against the budget, counted and never estimated, every size note the writer printed, the AI's first visit, where the plan file is and that it is the user's to keep or delete, and online the `.env` that holds the owner's key (Step 8).
- No key, PIN or seat line in chat (Step 6, 3; Step 7).
- The lint's count line (Step 5); what else was checked and how (principles §5); a script that could not run is said so (principles §2).
