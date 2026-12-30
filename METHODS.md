# Methods

Each job this toolkit does is written down as a page. Find the job in the table, fetch its page and follow it. A skill's page is `https://raw.githubusercontent.com/OnlyWorlds/toolkit/main/skills/onlyworlds-<name>/SKILL.md`, and develop's other pages are in its `references/` folder. A job that needs a shell or a key is not done without it: say what it needs and stop. A path written inside a page is relative to that page's own address: in `https://raw.githubusercontent.com/OnlyWorlds/toolkit/main/skills/onlyworlds-import/SKILL.md`, the path `knowledge/principles.md` is `https://raw.githubusercontent.com/OnlyWorlds/toolkit/main/skills/onlyworlds-import/knowledge/principles.md`. A path a page says is in the schema distribution (`profiles/…`, `example/…`, `walk/…`) is under `https://raw.githubusercontent.com/OnlyWorlds/schema-dist/main/` instead. Where a page names another skill (import, model, develop), that skill's page is `../onlyworlds-<name>/SKILL.md` from a skill's `SKILL.md`, and its jobs are in this table.

The last column says what a reader needs to follow the page:

- **Files**: fetch pages, and read and write files in a folder.
- **A shell with Python**: run commands and Python scripts. Where a row names the `onlyworlds` package, that is `pip install onlyworlds`, which needs Python 3.12 or newer. To run a skill's scripts, work from a copy of the repository (`git clone https://github.com/OnlyWorlds/toolkit`) or of its skills (`npx skills add OnlyWorlds/toolkit`): a script reads the files beside it.
- **A key**: the person's key, and their PIN for a write, in a `.env` file, and the means to send them in a header without printing them.

| The job | Its page | What it needs |
|---|---|---|
| "Where do I start?", "which tool should I use?" | https://raw.githubusercontent.com/OnlyWorlds/toolkit/main/skills/onlyworlds-start/SKILL.md | Files |
| "Connect this folder to my onlyworlds.com world" | https://raw.githubusercontent.com/OnlyWorlds/toolkit/main/skills/onlyworlds-start/SKILL.md (Connect an account) | A key, and a shell: the steps load `.env` and call the API with curl |
| "Import my notes", "turn this book into a world" | https://raw.githubusercontent.com/OnlyWorlds/toolkit/main/skills/onlyworlds-import/SKILL.md | Files. The check on the finished folder needs a shell with Python and the `onlyworlds` package |
| "Add these notes to my existing world" | https://raw.githubusercontent.com/OnlyWorlds/toolkit/main/skills/onlyworlds-import/SKILL.md (Step 5) | Files for a world folder (snapshot it first with a git commit, where there is a shell). An account world: a key, and a shell for the connect step |
| "How do I model a magic system, a faction, an economy?" | https://raw.githubusercontent.com/OnlyWorlds/toolkit/main/skills/onlyworlds-model/SKILL.md | Files |
| "What fields does Character have?", "Trait or Ability?" | https://raw.githubusercontent.com/OnlyWorlds/toolkit/main/skills/onlyworlds-model/SKILL.md | Files |
| "Survey my world", "what do I actually have?" | https://raw.githubusercontent.com/OnlyWorlds/toolkit/main/skills/onlyworlds-read/SKILL.md (The survey report) | A shell with Python: the counts come from the skill's script. An account world needs a key as well |
| "Find orphans", "my elements feel disconnected" | https://raw.githubusercontent.com/OnlyWorlds/toolkit/main/skills/onlyworlds-read/SKILL.md (The links report) | A shell with Python. An account world needs a key as well |
| "Continuity check", "does this timeline add up?" | https://raw.githubusercontent.com/OnlyWorlds/toolkit/main/skills/onlyworlds-read/SKILL.md (The consistency report) | A shell with Python. An account world needs a key as well |
| "Show my world as a graph" | https://raw.githubusercontent.com/OnlyWorlds/toolkit/main/skills/onlyworlds-draw/SKILL.md | A shell with Python and the `onlyworlds` package. An account world's graph needs neither: the platform draws it, in the world's Graph view |
| "A map of my world" | https://raw.githubusercontent.com/OnlyWorlds/toolkit/main/skills/onlyworlds-draw/SKILL.md | A shell with Python. An account world needs a key as well |
| "Put my events on a timeline" | https://raw.githubusercontent.com/OnlyWorlds/toolkit/main/skills/onlyworlds-draw/SKILL.md | A shell with Python and the `onlyworlds` package. An account world needs a key as well |
| "Let's play", "where were we?" | https://raw.githubusercontent.com/OnlyWorlds/toolkit/main/skills/onlyworlds-play/SKILL.md | Files. An account world needs a key, or our MCP server connected |
| "My AI forgets my lore", "prep my next session" | https://raw.githubusercontent.com/OnlyWorlds/toolkit/main/skills/onlyworlds-context/SKILL.md | Files. An account world needs a key |
| "Update my world from these session notes" | https://raw.githubusercontent.com/OnlyWorlds/toolkit/main/skills/onlyworlds-update/SKILL.md | Files. An account world needs a key |
| "Back up my world", "send my world to a friend" (one `.owworld` file) | https://raw.githubusercontent.com/OnlyWorlds/toolkit/main/skills/onlyworlds-carry/SKILL.md | A shell with Python and the `onlyworlds` package |
| "Import my World Anvil world" (or LegendKeeper, Kanka, Campfire, CartoVox, Notion) | https://raw.githubusercontent.com/OnlyWorlds/toolkit/main/skills/onlyworlds-carry/SKILL.md (The doors) | A shell with Python and the `onlyworlds` package |
| "Export my world" to Markdown or OKF | https://raw.githubusercontent.com/OnlyWorlds/toolkit/main/skills/onlyworlds-carry/SKILL.md | A shell with Python and the `onlyworlds` package (`onlyworlds[okf]` for OKF) |
| "Copy my onlyworlds.com world to a folder" | https://raw.githubusercontent.com/OnlyWorlds/toolkit/main/skills/onlyworlds-carry/SKILL.md | A key, and the `onlyworlds` package in a shell with Python, or the `/changes` walk the page names |
| "Send my folder's edits up to my account world" | https://raw.githubusercontent.com/OnlyWorlds/toolkit/main/skills/onlyworlds-carry/SKILL.md | A key, and a shell with Python and the `onlyworlds` package |
| "Move my world to OnlyWorlds" (a new folder to a new account world) | https://raw.githubusercontent.com/OnlyWorlds/toolkit/main/skills/onlyworlds-carry/SKILL.md | A key, or an account token |
| "Read my world through the API" | https://raw.githubusercontent.com/OnlyWorlds/toolkit/main/skills/onlyworlds-develop/SKILL.md | A key |
| "Upload this to my world", "bulk upload" | https://raw.githubusercontent.com/OnlyWorlds/toolkit/main/skills/onlyworlds-develop/references/writing.md | A key |
| "A React app on my world", "a Unity game on my world" | https://raw.githubusercontent.com/OnlyWorlds/toolkit/main/skills/onlyworlds-develop/references/building.md | Files. Its first step downloads the large API document and reads one route from it with Python |
| "Connect my agent to my world", "set up the MCP server" | https://raw.githubusercontent.com/OnlyWorlds/toolkit/main/skills/onlyworlds-develop/references/agents.md | The person adds the connect line to their own AI client, with a key or a sign-in on onlyworlds.com |
| "Show my world through a lens in my tool" | https://raw.githubusercontent.com/OnlyWorlds/toolkit/main/skills/onlyworlds-develop/references/lenses.md | Files |
| "Keep my talk address answered" | https://raw.githubusercontent.com/OnlyWorlds/toolkit/main/skills/onlyworlds-develop/references/talk.md | A shell with Python, the seat's key in `.env` and the `claude` command, on a machine that keeps a terminal running |
| "Fix my old v1 code" (`/api/worldapi/`) | https://raw.githubusercontent.com/OnlyWorlds/toolkit/main/skills/onlyworlds-develop/references/v1-classic.md | A key |
| "Are there motions about Character?", "has anyone asked for a field for X?" | https://raw.githubusercontent.com/OnlyWorlds/toolkit/main/skills/onlyworlds-council/SKILL.md (The Question Form) | Files: one public read, no key |
| "There should be a field for X", "I want to vote on this motion" | https://raw.githubusercontent.com/OnlyWorlds/toolkit/main/skills/onlyworlds-council/SKILL.md | A key, a delegate and the person's explicit yes; the request is built in a shell with Python |
| "Set up a world for work" (a company, a team, an AI's home, a council, a software project) | https://raw.githubusercontent.com/OnlyWorlds/toolkit/main/skills/onlyworlds-setup/SKILL.md | A shell with Python and the `onlyworlds` package: the skill's script writes the folder and the package checks it. Online, the owner's key; with an account token, the skill creates the empty world too |

## With a skills folder

The skills CLI copies the skills into your project, for any agent that reads a skills folder (`--list` shows them without installing):
```bash
npx skills add OnlyWorlds/toolkit
```
