"""Insert the 1.5.1.5 release-notes entry for the ch5 objective fix.

The entry is inserted at the *end* of the 1.5.1.5 section (just before
the ``1.5.1.4`` heading) in every translated relnotes.rst.
"""
from __future__ import annotations

import io
import os

DOC = os.path.join("doc_src", "src")

ENTRIES = {
    "zh": """**修复：圣女贞德德战役第五章的主要目标 2 是剧情台词，不是任务目标**

- **问题**：`mods/aoe2/single/Joan of Arc/5.txt` 里写的是 `(add_objective 2 8830)`，而文本 ID `8830` 其实是**第一章的 cut_scene 台词**（「王太子读完信后跪倒在地：『法兰西必将复兴。』这场为国的圣战真正开始，而贞德将身先士卒，冲在最前。」）。于是按 F9 看到的主要目标 2 是一段剧情旁白，而不是一个可以完成的任务目标。根因是文本 ID 冲突：`8830` 原本装的是第五章的目标文字，后来被 `_tools/update_ch1_tts.py` 改写成了第一章的 cut_scene 台词，而 `5.txt` 仍然引用着它。
- **改进**：给任务目标单独分配文本 ID，不再与 cut_scene 台词共用。第五章的三个目标改用 `8856`-`8858`（「攻下默恩」「攻下博让西」「攻下雅兰」），正好对应这一章真正要打的三座英军桥头堡 —— 原来目标 1 / 3 用的 `8829` / `8831` 描述的是另一套目标（「摧毁卢瓦尔下游英军前哨」「摧毁全部英军箭塔与城堡」），与本章的实际玩法对不上。顺带把第二章的四个目标 ID（`8839` / `8853`-`8855`）补进了**全部 13 种界面语言** —— 它们此前只存在于 `ui-zh/tts.txt`，其他语言的玩家读到的第二章目标一直是英文回退文本。
- **范围**：`mods/aoe2/single/Joan of Arc/5.txt`（目标 ID 改为 8856-8858）、`mods/aoe2/single/Joan of Arc/ui*/tts.txt`（13 种语言补齐目标文本）、`soundrts/tests/test_joan_objective_tts_ids.py`（新增回归测试）。
""",
    "en": """**Fixed: Joan of Arc chapter 5's primary objective 2 was a cut_scene line, not a mission goal**

- **Problem**: ``mods/aoe2/single/Joan of Arc/5.txt`` declared ``(add_objective 2 8830)``, but text ID ``8830`` is the **chapter 1 cut_scene** line ("The Dauphin reads the letter and falls to his knees. France shall rise again. The war for the realm has truly begun, and Joan rides at its head."). The F9 objective list therefore showed a piece of narration instead of a goal the player could complete. The root cause was a text-ID collision: ``8830`` originally held the chapter 5 objective text and was later repurposed as a cut_scene line by ``_tools/update_ch1_tts.py``, while ``5.txt`` kept referencing it.
- **Fix**: Objective descriptions now have their own text IDs and are never shared with cut_scene dialogue. Chapter 5's three goals use ``8856``-``8858`` ("Capture Meung-sur-Loire" / "Capture Beaugency" / "Capture Jallains"), matching the three English bridge towns the chapter actually asks for — the old objective 1 / 3 used ``8829`` / ``8831``, which describe a different set of goals ("Destroy the English outpost on the lower Loire" / "Destroy every English tower and castle") and did not match the actual gameplay. The chapter 2 objective IDs (``8839`` / ``8853``-``8855``) were also added to **all 13 interface languages**: they previously existed only in ``ui-zh/tts.txt``, so players in every other language read the chapter 2 objectives as the English fallback text.
- **Scope**: ``mods/aoe2/single/Joan of Arc/5.txt`` (objective IDs changed to 8856-8858), ``mods/aoe2/single/Joan of Arc/ui*/tts.txt`` (objective text added for 13 languages), ``soundrts/tests/test_joan_objective_tts_ids.py`` (new regression tests).
""",
    "es": """**Corregido: el objetivo principal 2 del capítulo 5 de Juana de Arc era una frase de cut_scene, no una misión**

- **Problema**: ``mods/aoe2/single/Joan of Arc/5.txt`` declaraba ``(add_objective 2 8830)``, pero el identificador de texto ``8830`` es la línea de **cut_scene del capítulo 1** («El Delfín lee la carta y cae de rodillas. Francia resurgirá. La guerra por el reino ha comenzado de verdad, y Juana cabalga a su cabeza.»). La lista de objetivos de F9 mostraba por tanto un fragmento de narración en lugar de un objetivo completable. La causa raíz era una colisión de identificadores: ``8830`` contenía originalmente el texto del objetivo del capítulo 5 y más tarde pasó a ser una línea de cut_scene mediante ``_tools/update_ch1_tts.py``, mientras ``5.txt`` seguía haciendo referencia a él.
- **Mejora**: las descripciones de objetivos tienen ahora identificadores propios y nunca se comparten con los diálogos de cut_scene. Los tres objetivos del capítulo 5 usan ``8856``-``8858`` («Toma Meung-sur-Loire» / «Toma Beaugency» / «Toma Jallains»), que corresponden a las tres ciudades-puente inglesas que el capítulo pide atacar; los antiguos objetivos 1 y 3 usaban ``8829`` / ``8831``, que describen otro conjunto de metas («Destruir el puesto avanzado inglés en el bajo Loira» / «Destruir cada torre y castillo inglés») y no coincidían con el juego real. Los identificadores de objetivo del capítulo 2 (``8839`` / ``8853``-``8855``) se añadieron además a **los 13 idiomas de interfaz**: antes solo existían en ``ui-zh/tts.txt``, de modo que los jugadores de los demás idiomas leían los objetivos del capítulo 2 en el texto de reserva en inglés.
- **Alcance**: ``mods/aoe2/single/Joan of Arc/5.txt`` (identificadores de objetivo cambiados a 8856-8858), ``mods/aoe2/single/Joan of Arc/ui*/tts.txt`` (texto de objetivo añadido para 13 idiomas), ``soundrts/tests/test_joan_objective_tts_ids.py`` (nuevas pruebas de regresión).
""",
    "it": """**Corretto: l'obiettivo primario 2 del capitolo 5 di Giovanna d'Arco era una battuta di cut_scene, non una missione**

- **Problema**: ``mods/aoe2/single/Joan of Arc/5.txt`` dichiarava ``(add_objective 2 8830)``, ma l'identificativo di testo ``8830`` è la riga di **cut_scene del capitolo 1** («Il Delfino legge la lettera e cade in ginocchio. La Francia risorgerà. La guerra per il regno è davvero iniziata, e Giovanna cavalca alla sua testa.»). L'elenco degli obiettivi su F9 mostrava quindi un frammento di narrazione invece di un obiettivo completabile. La causa radice era una collisione di identificativi: ``8830`` conteneva in origine il testo dell'obiettivo del capitolo 5 e in seguito fu riassegnato a una riga di cut_scene da ``_tools/update_ch1_tts.py``, mentre ``5.txt`` continuava a farvi riferimento.
- **Miglioramento**: le descrizioni degli obiettivi hanno ora identificativi propri e non sono mai condivise con i dialoghi di cut_scene. I tre obiettivi del capitolo 5 usano ``8856``-``8858`` («Prendi Meung-sur-Loire» / «Prendi Beaugency» / «Prendi Jallains»), corrispondenti alle tre città-ponte inglesi che il capitolo chiede di prendere; i vecchi obiettivi 1 e 3 usavano ``8829`` / ``8831``, che descrivono un altro insieme di traguardi («Distruggere l'avamposto inglese sulla bassa Loira» / «Distruggere ogni torre e castello inglese») e non corrispondevano al gioco reale. Gli identificativi degli obiettivi del capitolo 2 (``8839`` / ``8853``-``8855``) sono stati inoltre aggiunti a **tutte le 13 lingue dell'interfaccia**: prima esistevano solo in ``ui-zh/tts.txt``, così i giocatori di tutte le altre lingue leggevano gli obiettivi del capitolo 2 nel testo di riserva inglese.
- **Ambito**: ``mods/aoe2/single/Joan of Arc/5.txt`` (identificativi degli obiettivi cambiati in 8856-8858), ``mods/aoe2/single/Joan of Arc/ui*/tts.txt`` (testo degli obiettivi aggiunto per 13 lingue), ``soundrts/tests/test_joan_objective_tts_ids.py`` (nuovi test di regressione).
""",
    "pt-BR": """**Corrigido: o objectivo principal 2 do capítulo 5 de Joana d'Arc era uma fala de cut_scene, não uma missão**

- **Problema**: ``mods/aoe2/single/Joan of Arc/5.txt`` declarava ``(add_objective 2 8830)``, mas o identificador de texto ``8830`` é a linha de **cut_scene do capítulo 1** («O Delfim lê a carta e cai de joelhos. A França ressurgirá. A guerra pelo reino verdadeiramente começou, e Joana cavalga à sua frente.»). A lista de objectivos do F9 mostrava por isso um trecho de narração em vez de um objectivo completável. A causa raiz era uma colisão de identificadores: ``8830`` continha originalmente o texto do objectivo do capítulo 5 e mais tarde passou a ser uma linha de cut_scene por via de ``_tools/update_ch1_tts.py``, enquanto ``5.txt`` continuava a referenciá-lo.
- **Melhoria**: as descrições dos objectivos têm agora identificadores próprios e nunca são partilhadas com diálogos de cut_scene. Os três objectivos do capítulo 5 usam ``8856``-``8858`` («Tome Meung-sur-Loire» / «Tome Beaugency» / «Tome Jallains»), correspondendo às três cidades-ponte inglesas que o capítulo pede para tomar; os antigos objectivos 1 e 3 usavam ``8829`` / ``8831``, que descrevem outro conjunto de metas («Destruir o posto avançado inglês no baixo Loire» / «Destruir cada torre e castelo inglês») e não correspondiam ao jogo real. Os identificadores de objectivo do capítulo 2 (``8839`` / ``8853``-``8855``) foram também acrescentados a **todos os 13 idiomas de interface**: antes só existiam em ``ui-zh/tts.txt``, pelo que os jogadores de todos os outros idiomas liam os objectivos do capítulo 2 no texto de reserva em inglês.
- **Escopo**: ``mods/aoe2/single/Joan of Arc/5.txt`` (identificadores de objectivo alterados para 8856-8858), ``mods/aoe2/single/Joan of Arc/ui*/tts.txt`` (texto de objectivo acrescentado para 13 idiomas), ``soundrts/tests/test_joan_objective_tts_ids.py`` (novos testes de regressão).
""",
}


def insert(lang: str) -> None:
    path = os.path.join(DOC, lang, "relnotes.rst")
    raw = open(path, "rb").read()
    crlf = b"\r\n" in raw
    text = raw.decode("utf-8")
    lines = text.replace("\r\n", "\n").split("\n")

    # Find the ``1.5.1.4`` heading (end of the 1.5.1.5 section).
    idx = None
    for i, line in enumerate(lines):
        if line.strip() == "1.5.1.4":
            idx = i
            break
    if idx is None:
        raise SystemExit("%s: no 1.5.1.4 heading" % lang)

    entry = ENTRIES[lang].rstrip("\n").split("\n")

    # Skip back over the blank line(s) that separate the sections.
    start = idx
    while start > 0 and not lines[start - 1].strip():
        start -= 1

    # A blank line is required between the previous bullet list and the
    # new bold heading, otherwise docutils reports
    # "Bullet list ends without a blank line".
    new_lines = lines[:start] + [""] + entry + [""] + lines[start:]
    out = "\n".join(new_lines)
    if crlf:
        out = out.replace("\n", "\r\n")
    with io.open(path, "w", encoding="utf-8", newline="") as f:
        f.write(out)
    print("%s: inserted release note before line %d" % (lang, idx + 1))


def main() -> None:
    for lang in ENTRIES:
        insert(lang)


if __name__ == "__main__":
    main()
