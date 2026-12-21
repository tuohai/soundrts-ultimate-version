# El Cid campaign — implementation plan

## Source of truth

Mission names, per-mission objectives, starting forces and player setup are taken
from the Age of Empires Series Wiki scenario pages (fetched via the fandom
`api.php` `action=parse` wikitext endpoint):

- `El_Cid` (campaign overview)
- `Brother_against_Brother`
- `The_Enemy_of_my_Enemy`
- `The_Exile_of_the_Cid`
- `Black_Guards`
- `King_of_Valencia`
- `Reconquista`

Cross-checked against:

- Wikipedia `Age of Empires II: The Conquerors` (campaign synopsis paragraph)
- aoe2db.com `/campaigns` (El Cid — Spanish, 1094, Iberia, 6 missions,
  The Conquerors DLC)

The DE in-game campaign blurb (verbatim from the wiki) is:

> Spain is divided between Christian kingdoms and Moorish kingdoms. In the
> borderlands of Castille, Rodrigo Diaz, called El Cid, gains fame as a general,
> earning respect and unexpected allies even among the Moors. After his
> popularity among the soldiers and peasants leads his jealous king to send him
> into exile, will he manage to establish a fiefdom of his own?

## Real campaign facts that must be reproduced

| # | Official title | Civ | Year | Core objective |
|---|---|---|---|---|
| 1 | Brother against Brother | Spanish | 1072 | Win the trial by combat, destroy Alfonso's castle, bring Alfonso to Sancho |
| 2 | The Enemy of my Enemy | Spanish | 1081 | Meet the Imam, recover 4 relics from the rebel leaders, return them to the Imam |
| 3 | The Exile of the Cid | Saracens | 1081-1087 | Mount Bavieca, destroy Alfonso's castle, join Motamid in Zaragoza, destroy Berenguer's siege workshop, defeat Berenguer |
| 4 | Black Guards | Saracens | 1086-1089 | Rescue King Alfonso, escort him west, destroy the 6 Black Guard docks |
| 5 | King of Valencia | Spanish | 1087-1094 | Defend Denia, flee, take Valencia, defend it until the Wonder is finished |
| 6 | Reconquista | Spanish | 1094-1102 | Defeat Yusuf and the Black Guards; the body of El Cid must not be harmed |

Key structural facts from the wiki that this implementation honours:

- The campaign is the **first in AoE2 to switch civilization between
  scenarios** (Spanish, Spanish, Saracens, Saracens, Spanish, Spanish).
- **El Cid / El Cid Campeador is a key, must-survive unit** in every
  scenario; scenario 6 uses a *dead* El Cid that must not be harmed.
- Scenario 2 collects **4 relics**; scenario 1 has a monastery holding
  relics too.
- The campaign is narrated by **Jimena Díaz**, El Cid's widow.
- Player colour is red; El Cid's allies are the Moors (Motamid) and the
  serfs.
- The hero is a hero unit: **cannot be converted, regenerates 0.5 HP/s**.

## Engine capabilities used

| Feature | Engine support |
|---|---|
| `npc_cid` hero unit | campaign-local `rules.txt` (`is_a knight`, `agro_on_sight 0`, `counterattack_enabled 0`) |
| `npc_cid_mounted` | campaign-local `rules.txt` (`is_a knight`) |
| `npc_alfonso` (captured king) | campaign-local `rules.txt` |
| `npc_imam` (relic receiver) | campaign-local `rules.txt`, `receive_items 1`, `accepted_items relic` |
| `npc_motamid` | campaign-local `rules.txt` |
| relics | AoE2 mod's own `relic` item (has sprite + style) |
| per-scenario civ switch | `default_faction` in `campaign.txt` only applies to the whole campaign → **needs per-chapter override** |
| key-unit survival | `key_unit_killed <type>` trigger |
| item handover | `npc_has_items <npc> relic <n> <sq>` trigger |
| wonder | base `res/rules.txt` `wonder` building |
| diplomacy changes | `alliance`, `set_neutral`, `transfer_units`, `allied_control` |

## Gap to close in the engine

`Campaign.default_faction` is campaign-wide. The real El Cid campaign plays
Spanish in ch. 1-2, **Saracens** in ch. 3-4 and Spanish again in ch. 5-6.

Options:

1. Add a per-chapter faction override in the map file (e.g. `player_faction
   saracens`) — needs engine support.
2. Add `faction <name>` support for the `player` start line — the parser
   already strips `faction <name>` only for `computer_only` lines
   (`_strip_faction_from_items`), so a `player` line with `faction saracens`
   would currently try to spawn a unit class named `saracens`.

**Decision**: implement option 1 — a `player_faction` keyword in the map
definition, read by `MissionGame` when present, falling back to the
campaign-wide `default_faction`. This is generic (any campaign can switch
civ per chapter) and does not change existing campaign behaviour.

## File layout

```
mods/aoe2/single/El Cid/
    campaign.txt        title / synopsis / default_faction / intro
    rules.txt           npc_cid, npc_cid_mounted, npc_alfonso, npc_imam,
                        npc_motamid
    0.txt               cutscene prologue (Jimena's narration)
    1.txt .. 6.txt      the six missions
    ui/style.txt        per-campaign style overrides (hero titles/introductions)
    ui/tts.txt          English strings
    ui-zh/tts.txt       Simplified Chinese (the repo's primary language)
    ui-be|cs|de|es|fr|it|pl|pt-BR|ru|sk|vi/tts.txt   other languages
```

## TTS id block

The campaign uses **9140-9239**, which is free (the AoE2 mod's own `ui/tts.txt`
stops at 9131; Joan of Arc uses 8800-8903; William Wallace uses 8600-8711).

```
9140 campaign title          9160-9165 mission titles
9141 campaign synopsis       9170-9175 mission intros
                             9180-9189 objectives
                             9190-9209 place names
                             9210-9219 item / hero titles
                             9220-9229 hero bios
                             9230-9239 cutscene dialogue
```
