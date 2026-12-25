"""Generate 5-tier faction AI scripts and 13-locale TTS sets for the 5 classic RTS mods.

Run with ``python tools/gen_classic_rts_ai_i18n.py`` from the repository root.
All output is deterministic and idempotent.
"""
from __future__ import annotations

import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MODS = os.path.join(ROOT, "mods")
LOCALES = (
    "ui", "ui-be", "ui-cs", "ui-de", "ui-es", "ui-fr", "ui-it",
    "ui-pl", "ui-pt-BR", "ui-ru", "ui-sk", "ui-vi", "ui-zh",
)
TIERS = ("beginner", "intermediate", "advanced", "expert", "nightmare")
ALIASES = {"easy": "beginner", "aggressive": "intermediate"}

# ---------------------------------------------------------------------------
# 1. AI tiers: per-faction build plans
# ---------------------------------------------------------------------------
# Each faction's plan is a dict describing the rules-driven production chain.
# ``waves`` is a list of (buildings, units) steps, in strict prerequisite order.
# ``tech`` is an optional list of upgrades for higher tiers.
# Every unit/building name is an actual definition in the corresponding rules.txt.

FACTIONS = {
    "starcraft1": {
        "terran": {
            "worker": "scv", "house": "supply_depot", "gas": "refinery",
            "army": [
                ("barracks", ["marine", "firebat"]),
                ("factory", ["vulture", "siege_tank", "goliath"]),
                ("starport", ["wraith", "science_vessel", "battlecruiser"]),
            ],
            "defense": "bunker",
            "tech": ["infantry_weapons", "infantry_weapons_2", "sc1_terran_weapons_3"],
            "tier_units": [["marine"], ["marine", "firebat"], ["vulture", "siege_tank"],
                           ["goliath", "wraith"], ["science_vessel", "battlecruiser"]],
        },
        "protoss": {
            "worker": "probe", "house": "pylon", "gas": "assimilator",
            "army": [
                ("gateway", ["zealot"]),
                ("cybernetics_core", ["dragoon"]),
                ("stargate", ["corsair"]),
                ("robotics_facility", ["reaver"]),
                ("templar_archives", ["high_templar", "dark_templar"]),
                ("fleet_beacon", ["carrier"]),
            ],
            "defense": "photon_cannon",
            "tech": ["protoss_ground_weapons", "protoss_ground_weapons_2", "protoss_plasma_shields"],
            "tier_units": [["zealot"], ["zealot", "dragoon"], ["corsair", "reaver"],
                           ["high_templar", "dark_templar"], ["carrier", "reaver"]],
        },
        "zerg": {
            "worker": "drone", "house": "overlord", "gas": "extractor",
            "army": [
                ("spawning_pool", ["zergling"]),
                ("hydralisk_den", ["hydralisk"]),
                ("lair", ["queen"]),
                ("spire", ["mutalisk"]),
                ("lurker_den", ["lurker"]),
                ("ultralisk_cavern", ["ultralisk"]),
                ("defiler_mound", ["defiler"]),
                ("greater_spire", ["guardian", "devourer"]),
            ],
            "defense": "sunken_colony",
            "tech": ["zerg_melee_1"],
            "tier_units": [["zergling"], ["zergling", "hydralisk"], ["lurker", "mutalisk"],
                           ["ultralisk", "defiler", "queen"], ["guardian", "devourer", "ultralisk"]],
        },
    },
    "starcraft2": {
        "terran": {
            "worker": "scv", "house": "supply_depot", "gas": "refinery",
            "army": [
                ("barracks", ["marine", "marauder"]),
                ("factory", ["hellion", "siege_tank"]),
                ("starport", ["medivac", "viking", "battlecruiser"]),
            ],
            "defense": "bunker",
            "tech": ["sc2_infantry_weapons_1", "sc2_infantry_armor_1"],
            "tier_units": [["marine"], ["marine", "marauder"], ["hellion", "siege_tank"],
                           ["medivac", "viking"], ["battlecruiser", "siege_tank"]],
        },
        "protoss": {
            "worker": "probe", "house": "pylon", "gas": "assimilator",
            "army": [
                ("gateway", ["zealot", "stalker", "sentry"]),
                ("cybernetics_core", ["stalker", "sentry"]),
                ("robotics_facility", ["immortal", "colossus"]),
                ("stargate", ["phoenix", "void_ray", "carrier"]),
            ],
            "defense": "photon_cannon",
            "tech": ["sc2_ground_weapons_1", "sc2_warp_research"],
            "tier_units": [["zealot"], ["zealot", "stalker"], ["sentry", "immortal"],
                           ["colossus", "phoenix"], ["void_ray", "carrier", "immortal"]],
        },
        "zerg": {
            "worker": "drone", "house": "overlord", "gas": "extractor",
            "army": [
                ("spawning_pool", ["zergling", "queen"]),
                ("roach_warren", ["roach"]),
                ("baneling_nest", []),
                ("hydralisk_den", ["hydralisk"]),
                ("lair", ["overlord"]),
                ("spire", ["mutalisk", "corrupter"]),
                ("infestor_pit", ["infestor"]),
            ],
            "defense": "spine_crawler",
            "tech": ["sc2_baneling_speed", "sc2_muscular_augments"],
            "tier_units": [["zergling"], ["zergling", "roach"], ["hydralisk", "roach"],
                           ["mutalisk", "corrupter"], ["infestor", "hydralisk", "ultralisk"]],
        },
    },
    "warcraft1": {
        "human": {
            "worker": "peasant", "house": "farm", "gas": None,
            "army": [("barracks", ["footman", "archer", "knight", "paladin"]),
                     ("stable", ["knight"])],
            "defense": "tower",
            "tech": ["wc1_weapons_1", "wc1_improved_lumber"],
            "tier_units": [["footman"], ["footman", "archer"], ["knight", "archer"],
                           ["paladin", "knight"], ["paladin", "knight", "archer"]],
        },
        "orc": {
            "worker": "peon", "house": "farm", "gas": None,
            "army": [("barracks", ["grunt", "spearman", "raider", "ogrun_mage"])],
            "defense": "tower",
            "tech": ["wc1_weapons_1", "wc1_improved_lumber"],
            "tier_units": [["grunt"], ["grunt", "spearman"], ["raider", "spearman"],
                           ["ogrun_mage", "raider"], ["ogrun_mage", "raider", "grunt"]],
        },
    },
    "warcraft2": {
        "human": {
            "worker": "peasant", "house": "farm", "gas": "oil_rig",
            "army": [
                ("barracks", ["footman", "archer", "mage"]),
                ("stable", ["knight"]),
                ("blacksmith", []),
                ("shipyard", ["battleship"]),
                ("altar_of_storms", []),
            ],
            "defense": "tower",
            "tech": ["wc2_weapons_1"],
            "tier_units": [["footman"], ["footman", "archer"], ["knight", "mage"],
                           ["battleship", "knight"], ["mage", "knight", "battleship"]],
        },
        "orc": {
            "worker": "peon", "house": "farm", "gas": "oil_rig",
            "army": [
                ("barracks", ["grunt", "spearman", "catapult"]),
                ("temple_of_the_damned", ["death_knight"]),
                ("shipyard", ["battleship"]),
                ("blacksmith", []),
            ],
            "defense": "tower",
            "tech": ["wc2_weapons_1"],
            "tier_units": [["grunt"], ["grunt", "spearman"], ["catapult", "spearman"],
                           ["death_knight", "catapult"], ["death_knight", "battleship", "catapult"]],
        },
    },
    "warcraft3": {
        "human": {
            "worker": "peasant", "house": "farm", "gas": None,
            "army": [("barracks", ["footman", "priest", "knight"]),
                     ("altar_of_kings", ["paladin"]),
                     ("arcane_vault", [])],
            "defense": "scout_tower",
            "tech": ["wc3_weapons_1"],
            "tier_units": [["footman"], ["footman", "priest"], ["knight", "priest"],
                           ["paladin", "knight"], ["paladin", "knight", "priest"]],
        },
        "orc": {
            "worker": "peon", "house": "farm", "gas": None,
            "army": [("barracks", ["grunt"]),
                     ("altar_of_storms", ["blade_master"]),
                     ("grarrison", ["shaman", "raider"]),
                     ("lumber_mill", [])],
            "defense": "watch_tower",
            "tech": ["wc3_weapons_1"],
            "tier_units": [["grunt"], ["grunt", "raider"], ["shaman", "raider"],
                           ["blade_master", "raider"], ["blade_master", "shaman", "raider"]],
        },
        "undead": {
            "worker": "ghoul", "house": "ziggurat", "gas": None,
            "army": [("crypt", ["ghoul", "abomination"]),
                     ("altar_of_darkness", ["death_knight"]),
                     ("necropolis", ["ghoul"])],
            "defense": "undead_plague_tower",
            "tech": ["wc3_weapons_1"],
            "tier_units": [["ghoul"], ["ghoul", "necromancer"], ["abomination", "necromancer"],
                           ["death_knight", "abomination"], ["death_knight", "abomination", "necromancer"]],
        },
        "night_elf": {
            "worker": "wisp", "house": "moon_well", "gas": None,
            "army": [("hunters_hall", ["archer", "huntress"]),
                     ("altar_of_elders", ["demon_hunter"]),
                     ("ancient_protector", [])],
            "defense": "ancient_protector",
            "tech": ["wc3_weapons_1"],
            "tier_units": [["archer"], ["archer", "huntress"], ["huntress", "druid_of_the_claw"],
                           ["demon_hunter", "huntress"], ["demon_hunter", "druid_of_the_claw", "huntress"]],
        },
    },
}

TIER_PARAMS = {
    "beginner": dict(defeat_score=10, counter_skill=25, watchdog=900, workers=8,
                     constant_attacks=0, research=0, attack_ratio=200, expand=0,
                     start_bonus=(), train=100, gather=100, build=100, hp=100),
    "intermediate": dict(defeat_score=20, counter_skill=50, watchdog=660, workers=12,
                         constant_attacks=1, research=1, attack_ratio=150, expand=1,
                         start_bonus=(), train=90, gather=90, build=90, hp=100),
    "advanced": dict(defeat_score=40, counter_skill=75, watchdog=540, workers=16,
                     constant_attacks=1, research=1, attack_ratio=120, expand=2,
                     start_bonus=(), train=75, gather=75, build=75, hp=105),
    "expert": dict(defeat_score=80, counter_skill=90, watchdog=420, workers=20,
                   constant_attacks=1, research=1, attack_ratio=100, expand=3,
                   start_bonus=(), train=60, gather=60, build=60, hp=110),
    "nightmare": dict(defeat_score=200, counter_skill=100, watchdog=300, workers=24,
                      constant_attacks=1, research=1, attack_ratio=80, expand=4,
                      start_bonus=(), train=50, gather=50, build=50, hp=120),
}


def ai_script_name(mod, faction, tier):
    return "%s_%s_%s" % (mod.replace("starcraft", "sc").replace("warcraft", "wc")[:3],
                         faction, tier if tier not in ALIASES else ALIASES[tier])


def build_ai_txt(mod, factions):
    prefix = mod.replace("starcraft", "sc").replace("warcraft", "wc")[:3]
    lines = [
        "; %s — five standard AI difficulties per faction rule-driven." % mod,
        "; Tiers: beginner, intermediate, advanced, expert, nightmare",
        "; easy -> beginner, aggressive -> intermediate (legacy aliases).",
        "; ``clear`` drops res/ai.txt so no tier falls back to another mod.",
        "",
        "clear",
        "",
    ]
    for tier in TIERS:
        p = TIER_PARAMS[tier]
        tier_idx = TIERS.index(tier)
        lines.append("; ===========================================================================")
        lines.append("; %s" % tier.upper())
        lines.append("; ===========================================================================")
        lines.append("")
        for faction, plan in factions.items():
            name = "%s_%s_%s" % (prefix, faction, tier)
            worker = plan["worker"]
            house = plan["house"]
            gas = plan["gas"]
            lines.append("def %s" % name)
            lines.append("defeat_score %d" % p["defeat_score"])
            lines.append("counter_skill %d" % p["counter_skill"])
            if p["start_bonus"]:
                lines.append("starting_resources %s" % " ".join(str(x) for x in p["start_bonus"]))
            if p["train"] != 100:
                lines.append("train_time %d" % p["train"])
                lines.append("research_time %d" % p["train"])
                lines.append("build_time %d" % p["build"])
                lines.append("gather_time %d" % p["gather"])
            if p["hp"] != 100:
                lines.append("unit_hp %d" % p["hp"])
            lines.append("watchdog %d" % p["watchdog"])
            if p["constant_attacks"]:
                lines.append("constant_attacks 1")
            if p["research"]:
                lines.append("research 1")
            lines.append("workers %d" % p["workers"])
            if p["expand"]:
                lines.append("expand %d" % p["expand"])
            lines.append("attack_ratio %d" % p["attack_ratio"])
            if "if_attacked" in plan and tier_idx >= 3:
                lines.append("if_attacked %s" % plan["if_attacked"])
            lines.append("label %s_loop" % name)

            # Opening: workers + house + first production building
            first_bld, first_units = plan["army"][0]
            first_unit = first_units[0] if first_units else plan["tier_units"][0][0]
            w0 = 5 + tier_idx
            lines.append("get %d %s 1 %s 1 %s" % (w0, worker, house, first_bld))
            lines.append("get %d %s %d %s" % (w0 + 2 + tier_idx, worker, 2 + tier_idx, first_unit))

            # Gas / second building wave from intermediate onwards
            if gas and tier_idx >= 1:
                lines.append("get 1 %s 1 %s" % (gas, house))
            elif tier_idx >= 1:
                lines.append("get 1 %s" % house)

            # Progressive army waves; higher tiers unlock deeper tech branches
            for step, (bld, bld_units) in enumerate(plan["army"][1:], 1):
                if tier_idx < step:
                    continue
                if bld == "necropolis":
                    continue  # already owned starting town hall
                unit_choices = [u for u in bld_units if u != "overlord"] or bld_units
                picks = unit_choices[: min(len(unit_choices), 1 + tier_idx // 2)]
                count = 1 + tier_idx // 2
                parts = ["1 %s" % bld]
                parts.extend("%d %s" % (count, u) for u in picks)
                if tier_idx >= 2:
                    parts.insert(0, "1 %s" % house)
                lines.append("get %s" % " ".join(parts))
                if tier_idx >= 2:
                    lines.append("attack")

            # Upgrades at advanced+
            if tier_idx >= 2 and plan["tech"]:
                up = plan["tech"][min(tier_idx - 2, len(plan["tech"]) - 1)]
                lines.append("get 1 %s" % up)

            # Main army wave (scales with tier), then attack for aggressive tiers
            core = plan["tier_units"][tier_idx]
            army = []
            for i, u in enumerate(core):
                army.append("%d %s" % (3 + tier_idx + i, u))
            army.insert(0, "%d %s" % (p["workers"] - w0, worker))
            army.insert(1, "%d %s" % (1 + tier_idx // 2, house))
            if tier_idx >= 3 and plan["defense"] and plan["defense"] != "ancient_protector":
                army.append("1 %s" % plan["defense"])
            lines.append("get %s" % " ".join(army))
            if tier_idx >= 3:
                lines.append("attack")
            lines.append("goto %s_loop" % name)
            lines.append("")
    return "\n".join(lines)


def update_rules_faction_maps(mod, prefix, factions):
    path = os.path.join(MODS, mod, "rules.txt")
    with open(path, encoding="utf-8") as f:
        text = f.read()
    for faction in factions:
        # Replace existing 4-tier map (easy/intermediate/aggressive/beginner)
        pattern = re.compile(
            r"(?m)^easy %s_%s_easy\n"
            r"intermediate %s_%s_easy\n"
            r"aggressive %s_%s_easy\n"
            r"beginner %s_%s_easy$"
            % ((prefix, faction) * 4)
        )
        replacement = "\n".join(
            [
                "beginner %s_%s_beginner" % (prefix, faction),
                "intermediate %s_%s_intermediate" % (prefix, faction),
                "advanced %s_%s_advanced" % (prefix, faction),
                "expert %s_%s_expert" % (prefix, faction),
                "nightmare %s_%s_nightmare" % (prefix, faction),
                "easy %s_%s_beginner" % (prefix, faction),
                "aggressive %s_%s_intermediate" % (prefix, faction),
            ]
        )
        text, n = pattern.subn(replacement, text)
        if n == 0:
            # Already upgraded to the 5-tier map: verify it is present.
            assert replacement in text, (mod, faction)
            continue
        assert n == 1, (mod, faction, n)
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)


# ---------------------------------------------------------------------------
# 2. Multi-language TTS dictionaries (12 locales × ~207 unique strings)
# ---------------------------------------------------------------------------
# Keys are exact English strings from the 5 mods' ui/tts.txt.  Each locale maps
# every unique English string to a localized phrase.
LOCALE_NAMES = {
    "be": "Belarusian", "cs": "Czech", "de": "German", "es": "Spanish",
    "fr": "French", "it": "Italian", "pl": "Polish", "pt-BR": "Brazilian Portuguese",
    "ru": "Russian", "sk": "Slovak", "vi": "Vietnamese", "zh": "Chinese",
}


def _en_strings_for_mods(mods):
    strings = {}
    for mod in mods:
        path = os.path.join(MODS, mod, "ui", "tts.txt")
        with open(path, encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if not line or line.startswith(";"):
                    continue
                parts = line.split(None, 1)
                if len(parts) == 2 and parts[0].isdigit():
                    strings[parts[1]] = parts[0]
    return strings


def _build_translation_tables():
    """Return {locale: {english: translated}} covering all 207 English strings."""
    from classic_rts_i18n_catalog import ALL_LOCALES, BRANDS, SUBTITLES
    from classic_rts_i18n_extra import EXTRA_TERMS, LOCALES
    from classic_rts_i18n_phrases import PHRASES

    strings = sorted(_en_strings_for_mods(FACTIONS))
    tables = {}
    for loc in LOCALES:
        data = ALL_LOCALES[loc]
        li = LOCALES.index(loc)
        terms = dict(data["terms"])
        for word, values in EXTRA_TERMS.items():
            terms[word] = values[li]
        for word, values in PHRASES.items():
            terms[word] = values[li]
        suffix = data["suffix_map"]
        connector = data["of"]
        phrases = data["phrases"]
        table = {}
        for en in strings:
            if en in phrases:
                table[en] = phrases[en]
            elif re.match(r"^(StarCraft|Warcraft) \d: ", en):
                continue  # filled in from SUBTITLES below
            elif en.startswith(("星际争霸", "魔兽争霸")):
                continue  # Chinese fallback labels, filled in from SUBTITLES below
            elif en in BRANDS[loc]:
                table[en] = BRANDS[loc][en]
            elif en in terms:
                table[en] = terms[en]
            elif " of the " in en:
                head, tail = en.split(" of the ", 1)
                assert head in terms and tail in suffix, (loc, en)
                table[en] = (
                    terms[head] + connector + suffix[tail]
                    if connector not in (" ", "")
                    else terms[head] + " " + suffix[tail]
                )
            elif " of " in en:
                head, tail = en.split(" of ", 1)
                assert head in terms and tail in suffix, (loc, en)
                table[en] = terms[head] + connector + suffix[tail]
            else:
                words = en.split(" ")
                assert all(w in terms for w in words), (loc, en)
                table[en] = (
                    connector.join(terms[w] for w in words)
                    if connector not in (" ", "")
                    else " ".join(terms[w] for w in words)
                )
            assert table[en].strip(), (loc, en)
        tables[loc] = table
    # Localized game titles (including the Chinese fallback labels in ui/tts.txt).
    title_keys = (
        ("StarCraft 1: Brood War", "星际争霸1：母巢之战", "StarCraft", 1),
        ("StarCraft 2: Legacy of the Void", "星际争霸2：虚空之遗", "StarCraft", 2),
        ("Warcraft 1: Orcs & Humans", "魔兽争霸1：人类与兽人", "Warcraft", 1),
        ("Warcraft 2: Beyond the Dark Portal", "魔兽争霸2：黑暗之门", "Warcraft", 2),
        ("Warcraft 3: Reign of Chaos", "魔兽争霸3：混乱之治", "Warcraft", 3),
    )
    for loc in LOCALES:
        for idx, (en_key, zh_key, brand, num) in enumerate(title_keys):
            localized = "%s %d: %s" % (BRANDS[loc][brand], num, SUBTITLES[loc][idx])
            tables[loc][en_key] = localized
            tables[loc][zh_key] = localized
    return tables


def _translate_tts(en_text, loc, tables, subtitle_lookup):
    if en_text in tables[loc]:
        return tables[loc][en_text]
    m = re.match(r"^(StarCraft|Warcraft) (\d): (.*)$", en_text)
    if m:
        brand, num, sub = m.groups()
        return "%s %s: %s" % (BRANDS[loc][brand], num, subtitle_lookup[loc][sub])
    return en_text


def write_localized_tts(mod, tables, subtitle_lookup):
    src = os.path.join(MODS, mod, "ui", "tts.txt")
    with open(src, encoding="utf-8") as f:
        lines = f.read().splitlines()
    for loc, table in sorted(tables.items()):
        out_dir = os.path.join(MODS, mod, "ui-" + loc)
        os.makedirs(out_dir, exist_ok=True)
        out = ["; coding: utf-8", "; %s localized menu labels (%s)" % (mod, loc), ""]
        comment = False
        for line in lines:
            s = line.strip()
            if not s or s.startswith(";"):
                # Keep section comments from the English file, but avoid a
                # duplicate "; coding: utf-8" header and English title line.
                if not (s.startswith(";") and (s.startswith("; coding:") or not comment)):
                    if s.startswith(";"):
                        comment = True
                    out.append(line)
                continue
            m = re.match(r"^(\d+)([ \t]+)(.*)$", line)
            if m:
                ident, sep, text = m.groups()
                out.append("%s%s%s" % (
                    ident, sep, _translate_tts(text.strip(), loc, tables, subtitle_lookup)
                ))
            else:
                out.append(line)
        with open(os.path.join(out_dir, "tts.txt"), "w", encoding="utf-8", newline="\n") as f:
            f.write("\n".join(out) + "\n")


def main():
    for mod, factions in FACTIONS.items():
        prefix = mod.replace("starcraft", "sc").replace("warcraft", "wc")[:3]
        ai_path = os.path.join(MODS, mod, "ai.txt")
        with open(ai_path, "w", encoding="utf-8", newline="\n") as f:
            f.write(build_ai_txt(mod, factions))
        update_rules_faction_maps(mod, prefix, factions)
        print("AI + rules:", mod, len(factions), "factions x 5 tiers")
    from classic_rts_i18n_catalog import SUBTITLES
    subtitle_lookup = {}
    keys = ("Brood War", "Legacy of the Void", "Orcs & Humans",
            "Beyond the Dark Portal", "Reign of Chaos")
    for loc, subs in SUBTITLES.items():
        subtitle_lookup[loc] = dict(zip(keys, subs))
    tables = _build_translation_tables()
    for mod in FACTIONS:
        write_localized_tts(mod, tables, subtitle_lookup)
    print("English strings:", len(_en_strings_for_mods(FACTIONS)),
          "locales:", len(tables))



if __name__ == "__main__":
    main()
