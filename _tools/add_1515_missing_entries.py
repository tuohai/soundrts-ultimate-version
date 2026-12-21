# -*- coding: utf-8 -*-
"""Insert the missing 1.5.1.5 release-note entries (neutral-holder victory fix,
objective dynamic progress, chapter-4 objective registration fix) into the
relnotes of all five documented languages."""
from __future__ import annotations

import io

import docutils.core

BASE = r"doc_src/src/%s/relnotes.rst"

ENTRIES = {
    "zh": [
        (
            "**修复：中立持有者不再触发胜利倒计时**",
            [
                "- **问题**：把三件圣物交给兰斯大教堂后，中立的电脑玩家（`中立 1`）会拿到全部胜利物品，"
                "引擎于是把它当成胜利方，播报「中立 1 的胜利倒计时已开始，还剩 16 分 40 秒」。"
                "中立 creep 与战役触发器电脑都不是对局参与者，不该因为捡到胜利物品而通关。",
                "- **改进**：`soundrts/world_inventory_victory.py` 新增 `_holder_can_win` ，"
                "由 `controlling_team` 在判定胜利方前逐个检查持有者：中立玩家（`neutral`）、"
                "战役 NPC （`is_campaign_npc`）以及战役地图上的非人类玩家一律排除；"
                "普通对战地图上的电脑对手不受影响，帝国 2 圣物胜利照常工作。",
                "- **范围**：`soundrts/world_inventory_victory.py` （新增 `_holder_can_win` ，"
                "修正 `controlling_team` ）、`soundrts/tests/test_inventory_victory.py` （新增回归测试）。",
            ],
        ),
        (
            "**新增：任务目标动态进度（`0/3` → `1/3` → `3/3`）**",
            [
                "- **问题**：任务目标只有一段静态描述文字，无法体现「已经完成了一部分」。"
                "圣女贞德德战役第四章的目标 1 是「将三件圣物送至兰斯大教堂」，"
                "玩家按 F9 只看到一句话，看不出已经送了几件。",
                "- **改进**：引擎会自动反查该目标对应的完成触发器，识别**计数型**条件并实时求值，"
                "把进度以字面文本片段追加到目标文字后面。三种可识别的计数型条件是 "
                "`npc_has_items` 、`has_item` 与 `has_brought_item` ；"
                "只要计数型条件的动作里出现了 `objective_complete` ，该目标就获得进度显示。"
                "F9 语音朗读与 HUD 叙事显示同步生效；进度不需要修改任何静态本地化字符串表。"
                "同时在 `Objective.progress` 上保留了显式设置进度的入口。",
                "- **范围**：`soundrts/worldplayerbase/triggers.py` （新增 `objective_progress` 与 "
                "`_counting_progress` ）、`soundrts/objective_announce.py` （新增 "
                "`objective_progress_parts` ）、`soundrts/worldplayerbase/base.py` "
                "（`Objective.progress` 字段）、`soundrts/tests/test_objective_progress.py` （新增回归测试）。",
            ],
        ),
        (
            "**修复：圣女贞德德战役第四章登记了两个不存在的目标**",
            [
                "- **问题**：`mods/aoe2/single/Joan of Arc/4.txt` 里写的是 "
                "`register_objective 1 2 3 4` ，但这一章只有两个主要目标，"
                "多登记的 3 与 4 会在目标列表里留下空条目。",
                "- **改进**：把登记语句改成 `register_objective 1 2` ，与这一章实际存在的两个目标一致；"
                "同时修正了同一张地图上一个指向不存在文本 ID 的 `square_name` 引用。",
                "- **范围**：`mods/aoe2/single/Joan of Arc/4.txt` 。",
            ],
        ),
    ],
    "en": [
        (
            "**Fixed: a neutral holder no longer starts the victory countdown**",
            [
                "- **Problem**: After the three relics were handed to the Reims cathedral, the neutral "
                "computer player (`Neutral 1`) ended up holding all victory items, so the engine treated it "
                "as the winning side and announced \"Neutral 1's victory countdown has started, 16 minutes "
                "40 seconds remaining\". Neutral creeps and campaign trigger computers are not participants "
                "in the match and must never win by picking up victory items.",
                "- **Fix**: `soundrts/world_inventory_victory.py` gained `_holder_can_win` , which "
                "`controlling_team` now consults for every holder before declaring a winner: neutral players "
                "(`neutral`), campaign NPCs (`is_campaign_npc`) and non-human players on campaign maps are "
                "all excluded. Ordinary computer opponents on skirmish maps are unaffected, so the AoE2 "
                "relic victory still works there.",
                "- **Scope**: `soundrts/world_inventory_victory.py` (new `_holder_can_win` , fixed "
                "`controlling_team` ), `soundrts/tests/test_inventory_victory.py` (new regression tests).",
            ],
        ),
        (
            "**Added: dynamic progress for mission objectives (`0/3` → `1/3` → `3/3`)**",
            [
                "- **Problem**: Objectives were a single static description with no way to show that part of "
                "them was already done. Joan of Arc chapter 4's objective 1 is \"Deliver the three relics to "
                "the Reims cathedral\"; pressing F9 only showed the sentence, not how many relics had "
                "already been handed over.",
                "- **Fix**: The engine now looks up the completion trigger behind an objective, recognises "
                "**counting** conditions and evaluates them live, appending the progress as a literal text "
                "fragment after the objective text. The three recognised counting conditions are "
                "`npc_has_items` , `has_item` and `has_brought_item` ; an objective gains a progress "
                "display as soon as a counting condition's action contains `objective_complete` . The F9 "
                "voice narration and the HUD narrative display are updated in step, and the progress needs "
                "no changes to any static localisation string table. `Objective.progress` additionally keeps "
                "an entry point for setting the progress explicitly.",
                "- **Scope**: `soundrts/worldplayerbase/triggers.py` (new `objective_progress` and "
                "`_counting_progress` ), `soundrts/objective_announce.py` (new "
                "`objective_progress_parts` ), `soundrts/worldplayerbase/base.py` (the "
                "`Objective.progress` field), `soundrts/tests/test_objective_progress.py` (new regression tests).",
            ],
        ),
        (
            "**Fixed: Joan of Arc chapter 4 registered two non-existent objectives**",
            [
                "- **Problem**: `mods/aoe2/single/Joan of Arc/4.txt` declared "
                "`register_objective 1 2 3 4` , but the chapter only has two primary objectives, so the "
                "extra 3 and 4 left empty entries in the objective list.",
                "- **Fix**: The declaration is now `register_objective 1 2` , matching the two objectives "
                "that actually exist in this chapter; a `square_name` reference in the same map that "
                "pointed at a non-existent text ID was corrected as well.",
                "- **Scope**: `mods/aoe2/single/Joan of Arc/4.txt` .",
            ],
        ),
    ],
    "es": [
        (
            "**Corregido: un tenedor neutral ya no inicia la cuenta atrás de victoria**",
            [
                "- **Problema**: tras entregar las tres reliquias a la catedral de Reims, el jugador de "
                "computadora neutral (`Neutral 1`) acababa con todos los objetos de victoria, así que el "
                "motor lo tomaba por el bando ganador y anunciaba \"ha comenzado la cuenta atrás de "
                "victoria de Neutral 1, quedan 16 minutos y 40 segundos\". Los neutrales de mapa y las "
                "computadoras de disparador de campaña no son participantes de la partida y no deben "
                "ganar por recoger objetos de victoria.",
                "- **Mejora**: `soundrts/world_inventory_victory.py` incorpora `_holder_can_win` , que "
                "`controlling_team` consulta ahora para cada tenedor antes de declarar un ganador: los "
                "jugadores neutrales (`neutral`), los NPC de campaña (`is_campaign_npc`) y los jugadores no "
                "humanos de los mapas de campaña quedan excluidos. Los rivales controlados por computadora "
                "en mapas normales no se ven afectados, de modo que la victoria por reliquias de AoE2 sigue "
                "funcionando allí.",
                "- **Alcance**: `soundrts/world_inventory_victory.py` (nueva `_holder_can_win` , "
                "`controlling_team` corregido), `soundrts/tests/test_inventory_victory.py` (nuevas pruebas "
                "de regresión).",
            ],
        ),
        (
            "**Añadido: progreso dinámico en los objetivos de misión (`0/3` → `1/3` → `3/3`)**",
            [
                "- **Problema**: los objetivos eran una única descripción estática, sin forma de mostrar que "
                "ya se había completado una parte. El objetivo 1 del capítulo 4 de Juana de Arc es "
                "\"Entrega las tres reliquias en la catedral de Reims\"; al pulsar F9 sólo se veía la frase, "
                "sin saber cuántas reliquias se habían entregado ya.",
                "- **Mejora**: el motor ahora busca el disparador de finalización que hay detrás de un "
                "objetivo, reconoce las condiciones **de conteo** y las evalúa en vivo, añadiendo el "
                "progreso como fragmento de texto literal tras la descripción del objetivo. Las tres "
                "condiciones de conteo reconocidas son `npc_has_items` , `has_item` y `has_brought_item` ; "
                "un objetivo obtiene su display de progreso en cuanto la acción de una condición de conteo "
                "contiene `objective_complete` . La locución por voz de F9 y el texto narrativo del HUD se "
                "actualizan al mismo tiempo, y el progreso no requiere cambios en ninguna tabla de "
                "localización estática. `Objective.progress` conserva además una entrada para fijar el "
                "progreso de forma explícita.",
                "- **Alcance**: `soundrts/worldplayerbase/triggers.py` (nuevos `objective_progress` y "
                "`_counting_progress` ), `soundrts/objective_announce.py` (nuevo "
                "`objective_progress_parts` ), `soundrts/worldplayerbase/base.py` (el campo "
                "`Objective.progress` ), `soundrts/tests/test_objective_progress.py` (nuevas pruebas de "
                "regresión).",
            ],
        ),
        (
            "**Corregido: el capítulo 4 de Juana de Arc registraba dos objetivos inexistentes**",
            [
                "- **Problema**: `mods/aoe2/single/Joan of Arc/4.txt` declaraba "
                "`register_objective 1 2 3 4` , pero el capítulo sólo tiene dos objetivos principales, de "
                "modo que el 3 y el 4 sobrantes dejaban entradas vacías en la lista de objetivos.",
                "- **Mejora**: la declaración pasa a ser `register_objective 1 2` , coincidiendo con los dos "
                "objetivos que realmente existen en el capítulo; también se corrigió en el mismo mapa una "
                "referencia `square_name` que apuntaba a un identificador de texto inexistente.",
                "- **Alcance**: `mods/aoe2/single/Joan of Arc/4.txt` .",
            ],
        ),
    ],
    "it": [
        (
            "**Corretto: un detentore neutrale non avvia più il conto alla rovescia della vittoria**",
            [
                "- **Problema**: dopo che le tre reliquie erano state consegnate alla cattedrale di Reims, "
                "il giocatore computer neutrale (`Neutrale 1`) finiva con tutti gli oggetti di vittoria, "
                "così il motore lo trattava come schieramento vincente e annunciava \"è iniziato il conto "
                "alla rovescia della vittoria di Neutrale 1, restano 16 minuti e 40 secondi\". I neutrali "
                "della mappa e i computer di trigger delle campagne non sono partecipanti allo scontro e non "
                "devono vincere raccogliendo oggetti di vittoria.",
                "- **Mejora**: `soundrts/world_inventory_victory.py` introduce `_holder_can_win` , che ora "
                "`controlling_team` consulta per ogni detentore prima di dichiarare un vincitore: i "
                "giocatori neutrali (`neutral`), gli NPC di campagna (`is_campaign_npc`) e i giocatori non "
                "umani sulle mappe di campagna vengono esclusi. I rivali computerizzati nelle mappe normali "
                "non ne risentono, così la vittoria per reliquie di AoE2 continua a funzionare lì.",
                "- **Ambito**: `soundrts/world_inventory_victory.py` (nuova `_holder_can_win` , "
                "`controlling_team` corretto), `soundrts/tests/test_inventory_victory.py` (nuovi test di "
                "regressione).",
            ],
        ),
        (
            "**Aggiunto: progresso dinamico negli obiettivi di missione (`0/3` → `1/3` → `3/3`)**",
            [
                "- **Problema**: gli obiettivi erano una sola descrizione statica, senza modo di mostrare che "
                "una parte era già stata completata. L'obiettivo 1 del capitolo 4 di Giovanna d'Arco è "
                "\"Consegna le tre reliquie alla cattedrale di Reims\"; premendo F9 si vedeva solo la frase, "
                "senza sapere quante reliquie erano già state consegnate.",
                "- **Mejora**: il motore cerca ora il trigger di completamento dietro a un obiettivo, "
                "riconosce le condizioni **di conteggio** e le valuta in tempo reale, aggiungendo il "
                "progresso come frammento di testo letterale dopo la descrizione dell'obiettivo. Le tre "
                "condizioni di conteggio riconosciute sono `npc_has_items` , `has_item` e "
                "`has_brought_item` ; un obiettivo ottiene il display del progresso appena l'azione di una "
                "condizione di conteggio contiene `objective_complete` . La lettura vocale di F9 e il testo "
                "narrativo dell'HUD si aggiornano insieme, e il progresso non richiede modifiche ad alcuna "
                "tabella di localizzazione statica. `Objective.progress` conserva inoltre un punto d'ingresso "
                "per impostare il progresso in modo esplicito.",
                "- **Ambito**: `soundrts/worldplayerbase/triggers.py` (nuovi `objective_progress` e "
                "`_counting_progress` ), `soundrts/objective_announce.py` (nuovo "
                "`objective_progress_parts` ), `soundrts/worldplayerbase/base.py` (il campo "
                "`Objective.progress` ), `soundrts/tests/test_objective_progress.py` (nuovi test di "
                "regressione).",
            ],
        ),
        (
            "**Corretto: il capitolo 4 di Giovanna d'Arco registrava due obiettivi inesistenti**",
            [
                "- **Problema**: `mods/aoe2/single/Joan of Arc/4.txt` dichiarava "
                "`register_objective 1 2 3 4` , ma il capitolo ha solo due obiettivi principali, quindi il 3 "
                "e il 4 in eccesso lasciavano voci vuote nell'elenco degli obiettivi.",
                "- **Mejora**: la dichiarazione diventa `register_objective 1 2` , in linea con i due "
                "obiettivi che esistono davvero nel capitolo; nella stessa mappa è stata corretta anche un "
                "riferimento `square_name` che puntava a un identificativo di testo inesistente.",
                "- **Ambito**: `mods/aoe2/single/Joan of Arc/4.txt` .",
            ],
        ),
    ],
    "pt-BR": [
        (
            "**Corrigido: um detentor neutro deixa de iniciar a contagem regressiva da vitória**",
            [
                "- **Problema**: depois de entregues as três relíquias à catedral de Reims, o jogador de "
                "computador neutro (`Neutro 1`) ficava com todos os itens de vitória, e o motor o tratava "
                "como o lado vencedor, anunciando \"a contagem regressiva de vitória do Neutro 1 começou, "
                "faltam 16 minutos e 40 segundos\". Neutros de mapa e computadores de gatilho de campanha não "
                "são participantes da partida e não devem vencer por recolher itens de vitória.",
                "- **Melhoria**: `soundrts/world_inventory_victory.py` passa a ter `_holder_can_win` , que o "
                "`controlling_team` consulta para cada detentor antes de declarar um vencedor: jogadores "
                "neutros (`neutral`), NPCs de campanha (`is_campaign_npc`) e jogadores não humanos em mapas "
                "de campanha ficam de fora. Os rivais controlados por computador em mapas normais não são "
                "afetados, de modo que a vitória por relíquias do AoE2 continua funcionando lá.",
                "- **Escopo**: `soundrts/world_inventory_victory.py` (nova `_holder_can_win` , "
                "`controlling_team` corrigido), `soundrts/tests/test_inventory_victory.py` (novos testes de "
                "regressão).",
            ],
        ),
        (
            "**Adicionado: progresso dinâmico nos objectivos de missão (`0/3` → `1/3` → `3/3`)**",
            [
                "- **Problema**: os objectivos eram uma única descrição estática, sem forma de mostrar que uma "
                "parte já estava cumprida. O objectivo 1 do capítulo 4 de Joana d'Arc é \"Entregue as três "
                "relíquias à catedral de Reims\"; ao premir F9 via-se apenas a frase, sem saber quantas "
                "relíquias já tinham sido entregues.",
                "- **Melhoria**: o motor procura agora o gatilho de conclusão por trás de um objectivo, "
                "reconhece as condições **de contagem** e avalia-as em tempo real, acrescentando o progresso "
                "como fragmento de texto literal a seguir à descrição do objectivo. As três condições de "
                "contagem reconhecidas são `npc_has_items` , `has_item` e `has_brought_item` ; um objectivo "
                "passa a mostrar o progresso assim que a acção de uma condição de contagem contém "
                "`objective_complete` . A locução por voz do F9 e o texto narrativo do HUD são actualizados "
                "em conjunto, e o progresso não exige alterações em nenhuma tabela de localização estática. "
                "`Objective.progress` mantém ainda um ponto de entrada para definir o progresso de forma "
                "explícita.",
                "- **Escopo**: `soundrts/worldplayerbase/triggers.py` (novos `objective_progress` e "
                "`_counting_progress` ), `soundrts/objective_announce.py` (novo "
                "`objective_progress_parts` ), `soundrts/worldplayerbase/base.py` (o campo "
                "`Objective.progress` ), `soundrts/tests/test_objective_progress.py` (novos testes de "
                "regressão).",
            ],
        ),
        (
            "**Corrigido: o capítulo 4 de Joana d'Arc registava dois objectivos inexistentes**",
            [
                "- **Problema**: `mods/aoe2/single/Joan of Arc/4.txt` declarava "
                "`register_objective 1 2 3 4` , mas o capítulo só tem dois objectivos principais, pelo que o "
                "3 e o 4 sobrantes deixavam entradas vazias na lista de objectivos.",
                "- **Melhoria**: a declaração passa a ser `register_objective 1 2` , de acordo com os dois "
                "objectivos que existem de facto no capítulo; no mesmo mapa foi corrigida também uma "
                "referência `square_name` que apontava para um identificador de texto inexistente.",
                "- **Escopo**: `mods/aoe2/single/Joan of Arc/4.txt` .",
            ],
        ),
    ],
}


def render(lang: str) -> str:
    out = []
    for heading, bullets in ENTRIES[lang]:
        out.append(heading)
        out.append("")
        for b in bullets:
            out.append(b)
        out.append("")
    return "\n".join(out)


def main() -> None:
    for lang, _ in ENTRIES.items():
        path = BASE % lang
        raw = open(path, "rb").read()
        nl = "\r\n" if b"\r\n" in raw else "\n"
        text = raw.decode("utf-8")
        marker = nl + "1.5.1.4" + nl
        idx = text.index(marker)
        block = render(lang).replace("\n", nl)
        # keep exactly one blank line between the block and the next header
        head = text[:idx].rstrip("\r\n")
        new = head + nl + nl + block + nl + text[idx:]
        open(path, "wb").write(new.encode("utf-8"))
        print("updated", path)


def check() -> None:
    for lang in ENTRIES:
        path = BASE % lang
        src = open(path, encoding="utf-8").read()
        start = src.index("\n1.5.1.5\n")
        rest = src[start:]
        i = rest.find("\n1.5.1.4\n")
        sec = rest if i == -1 else rest[:i]
        for token in (
            "_holder_can_win",
            "world_inventory_victory.py",
            "controlling_team",
            "test_inventory_victory.py",
            "objective_progress",
            "objective_progress_parts",
            "npc_has_items",
            "has_brought_item",
            "Objective.progress",
            "test_objective_progress.py",
            "register_objective 1 2",
            "Joan of Arc/4.txt",
        ):
            assert token in sec, (lang, token)
        err = io.StringIO()
        docutils.core.publish_doctree(
            src, settings_overrides={"warning_stream": err, "report_level": 2, "halt_level": 5}
        )
        msgs = [l for l in err.getvalue().split("\n") if l.strip()]
        print(lang, "tokens OK, rst warnings:", len(msgs))
        for m in msgs[:6]:
            print("   ", m[:130])


if __name__ == "__main__":
    main()
    check()
