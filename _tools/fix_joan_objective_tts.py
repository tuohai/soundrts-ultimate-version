"""Give every Joan of Arc language a dedicated set of objective strings.

Background (user-reported bug, 2026-10-25):
  ch5 objective 2 pointed at tts id 8830, which is the *ch1 cut_scene*
  line ("The Dauphin reads the letter and falls to his knees...").
  The player therefore saw a piece of narration in the F9 objective
  list instead of a mission goal.

  The underlying cause was an id collision: 8830 used to hold the
  ch5 objective text and was later repurposed as a cut_scene line by
  _tools/update_ch1_tts.py, while 5.txt still referenced it.

  Two more latent problems are fixed here:
    * ch5 objectives 1/3 used the generic 8829 / 8831 strings, which
      describe a different set of goals (8829 = "the lower Loire
      outpost", 8831 = "every English tower and castle") than what
      ch5 actually asks for (the three bridge towns).
    * ids 8839 / 8853 / 8854 / 8855 (the ch2 objectives) were only
      defined in ui-zh/tts.txt.  Every other language fell back to
      the English text via the global tts lookup, so a French or
      German player read the ch2 objectives in English.

This script rewrites the objective block of every language file so
that all of them define the same ids with translated text:

    8839  ch2 obj 1   Escort Joan to Blois
    8853  ch2 obj 2   Deliver six supply carts to the Orleans town center
    8854  ch2 obj 3   Advance to the Castle Age
    8855  ch2 obj 4   Destroy one English castle
    8856  ch5 obj 1   Capture Meung-sur-Loire
    8857  ch5 obj 2   Capture Beaugency
    8858  ch5 obj 3   Capture Jallains

The cut_scene ids (8826, 8830, 8834-8838) are left untouched.
"""
from __future__ import annotations

import io
import os
import re

BASE = os.path.join("mods", "aoe2", "single", "Joan of Arc")

# Objective ids that make up the "objective text" block.
OBJECTIVE_IDS = (8839, 8853, 8854, 8855, 8856, 8857, 8858)
# 8859 was used by an intermediate revision of the English file only.
STALE_IDS = (8859,)

# lang -> {objective id: text}
TRANSLATIONS = {
    "ui": {
        8839: "Escort Joan to Blois",
        8853: "Deliver six supply carts to the Orleans town center",
        8854: "Advance to the Castle Age",
        8855: "Destroy one English castle",
        8856: "Capture Meung-sur-Loire",
        8857: "Capture Beaugency",
        8858: "Capture Jallains",
    },
    "ui-be": {
        8839: "Правесці Жанну да Блуа",
        8853: "Даставіць шэсць вагонеткі з пропасамі да горадскога цэнтра Арлеана",
        8854: "Перайсці ў эпоху замкаў",
        8855: "Знішчыць адзін англійскі замак",
        8856: "Заняць Мён-сюр-Луар",
        8857: "Заняць Бажансі",
        8858: "Заняць Жален",
    },
    "ui-cs": {
        8839: "Escortovat Johanku do Blois",
        8853: "Dopravit šest zásobních vozíků do městského centra Orléansu",
        8854: "Postoupit do Věku hradů",
        8855: "Zničit jeden anglický hrad",
        8856: "Dobyt Meung-sur-Loire",
        8857: "Dobyt Beaugency",
        8858: "Dobyt Jallains",
    },
    "ui-de": {
        8839: "Begleite Jeanne nach Blois",
        8853: "Bringe sechs Versorgungswagen zum Stadtkern von Orléans",
        8854: "Advancesiere in die Burgzeit",
        8855: "Zerstöre eine englische Burg",
        8856: "Nimm Meung-sur-Loire",
        8857: "Nimm Beaugency",
        8858: "Nimm Jallains",
    },
    "ui-es": {
        8839: "Escoltar a Juana hasta Blois",
        8853: "Lleva seis carros de suministros al centro de la ciudad de Orléans",
        8854: "Avanza a la Edad de los Castillos",
        8855: "Destruye un castillo inglés",
        8856: "Toma Meung-sur-Loire",
        8857: "Toma Beaugency",
        8858: "Toma Jallains",
    },
    "ui-fr": {
        8839: "Escorter Jeanne jusqu'à Blois",
        8853: "Livrez six charrettes de ravitaillement au centre-ville d'Orléans",
        8854: "Progressez à l'Âge des Châteaux",
        8855: "Détruisez un château anglais",
        8856: "Prenez Meung-sur-Loire",
        8857: "Prenez Beaugency",
        8858: "Prenez Jallains",
    },
    "ui-it": {
        8839: "Scortare Giovanna a Blois",
        8853: "Porta sei carri di rifornimento al centro città di Orléans",
        8854: "Avanza all'Età dei Castelli",
        8855: "Distruggi un castello inglese",
        8856: "Prendi Meung-sur-Loire",
        8857: "Prendi Beaugency",
        8858: "Prendi Jallains",
    },
    "ui-pl": {
        8839: "Eskortować Joannę do Blois",
        8853: "Dostarcz sześć wozów zapasów do centrum miasta Orleanu",
        8854: "Przejdź do Wieków Zamków",
        8855: "Zniszcz angielski zamek",
        8856: "Zdobądź Meung-sur-Loire",
        8857: "Zdobądź Beaugency",
        8858: "Zdobądź Jallains",
    },
    "ui-pt-BR": {
        8839: "Escortar Joana até Blois",
        8853: "Entregue seis carroças de suprimentos ao centro da cidade de Orléans",
        8854: "Avance para a Idade dos Castelos",
        8855: "Destrua um castelo inglês",
        8856: "Tome Meung-sur-Loire",
        8857: "Tome Beaugency",
        8858: "Tome Jallains",
    },
    "ui-ru": {
        8839: "Сопроводить Жанну в Блуа",
        8853: "Доставить шесть повозок с припасами в городской центр Орлеана",
        8854: "Перейти в Эпоху Замков",
        8855: "Уничтожить один английский замок",
        8856: "Взять Мён-сюр-Луар",
        8857: "Взять Божанси",
        8858: "Взять Жаллен",
    },
    "ui-sk": {
        8839: "Eskortovať Janku do Blois",
        8853: "Doručiť šesť zásobovacích vozíkov do mestského centra Orléansu",
        8854: "Prejdi do Veku hradov",
        8855: "Znič jeden anglický hrad",
        8856: "Dobyť Meung-sur-Loire",
        8857: "Dobyť Beaugency",
        8858: "Dobyť Jallains",
    },
    "ui-vi": {
        8839: "Hộ tống Jeanne đến Blois",
        8853: "Đưa sáu xe chở hàng tiếp tế đến trung tâm thành phố Orléans",
        8854: "Tiến tới Thời đại Lâu đài",
        8855: "Phá hủy một lâu đài Anh",
        8856: "Chiếm Meung-sur-Loire",
        8857: "Chiếm Beaugency",
        8858: "Chiếm Jallains",
    },
    "ui-zh": {
        8839: "护送贞德抵达布洛伊斯",
        8853: "将六辆补给马车运至奥尔良城镇中心",
        8854: "推进至城堡时代",
        8855: "摧毁一座英格兰城堡",
        8856: "攻下默恩",
        8857: "攻下博让西",
        8858: "攻下雅兰",
    },
}

# Per-language comment header for the objective block.
COMMENTS = {
    "ui-zh": [
        "; --- 目标文字（add_objective 用，显示在目标列表；cut_scene 台词仍用 8835-8838）---",
        "; 8830 是第一章的 cut_scene 台词，不能用作任务目标。",
        "; 8839 / 8853-8855 为第二章（布洛伊斯 / 奥尔良）目标。",
        "; 8856-8858 为第五章（卢瓦尔河大扫荡）目标。",
    ],
}
DEFAULT_COMMENT = [
    "; --- Objective text (add_objective) --- cut_scene dialogue uses 8835-8838 ---",
    "; 8830 is the ch1 cut_scene line and must NOT be used as an objective.",
    "; 8839 / 8853-8855 are the ch2 (Blois / Orleans) objectives.",
    "; 8856-8858 are the ch5 (Cleansing of the Loire) objectives.",
]

# Comment lines that belong to the objective block and must be removed
# before the fresh block is inserted.
BLOCK_COMMENT_MARKERS = (
    "add_objective",
    "目标文字",
    "Objective text",
    "cut_scene 台词仍用",
    "cut_scene dialogue uses",
    "8856-8858",
    "8856-8858 ",
)


def build_block(lang: str) -> list[str]:
    table = TRANSLATIONS[lang]
    lines = list(COMMENTS.get(lang, DEFAULT_COMMENT))
    for tid in OBJECTIVE_IDS:
        lines.append("%d %s" % (tid, table[tid]))
    return lines


def rewrite(lang: str) -> None:
    path = os.path.join(BASE, lang, "tts.txt")
    raw = open(path, "rb").read()
    crlf = b"\r\n" in raw
    lines = raw.decode("utf-8").replace("\r\n", "\n").split("\n")

    # 1) Drop every stale objective-id line and every objective-block
    #    comment line.
    kept: list[str] = []
    for line in lines:
        s = line.strip()
        m = re.match(r"^(\d{4})\s", s)
        if m and int(m.group(1)) in OBJECTIVE_IDS + STALE_IDS:
            continue
        if s.startswith(";") and any(
            marker in s for marker in BLOCK_COMMENT_MARKERS
        ):
            continue
        kept.append(line)

    # 2) Locate the 8838 cut_scene line (anchor for the fresh block).
    anchor = None
    for i, line in enumerate(kept):
        if re.match(r"^8838\s", line.strip()):
            anchor = i
            break
    if anchor is None:
        raise SystemExit("%s: no 8838 line found" % lang)

    # 3) Insert the fresh block right after the anchor, with exactly one
    #    blank line before and after.
    while anchor + 1 < len(kept) and not kept[anchor + 1].strip():
        del kept[anchor + 1]

    block = [""] + build_block(lang) + [""]
    new_lines = kept[:anchor + 1] + block + kept[anchor + 1:]

    out = "\n".join(new_lines)
    if crlf:
        out = out.replace("\n", "\r\n")
    with io.open(path, "w", encoding="utf-8", newline="") as f:
        f.write(out)
    print("%s: rewrote objective block (%d ids)" % (lang, len(OBJECTIVE_IDS)))


def main() -> None:
    langs = sorted(
        d for d in os.listdir(BASE)
        if d.startswith("ui") and os.path.isdir(os.path.join(BASE, d))
    )
    for lang in langs:
        if lang not in TRANSLATIONS:
            raise SystemExit("no translation table for %s" % lang)
        rewrite(lang)


if __name__ == "__main__":
    main()
