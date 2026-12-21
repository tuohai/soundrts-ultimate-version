# -*- coding: utf-8 -*-
"""Append the StarCraft shield-layer TTS entries to every res/ui*/tts.txt.

The engine talks about the new shield layer through a handful of message
ids (see ``soundrts/msgparts.py``).  Every localized ``tts.txt`` needs the
matching phrase, otherwise the attribute panel would read a bare number.
"""
from pathlib import Path

#: id -> {locale: phrase}
ENTRIES = {
    7801: {
        "en": "shield",
        "zh": "护盾",
        "be": "шчыт",
        "cs": "štít",
        "de": "Schild",
        "es": "escudo",
        "fr": "bouclier",
        "it": "scudo",
        "pl": "osłona",
        "pt-BR": "escudo",
        "ru": "щит",
        "sk": "štít",
        "vi": "khiên",
    },
    7802: {
        "en": "maximum shield",
        "zh": "最大护盾",
        "be": "максімальны шчыт",
        "cs": "maximální štít",
        "de": "maximales Schild",
        "es": "escudo máximo",
        "fr": "bouclier maximal",
        "it": "scudo massimo",
        "pl": "maksymalna osłona",
        "pt-BR": "escudo máximo",
        "ru": "максимальный щит",
        "sk": "maximálny štít",
        "vi": "khiên tối đa",
    },
    7803: {
        "en": "shield regeneration",
        "zh": "护盾回复",
        "be": "рэгенерацыя шчыта",
        "cs": "regenerace štítu",
        "de": "Schildregeneration",
        "es": "regeneración de escudo",
        "fr": "régénération du bouclier",
        "it": "rigenerazione dello scudo",
        "pl": "regeneracja osłony",
        "pt-BR": "regeneração de escudo",
        "ru": "восстановление щита",
        "sk": "regenerácia štítu",
        "vi": "hồi phục khiên",
    },
    7804: {
        "en": "shield regeneration cooldown",
        "zh": "护盾回复冷却",
        "be": "чакаўка рэгенерацыі шчыта",
        "cs": "ochlazení regenerace štítu",
        "de": "Abklingzeit der Schildregeneration",
        "es": "tiempo de espera de regeneración de escudo",
        "fr": "temps de recharge de régénération du bouclier",
        "it": "tempo di attesa della rigenerazione dello scudo",
        "pl": "odnowienie regeneracji osłony",
        "pt-BR": "espera da regeneração de escudo",
        "ru": "восстановление щита: задержка",
        "sk": "ochladenie regenerácie štítu",
        "vi": "thời gian chờ hồi phục khiên",
    },
    7805: {
        "en": "shield regeneration delay",
        "zh": "护盾回复前摇",
        "be": "затрымка рэгенерацыі шчыта",
        "cs": "prodleva regenerace štítu",
        "de": "Verzögerung der Schildregeneration",
        "es": "preparación de regeneración de escudo",
        "fr": "préparation de régénération du bouclier",
        "it": "preparazione della rigenerazione dello scudo",
        "pl": "przygotowanie regeneracji osłony",
        "pt-BR": "preparação da regeneração de escudo",
        "ru": "восстановление щита: подготовка",
        "sk": "predĺženie regenerácie štítu",
        "vi": "độ trễ hồi phục khiên",
    },
    7806: {
        "en": "attack-move",
        "zh": "进攻移动",
        "be": "атака з перамешваннем",
        "cs": "útok s přesunem",
        "de": "Angriff mit Bewegung",
        "es": "atacar moviéndose",
        "fr": "attaque en se déplaçant",
        "it": "attacco in movimento",
        "pl": "atak z ruchem",
        "pt-BR": "atacar movendo",
        "ru": "атака с перемещением",
        "sk": "útok s presunom",
        "vi": "tiến công di chuyển",
    },
    7807: {
        "en": "warp-in",
        "zh": "折跃传送",
        "be": "скасаванне пераносу",
        "cs": "průrazový teleport",
        "de": "Warp-Sprung",
        "es": "aparición por salto",
        "fr": "apparition par téléportation",
        "it": "comparsa a warp",
        "pl": "skok wymiarowy",
        "pt-BR": "aparecer por salto",
        "ru": "телепортация",
        "sk": "skoková teleportácia",
        "vi": "dịch chuyển xuất hiện",
    },
    7808: {
        "en": "nydus canal",
        "zh": "虫道",
        "be": "канал ныдус",
        "cs": "nidusový kanál",
        "de": "Nyduskanal",
        "es": "canal nydus",
        "fr": "canal nydus",
        "it": "canale nydus",
        "pl": "kanał nydus",
        "pt-BR": "canal nydus",
        "ru": "нидус-канал",
        "sk": "nidusový kanál",
        "vi": "đường hầm nydus",
    },
    7809: {
        "en": "building burning",
        "zh": "建筑燃烧",
        "be": "будынак гарыць",
        "cs": "hořící budova",
        "de": "Brennendes Gebäude",
        "es": "edificio en llamas",
        "fr": "bâtiment en feu",
        "it": "edificio in fiamme",
        "pl": "płonący budynek",
        "pt-BR": "edifício em chamas",
        "ru": "здание горит",
        "sk": "horiaca budova",
        "vi": "công trình đang cháy",
    },
}

#: locale folder suffix -> key inside ENTRIES
LOCALES = {
    "ui": "en",
    "ui-be": "be",
    "ui-cs": "cs",
    "ui-de": "de",
    "ui-es": "es",
    "ui-fr": "fr",
    "ui-it": "it",
    "ui-pl": "pl",
    "ui-pt-BR": "pt-BR",
    "ui-ru": "ru",
    "ui-sk": "sk",
    "ui-vi": "vi",
    "ui-zh": "zh",
}


def main():
    root = Path("res")
    for folder, locale in LOCALES.items():
        path = root / folder / "tts.txt"
        if not path.is_file():
            print("skip (missing):", path)
            continue
        text = path.read_text(encoding="utf-8")
        existing = set()
        for line in text.splitlines():
            stripped = line.strip()
            if not stripped:
                continue
            head = stripped.split(None, 1)[0]
            if head.isdigit():
                existing.add(int(head))
        added = []
        for tid, phrases in ENTRIES.items():
            if tid in existing:
                continue
            added.append("%d\t%s" % (tid, phrases[locale]))
        if not added:
            print("up to date:", path)
            continue
        if not text.endswith("\n"):
            text += "\n"
        text += "\n".join(added) + "\n"
        path.write_text(text, encoding="utf-8")
        print("updated:", path, "+%d" % len(added))


if __name__ == "__main__":
    main()
