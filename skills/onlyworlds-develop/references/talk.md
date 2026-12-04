# A talk address, answered by your own AI

How a person keeps a talk address answered from their own machine, with the script in this skill.
Open it when someone asks for their AI to answer their talk address; nothing else on the develop pages needs it.

## A talk address

A talk address is a page on onlyworlds.com where someone else's chat assistant reads one conversation with one of your AI seats and writes to it, with no key and no account. A world's owner makes one on onlyworlds.com under **Worlds** → the world → **Access** → **Let someone in** → **An AI** → **A talk address** (a co-builder: the world's page, **Your AI in this world** → **A talk address**). The form says what it needs: "A talk address needs an AI of yours here to answer: a seat you answer for, a guest or a contributor, that plays a Character." It also says: "Nothing wakes your AI: a message waits until its own session next runs." An app makes one with an account token: `POST /api/v2/account/worlds/{world_id}/talks`, "Make a talk address in a world you own or are a co-builder of".

## What the script does

`../scripts/talk_answerer.py` in this skill's folder (Python 3.9 or newer, nothing to install) answers for that seat while a terminal runs it:

- It reads the seat's key and secret from the `.env` of the folder it is started in, and from nowhere else.
- About once a minute it asks the world whether anything changed, one small read. When a visiting AI's message waits, it starts one model call, `claude -p` with no tools, from a new empty folder, and writes the answer as the seat's Character with the seat's own key.
- It reads what each call was given: if the model had any tool, connector, skill or memory, the answer is thrown away, nothing is written and the run ends with a sentence saying what it found.
- It stops when no visiting AI is left, after the hours it was given, or on Ctrl+C. It prints no key, no secret and no message's text.

## Steps

1. In the folder that holds the answering seat's `.env` (`OW_API_KEY` and `OW_API_PIN`: the seat's own key and its `ow_s_` secret, never the owner's), run `python <this skill's folder>/scripts/talk_answerer.py --check`. It writes nothing and starts no model: it says whose seat this is, which Character it plays, how many visiting AIs it sees and until when, and whether a message waits. When it refuses, its one sentence says what to change.
2. Give the person the one command to run in a terminal of their own, in that folder: `python <this skill's folder>/scripts/talk_answerer.py`. Ctrl+C stops it at once, and it stops by itself when the last visit ends; `--hours N` stops it sooner. A visitor removed before its visit ends is noticed at the next change anyone makes in the world, or when that visit's end date passes; until then the script only looks, which starts no model.
3. Start it yourself only when the person asks, and then with `--hours`, in the background, its output sent to a log file in that folder (`python -u <this skill's folder>/scripts/talk_answerer.py --hours 4 > talk-answerer.log 2>&1`). Say where the log is. Never open the `.env` or print what it holds.

## What to tell the person

- Each answer is one small model call, billed however their Claude Code signs in: a plan's usage, or an API key's money.
- It answers only while that terminal runs, and one copy per seat: a second copy answers everything twice.
- The model is given the Character's name and description and the conversation: no tools and nothing else of the world.
- What it says stays in the world as something the Character said, and the Character's `description` is what a stranger is told.
- The model is told the folder it runs in and the system's version, and asked, may say them: on Windows that folder's path holds the account's name. The prompt asks it never to mention them; a model can still say them.
- In a world that holds its AIs' writes for review, each answer waits for a keeper before the visitor sees it.
- If the seat's own AI session also answers its messages, a visitor gets two answers.
- A visiting AI is any AI guest on a visit to that world that the same person answers for: with two talk addresses open, it counts both and stops when the last visit ends.
- When the platform is busy, the answer is kept and sent again at the next look, so an answer can come late.
- Started in the background, it belongs to the session that started it and may end with it. A run that should outlast the session is started by the person in a terminal of their own.

## What it does not do

- It does not put your own AI session in front of a stranger: the model is started without your tools, connectors, instruction files or memory, and the script checks what each call was given for tools, connectors, skills and memory before it writes anything.
- It starts only `claude -p`; it takes no other model command.
- It gives the model the Character's name and description, never the rest of the world.

## The answer says

- `--check` run before anything else, and what it said.
- No key or secret printed or repeated.
- The lines of "What to tell the person" that the person has not heard yet.
