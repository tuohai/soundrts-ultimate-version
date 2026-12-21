# -*- coding: utf-8 -*-
"""Add the ch6 coronation-countdown announcement ids (8897-8899).

8897 = "half the siege is over"     (timer 6  -> 3 min left)
8898 = "the bells will ring soon"    (timer 9  -> 1.5 min left)
8899 = "the bells are about to ring" (timer 11 -> 30 s left)
"""
from __future__ import annotations

import os
import re

BASE = os.path.join("mods", "aoe2", "single", "Joan of Arc")
LANGS = (
    "ui", "ui-be", "ui-cs", "ui-de", "ui-es", "ui-fr", "ui-it",
    "ui-pl", "ui-pt-BR", "ui-ru", "ui-sk", "ui-vi", "ui-zh",
)

NEW = {
    "ui": {
        8897: "Half the siege is over. Hold the citadel a while longer.",
        8898: "The bells of Reims will ring soon. Hold fast.",
        8899: "The bells are about to ring. Hold the citadel!",
    },
    "ui-be": {
        8897: "Палова павінь абароны пройдзена. Трымайце цытадэлю яшчэ трохі.",
        8898: "Званкі Рэімаса зазвоняць хутка. Трымайце.",
        8899: "Званкі ўжо збіраюцца згучаць. Трымайце цытадэлю!",
    },
    "ui-cs": {
        8897: "Polovina obrany je za námi. Ještě chvíli udržte pevnost.",
        8898: "Zvonice v Remeši brzy rozzvoní. Vydržte.",
        8899: "Zvonice už brzy znějí. Držte pevnost!",
    },
    "ui-de": {
        8897: "Die Hälfte der Belagerung ist geschafft. Haltet die Zitadelle noch etwas länger.",
        8898: "Die Glocken von Reims werden bald läuten. Haltet stand.",
        8899: "Die Glocken werden gleich läuten. Haltet die Zitadelle!",
    },
    "ui-es": {
        8897: "Ya has sobrevivido a la mitad del asedio. Aguanta un poco más.",
        8898: "Las campanas de Reims sonar pronto. Resistid.",
        8899: "Las campanas van a sonar. ¡Defended la ciudadela!",
    },
    "ui-fr": {
        8897: "La moitié du siège est surmontée. Tenez encore un peu la citadelle.",
        8898: "Les cloches de Reims vont sonner bientôt. Tenez bon.",
        8899: "Les cloches vont sonner. Tenez la citadelle !",
    },
    "ui-it": {
        8897: "Hai superato metà dell'assedio. Resisti ancora un po' alla cittadella.",
        8898: "Le campane di Reims suoneranno presto. Resistite.",
        8899: "Le campane stanno per suonare. Tenete la cittadella!",
    },
    "ui-pl": {
        8897: "Połowa oblęgi już za tobą. Trzymaj fortecę jeszcze chwilę.",
        8898: "Dzwony w Reims zabrzmią wkrótce. Trzymaj się.",
        8899: "Dzwony zaraz zadzwonią. Trzymaj fortecę!",
    },
    "ui-pt-BR": {
        8897: "Metade do cerco já passou. Aguente a citadela mais um pouco.",
        8898: "Os sinos de Reims vão tocar em breve. Aguente firme.",
        8899: "Os sinos estão prestes a tocar. Defenda a citadela!",
    },
    "ui-ru": {
        8897: "Половина осады позади. Продержите цитадель ещё немного.",
        8898: "Колокола Реймса скоро прозвонят. Держитесь.",
        8899: "Колокола вот-вот прозвонят. Держите цитадель!",
    },
    "ui-sk": {
        8897: "Polovica obliehania je za nami. Ešte chvíľu vydržte pevnosť.",
        8898: "Zvoní v Remeši zaznajú čoskoro. Odolajte.",
        8899: "Zvoní už zaznajú. Držte pevnosť!",
    },
    "ui-vi": {
        8897: "Đã qua nửa thời gian vây hãm. Hãy giữ thành thêm một chút nữa.",
        8898: "Chuông nhà thờ Reims sẽ vang lên sớm. Hãy giữ vững.",
        8899: "Chuông sắp vang lên. Hãy giữ thành!",
    },
    "ui-zh": {
        8897: "围城战已过半，再守住一会儿。",
        8898: "兰斯的钟声很快就要响了，坚持住。",
        8899: "钟声马上就要响了，守住要塞！",
    },
}


def main() -> None:
    for lang in LANGS:
        path = os.path.join(BASE, lang, "tts.txt")
        raw = open(path, "rb").read()
        nl = "\r\n" if b"\r\n" in raw else "\n"
        text = raw.decode("utf-8")
        ids = {
            int(m.group(1))
            for m in (re.match(r"\s*(\d{4,})\s", ln) for ln in text.split(nl))
            if m
        }
        if 8897 in ids:
            print("skip (already present):", path)
            continue
        block = nl.join([
            "",
            "; --- 第六章（康边防守战）加冕倒计时播报 ---",
            "; 8897 = 倒计时过半；8898 = 钟声将响；8899 = 即将加冕。",
            "8897 " + NEW[lang][8897],
            "8898 " + NEW[lang][8898],
            "8899 " + NEW[lang][8899],
            "",
        ])
        lines = text.split(nl)
        anchor = None
        for i, ln in enumerate(lines):
            if ln.strip().startswith("8896 "):
                anchor = i
        if anchor is None:
            new = text.rstrip("\r\n") + nl + block.lstrip(nl) + nl
        else:
            head = nl.join(lines[: anchor + 1])
            tail = nl.join(lines[anchor + 1:])
            new = head + block + tail
        open(path, "wb").write(new.encode("utf-8"))
        print("updated", path)


if __name__ == "__main__":
    main()
