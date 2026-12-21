# -*- coding: utf-8 -*-
"""Add the new ch6 text ids (8893-8896) to every Joan UI language."""
from __future__ import annotations

import os
import re

BASE = os.path.join("mods", "aoe2", "single", "Joan of Arc")
LANGS = (
    "ui", "ui-be", "ui-cs", "ui-de", "ui-es", "ui-fr", "ui-it",
    "ui-pl", "ui-pt-BR", "ui-ru", "ui-sk", "ui-vi", "ui-zh",
)

# 8893 = Oise bridge (place name)
# 8894 = English siege ring (place name)
# 8895 = coronation cut_scene
# 8896 = Joan escapes across the bridge (victory cut_scene)
NEW = {
    "ui": {
        8893: "Oise bridge",
        8894: "English siege ring",
        8895: "The bells of Reims ring out: Charles VII is crowned! The siege of Compiègne holds, but Joan is surrounded. The only way out is across the Oise bridge.",
        8896: "Joan mounts her horse and slips across the Oise bridge, safe at last. France shall rise again.",
    },
    "ui-be": {
        8893: "Мост на Уазі",
        8894: "Англійскі апалаган",
        8895: "Званкі Рэімасу ўзгучаць: Карл VII каранаваны! Асада Камп'ень трымаецца, але Жанна акажаная ад усіх. Адзіны выхад — праз мост на Уазі.",
        8896: "Жанна садзійвае коня і пераходзіць праз мост на Уазі ў бяспеку. Францыя ўзнімецца.",
    },
    "ui-cs": {
        8893: "Most přes Oise",
        8894: "Anglické obklíčení",
        8895: "Zvonice v Remeši znějí: Karel VII je korunován! Obrana Compiègne drží, ale Jana je obklopena. Jediná cesta vede přes most přes Oise.",
        8896: "Jana nasedne na koně a přejede most přes Oise v bezpečí. Francie povstane.",
    },
    "ui-de": {
        8893: "Brücke über der Oise",
        8894: "Englischer Belagerungsring",
        8895: "Die Glocken von Reims erklingen: Karl VII. ist gekrönt! Die Belagerung von Compiègne hält, doch Johanna ist umzingelt. Der einzige Weg führt über die Oise-Brücke.",
        8896: "Johanna schwingt sich aufs Pferd und entkommt über die Oise-Brücke in Sicherheit. Frankreich wird erstehen.",
    },
    "ui-es": {
        8893: "Puente sobre el Oise",
        8894: "Cercado inglés",
        8895: "Suenan las campanas de Reims: ¡Carlos VII está coronado! La defensa de Compiègne resiste, pero Juana está rodeada. La única salida es el puente sobre el Oise.",
        8896: "Juana monta su caballo y cruza el puente sobre el Oise a salvo. Francia resucitará.",
    },
    "ui-fr": {
        8893: "Pont sur l'Oise",
        8894: "Cercle d'assaut anglais",
        8895: "Les cloches de Reims résonnent : Charles VII est couronné ! La défense de Compiègne tient, mais Jeanne est cernée. La seule sortie est le pont sur l'Oise.",
        8896: "Jeanne enfourche son cheval et franchit le pont sur l'Oise en sécurité. La France ressuscitera.",
    },
    "ui-it": {
        8893: "Ponte sull'Oise",
        8894: "Assedio inglese",
        8895: "Le campane di Reims suonano: Carlo VII è incoronato! La difesa di Compiègne regge, ma Giovanna è circondata. L'unica via d'uscita è il ponte sull'Oise.",
        8896: "Giovanna sale a cavallo e attraversa il ponte sull'Oise in salvo. La Francia risorgerà.",
    },
    "ui-pl": {
        8893: "Most na Oise",
        8894: "Angielska oblega",
        8895: "Dzwoni w Reims biją: Karol VII został koronowany! Obrona Compiègne się trzyma, ale Joanna jest otoczona. Jedyną drogą ucieczki jest most na Oise.",
        8896: "Joanna dosiada konia i przeprawia się przez most na Oise w bezpieczeństwo. Francja odżyje.",
    },
    "ui-pt-BR": {
        8893: "Ponte sobre o Oise",
        8894: "Cerco inglês",
        8895: "Os sinos de Reims tocam: Carlos VII está coroado! A defesa de Compiègne resiste, mas Joana está cercada. A única saída é a ponte sobre o Oise.",
        8896: "Joana monta o cavalo e atravessa a ponte sobre o Oise em segurança. A França vai renascer.",
    },
    "ui-ru": {
        8893: "Мост через Уазу",
        8894: "Английское кольцо осады",
        8895: "Звонит колокол Реймса: Карл VII коронован! Оборона Компьень держится, но Жанна окружена. Единственный выход — мост через Уазу.",
        8896: "Жанна садится на коня и переходит мост через Уазу в безопасности. Франция поднимется.",
    },
    "ui-sk": {
        8893: "Most cez Oise",
        8894: "Anglické obkläčenie",
        8895: "Zvoní zvony v Remeši: Karol VII. je korunovaný! Obrana Compiègne vydrží, ale Jana je obklopená. Jediná cesta von je most cez Oise.",
        8896: "Jana nasadne na koňa a prejde cez most na Oise v bezpečí. Francía vstane.",
    },
    "ui-vi": {
        8893: "Cầu qua sông Oise",
        8894: "Vòng vây tiếng Anh",
        8895: "Chuông nhà thờ Reims vang lên: Charles VII đã đăng quang! Thành Compiègne vẫn giữ được, nhưng Joan đã bị vây khốn. Lối thoát duy nhất là qua cầu Oise.",
        8896: "Joan nhảy lên ngựa và thoát qua cầu Oise trong an toàn. Pháp sẽ phồn sinh.",
    },
    "ui-zh": {
        8893: "瓦兹河桥",
        8894: "英军围城圈",
        8895: "兰斯的钟声响起：查理七世加冕了！康边的守备还在，但贞德已被团团围住。唯一的出路是瓦兹河上的那座桥。",
        8896: "贞德翻身上马，从瓦兹河桥上安然脱身。法兰西必将复兴。",
    },
}


def main() -> None:
    for lang in LANGS:
        path = os.path.join(BASE, lang, "tts.txt")
        raw = open(path, "rb").read()
        nl = "\r\n" if b"\r\n" in raw else "\n"
        text = raw.decode("utf-8")
        if 8895 in [int(m.group(1)) for m in
                    (re.match(r"\s*(\d{4,})\s", ln) for ln in text.split(nl))
                    if m]:
            print("skip (already present):", path)
            continue
        block = nl.join([
            "",
            "; --- 第六章（康边防守战）新增文本 ---",
            "; 8893/8894 是地名（瓦兹河桥 / 英军围城圈），",
            "; 8895 是加冕剧情台词，8896 是贞德过桥逃脱的胜利台词。",
            "8893 " + NEW[lang][8893],
            "8894 " + NEW[lang][8894],
            "8895 " + NEW[lang][8895],
            "8896 " + NEW[lang][8896],
            "",
        ])
        # insert right after the ch5 objective block (8856-8858) if present
        anchor = None
        for i, ln in enumerate(text.split(nl)):
            if ln.strip().startswith("8858 "):
                anchor = i
        if anchor is None:
            # fall back: append at the end
            new = text.rstrip("\r\n") + nl + block.lstrip(nl) + nl
        else:
            lines = text.split(nl)
            head = nl.join(lines[: anchor + 1])
            tail = nl.join(lines[anchor + 1:])
            new = head + block + tail
        open(path, "wb").write(new.encode("utf-8"))
        print("updated", path)


if __name__ == "__main__":
    main()
