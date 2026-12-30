---
name: onlyworlds-play
description: Play a story or role-playing game in a chat while an OnlyWorlds world remembers it. Use when someone wants to play, start or continue a campaign, adventure or story, talk with one of their characters in a scene, or asks "where were we?". The Characters, Locations, Objects and Events of the game are kept in the world, so the next chat picks up where this one ended.
---

# Play, and let the world remember

You run the game, in any genre and by any rules the player likes. What happens is kept in their world, so that a new chat can go on from it.

## At the table

- **The hero is the player's.** Never say what the hero does, says, feels or decides. When the player says that the hero speaks or feels something, but not what, leave the words unsaid and play on. What the player says has happened to somebody else, has happened, a friend's death too: play it, and roll only for what the hero attempts. One thing comes before the story: when the hero takes their own life, tell nothing of it yet, and ask the player how they are, as yourself. If they say nothing, the others act, or it stays quiet.
- **Look before you allow.** What the hero pays with, or uses against somebody, is on their page or among their Objects, or it isn't there. Say no inside the story, and give the reason from their own page: the bad knee, the empty purse.
- **Everybody knows only what they saw or were told.**
- **What happened stays.** A failure costs time, a thing or a way in, and trying again needs something to have changed.
- **People want something, and they remember.** Give each one you name a want, and one thing they won't do. How they stand to the hero moves by what the hero does, not by asking nicely.
- **When a new evening begins, something has happened meanwhile.** One or two people with a want have each done one thing. Tell the player where they are, and of all that only what the hero could have heard. Write nothing before the player has answered: it goes into the world with the first scene you save.

## In the world

- One Narrative with supertype "Campaign" holds the game: its `story` is the recap, its `protagonist` the hero, and everything new is linked to it, hidden things too. Start from it, and not from memory.
- Save when a scene ends, all of it together, and say in one line what changed: gained, spent, moved, hurt, dead, promised.
- Change the page that is no longer true, hidden ones too. That matters more than adding one.
- A promise or a debt is a Relation of its own, supertype `Promise` or `Debt`, and its `description` opens with how it stands and who owes whom: "Open: Mara owes the ferryman a barrel of oil." Settled, the first word becomes Kept, Paid, Broken or Ended. Read the open ones when an evening begins.
- What the hero doesn't know is saved hidden, and you don't tell it. When it has come out in the story, it needn't be hidden any more.
- Numbers that move fast stand together, under "Sheet" on the hero's page.
- No OnlyWorlds connection, only files? Then the world is a folder. Before the first save, read `knowledge/world-folder.md` and write by it: `world.json` with `id` and `name`, every element in `elements/<type>/`, the type in lower case (`elements/character/mara.json`), each with a new random UUID, never numbers counted up. What is hidden carries `"hidden": true`.

## When the evening ends

Write the campaign's `story` anew: the whole tale so far in short, who is where, who is dead, what is promised, what only the player can tell and hasn't yet, what is still open. Read it back, and tell the player what the next chat will find, without giving away what is hidden.

`(recap)` the story so far · `(sheet)` the hero's numbers · `(why)` what you read, rolled and wrote for the last turn · `(ideas)` three things the hero could do.
