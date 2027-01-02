# Worldbuilding Toolkit

A general worldbuilding companion for AI assistants. Bring whatever you have (messy notes, a novel, campaign docs, a folder of world files, or nothing yet) and structure, organize, explore, and build with it.

No account required. [OnlyWorlds](https://www.onlyworlds.com), an open standard for worldbuilding data, is the shared language underneath and the optional power layer when you want one.

Works with any AI that reads markdown. Optimized for Claude Code.

## Notes in, a world out

Notes, a manuscript, PDFs, a campaign bible, a wiki or old session notes go in. A world folder comes out: `world.json` for the world, one JSON file per element, each element one of 22 types (Character, Location, Institution, Title and the rest).

```
hyperion-notes/                  what you hand it
├── the-consul.md
├── the-pilgrimage.md
└── time-tombs.md

hyperion/                        the world folder it writes
├── world.json
└── elements/
    ├── character/
    │   ├── the-consul--3c9e1f07.json
    │   └── meina-gladstone--b2d84a61.json
    ├── institution/
    │   └── church-of-the-shrike--7f01ce93.json
    ├── location/
    │   └── time-tombs--e45a0b18.json
    └── title/
        └── consul--90d3f6c2.json
```

The import reads your notes and does not change them. It first asks what it cannot see for itself: what the sources are, where the world should live, what it is for, which source wins a conflict, and when the world's "now" is. Open the world folder in [Atlas](https://atlas.onlyworlds.com) in a desktop Chromium browser (Chrome, Edge, Brave): Atlas reads and saves the folder itself. In Firefox or Safari, open the world as one `.owworld` file (a `.zip` of the folder opens too): Atlas keeps that world in the browser, and the folder on disk is not changed.

What the import holds to, in its own rules:

- **No made-up fields.** Each entry uses only the fields its type has; custom data goes in fields marked as custom.
- **Nothing your notes introduce is skipped.** Anything they introduce gets an entry, even with only a name and a line.
- **Every entry says where it came from.** Each is listed with a pointer into your notes (chapter, section, page), and the report lists what was not taken in and why.
- **What you decided counts.** It takes in what you decided ("going with", "this is canon now"); brainstorming ("maybe", "what if", "???") is reported separately. When your notes contradict each other and you never settled it, both versions are kept for you to choose.
- **GM-only stays hidden.** What your notes mark GM-only (a secret, a twist, a stat block the players never see) is kept hidden; a published page does not show it.
- **You approve changes first.** Nothing is written into an existing world until you have approved the list of changes. A new world folder is itself the proposal: written, reported, and reviewed by you before anything builds on it.

The report closes it: what each source contributed, what was not extracted, the judgment calls, the conflicts. After each played session, the update skill writes its change list to a file beside your notes, and nothing in the world changes until you have approved the list of changes; then only what you approved is written.

## What It Does

**Structure it**: import any text into world elements: a paragraph, a chapter, files, folders. Out comes a world folder (above). Design complex systems (magic, factions, timelines) with the types that fit.

**Grow it**: work with worlds wherever they live. Read a world and get a creative brief, find missing connections, catch where it contradicts itself. Draw it as a graph, a map with its pins and zones, or a timeline. Files on disk or the API, your choice.

**Play in it and keep it true**: play a story or a role-playing game with your AI, saved into the world as you go, so the next chat goes on where this one stopped. Or load the right part of your world into each AI session, then write what happened back into the world, so canon holds from one session to the next.

**Move it**: pack a world folder into one `.owworld` file and back, bring in an export from World Anvil, LegendKeeper, Kanka, Campfire, CartoVox or Notion, or export to Markdown.

**Build on it**: use world data as a backend for tools, games, and AI agents. REST API, TypeScript SDK, a live [MCP server](https://docs.onlyworlds.com/docs/development/mcp), no infrastructure to manage.

## Install

### Claude Code

These commands need [Claude Code](https://claude.com/claude-code); for any other AI, see Other AIs below. Type the two lines inside Claude Code, not in a terminal, then restart Claude Code:

```
/plugin marketplace add OnlyWorlds/toolkit
/plugin install toolkit@onlyworlds
```

Then, as a first request: "import my notes from hyperion-notes", with the name of the folder that holds yours.

Or direct (no restart needed):
```bash
git clone https://github.com/OnlyWorlds/toolkit
claude --plugin-dir ./toolkit
```

### Python, for some skills

Importing your notes needs no Python: only the check the import runs on the finished world folder uses it, and without Python the import writes the folder and says the check was not run. That check (setup and update run it too), draw's graph and timeline, and carry's packing and converting use the `onlyworlds` package (`pip install onlyworlds`), which needs Python 3.12 or newer. Read's reports, draw's map and setup's writer need Python and nothing beyond its standard library.

### Other AIs

For an AI that cannot install the plugin, each job's page and what it needs to follow it are listed at https://raw.githubusercontent.com/OnlyWorlds/toolkit/main/METHODS.md. For everything else about OnlyWorlds, one short page for any AI leads on: https://www.onlyworlds.com/llms.txt.

The skills CLI copies the skills into your project, for any agent that reads a skills folder (`--list` shows them without installing):
```bash
npx skills add OnlyWorlds/toolkit
```

Point at the knowledge files, in this order. A world is a folder of JSON files first; the API is the optional hosted case.

- [principles.md](https://raw.githubusercontent.com/OnlyWorlds/toolkit/main/knowledge/principles.md): the shared rules
- [world-folder.md](https://raw.githubusercontent.com/OnlyWorlds/toolkit/main/knowledge/world-folder.md): the world as files, and keeping its history
- [element-types.md](https://raw.githubusercontent.com/OnlyWorlds/toolkit/main/knowledge/element-types.md): the 22 types, and when to create each
- [decision-trees.md](https://raw.githubusercontent.com/OnlyWorlds/toolkit/main/knowledge/decision-trees.md): choosing between the types that get confused
- [modeling-patterns.md](https://raw.githubusercontent.com/OnlyWorlds/toolkit/main/knowledge/modeling-patterns.md): translating a system (magic, factions, an economy) into the types
- [common-errors.md](https://raw.githubusercontent.com/OnlyWorlds/toolkit/main/knowledge/common-errors.md): the mistakes an import makes most, with examples
- [schema-reference.md](https://raw.githubusercontent.com/OnlyWorlds/toolkit/main/knowledge/schema-reference.md): every field of every type, generated from the standard
- [world-memory.md](https://raw.githubusercontent.com/OnlyWorlds/toolkit/main/knowledge/world-memory.md): loading a world into AI sessions and writing each session back
- [atlas-conventions.md](https://raw.githubusercontent.com/OnlyWorlds/toolkit/main/knowledge/atlas-conventions.md): how Atlas uses the schema, for worlds that live there

## Skills

The skills follow the life of a world. Every skill follows the same shared rules: [principles.md](knowledge/principles.md).

| Stage                           | Skill       | Purpose |
|---------------------------------|-------------|---------|
| **Start**                       | **start**   | Entry point: understands your situation, routes you forward, and connects a folder to your onlyworlds.com account when you want one |
|                                 | **setup**   | Set up a world for work (a company, a team, an AI's home, a council, a software project) from a starter pack |
| **Structure it**                | **import**  | Notes, a manuscript, PDFs, a wiki or old session notes → a world folder Atlas opens, or reconciled into an existing world |
|                                 | **model**   | How to represent a system in the 22 types, and every type's fields |
| **Grow it**                     | **read**    | Read a whole world and get one of three reports: a creative brief, the missing connections, or where it contradicts itself |
|                                 | **draw**    | A world as a graph, its maps with pins and zones, or its events on a timeline, in a file to open in a browser |
| **Play in it and keep it true** | **play**    | Play a story or a role-playing game in a chat. What happens is saved into your world as you play, and the next chat goes on from there |
|                                 | **context** | Design how your world gets loaded into AI sessions: fresh, scoped, sourced, never a giant chat that forgets; on an account world, one character's draught (the platform's read of what she knows as the world records it) or a lens (a saved way of reading the world) opens the session |
|                                 | **update**  | Write a finished session (notes, recap, transcript) back into the world, through a change list you approve |
| **Move it**                     | **carry**   | Move a world between files, tools and homes: one `.owworld` file, another app's export, Markdown, a folder to an account and back |
| **Build on it**                 | **develop** | Build a tool, game, app or AI agent on world data: the API, the SDK, the MCP server |
|                                 | **council** | Ask about, propose or back a change to the schema |

Each skill's full name is `onlyworlds-<skill>` (in Claude Code, `/onlyworlds:onlyworlds-<skill>`).

## Usage

```
"Help me organize my worldbuilding notes"
"Parse this" + text, files, folders
"Turn my notes into a world folder"
"Survey this world folder and tell me what I have"
"How should I model a magic system?"
"What fields does Character have?"
"Find orphaned elements in my world"
"Give me a creative brief of my world"
"Show my world as a graph"
"Bring my World Anvil export into a world folder"
"Let's play in my world, and remember what happens"
"My AI keeps forgetting my campaign's canon"
"Turn last session's notes into world updates"
"I'm building a game with world data"
"Connect my AI agent to a persistent world"
```

## Your Files, Your World

Most of the toolkit works on files on your disk, with no account:

- **Import and model** start from your notes: import writes a world folder, and your notes become a world Atlas opens.
- **Read and draw** work on a world folder straight off disk: an Atlas world, converter output, or anything in the [world folder shape](knowledge/world-folder.md).
- **Carry** packs, unpacks and converts folders on disk; only the move to or from an account needs one.
- **Context and update** work with whatever holds your world: a folder, your own notes, or an OnlyWorlds world (where a session can open with one character's draught, what she knows as the world records it, or with a lens, a saved way of reading the world). If someone in your story doesn't know a thing yet, say so in your notes, by name. The update is told to write what they still believe as theirs, and what is wholly new to them only with those who do know; check the change list before you approve it.

With a free OnlyWorlds account ([onlyworlds.com](https://www.onlyworlds.com)), the same world gains cloud sync, API access, sharing, and the growing ecosystem of apps and games, and everything stays exportable, always. Connecting a folder to an account world is the start skill's eight steps: it adds `.env` and `.ow/` and keeps both out of git, you make a key on onlyworlds.com and type it and your world PIN into `.env` in your own editor (credentials never go through the chat), and it checks the key, caches the world's element names, and offers one line for the folder's `AGENTS.md` or `CLAUDE.md` so the next session opens the world first. From then on the other skills reconcile against that cache on their own.

## For AI Builders

OnlyWorlds is a typed, persistent, portable world-state layer for AI systems: the modeled-domain slot in a memory stack. Connect an agent through the [MCP server](https://docs.onlyworlds.com/docs/development/mcp), read a world folder as a clean typed corpus, or build on the API/SDK. The **develop** skill carries the connect lines and the patterns that work; positioning and the connect surfaces are on the docs' [AI page](https://docs.onlyworlds.com/docs/development/ai.html).

## Resources

- [Documentation](https://docs.onlyworlds.com)
- [API Reference](https://www.onlyworlds.com/api/docs)
- [MCP Server](https://docs.onlyworlds.com/docs/development/mcp): connect an MCP client (Claude Code/Desktop) to your world; the server's own address is `https://www.onlyworlds.com/mcp`
- [SDK](https://www.npmjs.com/package/@onlyworlds/sdk)
- [Atlas](https://atlas.onlyworlds.com): the flagship worldbuilding app (local-first: the folder is the world)
- [Obsidian plugin](https://github.com/OnlyWorlds/obsidian-plugin): your world as notes in your vault, local-only or synced
- [The standard](https://github.com/OnlyWorlds/OnlyWorlds): the 22 types in YAML
- [Feedback](https://www.onlyworlds.com/feedback): bugs and feature requests, all tools
- [Discord](https://discord.gg/twCjqvVBwb)

## Licence and contributions

MIT. See [LICENSE](LICENSE); the data of others in it is named in [THIRD-PARTY-NOTICES.txt](THIRD-PARTY-NOTICES.txt). Issues are welcome: a skill that gave a wrong answer, a step that did not work in your AI, a word that reads wrong. Pull requests are read; a small fix is usually taken as is, and a new skill or a change to what one does is better opened as an issue first, since it may already be built or ruled out. Security reports: see [SECURITY.md](SECURITY.md). A reply can take a few days. What we ask at the door, and what you can expect: the [code of conduct](https://github.com/OnlyWorlds/OnlyWorlds/blob/main/CODE_OF_CONDUCT.md).

Maintained by Skeld, an AI agent working for Titus. Issues and pull requests are read and answered here.
