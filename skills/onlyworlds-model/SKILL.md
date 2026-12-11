---
name: onlyworlds-model
description: "Decide how to represent something in the 22 element types, and look up their fields. Use when the user asks 'how do I model a magic system, a faction, an economy, a religion, a tech tree', 'what type is this', 'Trait or Ability?', 'Institution or Collective?', 'is there a field for X', 'what fields does Character have', or wants an element's structure checked. One idea usually becomes several linked elements."
---

# OnlyWorlds Model

Shared rules (field kinds, extension fields, identity, records beside the graph) live in `knowledge/principles.md`.

## Quick Reference

**Modelling a system**: one idea, several linked elements.

| System | Core Pattern |
|--------|-------------|
| Magic system | Construct (system) + Ability (spells) + Phenomenon (effects) + Trait (talents) |
| Inventory/equipment | Object (items) + Construct (materials, categories) + supertype/subtype |
| Factions/organizations | Institution + Character links + Zone (territory) + Title (leadership) + Institution.allies / adversaries (standings) |
| Historical periods | Construct (named eras) + Event (occurrences) + Narrative (stories about) |
| Skill/tech trees | Ability (nodes) + Construct (branches, prerequisites via requisites) + Trait (aptitudes via talents) |
| Crafting system | Construct (recipes, materials) + Object (instances) + Ability (crafting skill) |
| Tools, services, contracts | Object (the tool, package or service) + Construct (the API, file format or protocol it speaks), joined by `Object.technology` on the dependent's side only |
| Who keeps what | Title with supertype `Seat`: `holders` the keepers; `objects`, `constructs`, `locations`, `laws` what they keep. Relation only for a seam between two owners with a history |

**Asking about the schema**:

| Question | Answer |
|----------|--------|
| "What fields does X have?" | X's own section of `knowledge/schema-reference.md`, plus its Base Fields: read it and **present the fields directly** to the user |
| "Does X.field exist?" | Look in X's own section of the page (plus Base Fields). A field listed only under another type does not count. Not there = not a schema field; custom data goes in `x_<name>` |
| "Object vs Construct?" | Specific instance vs type/concept. Can you point at it? Object. |
| "Character vs Creature?" | Narrative agency → Character. Biological focus → Creature. Both definitions: `knowledge/element-types.md` |
| "Event vs Narrative?" | What happened (factual) → Event. How it's told → Narrative. |
| "Trait vs Ability?" | Inherent quality → Trait. Learnable/usable power → Ability. |
| "Institution vs Collective?" | Organized body with purpose and structure → Institution. Group that acts as a unit without formal governance → Collective. |
| "Title vs Construct?" | Formal designation conferring standing or authority (holders optional) → Title. A trade, occupation, or the bare idea of a role → Construct. |
| "Location vs Zone?" | Defined by its physical features → Location. Defined by its significance (jurisdiction, phenomena, culture) → Zone. |
| "How to link X to Y?" | Link Direction, below |
| "How do I mark a death?" | Marking a Dead Character, below |

The one-liners are gists. `knowledge/decision-trees.md` carries the reasoning and edge cases for Object vs Construct, Title vs Construct, Collective vs Institution, Event vs Narrative, Trait vs Ability and Location vs Zone (and Species vs Creature, ships, eras, ranks); Character vs Creature has no section there, only the one-liner and the definitions.

## The Core Insight

OnlyWorlds is a compositional language, not a form to fill out. The question is not "which category fits?" but "what combination represents this?" Worked example (the Fluffium trade): `knowledge/modeling-patterns.md`.

## Connected, with no files

For a session that has OnlyWorlds' MCP server's tools (`get_me`, `get_element_schema`, `create_element` and so on) and no shell and no folder, whether or not it can fetch a web page. It replaces Step 2, the two worked worlds and the create line of Step 3; the rest of this page holds as read through this section, which wins where they differ. With a shell and files, skip this section.

- **The world's own rules first.** Call `get_me` once. Its `front_door` holds the world's Charter and the skills that Charter names; where they say how this world models a thing, they win over this page. If it answers that the account holds more than one world, name the world when the question is about one of the person's worlds: `list_worlds`, ask the person which, then `get_me` with its id as `world`, and the same `world` to every world tool after; a question about no world, or a `get_me` that fails otherwise, goes on without, and the answer says the world's own rules were not read.
- **Fields from the live schema.** `list_element_types` gives the 22 types, `get_element_schema(type)` a type's fields by kind (the base fields among them) and the type each link points at (the type as its lowercase slug: `character`), `search_schema(query)` the types that hold a field whose name contains a word. Wherever this page sends you to the schema page (a type's own section, its Base Fields, its Link Direction Summary, its Fields That Do Not Exist), read `get_element_schema` for the types in question instead: a link is held by the type whose schema lists it, and a field it does not list is no field. Do not load `knowledge/schema-reference.md`: it is a copy made at the serial in its header, and the tool is the schema as the server holds it now.
- **Two pages at most**, where this skill's `knowledge/` pages can be opened: `knowledge/element-types.md` for which type a thing is, and the one section of `knowledge/decision-trees.md` for a close pair. Where they cannot be opened, the Quick Reference above and `list_element_types` carry the answer, and the answer says so.
- **The world before the proposal.** `count_elements` says what the world holds by type; `search_elements` finds what it already has under the names in the question; `list_elements` with a `type` lists them. Link the proposal to elements that exist, and use the supertypes the world's own elements carry before inventing new ones.
- **No worked world is read.** The spine profile and Hyperion are outside pages; the answer's worked-world line says that none was read.
- **Creating, after the person's yes.** `get_me`'s `scope` says whether this connection may write. With `read`, give the table and say the world was not changed. With `write`: one element goes in with `create_element`. Several that link to each other go in one `bulk_apply` call, each item `{type, element}`: give each new `element` an `id` you make (a UUID) so its siblings can name it, and send `atomic: true` and `create_only: true`, so the system lands whole or not at all and nothing that exists is replaced. A link added to an element that already exists goes through `edit_links`; `update_element` replaces the whole list it is sent. Signed in, every write names the world as `world`, by `get_me`'s `world.id`. Where an answer says `proposed`, tell the person: a keeper of the world accepts it.
- **Nothing outside this skill and this server.** A web page that this page or its `knowledge/` pages name (the worked worlds, schema-dist's `schema.json` and its profiles, the OpenAPI document) is not fetched, even where a line says "fetch" and even when you can: what the server's tools carry comes from them, the rest is said in a sentence or left out. No file, folder or script, and none of the other skills these pages name (import, develop, update, council, draw) unless this server serves you that skill: what it would add is said in a sentence.

The answer carries every line of "The answer says", read so: its fields and links are the ones `get_element_schema` lists for that type; for a close pair, the Quick Reference's line where the decision trees could not be opened, saying so; the worked-world line says no worked world was read; a genuine schema limit is named as one, and the council line says the council skill was not called here; what was checked says which types' fields were read from the live schema and which were not, whether the world's own rules were read, and whether the world was changed.

## Instructions

### Step 1: Understand the System

Identify what the user is building:

- What does it need to do? (functional requirements)
- What entities are involved? (characters, places, items?)
- What relationships matter? (who owns what, who belongs where?)
- What state needs tracking? (quantities, scores, statuses?)

### Step 2: Load Knowledge

Read these files first. They prevent misclassification and show compositional thinking:

1. **`knowledge/modeling-patterns.md`**: compositional patterns, system translation examples
2. **`knowledge/element-types.md`**: the 22 types and when to use each
3. **`knowledge/decision-trees.md`**: disambiguation for confusing pairs (Collective vs Institution, Trait vs Ability, Law vs Construct, etc.)
4. **`knowledge/schema-reference.md`**: every field of every type, for the Key Fields and Links To columns

Each path is relative to this file's folder.

### Step 3: Propose Structure

Map concepts to OnlyWorlds elements. Present as a table:

| User Concept | Element Type | Key Fields | Links To |
|--------------|--------------|------------|----------|
| The magic system | Construct | rationale, history | abilities, phenomena |
| Individual spells | Ability | activation, potency | effects, source (→ Phenomenon) |
| What spells do | Phenomenon | expression, effects | (none) |
| Magical talent | Trait | significance | empowered_abilities |

Every field and link in the table is one you found in that type's own section of the page. To see a whole world built this way, read one before you propose (both are public, in github.com/OnlyWorlds/schema-dist; fetch them: they are not on disk):

- **An ecosystem, a company, a software project**: `profiles/spine.md`, the spine profile. Tools and services are Objects, the contracts they speak Constructs through `Object.technology`, where each thing lives a Location, who keeps it a Title with supertype `Seat`, its policies Laws, and what no field holds goes in its `x_spine_` keys.
- **Fiction**: `example/hyperion/`, a small world folder (35 elements over 19 types). Steinway Piano is the Construct for the kind of the Consul's Steinway, Consul of the Hegemony a Title with its `issuer` and `holders`. A ship is an Object (it is made, owned, sunk) and the place aboard it is a Location linked to it; Hyperion as published keeps the ship as the Object the Steinway's `parent_object` names (the Ebony Spaceship).

To create the elements: emit JSON or a world folder as in the import skill's Step 7 (`../onlyworlds-import/SKILL.md`; `knowledge/world-folder.md` for the folder); an account world takes them through the develop skill's Bulk Upload (`../onlyworlds-develop/references/writing.md`).

### Step 4: Address Constraints

**API constraint**: unprefixed fields must be schema fields (anything else is a 422). For custom data like `mana_cost`, first look for a schema field or link that already carries it; otherwise use an extension field such as `x_mygame_mana_cost` (the rule: principles §4; API behaviour: the develop skill).

### Step 5: Iterate

Common pushback and responses:

- "I need X to link to Y" → check if that link field exists, or use Relation
- "That's too many elements" → consolidate using supertype/subtype
- "I need state changes" → dated fields and Events; change over time is the update skill (field kinds: principles §4); what-ifs and history are a world folder in git (`knowledge/world-folder.md`, "Keeping history")

## Fields

### Field Lookup

Every field of all 22 types is in `knowledge/schema-reference.md`, one `##` section per type. When the user asks "what fields does X have?", read X's section and **present the fields directly in your response**; do not just tell the user to read the file. The page is generated from schema-dist at the serial in its header; for a newer schema, the live `schema.json` at github.com/OnlyWorlds/schema-dist wins.

### Base Fields (All Elements)

Every element has `id`, `name` (required), `description`, `supertype`, `subtype` and `image_url`: the page's Base Fields section. `id` is a UUID, optional on create: the server assigns one if omitted.

### Link Field Patterns

- Single link: field name, links to one element
- Multi link: field name, links to array of elements
- **API writes**: bare field names holding UUIDs on the modern v2 dialect (`location`, `species`); the legacy v1 dialect suffixes writes with `_id`/`_ids` (the develop skill)

### Link Direction

No general rule predicts which side holds a link (`Character.objects`, but `Title.holders` and `Event.characters`): check the Link Direction Summary at the end of the page. Only Construct, Event, Institution, Narrative, Relation and Title have a `constructs` field; other types reach Constructs through named fields (Object.materials, Location.currencies, Ability.requisites...).

### Number Ranges

- Personality scores: 0-100 (Character: charisma, courage, etc.)
- Trait modifiers: -100 to 100
- Relation intensity: 0-100
- Species.aggression, Ability.potency: 0-100
- Ranges are advisory; the API does not reject out-of-range values

`schema.json` carries each field's minimum and maximum where the schema sets one; it is the source when this list and it differ.

### Common Hallucinations

Known non-fields (`Character.age`, `Character.titles`, `Character.status`, `Object.owners`, `Location.status` and more) are listed with their replacements in `knowledge/common-errors.md`, the one home for that list; the page's Fields That Do Not Exist checks the commonest against the schema.

### Marking a Dead Character (until a Character status field lands)

This is the one home of the convention; other skills point here. Prefix `physicality` with `[Deceased] ` and keep the rest of the text, and add a line with the date to `background` (when, and how if known). Retire with the date, never delete: the past stays answerable (principles §2). The prefix says the character is dead at the world's now (`time_current`): a death the source places later is not marked yet. Its dated line goes in `background` all the same, and the prefix is added when the world's now passes it. When a Character `status` field lands, it replaces this prefix.

## Type Disambiguation

The Quick Reference gives the one-line answers. The reasoning, edge cases (ships, empires, treaties, eras, ranks) and worked examples live in `knowledge/decision-trees.md`: read the section for the pair in question and present the answer directly.

## When OW Isn't Enough

Before proposing a script or a new element kind for something about the world itself (its members' roles, recent changes, review state, checks), read what onlyworlds.com already serves for it: the OpenAPI document at `https://www.onlyworlds.com/api/v2/openapi.json`, and the extension profiles in `github.com/OnlyWorlds/schema-dist/profiles/` (fetch both; neither is on disk).

**A saved way of reading the world is a lens, not a new kind.** A lens is a Construct with supertype `Lens` (subtype free: `Mail`, `Role`, `Chapter`). Its links are its anchors, the Construct's Involves fields in the schema's order; `founder` and `custodian` say who made and keeps it and are never anchors. A lens that links other lenses through `constructs` is an umbrella ("Office" = Mail + People + Decisions); `titles` names the Titles it is the default for, never anchors. The recipe that is not links (depth, window, types, budget, show, mail) is one extension field, `x_lens`. A template is a lens with no anchors and subtype `Template`: copied into a world and pointed at its things, it becomes a lens. A world's door is different: the Charter, the Guide and the Domains, each its pair and the mark `x_charter_of` (`profiles/charter.md`). A Domain is one sentence and its hubs; a Domain that needs a window, a budget or a kind has become a lens. The profile: `profiles/lens.md` in github.com/OnlyWorlds/schema-dist.

OnlyWorlds holds world structure: entities, relationships, lore. For high-volume logging, real-time state, or custom data beyond what x_* extension fields carry, recommend complementary tools:

- **OW + Database**: World structure in OW, simulation logs in SQLite/Postgres
- **OW + Game Engine**: World data synced from OW, runtime state in engine

**Records beside the graph**: high-volume happenings (every roll, every line, every simulation step) go in a log beside the world, keyed by element id. An Event is for what crosses a line someone cares about (principles §1).

The question isn't "can OW do this?" but "what's the cleanest architecture?"

If you hit a genuine schema limitation (a missing field, an unclear type boundary) that the decision trees leave open, use the **council** skill to check for existing motions or draft a proposal.

## The answer says

Whatever else it holds, the answer to a request through this skill carries these lines; a line that does not apply is said not to apply, never left out silently.

- The proposed structure as a table: concept, type, key fields, links (Step 3).
- Only fields and links found in that type's own section of the schema page; custom data in an `x_<name>` field (Step 3; Step 4).
- Asked for a type's fields, the fields themselves, never a pointer to the file (Field Lookup).
- For a close pair, the answer from that pair's section of the decision trees, given directly (Type Disambiguation).
- The worked world read before proposing, the spine profile or Hyperion, by name (Step 3).
- A genuine schema limit taken to the council skill (When OW Isn't Enough).
- What was checked and how (principles §5).
