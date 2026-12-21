# -*- coding: utf-8 -*-
"""Update the ch6 intro text (8815) so it names the real citadel square (e6)."""
from __future__ import annotations

import os
import re

BASE = os.path.join("mods", "aoe2", "single", "Joan of Arc")
LANGS = (
    "ui", "ui-be", "ui-cs", "ui-de", "ui-es", "ui-fr", "ui-it",
    "ui-pl", "ui-pt-BR", "ui-ru", "ui-sk", "ui-vi", "ui-zh",
)

NEW = {
    "ui": "Hold Compiègne (e6) against the English and Burgundian assault until Charles VII is crowned at Reims. The Oise bridge at e4 is the only crossing — when the crown lands, escort Joan over it to safety.",
    "ui-be": "Трымай Камп'ень (e6) супраць нападу англаў і бургундаў, пакуль Карл VII не будзе каранаваны ў Рэімесе. Мост на Уазі (e4) — адзіны пераход; калі настане каранацыя, правядзі Жанну праз яго ў бяспеку.",
    "ui-cs": "Drž Compiègne (e6) proti spojenému anglicko-burgundskému útoku, dokud Karel VII. nebude korunován v Remeši. Most přes Oise na e4 je jediný přechod — až zazvoní korunace, převeď Janu přes něj v bezpečí.",
    "ui-de": "Halte Compiègne (e6) gegen den vereinten englisch-burgundischen Angriff, bis Karl VII. in Reims gekrönt ist. Die Oise-Brücke bei e4 ist der einzige Übergang — wenn die Krone fällt, bringe Johanna sicher über sie.",
    "ui-es": "Mantén Compiègne (e6) frente al asalto combinado inglés-burgundés hasta que Carlos VII sea coronado en Reims. El puente sobre el Oise en e4 es el único paso: cuando caiga la corona, lleva a Juana a salvo al otro lado.",
    "ui-fr": "Tiens Compiègne (e6) face à l'assaut combiné anglo-bourguignon jusqu'au sacre de Charles VII à Reims. Le pont sur l'Oise en e4 est le seul passage — quand la couronne tombe, fais passer Jeanne de l'autre côté.",
    "ui-it": "Tieni Compiègne (e6) contro l'attacco combinato inglese-borgognone finché Carlo VII non viene incoronato a Reims. Il ponte sull'Oise in e4 è l'unico passaggio: quando arriva la corona, porta Giovanna al sicuro dall'altra parte.",
    "ui-pl": "Trzymaj Compiègne (e6) przeciw połączonemu atakowi angielsko-burgundzkiemu, aż Karol VII zostanie koronowany w Reims. Most na Oise przy e4 to jedyne przejście — gdy padnie korona, przeprowadź Joannę na drugą stronę.",
    "ui-pt-BR": "Mantenha Compiègne (e6) contra o ataque combinado britânico-burgundês até que Carlos VII seja coroado em Reims. A ponte sobre o Oise em e4 é a única passagem — quando a coroa chegar, leve Joana para a segurança.",
    "ui-ru": "Держи Компьень (e6) против объединённого англо-бургундского натиска, пока Карл VII не будет коронован в Реймсе. Мост через Уазу у e4 — единственный переход; когда придёт корона, переведи Жанну в безопасность.",
    "ui-sk": "Drž Compiègne (e6) proti spoločenému anglicko-burgundskému útoku, kým nebude Karol VII. korunovaný v Remeši. Most cez Oise pri e4 je jediný prechod — keď padne koruna, preveď Janu na druhú stranu.",
    "ui-vi": "Giữ Compiègne (e6) chống lại cuộc tấn công kết hợp của Anh và Burgundy cho đến khi Charles VII đăng quang tại Reims. Cầu Oise ở e4 là lối đi duy nhất — khi vương miện đến, hãy đưa Joan qua an toàn.",
    "ui-zh": "守住康边（e6）抵御英军与勃艮第人的联合进攻，直到查理七世在兰斯完成加冕。瓦兹河桥（e4）是唯一的通道——加冕之后，护送贞德过桥脱身。",
}


def main() -> None:
    for lang in LANGS:
        path = os.path.join(BASE, lang, "tts.txt")
        raw = open(path, "rb").read()
        nl = "\r\n" if b"\r\n" in raw else "\n"
        text = raw.decode("utf-8")
        lines = text.split(nl)
        changed = False
        for i, ln in enumerate(lines):
            m = re.match(r"^(\s*)8815\s+(.*)$", ln)
            if m:
                lines[i] = m.group(1) + "8815 " + NEW[lang]
                changed = True
        if not changed:
            print("!! 8815 not found in", path)
            continue
        open(path, "wb").write(nl.join(lines).encode("utf-8"))
        print("updated 8815 in", path)


if __name__ == "__main__":
    main()
