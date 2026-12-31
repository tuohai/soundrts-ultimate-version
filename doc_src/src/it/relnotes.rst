Note di rilascio
================

.. contents::

1.5.3.5
-------

**Corretto: le metamorfosi della larva in StarCraft 2 ora richiedono gli edifici tecnologici originali, voce viper duplicata rimossa, zergling di StarCraft 1 richiede spawning_pool**

- **Corretto**: in StarCraft 2 la ``larva`` poteva prima mutare in quasi ogni unita Zerg (``zergling``, scarabeo, idralisco, mutalisco...) appena c'erano risorse, senza alcun edificio tecnologico, perche quelle unita non dichiaravano ``requirements``; le stesse unita erano anche elencate in ``can_train`` dei loro edifici, cosi la ``viper`` compariva due volte nei menu: metamorfosi da larva senza requisito e addestramento alla Hive. Ogni unita ottenibile da larva dichiara ora il suo requisito canonico (``spawning_pool``, ``baneling_nest``, ``roach_warren``, ``hydralisk_den``, ``lurker_den``, ``infestor_pit``, ``spire``, ``ultralisk_cavern``, ``greater_spire``), ``can_upgrade_to`` della larva e l'unica via di produzione e le voci ``can_train`` duplicate sono rimosse (la Hive mantiene l'addestramento dei droni). Il ``ravager`` entra nella lista delle metamorfosi dietro ``roach_warren``.
- **Corretto**: anche StarCraft 1 e stato verificato: a parte lo ``zergling``, ogni altra unita Zerg aveva gia un requisito di edificio; lo zergling dichiara ora ``requirements spawning_pool`` e l'``hatchery`` non addestra piu zergling direttamente.
- **Corretto**: anche Warcraft 1/2/3 aveva lo stesso difetto: unita avanzate senza ``requirements`` addestrabili appena c'erano risorse. In WC1/WC2 gli arcieri (``archer``/``spearman``) richiedono ora la segheria, cavalieri predoni e ogre (``knight``/``raider``/``ogre``) richiedono la fucina e la ``catapult`` richiede segheria + fucina; in WC3 il ``knight`` richiede castello + segheria + volta arcana, il ``priest`` si addestra al santuario arcano, ``raider``/``shaman`` orchi passano a bestiario/capanna spirituale, ``troll_headhunter``/``troll_berserker`` richiedono la segheria (il berserker anche sala di livello 2), i non morti ``abomination``/``necromancer`` si uniscono a banshee/gargoyle/drago di gelo con il mattatoio come unico produttore (la cripta addestra solo ghoul) e il ``druid_of_the_claw`` passa all'antico della conoscenza: le unita avanzate non compaiono piu anche presso produttori di basso livello (``lumber_mill``, ``blacksmith``, ``arcane_vault``, ``arcane_sanctum``, ``beastiary``, ``spirit_lodge``, ``slaughterhouse``, ``ancient_of_lore``).
- **Corretto**: gli aggiornamenti degli edifici in Warcraft 1/2/3 e StarCraft 2 erano prima gratuiti: l'ordine addebita (costo totale destinazione - costo totale attuale), ma le regole salvavano solo la tariffa di aggiornamento (di solito inferiore al totale attuale), quindi la differenza veniva azzerata. Le catene dei municipi salvano ora totali cumulativi e la differenza equivale alla tariffa originale: WC3 ``keep``/``castle``, ``stronghold``/``fortress``, ``halls_of_the_dead``/``black_citadel``, ``tree_of_ages``/``tree_of_eternity``; WC2 ``keep``/``castle``/``fortress``; WC1 ``keep``/``stronghold``; SC2 ``orbital_command``/``planetary_fortress``, ``warp_gate``, ``hatchery``->``lair``->``hive`` e ``greater_spire`` addebitano ora correttamente; la ``tower`` di WC2 richiede ora ``blacksmith``, come nell'originale. Gli edifici di livello 1 (necropoli, cripta, altare, ziggurat...) non hanno requisiti nell'originale e restano invariati; anche i cambi di forma delle unita (esploratore, paladino...) sono gratuiti nell'originale e restano invariati.
- **Nota**: la comparsa continua di larve alla hatchery (massimo 3, ogni 11 secondi; identica a Lair/Hive) corrispondeva gia a StarCraft 2 originale e non cambia; questa versione aggiunge solo i requisiti e rimuove i duplicati.
- **Verificato**: ``soundrts/tests/test_classic_rts_mods.py`` fissa la tabella dei requisiti larva SC2, il produttore unico della ``viper`` (solo larva), i requisiti Zerg di SC1 e i requisiti/produttore unico delle unita WC1/2/3; ``soundrts/tests/test_changelog_1535.py`` confronta queste note con le regole e la tabella delle tariffe di aggiornamento edifici.
- **Ambito**: ``mods/starcraft2/rules.txt``, ``mods/starcraft1/rules.txt``, ``mods/warcraft1/rules.txt``, ``mods/warcraft2/rules.txt``, ``mods/warcraft3/rules.txt``, ``soundrts/tests/test_classic_rts_mods.py``, ``soundrts/tests/test_changelog_1535.py``.

1.5.3.4
-------

**Corretto: tutti e cinque i mod RTS classici ora applicano i requisiti originali degli edifici**

- **Corretto**: in Warcraft 3 (tutte e quattro le razze), Warcraft 1, Warcraft 2, StarCraft 1 e StarCraft 2 i lavoratori potevano prima costruire qualsiasi struttura non appena potevano pagarla, perche gli edifici avanzati non dichiaravano ``requirements``. Ogni edificio nel roster ora dichiara il suo requisito canonico dell'albero tecnologico originale (ad esempio il Castello di Warcraft 3 richiede l'Altar of Kings, il Castello di Warcraft 2 richiede Keep, Barracks, Lumber Mill, Blacksmith e Stable, lo Starport di StarCraft 2 richiede una Factory, Spire/Infestor Pit Zerg richiedono Lair e Hive richiede Infestation Pit).
- **Corretto**: le sale civiche di livello 2/3 di Warcraft 3 e Lair/Hive/Greater Spire di StarCraft 2 sono ora ottenibili solo tramite evoluzione e non sono piu costruibili direttamente; Hatchery di StarCraft 2 ha ottenuto ``can_upgrade_to lair`` per mantenere raggiungibile la catena evolutiva Zerg.
- **Verificato**: ``soundrts/tests/test_classic_rts_mods.py`` fissa la tabella canonica dei requisiti per tutti e cinque i mod e verifica che ogni prerequisito esista nel mod corrispondente.
- **Ambito**: ``mods/warcraft3/rules.txt``, ``mods/warcraft1/rules.txt``, ``mods/warcraft2/rules.txt``, ``mods/starcraft1/rules.txt``, ``mods/starcraft2/rules.txt``, ``soundrts/tests/test_classic_rts_mods.py``.

1.5.3.3
-------

**Aggiunto: effetti sonori sintetizzati per le cinque mod RTS classiche, collegati a ogni slot di stile**

- **Aggiunto**: effetti ``.ogg`` originali appena sintetizzati in ``mods/starcraft1/ui/effects/``, ``mods/starcraft2/ui/effects/``, ``mods/warcraft1/ui/effects/``, ``mods/warcraft2/ui/effects/`` e ``mods/warcraft3/ui/effects/`` che coprono armi e impatti delle unità, incantesimi, lavori degli edifici, raccolta, consegna delle risorse alla base, selezione, movimento e ambiente.
- **Aggiunto**: i suoni di movimento distinguono ora il modo di locomozione (stivali, zoccoli, ruote, cingoli, ali e passi pesanti), così fanteria, cavalleria, veicoli e unità aeree non condividono più un unico passo generico.
- **Aggiunto**: i suoni di raccolta di minerali e gas vespene, estrazione del gas e consegna delle risorse sono collegati in entrambe le mod di StarCraft, e i rumori ripetuti di raccolta e ambiente suonano dal primo colpo invece di restare muti per un intero viaggio.
- **Corretto**: ogni file di effetto nelle cinque mod classiche è ora referenziato dal rispettivo ``ui/style.txt``; i suoni prima orfani (54 file) sono collegati a slot di attacco, impatto, raccolta, stoccaggio, costruzione o movimento.
- **Ambito**: ``mods/starcraft1/ui/``, ``mods/starcraft2/ui/``, ``mods/warcraft1/ui/``, ``mods/warcraft2/ui/``, ``mods/warcraft3/ui/``, ``tools/gen_classic_rts_sfx.py``, ``soundrts/tests/test_classic_rts_mods.py``.

**Corretto: le mappe di StarCraft includono sempre gas vespene e le piattaforme petrolifere di Warcraft 2 producono petrolio**

- **Corretto**: le mappe multigiocatore di StarCraft 1 e StarCraft 2 includono ora geyser di gas vespene accanto ai giacimenti di minerali, così le linee di unità dipendenti dal gas sono davvero disponibili in gioco normale.
- **Corretto**: le mappe multigiocatore di Warcraft 2 includono depositi ``oil_patch``; una ``oil_rig`` completata produce ora davvero petrolio. La piattaforma porta ``is_an_extractor 1``, ``is_gather 1`` e ``auto_production 1`` con ``production_type resource3``, così l'estrazione automatica parte al completamento e addebita il giacimento su cui è stata costruita.
- **Ambito**: ``mods/starcraft1/multi/``, ``mods/starcraft2/multi/``, ``mods/warcraft2/multi/``, ``mods/warcraft2/rules.txt``, ``soundrts/tests/test_classic_rts_mods.py``.

**Corretto: gli eroi di Warcraft 3 possono salire di livello in gioco normale e risorgere a un prezzo ragionevole**

- **Problema**: i nove eroi di Warcraft 3 (``paladin``, ``archmage``, ``mountain_king``, ``blade_master``, ``far_seer``, ``death_knight``, ``lich``, ``demon_hunter``, ``keeper_of_the_grove``) definivano ``xp_thresholds`` e attributi eroe, ma ogni unità ordinaria aveva ``xp_reward 0``, così uccidere nemici non concedeva esperienza e gli eroi in pratica non salivano mai di livello.
- **Problema**: cinque eroi chiedevano ``revival_cost 100000 0``, un prezzo impossibile da pagare, mentre gli altri quattro non chiedevano nulla.
- **Correzione**: tutte le 44 unità di Warcraft 3 hanno ora un ``xp_reward`` scalato sul costo (unità base 25, avanzate 50–80, eroi 150), e tutti i nove eroi condividono ``revival_cost 150 50`` con ``revival_time 40``.
- **Correzione**: ``increase_xp`` in ``soundrts/worldunit/world_status_update.py`` liquida ora in un ciclo invece di concedere un solo livello, così un grande premio applica in ordine statistiche e bonus attributo di ogni livello superato (un'unità con ``level_up_reset_xp`` si ferma comunque dopo il primo livello, come prima).
- **Verificato**: un ``paladin`` di livello 1 che guadagna 600 XP raggiunge il livello 3 con gli attributi cresciuti; dopo la morte risorge al suo altare dopo 40 secondi, paga 150 oro e 50 legna e conserva il livello.
- **Ambito**: ``mods/warcraft3/rules.txt``, ``soundrts/worldunit/world_status_update.py``, ``soundrts/tests/test_level_skills.py``, ``soundrts/tests/test_changelog_1533.py``.

1.5.3.2
-------

**Aggiunto: cinque mod RTS classici — StarCraft 1, StarCraft 2, Warcraft 1, Warcraft 2 e Warcraft 3**

- **Aggiunto**: cinque conversioni totali autonome e basate sulle regole. Imposta ``mods = starcraft1``, ``mods = starcraft2``, ``mods = warcraft1``, ``mods = warcraft2`` o ``mods = warcraft3`` in ``SoundRTS.ini`` per giocarle. Ogni mod include 96 mappe multigiocatore e set completi di interfaccia/TTS in 13 lingue.
- **Aggiunto**: ``starcraft1`` (Brood War, titolo 776001) e ``starcraft2`` (Legacy of the Void, 776002) usano un'economia di minerali e gas vespene con le meccaniche condivise di StarCraft — scudi, campi creep e psionici, annessi, decollo degli edifici, edifici in fiamme ed estrazione di gas — oltre a roster di unità, abilità e script IA propri.
- **Aggiunto**: ``warcraft1`` (Orcs & Humans, 776003) ha le fazioni Umana e Orchesca con un'economia di oro e legna e lanciatori di incantesimi semplici. ``warcraft2`` (Beyond the Dark Portal, 776004) aggiunge petrolio, unità navali e lanciatori mago/chierico. ``warcraft3`` (Reign of Chaos, 776005) ha quattro fazioni (Umana, Orchesca, Non Morta, Elfo della Notte) con oro e legna, tassa di mantenimento, eroi e lanciatori di incantesimi.
- **Aggiunto**: i suoni generici di combattimento ed economia sono riutilizzati dal gioco base dove opportuno; ogni suono specifico di incantesimo nelle nuove mod è una sintesi originale conservata nella cartella ``ui/effects/`` di ciascuna mod.
- **Ambito**: ``mods/starcraft1/``, ``mods/starcraft2/``, ``mods/warcraft1/``, ``mods/warcraft2/``, ``mods/warcraft3/``, ``soundrts/tests/test_classic_rts_mods.py``.

**Aggiunto: meccaniche generiche del motore — attributi eroe, mantenimento, edifici estrattori, effetti abilità e stati di combattimento**

- **Aggiunto**: attributi primari dell'eroe definiti dalle regole: righe ``attribute`` (valore base e guadagno per livello), righe ``attr_bonus`` che convertono ogni punto attributo in statistiche derivate, soglie di livello ``xp_thresholds`` ed eroi ``is_revivable`` il cui cadavere risorge solo dopo aver pagato ``revival_cost``. Nessun nome di attributo è hard-coded.
- **Aggiunto**: tassa di mantenimento con ``upkeep_tiers`` / ``upkeep_resources``: quando la popolazione usata di un giocatore supera una soglia percentuale, la stessa percentuale viene detratta solo dal reddito raccolto sugli slot risorsa elencati.
- **Aggiunto**: edifici estrattori con ``is_an_extractor``, ``deposit_volume`` e ``depleted_production_qty`` (un estrattore assorbe le riserve del suo deposito, si esaurisce con la produzione e continua al ritmo esaurito), più controllo del ritmo di raccolta: ``gather_slots`` (lavoratori che estraggono insieme), ``gather_max_workers`` (lavoratori che l'IA assegna in totale) e ``gather_trip_interval_ms`` — le miniere d'oro di Warcraft 3 usano 1 / 5 / 1000 così che una miniera non superi mai un viaggio al secondo.
- **Aggiunto**: ``hp_regen_out_of_combat_delay`` / ``mana_regen_out_of_combat_delay`` così che la rigenerazione attenda che l'unità sia fuori combattimento da un po'.
- **Aggiunto**: stati buff definiti dalle regole — ``stop_actions``, ``invulnerable``, ``rooted``, ``block_ranged``, ``block_regen``, ``invisible``, ``attack_slow_percent``, ``speed_slow_percent``, ``spell_vuln_percent``, ``damage_taken_percent``, ``miss_chance_percent`` ed esplosioni a scadenza ``explode_harm`` / ``explode_radius`` — e nuovi effetti abilità regolati tramite i percorsi heal / emp / purge / cleanse / blink / pull / chain / burn_mana / consume / steal / dark_ritual / debuffs_area.
- **Aggiunto**: nuove meccaniche di combattimento — ``lifesteal_percent`` / ``lifesteal_flat``, stordimento in mischia ``bash_chance_percent`` (con ``bash_damage_bonus``, ``bash_stun_ms`` e ``bash_stun_buff``), ``cleave_percent`` / ``cleave_radius``, rilevamento ``true_sight``, aure tramite ``aura_buff`` / ``aura_buffs`` / ``aura_enemy`` / ``aura_include_self``, edifici in fiamme, metamorfosi, fusione di unità tramite ``can_merge_into`` / ``MergeIntoOrder`` (per esempio due Alti Templari in un Arconte) e unità impacchettabili che si schierano/impacchettano con ``unpack_time`` / ``pack_time``.
- **Aggiunto**: ogni nuovo parametro compare ora nell'interfaccia attributi, con etichette vocali in tutte le 13 lingue dell'interfaccia.
- **Ambito**: ``soundrts/world_hero_attributes.py``, ``soundrts/world_upkeep.py``, ``soundrts/definitions.py``, ``soundrts/worldbuff.py``, ``soundrts/worldskill.py``, ``soundrts/world_extractor.py``, ``soundrts/worldresource.py``, ``soundrts/msgparts.py``, ``soundrts/tests/test_classic_rts_engine.py``, ``soundrts/tests/test_classic_skill_settlement.py``, ``soundrts/tests/test_new_mechanic_attributes_ui.py``.

**Modifica: lavoro sulle prestazioni di percezione, decisioni IA e aggiornamento per tick delle unità**

- **Modifica**: sono state rimosse le ricerche per riflessione più calde (``getattr`` / ``hasattr``) dalla selezione dei bersagli, da ``decide`` / ``can_attack``, dal sistema di percezione (``known_enemies``, ``_update_perception``, ``_update_memory``), dal calcolo della velocità effettiva e dalle interrogazioni delle regole, sostituendole con letture dirette degli attributi e fallback ``try`` / ``except AttributeError`` per gli oggetti duck-typed. Nel bench interno ``cw1`` (15 IA beginner, 5 minuti di gioco) il tick medio è sceso da circa 235 ms a circa 92 ms e le chiamate a ``getattr`` nella stessa finestra sono scese da circa 61 milioni a circa 40 milioni.
- **Ambito**: ``soundrts/combat/targeting.py``, ``soundrts/combat/damage_calculation.py``, ``soundrts/definitions.py``, ``soundrts/worldplayerbase/perception.py``, ``soundrts/worldplayerbase/resources.py``, ``soundrts/worldunit/world_ai_decision.py``, ``soundrts/worldunit/worldcreature.py``, ``soundrts/worldunit/worldworker.py``, ``soundrts/world/world_game.py``.

**Corretto: la schermata attributi ricorda il focus sinistra/destra al ritorno da un dettaglio**

- **Problema**: nella schermata attributi, entrando in un sotto-elemento (addestra / ricerca / usa / migliora) con Invio e premendo Esc, il focus tornava al primo sotto-elemento invece di restare su quello aperto, perché l'aggiornamento per terreno ricostruiva l'elenco e azzerava l'indice di focus orizzontale (sinistra/destra). Il dettaglio annidato perdeva anche il livello esterno.
- **Soluzione**: entrando in un dettaglio il focus corrente viene ora salvato (``push_saved_attributes_state``) in uno stack identificato dal sotto-elemento stesso, e Esc lo ripristina per identità, così il focus resta sullo stesso elemento anche se l'elenco ricostruito lo riordina. I dettagli annidati si svolgono un livello alla volta.
- **Ambito**: ``soundrts/attributes/utils.py``, ``soundrts/attributes/key_bindings.py``, ``soundrts/attributes/display_interface.py``, ``soundrts/tests/test_attributes_focus_restore.py``.

**Corretto: i suoni di raccolta e i loop ambientali non restano più muti per un intero viaggio**

- **Problema**: i rumori ripetuti di raccolta (``RepeatNoise``) attendevano un ritardo casuale fino a un intervallo (~1,5 s) prima del primo colpo, mentre le fasi di raccolta nelle mod WC/SC possono durare appena 2 s: un intero viaggio di miniera/tagliaboschi spesso non suonava affatto. I suoni ancora in decodifica (o senza canale libero) bruciavano inoltre un intero intervallo di silenzio, e i loop di raccolta/costruzione/riparazione non venivano nemmeno precaricati.
- **Soluzione**: il primo colpo di un rumore ripetuto suona ora subito; se il suono non è ancora decodificato o non c'è un canale libero, riprova dopo 0,15 s invece di attendere un intero intervallo. Il precaricatore degli effetti differiti carica anche ``noise``, ``noise_when_building``, ``noise_when_repairing`` e ogni loop di raccolta ``noise_when_exploiting_<type>`` del tipo di unità.
- **Ambito**: ``soundrts/animation.py``, ``soundrts/clientgameentity/sfx_deferred.py``.

**Corretto: The Legend of Raynor capitolo 28 — Vicolo dell'Assassino percorribile e Incrocio dell'Inviato amichevole**

- **Problema**: i nove obiettivi ``demo_marker_footman`` del Vicolo dell'Assassino comparivano su caselle di montagna/alture (``ad30``) e annegavano al primo tick, e consegnare la spada corta al terzo messaggero all'Incrocio dell'Inviato provocava la ritorsione dell'accampamento neutrale lì presente.
- **Problema**: in solitario, il passaggio di de-intensificazione cooperativo riduceva anche gli obiettivi puzzle ``ad30 3 demo_marker_footman`` da 3 a 2 fanti, così l'obiettivo ``killed_target 3`` non poteva mai essere completato come progettato.
- **Soluzione**: le caselle di montagna e alture sono state spostate da ``ad30`` a ``31,30`` così il Vicolo dell'Assassino è percorribile, e l'accampamento neutrale a ``o15`` si chiama ora ``envoy_camp`` con alleanza 1, così l'Incrocio dell'Inviato non ti attacca più. I testi degli obiettivi in cinese e inglese sono stati chiariti di conseguenza.
- **Soluzione**: il capitolo 28 porta ora il marcatore ``; solo: do not deintensify``, così l'adattatore in solitario non divide più per 1,5 i suoi conteggi ``computer_only``: ``ad30 3 demo_marker_footman`` resta a 3 fanti in solitario invece di diventare silenziosamente 2. Il marcatore ``; solo: keep pinned start`` conserva ugualmente ``random_starts 0`` così l'inizio fissato e i suoi trigger dedicati restano raggiungibili in solitario.
- **Soluzione**: premere Tab per ispezionare questi PNG annuncia ora anche il loro numero: quando esistono più unità dello stesso tipo, il titolo vocale riporta il numero corrispondente a ``map_select_index`` (nella stessa casella) o ``map_select_global_index`` (altrimenti) del trigger, a partire da 1 — la stessa numerazione usata dai selettori ``killed_target`` / ``npc_has_item``. Un tipo comparso una sola volta resta senza numero.
- **Ambito**: ``res/single/The Legend of Raynor/28.txt``, ``res/single/The Legend of Raynor/ui/tts.txt``, ``res/single/The Legend of Raynor/ui-zh/tts.txt``, ``soundrts/campaign_map_mode.py``, ``soundrts/clientgameentity/properties.py``, ``soundrts/tests/test_give_item_to_npc.py``.

**Corretto: le definizioni ``is_a`` cicliche o autoreferenziali non bloccano più il caricatore**

- **Soluzione**: la ricerca dell'ereditarietà delle regole (``_val`` in ``soundrts/definitions.py``) tiene ora traccia delle definizioni visitate, così una catena ``is_a`` autoreferenziale (per esempio ``def footman`` / ``is_a footman`` in un file di stile di una mod) termina invece di ricadere in ``RecursionError``.
- **Ambito**: ``soundrts/definitions.py``.


**Corretto: i depositi delle mappe RTS classici ora contengono risorse sufficienti**

- **Problema**: le mappe multigiocatore di Warcraft III, StarCraft I e AoE2 avevano ereditato la scala originale di 75 unità, mentre i loro lavoratori trasportano 5-15 unità per viaggio (i villager di AoE2 ne trasportano 10), così una miniera d'oro o una foresta iniziale si esauriva dopo pochi viaggi.
- **Correzione**: le quantità di miniere d'oro, foreste e giacimenti di minerali nelle mappe multigiocatore di Warcraft III, StarCraft I e AoE2 sono moltiplicate per 10 (261 mappe in totale). In AoE2 sono state scalate solo le righe ereditate letteralmente dalle mappe originali; le sue mappe campagna e i depositi di pietra e bacche erano già alla scala corretta e restano invariati.
- **Documentazione**: ``mod/modding.rst`` (in tutte e cinque le lingue) include ora un riferimento alle meccaniche RTS classici che copre attributi eroe e resurrezione, tassa di mantenimento, stordimento/fendente/drenaggio, percentuali dei buff, flag di stato, aure, fusioni, trasporti, ritmo di raccolta, annessi degli edifici e parametri correlati.
- **Ambito**: ``mods/warcraft3/multi/``, ``mods/starcraft1/multi/``, ``mods/aoe2/multi/``, ``doc_src/src/it/mod/modding.rst``.

1.5.3.1
-------

**Corretto: unità ed edifici AoE2 hanno ora effetti sonori di combattimento**

- **Problema**: molte unità ed edifici AoE2 non avevano suoni di sparo e impatto. Il caso più evidente era il castello, che sparava e colpiva senza audio; anche diverse unità DLC, fortificazioni ed elefanti da guerra avevano lo stesso problema. Le voci vuote ``mdg_hit`` / ``rdg_hit`` agivano come valori terminali e bloccavano l'ereditarietà di suoni validi.
- **Soluzione**: sono stati aggiunti effetti generici alle radici condivise e suoni espliciti per castelli, torri, torri cannoniere, unità da castello, unità DLC ed elefanti. Sono stati aggiunti venti effetti brevi e i suoni di caduta. Tutte le 381 unità e gli edifici armati AoE2 risolvono ora suoni di sparo, impatto e morte.
- **Ambito**: ``mods/aoe2/ui/style.txt``, ``mods/aoe2/ui/sounds/``, ``soundrts/tests/test_aoe2_combat_sfx.py``.

**Corretto: i nomi di accesso numerici non vengono più sostituiti dal testo TTS**

- **Problema**: un nome di accesso uguale al nome di un file audio o a una voce numerica di ``tts.txt`` (ad esempio ``4228``) veniva sostituito sul server dal testo corrispondente.
- **Soluzione**: i nomi di accesso non passano più dalla risoluzione numerica audio/TTS; il testo inserito viene conservato.
- **Ambito**: gestione del nome di accesso e relative prove di regressione.

**Corretto: gli obiettivi di Barbarossa non si completano più all'inizio**

- **Problema**: il capitolo 1 usava ``(has npc_barbarossa)`` per proteggere la corona; l'eroe inizia nell'esercito del giocatore, quindi l'obiettivo si completava subito. Il capitolo 6 aveva lo stesso problema con ``(has npc_emperor_body)``.
- **Soluzione**: entrambe le condizioni iniziali non valide sono state rimosse; gli obiettivi ora avanzano con i corretti trigger di vittoria e sconfitta, con prove di regressione.
- **Ambito**: ``mods/aoe2/single/Barbarossa/1.txt``, ``mods/aoe2/single/Barbarossa/6.txt``, ``soundrts/tests/test_barbarossa_campaign.py``.

**Modifica: inclusi anche dati, campagne, traduzioni e correzioni del motore AoE2**

- **Modifica**: questa build include il lavoro accumulato su civiltà, tecnologie, campagne, localizzazione e nomi delle mappe AoE2, insieme alle correzioni del motore, dell'interfaccia e dei test già presenti nell'albero sorgente.
- **Validazione**: l'intera suite di test passa; vengono saltati solo i previsti test di localizzazione in inglese.

1.5.3.0
-------

**Corretto: gli ID del testo TTS non collidono più con i suoni numerici 6000-6010**

- **Problema**: ``res/ui/actor/6000.ogg`` ... ``6010.ogg`` sono registrazioni dei numeri da 0 a 10, ma i testi dei risultati classificati usavano anch'essi gli ID 6000-6002. La collisione faceva saltare gli OGG al caricatore e stampare ``didn't load 6000.ogg (text exists)`` anche se i file erano presenti.
- **Soluzione**: i tre testi di risultato sono passati agli ID liberi 6025-6027 nel ``tts.txt`` di tutte le lingue, e ``WIN_NOT_COUNTED`` / ``RANKED_LOSS_RECORDED`` / ``RANKED_DRAW_RECORDED`` sono stati aggiornati. La regola di caricamento audio non è stata modificata.
- **Ambito**: ``soundrts/msgparts.py``, ``res/ui*/tts.txt``, ``soundrts/tests/test_tts_sound_id_conflict.py``.

**Corretto: l'eco dei tasti del lettore di schermo non interrompe più il gioco quando il TTS è il locutore**

- **Problema**: con un lettore di schermo attivo e il locutore interno impostato su TTS, ogni lettera/numero premuto come scorciatoia di gioco (movimento, scorciatoie, menu) veniva letto dal lettore, interrompendo la partita.
- **Soluzione**: premendo una lettera o un numero (A-Z, 0-9, tastierino numerico) nella finestra di gioco, la frase corrente del lettore viene silenziata per un breve istante. Le combinazioni Ctrl/Alt e le caselle di testo non sono toccate, quindi i comandi del lettore e la digitazione in chat/nomi continuano a funzionare. Quando il locutore è il lettore di schermo, la sua voce non viene mai annullata.
- **Ambito**: ``soundrts/lib/tts.py``, ``soundrts/lib/voice.py``, ``soundrts/clientgame/game_input_handler.py``, ``soundrts/clientmenu.py``, ``soundrts/clientmain.py``, ``soundrts/tests/test_sr_owns_primary.py``.

**Modificato: l'output di debug è di nuovo disponibile**

- **Modifica**: i log di debug soppressi nella build precedente sono tornati: i messaggi ``didn't load NNNN.ogg (text exists)`` della cache audio, il livello debug in console (non solo gli avvisi) e le tracce ``DEBUG: ...`` dei dettagli unità. Tornano utili per diagnosticare problemi di audio, TTS e attributi.
- **Ambito**: ``soundrts/lib/sound_cache.py``, ``soundrts/clientmain.py``, ``soundrts/attributes/unit_detail.py``.

1.5.2.9
-------

**Aggiunto: giocatori online, chat privata, amici e un risultato ufficiale per la classifica**

- **Aggiunto**: la lobby ha ora un **elenco dei giocatori online** (una voce «giocatori»): chi è connesso, il suo stato (in lobby, in una stanza, in partita, inattivo, invisibile), il rapporto con te (amico / bloccato), e una schermata di **dettagli del giocatore** con profilo e storico.
- **Aggiunto**: **chat privata** (``whisper``) con qualsiasi giocatore online, e il server tiene un elenco di **amici** e uno di giocatori **bloccati** (``friend`` / ``block``). Aggiungere un amico è immediato -- nessuna richiesta da accettare -- perché su un server senza account una richiesta reciproca non dimostra nulla; l'altro giocatore ha comunque l'ultima parola tramite l'elenco dei bloccati. Un giocatore bloccato non può sussurrarti.
- **Aggiunto**: una modalità **invisibile** (``invisible``): non compari negli elenchi degli altri.
- **Aggiunto**: ora è il server a decidere il **risultato ufficiale di una partita multigiocatore**. Non simula nulla: ogni client invia il proprio ``match_result`` (vittoria / sconfitta / pareggio) a fine partita, il server confronta i resoconti e, quando concordano, registra una vittoria al vincitore e una sconfitta allo sconfitto nello storico dei giocatori, poi invia a entrambi il risultato ufficiale. Quando i resoconti **non concordano** (due giocatori si attribuiscono la vittoria), nessuno riceve una vittoria. Il risultato compare anche come titolo di grado in classifica.
- **Ambito**: ``soundrts/serverroom.py``, ``soundrts/servermain.py``, ``soundrts/serverclient.py``, ``soundrts/clientservermenu.py``, ``soundrts/player_records.py``, ``soundrts/player_social.py``, ``soundrts/player_text.py``, ``soundrts/tests/test_online_players.py``, ``soundrts/tests/test_official_match_result.py``.

**Aggiunto: il pannello della chat (F7)**

- **Aggiunto**: **F7** apre un pannello di chat sopra la partita: una casella di inserimento e l'elenco dei messaggi con cui condivide lo schermo (Tab passa dall'una all'altro, Esc chiude). I messaggi pubblici e privati sono distinti, e si possono rileggere i messaggi precedenti.
- **Corretto**: in partita l'elenco dei messaggi di F7 poteva restare **vuoto** anche se la chat veniva letta, perché la chat degli altri giocatori arriva come messaggio importante e solo gli avvisi normali finivano nell'elenco. Ora vengono salvati entrambi i percorsi (gli avvisi dell'alleanza restano fuori) e Tab continua a scorrere l'elenco.
- **Corretto**: dopo l'aggiunta del canale alleanza, Tab poteva smettere di funzionare nel pannello chat in partita (una costante di tasto non definita nella finestra nativa). Tab scorre l'elenco dei messaggi e Ctrl+Tab cambia canale.
- **Aggiunto**: un **canale alleanza** in partita. **Ctrl+Tab** scambia il pannello tra la chat pubblica e quella dell'alleanza, e **Maiusc+F7** lo apre direttamente sul canale alleanza: un messaggio inviato lì raggiunge solo i giocatori della tua alleanza, mai gli altri. Senza alleati umani il canale torna alla chat pubblica (e lo dice). Le righe dell'alleanza sono lette con il marcatore «(alleanza)» e archiviate a parte, così la finestra può mostrarle di nuovo.
- **Ambito**: ``soundrts/msgparts.py`` (``CHAT_*``), ``soundrts/serverroom.py``, ``soundrts/serverclient.py``, ``soundrts/worldplayerbase/commands.py``, ``soundrts/clientgame/game_audio.py``, ``soundrts/clientmenu.py``, ``soundrts/native_input.py``, ``soundrts/tests/test_chat_panel.py``, ``soundrts/tests/test_team_chat_channel.py``, ``soundrts/tests/test_say_team_allowed_states.py``.

**Corretto: nella lobby i menu si aprivano uno sopra l'altro**

- **Problema**: uscendo dal menu degli amici si finiva nell'elenco dei giocatori online invece che nella lobby («un posto vuoto dove nessun tasto fa nulla»), e il menu dei giocatori ne apriva un altro dall'interno del proprio ciclo, così Esc non tornava mai alla lobby.
- **Soluzione**: il menu degli amici torna alla lobby e il menu dei giocatori si aggiorna sul posto.
- **Problema**: le righe lette tra un menu e l'altro andavano perse: dopo una partita si perdeva la riga degli inviti aggiornata (un invito a una stanza che non esisteva più) e la risposta dei giocatori (il menu dei giocatori si apriva vuoto).
- **Soluzione**: le righe lette in attesa del risultato ufficiale vengono conservate invece di essere scartate.
- **Ambito**: ``soundrts/clientservermenu.py``, ``soundrts/tests/test_friends_menu.py``, ``soundrts/tests/test_server_menu_line_polling.py``.

**Corretto: le stanze multigiocatore finite restavano nell'elenco delle partite del server**

- **Soluzione**: una partita conclusa esce da ``games`` / ``list_games`` del server.
- **Ambito**: ``soundrts/serverroom.py``, ``soundrts/tests/test_server_game_cleanup.py``.

**Corretto: il pannello della chat (F7)**

- **Problema**: in partita, aprire il pannello della chat metteva in pausa il gioco: il pannello pygame eseguiva il proprio ciclo e bloccava il ciclo del gioco, quindi nulla avanzava finché non lo si chiudeva.
- **Soluzione**: in partita il pannello pygame ora avanza a passi: il ciclo del gioco gli passa i tasti mentre il gioco continua (timer, unità, aggiornamenti del server). Nei menu e nella lobby il pannello mantiene il vecchio comportamento bloccante.
- **Problema**: nella lobby, un messaggio inviato dal pannello pygame veniva letto solo dopo la chiusura del pannello (l'eco del server era letta dal ciclo del menu, che il pannello bloccava).
- **Soluzione**: il pannello legge le righe della chat mentre è aperto, così l'eco e i messaggi degli altri giocatori vengono letti subito.
- **Modifica**: inviare un messaggio non annuncia più "inviato": l'eco del messaggio è sufficiente.
- **Ambito**: ``soundrts/clientmenu.py``, ``soundrts/clientgame/game_input_handler.py``, ``soundrts/clientgame/game_audio.py``, ``soundrts/clientgame/game_interface_base.py``, ``soundrts/tests/test_chat_panel.py``.

1.5.2.8
-------

**Aggiunto: l'impostazione del parlatore (screen reader, TTS o automatico)**

- **Aggiunto**: le impostazioni della libreria vocale hanno ora un'opzione **parlatore**: scegliere **screen reader**, **TTS** o **automatico** (quello disponibile). Viene salvata in ``SoundRTS.ini`` come ``speaker``.
- **Ambito**: ``soundrts/clientmain.py``, ``soundrts/msgparts.py`` (``VOICE_SPEAKER*``).

**Corretto: il TTS non leggeva lo storico (F5) e saltava l'obiettivo iniziale**

- **Problema**: in modalità TTS, F5 non ripeteva il messaggio precedente.
- **Causa 1**: quando non era ancora stato detto nulla (partita nuova, ``current`` in fondo all'elenco), ``previous()`` tornava indietro dalla prima voce invece di partire dall'ultima.
- **Causa 2**: i frammenti ancora in coda della riga interrotta venivano scambiati per la fine della riga ripetuta, così la riproduzione la superava e F5 non poteva mai tornare indietro.
- **Soluzione**: ``previous()`` ora parte dall'ultimo messaggio quando non è ancora stato detto nulla, e la coda viene svuotata quando si ripete una riga.
- **Problema**: premendo Avvia si saltava l'obiettivo iniziale entrando subito in partita, e i messaggi in coda dopo una ripetizione con F5 non venivano letti da soli.
- **Causa 3**: l'arresto del TTS veniva eseguito in ritardo nel thread vocale e cancellava lo stato «sta ancora parlando» di una riga **più recente**, così l'obiettivo veniva considerato subito concluso.
- **Causa 4**: il tasto Invio che confermava la voce di menu restava nella coda degli eventi e l'obiettivo scorrevole lo leggeva come «salta».
- **Soluzione**: l'arresto ora porta un contatore di generazione e cancella solo lo stato della riga che ha fermato; gli eventi Invio/Esc rimasti vengono scartati all'inizio dell'obiettivo; e i messaggi in coda riprendono normalmente dopo una ripetizione.
- **Ambito**: ``soundrts/lib/voice.py``, ``soundrts/lib/voicechannel.py``, ``soundrts/lib/game_tts.py``.

1.5.2.7
-------

**Corretto: dopo un'interruzione di rete restava un giocatore "fantasma" sul server**

- **Problema**: mentre si aspettano giocatori nella lobby di un server altrui, se la rete cade (si stacca il cavo, il Wi-Fi salta), il client impiega un po' ad avvisare che la "connessione è stata interrotta". Quando la rete torna e si rientra nello stesso server, si scopre che **il giocatore originale è ancora lì, senza essere stato cacciato** -- così il nome resta occupato e chi rientra viene rinominato in "giocatore2".
- **Causa 1 (il client non chiudeva mai il socket)**: ``connect_and_play()`` chiudeva la connessione solo sul percorso felice, quindi una connessione finita con "connessione interrotta" restava aperta fino al passaggio del garbage collector. Un socket aperto mantiene il server che elenca quel giocatore come collegato.
- **Causa 2 (il server non aveva modo di accorgersene)**: un client che aspetta in lobby non invia nessun dato di gioco. Se la sua rete muore, la connessione TCP non necessariamente si chiude -- non arriva FIN né RST, e la connessione resta *semiaperta*. Il server non vede nulla e tiene il giocatore nelle sue liste per sempre.
- **Causa 3 (la pulizia non partiva mai)**: il server ripuliva le liste solo quando accadeva qualcosa. Un server con la lobby piena di giocatori inattivi vede pochissima attività, quindi la pulizia non arrivava proprio a girare.
- **Soluzione**: è stato aggiunto un **heartbeat**. Il client invia un ``ping`` ogni 20 secondi e il server risponde con un ``pong``.
    - **Lato server**: il server registra quando ha sentito l'ultima volta ogni client. Un client che tace da più di 60 secondi viene disconnesso -- i suoi pacchetti non arrivano più al server. Il server ora esegue la pulizia **a timer**, invece di aspettare che accada qualcosa.
    - **Lato client**: scrivere su un socket morto *ha successo* (i dati finiscono nel buffer di invio del sistema e si perdono per strada), quindi il client non può sapere che il server se n'è andato scrivendo; può saperlo solo **aspettando una risposta**. Quando il server smette di rispondere all'heartbeat, il client segnala "connessione interrotta" invece di lasciare il giocatore in un menu congelato.
    - **L'heartbeat tiene lontani anche i gateway NAT**: anche i loro pacchetti di sonda sono traffico, quindi la connessione ociosa viene buttata via meno facilmente -- ed è proprio la connessione ociosa buttata via la causa più comune della connessione semiaperta descritta sopra.
- **Chi aspetta non viene mai cacciato**: questo **non** è un timeout del tipo "15 minuti inattivo e ti cacciano".
    - Il client **continua** a mandare heartbeat, quindi aspettare un'ora in lobby non è un problema.
    - Viene giudicato solo un client che ha **davvero mandato un heartbeat**. Una versione vecchia (1.5.2.6) o un client di terze parti non manda mai ``ping``, e per quelli il silenzio è lo stato normale -- quindi **non vengono mai giudicati né cacciati**. Resta pienamente compatibile con gli altri giocatori in lobby.
    - Il limite è generoso (diversi intervalli di heartbeat), quindi un client che è solo occupato per un momento (una mappa enorme, un disco lento, un calo di frame) non viene buttato fuori.
- **Novità**: ``ping`` è accettato in **tutti** gli stati -- la lobby, la preparazione, l'attesa dell'inizio partita, in partita, come spettatore, e anche prima del login. Così un client bloccato sulla schermata di login può a sua volta dimostrare di essere vivo.
- **Ambito**: ``soundrts/liveness.py`` (nuovo), ``soundrts/serverclient.py``, ``soundrts/serverroom.py``, ``soundrts/servermain.py``, ``soundrts/clientserver.py``, ``soundrts/clientservermenu.py``, ``soundrts/worldclient.py``, ``soundrts/tests/test_lobby_ghost_disconnect.py`` (nuovo), ``soundrts/tests/test_client_ghost_disconnect.py`` (nuovo).

**Verifica**

- ``soundrts/tests/test_lobby_ghost_disconnect.py`` -- test nuovi: l'heartbeat tiene vivo un client; un client vecchio che non fa mai ping non viene mai cacciato; il server disconnette un client che non risponde su socket reali; il nome torna libero una volta rimosso il fantasma (la riconnessione non viene rinominata in ``tester2``); e, con un **proxy congelabile che stacca davvero la rete** (la connessione resta ESTABLISHED, senza FIN e senza RST -- esattamente ciò di cui un fantasma è fatto), il server dimentica il client e il nome viene liberato.
- ``soundrts/tests/test_client_ghost_disconnect.py`` -- test nuovi: il socket viene chiuso all'uscita normale, all'uscita abortita e all'uscita per errore imprevisto; quando l'heartbeat è dovuto; che il client segnala la connessione rotta quando il server smette di rispondere; e che un server che **non** risponde mai all'heartbeat non viene mai dato per morto (i server vecchi continuano a funzionare).

1.5.2.6
-------

**Corretto: costruire un edificio costava il doppio, e il secondo addebito usava il prezzo senza sconto**

- **Problema**: con 10 di oro nell'Età Feudale, ordinare un municipio annunciava "10 di oro" e lasciava il giocatore con **-2 di oro**. Il costo nelle regole del municipio è ``cost 12 16``, e l'Età Feudale dà uno sconto di 2 oro (``phase bonus ... cost -2 0 ...``), quindi il prezzo *mostrato* (10) non era quello *addebitato* (12).
- **Causa 1 (le risorse venivano addebitate due volte)**: l'ordine di costruzione prenotava subito il costo **scontato** (10) e lo rimborsava quando l'operaio arrivava al cantiere. La ``BuildingSite`` addebitava quindi di nuovo il **costo grezzo delle regole** (12). L'edificio veniva fatturato due volte, e la seconda fattura era al prezzo senza sconto -- per questo il giocatore finiva con 12 spesi su 10.
- **Causa 2 (il rimborso usava il prezzo attuale, non quello pagato)**: il rimborso della prenotazione ricalcolava il costo dell'ordine invece di ricordare quanto era stato realmente addebitato. Se il costo cambiava fra la prenotazione e il rimborso (un passaggio d'età, una tecnologia, un bonus di civiltà), la differenza creava o distruggeva risorse in silenzio.
- **Correzione**: l'ordine di costruzione passa ora al cantiere la quantità che ha realmente addebitato (``paid_cost``), e il cantiere addebita esattamente quella quantità -- il prezzo mostrato al giocatore. La prenotazione registra quella quantità come istantanea (``reserved_cost``) e il rimborso restituisce esattamente quell'istantanea.
- **Correzione**: annullare un edificio in costruzione (``cancel_building``) restituisce ora esattamente la quantità addebitata, invece del costo grezzo delle regole.
- **Ambito**: ``soundrts/worldunit/worldcreature.py``, ``soundrts/worldorders/production.py``, ``soundrts/worldorders/base.py``, ``soundrts/worldorders/immediate.py``, ``soundrts/worldplayerbase/resources.py``, ``soundrts/tests/test_build_cost_not_double_charged.py``.

**Verifica**

- ``soundrts/tests/test_build_cost_not_double_charged.py`` -- nuovi test: prenotare e poi liberare un progetto restituisce esattamente quanto è stato preso, un cambio di costo fra prenotazione e rimborso non fa perdere risorse, e uno scenario feudale completo -- 10 di oro in entrata, municipio ordinato, 0 di oro alla fine -- non porta mai il giocatore in oro negativo.
- Lo stesso scenario riprodotto con il comportamento precedente riproduce esattamente i **-2 di oro** segnalati; con la correzione il giocatore finisce a **0 di oro**.

1.5.2.5
-------

**Aggiunto: tempo di esistenza per cadaveri di caccia e oggetti a terra**

- **Aggiunto**: il cadavere raccoglibile che resta a terra quando muore un animale (cervo / pecora / cinghiale) ora **scompare dopo un po'**. La nuova parola chiave è ``deposit_decay`` (si scrive su una ``class deposit``, in **secondi**; ``0`` significa "non scompare mai"). Nel mod AoE2 sia ``food_carcass`` sia ``food_livestock`` hanno ``deposit_decay 120`` (due minuti); i depositi normali della mappa (miniere d'oro, boschi) non ne risentono.
- **Aggiunto**: anche gli oggetti lasciati a terra ora **scompaiono dopo un po'**. La nuova parola chiave è ``item_decay`` (si scrive su una ``class item``, in **secondi**; ``0`` significa "non scompare mai"). Il conto alla rovescia scorre **solo mentre l'oggetto è a terra** — raccoglierlo lo ferma, e buttarlo di nuovo lo riavvia.
- **Corretto**: gli oggetti a terra **non venivano mai aggiornati** — la classe ``Item`` non aveva metodi ``update`` / ``slow_update``, quindi ``world.register_entity`` non li aggiungeva ad ``active_objects`` e il ciclo del mondo non li chiamava mai. Era la vera causa del fatto che "le cose a terra non scomparivano mai". Ora entrambi i metodi esistono, quindi gli oggetti vengono registrati come oggetti attivi e il conto alla rovescia parte davvero.
- **Nota**: il ``relic`` del mod AoE2 **non** ha ``item_decay`` di proposito — le campagne trattano le reliquie come obiettivi obbligatori (p. es. il capitolo 12 di *The Legend of Raynor* prevede che il giocatore consegni una ``gold_coin`` al mercante, e il capitolo 22 prevede che una ``gold_coin`` sia ancora per terra); se un oggetto del genere scade, la campagna non può essere completata. Anche ``treasure_chest`` / ``gold_pile`` / ``gold_coin`` in ``res/rules.txt`` restano a ``0``. Scrivi ``item_decay <secondi>`` nel tuo mod se vuoi una durata limitata.
- **Ambito**: ``soundrts/worldresource.py``, ``soundrts/worlditem.py``, ``soundrts/worldunit/world_order.py``, ``soundrts/worldunit/world_status_update.py``, ``soundrts/definitions.py``, ``mods/aoe2/rules.txt``, ``res/rules.txt``, ``soundrts/tests/test_ground_item_decay.py``.

**Corretto: una pecora rivendicata veniva annunciata come soldato perso, e una pecora uccisa come nemico neutralizzato**

- **Problema**: una pecora che il giocatore aveva rivendicato (di cui aveva preso il controllo) era una **unità militare** agli occhi delle statistiche e della voce. Quando una cavalleria da ricognizione nemica la uccideva, il gioco annunciava "pecora neutralizzata in 2 , 1" e "pecora persa in 2 , 1", e le statistiche finali mostravano "4 unità prodotte, 1 persa, 0 neutralizzate" -- una perdita fantasma che traeva anche in basso il punteggio di sopravvivenza. Uccidere una pecora, d'altra parte, contava come "neutralizzare un nemico", gonfiando il punteggio di combattimento.
- **Causa**: la pecora generata dal giocatore neutrale della fauna porta con sé un vecchio flag ``_stats_counted_produced`` di quel momento, e il trasferimento di proprietà non lo cancellava. Il bestiame passava anche dai contatori ``lost`` / ``killed`` dei soldati.
- **Miglioramento (statistiche)**: il bestiame (animali che si possono radunare / rivendicare) è ora del tutto escluso dai contatori delle unità -- non viene mai contato come prodotto, perso o neutralizzato, in qualunque modo muoia. Il trasferimento di proprietà di un'unità cancella il vecchio flag di produzione. Le statistiche finali mostrano ora "4 unità prodotte, 0 perse, 0 neutralizzate" nello stesso scenario.
- **Miglioramento (annunci)**: la morte di un animale ha il suo annuncio: il gioco dice "1 pecora macellata in 2 , 1" invece della formulazione militare "neutralizzata" / "persa". Il numero viene pronunciato come di consueto (più morti insieme diventano "2 pecore macellate" / "20 pecore macellate"), come per "N nemici neutralizzati" -- pecore, cervi e cinghiali di AoE2 hanno ``no_number 1`` nelle regole (senza indice quando ce n'è uno solo di quel tipo), che vale per gli annunci abituali del gregge ma non per l'annuncio di morte. **Una tua unità (tua o di un alleato) che uccide una pecora tua non viene più annunciata** -- non serve dirti cosa hai fatto con le tue mani; uccidere una pecora neutra (non ancora reclamata) viene ancora annunciato, perché quello è cacciare. Le unità militari mantengono i vecchi annunci.
- **Ambito**: ``soundrts/worldplayerbase/base.py``, ``soundrts/worldunit/world_attributes.py``, ``soundrts/worldunit/worldbase.py``, ``soundrts/worldunit/worldcreature.py``, ``soundrts/clientgameentity/events.py``, ``soundrts/clientgame/game_interface_base.py``, ``soundrts/clientgame/game_unit_control.py``, ``soundrts/msgparts.py``, ``res/ui*/tts.txt`` (13 lingue), ``soundrts/tests/test_livestock_kill_stats.py``, ``soundrts/tests/test_livestock_death_announcement.py``.

**Verifica**

- ``soundrts/tests/test_ground_item_decay.py`` -- nuovi test: entrambe le nuove parole chiave vengono interpretate come secondi, un cadavere di caccia scade per tempo, una risorsa o un oggetto senza limite configurato non scade mai, un oggetto inizia a contare quando viene lasciato a terra e si ferma quando viene raccolto.
- ``soundrts/tests/test_livestock_kill_stats.py`` e ``soundrts/tests/test_livestock_death_announcement.py`` -- la morte del bestiame non conta come perdita né come nemico neutralizzato, l'annuncio di morte di un animale riporta la quantità e il fuoco amico sulle tue pecore non dice nulla.

**Aggiunto: respawn dei nemici (revival dei mostri in stile RPG)**

- **Aggiunto**: unità ed edifici possono ora **ricomparire dopo essere stati distrutti** — come le tane infinite di mostri di un RPG. La nuova parola chiave delle regole è ``respawn_time <secondi>`` (si scrive in una definizione di ``class``; ``0`` significa "non rispawna mai"). Un'unità distrutta ricompare **nel quadrato dove è caduta**, dopo quel numero di secondi, come un'unità **completamente nuova**: piena vita, nessun buff residuo e senza conservare livello o XP.
- **Aggiunto**: la riga di mappa ``computer_only`` accetta la nuova sintassi ``respawn <tipo> <secondi>``, così il ritardo di respawn può essere impostato **per tipo di unità**. Per esempio ``computer_only 0 0 b3 20 footman 20 archer respawn footman 20 respawn archer 30`` significa che i fanti di quello slot tornano dopo 20 secondi e gli arcieri dopo 30; ``respawn <tipo> 0`` significa che quel tipo non torna mai. L'impostazione della mappa ha la precedenza sul ``respawn_time`` delle regole.
- **Aggiunto**: un **esercito che rispawna non perde mai** — annientarlo non fa dichiarare sconfitta quel computer, perché le sue unità stanno per tornare. Il controllo copre anche il vecchio revival degli eroi (``is_revivable`` + ``revival_time``): un'unità **in attesa di revival tiene viva la sua fazione** anch'essa. Prima era un bug: un computer la cui unica unità poteva essere revival veniva dichiarato sconfitto appena quella unità moriva, anche se stava per tornare.
- **Miglioramento**: se il quadrato è pieno quando scade il timer (c'è un giocatore lì), il respawn viene **posticipato** al tick successivo invece di sovrapporre unità.
- **Esempio**: la guarnigione di b3 della mappa "zombie planet" (``res/multi/z5.txt``) ora rispawna — fanti e arcieri dopo 20 secondi, cavalieri dopo 25, catapulte dopo 40, draghi dopo 45, maghi e sacerdoti dopo 30. La fauna neutra della stessa casella (cervo / pecora / cinghiale) non rispawna.
- **Ambito**: ``soundrts/world_respawn.py``, ``soundrts/worldunit/worldcreature.py``, ``soundrts/worldunit/world_attributes.py``, ``soundrts/worldplayerbase/base.py``, ``soundrts/worldplayerbase/triggers.py``, ``soundrts/world/world_map.py``, ``soundrts/world/world_core.py``, ``soundrts/world/world_objects.py``, ``soundrts/world/world_game.py``, ``soundrts/definitions.py``, ``res/multi/z5.txt``.

**Verifica**

- ``soundrts/tests/test_respawn.py`` e ``soundrts/tests/test_respawn_end_to_end.py`` -- nuovi test: ``respawn_time`` viene interpretato in secondi, la sintassi ``respawn`` della mappa viene estratta dalla lista di unità e sovrascrive il valore delle regole, un'unità uccisa entra in coda per il respawn, allo scadere del timer compare una nuova unità a piena vita sul vecchio quadrato, la coda sopravvive a un salvataggio / caricamento e continua a far rispawnare, né un esercito che rispawna né un eroe in attesa di revival fanno perdere il nemico, e un giocatore normale senza unità perde comunque.

- ``soundrts/tests/test_respawn_group.py`` e ``soundrts/tests/test_z5_group_respawn.py`` -- i test del respawn di fazione: ``respawn_group`` viene estratto dalla lista delle unità, è mutuamente esclusivo con il ``respawn`` per tipo (con un avviso), la guarnigione torna intera dopo essere stata annientata, non conta come sconfitta mentre aspetta, e la guarnigione che torna può essere annientata di nuovo.
**Aggiunto: respawn di un'inte ra fazione (la guarnigione torna come un tutto)**

- **Aggiunto**: oltre al respawn per unità, ora un'intera **fazione** può tornare dopo essere stata sconfitta — come un punto di generazione di un boss in un RPG. La riga di mappa ``computer_only`` accetta la nuova sintassi ``respawn_group <secondi>``: ``computer_only 0 0 b3 20 footman 20 archer respawn_group 60`` significa che l'orologio parte nel momento in cui **vengono distrutte tutte le unità** di quella fazione, e 60 secondi dopo la sua **guarnigione originale** torna al suo posto: gli stessi tipi di unità, gli stessi numeri, sulle stesse caselle (edifici compresi).
- **Aggiunto**: tutto ciò che torna è **completamente nuovo**: piena vita, nessun buff residuo e senza conservare livello o XP. Mentre la fazione aspetta, **non** conta come sconfitta — sta per tornare. La guarnigione che torna può essere annientata di nuovo, il che mette in coda un altro respawn; si ripete.
- **Nota**: ``respawn_group`` e il ``respawn <tipo> <secondi>`` per tipo sono **mutuamente esclusivi**. Se uno slot ha entrambi, vince ``respawn_group`` e le impostazioni per tipo vengono scartate (il caricatore della mappa avvisa). Il motivo è semplice: il respawn per unità implica che la fazione non viene mai davvero sconfitta. In uno slot che usa ``respawn_group``, il ``respawn_time`` delle regole non vale.
- **Esempio**: la guarnigione di b3 della mappa «zombie planet» (``res/multi/z5.txt``) usa ora ``respawn_group 60`` — i 140 nemici (20 fanti, 20 arcieri, 20 cavalieri, 20 catapulthe, 20 draghi, 20 maghi, 20 sacerdoti) tornano a b3 sessanta secondi dopo essere stati annientati. La fauna neutra della stessa casella (cervi / pecore / cinghiali) non rispawna.

**Migliorato: l'IA non esegue più una ricerca di percorso completa solo per chiedere se un'unità può camminare fin li**

- **Problema**: l'IA faceva in realtà una sola domanda sì o no — «questa unità può camminare fino a quella casella?» — ma ne pagava il costo completo dell'A* di ricerca del percorso. Quella ricerca inserisce la casella di partenza e quella di destinazione nel grafo condiviso del mondo, lo esplora e poi ricostruisce l'intero percorso seguendo la catena ``came_from``. Sia la manipolazione del grafo sia la ricostruzione sono lavoro sprecato per una domanda la cui risposta è un singolo booleano.
- **Miglioramento**: una ricerca di raggiungibilità dedicata (``Square.can_reach``) risponde ora alla domanda sul grafo delle uscite senza toccare il grafo condiviso e senza ricostruire nulla, e si ferma appena raggiunge la destinazione. Le risposte vengono anche memorizzate in bucket da 1500 ms — la stessa finestra già usata dalla cache dei percorsi, così un bucket copre due tick.
- **Miglioramento**: l'IA ha anche smesso di copiare l'intero suo insieme di percezione e memoria a ogni scansione. Percorrere i due insiemi direttamente visita le stesse entità senza materializzare una copia di diverse migliaia di oggetti ogni volta.
- **Ambito**: ``soundrts/worldroom.py``, ``soundrts/worldplayercomputer.py``, ``soundrts/tests/test_square_can_reach.py``.

**Verifica**

- ``soundrts/tests/test_square_can_reach.py`` — nuovi test: la ricerca di raggiungibilità concorda con la ricerca del percorso completo su caselle collegate direttamente, caselle scollegate, catene a più salti, passaggi bloccati e uscite bloccate da boschi, il bersaglio uguale a se stessi e la destinazione ``None``, e la memorizzazione da 1500 ms risponde a una query ripetuta senza effettuare di nuovo la ricerca.
- Test differenziale contro ``shortest_path_to(places=True)`` — 230.162 chiamate reali durante una partita di 10 minuti, 0 discrepanze; e 142.191 coppie di caselle su tutti i giocatori, 0 discrepanze.
- Entrambe le implementazioni rilanciate sullo *stesso* mondo congelato e sulle *stesse* query (così il confronto non risente della non determinismo intrinseco del motore): la ricerca di raggiungibilità costa dall'1,6 al 7,4 per cento in meno per query, con una media intorno al 4 per cento.
- Il benchmark completo di 40 minuti su cw1 (15 computer principianti) è passato da 2319,9 s a 2273,6 s di tempo reale, mentre la funzione di ricerca dei percorsi è scesa da 338,4 s di tempo cumulativo su 358.578 chiamate a 243,3 s su 200.176 chiamate — e la partita ottimizzata si è conclusa con 1474 unità invece di 1197, quindi ha fatto più lavoro in meno tempo.

1.5.2.4
-------

**Aggiunto: un livello di scudo (scudi al plasma dei Protoss / scudi di SC2)**

- **Aggiunto**: un’unità può ora avere un **pool di scudi** davanti ai punti vita. Il danno viene sottratto prima dallo scudo; solo l’eccedenza raggiunge la vita. Le nuove parole chiave sono ``shield_max`` (dimensione del pool), ``shield_start`` (lo scudo con cui l’unità appare), ``shield_regen`` (punti ripristinati per tick), ``shield_regen_cd`` (attesa fra due tick), ``shield_regen_ready`` (preparazione prima del primo tick) e ``shield_pierce`` (danno che ignora completamente il pool di scudi del **difensore**, come una tempesta psionica).
- **Aggiunto**: lo scudo si rigenera **fuori dal combattimento**. Subire danni riavvia il temporizzatore, quindi l’unità ricarica il proprio scudo solo dopo ``shield_regen_ready`` + ``shield_regen_cd`` secondi senza essere colpita: esattamente il comportamento dello scudo al plasma di StarCraft.
- **Aggiunto**: un miglioramento può aumentare il pool con la riga già esistente ``effect bonus shield_max N``. Il bonus scala anche lo scudo **corrente**, così un’unità che aveva già uno scudo non resta con un pool più piccolo dopo la ricerca.
- **Ambito**: ``soundrts/combat/damage_effects.py``, ``soundrts/worldunit/world_status_update.py``, ``soundrts/worldunit/worldcreature.py``, ``soundrts/worldupgrade/attribute_effects.py``, ``soundrts/definitions.py``.

**Aggiunto: apparizione tramite salto e canale nydus (invocazione istantanea)**

- **Aggiunto**: un edificio può ora teletrasportare unità su una casella remota. Il **portale di salto** protoss e il **canale nydus** zerg sono la stessa primitiva del motore, e nessuno dei due è codificato nel sorgente: l’edificio dichiara che cosa può evocare.
- **Aggiunto**: le nuove parole chiave sono ``warp_in_types`` (i tipi di unità che può evocare), ``warp_in_charge`` (quante unità prima della ricarica), ``warp_in_recharge`` (il tempo di ricarica in secondi), ``warp_in_needs_field`` (il campo di costruzione che la casella di destinazione deve avere — ``psi`` per il portale di salto, ``creep`` per il nydus), ``warp_in_field_radius_m`` (il raggio del campo proiettato dall’edificio), ``warp_in_effect`` (una classe di effetto schierata nella destinazione) e ``warp_in_skill`` (la parola chiave dell’ordine, ``warp_in`` o ``nydus_in``).
- **Aggiunto**: un edificio che dichiara ``warp_in_types`` riceve automaticamente l’ordine corrispondente nel suo menu dei comandi — clic destro sull’edificio, scelta del tipo di unità e poi della casella di destinazione. La destinazione deve avere il campo di costruzione richiesto e trovarsi entro ``warp_in_field_radius_m``.
- **Ambito**: ``soundrts/world_warp_in.py``, ``soundrts/worldorders/warp_in.py``, ``soundrts/definitions.py``.

**Aggiunto: edifici in fiamme (gli edifici con poca vita prendono fuoco)**

- **Aggiunto**: un edificio la cui vita scende sotto una soglia prende fuoco e continua a perdere vita finché non esplode: il comportamento dell’«edificio in fiamme» di StarCraft 1 e 2. Le nuove parole chiave sono ``burn_hp_threshold_pct`` (la percentuale della vita massima sotto la quale inizia il fuoco; 33 per default), ``burn_damage`` (la vita persa per tick) e ``burn_interval`` (i secondi fra due tick).
- **Ambito**: ``soundrts/world_building_burn.py``, ``soundrts/worldunit/world_status_update.py``, ``soundrts/definitions.py``.

**Migliorato: il mod di StarCraft ora copre StarCraft 1 e StarCraft 2**

- **Aggiunto**: il file di regole del mod di StarCraft porta ora **scudi al plasma** sulle unità e sugli edifici Protoss, e i miglioramenti ``protoss_plasma_shields`` da 1 a 3 aumentano il pool di scudi.
- **Aggiunto**: completata la rosa di SC2 — Orbital Command, MULE, Reaper, Banshee, Raven, Cyclone, Sentry, Stalker, Immortal, Void Ray, Baneling, Infestor, Ravager, Viper e Brood Lord.
- **Aggiunto**: gli edifici portale di salto e nydus, collegati al menu dei comandi.
- **Cambiato**: le unità da combattimento non si bloccano più a vicenda (``collision 0`` sulle classi base leggera / corazzata / pesante), che è il modello di movimento di StarCraft. Gli edifici continuano a bloccare.
- **Cambiato**: i soldati e i lavoratori zerg ricevono rigenerazione naturale fuori dal combattimento (``hp_regen 0.5``, ``hp_regen_cd 5``, ``hp_regen_ready 8``) tramite una nuova classe base ``zerg_unit``.
- **Ambito**: ``mods/starcraft/rules.txt``, ``res/ui/style.txt``, ``res/ui*/tts.txt``.

**Aggiunto: documentate le nuove parole chiave**

- La guida alla modding ha acquisito una sezione **«Parole chiave per le mod di StarCraft»** che copre il livello di scudo, l’apparizione tramite salto / nydus, gli edifici in fiamme, la rigenerazione fuori combattimento e la collisione fra unità, con una tabella e un esempio di regole per ciascuno. È stata scritta in **tutte e 5 le lingue della documentazione** (inglese, cinese, spagnolo, italiano e portoghese brasiliano).
- **Aggiunto**: test di regressione per ogni nuova primitiva: ``test_starcraft_shields.py``, ``test_starcraft_warp_in.py`` e ``test_starcraft_building_burn.py``, più l’audit delle note di rilascio ``test_changelog_1524.py``.
- **Ambito**: ``doc_src/src/*/mod/modding.rst``.

**Corretto: con una formazione, le unità annunciavano «attacca» senza attaccare, e alcune si fermavano a metà strada**

- **Problema**: dopo aver dato una formazione all'esercito, un ordine di muovere o attaccare faceva annunciare all'interfaccia «attacca XXX» più e più volte mentre le unità non combattevano né avanzavano. A volte alcune unità si fermavano semplicemente a metà strada e non raggiungevano mai la forza principale: ad esempio, nel salvataggio ``测试2``, di 28 unità da combattimento in marcia verso a1, **esattamente 3 arcieri si fermavano sempre in d2**. Senza formazione questo non accadeva mai.
- **Causa 1 (il controllo della casella di formazione usciva dai limiti)**: una casella di formazione diventa un bersaglio di sotto-riquadro dello zoom (``ZoomTarget``). ``zoom_cell_contains()`` decideva «questo punto è nello stesso sotto-riquadro?» piegando le coordinate in un indice di cella e ritagliandolo sulla griglia, **senza controllare prima che il punto sia davvero dentro la casella bersaglio**. Un'unità ancora in d2 (a quattro caselle da a1) veniva quindi piegata sulla **cella di bordo** di a1, ``contains()`` segnalava «arrivata» e l'ordine ``go`` si completava: l'unità si fermava per sempre. Una formazione a schiera schiaccia le caselle contro il bordo della casella, così tutte le unità che finivano nella stessa cella d'angolo erano colpite insieme.
- **Causa 2 (mantenere la posizione non attraversava le caselle)**: ``formation_stand_ground()`` guardava soltanto se l'unità era in modalità ``guard`` e ignorava un ordine **esplicito di attraversare la casella** impartito dal giocatore. Ordinare a un'unità corpo a corpo di attaccare un castello nella casella accanto veniva annullato dalla regola «non uscire mai da questa casella», quindi l'unità restava ferma mentre l'interfaccia annunciava «attacca castello».
- **Causa 3 (la casella era più lontana del bersaglio rispetto alla portata dell'arma)**: le unità agli estremi di una linea larga possono trovarsi a più di dieci metri dal bersaglio (un castello), più lontano della propria portata d'arma. Tenere la casella per sempre significava non entrare mai in portata: di nuovo «attacca» sullo schermo e nessun danno nella realtà.
- **Causa 4 (l'azione di controattacco divorava le altre ordini)**: un'unità che mantiene la posizione e viene colpita da un attaccante lontano costruiva un'``AttackAction`` contro un attaccante che **non poteva mai raggiungere**. Quell'azione non finisce mai e ``update()`` salta ``_execute_orders()`` mentre è in corso un'``AttackAction``, così le ordini dell'unità rimanevano digiune per sempre.
- **Correzione**: ``zoom_cell_contains()`` e ``ZoomTarget.contains()`` ora esigono che il punto interrogato **sia dentro i limiti di quella casella** e rifiutano qualsiasi punto esterno; ``formation_stand_ground()`` riceve un argomento ``target``, così un ordine esplicito di attraversare la casella solleva il veto «non uscire dalla casella»; la nuova ``_slot_can_reach_target()`` e la nuova ``_close_in_on_target()`` fanno avvicinare l'unità quando la sua casella è oltre la propria portata d'arma invece di tenerla ferma; la nuova ``_can_reach_attacker()`` impedisce a un attaccante irraggiungibile di creare un'azione senza sbocco (e pulisce ``last_attacker``), così un nuovo colpo la riattiva.
- **Ambito**: ``soundrts/worldroom.py``, ``soundrts/world_formation.py``, ``soundrts/worldunit/world_movement.py``, ``soundrts/worldunit/world_ai_decision.py``, ``soundrts/worldorders/movement.py``.

**Corretto: caricare un salvataggio riportava la camera al punto di partenza**

- **Problema**: il giocatore stava guardando una casella ( diciamo ``d1`` o ``10,5``) al salvare; caricando quel salvataggio la camera saltava indietro al punto di partenza (il centro città su a1).
- **Causa**: ``_Savable.__getstate__()`` rimuove l'intero ``interface`` dal pickle (trasporta la superficie pygame e lo stato dei thread, quindi non è serializzabile), e **la casella su cui si guarda è proprio ``interface.place``**: se ne va con esso. Al caricamento ``set_obs_pos()`` ripiegava su ``_initial_observer_place()``, che restituisce la casella della prima unità controllabile, cioè il punto di partenza.
- **Miglioramento**: il nuovo ``soundrts/clientgame/focus_persistence.py`` cattura il fuoco come **dati puri** (l'identificatore della casella, più le coordinate opzionali del sotto-riquadro dello zoom) e lo salva nel campo ``_saved_focus`` del salvataggio; al caricamento la casella viene cercata per identificatore e ``interface.place`` viene ripristinato, con la camera libera ricentrata su di essa. I salvataggi vecchi non hanno quel campo, quindi il ripristino viene semplicemente saltato senza errori.
- **Ambito**: ``soundrts/clientgame/focus_persistence.py``, ``soundrts/game.py``.

**Corretto: la casella ripristinata veniva annunciata come «sconosciuta» al caricamento**

- **Problema**: con il fuoco ripristinato, caricare un salvataggio il cui fuoco era su ``10,5`` faceva annunciare al client per prima «10 , 5 , sconosciuto».
- **Causa**: l'annuncio avveniva prima che arrivasse il primo dato di nebbia di guerra del server (evento ``voila``), quindi ``scouted_squares`` era ancora vuoto e la casella veniva riportata come inesplorata.
- **Miglioramento**: ``GameInterface`` ha guadagnato un indicatore ``_fog_synced``, attivato quando arriva il primo ``voila``; il fuoco ripristinato non viene più annunciato subito, ma accodato nell'area degli annunci in sospeso che il ciclo principale del client svuota ogni fotogramma, con il contrassegno «aspetta la nebbia». ``flush_pending_square_announce()`` parla solo quando i dati di nebbia sono arrivati; se nel frattempo il giocatore si è già spostato in un'altra casella, l'annuncio viene scartato.
- **Ambito**: ``soundrts/clientgame/game_interface_base.py``, ``soundrts/clientgame/game_navigation.py``, ``soundrts/clientgame/focus_persistence.py``.

**Corretto: l'accampamento neutrale del capitolo 2 di AoE2 DE «Joan of Arc» attaccava il giocatore**

- **Problema**: l'avamposto di Orleans h7 (milizia + torre di guardia) del capitolo 2 veniva disegnato come **neutrale** nell'interfaccia e tuttavia attaccava il giocatore appena lo vedeva; appena il giocatore lo colpiva, diventava «francese».
- **Causa 1 (gli slot della mappa erano sfalsati)**: l'accampamento di Blois era diviso su **tre** righe ``computer_only`` mentre la mappa dichiarava solo nove righe ``trigger computerN``. ``trigger computerN`` si lega per **ordine nel file** alla riga ``computer_only`` numero N, quindi la riga in più spostava di una posizione ogni slot successivo: Orleans h7 riceveva l'**alleanza nemica** (conservando peraltro la parola chiave ``neutral``, da cui il disegno come neutrale ma il comportamento da nemico), l'avamposto di Borgogna f3 riceveva l'alleanza del giocatore stesso (e quindi non attaccava mai), il monastero di Blois riceveva l'alleanza nemica, e l'avamposto inglese l6 non aveva alcun trigger e restava sull'alleanza ``ai`` predefinita.
- **Causa 2 (gli alias venivano risolti per posizione)**: anche con un nome sullo slot, il motore cercava il giocatore per **posizione** nell'elenco ``world.players``. Un computer sconfitto viene rimosso da quell'elenco, quindi l'elenco si accorcia e ogni **alias successivo** punta silenziosamente allo **slot sbagliato**: il capitolo 2 ha un trigger di sconfitta «non resta nessun nemico», così bastava abbattere il piccolo avamposto di f3 perché ``orleans_h7`` si risolvesse sull'inglese k5, e il ``transfer_units orleans_h7 player1`` dell'obiettivo 2 consegnava al giocatore **il castello e l'esercito inglesi**.
- **Causa 3 (fazione e alleanza sono cose diverse)**: ``note_combat_with`` cancella il segno ``neutral`` appena l'accampamento è stato colpito, così il giocatore vedeva «francese»: la *fazione* francese e «alleanza 1 / alleanza 2» sono indipendenti, e due fazioni francesi possono essere perfettamente nemiche.
- **Miglioramento (motore)**: la riga ``computer_only`` accetta la nuova parola chiave ``name <alias>``, così una mappa può scrivere direttamente ``trigger <alias> ...`` e l'alias sopravvive all'inserimento o alla rimozione di una riga ``computer_only``; il motore lega ogni slot al Player che ha creato **per identità dell'oggetto** (``world.computer_slot_players`` / ``world.human_slot_players``), così gli alias non dipendono più dalla posizione in un elenco che si accorcia; il caricamento della mappa ha guadagnato due **diagnostiche**: un avviso quando un ``trigger computerN`` menziona una casella appartenente a un altro slot, e un avviso quando l'alleanza di uno slot contraddice la sua stessa natura ``neutral`` (un accampamento neutrale sull'alleanza nemica, un accampamento ostile sull'alleanza del giocatore).
- **Miglioramento (mappa)**: ``mods/aoe2/single/Joan of Arc/2.txt`` unisce le due righe di Blois in una, ripristinando i nove slot; ora ogni slot porta un alias e ogni trigger lo richiama per alias.
- **Ambito**: ``soundrts/world/world_map.py``, ``soundrts/world/world_core.py``, ``soundrts/world/world_objects.py``, ``soundrts/worldplayerbase/triggers.py``, ``mods/aoe2/single/Joan of Arc/2.txt``.

**Corretto: l'obiettivo 3 del capitolo 2 di Joan of Arc, «avanzare all'Età del Castello», era impossibile**

- **Problema**: il giocatore segnalava «il mio obiettivo principale 3 — avanzare all'Età del Castello — non si può completare, perché non c'è un Centro Cittadino».
- **Causa**: il capitolo iniziava **senza un solo edificio**. Solo ``town_center`` e ``townhall`` dichiarano ``can_advance feudal_age castle_age imperial_age``, quindi senza un Centro Cittadino il menu delle epoche **non aveva alcuna voce «avanzare all'Età Feudale»**, non c'era magazzino in cui i contadini depositassero ciò che raccoglievano, e non c'era menu di costruzione per una casa, un mulino o un campo. L'unico modo di avere un Centro Cittadino era finire l'obiettivo 2 (scortare i carri da Blois a Orleans, una quindicina di caselle di cammino) — e a quel punto il giocatore doveva ancora pagare 500 di cibo per la Feudale più 800 di cibo e 200 d'oro per il Castello, su una mappa il cui unico cibo era un frutteto **finito** di 200 di cibo, senza mulino né campo (il mulino richiede un Centro Cittadino, il campo richiede un mulino). Il capitolo era **impossibile per costruzione**.
- **Miglioramento (motore)**: ``soundrts/world_build_rules.py`` ha ottenuto ``_auto_enable_farm_cultivation()``: un edificio raccolto che dichiara ``auto_cultivate`` (un campo) entra in coltivazione automatica appena esiste. Prima, il ``current_production_mode`` di un campo era ``None``, un caso che ``world_status_update.py`` non prevedeva, così una volta raccolti i 175 di cibo il campo **non veniva mai riseminato**: il giocatore doveva premere a mano «avvia coltivazione automatica» su ogni campo, e un campo dimenticato non produceva più cibo per sempre.
- **Miglioramento (mappa)**: Chinon ora inizia come una vera città francese, come gli altri capitoli di Joan: un Centro Cittadino, 4 contadini, 4 case, un mulino, 3 campi e 300 d'oro / 300 di legna / 1000 di cibo / 150 di pietra; Orleans h6 riceve un mulino e 2 campi, h7 riceve un mercato (l'Età del Castello richiede «due edifici diversi dell'Età Feudale», e il mercato completa la coppia con la torre di guardia); la mappa guadagna inoltre due frutteti (g6 / h5, 300 di cibo ciascuno).
- **Ambito**: ``soundrts/world_build_rules.py``, ``mods/aoe2/single/Joan of Arc/2.txt``.

**Corretto: l'obiettivo 4 del capitolo 2 di Joan of Arc, «distruggi un castello inglese», si completava da solo**

- **Problema**: subito dopo l'obiettivo 2, l'obiettivo 4 si completava da sé — il giocatore non aveva distrutto nessun castello inglese; il castello e l'esercito inglesi erano finiti in mano al giocatore per via dello sfalsamento degli slot descritto sopra.
- **Causa**: ``enemy_building_destroyed <casella> <tipo>`` significa «su quella casella non c'è più un edificio **nemico** di questo tipo», quindi si verifica anche quando l'edificio **cambia proprietario** (consegna / cattura): l'edificio non è più nemico, ma non è stato distrutto.
- **Miglioramento**: la condizione dell'obiettivo 4 richiede ora anche ``(killed_target k5 1 aoe_castle enemy)`` (e lo stesso per l5), così il castello deve essere stato realmente **distrutto** dalla parte del giocatore.
- **Ambito**: ``mods/aoe2/single/Joan of Arc/2.txt``.

**Verifica**

- ``soundrts/tests/test_formation_slot_and_save_focus.py`` -- test nuovi: una casella di formazione non deve scambiare le coordinate di un'altra casella per «essere dentro la casella», una formazione a schiera completa raggiunge la casella lontana, il fuoco sopravvive a un ciclo di salvataggio, nessuna casella viene annunciata mentre la nebbia è sconosciuta e l'annuncio in sospeso viene scartato se il giocatore si è mosso.
- ``soundrts/tests/test_joan_ch2_computer_slots.py`` e ``soundrts/tests/test_joan_ch2_computer_slots_runtime.py`` -- test nuovi: si controllano una per una la casella / alleanza / segno di neutro dei nove slot del capitolo 2, gli alias si risolvono correttamente a runtime, l'accampamento neutro di h7 non considera nemico il giocatore mentre l'avamposto ostile di f3 sì, e le due diagnostiche del motore suonano davvero.
- ``soundrts/tests/test_joan_ch2_objective3_reachable.py`` -- test nuovo: costruisce il mondo reale del capitolo 2 e afferma passo dopo passo che il giocatore parte con un Centro Cittadino, con margine di popolazione, con un mulino e dei campi, che i campi si riseminano da soli quando esauriscono, che dopo la consegna di Orleans il giocatore possiede due edifici diversi dell'Età Feudale e che entrambi i passaggi di età sono pagabili.
- ``soundrts/tests/test_joan_ch2_objective4_requires_destruction.py`` e ``soundrts/tests/test_joan_ch2_full_flow.py`` -- test nuovi / ampliati: l'obiettivo 4 **non** deve completarsi quando il castello ha solo cambiato proprietario, e deve completarsi quando viene davvero distrutto.

1.5.2.3
-------

**Aggiunto: contenuti dello scenario che dipendono dalla difficoltà**

- **Aggiunto**: il motore può ora ramificare il *contenuto* di uno scenario in base alla difficoltà scelta dal giocatore, esattamente come nell'originale di Age of Empires II Definitive Edition. La nuova condizione di trigger è ``(difficulty <livello>)``: ``(difficulty standard)`` è vera solo al livello standard, ``(difficulty >= hard)`` è vera dal livello difficile in su (e quindi anche all'estremo) e ``(difficulty != easy)`` è vera su tutti tranne il facile. Un trigger accetta esattamente **una** condizione, quindi i test composti usano i combinatori booleani ``(and ...)`` e ``(or ...)`` -- per esempio ``(and (difficulty >= hard) (timer 30))`` significa «dal livello difficile in su **e** dopo 30 scatti di tempo».
- **Aggiunto**: il **livello semantico** ``story``. ``(difficulty story)`` è vera su **facile e standard** -- i due livelli che ricevono il «regalo del livello standard» del DE. Il livello facile equivale allo Story mode del DE ed è ancora più generoso dello standard, quindi entrambi i livelli ricevono il regalo. ``story`` non ha un ordine, perciò ``(difficulty >= story)`` è sempre falsa; solo l'uguaglianza e la disuguaglianza funzionano. Il confronto esatto ``(difficulty standard)`` mantiene il suo significato di prima: corrisponde soltanto al livello standard.
- **I cinque livelli**: le chiavi di difficoltà della campagna single-player sono ``easy``, ``standard``, ``moderate``, ``hard`` ed ``extreme``, in quest'ordine (``easy < standard < moderate < hard < extreme``). È questo che scrive uno script di mappa, per esempio ``(difficulty standard)``, ``(difficulty moderate)``, ``(difficulty >= hard)`` o ``(difficulty extreme)``.
- **Aggiunto**: l'azione di trigger ``(remove_unit <casella> <tipo> [quantità])``. Elimina le unità o gli edifici di quel tipo presenti in quella casella, con la stessa corrispondenza tramite ``is_a`` del resto del motore (così ``man_at_arms`` viene eliminato da ``militia``), e li elimina davvero: l'oggetto esce dalla lista del suo proprietario e restituisce la popolazione, il che sblocca anche i cammini in modo deterministico. Finora il motore poteva togliere solo *oggetti* dal terreno (``remove_ground_item``), quindi «in Standard non ci sono Torri di Guardia nella città borgognona» non era esprimibile.
- **Ambito**: ``soundrts/worldplayerbase/triggers.py``, ``soundrts/coop_difficulty.py``.

**Migliorato: la difficoltà della campagna single-player torna a cinque livelli**

- **Modificato**: la campagna single-player offre di nuovo **cinque** livelli di difficoltà -- facile, standard, medio, difficile ed estremo -- e l'estremo viene mantenuto. Le campagne del DE hanno solo tre difficoltà, ma questo non deve costare al giocatore questi due livelli in più.
- **Modificato**: il «regalo del livello standard» del DE è ora espresso con il nuovo livello semantico ``story``, che copre **facile + standard**, così il regalo non si perde in silenzio ora che facile è di nuovo selezionabile.
- **Ambito**: ``soundrts/coop_difficulty.py``, ``soundrts/campaign.py``.

**Aggiunto: le differenze di difficoltà delle campagne AoE2, capitolo per capitolo**

Tutte e tre le campagne AoE2 -- **19 capitoli** in totale -- seguono ora i «Differences between difficulty levels» documentati nell'originale di Age of Empires II Definitive Edition. Le differenze sono implementate con le nuove condizioni di trigger e la nuova azione ``remove_unit``; quando un effetto del DE non ha un corrispondente diretto in un capitolo locale, la corrispondenza è documentata nel file di mappa stesso.

- **El Cid** (``mods/aoe2/single/El Cid/``), 6 capitoli: capitolo 1 *Brother against Brother* (il giocatore inizia con Buchi da Sparo al livello story), capitolo 2 *The Enemy of my Enemy* (nessuna differenza), capitolo 3 *The Exile of the Cid* (al giocatore viene dato un Trebuchet per l'accampamento GATA al livello story), capitolo 4 *Black Guards* (la base del re Alfonso ha un Castello e il giocatore inizia con Buchi da Sparo al livello story), capitolo 5 *King of Valencia* (nessuna differenza), capitolo 6 *Reconquista* (la flotta iniziale cambia da livello a livello: 3 galere da guerra, 3 navi da fuoco veloce, 2 arieti d'assedio e 4 picchieri al livello story; 3 galere da guerra, 3 navi da fuoco, 2 arieti con testata e 4 picchieri a medio; 2 galere da guerra, 2 navi da fuoco e 2 arieti d'assedio a difficile ed estremo).
- **Joan of Arc** (``mods/aoe2/single/Joan of Arc/``), 6 capitoli: capitolo 1 *An Unlikely Messiah* (nessuna Torre di Guardia negli avamposti inglesi al livello story), capitolo 2 *The Maid of Orleans* (Buchi da Sparo dal livello difficile in su), capitolo 3 *The Cleansing of the Loire* (nessuno Scorpione al livello story, un Ariete con testata a medio, un Ariete con testata più un Ariete d'assedio a difficile ed estremo), capitolo 4 *The Rising* (nessuna differenza), capitolo 5 *The Siege of Paris* (nessun Onagro né Trebuchet nella fortezza centrale e nessun Onagro nell'imboscata al livello story; un Castello, una Torre da Bombardata e due Monaci a difficile ed estremo), capitolo 6 *A Perfect Martyr* (il giocatore riceve 2 trebuchet e 6 cannoni da bombardata, dimezzati a 1 trebuchet e 3 cannoni a difficile ed estremo; l'anello d'assedio inglese riceve 3 cannoni da bombardata e una Torre di Guardia a difficile ed estremo; gli inglesi costruiscono un secondo Centro Cittadino dopo 15 minuti a difficile ed estremo, scritto come ``(and (difficulty >= hard) (timer 30))``).
- **William Wallace** (``mods/aoe2/single/William Wallace/``), 7 capitoli: capitolo 4 *Research and Technology* (al di sopra del livello standard la milizia inglese che attacca viene sostituita da Uomini con Armi); gli altri sei capitoli non hanno differenze documentate e restano invariati.
- **Ambito**: ``mods/aoe2/single/El Cid/``, ``mods/aoe2/single/Joan of Arc/``, ``mods/aoe2/single/William Wallace/``.

**Corretto: una tecnologia concessa da un trigger raggiunge davvero le unità del giocatore**

- **Corretto**: ``(add_units <tecnologia>)`` si limitava ad aggiungere il nome della tecnologia a ``player.upgrades``; gli edifici e le unità che il giocatore possedeva già conservavano le statistiche immutate. Ora la tecnologia viene realmente applicata alle unità esistenti -- i Buchi da Sparo tolgono davvero la gittata minima delle torri di guardia e dei castelli ereditati dal giocatore, invece di restare soltanto «registrati».
- **Ambito**: ``soundrts/worldplayerbase/triggers.py``.

**Corretto: gli script delle campagne AoE2 avevano guasti silenziosi e testi obsoleti**

Le campagne Joan of Arc e William Wallace sono state verificate capitolo per capitolo rispetto all'originale di Age of Empires II Definitive Edition. Sono stati trovati diversi difetti che facevano sì che i capitoli si comportassero in modo diverso dall'originale — o che non si comportassero affatto — e ora sono tutti corretti.

- **Corretto**: nel capitolo 7 di *William Wallace* (quello del castello) si sparava un ``(victory)`` appena il giocatore finiva di costruire un castello, il che chiudeva il capitolo molto prima che si potesse raggiungere il secondo obiettivo. Ora la vittoria arriva dal gestore degli obiettivi, come in tutti gli altri capitoli.
- **Corretto**: nel capitolo 4 di *Joan of Arc* la condizione di sconfitta usava ``(campaign_defeat)``, che **non** è un'azione che il motore conosce. Il trigger sembrava funzionare ma non faceva nulla, così il capitolo non poteva essere perso. Ora è ``(defeat)``, e perdere il delfino chiude davvero il capitolo.
- **Corretto**: nel capitolo 2 di *Joan of Arc* il termine per i carri commerciali era scritto ``(timer 600)``, ma quel timer viene moltiplicato per il ``timer_coefficient 40`` della mappa — il termine reale erano 24 000 secondi di gioco (400 minuti), cioè codice morto. Ora è ``(timer 15)``, che sono esattamente i 600 secondi previsti.
- **Corretto**: il capitolo 1 di *Joan of Arc* aveva un unico obiettivo per qualcosa che l'originale divide in due compiti distinti: raggiungere la guarnigione di Robert a Vaucouleurs e poi consegnare la sacra lettera al delfino a Chinon. Ora il capitolo registra entrambi, come obiettivo 1 (id di testo ``8820``) e obiettivo 2 (id di testo ``8821``).
- **Corretto**: il testo di introduzione del capitolo 2 di *Joan of Arc* descriveva ancora il progetto *vecchio* del capitolo (milizia e torri di guardia) invece di ciò che il capitolo è adesso: marciare a Blois per prendere l'esercito e i sei carri di rifornimento, far attraversare il ponte sulla Loira fino a Orleans e portare la propria città all'Età della Castello. Il testo (id ``8811``) è stato riscritto in **tutte le 13 lingue** della campagna. Anche il limite di popolazione del capitolo è stato fissato al limite dell'Età della Castello, 125, con ``global_population_limit 125``.
- **Corretto**: il secondo obiettivo del capitolo 4 di *Joan of Arc* usava il testo dell'obiettivo «distruggi l'imboscata» di un altro capitolo, e la scena cinematica riprodotta alla consegna della reliquia era quella del castello di *Orleans*. Ora entrambe hanno voci dedicate: l'obiettivo 2 usa l'id ``8904`` («scorta il delfino fino alla cattedrale di Reims») e la scena cinematica usa l'id ``8905`` («la consacrazione dell'altare di Reims»), scritti in **tutte le 13 lingue**.
- **Corretto**: nei capitoli 1, 4, 5, 6 e 7 di *William Wallace* gli inglesi erano computer solo-trigger: avevano una forza iniziale ma **nessuna IA**, così restavano fermi e non attaccavano mai. Ora ricevono una IA vera (``(ai intermediate)``) e — nei capitoli in cui servono — un centro urbano, case, una fattoria, una caserma, un campo di tiro e risorse iniziali, così gli inglesi possono davvero costruire e assaltare.
- **Corretto**: il capitolo 6 di *William Wallace* non aveva economia commerciale: il giocatore non aveva mercato, né mulino, né carro commerciale, e il pagamento dell'alleato scozzese per le reliquie non era mai stato messo in copione. Il capitolo ora fornisce mercato, mulino e carro commerciale, e l'alleato paga un tributo al giocatore alla consegna di ogni reliquia.
- **Ambito**: ``mods/aoe2/single/Joan of Arc/``, ``mods/aoe2/single/William Wallace/``.

**Aggiunto: le parole chiave sconosciute dei trigger ora avvisano invece di fallire in silenzio**

- **Aggiunto**: un'azione di trigger la cui parola chiave il motore non conosce veniva scartata senza una parola. Un errore di battitura come ``(campaign_defeat)`` sembrava quindi funzionare mentre non faceva nulla. Ora il motore registra un avviso che nomina la parola chiave sconosciuta. L'avviso viene emesso una volta per parola chiave e per proprietario del trigger, così un trigger che si attiva ogni secondo non inonda il registro.
- **Ambito**: ``soundrts/worldplayerbase/triggers.py``.

**Aggiunto: camera, evidenziazioni, nebbia rivelata e tributo scriptabili**

Quattro nuove azioni di trigger danno allo script di una campata il controllo su ciò che il giocatore *vede* e sul flusso di risorse tra alleati. Sono primitive del motore e funzionano in qualunque mod, non solo nelle campagne di AoE2.

- **Aggiunto**: ``(camera <quadrato>)`` sposta la vista del giocatore su un quadrato e lo seleziona. È un effetto **solo lato client** — il server invia solo l'identificativo del quadrato — quindi non può mai desincronizzare la partita.
- **Aggiunto**: ``(flash <quadrato> [r,g,b])`` disegna un anello temporaneo in espansione su un quadrato, per richiamare l'attenzione del giocatore su un luogo. Il colore è opzionale e per omissione è un giallo caldo ``255,220,90``.
- **Aggiunto**: ``(reveal_map)`` solleva la nebbia di guerra su tutta la mappa, e ``(reveal_area <quadrato> [raggio])`` la solleva su un intorno di *raggio* quadrati (per omissione 1, cioè il quadrato stesso; ometti il quadrato per rivelare tutto). Il terreno rivelato diventa terreno *esplorato*, esattamente come la modalità trappola «mostra tutta la mappa»; non cambia le condizioni di vittoria o sconfitta.
- **Aggiunto**: ``(tribute <risorsa> <quantità> <destinatario>)`` sposta risorse dal proprietario del trigger verso il *destinatario*. La risorsa è indicata con il suo nome interno del motore (``resource1`` … ``resourceN``) oppure con uno dei nomi che il mod dichiara in ``parameters resource_names`` (``gold``, ``wood``, ``food``, ``stone`` in AoE2). Due forme in più rendono esplicita la direzione quando il proprietario del trigger *non* è chi paga: ``(tribute from <pagatore> <risorsa> <quantità> <destinatario>)`` e ``(tribute to <pagatore> <risorsa> <quantità> <destinatario>)``. Nulla viene trasferito se il pagatore non ne ha abbastanza: la quantità viene limitata a quella effettivamente presente.
- **Ambito**: ``soundrts/worldplayerbase/triggers.py``, ``soundrts/clientgame/game_resources.py``, ``soundrts/clientgame/game_visual_fx.py``, ``soundrts/clientgamegridview.py``.

**Documentazione**

- La documentazione sulla creazione delle mappe ora descrive la condizione ``(difficulty ...)`` e l'azione ``(remove_unit ...)``, in tutte e cinque le lingue documentate: ``doc_src/src/zh/mod/mapmaking.rst``, ``doc_src/src/en/mod/mapmaking.rst``, ``doc_src/src/es/mod/mapmaking.rst``, ``doc_src/src/it/mod/mapmaking.rst``, ``doc_src/src/pt-BR/mod/mapmaking.rst``.
- La documentazione sulla creazione delle mappe ora descrive anche le nuove azioni ``(camera ...)``, ``(flash ...)``, ``(reveal_map ...)``, ``(reveal_area ...)`` e ``(tribute ...)``, e l'avviso che il motore ora registra per una parola chiave di trigger sconosciuta, in quelle stesse cinque lingue.

**Verifica**

- ``soundrts/tests/test_campaign_difficulty_tiers.py`` -- il nuovo test carica tutti i **19 capitoli** su tutti e cinque i livelli di difficoltà e verifica capitolo per capitolo che il livello story riceva davvero il regalo del livello standard, che i livelli più difficili ricevano davvero i nemici aggiuntivi e che i capitoli che il DE elenca come «senza differenza» non si ramifichino affatto.
- ``soundrts/tests/test_difficulty_trigger.py`` -- aggiornato per i cinque livelli e per il livello semantico ``story``, più nuovi test per l'azione ``(remove_unit ...)`` (corrispondenza dei tipi lungo la catena ``is_a``, l'argomento quantità, il nome della casella e l'ordine di eliminazione deterministico).
- ``soundrts/tests/test_changelog_1523.py`` -- il test di audit: verifica che le note di rilascio di tutte e cinque le lingue nominino ogni argomento di questa versione e che il motore si comporti davvero come descritto.
- ``soundrts/tests/test_campaign_script_primitives_and_fixes.py`` -- il nuovo test per questo lotto di correzioni: esercita le azioni ``(camera ...)``, ``(flash ...)``, ``(reveal_map ...)``, ``(reveal_area ...)`` e ``(tribute ...)`` (comprese la forma ``from`` e il troncamento a zero), asserisce che una parola chiave di trigger sconosciuta avvisa e avvisa solo una volta, controlla uno a uno gli otto difetti di mappa corretti, verifica che il tributo di Wallace arrivi davvero nella tasca del giocatore, controlla i nuovi identificativi di testo di Joan in **tutte le 13 lingue** e costruisce i 6 capitoli di Joan e i 7 di Wallace.

1.5.2.2
-------

**Aggiunto: la campagna narrativa di AoE2 DE «El Cid»**

- **Contenuto**: una sesta campagna di AoE2, presa dalla campagna «El Cid» di *Age of Empires II: The Conquerors* (Edizione Definitiva). Ha sei capitoli, ognuno scritto a partire dai fatti reali degli scenari della Wiki della Serie Age of Empires: capitolo 1, *Brother against Brother* (1072 — il torneo in cui il Cid, a piedi, vince il suo duello, e poi riparte montato su Babieca); capitolo 2, *The Enemy of my Enemy* (1081 — Toledo si è ribellata e il Cid deve comprarsi l'aiuto dell'imam con quattro reliquie sante); capitolo 3, *The Exile of the Cid* (1082–1084 — il Cid è in esilio ed entra da solo nella città di Tahar); capitolo 4, *Black Guards* (1086–1089 — scortare il re Alfonso a casa distruggendo i sei moli della Guardia Nera); capitolo 5, *King of Valencia* (1087–1094 — Denia non si può tenere, così il Cid fugge a sud attraversando l'Ebro verso Valencia); capitolo 6, *Reconquista* (1094 — Ximena Díaz tiene Valencia mentre il prodigio deve essere finito prima che finisca l'assedio).
- **Cambio di civiltà**: questa campagna cambia civiltà fra un capitolo e l'altro — spagnoli ai capitoli 1, 2, 5 e 6, saraceni ai capitoli 3 e 4. Per questo i file di mappa ammettono una nuova parola chiave ``player_faction <civiltà>``: il ``default_faction`` di ``campaign.txt`` vale per tutta la campagna, ma il ``player_faction`` della singola mappa ha la precedenza per quel capitolo. Il motore aveva solo il valore predefinito valido per l'intera campagna e non poteva esprimere «cambiare civiltà a metà strada».
- **Operatori di confronto nei trigger**: il parser delle mappe segnalava ``>=`` dentro ``(var x >= 3)`` come se fosse un tipo di unità sconosciuto. Ora gli operatori di confronto (``==`` ``!=`` ``<=`` ``>=`` ``<`` ``>``) vengono riconosciuti come operatori e non vengono più riportati male.
- **File di accompagnamento**: un ``rules.txt`` proprio della campagna (il Cid, il Cid Campeador montato, il corpo del Cid, il castello di Valencia e le altre unità ``npc_*``), ``campaign.txt``, ``ui/style.txt`` (nomi di luoghi e persone) e ``ui*/tts.txt`` in **13 lingue** (inglese, tedesco, spagnolo, francese, italiano, portoghese brasiliano, polacco, ceco, slovacco, russo, ucraino, bielorusso, vietnamita e cinese).
- **Ambito**: ``mods/aoe2/single/El Cid/``, ``soundrts/game.py``, ``soundrts/world/world_map.py``, ``soundrts/tests/test_el_cid_campaign.py``.
- **Verifica**: il nuovo ``soundrts/tests/test_el_cid_campaign.py`` — capitolo per capitolo verifica che le mappe vengano analizzate, che la dimensione della griglia sia corretta, che nessun percorso faccia il giro completo, che la contabilità degli obiettivi (principali / secondari) sia coerente, che la civiltà del capitolo corrisponda all'originale DE, che ogni unità ``npc_*`` abbia un nome in ``ui/style.txt`` (senza, non si può né selezionare né puntare), che ogni identificatore di testo citato esista nel file inglese e in tutte le 12 cartelle localizzate, e che gli identificatori del Cid non confliggano con quelli delle altre due campagne di AoE2.

**Corretto: le tecnologie esclusive di una civiltà trapelavano sulle unità delle altre**

- **Problema**: il trebuchet britannico offriva «Prima Crociata», una tecnologia unica siciliana. ``first_crusade`` la studia il donjon siciliano, ma il donjon non è una variante della tabella delle razze di nessuna civiltà (i siciliani lo costruiscono tramite il ``can_build`` di ``sicilian_villager``), quindi ``is_tech_researchable_by_player()`` saltava il controllo della razza e andava direttamente a guardare ``donjon.can_research``. Così autorizzava la tecnologia a tutte e 42 le civiltà.
- **Correzione**: la logica di ripiego verifica ora anche che la civiltà possa **raggiungere** quel produttore: o la tabella delle razze mappa il produttore per quella civiltà, o una delle unità della civiltà lo elenca in ``can_build``. Una civiltà che non può costruire un edificio non può mai studiare ciò che quell'edificio studia.
- **Misurato**: contro una verità di riferimento indipendente ricavata dai dati del mod (tabella delle razze + ``can_build`` + ``can_research``) per tutte e 42 le civiltà x 249 tecnologie: 207 discordanze corrette, 0 nuove. Al livello del pannello degli attributi il filtro elimina ora 11460 voci trapelate e mostra 0 tecnologie che la civiltà non può studiare.
- **Ambito**: ``soundrts/attributes/utils.py``, ``soundrts/definitions.py``, ``soundrts/tests/test_can_use_tech_civ_filter.py``.

**Corretto: il prologo 0.txt non compariva nel menu delle campagne e la prima missione non si poteva sbloccare**

- **Problema**: il menu delle campagne in singolo giocatore aveva tre difetti sovrapposti. Primo, il ciclo del menu usava ``continue`` per saltare tutti i ``CutSceneChapter``, così il prologo 0.txt **non compariva affatto** nel menu e il giocatore non aveva modo di riprodurlo. Secondo, il ramo «giocabile adesso» era codice morto: il menu usava ``ch_idx <= bookmark`` per «completato» e ``ch_idx == bookmark`` per «giocabile adesso», e ``chapters[0]`` era proprio il prologo saltato — quindi «giocabile adesso» non corrispondeva mai a un capitolo di missione e la prima missione restava «bloccata» per sempre. Terzo, ``unlock_next()`` memorizzava l'indice del capitolo appena completato, così il capitolo appena finito compariva come «giocabile adesso» e il vero successivo finiva oltre il segnalibro come «bloccato», e la campagna non poteva avanzare.
- **Correzione**: il segnalibro significa ora una cosa sola ovunque: «l'indice del prossimo capitolo giocabile dentro ``chapters``», come già nel percorso delle campagne cooperative (``unlock_next_coop`` / ``_available_coop_chapters``): indice < segnalibro -> completato, indice == segnalibro -> giocabile adesso, indice > segnalibro -> bloccato. ``unlock_next()`` avanza al prossimo capitolo giocabile e salta i capitoli di cinempresa (un cinempresa non occupa uno slot giocabile). Il prologo 0.txt ora compare ed è selezionabile (i cinemprese non contano nel segnalibro; sono solo un punto d'ingresso).
- **Corretto per inciso**: cinque fughe di handle di file nella lettura/scrittura di ``campaigns.ini`` — gli oggetti restituiti da ``open()`` non venivano chiusi né da ``configparser`` né da noi, il che esaurisce presto gli handle su Windows e faceva salire pytest da ``ResourceWarning`` a errore. L'uso di ``with`` coincide inoltre con lo stile ``encoding="utf-8"`` già usato in ``campaign_hero.py``.
- **Verifica**: il nuovo ``soundrts/tests/test_campaign_chapter_unlock.py`` — costruisce il vero menu delle campagne e lo verifica capitolo per capitolo. Su una partita nuova si può scegliere 8800 (il prologo) e 1–6 sono tutti «bloccati»; dopo aver giocato 0.txt, 8800 è «completato», il capitolo 1 è selezionabile e «continua» punta al capitolo 1; dopo aver finito il capitolo 1, il capitolo 1 è «completato», il capitolo 2 è selezionabile e «continua» avanza al capitolo 2. Sono state verificate tutte e sei le campagne (Joan of Arc, William Wallace, Raynor, nathan tech, crazyMod, sc_campaign) capitolo per capitolo, compresi i cinemprese a metà campagna (nathan cap. 13) e i capitoli a mappa casuale (Raynor cap. 29).
- **Ambito**: ``soundrts/campaign.py``, ``soundrts/tests/test_campaign_chapter_unlock.py``.

**Corretto: la schermata degli attributi annunciava «bonus di danno» per i bonus di precisione**

- **Problema**: l'etichetta di una riga ``*_vs`` nella schermata degli attributi veniva indovinata dal nome dell'attributo — «contiene ``mdg`` o ``rdg``?». ``rdg_hit_rate`` (precisione a distanza) contiene ``rdg`` naturalmente, quindi la sua etichetta era ``RDG_VS`` (``4406`` "bonus di danno a distanza"): una **precisione** veniva annunciata come **bonus di danno**. Nella schermata degli attributi del trebuchet (``rdg_hit_rate_vs building 65``) il giocatore sentiva «bonus di danno a distanza contro edificio 65», mentre la formulazione corretta è «bonus di precisione a distanza contro edificio 65».
- **Portata reale**: l'indovinanza etichettava male **tutti** gli attributi ``rdg_`` / ``mdg_`` il cui significato non è il danno — precisione, schivata, intervallo d'attacco, portata, critici, perforazione dell'armatura, danno d'imbestita. Trenta etichette venivano annunciate tutte come «bonus di danno corpo a corpo / a distanza».
- **Correzione**: l'etichetta non viene più indovinata. ``STAT_TTS_NAMES`` in ``soundrts/attributes/utils.py`` conteneva già la mappa autoritativa di ogni attributo ``*_vs`` (``mdg_hit_rate_vs`` → ``MDG_COVER_VS``, ``rdg_hit_rate_vs`` → ``RDG_COVER_VS``, …), e ``VsHandler._vs_msg_for_attr()`` ora consulta prima quella tabella, e solo ripiega sulla vecchia indovinanza per gli attributi che la tabella non conosce.
- **Ambito**: ``soundrts/attributes/vs_handler.py``.
- **Verifica**: il nuovo ``soundrts/tests/test_vs_handler_hit_rate_labels.py`` — verifica che le etichette ``*_vs`` di precisione e schivata **non** siano quelle del danno, che le etichette del danno restino invariate, che le varianti con ``_bonus`` conservino la parola «bonus», e costruisce il testo parlato in cinese con il ``res/ui-zh/tts.txt`` reale per confermare che dice «precisione a distanza» e non «danno a distanza».

**Miglioramento: la suite di test non dipende più dall'ordine di importazione**

- **Problema**: ``soundrts/lib/resource.py`` costruisce il singleton globale ``res`` al momento dell'**importazione**, e quella costruzione chiama ``load_rules_and_ai()`` → ``rules.load(<regole base>)``. L'oggetto ``rules`` è un singleton di processo, quindi importare il modulo **sostituisce** le regole che un altro modulo di test aveva caricato. Quando quell'importazione era pigra — dentro una fixture — poteva arrivare dopo che una fixture di ambito di modulo aveva già installato le regole del mod AoE2, e le tabelle AoE2 venivano sostituite in silenzio da quelle di base: la classe ``scorpion`` spariva dalle regole e ``rules.get("scorpion", "can_use_tech")`` non restituiva nulla.
- **Miglioramento**: lo stack delle risorse viene ora importato **al momento dell'importazione di conftest**, il che rende il caricamento delle regole base un evento unico che avviene durante la raccolta, prima che qualsiasi fixture possa installare regole di mod. La suite è ora indipendente dall'ordine rispetto a questa importazione.
- **Ambito**: ``soundrts/tests/conftest.py``.

1.5.2.1
-------

**Modifica: il codice di rete con rollback a snapshot è sparito; la partita torna al lockstep deterministico**

- **Problema**: il rollback è un'architettura pensata per i giochi di lotta (e più tardi per qualche gioco di strategia in tempo reale), e la misura fatta in questo progetto ha mostrato che costava più del problema che risolveva. Misurato con un server vero, client veri e socket veri: lo snapshot costa **48,4 ms per fotogramma** sulla mappa grande ``cw1`` -- il 16% del budget di fotogramma di 300 ms occupato in permanenza --, mentre su ``jl1`` costa solo 1,95 ms per fotogramma; tenere uno storico di 64 fotogrammi costa 27 MB su ``jl1`` e **260 MB** su ``cw1``. E il problema che doveva risolvere ("una pausa lunga si può comunque far tornare indietro") **non si può raggiungere** su ``cw1``: uno snapshot occupa circa 4,1 MB, quindi una finestra di 256 fotogrammi significa circa 1 GB di memoria, e risimulare una pausa di 58 secondi (193 fotogrammi) si estrapola a **10,9 secondi di blocco**. La profondità del rollback non è un parametro libero: la dimensione della mappa la blocca sia sulla memoria sia sulla CPU.
- **Decisione**: tornare al **lockstep deterministico**: il server aspetta che tutti i giocatori consegnino gli ordini del turno e poi li trasmette a tutti. È così che hanno sempre giocato i giochi classici di strategia in tempo reale (Age of Empires 1/2/4, StarCraft 1/2; vedi le note della 1.5.1.9). Il prezzo dell'"aspettare il giocatore più lento" non è così alto come sembra: il server scala ``fpct`` con il ping, quindi un ping di 200 ms corrisponde a un turno di 2 fotogrammi (600 ms) e 300 ms o più a 3 fotogrammi (900 ms). Con latenze basse il lockstep si nasconde abbastanza bene.
- **Modifica**: sparisce l'intero pacchetto ``soundrts/net/`` (``rollback.py``, ``snapshot.py``, ``session.py``, ``input_stream.py``, ``headless.py``), insieme alla negoziazione del protocollo e ai numeri di revisione (``negotiate_protocol``), al comando ``input``, al ciclo di previsione del client e rollback a snapshot, e all'opzione ``use_rollback_netcode``. I dati multiplayer tornano alla barriera di ``Orders`` più la trasmissione di ``all_orders``. **Non ci sono snapshot, né finestra di storico, né risimulazioni, quindi lo stato "il mondo si è biforcato e non si può tornare indietro" non esiste più**: sotto lockstep un client in ritardo rallenta soltanto tutti quanti, non biforca mai il mondo.
- **Si conserva**: tutte e tre le correzioni al formato della replay (una riga per ordine, timestamp monotoni e un lettore che ordina i record per tempo e li tiene in un buffer) **si conservano**: sono indipendenti dal protocollo e una replay con lockstep ne trae vantaggio allo stesso modo. ``replay_read_line()`` distingue una riga vuota dalla fine del file, e un ordine su più righe non uccide più la replay a metà. Le note della 1.5.1.9 e della 1.5.2.0 restano il registro storico di ciò che ogni versione ha pubblicato.
- **Ambito**: ``soundrts/net/`` (l'intero pacchetto), ``soundrts/version.py``, ``soundrts/serverroom.py``, ``soundrts/serverclient.py``, ``soundrts/clientserver.py``, ``soundrts/clientservermenu.py``, ``soundrts/game.py``, ``soundrts/worldclient.py``, ``soundrts/clientgame/game_interface_base.py``, ``soundrts/clientgame/game_input_handler.py``, ``soundrts/config.py``.
- **Verifica end-to-end**: il nuovo ``soundrts/tests/test_net_lockstep_end_to_end.py`` gestisce il **server reale** e i **client reali** su **socket loopback reali**: i due client si identificano con la riga ``<version> <login>`` e basta, l'host crea la stanza, l'ospite si registra, l'host avvia la partita, entrambi i lati ricostruiscono il loro mondo dai byte inviati dal server e poi rispondono turno di comunicazione dopo turno di comunicazione, ricevono ``all_orders`` e fanno avanzare la simulazione. Alla fine verifica che i due mondi abbiano lo **stesso digest** (il digest copre le risorse di ogni giocatore e l'id e la posizione di ogni unità), cioè che le due simulazioni concordano davvero. È l'unico test che può dimostrare che questo intervento non ha rotto il formato della linea.

**Aggiunto: un test di regressione del protocollo per il lockstep**

- **Modifica**: ``soundrts/tests/test_net_protocol.py`` ora copre il percorso del lockstep puro: la riga di login viene ancora interpretata come ``<version> <login>``, e la barriera di ``Orders`` aspetta ancora gli ordini di **tutti** i giocatori prima di far passare il turno.
- **Ambito**: ``soundrts/tests/test_net_protocol.py``.

**Corretto: la schermata degli attributi annunciava «bonus di danno» per i bonus di precisione**

- **Problema**: l'etichetta di una riga ``*_vs`` nella schermata degli attributi veniva indovinata dal nome dell'attributo — «contiene ``mdg`` o ``rdg``?». ``rdg_hit_rate`` (precisione a distanza) contiene ``rdg`` naturalmente, quindi la sua etichetta era ``RDG_VS`` (``4406`` "bonus di danno a distanza"): una **precisione** veniva annunciata come **bonus di danno**. Nella schermata degli attributi del trebuchet (``rdg_hit_rate_vs building 65``) il giocatore sentiva «bonus di danno a distanza contro edificio 65», mentre la formulazione corretta è «bonus di precisione a distanza contro edificio 65».
- **Portata reale**: l'indovinanza etichettava male **tutti** gli attributi ``rdg_`` / ``mdg_`` il cui significato non è il danno — precisione, schivata, intervallo d'attacco, portata, critici, perforazione dell'armatura, danno d'imbestita. Trenta etichette venivano annunciate tutte come «bonus di danno corpo a corpo / a distanza».
- **Correzione**: l'etichetta non viene più indovinata. ``STAT_TTS_NAMES`` in ``soundrts/attributes/utils.py`` conteneva già la mappa autoritativa di ogni attributo ``*_vs`` (``mdg_hit_rate_vs`` → ``MDG_COVER_VS``, ``rdg_hit_rate_vs`` → ``RDG_COVER_VS``, …), e ``VsHandler._vs_msg_for_attr()`` ora consulta prima quella tabella, e solo ripiega sulla vecchia indovinanza per gli attributi che la tabella non conosce.
- **Ambito**: ``soundrts/attributes/vs_handler.py``.
- **Verifica**: nuovo ``soundrts/tests/test_vs_handler_hit_rate_labels.py`` — verifica che le etichette ``*_vs`` di precisione e schivata **non** siano quelle del danno, che le etichette del danno restino invariate, che le varianti con ``_bonus`` conservino la parola «bonus», e costruisce il testo parlato in cinese con il ``res/ui-zh/tts.txt`` reale per confermare che dice «precisione a distanza» e non «danno a distanza».

1.5.2.0
-------

**Corretto: la partita si bloccava per sempre quando un rollback tornava al primo fotogramma**

- **Problema**: il codice di rete con rollback cattura una snapshot del mondo a ogni fotogramma e la ripristina quando il server contraddice una previsione. La snapshot del fotogramma 0 veniva presa *prima* che la simulazione fosse mai partita, quindi alcuni contatori non esistevano ancora -- vengono creati su richiesta da ``World.update()``. La snapshot li catturava come ``None``, perché il ripiego che usava (leggere l'attributo di classe) restituisce ``None`` per un attributo che non esiste né sull'istanza né sulla classe.
- **Il crash**: al ripristino, quel ``None`` veniva scritto nel dizionario dell'istanza del mondo, che *ombreggia* l'attributo di classe e annulla l'inizializzazione su richiesta. Il passo di simulazione successivo calcolava allora ``self.time - None`` e lanciava ``TypeError: unsupported operand type(s) for -: 'int' and 'NoneType'``. Il thread del mondo cattura l'eccezione e si limita a registrarla, quindi il mondo smetteva di avanzare mentre il client continuava a girare: **una partita congelata, senza alcun errore mostrato al giocatore**. I contatori coinvolti erano ``_last_full_terrain_update`` (la passata periodica del terreno) e ``_last_perception_cleanup`` (la pulizia periodica della percezione).
- **Miglioramento**: un attributo che manca non viene più catturato, così dopo il ripristino l'inizializzazione su richiesta viene semplicemente rieseguita, come in un mondo nuovo. Anche il lato del ripristino filtra i valori ``None``, quindi una snapshot scritta da una versione precedente non può più avvelenare il mondo. In più, i contatori a inizializzazione su richiesta hanno ora dei valori predefiniti a livello di classe (``_last_full_terrain_update = 0``, ``_last_perception_cleanup = 0``, ``previous_previous_state``), così la snapshot e la simulazione concordano sul loro valore.
- **Ambito**: ``soundrts/net/snapshot.py``, ``soundrts/world/world_core.py``.

**Corretto: il client si separava dagli altri giocatori senza avvisare nessuno**

- **Problema**: il codice di rete con rollback può riavvolgere solo fino a dove arriva la sua finestra di cronologia (64 fotogrammi, cioè 19,2 s di tempo virtuale). Un client che si ritarda di più -- per esempio perché è rimasto in pausa con F10 a lungo -- non può più tornare al fotogramma sporco. Il suo mondo contiene allora una previsione che il server ha appena contraddetto, e quel mondo è *dimostrabilmente sbagliato* per il resto della partita.
- **Il difetto**: il gestore del rollback lo segnalava già (``unrecoverable_desync``) e lo contava, ma **nessuno leggeva quel segnale**. Il client semplicemente continuava a giocare con il mondo sbagliato, divergendo in silenzio da tutti gli altri giocatori e dal server. Nessun errore, nessun avviso, niente -- la partita semplicemente smetteva di avere senso.
- **Miglioramento**: il coordinatore espone il segnale e l'interfaccia di gioco lo controlla prima di simulare ogni fotogramma. Quando scatta, si dice al giocatore che cosa è successo ("non sei sincronizzato con il rivale: troppo indietro per riavvolgere, la partita è terminata"), si riportano anche le statistiche (quanti rollback ci sono stati e quanto profondo è stato il più profondo), e la partita viene terminata invece di proseguire con un mondo privo di senso.
- **Ambito**: ``soundrts/worldclient.py``, ``soundrts/clientgame/game_interface_base.py``, ``soundrts/clientgame/game_input_handler.py``.

**Corretto: la replay di una partita con rollback non era riproducibile**

- **Problema**: lo scrittore delle replay scriveva una stringa di ordini su più righe come *una sola* riga fisica. Una stringa di ordini può contenere più ordini (un ordine *control* più l'*order* che provoca, per esempio), e scriverli insieme lasciava un a capo grezzo nel file di replay. Il lettore legge *righe*, quindi si trovava una riga di continuazione senza tempo né indice del giocatore, e analizzandola lanciava ``ValueError: invalid literal for int() with base 10: 'order'``. La replay moriva alla prima riga di questo tipo.
- **Miglioramento**: ora ogni ordine occupa la propria riga fisica, ciascuna con il proprio tempo e il proprio indice del giocatore. Una replay di una partita con rollback può quindi essere riprodotta dall'inizio alla fine.
- **Ambito**: ``soundrts/worldclient.py``.

**Corretto: la replay di una partita con rollback si bloccava al primo rollback**

- **Problema**: lo scrittore delle replay timbrava ogni record con il tempo del mondo. Un rollback riavvolge il mondo e risimula i fotogrammi che aveva riavvolto, quindi il tempo del mondo *torna indietro* per un momento. I timestamp della replay non erano quindi monotoni -- compariva un record scritto *dopo* un altro più tardizio --, e il lettore, che aspettava un timestamp esattamente uguale al tempo del mondo, si bloccava sul primo record che andava indietro e non riproduceva mai il resto della replay.
- **Miglioramento**: sul lato della scrittura il timestamp deriva ora dal *numero di fotogramma* (``frame * 300`` ms) invece di essere letto dal mondo. Il numero di fotogramma è monotono per costruzione, quindi anche la replay lo è. Sul lato della lettura il lettore applica ora tutti i record il cui tempo è *precedente o uguale* al tempo del mondo (invece di aspettare una corrispondenza esatta), mette in un buffer quelli che non sono ancora dovuti, e applica l'intero file in ordine cronologico -- così un record che va indietro viene applicato al momento giusto invece di essere perso. Un record il cui timestamp non è un multiplo di 300 ms non blocca più nemmeno quelli che vengono dopo.
- **Compatibilità all'indietro**: le replay scritte dal vecchio scrittore si riproducono ancora. Le righe di continuazione vengono riconosciute e trasformate di nuovo in ordini dello stesso giocatore nello stesso istante, e il nuovo ``replay_read_line()`` distingue una riga vuota dalla fine del file.
- **Ambito**: ``soundrts/worldclient.py``, ``soundrts/game.py``.

**Aggiunto: test di regressione per questa pubblicazione**

- **Ambito**: ``soundrts/tests/test_rollback_defects_regression.py``.


1.5.1.9
-------

**Aggiunto: il codice di rete con rollback -- la partita non aspetta più il giocatore più lento**

- **Problema**: il vecchio protocollo lockstep fa sì che il server attenda *tutti* i giocatori prima di diffondere un turno. Con una connessione lenta l'intera partita si blocca sul più lento, anche se quel giocatore non sta facendo niente di interessante.
- **Miglioramento**: un nuovo protocollo con autorità dell'host. Il server non simula più il mondo: etichetta ogni input in arrivo con un identificativo di fotogramma autoritativo e lo diffonde subito. Il cliente applica subito i propri ordini e *predice* gli input degli altri giocatori; quando il server conferma un input che contraddice la previsione, il cliente ripristina la snapshot del primo fotogramma divergente e risimula fino al presente. La barriera dell'attesa del più lento scompare.
- **Predefinito**: il protocollo di rollback è ora quello predefinito. Si può disattivare nel file di configurazione (``use_rollback_netcode = 0``).
- **Entrambi i protocolli convivono ancora**: un client che non annuncia il protocollo di rollback gioca il vecchio lockstep, e il server torna al lockstep quando i giocatori di una partita non parlano tutti rollback -- così un client vecchio può ancora giocare contro un host nuovo.
- **Verificato su socket reali**: l'intera catena -- un socket TCP reale, il server reale, il formato di cavo reale, due client che simulano contemporaneamente -- viene esercitata da ``soundrts/tests/test_net_rollback_live.py``, con quattro scenari: convergenza di riferimento (identico bit per bit, zero rollback), latenza alta (il client predice, torna indietro, risimula e converge comunque), una disconnessione a metà partita (il sopravvissuto resta coerente con una partita di riferimento in cui nessuno se n'è andato) e uno spettatore che entra a metà partita.
- **Ambito**: ``soundrts/net/input_stream.py``, ``soundrts/net/rollback.py``, ``soundrts/net/session.py``, ``soundrts/net/headless.py``, ``soundrts/serverroom.py``, ``soundrts/worldclient.py``, ``soundrts/game.py``, ``soundrts/config.py``, ``soundrts/version.py``.

**Aggiunto: il posto dell'architettura con rollback dentro il genere**

- **Contesto**: i classici giochi di strategia in tempo reale (Age of Empires 1/2/4, StarCraft 1/2) hanno da sempre usato il lockstep deterministico: ogni client esegue da solo l'intera simulazione e sulla rete viaggiano soltanto gli ordini, al costo che qualsiasi intoppo di rete fa fermare tutta la partita in attesa della connessione più lenta. Il rollback viene dal genere dei giochi di lotta (la famiglia GGPO) ed è arrivato alla strategia in tempo reale solo negli ultimi anni: Mushroom Wars 2, uscito nel 2016, usava già un ibrido di lockstep e rollback, e Stormgate ha attivato il rollback nella sua alpha chiusa nell'ottobre 2023, ed è stato ampiamente descritto come il primo gioco di strategia in tempo reale a farlo.
- **Questo progetto**: dalla 1.5.1.9 SoundRTS usa un'architettura con autorità dell'host, previsione del client e rollback a snapshot, che è la stessa linea tecnica di quei due giochi. I titoli classici possono soltanto confrontare i checksum ed espellere il giocatore la cui simulazione è divergente; sotto un'architettura con rollback il server ha l'autorità, quindi può riparare la divergenza automaticamente entro la finestra di storia, e quando la divergenza è troppo vecchia per essere riparata lo dice e termina la partita in modo pulito, invece di lasciare dietro di sé un mondo che si biforca in silenzio.
- **La finestra di storia**: il rollback deve conservare un tratto di snapshot del mondo a cui poter tornare -- un concetto che nel lockstep semplicemente non esiste, perché lì un client in ritardo non si disallinea, rallenta soltanto tutti quanti. La finestra di questo progetto è di 64 fotogrammi da 300 millisecondi ciascuno, cioè 19,2 secondi di tempo di gioco; un client che resta indietro entro quella finestra viene riportato indietro e risimulato in silenzio, e il giocatore non se ne accorge.
- **Ambito**: sola documentazione, nessuna modifica al codice.

**Aggiunto: le snapshot a strati del mondo e il digest forte**

- **Problema**: il codice di rete con rollback deve riavvolgere la simulazione fino a un fotogramma arbitrario e riprodurlo, e ciò richiede sia di catturare e ripristinare esattamente tutto lo stato mutevole del mondo, sia di un modo per *dimostrare* che un ripristino ha riprodotto lo stato in modo esatto.
- **Miglioramento**: ``soundrts/net/snapshot.py`` cattura il mondo a strati -- L0 gli scalari e lo stato dell'RNG, L1 lo stato dei giocatori, L2 i ``__dict__`` delle entità calde più copie dei contenitori in cui vivono, L3 le variazioni di struttura, L4 le mappe di collisione e lo stato delle closure degli eventi schedulati. Il ripristino è l'inverso esatto, e ``strong_digest()`` esegue l'hash del risultato (risorse, popolazione, miglioramenti e id / posizione / angolo / punti ferita di ogni unità, più lo stato dell'RNG -- non è un hash superficiale), così un mondo ripristinato può essere confrontato con uno appena simulato. I test affermano l'uguaglianza bit per bit dopo un andata e ritorno.
- **Ambito**: ``soundrts/net/snapshot.py``.

**Aggiunto: la negoziazione del protocollo e le revisioni del protocollo**

- **Problema**: finora l'unica cosa che un client annunciava era il *nome* del protocollo, quindi non c'era modo di distinguere "un client che parla lo stesso codice di rete" da "un client che parla lo stesso codice di rete ma una versione diversa". Il secondo caso è quello pericoloso: i due lati sarebbero in disaccordo su che cos'è un fotogramma, o sull'ordine in cui gli input vengono applicati, e la partita si corromperebbe in silenzio -- nessun errore, solo un mondo che si biforca lentamente.
- **Miglioramento**: è stata aggiunta una *revisione* accanto al nome del protocollo. Il client annuncia ``<protocollo>/<revisione>`` nella riga di login, e il server annuncia il protocollo negoziato prima di ``start_game`` e prima di ``start_spectating``. ``negotiate_protocol()`` usa il protocollo di rollback solo quando tutti i giocatori lo parlano *e* dichiarano tutti la stessa revisione; una discrepanza torna al lockstep, che tutti capiscono, e viene registrata. Un nome di protocollo grezzo è ancora accettato e significa revisione 1, così un client vecchio continua a funzionare senza modifiche.
- **Ambito**: ``soundrts/version.py``, ``soundrts/serverroom.py``, ``soundrts/servermain.py``, ``soundrts/clientservermenu.py``, ``soundrts/clientserver.py``.

**Aggiunto: la modalità spettatore dal vivo sotto il protocollo di rollback**

- **Problema**: sotto lockstep uno spettatore ricostruiva la partita riprodocendo i turni di comunicazione che il server aveva conservato nel suo storico degli ordini. Sotto il protocollo di rollback non ci sono turni di comunicazione: la partita è una sequenza di fotogrammi, ciascuno un insieme di input per giocatore, quindi uno spettatore non aveva nulla da riprodurre.
- **Miglioramento**: il server invia l'intero storico degli input allo spettatore che entra in una partita con rollback, e continua a diffondere gli input live agli spettatori -- senza questo uno spettatore resterebbe congelato al fotogramma raggiunto. La sessione spettatore (``SpectatorSession``) non prevede e non fa passi speculativi: attende gli input autoritativi del fotogramma sta per riprodurre e poi li applica.
- **Ambito**: ``soundrts/net/session.py``, ``soundrts/serverroom.py``, ``soundrts/worldclient.py``, ``soundrts/game.py``, ``soundrts/tests/test_net_rollback_spectator.py``.

**Corretto: il client si separava dal server dopo che qualcuno se n'era andato**

- **Problema**: tre difetti correlati facevano sì che il client si separasse dal server -- e da ogni spettatore -- dopo che un giocatore usciva o dopo che uno spettatore entrava. Nessun errore veniva sollevato: i mondi semplicemente smettevano di coincidere.
- **Miglioramento**: quattro modifiche. Il server non diffonde più un input *vuoto* per i fotogrammi che chi è uscito aveva già risposto, perché un input del genere contraddice il registro autoritativo di quel fotogramma. Chi esce passa a un elenco "partiti" e resta nel vettore degli input dei fotogrammi a cui ha risposto, così risimulare quei fotogrammi non applica un ordine in meno di quanti ne aveva applicati il server. Una ritrasmissione non può più sovrascrivere l'input di un fotogramma: ora vince la *prima* conferma, anche se una copia successiva differisce; una copia che differisce può venire solo da una fonte in disaccordo con il registro autoritativo (per esempio l'input vuoto sintetizzato all'uscita di un giocatore), e accettarla corromperebbe il fotogramma in silenzio. E il server invia allo spettatore anche i fotogrammi parzialmente risposti, invece di scartare gli input arrivati prima che lo spettatore entrasse e che non sarebbero più stati inviati.
- **Ambito**: ``soundrts/net/input_stream.py``, ``soundrts/net/rollback.py``, ``soundrts/serverroom.py``.

**Corretto: "errore durante la connessione al server" quando un host creava una partita**

- **Problema**: ``soundrts/clientservermenu.py`` faceva ``from ..version import ...``. Quel file sta direttamente nel pacchetto ``soundrts``, quindi ``..`` significa "un livello sopra soundrts" -- che non esiste. L'import è dentro una funzione, quindi veniva valutato solo quando il server inviava davvero la riga "protocol", cioè quando un host creava una partita. Il client moriva con ``ImportError: attempted relative import beyond top-level package`` e il menu segnalava un "errore durante la connessione al server".
- **Miglioramento**: lo stesso errore esisteva in altri quattro punti, tutti bombe a runtime latenti (``soundrts/worldaction.py``, ``soundrts/attributes/key_bindings.py``, ``soundrts/worldunit/world_status_update.py``). Sono tutti riparati, e un nuovo test percorre l'intero pacchetto con l'AST e fallisce su qualunque import relativo che sale sopra il pacchetto in cui vive, così questa classe di bug non può più tornare.
- **Ambito**: ``soundrts/clientservermenu.py``, ``soundrts/worldaction.py``, ``soundrts/attributes/key_bindings.py``, ``soundrts/worldunit/world_status_update.py``, ``soundrts/tests/test_net_protocol.py``.

**Corretto: il file di testo della mappa non veniva mai chiuso**

- **Problema**: ``_load_from_text_file`` teneva vivo l'oggetto file dopo averlo letto, causando una perdita di ``ResourceWarning`` a ogni caricamento della mappa.
- **Miglioramento**: si usa un context manager, così il descrittore viene chiuso appena la mappa è stata analizzata. Ora conta più del solito: il test di rete multiclient senza interfaccia carica la mappa ripetutamente e i descrittori persi si accumulavano.
- **Ambito**: ``soundrts/mapfile.py``.

**Corretto: il test delle scorciatoie dipendeva dalla tastiera della macchina**

- **Problema**: ``key_event_to_binding_string()`` chiede a Windows quale tasto *fisico* di Maiusc è premuto, per distinguere LSHIFT da RSHIFT -- le scorciatoie a strati hanno bisogno di quella distinzione. Il test asseriva il generico "CTRL SHIFT d", quindi passava solo se per caso nessuno dei due tasti era premuto in quell'istante. In un terminale, dove il testo viene selezionato con Maiusc quasi sempre, era una moneta tirata: lo stesso commit usciva verde una volta e rosso la successiva.
- **Miglioramento**: il test neutralizza ora la richiesta del tasto fisico, così verifica la *logica* e non lo stato della macchina su cui gira.
- **Ambito**: ``soundrts/tests/test_hotkey_editor.py``.

**Aggiunto: l'IA tiene occupati più edifici di produzione contemporaneamente**

- **Problema**: l'IA addestrava il suo esercito attraverso un *unico* edificio di produzione: la prima fabbrica capace di costruire l'unità riceveva l'ordine, e tutte le altre restavano ferme. Con due barracche questo significava sprecare metà della capacità produttiva, e l'esercito cresceva a metà della velocità che il giocatore si aspetta.
- **Miglioramento**: ``_maintain_multi_queue_production()`` apre una seconda, terza, ... coda, una per ogni edificio di produzione posseduto, per le difficoltà che hanno il permesso di farlo. È deliberatamente guidato dalle regole: gli edifici sono trovati tramite ``effective_can_train`` e non per nome di tipo, così un barracco di AoE2, una fabbrica di StarCraft e un garage di CrazyMod sono trattati allo stesso modo; le unità sono quelle che il *piano* chiede e la quota del piano è rispettata, così l'IA non costruisce mai più di quanto volesse l'ordine di costruzione; il costo viene dalle regole, così si rispetta l'economia del mod; e il tipo viene confrontato tramite ``equivalent()``, perché un mod può chiamare ``militia`` il suo soldato mentre l'edificio elenca la pelle della civiltà. L'edificio meno carico riceve l'ordine successivo, così la produzione è equilibrata invece di colpire sempre la prima fabbrica.
- **Grado per difficoltà**: ``beginner`` / ``timers`` mantengono una sola coda (comportamento invariato), ``intermediate`` può aprire una coda extra, ``advanced`` due, ``expert`` tre, ``nightmare`` quattro.
- **Ambito**: ``soundrts/worldplayercomputer.py``, ``soundrts/world_ai_economy.py``, ``soundrts/tests/test_ai_economy_scheduling.py``.

**Aggiunto: l'IA distribuisce i suoi lavoratori tra le fonti di cibo**

- **Problema**: ogni contadino fermo sullo stesso riquadro veniva inviato allo *stesso* obiettivo di raccolta, così l'economia girava tutta su un solo campo mentre il frutteto accanto restava vuoto.
- **Miglioramento**: due modifiche. L'obiettivo di raccolta viene ora memorizzato per *lavoratore* e non per riquadro (la *scansione* dei candidati resta condivisa tra i lavoratori di un turno, quindi distribuire i lavoratori costa una scelta economica ciascuno invece di una scansione completa ciascuno). E il bilanciamento del carico avviene al livello della *selezione*: i candidati vengono raggruppati per il loro carico attuale, si considera solo il gruppo meno caricato e si sceglie il bersaglio più vicino di quel gruppo. Il primo lavoratore va alla fonte più vicina; il secondo vede che c'è già qualcuno lì e va alla successiva. Il carico viene contato con il contatore generico di unità del motore, quindi funziona con ogni mod.
- **Grado per difficoltà**: ``beginner`` / ``timers`` lasciano i lavoratori accalcati (un'IA facile dovrebbe essere facile da battere), ``intermediate`` li distribuisce sulle fonti della risorsa che serve, ``advanced`` e superiori li distribuiscono su tutte le fonti, compresa la seconda migliore.
- **Ambito**: ``soundrts/worldplayercomputer.py``, ``soundrts/world_ai_economy.py``, ``soundrts/tests/test_ai_economy_scheduling.py``, ``soundrts/tests/test_ai_gather_target_determinism.py``.

**Aggiunto: l'IA gestisce automaticamente il numero di basi principali**

- **Problema**: l'IA apriva basi principali extra solo quando ``ai.txt`` diceva "expand N". Quasi nessuna mappa lo dice, quindi l'IA restava con una base finché non si bloccava.
- **Miglioramento**: ``_maintain_expansions()`` ha ora due fonti per il numero obiettivo. Il "expand N" di ``ai.txt`` vince ancora quando è presente; altrimenti decide ``_automatic_base_target()``, in base al livello di difficoltà (``expansion_headroom()``: un'IA principiante non si espande mai da sola, un'esperta può aprire tre basi extra), alla pressione di popolazione (l'alloggio deve essere pieno al 75 %) e all'attributo di regole della base stessa ``ai_base_worth_expanding``, così un mod può vietare l'espansione di una base precisa. Due salvaguardie impediscono all'espansione automatica di sballare l'ordine di costruzione: il costo della base deve essere sostenibile, e il legno che il piano sta risparmiando per il prossimo edificio non viene speso sulla base. Tutto è guidato dalle regole: il tipo di base viene trovato tramite il lavoratore principale, quindi un mod con un incubatore o un centro di comando funziona allo stesso modo.
- **Ambito**: ``soundrts/worldplayercomputer.py``, ``soundrts/world_ai_economy.py``, ``soundrts/tests/test_ai_economy_scheduling.py``.

**Aggiunto: un modulo di politica economica dell'IA guidato dalle regole**

- **Cambiamento**: ``soundrts/world_ai_economy.py`` è uno strato di politica agnostico rispetto ai mod per il giocatore computer. Contiene i helper di gradazione per difficoltà (``balancing_tier``, ``balances_workers``, ``balances_strictly``), la politica di espansione delle basi (``expansion_headroom()``, ``population_is_pressured()``, ``expansion_is_worthwhile()``), i helper di introspezione delle regole (``read_bool_attr`` / ``read_int_attr``, che leggono attributi ``ai_*`` personalizzati da una classe di regole senza inundare l'output di debug, più ``base_supplies()`` e ``base_is_worth_expanding()``) e la politica delle code multiple (``multi_queue_limit()``, ``production_queue_depth()``, ``can_queue_on_host()``, ``balanced_production_key()``, ``extra_queue_budget()``).
- **Agnostico rispetto ai mod**: qui non viene citato alcun nome di unità o edificio; ogni capacità è derivata dalle regole caricate, così la stessa politica vale per AoE2, StarCraft, CrazyMod, orc, wuxia e prismalab.
- **Ambito**: ``soundrts/world_ai_economy.py``.

**Corretto: il controllo della pressione di popolazione non scattava mai**

- **Problema**: l'espansione automatica delle basi confrontava l'alloggio dell'IA con ``world.population_limit``. Quel limite è il tetto *globale* condiviso da tutti i giocatori (la mappa cw1 di AoE2 usa 1999), quindi l'alloggio proprio dell'IA -- 140 posti su cw1 -- restava sempre ben al di sotto del 75 % di quel valore e l'espansione non scattava mai.
- **Miglioramento**: l'alloggio del giocatore è ``player.population`` (quanto danno i suoi edifici) e ``player.used_population`` (quanto consumano le sue unità), quindi ``population_is_pressured()`` ora riceve questi due numeri e segnala pressione quando il margine si esaurisce. Il limite del mondo non viene più usato di proposito: non dice nulla sull'alloggio dell'IA.
- **Ambito**: ``soundrts/world_ai_economy.py``, ``soundrts/worldplayercomputer.py``.

**Corretto: il limite delle code multiple contava il totale invece delle code extra**

- **Problema**: ``multi_queue_limit()`` è documentato come il numero di code di produzione *extra* che una difficoltà può aprire, ma ``extra_queue_budget()`` sottraeva uno dal limite come se fosse un *totale*. E il chiamante in ``_maintain_multi_queue_production()`` sottraeva di nuovo gli ospiti già occupati, così un'IA intermedia (limite 1) non poteva mai aprire una seconda coda: la coda del percorso di piano normale aveva già consumato l'intero budget.
- **Miglioramento**: il limite conta ora direttamente le code extra, e il budget è ``min(limite, ospiti_liberi)``. Un'IA intermedia può ora aprire una coda extra appena possiede un secondo edificio di produzione, che è ciò che la tabella di politica promette.
- **Ambito**: ``soundrts/world_ai_economy.py``, ``soundrts/worldplayercomputer.py``.

**Corretto: la computer non attaccava mai quando non aveva visto il nemico**

- **Problema**: su ``res/multi/jl1.txt`` la computer intermedia attaccava a circa 8 minuti quando i suoi contadini esploravano, ma solo a 13-15 minuti quando non lo facevano. Non era casualità: ``constant_attacks 1`` fa sì che l'IA attacchi ``_enemy_presence`` ogni tick, e quell'elenco contiene solo i riquadri in cui l'IA ha *visto* un nemico. Senza esploratore l'elenco restava vuoto, ``_eventually_attack([])`` assegnava tutto l'esercito alla guardia di casa, e l'esercito restava pigramente nella sua base finché qualcosa non entrava nella sua linea di vista.
- **Miglioramento**: ``_blind_attack_targets`` ora ripiega sui riquadri di partenza nemici, così un esercito che non vede il nemico va a cercarlo. I riquadri sono risolti per *giocatore* (``Player._map_start_square``) e non per slot di partenza, perché ``world.players_starts`` e ``world.players`` non coincidono dopo che ``random_starts`` li ha mescolati, e si considerano solo i giocatori ostili, così l'IA non marcia mai sulla città di un alleato. ``_ensure_housing`` ora chiede ai lavoratori anche le risorse che mancano a una casa: l'IA prima pagava il barracco e poi non poteva comprare né il contadino successivo né la casa successiva, lasciando la popolazione bloccata per minuti senza che accadesse nulla.
- **È questo che produceva la fascia dei ~13-15 minuti**: misurato su jl1 disattivando questa correzione e la successiva una alla volta, disattivare questa riporta la differenza fra "esplora" e "non esplora" a 3-7 minuti, mentre con questa la differenza resta sotto il minuto.
- **Ambito**: ``soundrts/worldplayercomputer.py``, ``soundrts/worldplayerbase/base.py``, ``soundrts/tests/test_ai_jl1_blind_attack.py``, ``soundrts/tests/test_ai_jl1_attack_attribution.py``.

**Corretto: il piano d'apertura dell'IA veniva ritirato a sortsegno a seconda che esplorasse**

- **Problema**: ``goto_random`` sorteggiava il suo ramo dal ``world.random`` -- il flusso di simulazione *condiviso*. Quanti numeri quel flusso aveva già consumato al momento del sorteggio dipendeva da ciò che l'IA aveva fatto nei secondi precedenti: un contadino mandato in ``auto_explore`` consuma due numeri in più (misurato: esattamente due su tutti i 20 semi), il che sposta il flusso condiviso di esattamente due posizioni e fa sì che l'IA scelga un ramo d'apertura *diverso* -- ``very_early_rush`` (3 contadini + 1 fantaccino), ``early_rush`` (4 + 5 fantaccini), ``rush`` (9 + 5 fantaccini) o ``phase2`` (9 contadini + 15 arcieri). Ogni ramo richiede un esercito diverso prima che la sua linea ``attack`` possa completarsi, quindi esplorare o no cambiava parecchio come l'IA apriva: una decisione non pertinente non dovrebbe decidere l'apertura.
- **Miglioramento**: il ramo viene ora sorteggiato dal flusso proprio dell'IA, con seme derivato dal seme della partita e dall'identità del giocatore, così non dipende né dalla decisione di esplorare né da qualsiasi cosa la simulazione avesse fatto prima. Il flusso è tenuto come un semplice intero (e non come un oggetto ``random.Random``) così che la macchina delle snapshot di rollback, che cattura gli attributi del giocatore per valore, possa riavvolgerlo correttamente. Misurato su jl1 con 20 semi, il ramo d'apertura è ora identico con e senza esplorazione in 20/20 casi (prima era 5/20).
- **È un problema distinto da quello qui sopra**: il sorteggio in sé seguiva la regola e non è mai stato un errore; l'errore era che il *momento* del sorteggio veniva spostato da una decisione non pertinente. Misurato con il ramo d'apertura fissato, esplorare o no sposta il primo attacco di meno di un minuto -- quindi questa voce da sola **non** è ciò che produceva la fascia dei ~13-15 minuti. Quella fascia viene dal ripiego cieco della voce precedente.
- **Ambito**: ``soundrts/worldplayercomputer.py``, ``soundrts/tests/test_ai_plan_rng_decoupled.py``, ``soundrts/tests/test_ai_jl1_attack_attribution.py``.

**Aggiunto: due banchi di prova senza interfaccia**

- **Cambiamento**: ``bench_ai_features.py`` esegue una partita reale senza interfaccia (driver SDL fittizio, nessuna finestra di gioco) e misura ciò che le tre nuove funzioni dell'IA fanno davvero: quanti ordini in coda extra vengono piazzati e come sono distribuiti sugli edifici di produzione; quanti obiettivi di raccolta usano i lavoratori e quanto è grande il più grande; e il numero di basi principali nel tempo. ``--ab`` esegue due volte la stessa IA, una con le code multiple disattivate, per misurare quanto valgono le code multiple. ``bench_jl1_sweep.py`` percorre i semi di ``res/multi/jl1.txt`` e riporta il minuto in cui l'IA intermedia porta per la prima volta il suo esercito fuori dalla base, con e senza che i suoi contadini esplorino; ``--old-rng`` ripristina il comportamento precedente alla correzione per poter riprodurre il difetto a comando, ``--seed-list`` riapre un elenco esplicito di semi e ``--force-branch`` fissa il ramo d'apertura (``very_early_rush`` / ``early_rush`` / ``rush`` / ``phase2``) per poter rispondere alla domanda "è il ramo stesso la causa principale del ritardo?".
- **Ambito**: ``bench_ai_features.py``, ``bench_jl1_sweep.py``.

**Aggiunto: il documento di architettura del codice di rete con rollback**

- **Cambiamento**: ``_NET_ROLLBACK_PLAN.md`` registra i costi delle snapshot misurati che hanno giustificato il design a strati, il piano delle snapshot a strati, la strategia di compatibilità, la suddivisione per fasi e l'elenco dei rischi.
- **Ambito**: ``_NET_ROLLBACK_PLAN.md``.

**Aggiunto: test di regressione per questa versione**

- **Ambito**: ``soundrts/tests/test_net_protocol.py``, ``soundrts/tests/test_net_input_stream_server.py``, ``soundrts/tests/test_net_rollback.py``, ``soundrts/tests/test_net_rollback_session.py``, ``soundrts/tests/test_net_rollback_spectator.py``, ``soundrts/tests/test_net_rollback_wiring.py``, ``soundrts/tests/test_net_rollback_live.py``, ``soundrts/tests/test_ai_economy_scheduling.py``, ``soundrts/tests/test_ai_jl1_blind_attack.py``, ``soundrts/tests/test_ai_plan_rng_decoupled.py``, ``soundrts/tests/test_ai_jl1_attack_attribution.py``.

1.5.1.8
-------

**Corretto: le unità d'assalto non mostravano «sta dispiegando» durante un attacco forzato**

- **Problema**: con un trabucco, un attacco forzato (``ctrl`` + backspace) dispiega prima l'unità e poi spara, ma l'interfaccia non menzionava mai il dispiego: né «sta dispiegando» né alcuno stato sulla barra di avanzamento. Solo premendo «dispiega» nel menu dei comandi compariva quell'informazione.
- **Causa**: premere «dispiega» mette in coda un ordine ``unpack``, quindi l'interfaccia sa che l'unità si sta dispiegando leggendo la coda degli ordini. Il dispiego automatico dell'attacco forzato avviene dentro ``soundrts/combat/attack_action.py`` (``ensure_unpacked``); la coda degli ordini contiene solo l'attacco, quindi l'interfaccia non aveva modo di saperlo.
- **Corretto**: l'interfaccia legge ora direttamente lo stato d'assalto dell'unità (``_siege_mode``), così l'unità mostra e annuncia **sta dispiegando** (``siege_unpacking``) sia quando la transizione è stata avviata da un ordine manuale sia quando è stata avviata da un attacco. Sono collegati tre punti di visualizzazione: il riepilogo parlato degli ordini (``orders_txt``), la riga di stato del pannello di selezione in basso a sinistra e la riga degli «stati speciali» della schermata degli attributi.
- **Non intralcia**: lo stato viene annunciato **solo quando il giocatore interroga l'unità** (per esempio, controllando un trabucco con la scorciatoia si sente «controlli il trabucco 1 in a1, sta dispiegando»). Piegamento e dispiego non annunciano più nulla da soli all'inizio, e la loro conclusione non dice più «piegato» / «dispiegato».
- **Niente duplicati**: quando la coda degli ordini contiene già il corrispondente ordine pack / unpack, «sta piegando» / «sta dispiegando» non è più seguito da un ripetuto «piega» / «dispiega».
- **Ambito**: ``soundrts/clientgameentity/base.py``, ``soundrts/clientgameentity/properties.py``, ``soundrts/clientgameentity/events.py``, ``soundrts/clientgame/game_hud.py``, ``soundrts/attributes/unit_detail.py``, ``soundrts/tests/test_siege_forced_attack_unpack_status.py``.

**Aggiunto: la velocità di raccolta del pannello attributi segue le tecnologie**

- **Problema**: le tecnologie del campo minerario e della segheria (Gold Mining, Stone Mining, Double Bit Axe, ecc. del mod AoE2) funzionavano davvero, ma il pannello degli attributi del contadino mostrava sempre il valore statico del file delle regole. Studiare Gold Mining rende davvero il contadino ~15% più veloce nell'estrarre oro, eppure la schermata continuava ad annunciare 0,38 al secondo, così il giocatore non poteva capire se la tecnologia avesse effetto.
- **Miglioramento**: il pannello degli attributi mostra ora la velocità di raccolta **effettiva**. Dopo Gold Mining la riga della miniera d'oro passa a 0,44 al secondo, dopo Double Bit Axe la riga del legname passa a 0,47 al secondo; senza tecnologie il valore originale resta invariato. La simulazione dal vivo e il pannello degli attributi condividono ora un'unica implementazione di risoluzione dei bonus (``soundrts/gather_rate.py``), così la schermata non può più divergere dalla velocità reale. L'annuncio da scorciatoia riporta anch'esso la velocità effettiva.
- **Corretto anche**: i bonus di raccolta scritti con un **nome di risorsa** (``gold`` / ``wood`` / ``food`` / ``stone``) non avevano mai effetto: il motore li cercava solo per slot di risorsa (``resource1``) e per tipo di deposito (``goldmine``). Ecco perché gli Etiopi con "50% più veloce l'oro dall'Età dei Castelli", i Romani con "5% più veloce su tutto" e i Siciliani con "23% più veloce il cibo" non finivano da nessuna parte. Ora questi bonus funzionano.
- **Guidato dalle regole**: il motore non codifica più i nomi delle risorse. Un file di regole dichiara come si chiamano le sue risorse con ``parameters resource_names resource1 gold resource2 wood resource3 food resource4 stone``, e il motore le risolve da quella dichiarazione. Sono supportate **entrambe** le forme: lo **slot di risorsa** (``gather_time_resource1``) per un'intera risorsa (le tecnologie del campo minerario e della segheria, il bonus romano su tutto) e il **tipo di deposito** (``gather_time_goldmine``) per un deposito specifico (il bonus dei pastori britannici). Le tecnologie minerarie e della segheria del mod AoE2 sono passate alla forma dello slot di risorsa, e quindi non nominano più un singolo tipo di deposito.
- **Corretto: il pannello degli attributi non concordava con la simulazione**: i bonus venivano cercati in due ordini diversi — la simulazione controllava prima lo slot di risorsa, il pannello degli attributi prima il tipo di deposito. Con il "5% più veloce su tutto" dei Romani (``gather_time_resource1``) e la tecnologia del campo minerario (``gather_time_resource1 -13%``) entrambi attivi, i due lati sceglievano bonus **diversi**, così la schermata annunciava una velocità che il contadino non raggiungeva mai. Ora entrambi condividono un unico ordine: **vince la chiave più specifica** (tipo di deposito → slot di risorsa → nome della risorsa → ``all``).
- **Corretto: un bonus di tecnologia e uno di fase di civiltà potevano cancellarsi a vicenda**: entrambi erano salvati in un unico dict piatto, così la tecnologia del campo minerario (``gather_time_resource1``) e il "50% più veloce sull'oro dallaetà del Castello" degli Etiopi (``gather_time_resource1``) scrivevano la stessa chiave, e quello applicato dopo cancellava in silenzio l'altro: la tecnologia di mining dell'oro di un etiope semplicemente smetteva di funzionare all'età del Castello. Ora le due fonti sono salvate separatamente ed **entrambe si applicano**: le percentuali si moltiplicano (un -13% della tecnologia più un -50% della civiltà dà -56,5% del tempo). Ogni fonte sceglie ancora la propria chiave più specifica, così una chiave stretta (``goldmine``) non nasconde più una larga (``resource1``) dell'altra fonte.
- **Ambito**: ``soundrts/gather_rate.py``, ``soundrts/worldunit/worldworker.py``, ``soundrts/attributes/gather_rate_display.py``, ``soundrts/attributes/gather_handler.py``, ``soundrts/worldmarket.py``, ``soundrts/definitions.py``, ``soundrts/worldphase.py``, ``soundrts/worldupgrade/attribute_effects.py``, ``mods/aoe2/rules.txt``, ``res/rules.txt``, ``soundrts/tests/test_gather_rate_dynamic_attributes.py``.

**Aggiunto: attaccare rompe la furtività (in stile AoE3)**

- **Problema**: il motore non aveva alcun modo di costringere un'unità nascosta a scoprirsi. Un'unità invisibile o mimetizzata poteva attaccare per sempre senza essere mai individuata, così la furtività era sempre migliore che essere un'unità visibile con le stesse statistiche.
- **Miglioramento**: due nuovi campi di regola e il relativo supporto nel motore. ``reveal_stealth_on_attack 1`` (int, 0 per impostazione predefinita) fa sì che un'unità nascosta si scopra quando attacca, e ``stealth_reveal_time N`` (secondi con scala di precisione, 3 per impostazione predefinita) indica per quanto tempo resta scoperta (``0`` = per sempre). La rivelazione scatta con gli attacchi mischia, a distanza e di carica, e attaccare di nuovo mentre è scoperta rinnova il timer. Mentre la finestra è aperta, gli ``is_invisible`` / ``is_cloaked`` / ``is_cloakable`` dell'unità vengono sovrascritti a livello di istanza, così è visibile a tutti e un camuffatore vicino non può più nasconderla; alla chiusura della finestra lo stato naturale viene ripristinato. Questo è il comportamento della spia / del ninja / del cacciatore di giaguari di Age of Empires III.
- **Ambito**: ``soundrts/definitions.py``, ``soundrts/worldentity.py``, ``soundrts/world/world_game.py``, ``soundrts/combat/attack_action.py``, ``soundrts/combat/damage_effects.py``, ``soundrts/tests/test_stealth_reveal_on_attack.py``.

**Aggiunto: il Cavaliere Non-Morto, un'unità che si scopre quando attacca**

- **Problema**: il gioco base non aveva alcuna unità che mostrasse il nuovo meccanismo, quindi la funzionalità non si vedeva mai in azione.
- **Miglioramento**: un nuovo ``undead_knight`` in ``res/rules.txt``: un cavaliere invisibile dell'era imperiale addestrato dal necropoli (20 cibo / 20 oro, 55 punti ferita, 8 danno mischia). È invisibile mentre riposa e resta scoperto 3 secondi dopo ogni attacco, così può colpire dall'ombra ma deve ritirarsi prima del successivo. Ha ricevuto la definizione di stile e il titolo TTS in tutti e 13 gli idiomi.
- **Ambito**: ``res/rules.txt``, ``res/ui/style.txt``, ``res/ui*/tts.txt``, ``soundrts/tests/test_res_undead_knight.py``.

**Corretto: solo il contadino Burgundy può essere migliorato a Milizia Fiamminga**

- **Problema**: il mod di AoE2 metteva ``can_upgrade_to flemish_militia`` sulla classe base condivisa ``peasant``, così ogni civiltà il cui contadino eredita da essa -- vietnamiti compresi -- offriva un miglioramento manuale a Milizia Fiamminga, anche se la Rivoluzione Fiamminga è una ricerca Burgundy.
- **Miglioramento**: la linea di miglioramento è passata da ``peasant`` a ``burgundian_villager``. La ricerca continua a trasformare i contadini Burgundy come prescrive DE, e le altre 41 civiltà non vedono più il pulsante.
- **Ambito**: ``mods/aoe2/rules.txt``, ``soundrts/tests/test_aoe2_flemish_militia_upgrade.py``.

**Corretto: il castello Magyar offriva una tecnologia che non esiste**

- **Problema**: il Castello Magyar elencava una tecnologia chiamata ``mercenaries`` nella sua lista ``can_research``, ma non esiste alcun ``def mercenaries`` nelle regole. Selezionare quella voce nel menu delle tecnologie causava un crash con ``AttributeError: 'NoneType' object has no attribute 'cost'``.
- **Miglioramento**: il nome pendente viene rimosso, e un nuovo test impone che ogni tecnologia offerta da un edificio si risolva in una classe di regole reale.
- **Ambito**: ``mods/aoe2/rules.txt``, ``soundrts/tests/test_aoe2_castle_research_defs_exist.py``.

**Corretto: le unità e le tecnologie di DE che non venivano annunciate**

- **Problema**: undici unità e tecnologie di AoE2 DE erano definite nelle regole ma non avevano una voce nel file di stile, quindi non avevano né titolo né scorciatoia, e la voce non le annunciava mai.
- **Miglioramento**: sono state aggiunte le definizioni di stile mancanti (``ordonnance_companies``, ``cranequins``, ``pirotechnia``, ``mounted_crossbowman``, ``heavy_mounted_crossbowman``, ``flemish_militia``, ``flaming_camel``, ``warrior_priest``, ``dragon_ship``, ``savar``, ``bulgarian_mill``) insieme ai loro annunci TTS nell'intervallo di ID 9122-9131, per tutti e 13 gli idiomi.
- **Ambito**: ``mods/aoe2/ui/style.txt``, ``mods/aoe2/ui*/tts.txt``, ``soundrts/tests/test_aoe2_de_unit_announcements.py``.

**Corretto: l'IA ora demolisce le basi nemiche nascoste**

- **Problema**: in crazyMod il computer eliminava ogni unità visibile ma non attaccava mai l'incubatrice mimetizzata del giocatore, e la partita si bloccava.
- **Miglioramento**: quattro livelli rendono raggiungibile la base nascosta. Viene arruolato un rivelatore mobile (``is_a_detector`` / ``detection_range``) che setaccia i riquadri sospetti, e il suo ordine sopravvive al ``cancel_all_orders()`` della normale routine di combattimento. Un'unità individuata una volta resta nella memoria del proprietario del rivelatore, così si può continuare a colpirla anche dopo che il rivelatore se n'è andato. Migliorando un edificio mimetizzato, le note di edificio nascosto vengono ricollegate alla nuova entità. E l'attacco è legato all'handle dell'unità, così non viene perso quando la percezione mimetizzata sfarfalla.
- **Ambito**: ``soundrts/worldplayercomputer.py``, ``soundrts/world/world_game.py``, ``soundrts/worldplayerbase/base.py``, ``soundrts/worldplayerbase/perception.py``, ``soundrts/worldplayerbase/perception_fast.pyx``, ``soundrts/combat/targeting.py``, ``soundrts/combat/combat_fast.pyx``, ``soundrts/worldroom.py``.

**Corretto: l'IA di AoE2 jl3 non raggiungeva mai l'età feudale**

- **Problema**: sulla mappa AoE2 jl3 le tre IA intermedie non attaccavano mai: il clic da 500 di cibo per l'età feudale sfuggiva oltre i 24 minuti. Si accumulavano diversi difetti indipendenti. La richiesta di raccolta oscillava fra il passaggio del cibo e quello del legname, così nessuna delle due risorse si accumulava mai. Il fieno non veniva mai costruito perché il mulino di cui ha bisogno non è un produttore di cibo di per sé. Il costo del reimpianto veniva addebitato alla riserva del prossimo edificio di produzione, bloccando ogni taglialegna sugli alberi. E il pianificatore dell'oro vedeva solo edifici come sbocco di oro, così nessuno minava, mentre 4 milizie + 8 arcieri richiedono 440 d'oro.
- **Miglioramento**: il controllo "sta già raccogliendo X" conosce ora il tetto di ogni risorsa, una squadra piena viene saltata in partenza, un lavoratore che trasporta un carico non viene riassegnato, e un lavorante che raccoglie già dallo stesso bersaglio mantiene il suo ordine in corso. Il mulino viene ora eretto prima del fieno. Il reimpianto conta come domanda e non come riserva, e qualunque riserva positiva conta. Il pianificatore dell'oro valuta anche i soldati della linea di raccolta.
- **Ambito**: ``soundrts/worldplayercomputer.py``, ``soundrts/tests/test_ai_aoe2_jl3_no_wood_food_pingpong.py``, ``soundrts/tests/test_aoe2_farm_is_not_a_warehouse.py``.

**Corretto: lo scout di res jl1 oscillava per sempre fra due riquadri**

- **Problema**: lo scout dell'IA interrogava ``player.strictly_observed_squares`` -- i riquadri visti *in questo fotogramma* -- invece del cumulato ``strictly_observed_before_squares``, così ripescava per sempre lo stesso riquadro. La prima scoperta su jl1 avveniva fra 8m07s e 16m59s invece di circa 3m32s uniformi.
- **Miglioramento**: lo scout usa ora l'insieme cumulato monotono. Le unità dell'età di castello passano anche a un'ondata tutta loro, così la prima ondata militare non è più bloccata dietro di esse.
- **Ambito**: ``soundrts/worldunit/worldcreature.py``, ``res/ai.txt``, ``mods/aoe2/ai.txt``, ``soundrts/tests/test_ai_res_jl1_attack_timing.py``, ``soundrts/tests/test_ai_aoe2_dark_age_eco.py``.

**Corretto: il rapporto di stato dell'unità non elencava le tecnologie di effect_bonus_targets**

- **Problema**: una tecnologia il cui ambito è definito da ``effect_bonus_targets`` (il Collo di Cavallo / Aratro Pesante / Rotazione delle Colture di AoE2, il cui bersaglio è ``farm``) si applica all'unità bersaglio anche se l'unità non ripete la tecnologia in ``can_use_tech``. Il rapporto di stato (tasto ``v``) elencava solo le tecnologie classiche di ``can_use`` / ``can_use_tech``, così il fieno non menzionava mai il Collo di Cavallo dopo che il mulino lo aveva ricercato.
- **Miglioramento**: il rapporto di stato elenca ora anche le tecnologie ricercate le cui righe di effetto filtrato nominano il tipo di questa unità. La via classica resta l'autoritativa, una tecnologia non viene mai elencata due volte e l'ordine di ricerca viene conservato.
- **Ambito**: ``soundrts/worldunit/world_attributes.py``, ``soundrts/worldupgrade/effect_bonus_parse.py``, ``soundrts/tests/test_effect_bonus_targets_status_report.py``.

**Corretto: la ricostruzione dello spettatore condivideva le cache di percezione e di decisione IA con la partita dal vivo**

- **Problema**: una partita dal vivo e una ricostruzione da spettatore girano fianco a fianco nello stesso processo e ricevono gli *stessi* identativi di giocatore e di unità. Le cache di percezione e la cache di decisione IA erano attributi di classe indicizzati da quegli identificativi, così i due mondi leggevano lo stato l'uno dell'altro e le loro simulazioni divergevano: in un mondo un'unità decise di attaccare, nell'altro la stessa chiave di cache restituiva subito e l'unità non scelse mai un bersaglio; e un valore di minaccia memorizzato faceva attaccare un mondo mentre l'altro fuggiva.
- **Miglioramento**: le cache di percezione passano all'istanza del mondo, raggiunte tramite il nuovo ``PerceptionCachesMixin``, e anche la cache di decisione IA vive sul mondo (l'attributo di classe resta solo come ripiego per gli stub di test senza mondo). Uno spettatore puro non combatte e non ha unità, quindi non legge più il ``.menace`` di nessuno.
- **Ambito**: ``soundrts/worldplayerbase/perception_caches.py``, ``soundrts/worldplayerbase/perception.py``, ``soundrts/worldplayerbase/perception_fast.pyx``, ``soundrts/worldplayerbase/base.py``, ``soundrts/world/world_core.py``, ``soundrts/worldunit/world_ai_decision.py``.

**Corretto: il gioco non usciva subito dalla partita quando si perdeva**

- **Problema**: la sconfitta non faceva uscire subito dal gioco: la partita aspettava che tutta la coda vocale (oltre 30 annunci di combattimento in coda) fosse stata recitata prima che apparisse la schermata delle statistiche.
- **Miglioramento**: i messaggi vocali in sospeso vengono scartati senza essere pronunciati (``Voice.discard_pending()``), così il ritardo passivo del combattimento non trattiene la transizione; l'avviso di sconfitta viene comunque pronunciato in modo sincrono. L'avviso "progresso salvato" usa la libreria vocale principale, che sopravvive allo smontaggio.
- **Ambito**: ``soundrts/lib/voice.py``, ``soundrts/clientgame/game_interface_base.py``, ``soundrts/clientgame/game_resources.py``.

**Prestazioni: il percorso caldo, round 4-7**

- **Problema**: il profilo cw1 di 40 minuti continuava a indicare sempre le stesse poche funzioni.
- **Miglioramento**: otto modifiche mirate. I valori predefiniti degli attributi del percorso caldo sono dichiarati sulla classe base ``Entity`` invece di essere cercati con ``getattr``. Gli edifici con aura del mondo sono tenuti in un registro invece di scandire tutte le unità di tutti i giocatori (1,2e8 chiamate in una partita). L'``Exit`` partner viene tenuto direttamente e il controllo di blocco fa cortocircuito quando nessuno dei due lati ha un blocco (44M e 56,4M di chiamate nella stessa partita). Il controllo dei blocchi e l'euristica dell'A* vengono resi inline invece di passare per una closure e una lambda (240M + 82M + 55,6M di chiamate). La vista a griglia unisce la sua memoizzazione della dimensione delle icone e rende inline i suoi helper di una sola riga. E le sorgenti Cython generate vengono rigenerate, così il C versionato corrisponde al ``.pyx`` versionato.
- **Ambito**: ``soundrts/worldentity.py``, ``soundrts/world_aura.py``, ``soundrts/worldexit.py``, ``soundrts/worldroom.py``, ``soundrts/clientgamegridview.py``, ``soundrts/clientgame/game_navigation.py``, ``soundrts/worldplayerbase/base.py``, ``soundrts/worldplayerbase/perception.py``, ``soundrts/worldplayerbase/resources.py``, ``soundrts/worldplayercomputer.py``, ``soundrts/worldunit/world_ai_decision.py``, ``soundrts/worldunit/world_attributes.py``, ``soundrts/worldunit/world_status_update.py``, ``soundrts/worldunit/worldcreature.py``, ``soundrts/world/world_ecs.py``, ``soundrts/world_formation.py``, ``soundrts/combat/damage_calculation.py``, ``PERF_ROUND7_SUMMARY.md``.

**Mappa: l'esercito solo-computer di z5 è stato riequilibrato**

- **Cambiamento**: il giocatore computer su z5 riceve ora un inventario vero di assedio e magia invece di cinque cavalieri e quattro draghi, e il giocatore umano inizia con una macchina volante accanto all'esercito iniziale.
- **Ambito**: ``res/multi/z5.txt``.

**Aggiunto: il meccanismo di furtività è documentato nella guida alla modifica**

- **Problema**: la guida alla modifica non menzionava mai il sottosistema di furtività, quindi i modder non avevano modo di conoscere ``is_invisible``, ``is_cloakable``, ``is_a_cloaker``, ``cloaking_range``, ``is_a_detector`` o ``detection_range``, e ancora meno il nuovo meccanismo di rottura della furtività durante l'attacco.
- **Miglioramento**: tutte e cinque le lingue (``en``, ``zh``, ``es``, ``it``, ``pt-BR``) di ``doc_src/src/*/mod/modding.rst`` hanno ricevuto una nuova sezione *stealth* che spiega l'intero sottosistema -- ``is_invisible``, ``is_cloakable``, ``is_a_cloaker`` con ``cloaking_range``, ``is_a_detector`` con ``detection_range`` -- e il nuovo meccanismo di rottura della furtività durante l'attacco con ``reveal_stealth_on_attack`` e ``stealth_reveal_time``, con un esempio di spia.
- **Ambito**: ``doc_src/src/*/mod/modding.rst``.

**Aggiunto: i campi della furtività ora vengono annunciati nella schermata degli attributi**

- **Problema**: La schermata degli attributi leggeva ``mp.CLOAKING_RANGE`` e ``mp.DETECTION_RANGE``, ma nessuna delle due costanti era mai stata definita in ``msgparts.py``. L'``AttributeError`` che ne risultava veniva inghiottito dal ``try/except`` che avvolge ogni passo degli attributi, quindi il raggio di camuffamento e il raggio di rilevamento non venivano mai annunciati: né per un camuffatore, né per un rilevatore.
- **Miglioramento**: Il sottosistema della furtività ora ha un posto nella schermata degli attributi. ``cloaking_range`` e ``detection_range`` vengono annunciati solo per le unità che li possiedono davvero, e vengono annunciati anche i nuovi campi di rottura della furtività: ``reveal_stealth_on_attack`` (sì / no) e ``stealth_reveal_time`` (i secondi in cui l'unità resta scoperta; «esposto in permanenza» per ``0``). Le righe compaiono solo per le unità che sono nascoste o che rompono la propria furtività, così le unità normali non vengono disturbate. Tutte le 13 lingue dell'interfaccia hanno ricevuto le cinque nuove voci TTS (5869-5873).
- **Ambito**: ``soundrts/msgparts.py``, ``soundrts/attributes/basic_attributes.py``, ``soundrts/attributes/display_interface.py``, ``res/ui*/tts.txt``, ``soundrts/tests/test_stealth_attributes_ui.py``.

**Aggiunto: test di regressione per questa versione**

- **Ambito**: ``soundrts/tests/test_changelog_1518.py``, ``soundrts/tests/test_stealth_reveal_on_attack.py``, ``soundrts/tests/test_res_undead_knight.py``, ``soundrts/tests/test_aoe2_flemish_militia_upgrade.py``, ``soundrts/tests/test_aoe2_castle_research_defs_exist.py``, ``soundrts/tests/test_aoe2_de_unit_announcements.py``, ``soundrts/tests/test_ai_hidden_enemy_detector.py``, ``soundrts/tests/test_ai_gather_target_determinism.py``, ``soundrts/tests/test_ai_stalled_plan_fallback.py``, ``soundrts/tests/test_ai_aoe2_jl3_no_wood_food_pingpong.py``, ``soundrts/tests/test_aoe2_farm_is_not_a_warehouse.py``, ``soundrts/tests/test_ai_res_jl1_attack_timing.py``, ``soundrts/tests/test_ai_aoe2_dark_age_eco.py``, ``soundrts/tests/test_effect_bonus_targets_status_report.py``, ``soundrts/tests/test_defeat_immediate_stats_exit.py``, ``soundrts/tests/test_end_game_voice_flush.py``, ``soundrts/tests/test_resume_saved_voice_notice.py``, ``soundrts/tests/test_incremental_buckets.py``.

1.5.1.7
-------

**Cambiamento: le descrizioni delle 42 civilizzazioni usano ora il testo ufficiale di AoE2 DE**

- **Problema**: le descrizioni delle civilizzazioni in ``mods/aoe2/ui*/tts.txt`` (unità unica, tecnologie uniche, bonus di civ, bonus di squadra) erano copie scritte a mano che si erano allontanate da DE: ad alcune civ mancavano le tecnologie uniche, altre elencavano unità dell'era AoE1, e numeri e formulazioni non coincidevano con il testo ufficiale.
- **Miglioramento**: una nuova condotta di dati di riferimento ufficiali DE (``_build_de_civ_data.py`` e ``_build_de_civ_names.py``) estrae le descrizioni direttamente dalle tabelle di stringhe ufficiali di DE (``_de_strings/``) e dagli alberi tecnologici ufficiali di ogni civ (``_de_trees/``), e tutte e tredici le localizzazioni distribuite (``ui.txt`` più ``ui-be/cs/de/es/fr/it/pl/pt-BR/ru/sk/vi/zh.txt``) vengono riscritte con il testo di DE. ``_gen_civ_intros.py`` le rigenera e ``_verify_de_civs.py`` le controlla una a una (0 problemi nei 13 idiomi). Le tabelle di stringhe e gli alberi tecnologici provengono dal dataset SiegeEngineers/aoe2techtree e sono inclusi nel repository, così la condotta è riproducibile da un clone pulito.
- **Ambito**: ``mods/aoe2/ui*/tts.txt``, ``_build_de_civ_data.py``, ``_build_de_civ_names.py``, ``_gen_civ_intros.py``, ``_verify_de_civs.py``, ``_de_strings/``, ``_de_trees/``, ``_de_civ_data.json``, ``_de_civ_names.json``, ``_ut_canonical.json``, ``soundrts/tests/test_aoe2_civ_intro_de_alignment.py``, ``soundrts/tests/test_aoe2_civ_intro_i18n.py``.

**Aggiunto: le unità e le tecnologie uniche di DE che le descrizioni promettevano e che non esistevano**

- **Problema**: le descrizioni delle civ annunciavano un insieme di unità e tecnologie che il file delle regole non definiva affatto: la Houfnice boema (``houfnice`` -- in DE è un potenziamento del cannone da bombardamento allo stabilimento di assedio, non un'unità a sé), il Missionario spagnolo (``missionary`` -- un monaco a cavallo senza versione d'élite e senza inventario), i Fereters armeni (``fereters``), le zanne di zanna khmer, le balestre romane, la thalassocracy e il forced levy malesi, il Guerriero Karambit malese e così via. La tabella di riferimento conteneva inoltre tecnologie di AoE1 e inventate (``boiling_oil``, ``mahouts``, ``atikulu``, ``obsidian_arrows``, ``el_dorado``, ``frontier_defense``, ``fogarasi_mercenaries``) mentre mancavano quelle reali di DE (``citadels``, ``kamandaran``, ``atheism``, ``hulche_javelineers``, ``holcans``, ``grand_trunk_road``, ``recurve_bow``).
- **Miglioramento**: vengono definite tutte le unità e le tecnologie uniche di DE mancanti con i loro dati di DE, e per ciascuna viene aggiunta la corrispondente definizione di stile in ``mods/aoe2/ui/style.txt`` (senza definizione di stile non c'è né titolo né scorciatoia). Le voci inventate vengono rimosse e quelle reali di DE aggiunte.
- **Ambito**: ``mods/aoe2/rules.txt``, ``mods/aoe2/ui/style.txt``, ``soundrts/tests/test_aoe2_14_civs_full_uu_ut.py``, ``soundrts/tests/test_aoe2_tech_effect_engine.py``.

**Corretto: ``can_use_tech`` dichiarato su più righe veniva sovrascritto dall'ultima**

- **Problema**: ``can_use_tech`` era una normale proprietà di lista di stringhe, quindi più dichiarazioni sulla stessa unità si sovrascrivevano invece di sommarsi: con le tecnologie della civ su una riga e la linea di potenziamento generica su un'altra, la prima riga veniva persa in silenzio, e la milizia perdeva ``bagains``, ``forced_levy`` e ``first_crusade``.
- **Miglioramento**: ``can_use_tech`` diventa una proprietà di lista di stringhe additiva, così più righe di dichiarazione vengono unite.
- **Ambito**: ``soundrts/definitions.py``.

**Corretto: le righe di effetto di Citadels venivano scartate in silenzio e il tempo di addestramento della Houfnice non era mai letto**

- **Problema**: entrambe erano perdita silenziosa di dati: il caricatore delle regole avvertiva e poi scartava i dati. La riga di Citadels ``effect bonus mdg_vs siege_ram capped_ram battering_ram 3`` nominava tre bersagli su una sola riga, ma ``effect bonus <stat> <target> <value>`` ne ammette esattamente uno per riga, così il parser non sapeva dove finisse il bonus e scartava l'intera riga; inoltre il castello attacca a distanza (``rdg 11``, ``mdg 0``), quindi una riga ``mdg`` non sarebbe mai entrata in funzione anche se fosse stata analizzata. Il ``train_time`` della Houfnice non era mai stato registrato come proprietà delle regole, perciò fu anch'esso scartato e l'unità si addestrava nei suoi 140 s di *ricerca* invece dei 56 s di DE.
- **Miglioramento**: le righe di Citadels sono ora ``rdg`` / ``rdg_vs`` con un bersaglio ciascuna (un solo tasto ``battering_ram`` copre l'intera linea dei manganelli, perché la ricerca percorre la catena ``expanded_is_a``), e il "subisce -25% di danni bonus" di DE è modellato come armatura (mdf + rdf), la stessa convenzione già usata dal bonus siciliano. ``train_time`` è ora dichiarato sulla classe base ``Creature`` e registrato come proprietà di precisione, così la Houfnice si addestra nei 56 s di DE mentre tutte le altre unità ripiegano sulla durata della propria linea.
- **Ambito**: ``mods/aoe2/rules.txt``, ``soundrts/definitions.py``, ``soundrts/worldunit/worldcreature.py``, ``soundrts/world_build_rules.py``, ``soundrts/tests/test_aoe2_rules_load_warnings.py``.

**Aggiunto: i bonus di squadra di AoE2 DE vengono ora applicati davvero**

- **Problema**: un bonus di squadra di DE si applica al giocatore *e a tutti i suoi alleati*, ma nel motore questi bonus mancavano o erano sbagliati.
- **Miglioramento**: sette nuovi campi di regola con il relativo supporto nel motore: le riparazioni degli edifici costano -25% (georgiani, ``team_repair_cost_pct``), gli edifici militari tranne i castelli danno +5 di popolazione (slavi, ``team_military_building_pop``), le avamposti non costano pietra (etiopi, ``team_free_stone_buildings``), si parte con una llama gratis (inca, ``team_start_free_llama``), le reliquie generano anche cibo (burgundi, ``team_relic_food``), le reliquie sono visibili all'inizio (birmani, ``team_relic_visible``), gli arcieri a cavallo e le unità da polvere si addestrano il 25% più in fretta (magiar e turchi, ``team_train_speed_pct``). Ogni helper prende il valore *più forte* fra il giocatore e i suoi alleati (uno sconto negativo conta come il più negativo), così nessuno sconto si perde quando si hanno più alleati.
- **Ambito**: ``mods/aoe2/rules.txt``, ``soundrts/definitions.py``, ``soundrts/world_civ_bonuses.py``, ``soundrts/worldplayerbase/base.py``, ``soundrts/worlditem.py``, ``soundrts/worldorders/base.py``, ``soundrts/worldorders/production.py``, ``soundrts/worldunit/world_attributes.py``, ``soundrts/tests/test_aoe2_team_bonuses_alignment.py``.

**Corretto: gli effetti ``can_train`` filtravano i propri nomi di bersaglio come unità addestrabili**

- **Problema**: i bersagli di filtro di una riga ``effect bonus can_train ...`` comparivano nel menu di produzione come se fossero unità addestrabili; allo stesso tempo ogni unità corrispondente aggiungeva un'altra copia della stessa voce ``research_cost_tech_discount``, e i duplicati si moltiplicavano nel calcolo del costo della ricerca (75 di cibo diventavano circa 4x). Anche la memorizzazione dell'override di ``can_train`` aveva un problema con ``None``.
- **Miglioramento**: i nomi di bersaglio non filtrano più nel menu di produzione, si conserva una sola copia di ogni voce di costo di ricerca e la memorizzazione dell'override gestisce esplicitamente il caso ``None``.
- **Ambito**: ``soundrts/worldupgrade/effect_bonus_parse.py``, ``soundrts/worldupgrade/attribute_effects.py``, ``soundrts/world_build_rules.py``.

**Corretto: le unità sbloccate da una ricerca non venivano unite all'edificio ospite**

- **Problema**: un'unità sbloccata da una ricerca esisteva solo nell'override, e la fusione la filtrava contro l'elenco *base* di addestramento dell'edificio, così lo sblocco veniva scartato in silenzio: l'Huskarl dell'Anarchia dei Goti e il Sergente della Prima Crociata dei Siciliani non potevano essere addestrati affatto.
- **Miglioramento**: la fusione include ora anche le chiavi proprie dell'override nell'elenco di addestramento.
- **Ambito**: ``soundrts/world_build_rules.py``.

**Corretto: la percentuale di ricompensa del commercio era gonfiata di 250 volte**

- **Problema**: ``trade_reward_bonus_pct`` era una proprietà di precisione, quindi veniva moltiplicata per 1000 al caricamento: il valore 25 delle regole diventava 25000, e il calcolo del mercato (``amount * (1 + bonus / 100)``) pagava 250 volte tanto.
- **Miglioramento**: il campo è di nuovo una percentuale grezza (25 significa +25%), passa alle proprietà intere e resta una statistica valida per ``effect bonus`` / ``on_phase``.
- **Ambito**: ``soundrts/definitions.py``, ``mods/aoe2/rules.txt``.

**Cambiamento: i nomi delle tecnologie in cinese sono allineati alla tabella di stringhe di DE**

- **Problema**: i nomi cinesi delle tecnologie erano copiati a mano e non coincidevano con la tabella di stringhe ufficiale di DE, così chi seguiva una guida ufficiale non trovava la tecnologia.
- **Miglioramento**: i nomi cinesi vengono corretti uno per uno contro la tabella di stringhe ufficiale di DE.
- **Ambito**: ``mods/aoe2/ui-zh/tts.txt``.

**Corretto: le icone delle unità uniche e la classe di unità del Monaspa erano sbagliate**

- **Problema**: diverse unità uniche puntavano all'icona sbagliata, e il Monaspa era dichiarato come classe di unità sbagliata.
- **Miglioramento**: le icone e la classe di unità vengono corrette secondo i dati di DE.
- **Ambito**: ``mods/aoe2/ui/style.txt``, ``mods/aoe2/rules.txt``.

**Corretto: le tecnologie del mulino raggiungevano solo i campi costruiti dopo**

- **Problema**: Collar di Cavallo, Aratro Pesante e Rotazione delle Colture aumentavano la capacità di cibo solo dei campi costruiti *dopo* la ricerca, mentre AoE2:DE concede ai campi già in piedi una quantità di cibo proporzionalmente minore.
- **Miglioramento**: completando la tecnologia si aggiornano ora i campi che il giocatore possiede già: un campo pieno ottiene il bonus pieno, uno parzialmente vuoto ottiene il bonus ridotto prescritto da DE, e la capienza del campo (``resource_volume_max``) e la resa del risemina restano allineate.
- **Ambito**: ``soundrts/worldupgrade/base.py``, ``soundrts/world_build_rules.py``, ``soundrts/world_extractor.py``, ``soundrts/tests/test_aoe2_farm_food_retroactive.py``.

**Aggiunto: il Donjon siciliano**

- **Problema**: la descrizione siciliana prometteva un Donjon costruibile nella Età Buia che sostituiva la linea delle torri di guardia, ma il gioco offriva la linea delle torri.
- **Miglioramento**: un nuovo ``donjon`` (2x2, costruibile dalla Età Buia, 625 HP, 175 pietra, addestra Sergente / Lanciero / Picchiero / Alabardiere, ricerca Prima Crociata / Cappa di maglia / Sergente d'élite / Fortificazioni); i villaggi siciliani costruiscono il Donjon e non più la linea delle torri. HP e armatura per età del Donjon usano incrementi *fissi* (625 / 1250 / 1500 / 2250), perché una riga in percentuale si compone tra le età. Inoltre i bonus per età ora raggiungono anche gli edifici (un edificio non ha istanze di arma né di armatura, quindi il suo ``update_weapons()`` / ``update_armors()`` ritornava subito e il bonus veniva perso).
- **Ambito**: ``mods/aoe2/rules.txt``, ``mods/aoe2/ui/style.txt``, ``mods/aoe2/ui*/tts.txt``, ``soundrts/worldphase.py``, ``soundrts/attributes/utils.py``, ``soundrts/tests/test_aoe2_sicilians_donjon.py``.

**Aggiunto: i nove edifici unici / regionali di DE mancanti e un'aura di edificio guidata dai dati**

- **Problema**: nove edifici unici / regionali di DE mancavano del tutto: il ``krepost`` bulgaro, il ``caravanserai`` persiano e indiano, il ``folwark`` polacco, il ``mule_cart`` armeno e georgiano, la ``fortified_church`` armena e georgiana e il ``settlement`` inca. Senza di essi quelle civ non avevano né il proprio edificio economico né le relazioni di sostituzione di DE.
- **Miglioramento**: tutti e nove sono implementati con i dati di DE: il Krepost è una fortificazione simile al castello con guarnigione da 20 unità che addestra il Konnik e la Peschiera; il Folwark eredita il Mulino (``is_a mill``), il Carro di Mula eredita il Campo di legname e la Miniera, la Chiesa Fortificata eredita il Monastero e l'Insediamento eredita Mulino, Campo di legname e Miniera: l'ereditarietà multipla mantiene funzionanti requisiti come "serve un mulino" (il Campo, il Mercato, le tecnologie agricole) lungo la catena ``expanded_is_a``. L'aura del Caravansarai è **guidata dai dati**: il nuovo ``soundrts/world_aura.py`` legge i cinque campi di regola ``aura_radius``, ``aura_heal_level``, ``aura_heal_cd``, ``aura_speed_bonus_pct`` e ``aura_target_types``, ed è agganciato ai percorsi di movimento, di risorse e di aggiornamento dello stato, così il testo ufficiale di DE "cura e aumenta la velocità dei carri commerciali in un raggio di 8 caselle" è dato di regola e non logica scritta a mano nel motore.
- **Ambito**: ``mods/aoe2/rules.txt``, ``mods/aoe2/ui/style.txt``, ``mods/aoe2/ui*/tts.txt``, ``soundrts/world_aura.py``, ``soundrts/definitions.py``, ``soundrts/worldunit/worldcreature.py``, ``soundrts/worldunit/world_movement.py``, ``soundrts/worldplayerbase/resources.py``, ``soundrts/worldunit/world_status_update.py``, ``soundrts/tests/test_aoe2_unique_buildings_alignment.py``.

**Corretto: la linea di potenziamento dell'Elefante Corazzato non era collegata**

- **Problema**: l'Elefante Corazzato indiano dichiarava ``can_upgrade_to elite_armored_elephant``, ma la forma d'élite non portava né ``line_upgrade 1`` né ``no_auto_upgrade 1``, quindi studiarla non sbloccava alcuno slot di addestramento, non trasformava gli elefanti sul campo e non rimappava gli ordini di produzione in coda.
- **Miglioramento**: la forma d'élite porta ora ``line_upgrade 1`` e ``no_auto_upgrade 1``; al completarsi della ricerca ``apply_unit_line_upgrade`` sblocca lo slot, trasforma le unità vive di quella linea e riscrive gli ordini di produzione in coda. Seguendo l'albero tecnologico di DE, l'Elefante Corazzato è un'unità dello stabilimento di assedio e non del castello: il castello mantiene solo il Ghulam, il Trebuchet e la Peschiera.
- **Ambito**: ``mods/aoe2/rules.txt``, ``soundrts/world_build_rules.py``, ``soundrts/worldorders/production.py``, ``soundrts/worldplayerbase/resources.py``.

**Cambiamento: l'elenco dei bersagli di una riga di effetto filtrata ne è ora l'unica autorizzazione**

- **Problema**: una riga con ``effect_bonus_targets`` aveva due idee indipendenti di "portata": l'unità elencava la tecnologia in ``can_use_tech`` oppure corrispondeva all'elenco dei bersagli della riga. I due andavano tenuti allineati a mano, e appena si disallineavano l'effetto non si applicava oppure filtrava su altre unità: l'Anarchia dei Goti nominava la classe base ``barracks`` nel suo elenco di bersagli (l'antenato di tutti i 41 quartieri delle civ), così un bonus pensato per il quartiere goto raggiungeva tutti.
- **Miglioramento**: l'elenco dei bersagli di una riga filtrata è ora la sola definizione della sua portata: un'unità che corrisponde all'elenco gode dell'effetto senza dover ripetere la tecnologia in ``can_use_tech``. È esattamente il comportamento che avevano già le righe di costo filtrate. Lo strato dei potenziamenti, l'aggregazione di costo / popolazione / tempo dello strato degli ordini, il pannello degli attributi e la navigazione da tastiera condividono ora gli stessi helper di autorizzazione, così l'elenco delle tecnologie mostrato nel pannello e quello raggiungibile da tastiera restano allineati.
- **Ambito**: ``soundrts/worldupgrade/effect_bonus_parse.py``, ``soundrts/worldupgrade/base.py``, ``soundrts/worldorders/base.py``, ``soundrts/attributes/utils.py``, ``soundrts/attributes/equipment_abilities.py``, ``soundrts/attributes/key_bindings.py``, ``soundrts/worldunit/world_attributes.py``, ``soundrts/tests/test_effect_bonus_self_authorize.py``, ``soundrts/tests/test_effect_bonus_target_redundancy.py``.

**Aggiunto: i test di regressione di questa versione**

- **Ambito**: ``soundrts/tests/test_aoe2_civ_intro_de_alignment.py``, ``soundrts/tests/test_aoe2_civ_intro_i18n.py``, ``soundrts/tests/test_aoe2_rules_de_alignment.py``, ``soundrts/tests/test_aoe2_rules_load_warnings.py``, ``soundrts/tests/test_aoe2_team_bonuses_alignment.py``, ``soundrts/tests/test_aoe2_sicilians_donjon.py``, ``soundrts/tests/test_aoe2_unique_buildings_alignment.py``, ``soundrts/tests/test_aoe2_unique_unit_marker_alignment.py``, ``soundrts/tests/test_aoe2_conscription_target_alignment.py``, ``soundrts/tests/test_aoe2_mounted_crossbowman.py``, ``soundrts/tests/test_aoe2_goth_anarchy_huskarl.py``, ``soundrts/tests/test_aoe2_farm_food_retroactive.py``, ``soundrts/tests/test_effect_bonus_self_authorize.py``, ``soundrts/tests/test_effect_bonus_target_redundancy.py``.


1.5.1.6
-------

**Corretto: gli edifici delle civ di AoE2 aggiunti più tardi non avevano né titolo né scorciatoia da tastiera**

- **Problema**: ``rules.txt`` dà a ogni civ il proprio edificio involucro (``barracks roman_barracks``) e la propria pelle di unità (``knight japanese_knight``), ma ``mods/aoe2/ui/style.txt`` aveva definizioni di stile solo per ``britons``..``turks``. Un involucro senza definizione di stile non eredita nulla, quindi non aveva né titolo pronunciato (l'edificio era muto) né slot da tastiera (le scorciatoie W / del soldato non ci arrivavano mai): il bug segnalato era che il quartiere dei Romani (骡马) non veniva annunciato premendo W.
- **Miglioramento**: aggiungere ``def <involucro>`` + ``is_a <base semantica>`` per tutti i 142 involucri di civ mancanti, così il nome generico dell'edificio e lo slot della scorciatoia vengono ereditati dalla base.
- **Ambito**: ``mods/aoe2/ui/style.txt`` (142 nuove definizioni di stile), ``soundrts/tests/test_aoe2_civ_building_shell_titles.py`` (8 test di regressione che controllano ogni involucro di civ della tabella delle razze).

**Corretto: i moduli di test si contaminavano a vicenda lo stato di mod / mappa / campagna**

- **Problema**: diversi moduli di test cambiavano il gestore globale delle risorse a un altro mod senza ripristinarlo: ``test_aoe2_age_rewards.py`` e ``test_faction_age_cost_discounts.py`` lasciavano ``config.mods = "aoe2"``, mentre ``test_build_rules.py`` caricava anche il mod di StarCraft con la sua mappa (tre test) e lasciava entrambi attivi. Più tardi, una fixture che usava ``config.mods`` come base di ripristino ha tenuto caricate le regole di AoE2 per il resto della sessione, così ogni modulo successivo leggeva le regole sbagliate: sono falliti 28 test in ``test_bridge_terrain.py`` e dintorni.
- **Miglioramento**: ogni test che contaminava lo stato ripristina ora ciò che ha cambiato (``try/finally``), e la fixture ``_isolate_resource_mods`` di ``conftest`` ripristina inoltre ``config.mods``, il livello della mappa e quello della campagna come rete di sicurezza per i moduli restanti che cambiano mod.
- **Ambito**: ``soundrts/tests/conftest.py``, ``soundrts/tests/test_aoe2_age_rewards.py``, ``soundrts/tests/test_build_rules.py``, ``soundrts/tests/test_faction_age_cost_discounts.py``.

**Corretto: gli effetti di costo / tempo con filtro per unità si propagavano a tutte le unità**

- **Problema**: un effetto di costo con un filtro ``effect_bonus_targets`` veniva fuso nelle bonifiche a livello di giocatore, così uno sconto o una riduzione del tempo di addestramento pensati per un solo tipo di unità (per esempio ``scorpion``) si applicavano anche a tutte le unità del giocatore.
- **Miglioramento**: gli effetti di costo con filtro vengono ora conservati separatamente junto al proprio elenco di obiettivi, e il livello degli ordini li confronta con il tipo di unità prima che abbiano effetto. Gli effetti senza filtro continuano a funzionare come bonifiche per l'intero giocatore.
- **Ambito**: ``soundrts/worldupgrade/base.py``, ``soundrts/worldupgrade/cost_effects.py``, ``soundrts/worldorders/base.py``, ``soundrts/worldorders/production.py``.

**Corretto: di un effetto tecnologico a più righe veniva applicata solo la prima**

- **Problema**: la chiave di deduplicazione era solo ``"<tecnologia>:<livello>"``. Una tecnologia può dichiarare più righe ``effect`` (per esempio ``magyar_raid`` ha una riga ``kill_resource_vs`` *e* una riga ``time_cost``), quindi la prima riga segnava la chiave e tutte le successive venivano saltate in silenzio: gli effetti a più righe perdevano tutte tranne la prima.
- **Miglioramento**: la chiave è ora ``"<tecnologia>:<livello>:<indice riga>"``, così ogni riga viene applicata esattamente una volta.
- **Ambito**: ``soundrts/worldupgrade/base.py``.

**Aggiunto: gli alleati di un italiano possono addestrare il Condottiero**

- **Problema**: gli italiani avevano solo ``race_grants_team_free_unit``, che rendeva il Condottiero gratuito per ogni alleato, ma il Quartiere di un alleato non offriva affatto l'unità, quindi la bonifica di squadra non valeva nulla.
- **Miglioramento**: un nuovo campo di regola ``team_share_train <unità> <edificio…>`` (una riga per riga) viene letto da ``world_civ_bonuses.team_share_train_entries`` e offerto da ``world_build_rules.effective_can_train``: un giocatore alleato con un italiano può addestrare il Condottiero nel proprio Quartiere (Era Imperiale), e gli costa gratis.
- **Ambito**: ``soundrts/definitions.py``, ``soundrts/world_civ_bonuses.py``, ``soundrts/world_build_rules.py``.

**Corretto: la bonifica di velocità di costruzione della razza non è mai stata applicata**

- **Problema**: il campo di razza ``build_speed_pct N`` (AoE2 DE: Romani +5%, Spagnoli +30%) non veniva letto dal motore. ``Building.time_cost`` legge ``player.build_speed_pct``, ma nessuno assegnava quell'attributo, quindi l'intera bonifica di razza era un no-op.
- **Miglioramento**: il giocatore ora legge il ``build_speed_pct`` della propria razza alla creazione e lo salva in ``player.build_speed_pct``; le razze senza quel campo mantengono il valore neutro 0.
- **Ambito**: ``soundrts/worldplayerbase/base.py``.

**Modificato: i Romani sono allineati ad AoE2 DE (Return of Rome)**

- **Problema**: l'albero tecnologico romano, le statistiche delle unità e le bonifiche di civ non coincidevano con DE: il Quartiere non aveva l'unità avanzata, diversi edifici offrivano tecnologie che DE non dà ai Romani, il Campo degli Arcieri non aveva la Balestra, il Castello non aveva il Centurione, e le bonifiche di civ erano una variante superata di "tutti gli edifici -15% di legno".
- **Miglioramento**: l'intero albero romano viene rifatto sui dati di DE. Quartiere: ``militia -> man_at_arms -> long_swordsman -> legionary`` -- il Legionario è un'unità del Quartiere dell'Era Imperiale che sostituisce Spadone e Campione, quindi i Romani non hanno né l'uno né l'altro -- più ``pikeman`` e ``halberdier``. Campo degli Arcieri: ``aoe_archer -> crossbowman``, ``skirmisher -> elite_skirmisher``, ``cavalry_archer -> heavy_cavalry_archer``. Scuderia: ``scout_cavalry -> light_cavalry -> aoe_knight -> cavalier``. Castello: ``centurion`` (Era del Castello) e ``elite_centurion`` (Era Imperiale, si ricerca), ``trebuchet``, ``conscription``, ``sappers``, ``spies``. Due tecnologie uniche: ``ballistas`` (Era del Castello: gli Scorpioni attaccano il 33% più in fretta, linea delle galee +2 attacco) e ``comitatenses`` (Era Imperiale: la linea della Milizia, quella della Cavalleria e i Centurioni si addestrano il 50% più in fretta). Vengono aggiunti ``centurion`` (85 oro, 75 cibo, 24s) e ``elite_centurion`` (900 oro, 1100 cibo, 60s di ricerca); ``legionary`` ora eredita da ``long_swordsman``, così alla linea si applicano costo e tempo di addestramento. Anche le bonifiche di civ sono riscritte secondo DE: raccolta e costruzione il 5% più veloci, doppio effetto dei miglioramenti di armatura del Fabbro sull'infanteria, -50% di oro per gli Scorpioni, +1/+1 di armatura per la linea delle galee, e una bonifica di squadra che riduce di 1 la gittata minima dello Scorpione.
- **Ambito**: ``mods/aoe2/rules.txt`` (albero romano, ``centurion`` / ``elite_centurion`` / ``legionary``, ``ballistas`` / ``comitatenses``, bonifiche di civ e di squadra), ``mods/aoe2/ui/style.txt``, ``mods/aoe2/ui*/tts.txt`` (13 lingue).

**Cambiato: il Konnik di DE sostituisce il inesistente "Baluardo"**

- **Problema**: la mod definiva un'unità ``bulwark`` che in AoE2 non esiste, mentre il vero ``konnik`` di DE era definito come arciere a cavallo: nessuno dei due corrispondeva all'originale.
- **Miglioramento**: ``bulwark`` / ``elite_bulwark`` vengono rimossi e sostituiti dal Konnik di cavalleria pesante di DE: 70 oro, 60 cibo, 16s, 100 vita, 12 attacco, 2 armatura, velocità 1.35; il Konnik Superiore si ricerca al Castello (750 oro, 1000 cibo, 70s). Il Konnik che continua a combattere come fanteria quando cade non è modellato. Il Castello bulgaro ora addestra e ricerca il Konnik.
- **Ambito**: ``mods/aoe2/rules.txt``, ``mods/aoe2/ai.txt``, ``mods/aoe2/ui/style.txt``, ``mods/aoe2/ui*/tts.txt`` (13 lingue).

**Aggiunto: gli Indostani ottengono il Ghulam**

- **Problema**: gli Indostani non avevano nessuna unità unica propria.
- **Miglioramento**: sono stati aggiunti ``ghulam`` (fanteria con lancia anti-arciere: 45 oro, 30 cibo, 12s, addestrato al Castello, +5 contro arcieri, +2 contro edifici standard) e ``elite_ghulam`` (ricerca al Castello nell'Era Imperiale: 575 oro, 950 cibo, 45s, +6 contro arcieri). Come da DE (Dynasties of India) la linea dell'Arciere d'Elefante è stata rimossa dagli Indostani -- è un'unità regionale solo dei Bengalensi, Dravidi e Gurjari -- e la Scuderia offre ora ``imperial_camel_rider``.
- **Ambito**: ``mods/aoe2/rules.txt``, ``mods/aoe2/ui/style.txt``, ``mods/aoe2/ui*/tts.txt`` (13 lingue).

**Modificato: il Kamayuk e lo Slinger inca sono allineati a DE**

- **Problema**: Kamayuk e Slinger avevano statistiche, costo e sbocco sbagliati: il Kamayuk era un'unità dell'Era del Castello nel Campo degli Arcieri e lo Slinger era un arciere dell'Era del Castello al Castello.
- **Miglioramento**: il Kamayuk ha ora i valori di DE (30 oro, 70 cibo, 10s, 70 vita, 7 attacco, +8 contro cavalleria, +6 contro cammelli, +20 contro elefanti da guerra), si addestra al Castello e ricerca ``elite_kamayuk`` nell'Era Imperiale (500 oro, 900 cibo, 45s). Lo Slinger (``slinger``) è diventato l'unica del Campo degli Arcieri (25 legno, 50 cibo, 25s, +4 contro fanteria, +1 contro lanciatori, +4 contro monaci, +3 contro assedio) e conserva la sua gittata minima di 2, che gli impedisce di attaccare a corpo a corpo.
- **Ambito**: ``mods/aoe2/rules.txt``, ``mods/aoe2/ui/style.txt``, ``mods/aoe2/ui*/tts.txt`` (13 lingue).

**Corretto: il Condottiero italiano aveva statistiche sbagliate**

- **Problema**: l'attacco del Condottiero (``condottiero``) era 12 invece dei 10 di DE, e aveva solo danno extra contro i moschettieri: nulla contro cannoni, organi ed edifici.
- **Miglioramento**: ora si usano i valori di DE: 35 oro, 50 cibo, 18s, 80 vita, 10 attacco, 1 armatura corpo a corpo; +10 contro moschettieri, cannoni da bombardamento, galeoni con cannoni e organi, e +2 contro edifici standard. Il Condottiero non ha una versione superiore. Il Quartiere italiano può addestrarlo.
- **Ambito**: ``mods/aoe2/rules.txt``.

**Aggiunto: il Dromon è offerto dai cantieri di Return of Rome**

- **Problema**: il ``dromon`` era definito ma nessuna civ poteva addestrarlo in un cantiere, e le sue statistiche non tornavano.
- **Miglioramento**: il Dromon è rifatto sui dati di DE (150 oro, 175 legno, 65s, Era Imperiale, 125 vita, 8 attacco, 1 armatura corpo a corpo, 6 perforante, gittata 12, gittata minima 3: una nave da demolizione a lungo raggio contro gli edifici che non può colpire da vicino) e sono state completate le sue danni extra contro unità d'assedio, mura, porte e castelli. I cantieri armeno, bizantino, goto, unno e romano ora lo addestrano.
- **Ambito**: ``mods/aoe2/rules.txt``.

**Corretto: gli slot di edificio dei Saraceni puntavano a classi base inesistenti**

- **Problema**: la razza saracena definiva gli slot di Quartiere, Campo degli Arcieri, Scuderia, Fabbro, Università, Officina, Cantieri e Monastero come ``aoe_barracks`` / ``aoe_archery`` / ``aoe_stables`` / ``aoe_blacksmith`` / ``aoe_university`` / ``aoe_workshop`` / ``aoe_dock`` / ``aoe_monastery``, ma nessuna di queste classi esiste in ``rules.txt``. La catena di ereditarietà era spezzata, quindi quegli edifici non ereditavano alcun attributo della classe base.
- **Miglioramento**: ora puntano tutti alle vere classi base (``barracks`` / ``archery_range`` / ``stables`` / ``blacksmith`` / ``university`` / ``workshop`` / ``shipyard`` / ``monastery``), come tutte le altre civ.
- **Ambito**: ``mods/aoe2/rules.txt``.

**Aggiunto: test di regressione per le nuove unità di civ, l'albero romano e il motore degli effetti tecnologici**

- **Problema**: le unità uniche e le tecnologie appena aggiunte (Konnik, Condottiero, Kamayuk, Slinger, Ghulam, Dromon, l'intero albero romano, le due tecnologie uniche romane, gli effetti di costo con filtro e gli effetti tecnologici a più righe) non avevano alcuna copertura di regressione.
- **Miglioramento**: quattro nuovi moduli di test -- ``test_aoe2_civ_unique_units_alignment.py`` (36 test), ``test_aoe2_romans_alignment.py`` (47 test), ``test_aoe2_tech_effect_engine.py`` (15 test) e ``test_aoe2_civ_building_shell_titles.py`` (8 test).
- **Ambito**: ``soundrts/tests/test_aoe2_civ_unique_units_alignment.py``, ``soundrts/tests/test_aoe2_romans_alignment.py``, ``soundrts/tests/test_aoe2_tech_effect_engine.py``, ``soundrts/tests/test_aoe2_civ_building_shell_titles.py``.


1.5.1.5
-------

**Aggiunto: posizionamento di oggetti con quantità davanti nelle mappe (``<quantità> <oggetto> <caselle…>``)**

- **Problema**: il parser delle mappe capiva solo ``<oggetto> [quantità] <caselle…>``: la quantità doveva stare *fra* il tipo di oggetto e le coordinate. Collocare lo stesso tipo di oggetto su più caselle risultava scomodo da leggere, e la forma con la quantità davanti che un cartografo scriverebbe in modo naturale non era affatto riconosciuta: una riga come ``4 joan_relic a1 b1 d2`` veniva presa come un comando chiamato ``4``, registrava ``unknown command: 4`` e non posizionava nulla sulla mappa.
- **Miglioramento**: aggiungere ``expand_item_qty_first()`` in ``soundrts/lib/map_tokens.py``, accanto al già esistente ``expand_deposit_plurals()`` (che fa lo stesso tipo di riscrittura per ``goldmines`` → ``goldmine``). Risrive ogni riga della forma ``<numero> <tipo_oggetto> <resto…>`` nella forma nativa del motore ``<tipo_oggetto> <numero> <resto…>`` prima dell'analisi, così il ramo degli oggetti esistente la gestisce invariato. Ogni casella elencata riceve quella quantità, quindi ``4 joan_relic a1 b1 d2`` posiziona 4 reliquie su a1, 4 su b1 e 4 su d2. I nomi dei tipi di oggetto sono letti da ``rules`` a runtime (``item_names()``, stesso approccio di ``deposit_plural_names()``) anziché essere fissati nel codice, perché cambiano da mod a mod e da campagna a campagna: la campagna Joan of Arc definisce ``joan_relic``, ``mods/aoe2/rules.txt`` definisce ``relic`` e ``res/rules.txt`` definisce ``treasure_chest`` / ``gold_pile`` / ``gold_coin``. Entrambi gli ordini restano validi e possono essere mescolati nella stessa mappa; la quantità si può ancora omettere del tutto (un oggetto per casella). Vengono riscritte soltanto le righe che iniziano con un numero immediatamente seguito da un nome di oggetto noto, così nessuna riga di una mappa esistente può essere catturata (una scansione di ``mods/`` non ha trovato collisioni di questo tipo).
- **Ambito**: ``soundrts/lib/map_tokens.py`` (nuovi ``item_names()`` + ``expand_item_qty_first()``), ``soundrts/world/world_map.py`` (``_parse_map`` chiama la riscrittura subito dopo ``expand_deposit_plurals``), ``soundrts/tests/test_player_start.py`` (5 test di regressione: correttezza della riscrittura, ordine nativo non riscritto due volte, quantità per casella, quantità-davanti ≡ ordine nativo, quantità omessa ⇒ uno per casella).

**Corretto: limite di capacità ``space`` delle unità AoE2 (completa la modifica di 1.5.0.5)**

- **Problema**: la versione 1.5.0.5 aveva annunciato che le righe ``space`` delle unità sarebbero state commentate sia in ``mods/aoe2/rules.txt`` sia in ``res/rules.txt``, così che gli eserciti grandi potessero ammucchiarsi su una casella. ``res/rules.txt`` originale è stato effettivamente aggiornato come promesso, ma ``mods/aoe2/rules.txt`` no: lì tutte le 73 righe ``space`` erano ancora attive. Poiché lo ``space`` di un'unità è una capacità *astratta* per alleanza (il budget è ``square_width``), un grande esercito AoE2 poteva vedersi rifiutare l'ingresso in una casella che avrebbe dovuto occupare, e il limite di addestramento ``_max_train_count_for_square_space`` poteva silenziosamente limitare quanti unità un edificio potesse produrre.
- **Miglioramento**: commentare tutte le 73 righe ``space`` di ``mods/aoe2/rules.txt`` come ``;space``, esattamente come specificato da 1.5.0.5. Uno ``space`` omesso vale ancora ``0`` (nessuna occupazione astratta), quindi il vincolo è disattivato per il mod AoE2 ma resta disponibile per qualunque mod che lo voglia — decommentare una riga ripristina il limite per quell'unità. **La collisione fisica e le posizioni di formazione non cambiano**; questo disattiva soltanto la capacità astratta per alleanza. Il test di verifica ``test_changelog_15.py::test_aoe2_and_res_rules_comment_out_unit_space`` ora passa per entrambi i file di regole.
- **Ambito**: ``mods/aoe2/rules.txt`` (73 righe ``space`` → ``;space``), ``soundrts/tests/test_changelog_15.py`` (il test di verifica esistente ora è verde).

**Corretto: ``monk`` / ``missionary`` dichiaravano un attacco a distanza inesistente**

- **Problema**: entrambe le unità hanno ``rdg 0`` (nessuna arma a distanza), ma le regole impostavano comunque ``rdg_cd 1.6`` / ``rdg_range 9`` (e ``rdg_range 7`` per il missionary). La schermata degli attributi mostrava quindi righe fuorvianti di "cooldown a distanza 1.6 / portata 9" su un'unità che non può sparare, e l'IA trattava i monaci come unità a distanza. I valori del missionary annullavano inoltre quelli ereditati da ``is_a monk``, senza alcuna utilità.
- **Miglioramento**: impostare ``rdg_cd 0`` / ``rdg_range 0`` su ``monk`` e ``missionary``. Le loro operazioni "a distanza" sono regolate da cooldown e portate propri (``a_conversion`` con ``time_cost 6``; ``heal_*`` con ``heal_cd 0.4`` e ``effect_range 9`` / ``heal_range 8``), che non ne risentono.
- **Ambito**: ``mods/aoe2/rules.txt`` (``def monk`` e ``def missionary``).

**Corretto: gli edifici non trasportatori mostravano attributi di trasporto**

- **Problema**: ``passenger_attack_types`` veniva assegnato alla classe base condivisa ``Building`` invece che a ogni classe, così gli edifici che non lo definiscono — ``mining_camp``, ``lumbermill``, ``mill``, ``market``, ``house`` — lo ereditavano tramite l'MRO dall'ultimo edificio elaborato (di solito ``aoe_castle``). La schermata degli attributi di una miniera mostrava quindi le "unità attaccabili del contenitore: archer_unit, peasant" del centro città.
- **Miglioramento**: due livelli. La causa radice è in ``CreatureAttributes.interpret``: un ``passenger_attack_types`` definito esplicitamente ora viene scritto nel dizionario ``d`` della classe stessa anziché su ``cls = Building``, così la copia per classe tramite ``type(name, (base,), v)`` ne è proprietaria. Come rinforzo, il livello di presentazione (``DisplayInterface._add_transport_container_attributes``) ora restituisce subito salvo che l'unità abbia davvero ``transport_capacity > 0``. I veri contenitori di trasporto (centro città, castello, torre di guardia) continuano a mostrare gli attributi.
- **Ambito**: ``soundrts/worldunit/world_attributes.py`` (causa radice), ``soundrts/attributes/display_interface.py`` (guarda di presentazione), ``soundrts/tests/test_transport_attributes_screen.py`` (2 test di regressione: gli edifici non trasportatori non mostrano nulla, i trasporti reali mostrano ancora tutto).

**Corretto: uno slot computer con un'unità non risolta veniva trattato come slot di fauna**

- **Problema**: ``computer_start_is_wildlife_only()`` raccoglieva le classi di unità risolvibili di uno slot ``computer_only`` e restituiva ``all(...)``. Quando la classe di unità dello slot era ancora un token stringa non risolto (come ``npc_dauphin`` / ``npc_baudricourt`` nella campagna), la lista raccolta era vuota — e ``all([])`` vale ``True`` in Python. Lo slot veniva quindi classificato come fauna, saltava ``init_alliance``, la sua alleanza restava ``None`` e ``relation_to`` continuava a restituire "neutral" o "enemy" — lo slot non poteva mai ricevere ``accept_from ally``.
- **Miglioramento**: un elenco ``unit_classes`` vuoto viene ora trattato esplicitamente come "non è uno slot di fauna confermato" e restituisce ``False``, così ``populate_map`` segue il normale percorso ``alliance = "ai"``.
- **Ambito**: ``soundrts/worldplayerbase/base.py``.

**Corretto: il calcolo della minaccia nemica (menace) poteva fallire con un giocatore non inizializzato**

- **Problema**: il calcolo di menace iterava su ``p.units`` per ogni giocatore nemico. Su alcuni percorsi un ``Player`` nemico non aveva ancora le unità inizializzate, quindi l'attributo mancava e il ciclo sollevava un'eccezione.
- **Miglioramento**: usare ``getattr(p, "units", None) or ()`` — la stessa forma difensiva già usata in ``worldplayercomputer.py``.
- **Ambito**: ``soundrts/worldplayerbase/perception.py``.

**Modificato: campagne AoE2 riequilibrate e rinominate secondo le missioni DE**

- **Joan of Arc**: i titoli dei capitoli 8802–8807 usano ora i nomi ufficiali delle missioni di AoE2 DE (An Unlikely Messiah, The Maid of Orleans, The Cleansing of the Loire, The Rising, The Siege of Paris, A Perfect Martyr) in tutte e 13 le lingue dell'interfaccia; il capitolo 4 ha recuperato il titolo di missione che gli mancava, ``8805`` (The Rising), invece di ripiegare sul numero di capitolo. Le tre righe di posizionamento di ``joan_relic`` usano ora l'ordine nativo del motore ``<oggetto> <quantità> <caselle…>``.
- **William Wallace**: risorse iniziali riequilibrate capitolo per capitolo (3: 100/200/500/0, 4: 250/200/450/200, 5: 500/400/500/400, 6: 500/500/500/500, 7: 200/200/800/200) così ogni lezione è giocabile e il capitolo dell'Età del Castello può davvero permettersi il castello. Il capitolo 5 ora si vince anche distruggendo la torre di guardia inglese, e i capitoli 5 e 7 dichiarano esplicitamente la vittoria insieme all'obiettivo completato.
- **Ambito**: ``mods/aoe2/single/Joan of Arc/4.txt``; ``mods/aoe2/single/Joan of Arc/ui*/tts.txt`` (13 lingue); ``mods/aoe2/single/William Wallace/{3,4,5,6,7}.txt``.

**Corretto: l'obiettivo primario 2 del capitolo 5 di Giovanna d'Arco era una battuta di cut_scene, non una missione**

- **Problema**: ``mods/aoe2/single/Joan of Arc/5.txt`` dichiarava ``(add_objective 2 8830)``, ma l'identificativo di testo ``8830`` è la riga di **cut_scene del capitolo 1** («Il Delfino legge la lettera e cade in ginocchio. La Francia risorgerà. La guerra per il regno è davvero iniziata, e Giovanna cavalca alla sua testa.»). L'elenco degli obiettivi su F9 mostrava quindi un frammento di narrazione invece di un obiettivo completabile. La causa radice era una collisione di identificativi: ``8830`` conteneva in origine il testo dell'obiettivo del capitolo 5 e in seguito fu riassegnato a una riga di cut_scene da ``_tools/update_ch1_tts.py``, mentre ``5.txt`` continuava a farvi riferimento.
- **Miglioramento**: le descrizioni degli obiettivi hanno ora identificativi propri e non sono mai condivise con i dialoghi di cut_scene. I tre obiettivi del capitolo 5 usano ``8856``-``8858`` («Prendi Meung-sur-Loire» / «Prendi Beaugency» / «Prendi Jallains»), corrispondenti alle tre città-ponte inglesi che il capitolo chiede di prendere; i vecchi obiettivi 1 e 3 usavano ``8829`` / ``8831``, che descrivono un altro insieme di traguardi («Distruggere l'avamposto inglese sulla bassa Loira» / «Distruggere ogni torre e castello inglese») e non corrispondevano al gioco reale. Gli identificativi degli obiettivi del capitolo 2 (``8839`` / ``8853``-``8855``) sono stati inoltre aggiunti a **tutte le 13 lingue dell'interfaccia**: prima esistevano solo in ``ui-zh/tts.txt``, così i giocatori di tutte le altre lingue leggevano gli obiettivi del capitolo 2 nel testo di riserva inglese.
- **Ambito**: ``mods/aoe2/single/Joan of Arc/5.txt`` (identificativi degli obiettivi cambiati in 8856-8858), ``mods/aoe2/single/Joan of Arc/ui*/tts.txt`` (testo degli obiettivi aggiunto per 13 lingue), ``soundrts/tests/test_joan_objective_tts_ids.py`` (nuovi test di regressione).

**Corretto: un detentore neutrale non avvia più il conto alla rovescia della vittoria**

- **Problema**: dopo che le tre reliquie erano state consegnate alla cattedrale di Reims, il giocatore computer neutrale (`Neutrale 1`) finiva con tutti gli oggetti di vittoria, così il motore lo trattava come schieramento vincente e annunciava "è iniziato il conto alla rovescia della vittoria di Neutrale 1, restano 16 minuti e 40 secondi". I neutrali della mappa e i computer di trigger delle campagne non sono partecipanti allo scontro e non devono vincere raccogliendo oggetti di vittoria.
- **Mejora**: `soundrts/world_inventory_victory.py` introduce `_holder_can_win` , che ora `controlling_team` consulta per ogni detentore prima di dichiarare un vincitore: i giocatori neutrali (`neutral`), gli NPC di campagna (`is_campaign_npc`) e i giocatori non umani sulle mappe di campagna vengono esclusi. I rivali computerizzati nelle mappe normali non ne risentono, così la vittoria per reliquie di AoE2 continua a funzionare lì.
- **Ambito**: `soundrts/world_inventory_victory.py` (nuova `_holder_can_win` , `controlling_team` corretto), `soundrts/tests/test_inventory_victory.py` (nuovi test di regressione).

**Aggiunto: progresso dinamico negli obiettivi di missione (`0/3` → `1/3` → `3/3`)**

- **Problema**: gli obiettivi erano una sola descrizione statica, senza modo di mostrare che una parte era già stata completata. L'obiettivo 1 del capitolo 4 di Giovanna d'Arco è "Consegna le tre reliquie alla cattedrale di Reims"; premendo F9 si vedeva solo la frase, senza sapere quante reliquie erano già state consegnate.
- **Mejora**: il motore cerca ora il trigger di completamento dietro a un obiettivo, riconosce le condizioni **di conteggio** e le valuta in tempo reale, aggiungendo il progresso come frammento di testo letterale dopo la descrizione dell'obiettivo. Le tre condizioni di conteggio riconosciute sono `npc_has_items` , `has_item` e `has_brought_item` ; un obiettivo ottiene il display del progresso appena l'azione di una condizione di conteggio contiene `objective_complete` . La lettura vocale di F9 e il testo narrativo dell'HUD si aggiornano insieme, e il progresso non richiede modifiche ad alcuna tabella di localizzazione statica. `Objective.progress` conserva inoltre un punto d'ingresso per impostare il progresso in modo esplicito.
- **Ambito**: `soundrts/worldplayerbase/triggers.py` (nuovi `objective_progress` e `_counting_progress` ), `soundrts/objective_announce.py` (nuovo `objective_progress_parts` ), `soundrts/worldplayerbase/base.py` (il campo `Objective.progress` ), `soundrts/tests/test_objective_progress.py` (nuovi test di regressione).

**Corretto: il capitolo 4 di Giovanna d'Arco registrava due obiettivi inesistenti**

- **Problema**: `mods/aoe2/single/Joan of Arc/4.txt` dichiarava `register_objective 1 2 3 4` , ma il capitolo ha solo due obiettivi principali, quindi il 3 e il 4 in eccesso lasciavano voci vuote nell'elenco degli obiettivi.
- **Mejora**: la dichiarazione diventa `register_objective 1 2` , in linea con i due obiettivi che esistono davvero nel capitolo; nella stessa mappa è stata corretta anche un riferimento `square_name` che puntava a un identificativo di testo inesistente.
- **Ambito**: `mods/aoe2/single/Joan of Arc/4.txt` .

**Cambiato: i set di architettura di AoE2 hanno finalmente i propri colori**

- **Problema**: il passaggio di arte ad alta risoluzione della linea 1.4.9 ha installato lo *stesso* sprite di prova in ogni directory ``mods/aoe2/ui/map/<set>/`` e ``mods/aoe2/ui/icons/<set>/``, così tutti e otto i set di architettura DE (europeo occidentale, europeo centrale, asiatico orientale, mediterraneo, asiatico centrale, sud-est asiatico, mesoamericano, africano) venivano disegnati in modo identico e le tavolozze di ``mods/aoe2/ui/architecture.txt`` non avevano alcun effetto visibile. Ogni giocatore vedeva un unico set d'arte blu e grigio, qualunque set di architettura la mappa richiedesse.
- **Miglioramento**: l'arte installato viene ora ricalibrato per set. Un nuovo strumento, ``tools/tint_aoe2_arch_sets.py``, ruota la tonalità dei pixel opachi verso il colore d'accento del set e ne ritocchi la saturazione, così ogni set di architettura si legge come il proprio schema di colori, conservando l'ombra e il dettaglio dell'arte reale di AoE2. Le tonalità obiettivo degli otto set sono distribuite sulla ruota dei colori, e il risultato è riproducibile: rieseguendo lo strumento sull'arte precedente al ricalibraggio si ottiene esattamente l'arte committato.
- **Ambito**: ``tools/tint_aoe2_arch_sets.py`` (nuovo strumento), ``mods/aoe2/ui/icons/<set>/*.png`` e ``mods/aoe2/ui/map/<set>/*.png`` (4496 file ricalibrati sugli otto set), ``soundrts/tests/test_aoe2_arch_set_art.py`` (nuovi test di regressione: gli otto set non sono più identici pixel per pixel e ognuno ha il proprio colore dominante).


1.5.1.4
-------

**Aggiunto: campo di regole ``research_cost_tech_discount`` (sconto sul costo di ricerca per tecnologia e per slot)**

- **Problema**: in 1.5.1.3 il motore aveva solo due granularità di costo di ricerca: (1) ``research_cost_discount <phase> <pct>`` — sconto globale per età che incide su **tutte** le ricerche (es. Cinesi feudale -5%); (2) ``research_cost_zero_slot <slot> <tech>…`` — azzera lo slot di risorsa indicato per le tecnologie indicate (es. tecnologie eco dei Vietnamiti). Per esprimere «Bulgaro: tecnologie del mulino -50% cibo» (solo ``horse_collar / heavy_plow / crop_rotation``, **solo** lo slot cibo 0, **non** legno/oro/pietra) si doveva usare un hack — scrivere ``research_cost 0 -50% 0`` e re-incapsulare con ``can_train`` — qualcosa di contorto e poco amichevole con le età.
- **Miglioramento**: aggiungere un nuovo campo di regole ``research_cost_tech_discount`` registrato come tupla di 4 ``(slot, pct, flat, [tech_names…])`` e accodato in coda a ``apply_research_cost_modifiers``: per ogni voce il cui ``tech_name`` (o un qualunque padre ``is_a``) il giocatore ricerca, moltiplica il costo nello ``slot`` indicato per ``1 + pct`` (``-50%`` ⇒ ×0,5) e **poi** sottrae ``flat``; è additivo col ``research_cost_zero_slot`` esistente. Formato: ``research_cost_tech_discount <slot> <pct> <flat> <tech>…``; può apparire in una qualunque catena ``on_phase``, in un ``def`` di ``upgrade``, o in un blocco ``def <race>`` di civiltà; ``pct`` accetta la stringa in stile ``-33%`` (``pct * 100`` analizzato da ``effect_bonus_parse``). **Non** collide con ``research_cost_discount`` (globale per età): entrambi si applicano indipendentemente, il costo finale è ``base × (1 + age_discount_pct) × (1 + tech_discount_pct) − zero_slot_value − tech_flat``.
- **Ambito**: ``soundrts/definitions.py`` (dichiarazione del campo, opzionale), ``soundrts/worldupgrade/effect_bonus_parse.py`` (lista ``_EXTRA_EFFECT_STATS`` + percorso di analisi ``is_effect_bonus_stat``), ``soundrts/worldupgrade/attribute_effects.py`` (``AttributeEffectsMixin`` analizza e scrive ``player.research_cost_tech_discount_entries``), ``soundrts/world_civ_bonuses.py`` (``apply_research_cost_modifiers`` consuma le voci); ``doc_src/src/zh/mod/modding.rst`` (aggiunta la documentazione del campo dopo la tabella dei campi ``on_phase`` + un esempio di ``def`` dei Bulgari); ``mods/aoe2/rules.txt`` (atterraggio nel blocco ``def bulgarians``: ``on_phase dark_age research_cost_tech_discount 0 -50% 0 horse_collar heavy_plow crop_rotation``).

**Aggiunto: altre 14 civiltà dell'AoE2 DE (Bulgari → Romani), completando il roster DE di 42**

- **Problema**: in 1.5.1.3 ``mods/aoe2/rules.txt`` conteneva 14 civiltà tardive del DE (Goti, Persiani, Slavi, Cumani, Unni, Coreani, Maya, Indostani, Spagnoli, Magiari, Polacchi, Italiani, Boemi, Turchi), che sommate alle 13 originali + Saraceni davano 28 civiltà; le restanti 14 civiltà del DE (Bulgari, Lituani, Tartari, Berberi, Etiopi, Khmer, Malesi, Birmani, Borgognoni, Siciliani, Armeni, Georgiani, Inca, Romani) avevano solo campi sparsi in ``res/rules.txt`` — senza blocchi ``def`` completi, senza unità uniche, senza tecnologie uniche, senza piani IA. Il blocco ``def`` dei Saraceni era presente fin da 1.5.1.0, ma in ``mods/aoe2/ai.txt`` mancavano tutti e 5 i ``def`` IA per difficoltà, per cui scegliere Saraceni ricadeva sull'IA predefinita.
- **Miglioramento**: in ``mods/aoe2/rules.txt`` completare le 14 civiltà (Bulgari / Lituani / Tartari / Berberi / Etiopi / Khmer / Malesi / Birmani / Borgognoni / Siciliani / Armeni / Georgiani / Inca / Romani) con blocchi ``def`` completi (edifici / unità / tecnologie / voce di fazione) secondo il design DE: bonus di ``on_phase`` (oscura / feudale / castello / imperiale / squadra), ``can_research``, ``can_train``, relazioni ``is_a``; il -50% cibo dei Mulini dei Bulgari atterra tramite il nuovo campo ``research_cost_tech_discount``. Sincronizzazione di ``mods/aoe2/ai.txt``: (1) eliminare il duplicato morto di 260 righe di ``incas + romans`` in coda; (2) aggiungere i 5 ``def`` IA completi ``saracens_beginner / intermediate / advanced / expert / nightmare`` (stile Britons, ``longbowman`` sostituito da ``mameluke``); (3) le 41 civiltà esistenti × 5 difficoltà = 205 ``def`` + 5 ``def`` dei Saraceni = 210 ``def`` tutti presenti. L'insieme ``_VIL`` di ``soundrts/tests/test_aoe2_ai_get_aliases.py`` passa da 5 nomi di villico a 19 (coprendo i 14 type-name di villico dedicato delle 21 civiltà con villico dedicato); il ``test_aoe2_ai_txt_dark_vil_targets_above_de_start`` che prima falliva ora è 10/10 verde.
- **Ambito**: ``mods/aoe2/rules.txt`` (14 blocchi ``def`` completi di civiltà + atterraggio di ``research_cost_tech_discount`` dei Mulini dei Bulgari), ``mods/aoe2/ai.txt`` (rimozione duplicato di 260 righe + aggiunta 5 difficoltà Saraceni), ``soundrts/tests/test_aoe2_ai_get_aliases.py`` (``_VIL`` 5→19), ``soundrts/world_civ_bonuses.py`` (``apply_research_cost_modifiers`` consuma ``research_cost_tech_discount_entries``), ``soundrts/worldupgrade/attribute_effects.py`` (percorso di analisi), ``soundrts/worldupgrade/effect_bonus_parse.py`` (dichiarazione campo ``_EXTRA_EFFECT_STATS``), ``doc_src/src/zh/mod/modding.rst`` (documentazione campo ``research_cost_tech_discount`` + esempio ``def`` Bulgari).

1.5.1.3
-------

**Aggiunto: 14 civiltà aggiunte tardi nell'AoE2 Definitive Edition**

- **Problema**: le 14 civiltà aggiunte più tardi nell'AoE2 DE (Goti, Persiani, Slavi, Cumani, Unni, Coreani, Maya, Indostani, Spagnoli, Magiari, Polacchi, Italiani, Boemi, Turchi) avevano in 1.5.1.2 solo campi sparsi in ``res/rules.txt`` — niente blocchi ``def`` completi, niente albero tecnologico, niente unità uniche, niente tecnologie uniche, niente voce di fazione. Chi le sceglieva in campagne stile DE o mappe casuali notava subito unità mancanti, tecnologie mancanti e voce muta.
- **Miglioramento**: in ``mods/aoe2/rules.txt`` si implementano completamente le 14 civiltà (38 blocchi ``def``: 14 identità di civiltà + 9 def condivisi di edifici/tecnologie) con tutti i bonus di ``on_phase`` (età oscura/feudale/castello/imperiale/squadra), ``can_research``, ``can_train``, ``is_a`` secondo il design DE. Le unità uniche (Huskarl, Elefante da Guerra, Boyar, Kipchak, Tarkhan, Carro da Guerra, Arciera Piumata, Conquistador, Huszar Magiar, Huszar Alato, Balestriere Genovese, Carro Hussita, Giannizzero) vivono in ``mods/aoe2/ui/style.txt`` come ``def <unit>`` + ``title 9014+``, pienamente allineate con il design delle 13 civiltà originali «unità + unità elite che condividono title 8000+». I villici adottano l'approccio «``def <civ>_villager`` def indipendente + ``title 8159`` etichetta condivisa di villico»: i ``def`` delle 14 civiltà danno ai riferimenti ``peasant <civ>_villager`` / ``on_phase`` di ``rules.txt`` il loro type_name, ma la lettura vocale usa uniformemente 8159 («villico»). ``mods/aoe2/ai.txt`` +2086 righe copre i piani IA delle 14 civiltà (allocazione villici, squadre militari, priorità di ricerca). I 13 ``ui-xx/tts.txt`` rispecchiano le introduzioni delle 14 civiltà (ID 8700-8713) e le etichette condivise di unità uniche / elite (ID 8334-8345).
- **Ambito**: ``mods/aoe2/rules.txt``, ``mods/aoe2/ai.txt``, ``mods/aoe2/ui/style.txt``, ``mods/aoe2/ui/tts.txt``, 13 file ``mods/aoe2/ui-xx/tts.txt``.

**Aggiunto: 5 nuovi campi guidati dalle regole (dal motore alla documentazione di modding)**

- **Problema**: in 1.5.1.2 il motore non aveva un punto d'ingresso regolato da regole per questi 5 meccanismi DE / tardivi: (1) stile Kipchak / Conquistador di DE «spara in movimento»; (2) unità di guardia DE che contrattaccano a vista (senza inseguire attraverso caselle); (3) tecnologia unica Cuman Mercenaries «costruisci un 2° Centro Città in Età Feudale»; (4) Huns Atheism «le reliquie non si perdono mai alla distruzione del monastero»; (5) bonus di ricompensa del carro commerciale DE (effetti di civiltà percentuali stile Via della Seta).
- **Miglioramento**: 5 nuovi campi, tutti con la catena completa «dichiarazione in ``definitions.py`` + consumatore nel motore + atterraggio in ``mods/aoe2/rules.txt`` + sincronizzazione in ``modding.rst``»:
    - ``can_fire_on_move`` (``int`` 0/1, predefinito 0): quando un'unità a distanza in ``MoveAction`` incontra un nemico entro ``rdg_range``, **non** si ferma a mirare; continua ad avvicinarsi mirando automaticamente al nemico più vicino in range. Implementato in ``world_movement.py`` (ramo collisione di movimento) + ``worldaction.py`` (nuovo ``_fire_on_move_if_applicable``). Lo usano Kipchak / Conquistador di DE.
    - ``agro_on_sight`` (``int`` 0/1, predefinito 1, in un ``def`` di unità): un'unità di guardia (``ai_mode == "guard"``) con ``formations 1`` che avvista un nemico prende ``_stand_ground_target()`` e poi ``_attack``, ma **non** insegue per conto proprio attraverso caselle; si conserva il percorso di contrattacco ``last_attacker``. Lo usano Goti / Teutoni di DE e altre civiltà «stai fermo al contatto». (Già documentato in 1.5.0.x modding.rst; questo rilascio lo riusa.)
    - ``allow_extra_town_center`` (``int`` 0/N, predefinito 0, in un ``def`` di ``upgrade``): dopo la ricerca, ``Upgrade.upgrade_player`` incrementa ``player.town_center_max`` di N (predefinito 1). Il futuro limite di costruzione del CC legge ``player.town_center_max``; predefinito 1 (invariato). Lo usa Cuman Mercenaries di DE.
    - ``relic_loss_immunity`` (``int`` 0/1, predefinito 0, in un ``def`` di ``upgrade``): dopo la ricerca, ``Upgrade.upgrade_player`` imposta ``player.relic_loss_immunity = 1``; il percorso di perdita del monastero in ``world_relic.py`` consulta questo flag e conserva le reliquie. Lo usa Huns Atheism di DE.
    - ``trade_reward_bonus_pct`` (``float``, percentuale, in un ``def`` di ``upgrade`` o catena ``on_phase``): ``attribute_effects.AttributeEffectsMixin`` lo analizza come lista ``player.trade_reward_bonus_pct`` (additiva) per giocatore, consultata al saldo del mercato / carro commerciale. Lo usano Italians Silk Road di DE ed effetti simili.
- **Ambito**: ``soundrts/definitions.py`` (dichiarazioni), ``soundrts/worldunit/world_movement.py``, ``soundrts/worldunit/world_ai_decision.py``, ``soundrts/worldaction.py``, ``soundrts/worldupgrade/base.py``, ``soundrts/worldupgrade/attribute_effects.py``, ``soundrts/worldupgrade/effect_bonus_parse.py``; ``doc_src/src/zh/mod/modding.rst`` (documentazione di 4 nuovi campi con 4 esempi ``def``); ``mods/aoe2/rules.txt`` (atterraggio dei campi delle 14 civiltà).

**Correzione: gli avvisi di apertura in modalità trattato «Trattato X minuti / Trattato in vigore, niente attacchi» venivano tagliati**

- **Problema**: in 1.5.1.2, ``srv_quit`` chiamava ``voice.silent_flush()`` all'uscita, e la semantica di ``silent_flush`` è «svuota la coda ma **non** attende che la voce rimanente finisca» — causando due bug visibili: (1) nelle aperture con modalità trattato, «Trattato 5 minuti / Trattato in vigore, niente attacchi» veniva silenziosamente inghiottito dal percorso di silent-flush subito dopo la voce di obiettivo/fazione, quindi i giocatori non sentivano mai l'avviso del trattato prima di entrare in partita; (2) quando i giocatori uscivano (salvando i progressi), anche l'avviso di «progresso salvato» veniva inghiottito, e la schermata delle statistiche che segue ``_record_stats`` arrivava al dispositivo audio proprio mentre il mondo si stava smontando, quindi l'ordine della voce risultava confuso.
- **Miglioramento**: (1) ``srv_quit`` ora usa ``voice.flush()`` (drena la coda sincronamente) prima di uscire, così l'avviso di «progresso salvato» termina nei flussi di uscita-con-salvataggio; (2) le aperture con modalità trattato in ``srv_start_game`` accodano sincronamente l'avviso di trattato ``TREATY + minutes + MINUTES + TREATY_ACTIVE`` e chiamano ``voice.flush(interruptible=True)`` dopo la voce di obiettivo/fazione ma prima dell'avvio di ``world.loop`` — il giocatore può premere un tasto qualsiasi per saltare ma di default sente l'annuncio completo di «Trattato X minuti, niente attacchi»; (3) dopo ``game._record_stats`` e prima di ``game.post_run()`` si chiama ``voice.flush()`` così l'ultimo segmento (voce di uscita-salvata o post-partita) termina prima che il mondo si smonti.
- **Ambito**: ``soundrts/clientgame/game_interface_base.py`` (percorsi ``srv_quit``, ``srv_start_game``, ``post_run``).

1.5.1.2
-------

**Cambio: Python aggiornato a 3.12.8 con un piccolo guadagno di prestazioni**

- **Problema**: la release era prima distribuita su Python 3.11.8. CPython 3.12 ha introdottenuto un interprete adattivo con specializzazione che riscalda i call site inline più caldi, il che si sposa bene con i loop per-tick più stretti di SoundRTS (perception, decisione IA, targeting). Restare sull'interprete 3.11 lasciava sul tavolo qualche punto percentuale, soprattutto sulle lunghe partite cw1 con ~1500 unità, dove p95 per tick e TPS con eserciti grandi erano già il collo di bottiglia.
- **Cambio**: il runtime Python supportato sale a 3.12.8. I build Windows e la CI puntano già a 3.12 (``.github/workflows/build-game.yml``); ``README.txt``, ``soundrts.bat`` e gli script MSVC sono allineati a 3.12. Il pacchetto cx_Freeze viene ricostruito su 3.12.8, così l'utente finale riceve il nuovo interprete senza un passaggio di installazione aggiuntivo. Sulla corsa headless cw1 di 20 minuti, la mediana per tick scende da ~44 ms (3.11.8) a ~41 ms (3.12.8) — circa il 7 % di miglioramento — e il p95 scende da ~135 ms a ~95 ms (~30 % di miglioramento). Il TPS con grandi eserciti a fine partita cresce di circa il 30 %. Nessuna modifica al codice; il guadagno viene dall'interprete stesso.
- **Ambito**: ``README.txt``, ``soundrts.bat``, ``build_msvc.cmd``, ``.github/workflows/build-game.yml`` e il pacchetto cx_Freeze di 1.5.1.2.


1.5.1.1
-------

**Cambio: il minimappa Ctrl+F2 non scatta più sulle mappe enormi**

- **Problema**: su mappe enormi come ``ms1000`` (1000×1000), aprire il minimappa con Ctrl+F2 faceva salire la media per tick da 9 ms a 635 ms (p95 fino a 1746 ms). ``cProfile`` ha individuato due punti caldi: ``clientgamegridview._display()`` iterava ``for xc in range(cols): for yc in range(rows)`` sull'intero milione di caselle a ogni frame (incluso ``grid[(xc,yc)]`` e un milione di chiamate a ``pygame.draw.rect`` per frame); e la chiave di cache del terreno in ``_draw_minimap`` conteneva ``len(obs)/len(before)``, per cui bastava che l'insieme della nebbia crescesse di una sola casella per tick per invalidare la cache e forzare la ricostruzione completa del milione di caselle.
- **Cambio**: il minimappa viene ora disegnato in due fasi. Lo strato base del terreno (che dipende solo da ``square.type_name`` + ``high_ground`` e non cambia mai dopo il caricamento della mappa) viene messo in cache in modo indipendente e ricostruito solo quando ``(cols, rows, cell)`` cambiano davvero. Lo strato della nebbia usa ``id(obs)/id(before)`` come chiave di snapshot: se il riferimento all'insieme non cambia, la superficie precedente viene riutilizzata, e solo quando ``update_perception`` sostituisce l'insieme (in pratica, ogni ~4 tick) il diff ``prev_obs ^ obs`` ridipinge solo le caselle il cui stato è effettivamente cambiato. Il ``_display()`` della mappa principale e il passaggio della griglia ora iterano solo l'intervallo ``xc/yc`` visibile nella camera corrente, invece di scansionare l'intera mappa. Su ``ms1000`` la media per tick di Ctrl+F2 scende da 635 ms a 3,5 ms (speedup ~180x); il p95 scende da 1746 ms a 5 ms. Nessuna regressione su ``ms500`` o ``cw1``.
- **Ambito**: ``soundrts/clientgamegridview.py`` (``_display``, ``_draw_minimap``, ``__init__``).


1.5.1.0
-------

**Cambio: I salvataggi su mappe enormi ora funzionano senza esaurire lo stack C**

- **Problema**: Il salvataggio usava ``cloudpickle`` per serializzare l'intero grafo di oggetti ``World``. Su mappe molto grandi (es. 500x500, 1000x1000), il grafo dei percorsi ``World.g``, le cache dei vicini ``Square.neighbors``, le catene di riferimento di combattimento ``last_attacker`` e i bucket ECS formavano decine di migliaia di livelli di ricorsione degli oggetti. La traversal depth-first di cloudpickle esauriva lo stack delle chiamate C, causando fallimenti del salvataggio o crash del programma.
- **Cambio**: Aggiunto ``soundrts/save_pickle.py``. Il modulo rimuove dall'``__getstate__`` gli indici ricostruibili e i riferimenti transitori (``World.g``, ``Square.neighbors``, ``last_attacker``, bucket ECS, ecc.), conservando solo i dati di stato essenziali del gioco. ``__setstate__`` ricostruisce tutto al caricamento. Ora le mappe 500x500 e 1000x1000 si salvano e caricano correttamente.
- **Ambito**: ``soundrts/save_pickle.py``; ``soundrts/worldroom.py``; ``soundrts/world/world_core.py``; ``soundrts/worldaction.py``; ``soundrts/worldplayerbase/base.py``; ``soundrts/tests/test_save_resume_pickle.py``.

**Cambio: le mappe enormi non collegano più inizio e fine come scorciatoia perimetrale**

- **Problema**: le mappe generate `ms200`, `ms500` e `ms1000` includevano voci di confine 1-based `(N, riga)` / `(col, N)` nelle loro righe `west_east_paths` / `south_north_paths`. Dopo la riscrittura 1-based a 0-based di `_normalize_square_token`, queste voci diventano `(N-1, riga)` e fanno scattare il ramo portal `cx+1 == nb_columns` in `_create_we_passage`, che le avvolge silenziosamente tornando a `(0, riga)`. Il risultato era un anello toroidale nascosto sul bordo: un giocatore poteva raggiungere l'angolo avversario in 1-2 passi camminando lungo il bordo, evitando ogni strozzatura al centro della mappa.
- **Cambio**: rimosse tutte le voci di confine `(N, riga)` / `(col, N)` / `(0, riga)` / `(col, 0)` dalle tre mappe. `tools/gen_ms500.py` ora usa `range(1, n)` per i corridoi principali (invece di `range(1, n+1)`) e scarta i rami secondari la cui ancora casuale cada sul confine 0 / N, così una nuova esecuzione con lo stesso seed non reintroduce il wrap. Le distanze minime tra gli angoli di partenza tornano ad essere "attraverso la mappa" (angoli adiacenti ~160 / 400 / 800 passi, diagonali ~320 / 800 / 1600), senza scorciatoia perimetrale.
- **Ambito**: `res/multi/ms200.txt`; `res/multi/ms500.txt`; `res/multi/ms1000.txt`; `tools/gen_ms500.py`; `soundrts/tests/test_ms_maps_no_wrap.py`.

**Cambio: Prestazioni del percorso caldo di percezione**

- **Problema**: ``_update_perception_and_memory`` ricostruiva incondizionatamente l'intero dizionario ``current_unit_positions`` e sovrascriveva ``_last_unit_positions`` ogni tick, anche quando nessuna unità si era mossa. Su mappe enormi come ``ms500`` la funzione viene chiamata decine di migliaia di volte al secondo, e l'allocazione e copia del dizionario sprecavano il budget del thread principale.
- **Cambio**: si calcola prima un fold aggregato (somma di ``pos_hash`` delle posizioni delle unità); il dizionario ``current_unit_positions`` viene allocato e popolato solo quando l'aggregato cambia rispetto al tick precedente. L'assegnazione ``self._last_unit_positions = current_unit_positions`` è protetta da ``position_changed``; i tick senza modifiche saltano del tutto l'assegnazione. Il tempo di wall-clock di ``_update_perception_and_memory`` cala nettamente su ms500 e mappe enormi simili.
- **Ambito**: ``soundrts/worldplayerbase/perception.py`` (``_update_perception_and_memory``, ``_last_unit_positions``, ``current_unit_positions``, ``position_changed``).


1.5.0.9
-------

**Cambio: Tab dà priorità alle carcasse degli animali nella casella**

- **Problema**: Dopo aver ucciso un animale, il ``food_carcass`` / ``food_livestock`` lasciato a terra è un deposito di cibo usa-e-getta, ma ``_priority`` ordinava per ``resource_id`` (oro → pietra → cibo). Quando la carcassa cadeva vicino a una miniera d'oro o di pietra, Tab la saltava al primo ciclo ed era scomodo da individuare.
- **Cambio**: Aggiunto un ramo per le carcasse in ``_priority`` tra pickup (0.25) / nemico (0.5) e gli altri depositi (≥1.0) con priorità fissa ``p = 0.75``. Tab ora atterra sulla carcassa di cibo indipendentemente da quali altri depositi condividono la casella.
- **Ambito**: `soundrts/clientgame/game_unit_control.py`; `soundrts/tests/test_tab_target_carcass_priority.py`.

1.5.0.8
-------

**Cambio: nessun attacco automatico dell'IA durante il trattato in nessuna modalità**

- **Problema**: ``AttackOrder.execute`` aveva già una porta per il trattato, ma le decisioni dell'IA (``_attack()``) e ``AttackAction.update()`` in corso potevano ancora emettere/continuare attacchi contro unità nemiche. Dopo aver corretto la modalità guardia, passando i contadini a inseguimento/difensiva/attacco, potevano ingaggiare e uccidere automaticamente i nemici durante il trattato.
- **Cambio**: Aggiunto un controllo ``treaty_until_time`` all'inizio sia di ``AttackActionMixin._attack()`` che di ``AttackAction.update()``. Le unità nemiche dei giocatori sono bloccate (con esenzione per ``is_wildlife_unit``) e gli ``AttackAction`` in corso sui nemici vengono completati. Tutte le modalità IA (guardia/inseguimento/difensiva/attacco) non possono più attaccare automaticamente i nemici durante il trattato.
- **Ambito**: ``soundrts/combat/attack_action.py``; ``soundrts/worldaction.py``.

**Cambio: la modalità difensiva non si ritira durante il trattato**

- **Problema**: La modalità difensiva fuggiva con un ordine ``go`` quando il bilancio era sfavorevole. Durante il trattato, l'avvicinarsi di un nemico non dovrebbe far ritirare automaticamente le nostre unità; ciò non corrisponde al design della modalità Treaty di AoE2 DE.
- **Cambio**: Aggiunta un'esenzione per il trattato nella condizione di ritiro in modalità difensiva in ``decide()``. Nessuna unità IA può fuggire da una minaccia mentre ``treaty_until_time`` è attivo.
- **Ambito**: ``soundrts/worldunit/world_ai_decision.py``.

1.5.0.7
-------

**Cambio: la fauna si può cacciare durante il trattato**

- **Problema**: La modalità Treaty di AoE2 DE consente la caccia, ma i controlli di ``treaty_until_time`` nelle cinque porte bloccavano gli ordini d'attacco, l'applicazione del danno, il danno AOE, il danno a bersaglio singolo e la selezione del bersaglio dell'IA, quindi durante il trattato non si potevano colpire i cervi.
- **Cambio**: Aggiunta un'esenzione di ``is_wildlife_unit`` a tutte e cinque le porte del trattato. In ``AttackOrder.execute``, ``receive_hit``, AOE, danno a bersaglio singolo e ``can_attack``, se l'attaccante o il bersaglio è fauna ``is_huntable`` / ``herdable``, l'azione è consentita. Gli attacchi veri giocatore-vs-giocatore restano bloccati.
- **Ambito**: ``worldorders/movement.py``; ``combat/damage_effects.py``; ``worldunit/world_status_update.py``; ``worldunit/world_ai_decision.py``; ``test_changelog_1422_treaty_coop.py``.

**Cambio: il pannello Ctrl+F2 mostra l'occupazione alleata**

- **Problema**: Il pannello informazioni casella (Ctrl+F2) mostrava l'occupazione di square-space delle unità proprie su una casella, ma non quella delle unità alleate. I giocatori non potevano capire, senza tentativi, perché una casella rifiutava i loro ordini: erano loro ad averla riempita, o un alleato?
- **Cambio**: Quando la casella consultata contiene unità alleate che consumano square-space, sotto la riga delle unità proprie viene aggiunta una riga extra ``Space (ally): X / Y``. La capacità (``Y``) è il ``square_space`` della casella; il conteggio (``X``) è la parte occupata dagli alleati (arrotondata per eccesso a unità intere). Le righe con occupazione alleata pari a zero vengono saltate per mantenere il pannello silenzioso nel caso comune. La riga è solo visiva: il TTS non la legge mai.
- **Ambito**: ``soundrts/clientgamegridview.py``.

**Cambio: il patrol annuncia "spazio insufficiente" quando le caselle di destinazione e d'uscita sono piene**

- **Problema**: ``_on_square_space_blocked`` scattava solo quando l'unità raggiungeva la casella di *destinazione* e la trovava piena. Su un percorso di pattuglia (es. 1 → 2 → 3 → 1), se l'unità si trovava già sulla casella di destinazione e una casella *adiacente* del percorso diventava piena, l'ordine rimaneva silenziosamente bloccato senza alcun annuncio, lasciando il giocatore a chiedersi perché l'unità si era fermata.
- **Cambio**: Aggiunto un secondo ramo a ``_on_square_space_blocked``: se l'unità è già sulla casella di destinazione e una qualsiasi ``new_place`` adiacente del percorso non ha abbastanza square-space, anche in questo caso l'ordine viene marcato come impossibile con ``not_enough_space`` e l'unità si ferma, con lo stesso limitatore di un solo annuncio (``_notified_square_space``). L'ordine continua a parlare una sola volta per ordine, indipendentemente da quante caselle sono bloccate.
- **Ambito**: ``soundrts/worldunit/world_movement.py``; ``soundrts/tests/test_unit_square_space.py``.

1.5.0.6
-------

**Cambio: il raggio della campana del villaggio è l’edificio cliccato**

- **Problema**: Suonare qualsiasi edificio ``town_bell`` univa il ``town_bell_range`` di tutte le campane. Suonare a1 mandava in b3 i villager solo nel raggio di due caselle di b3.
- **Cambio**: ``ring_town_bell`` misura ``town_bell_range`` solo dall’edificio cliccato (AoE2 usa ancora ``24`` metri come equivalente locale di circa 25 caselle). I lavoratori in quel raggio entrano nell’edificio presidiabile più vicino con spazio. ``workers_to_garrison`` richiede quell’edificio.
- **Ambito**: ``world_town_bell.py``; ``worldorders/immediate.py``; ``test_town_bell.py``; ``test_changelog_15.py``.

1.5.0.5
-------

**Cambio: percorso caldo senza finestra**

- **Problema**: Con molte IA, ``known_enemies`` scansionava ogni unità interna e chiamava ``container_visible_from_place`` per casella; l’esca del cinghiale, acqua/anfibio e ``can_reach`` si ricalcolavano a ogni turno; ``update`` reimportava ``VIRTUAL_TIME_INTERVAL``.
- **Cambio**: ``index_inside_units_visible_from_places`` indicizza per casella. ``known_enemies`` usa ``_enemy_inside_index``. Esca, trasporti acqua/aria e ``can_reach`` usano ``_play_memo_get``. Le mappe terrestri saltano operai d’acqua e sbarchi anfibi. ``menace_versus`` usa ``getattr``. ``VIRTUAL_TIME_INTERVAL`` è importato a livello di modulo.
- **Ambito**: ``open_container.py``; ``worldplayerbase/perception.py``; ``worldplayerbase/base.py``; ``save_pickle.py``; ``combat/targeting.py``; ``worldplayercomputer.py``; ``world/world_game.py``; ``worldunit/world_ai_decision.py``; ``test_attack_inside_chance.py``; ``test_ai_naval_skip.py``; ``test_changelog_15.py``.

**Cambio: AoE2 e le regole di base commentano lo space delle unità**

- **Problema**: Lo ``space`` di unità occupava capacità astratta per alleanza, così un grande esercito non stava in una casella.
- **Cambio**: Le righe ``space`` in ``mods/aoe2/rules.txt`` e ``res/rules.txt`` sono commentate come ``;space``. Se omesso, ``space`` resta ``0`` (nessuna occupazione astratta). Collisione fisica e slot di formazione restano invariati. Decommentare per ripristinare i limiti di capacità.
- **Ambito**: ``mods/aoe2/rules.txt``; ``res/rules.txt``; ``test_changelog_15.py``.

**Cambio: le invocazioni scadute non contano come caduti**

- **Problema**: Allo scadere di ``time_limit``, gli effetti chiamavano ``die()`` e contavano ``lost``. Le invocazioni normali usavano ``on_disappear``, ma ``lang_add_units`` le metteva comunque in ``produced``, così sopravvivenza e produzione nemica erano distorte dalle truppe temporanee.
- **Cambio**: Lo scadere ``on_disappear`` non aggiunge ``lost``; ``uncount_expired_unit_produced`` storna ``produced``. Anche il timeout degli effetti usa ``on_disappear``. La morte in combattimento conta ancora ``lost`` / ``killed``.
- **Ambito**: ``worldplayerstats.py``; ``worldunit/world_status_update.py``; ``worldunit/worldeffect.py``; ``worldunit/world_attributes.py``; ``worldunit/worldcreature.py``; ``test_score_breakdown.py``; ``test_changelog_15.py``; ``score-grading-system.rst`` e ``score-and-grades.rst`` in tutte e cinque le lingue.

1.5.0.4
-------

**Cambio: i campi di precisione diventano mdg_hit_rate / rdg_hit_rate**

- **Problema**: la precisione in rules era ``mdg_cover`` / ``rdg_cover`` (0 = 100%), facile da confondere con l’occultamento di terreno ``cover`` / ``cover_vs``.
- **Cambio**: Rinominati in ``mdg_hit_rate`` / ``rdg_hit_rate``, più ``*_hit_rate_vs``, ``*_hit_rate_on_terrain``, ``*_hit_rate_bonus``. Nessun alias ``*_cover``. Il ``cover`` / ``cover_vs`` di terreno non cambia. Gli id TTS restano ``MDG_COVER``; il ``msgid`` gettext diventa ``mdg_hit_rate_vs`` / ``*_hit_rate_on_terrain``.
- **Ambito**: ``combat/hit_miss.py``; ``definitions.py``; ``worldunit``; ``mods/aoe2/rules.txt``; ``i18n/tts.pot``; ``tts-*.po``; ``test_unit_vs_params_runtime.py``; ``test_changelog_15.py``; ``modding.rst`` in tutte e cinque le lingue.

**Cambio: i campi di schivata diventano mdg_dodge_rate / rdg_dodge_rate**

- **Problema**: la schivata in rules era ``mdg_dodge`` / ``rdg_dodge``, facile da confondere con i suoni di schivata in style ``mdg_dodge`` / ``rdg_dodge`` e il ``dodge_vs`` di terreno.
- **Cambio**: Rinominati in ``mdg_dodge_rate`` / ``rdg_dodge_rate``, più ``*_dodge_rate_vs``, ``*_dodge_rate_on_terrain``, ``*_dodge_rate_bonus``. Nessun alias di attributo. Il ``dodge_vs`` di terreno e i suoni di schivata in style non cambiano. Gli id TTS restano ``MDG_DODGE``; il ``msgid`` gettext diventa ``mdg_dodge_rate_vs`` / ``*_dodge_rate_on_terrain``.
- **Ambito**: ``combat/hit_miss.py``; ``definitions.py``; ``worldunit``; ``worldweapon.py``; ``i18n/tts.pot``; ``tts-*.po``; ``test_unit_vs_params_runtime.py``; ``test_changelog_15.py``; ``modding.rst`` in tutte e cinque le lingue.

**Cambio: i ranghi di formazione sono interamente nelle rules**

- **Problema**: i nomi dei ranghi erano fissi ``melee`` / ``ranged`` / ``siege``. La ricerca ``formation_rank_*``, il fallback per gittata, il fronte di combattimento e le etichette vocali non si potevano rinominare né aggiungere un quarto rango.
- **Cambio**: ``def parameters`` elenca i ranghi in ``formation_ranks`` (se omesso, i nomi si inferiscono dalle chiavi ``formation_rank_<nome>``). Ogni nome ha una tabella ``is_a`` ``formation_rank_<nome>``. Opzionali ``formation_default_rank``, ``formation_range_rank`` (quando ``rdg_range`` è maggiore di ``mdg_range``) e ``formation_front_rank``. Il fronte di combattimento usa il primo rango di ``ranks`` della formazione attuale. Un ``class formation`` senza ``ranks`` usa ``formation_ranks``. I nomi personalizzati usano ``title`` di style; ``melee`` / ``ranged`` / ``siege`` restano con TTS interno. Il mod AoE2 scrive esplicitamente ``formation_ranks melee ranged siege``.
- **Ambito**: ``world_formation.py``; ``definitions.py``; ``mods/aoe2/rules.txt``; ``test_world_formation.py``; ``test_changelog_15.py``; ``modding.rst`` in tutte e cinque le lingue.

1.5.0.3
-------

**Cambio: i bonus di formazione valgono solo arrivati allo slot**

- **Problema**: il cambio di formazione associava subito ``_formation_combat_spec``. Chi camminava ancora verso i nuovi slot usava già i nuovi ``mdg`` / ``speed`` e ``mdg_vs`` di formazione, quindi il bonus cambiava senza tempo di riordino.
- **Cambio**: ``formation_ranks_formed`` usa lo stesso raggio di arrivo del combattimento (``FORMATION_SLOT_ARRIVE_MM``, oppure ``radius + 50``, il maggiore). Flats, velocità e contrasti per nome di formazione solo sullo slot; non camminando. ``keep_pace`` resta durante il tragitto. Rompere i ranghi, inseguire e fuoco concentrato restano senza bonus.
- **Ambito**: ``world_formation.py``; ``worldunit/world_attributes.py``; ``worldunit/world_movement.py``; ``test_world_formation.py``; ``test_changelog_15.py``.

**Cambio: aggro del cinghiale ``agro_on_sight`` (AoE2 DE)**

- **Problema**: con ``formations 1``, ``guard`` è stai fermo e spara ai nemici a tiro. I cinghiali mordevano nella stessa casella senza essere colpiti, e i cinghiali vicini si univano.
- **Cambio**: intero di rules ``agro_on_sight`` (default ``1``). ``0`` salta ``formation_stand_ground`` / ``unit_agro_on_sight``, combatte solo ``last_attacker``, e ``_notify_units_in_place`` non condivide l’aggro con quell’unità. Cervo / pecora / cinghiale impostano ``agro_on_sight 0``; i predatori ``1`` o omettono. Dopo un colpo, ``pursue_attacker`` attira ancora al centro.
- **Ambito**: ``definitions.py``; ``world_formation.py``; ``worldunit/world_ai_decision.py``; ``worldunit/worldcreature.py``; ``res/rules.txt``; ``test_hunting.py``; ``test_world_formation.py``; ``test_changelog_15.py``.

**Cambio: mdg_vs–rdf_vs di formazione può contrastare un’altra formazione**

- **Problema**: ``mdg_vs`` / ``rdg_vs`` / ``mdf_vs`` / ``rdf_vs`` su ``class formation`` cercavano solo tipi di unità, quindi una linea non poteva contrastare un cuneo per formazione.
- **Cambio**: Con i ranghi tenuti, quelle chiavi vs coincidono anche con il nome ``class formation`` attuale dell’altro (es. ``formation_wedge``) e la forma (``cone`` / ``wedge`` / ``arc``, …). Il vs per tipo di unità e il vs di formazione si sommano; se coincidono più chiavi di forma, vale solo la più specifica (nome del tipo, poi alias, poi ``shape`` canonico). Si scrivono identificatori, non titoli tradotti. Nessun bonus se l’altro ha rotto i ranghi, insegue o fa fuoco concentrato. I quattro tipi AoE2 restano senza contrasti.
- **Ambito**: ``world_formation.py``; ``damage_calculation.py``; ``formation_detail.py``; ``test_world_formation.py``; ``test_changelog_15.py``.

1.5.0.2
-------

**Cambio: la durata del trattato allinea Age of Empires II DE, con opzione personalizzata**

- **Problema**: il trattato pre-partita offriva solo 0/5/10/15/20 minuti; 20 era troppo corto per le partite lente, e valori come 12 o 75 andavano arrotondati allo scaglione più vicino.
- **Cambio**: le scelte coincidono con AoE2 DE: ``TREATY_MINUTE_CHOICES`` sono passi di 5 minuti fino a 60, più 90. Sotto le preimpostazioni, «trattato personalizzato» accetta un intero da 5 a 90 (``parse_custom_treaty_minutes``); fuori intervallo o non intero: beep e ritorno al menu trattato; Esc annulla allo stesso modo. Il protocollo converte ancora i minuti in millisecondi; valori oltre 90 sono limitati a 90.
- **Ambito**: ``treaty.py``; ``clientservermenu.py``; ``clientmain.py``; ``randommap_menu.py``; ``game.py``; ``serverroom.py``; ``msgparts.py`` ``ENTER_TREATY_MINUTES``; ``test_changelog_1422_treaty_coop.py``; ``test_changelog_15.py``.

**Cambio: formazioni guidate dalle regole (class formation generico)**

- **Problema**: un gruppo militare selezionato si muoveva come unità sparse. Non c’erano linea / box / scalata / fianchi, né file da mischia, a distanza e d’assedio. Una geometria nuova fissata nel motore obbligherebbe a una patch per ogni tipo definito dal giocatore.
- **Cambio**: si attiva con ``formations 1`` in ``def parameters``. Il menu elenca ogni ``class formation`` delle regole (``formation_line`` / ``formation_box`` / ``formation_staggered`` / ``formation_flank`` del mod AoE2 sono esempi che un mod può cambiare o estendere). ``shape`` è cartesiano line / box / staggered / flank, o polare ``ring`` / ``arc`` (alias ``circle`` / ``round``, ``wedge`` / ``cone``). Un nome sconosciuto con ``radius`` / ``arc_span`` / ``rings`` usa comunque il packing polare, senza patch al motore. Distanze (``spacing``, ``rank_gap``, ``flank_gap``, ``radius``) in metri; ``arc_span`` in gradi. ``ranks`` è l’ordine delle file. ``formation_units`` e ``formation_rank_melee`` / ``formation_rank_ranged`` / ``formation_rank_siege`` usano ``is_a``; un’unità può anche avere ``use_formation 1`` o ``formation_rank``. Il ``go`` di gruppo scrive uno slot ``ZoomTarget`` per unità nel quadrato di destinazione, verso il movimento; ``keep_pace`` allinea il più lento. Il menu elenca solo i tipi nominati di ``set_formation`` (scegliere quello attuale riordina sul posto). ``cycle_formation`` resta fuori dal menu parlato e si può assegnare (predefinito ``CTRL SHIFT f``). Il mod AoE2 usa la linea di default.
- **Ambito**: ``world_formation.py``; ``worldorders/immediate.py``; ``definitions.py``; ``mods/aoe2/rules.txt``; ``hotkey_catalogs.py``; ``test_world_formation.py``.

**Cambio: mantenere i ranghi in stile Age of Empires II in combattimento**

- **Problema**: le formazioni mettevano gli slot solo sul ``go``. Le unità ``offensive`` poi lanciavano ciascuna un ``AttackAction`` sul bersaglio, così gli arcieri della fila dietro andavano in mischia e una linea combatteva come un mucchio. ``keep_pace`` impostava ``_formation_speed_cap`` ma il passo usava ``actual_speed`` senza tetto, così la cavalleria arrivava prima.
- **Cambio**: un ``attack`` di gruppo (o un movimento su un nemico) guarda la minaccia con la mischia davanti e distanza/assedio dietro (``apply_combat_formation``). Chi è a tiro spara sul posto; chi no cammina al proprio slot invece di ammucchiarsi su un bersaglio. ``chase`` continua ad avvicinarsi. ``actual_speed`` / ``current_speed`` applicano il tetto in lettura.
- **Ambito**: ``world_formation.py``; ``worldunit/world_movement.py``; ``worldunit/world_attributes.py``; ``combat/attack_action.py``; ``worldorders/movement.py``; ``test_formation_combat.py``; ``test_world_formation.py``.

**Cambio: formazioni più vicine a blocco, fuoco concentrato e stai fermo di AoE2**

- **Problema**: i ranghi non avevano un muro di collisione, così le unità attraversavano la linea nemica fino alla fila dietro. Cliccare un nemico specifico teneva gli slot invece di concentrarsi. Con le formazioni, ``guard`` non sparava a tiro né restava piantato: la formazione di combattimento spingeva ancora.
- **Cambio**: un nemico in formazione sul segmento di marcia è l’intercetto (``formation_blocker``). Il ``go`` di gruppo verso un quadrato tiene i ranghi; ``go`` / ``attack`` su un’unità chiama ``break_formation_hold`` e si concentra. L’``offensive`` inattivo all’ingaggio resta in riga. ``guard`` con ``formations 1`` è stai fermo: spara se ``_near_enough_to_aim``, non cammina.
- **Ambito**: ``world_formation.py``; ``worldunit/world_movement.py``; ``worldunit/world_ai_decision.py``; ``worldorders/movement.py``; ``test_world_formation.py``; ``test_formation_combat.py``.

**Cambio: cambiare formazione con tutto l’esercito selezionato riordina in ogni quadrato**

- **Problema**: dopo Ctrl+S, scegliere linea (o un altro tipo) eseguiva ``apply_idle_rearrange`` intorno al baricentro dell’esercito, così unità su quadrati lontani camminavano in un solo quadrato.
- **Cambio**: nel riordino le unità inattive si raggruppano per il quadrato in cui stanno (``_units_grouped_by_place``). Ogni quadrato si allinea sul posto; gli altri restano. Le unità già in ``go`` si raggruppano per destinazione, così le marce verso quadrati diversi non si fondono.
- **Ambito**: ``world_formation.py``; ``test_world_formation.py``.

**Cambio: class formation può impostare stats di combattimento e speed (assoluti o percentuali)**

- **Problema**: le formazioni erano solo disposizione, senza scambio di danno/armatura da mischia o a distanza né di velocità. ``mdg 2`` / ``speed -1.5`` assoluti danno gli stessi punti a fanteria e cavalleria.
- **Cambio**: ``class formation`` può impostare ``mdg`` / ``rdg`` / ``mdf`` / ``rdf`` e ``mdg_vs`` / ``rdg_vs`` / ``mdf_vs`` / ``rdf_vs``, più ``speed`` (può essere negativo). Valori assoluti come ``mdg 2`` e ``speed -1.5``, o percentuali come ``mdg 20%`` e ``speed -30%`` della stat di quell’unità. Si applicano solo tenendo gli slot (``speed`` dopo il tetto ``keep_pace``, su ``actual_speed``); si perdono con ``break_formation_hold`` / fuoco concentrato. Default 0.
- **Ambito**: ``world_formation.py``; ``combat/damage_calculation.py``; ``worldunit/world_attributes.py``; ``test_world_formation.py``.

**Cambio: Alt+V mostra tipi di formazione ed effetti**

- **Problema**: la schermata proprietà non elencava la formazione attuale, i tipi disponibili né forma ed effetti di combattimento/velocità di ``class formation``.
- **Cambio**: le unità che possono formare mostrano la formazione attuale, le formazioni disponibili (sinistra/destra, Invio per i dettagli) e la fila dell’unità. Il dettaglio elenca forma, spaziatura, tenere il passo, e bonus come ``mdg`` / ``speed`` (assoluti o percentuali).
- **Ambito**: ``formation_detail.py``; ``AVAILABLE_FORMATIONS``; ``class formation``; ``test_formation_attributes_ui.py``.

**Cambio: i bonus HP per età alzano anche la vita attuale**

- **Problema**: ``on_phase feudal_age hp_max 20% cavalry`` dei Franchi alzava solo il tetto. Un esploratore 45/45 diventava 45/54 al Feudale; la cavalleria nuova nasceva uguale.
- **Cambio**: i bonus HP di civ usano ``hp 20% cavalry`` (come Bloodlines ``effect bonus hp 20`` e Grande Muraglia ``hp 30%``): massimo e attuale crescono dello stesso delta. Esploratore pieno 45/45 → 54/54. Stesso per esploratori mongoli, fanteria vichinga, arcieri vietnamiti, navi portoghesi e pescherecci giapponesi.
- **Ambito**: ``mods/aoe2/rules.txt``; ``test_hp_max_bonus_current_hp.py``.

1.5.0.1
-------

**Cambio: variabili dei trigger, if/else, cicli e trigger ripetibili**

- **Problema**: i trigger di campagna scattavano una sola volta; ``if`` / ``do`` non bastavano per contatori e ondate ramificate. Senza un secondo linguaggio, gli autori dovevano spezzare molte righe ``trigger``.
- **Cambio**: variabili intere ``set_var`` / ``add_var`` / ``var`` (giocatore) e ``set_global`` / ``add_global`` / ``global`` (mondo). ``or``, ``true``, ``false``; ``repeat N``, ``while`` (``trigger_loop_limit``, default 32). ``trigger … repeat`` scatta sul fronte di salita; ``repeat 30`` è il cooldown in secondi. Le parole chiave ``on_death_add_var`` e lo skill ``effect add_var`` scrivono le stesse variabili.
- **Ambito**: ``trigger_script.py``; ``worldplayerbase/triggers.py``; ``world/world_map.py``; ``worldskill.py``; ``definitions.py``; ``test_trigger_script.py``.

**Cambio: lo schema tasti classico è il predefinito**

- **Problema**: Opzioni → Schema tasti attivava di default la modalità a livelli; molti giocatori preferiscono il classico a file singolo.
- **Cambio**: ``layered_hotkeys`` di default è ``0`` (classico); anche i mod senza override. La modalità a livelli (``1``) resta in Opzioni.
- **Ambito**: ``config.py``; ``hotkey_editor.py``; ``user/SoundRTS.ini``.

1.5
---

**Problema: l’avviso animale selvatico non era allineato a DE**

- **Problema**: ``attack_warning_wild_animal`` era sull’``alert`` di cervo / pecora / cinghiale. Il motore riproduce l’``alert`` della **vittima** quando la tua unità è ferita, quindi un cinghiale che morde un villager usava ``attack_warning_general``.
- **Cambio**: lo style della vittima può impostare ``alert_<tipo attaccante>``, percorrendo l’``is_a`` dell’attaccante (dal più specifico). AoE2: ``def animal``, cinghiale / cervo / pecora ``is_a animal``, contadino ``alert_animal attack_warning_wild_animal``; valgono anche ``alert_boar`` / ``alert_wolf``. I villager delle civ ``is_a peasant`` lo ereditano. Gli edifici restano su ``alert`` (``attack_warning_base``). Il cooldown di 10 s non cambia.
- **Ambito**: ``clientgameentity/combat.py``; ``mods/aoe2/ui/style.txt``; ``test_wild_attack_alert.py``.

**Cambio: razzo di segnalazione con tasto, voce e nome / suono dalle regole**

- **Problema**: dopo l’overlay AoE2, ``CTRL+SHIFT+N`` non faceva nulla e gli schemi non avevano ``flare``. Solo ``parameters.signal_flare`` panoramico non diceva la casella. Nome e suono erano fissi, così altri mod non potevano spegnerlo né cambiarli.
- **Cambio**: si attiva con ``signal_flare 1`` in ``rules.txt`` ``def parameters``. Nello style, ``parameters.signal_flare`` è l’effetto; ``signal_flare_title`` è il nome (TTS ``SIGNAL_FLARE`` / 5842 di default). Gli alleati sentono «razzo di segnalazione a <casella>» (se lo lancia un altro, il nome viene prima). AoE2 a strati / classico / RPG lega ``CTRL SHIFT n: flare``; in mappa resta ``N``. Gli schemi lo elencano solo se è attivo.
- **Ambito**: ``flare_announce.py``; ``hotkey_editor.py``; ``hotkey_catalogs.py``; ``mods/aoe2/rules.txt``; ``mods/aoe2/ui/style.txt``; ``mods/aoe2/ui/*_bindings.txt``; ``test_flare_announce.py``; ``test_changelog_15.py``.

**Problema: unità senza zaino sentivano «zaino vuoto» / «equipaggiamento vuoto»**

- **Problema**: senza ``inventory_capacity`` non c’è zaino né barra equipaggiamento. ``F3`` a strati o ``Shift+V`` classico diceva comunque «zaino vuoto».
- **Cambio**: se ``inventory_capacity`` è 0 (predefinito se omesso), solo un beep; non apre le schermate né dice ``EMPTY_BACKPACK`` / equipaggiamento vuoto. Con capacità e borsa vuota quegli avvisi restano.
- **Ambito**: ``attributes/inventory_screen.py`` ``unit_has_inventory``; ``equipment_screen.py``; ``game_gear_hud.py``; ``test_inventory_backpack.py``.

1.4.9.9
---------

**Problema: avanzando era non si sentiva age_advance**

- **Problema**: il pacchetto AoE2 teneva ``age_advance.mp3`` in ``ui/music/``. L’avanzamento era usa la cache SFX di ``upgrade_complete``, che prima indicizzava solo ``.ogg`` sotto ``ui/`` e non trattava ``ui/music/`` come SFX brevi, quindi la fanfara era muta.
- **Cambio**: la cache SFX indicizza ``.ogg`` / ``.wav`` (``.ogg`` vince sullo stesso stem) e salta ancora ``ui/music/`` (BGM in loop, mp3 consentito). Gli SFX brevi stanno in ``ui/sounds/``. ``age_advance`` e ``wolf`` sono in ``.ogg``. ``upgrade_complete age_advance`` del centro città non cambia.
- **Ambito**: ``sound_cache.py``; ``mods/aoe2/ui/sounds/age_advance.ogg``; ``test_ui_sfx_stem.py``; ``test_changelog_1499.py``.

1.4.9.8
---------

**Cambio: campana del villaggio guidata dalle regole**

- **Problema**: i centri città AoE2 possono far entrare i villager vicini negli edifici e poi rimandarli al lavoro. Il motore non aveva quell’ordine, quindi ``town_bell1`` / ``town_bell2`` non avevano dove suonare.
- **Cambio**: gli edifici con ``town_bell 1`` ottengono suona / torna al lavoro. Il raggio è in metri euclidei (``town_bell_range``, mm PRECISION; ``0`` = tutta la mappa), non BFS per caselle. Di default chiama i lavoratori di terra (non le navi); ``town_bell_units`` filtra i tipi. Il primo suono manda i vicini nell’edificio presidiabile più vicino con spazio e salva gli ordini; anche i villager già dentro vengono marcati. Il secondo fa uscire quei villager e ripristina raccolta/costruzione (i soldati presidiati a mano restano). Dopo aver caricato i villager nel centro città puoi ancora suonare; Torna al lavoro li fa uscire. I centri città AoE2 usano ``24`` metri (circa due caselle). SFX: ``town_bell1`` / ``town_bell2``.
- **Ambito**: ``world_town_bell.py``; ``worldorders/immediate.py``; ``definitions.py``; ``worldunit/worldcreature.py``; ``mods/aoe2/rules.txt``; ``test_town_bell.py``.

**Cambio: SFX di sconfitta altrui, diplomazia, obiettivi, razzo, punto di raccolta e popolazione piena**

- **Problema**: ``playerdefeated``, ``diplomacy_change``, ``objective_change``, ``signal_flare``, ``gather_point`` e ``population_limit`` non avevano eventi. La popolazione piena usava ancora ``error``.
- **Cambio**: se un altro giocatore si ritira o viene eliminato, suona ``parameters.player_defeated`` (la tua vittoria/sconfitta resta ``victory`` / ``defeat``). Formare o rompere un’alleanza suona ``diplomacy_change``. Aggiungere, completare o abbandonare un obiettivo suona ``objective_change``. ``CTRL+SHIFT+N`` sulla casella attuale (``N`` in esplorazione mappa) avvisa gli alleati. Impostare il punto di raccolta suona ``rallying_point`` (AoE2: ``gather_point``). Popolazione piena suona ``population_limit``. Ogni mod li mappa in ``parameters`` di ``style``; non collidono con il pacchetto res.
- **Ambito**: ``worldplayerbase``; ``clientgame``; ``mods/aoe2/ui/style.txt``; ``test_changelog_1498.py``.

1.4.9.7
---------

**Cambio: i contadini volanti contano ancora come lavoratori terrestri**

- **Problema**: le ``fee`` elementali di CrazyMod volano. Il computer metteva in ``_workers`` solo i contadini a terra, prendeva il primo villager terrestre delle regole (``serf``) come lavoratore principale e ``get`` ricorreva su ``keep`` / ``castle``, registrando ``AI has trouble getting: 1 ['castle']``.
- **Cambio**: i lavoratori dell’economia terrestre includono contadini a terra e volanti; le barche restano escluse. Senza contadini vivi, si preferisce il tipo che un municipio posseduto può addestrare.
- **Ambito**: ``worldplayercomputer.py`` ``is_land_economy_worker`` / ``_primary_worker_type_name``; ``test_crazymod_pra1_ai.py``.

**Cambio: il computer addestra ancora dopo che l’edificio di produzione attuale è pronto**

- **Problema**: con la torre di terra finita, il computer bloccava ``get elemental_de_terre`` per sempre per un ``tour_du_feu`` su una riga successiva; la torre restava inattiva e le scorte si accumulavano.
- **Cambio**: la riserva totale oro/legno vale solo se la riga ``get`` corrente deve ancora piazzare un edificio di produzione (assedio AoE2 sulla stessa riga). Gli edifici delle righe successive rinviano un addestramento solo se quell’unità spenderebbe la scorta.
- **Ambito**: ``worldplayercomputer.py`` ``_current_get_line_has_unpaid_production_building`` / ``_defer_plan_get_token``; ``test_crazymod_pra1_ai.py``.

**Cambio: il teletrasporto non crasha se gli alleati sono già a destinazione**

- **Problema**: ``a_passe_muraille`` (``effect teleportation``) chiamava ``move_to(dest, None, None)`` sugli alleati vicini. Chi era già nella casella faceva ``None - int`` nel calcolo della carica e l’abilità intera falliva.
- **Cambio**: stesso riquadro con coordinate ``None``: niente calcolo della carica. Il teletrasporto salta le unità già a destinazione.
- **Ambito**: ``worldunit/worldcreature.py`` ``move_to``; ``worldskill.py`` ``_execute_teleportation``; ``test_teleport_skill.py``.

**Cambio: una sconfitta in singolo non logga più un falso avviso di admin**

- **Problema**: dopo una sconfitta in singolo il giocatore locale esce da ``world.players`` (o ``client.player`` viene azzerato). Il successivo ``is_admin`` falliva e registrava ``couldn't be sure if this client is the admin of the game``.
- **Cambio**: se il giocatore non c’è o la lista è vuota, si tratta come admin e non si avvisa.
- **Ambito**: ``clientgame/game_interface_base.py`` ``is_admin``; ``test_is_admin_after_defeat.py``.

**Cambio: la conversione dei monaci AoE2 tira a intervalli (regole)**

- **Problema**: a fine canale la conversione riusciva sempre; mancavano riscaldamento, fallimenti per intervallo in stile Definitive Edition e successo garantito al massimo.
- **Cambio**: se l’abilità ha ``conversion_interval``, ogni intervallo tira ``conversion_chance`` dopo ``conversion_min_intervals``. Un fallimento continua il canto (``conversion_miss``). A ``conversion_max_intervals`` il successo è certo salvo ``conversion_fail_at_max 1`` (allora ``conversion_fail``). Il bersaglio può cambiare intervalli, probabilità e resistenza; Fede e il bonus di squadra teutonico aggiungono intervalli. Senza ``conversion_interval`` si ha ancora successo a fine canale.
- **Ambito**: ``world_conversion.py`` ``conversion_roll_params`` / ``conversion_roll_after_interval``; ``worldorders/skills.py``; ``mods/aoe2/rules.txt``; ``test_conversion_interval_roll.py``.

**Cambio: nei mod multi-razza il computer non insegue più il municipio di un’altra razza**

- **Problema**: le operaie insetto di CrazyMod (``ouvriere_marcheuse``) non hanno ``can_build`` (gli edifici arrivano dalle abilità dell’incubatrice). Il computer univa le liste di tutti i villager, andava verso ``elevage`` / ``mairie`` tecnici e registrava ``AI has trouble getting: 1 ['point_de_depart', 'townhall', 'travailleur']``.
- **Cambio**: con lavoratori vivi conta solo il loro ``can_build`` (anche se vuoto). Senza lavoratori, solo il ``peasant`` della tabella fazione; non si scandagliano tutte le razze.
- **Ambito**: ``worldplayercomputer.py`` ``_worker_buildable_type_names`` / ``_faction_peasant_type_name``; ``test_crazymod_pra1_ai.py``.


1.4.9.6
---------

**Cambio: gli script dell’IA possono usare un cervello adattivo**

- **Problema**: il computer eseguiva solo le righe ``get`` dall’alto in basso; vedere i cavalieri non faceva addestrare prima i contro; gli autori non potevano ramificare lo script in base all’esplorazione.
- **Cambio**: ``brain plan|adaptive``. ``adaptive`` completa comunque tutti i token della riga ``get`` corrente, ma addestra prima i contatori ``mdg_vs`` / ``rdg_vs`` migliori contro i nemici esplorati. Nuovi salti: ``if_enemy`` / ``if_not_enemy`` / ``if_attacked``. Expert e nightmare vanilla usano ``brain adaptive``. Da beginner ad advanced restano su ``plan``.
- **Ambito**: ``soundrts/ai_brain.py``; ``worldplayercomputer.py`` ``_follow_plan``; ``res/ai.txt``; ``mod/aimaking.rst``.

**Cambio: il cervello adattivo inserisce un contro addestrabile; expert attivo di default**

- **Problema**: ``adaptive`` poteva solo riordinare i tipi già scritti sulla riga ``get``. Il feudale expert AoE2 è militia + arcieri, vedere cavalleria non aggiungeva lancieri; la maggior parte dei mod expert non imposta ``brain adaptive``.
- **Cambio**: Su una riga ``get`` militare, aggiunge al massimo un tipo extra da ``can_train`` degli addestratori posseduti che contrasta i combattenti esplorati (non sulle aperture solo contadini). Expert e nightmare diventano ``adaptive`` in ``set_ai``; lo script può ancora ``brain plan``. Expert/nightmare vanilla di ``res/ai.txt`` saltano con ``if_attacked`` / ``if_enemy dragon|flyingmachine|knight`` dopo la prima ondata.
- **Ambito**: ``soundrts/ai_brain.py`` ``inject_counter_pairs``; ``worldplayercomputer.py`` ``set_ai`` / ``_follow_plan``; ``res/ai.txt``; ``mod/aimaking.rst``.

**Cambio: il cervello adattivo sceglie la mano in base all’utilità**

- **Problema**: Anche con ``adaptive``, ogni tick seguiva lo script, spingeva gli attacchi e cliccava l’età insieme; un raid in casa poteva ancora ``constant_attacks`` verso l’esterno, e con pochi contadini si addestrava prima l’esercito.
- **Cambio**: ``adaptive`` / ``utility`` assegna un punteggio a difesa, età, eco, produzione e attacco ogni tick e usa solo quella mano (la raccolta non cambia). Raid o nemici sulla casella del municipio difendono; mettere da parte per l’età resta in casa e clicca l’età; pochi contadini danno priorità all’eco. ``brain plan`` usa ancora tutte le mani.
- **Ambito**: ``soundrts/ai_brain.py`` ``choose_utility_goal``; ``worldplayercomputer.py`` ``_play_body``; ``mod/aimaking.rst``.

**Cambio: il computer divide gli attacchi solo se il secondo fronte batte ancora il ratio**

- **Problema**: L’attacco mandava tutto il gruppo inattivo sulla prima casella ordinata e tornava, così una seconda minaccia restava scoperta; spezzare a caso lasciava entrambi i fronti sotto ``attack_ratio``.
- **Cambio**: ``assign_attack_groups`` apre un fronte solo se la sua minaccia è strettamente maggiore di quella nemica × ``attack_ratio``. Ciò che non copre un altro fronte torna al primo. Al massimo due fronti. Un’unità non va in due posti.
- **Ambito**: ``soundrts/ai_brain.py`` ``assign_attack_groups``; ``worldplayercomputer.py`` ``_eventually_attack``; ``test_ai_attack_split.py``.

**Cambio: il computer sceglie la mano del tick con un albero selettore**

- **Problema**: i punteggi di utilità erano cinque numeri e un massimo, così la priorità difesa/eco iniziale era difficile da leggere e da estendere con passi ordinati.
- **Cambio**: ``tick_behavior_tree`` è un selettore fisso: raid o nemico sulla casella del municipio → difesa; meno di 6 contadini → eco; accantonare per l’età → età; sotto il target di contadini → eco; ``constant_attacks`` con nemici noti → attacco; altrimenti produzione. ``brain tree`` condivide l’albero con ``adaptive``. La raccolta non cambia.
- **Ambito**: ``soundrts/ai_brain.py`` ``BEHAVIOR_TREE``; ``worldplayercomputer.py`` ``brain``; ``mod/aimaking.rst``.

**Cambio: gli attacchi lasciano prima una guarnigione a casa**

- **Problema**: Dopo Attacco, i combattenti inattivi andavano prima sulla casella nemica con più minaccia. Una casa quieta (minaccia 0) restava ultima, gli avanzi finivano nel raid e la base si svuotava. Difendi scattava solo dopo un raid già percepito.
- **Cambio**: ``peel_home_guard`` stacca un gruppo a casa se ci sono municipi. La guardia deve superare la minaccia nemica in casa × ``attack_ratio`` (a casa quieta resta 1 unità con minaccia > 0). Se l’esercito non tiene casa, tutti restano e non c’è raid. Con guardia, al massimo un fronte di raid (casa + raid = due destinazioni); gli avanzi del raid tornano al raid, non alla guardia.
- **Ambito**: ``soundrts/ai_brain.py`` ``peel_home_guard`` / ``assign_attack_groups_with_home``; ``worldplayercomputer.py`` ``_home_base_places`` / ``_eventually_attack``; ``test_ai_attack_split.py``.

**Cambio: la sentinella di casa non viene sostituita da una recluta al tick dopo**

- **Problema**: la guarnigione riassegnava gli inattivi per id ogni tick. Una recluta nuova con id più basso diventava sentinella e chi era già sul municipio usciva, lasciando casa vuota finché la recluta non tornava.
- **Cambio**: ``_sticky_guard_order`` tiene prima chi è già in casa o ci sta andando, poi gli ``_home_guard_ids`` del tick precedente, poi gli altri. I di più in casa possono ancora uscire quando casa è coperta.
- **Ambito**: ``soundrts/ai_brain.py`` ``_sticky_guard_order`` / ``peel_home_guard``; ``worldplayercomputer.py`` ``_home_guard_ids``; ``test_ai_attack_split.py``.

**Cambio: il cervello adattivo esplora prima di addestrare l’esercito**

- **Problema**: l’albero poteva eseguire ``get`` militare prima di vedere un combattente nemico. L’iniezione di contro e ``if_enemy`` servono lo scout; gli esploratori uscivano già ogni tick, ma la produzione non aspettava.
- **Cambio**: Dopo 6 contadini, se non c’è un nemico da combattimento noto, il selettore usa ``scout``: continua l’eco e manda l’esploratore, non esegue il ``get`` dello script e non attacca. Dopo un avvistamento, o ``SCOUT_THEN_PRODUCE_MS`` (60 s), torna a eco / attacco / produzione. Difesa, eco iniziale ed età restano prima.
- **Ambito**: ``soundrts/ai_brain.py`` ``_tree_scout`` / ``SCOUT_THEN_PRODUCE_MS``; ``worldplayercomputer.py`` ``_scout_sequence_started`` / ``_play_body``; ``mod/aimaking.rst``.

**Cambio: gli script expert/nightmare AoE2 saltano in base all’esplorazione**

- **Problema**: il motore aveva già ``if_enemy`` / ``if_attacked`` e expert/nightmare vanilla di ``res/ai.txt`` li usavano; ``mods/aoe2/ai.txt`` restava una sola linea per età, vedere cavalleria o arcieri non cambiava il feudale.
- **Cambio**: Per ogni civ, expert e nightmare, dopo il primo ``attack`` feudale: ``if_attacked`` fa torri di avvistamento e lance; ``if_enemy cavalry`` addestra lance; ``if_enemy archer_unit`` addestra schermagliatori. Poi rientrano nella riga di Castello. Da beginner ad advanced restano lineari.
- **Ambito**: ``mods/aoe2/ai.txt``; ``mod/aimaking.rst``.

1.4.9.5
---------

**Cambio: l’esplorazione automatica non è più un ordine imperativo**

- **Problema**: segnare l’esplorazione come testa di coda imperativa faceva sì che un movimento o un attacco normale restasse in coda e non partisse; andava contro «riprendi da fermo».
- **Cambio**: ``AutoExploreOrder`` non è imperativo; gli altri ordini subentrano subito. Il flag ``auto_explore`` resta acceso; ``decide()`` riassegna l’esplorazione da fermo. L’IA continua a fare stop prima della requisizione.
- **Ambito**: ``worldorders/computer.py``; commenti della coda.

**Cambio: Invio per esplorazione automatica normale, Ctrl+Invio per imperativa**

- **Problema**: dopo che l’esplorazione ha smesso di essere imperativa, non si poteva più far continuare un esploratore finché non arrivava un altro ordine.
- **Cambio**: Invio su abilita auto-esplorazione avvia l’esplorazione normale (sostituita subito; riprende da fermo). Ctrl+Invio avvia l’esplorazione imperativa (gli ordini normali restano in coda finché stop, disattiva o un altro ordine imperativo). Il reinvio da fermo conserva la modalità (``auto_explore_imperative``).
- **Ambito**: ``enable_auto_explore`` / ``disable_auto_explore``; reinvio in ``decide()``; coda ordini.

**Correzione: Auto Scout aoe2 sulle linee esploratore/aquila, non sui Mangudai**

- **Problema**: la linea aquila non aveva Auto Scout; i Mangudai lo avevano per errore.
- **Cambio**: linea ``eagle_scout`` (compresa l’aquila azteca in età oscura) ``can_auto_explore 1``; ``mangudai`` ``can_auto_explore 0``. La linea cavalleria esploratrice è invariata. Questo mod non ha Camel Scout; i cammelli restano senza.
- **Ambito**: ``mods/aoe2/rules.txt``.

**Correzione: franchi/britanni aoe2 avevano i potenziamenti da arcieri nella stalla**

- **Problema**: balestriere, arbalestere, schermagliatore d’élite (e un arciere a cavallo pesante di troppo) comparivano in ``can_research`` della stalla; l’elenco del campo di tiro era vuoto.
- **Cambio**: riportati al campo di tiro; la stalla tiene allevamento e la linea di cavalleria. Franchi/britanni restano senza anello da pollice e senza CA pesante (DE). Identificatori: ``crossbowman`` ``arbalester``.
- **Ambito**: ``mods/aoe2/rules.txt`` campo di tiro e stalla franchi e britanni.


1.4.9.4
---------

**Correzione: il cambio velocità in Opzioni non valeva fino al riavvio**

- **Problema**: ``Game.run(speed=config.speed)`` congelava il valore all’import. Da personalizzato 6 a 1 in Opzioni scriveva ``SoundRTS.ini``, ma solo/campagna ``run()`` usava ancora il 6 dell’avvio.
- **Cambio**: leggere ``current_game_speed()`` all’inizio della partita.
- **Ambito**: ``game.py`` ``run``; ``game_interface_base.py`` ``GameInterface``.

**Correzione: entrare dopo l’avvio dell’host produceva solo un beep**

- **Problema**: aprendo il menu azioni di una stanza in attesa, aspettando che l’host avvii e poi scegliendo Entra, il client inviava ancora ``register`` dallo snapshot vecchio. Il server rispondeva ``register_error``; il client faceva solo beep.
- **Cambio**: se la partita è già ``started``, il server invia ``game_already_started`` e il client annuncia che la partita è già iniziata. Osservare non cambia.
- **Ambito**: ``serverclient.py`` ``cmd_register``; ``clientservermenu.py`` ``srv_game_already_started``; ``GAME_ALREADY_STARTED`` (5834).

**Correzione: l’elenco stanze avvisava maps / invitations**

- **Problema**: nell’elenco stanze (o nel sotto-menu), all’avvio dell’host arrivavano ancora ``maps``, ``invitations`` e ``update_menu`` della lobby. L’elenco non è ``ServerMenu``, quindi le prime due facevano WARNING; ``update_menu`` ridisegnava lo snapshot vecchio e offriva ancora Entra.
- **Cambio**: i menu annidati ignorano ``maps`` / ``invitations``; l’elenco richiede ``list_rooms`` su ``update_menu``.
- **Ambito**: ``clientservermenu.py`` ``_ServerMenu`` ``srv_maps`` / ``srv_invitations``; ``RoomListMenu.srv_update_menu``.

**Cambio: velocità di gioco predefinita nelle Opzioni**

- **Problema**: single e campagna usavano ``speed`` di ``SoundRTS.ini``, ma Opzioni non lo cambiava e restava 1.
- **Cambio**: Opzioni → **Velocità di gioco predefinita**: 1, 1.5, 2, 2.5, 3, 3.5, 4, poi **Personalizzato** per digitare 0.1–10. Salvato come ``speed``. Il multiplayer sceglie ancora all’avvio della stanza.
- **Ambito**: ``config.py`` ``game_speed_type``; ``clientmain.py`` ``default_game_speed_menu``; ``DEFAULT_GAME_SPEED`` (5835–5837).

**Cambio: voce accessibilità e visualizzazione nelle Opzioni**

- **Problema**: la voce accessibilità era solo nel menu di gioco / F4, la mappa solo con Ctrl+F2.
- **Cambio**: Opzioni ha **Voce accessibilità** e **Visualizzazione**; Invio le commuta. Stessa config (``speech_enabled``, ``display_enabled``). Ctrl+F2 e F4 del menu restano.
- **Ambito**: ``clientmain.py`` ``options_menu``; ``DISPLAY_TOGGLE`` (5838).


1.4.9.3
---------

**Correzione: lo spettatore in multiplayer sottraeva gli id delle entità**

- **Problema**: creare il giocatore spettatore consumava ``world.get_next_id()``, quindi le unità addestrate o costruite dopo avevano un id più alto che nella partita vera. Gli ordini umani selezionano per id, così la cronologia ``all_orders`` colpiva il bersaglio sbagliato; anche l’ordine di ``active_objects`` per id poteva divergere.
- **Cambio**: dopo la creazione dello spettatore si ripristina la sequenza numerica degli id e lo si marca ``pure_spectator``. Non consuma ``world.random`` e non occupa uno slot giocatore.
- **Ambito**: ``game.py`` ``_create_spectator_player``; test headless ``test_multiplayer_spectate.py``.

**Correzione: lo spettatore ripetava «stai osservando» e poi restava muto**

- **Problema**: il backlog di recupero oscillava soglia e riannunciava ``YOU_ARE_SPECTATING``. Riattivare l’audio solo a coda 1 lasciava lo spettatore live in silenzio (la coda resta spesso a 2–3); frecce/Tab/F10 sembravano morte fino al ritorno in lobby.
- **Cambio**: si annuncia una sola volta e si ripristina l’audio entro la soglia di recupero; ``spectate_success`` in ritardo si ignora in silenzio. In partita ``spectator_joined`` / ``spectator_left`` vengono annunciati invece di un WARNING.
- **Ambito**: ``game_interface_base.py``, ``worldclient.py``.

**Correzione: all’ingresso nessuna casella e le frecce non funzionavano**

- **Problema**: lo spettatore puro non ha unità, quindi ``interface.place`` restava vuoto fino a PageUp / PageDown.
- **Cambio**: la telecamera si apre sulla casella di spawn di un giocatore reale.
- **Ambito**: ``game_navigation._initial_observer_place``.

**Cambio: un elenco stanze in lobby, password opzionale per entrare e osservare**

- **Problema**: pubblica/privata era poco chiaro, e lo spettatore stava in un altro menu. «Pubblica» invitava tutti; le private solo su invito.
- **Cambio**: in creazione non si sceglie più pubblica/privata: dopo mappa/velocità/tregua si imposta una password o si salta. La lobby ha un solo **elenco stanze**: quelle in attesa si possono joinare o osservare (lo spettatore aspetta che l’host avvii), quelle avviate si osservano. Le stanze con password restano in elenco; join e spectate richiedono la password. Gli invitati non la servono per entrare. L’host può ancora invitare.
- **Ambito**: ``serverroom.py``, ``serverclient.py``, ``clientservermenu.py``, ``room_password.py``; test ``test_open_rooms_lobby.py``.

**Correzione: in attesa da spettatore non c’era esci e Esc non faceva nulla**

- **Problema**: il menu di attesa non applicava ``make_menu()``, quindi le scelte erano vuote. Esc conferma solo l’ultima voce.
- **Cambio**: all’ingresso si applica «esci / lascia questa partita»; Esc la conferma come nel menu ospite.
- **Ambito**: ``clientservermenu.py`` ``WaitingToSpectateMenu``.

**Correzione: «stai osservando» veniva interrotto dall’annuncio della casella**

- **Problema**: a fine recupero ``voice.info()`` metteva in coda ``YOU_ARE_SPECTATING`` e il successivo ``voice.item()`` lo preemptava.
- **Cambio**: si usa ``voice.alert()`` così finisce prima degli item; resta un solo annuncio.
- **Ambito**: ``game_interface_base.py`` ``_update_catch_up_audio``.


1.4.9.2
---------

**Cambio: rimbalzo da regole (glaive del Mutalisk)**

- **Problema**: il motore aveva splash circolare e penetrazione in linea, ma non un salto sui nemici vicini con danno decrescente; il Mutalisk era a bersaglio singolo.
- **Cambio**: ``rdg_bounce`` / ``mdg_bounce`` (salti extra), ``*_bounce_range`` (0 = gittata), ``*_bounce_decay`` (percentuale conservata; 0 = 33, es. 9→3→1). Solo dopo il colpo primario; non colpisce alleati; niente doppio colpo nella stessa catena; filtri ``rdg_targets``.
- **Ambito**: ``combat/bounce.py`` e combattimento; Mutalisk StarCraft ``rdg_bounce 2``, gittata 3, decay 33.

**Cambio: Lurker e Colosso StarCraft con penetrazione in linea**

- **Problema**: esisteva ``rdg_pierce_line`` stile scorpione AoE2, ma il mod non aveva Lurker né Colosso.
- **Cambio**: Lurker Den + Lurker / Lurker interrato (larghezza 0.5); Robotics Facility / Robotics Bay + Colosso (larghezza 0.6). L’Hydralisk si trasforma e la larva può upgradare; l’IA expert / nightmare li costruisce.
- **Ambito**: ``mods/starcraft/rules.txt``, UI, IA.

**Cambio: extra dello scorpione AoE2 al 50 % dopo l’armatura**

- **Problema**: i colpi extra di penetrazione usavano danno pieno, non l’originale (bersaglio mirato pieno, gli altri metà dopo armatura, come freccia deviata).
- **Cambio**: ``rdg_pierce_decay`` / ``mdg_pierce_decay`` è la percentuale conservata sugli extra dopo l’armatura; 0 = 100 %. Scorpione / Scorpione pesante usano 50. Lurker / Colosso lo omettono e restano pieni sulla linea.
- **Ambito**: ``combat/pierce_line.py``, ``hit_scale`` di ``receive_hit``; ``mods/aoe2/rules.txt``.

**Cambio: la schermata attributi mostra penetrazione in linea, rimbalzo e campi del pascolo**

- **Problema**: penetrazione in linea, rimbalzo e il pascolo AoE2 esistevano solo nelle regole; la schermata attributi non li elencava.
- **Cambio**: se le regole sono impostate, elenca i campi (omette quelli vuoti):

  - Penetrazione: ``rdg_pierce_line`` / ``mdg_pierce_line``, ``*_pierce_width``, ``*_pierce_max``, ``*_pierce_decay`` (0 mostra 100 %)
  - Rimbalzo: ``rdg_bounce`` / ``mdg_bounce``, ``*_bounce_range``, ``*_bounce_decay`` (0 mostra 33 %)
  - Pascolo / spawn: ``spawns_unit``, ``larva_spawn_time``, ``larva_cap``, ``spawn_player_cap``, ``spawn_immediate``; stoccabile ``storable_resource_types``; pecora ``claimable``; mandriano ``can_herd``

- **Ambito**: schermata attributi, ``msgparts`` 5800–5821.

**Cambio: gli upgrade di linea riassegnano la coda di produzione (AoE2 DE)**

- **Problema**: ricercare l’Onagro trasformava solo i mangonelli sul campo; quelli ancora in coda all’officina uscivano come mangonelli.
- **Cambio**: al completamento, gli ordini ``train`` della stessa linea diventano la nuova forma; all’uscita si risolve il livello più alto sbloccato. Costo e tempo restante già pagati restano.
- **Ambito**: ``apply_unit_line_upgrade``, ``TrainOrder.complete``.

**Correzione: gli esploratori aquila aztechi non diventavano guerrieri aquila**

- **Problema**: la linea milizia aveva ``can_upgrade_to man_at_arms``; l’esploratore aquila aveva ``can_upgrade_to`` vuoto. Ricercare il guerriero aquila non trasformava ``aztec_eagle_scout``.
- **Cambio**: ``eagle_scout`` → ``eagle_warrior`` → ``elite_eagle_warrior``; giaguaro → élite. L’aquila azteca dell’età oscura ``is_a eagle_scout`` eredita la catena.
- **Ambito**: ``mods/aoe2/rules.txt``.


1.4.9.1
---------

**Correzione: il PC CrazyMod su pra1 restava bloccato sul municipio**

- **Problema**: ``get chatelet 10 serf`` non finiva: il municipio già posseduto era trattato come soldato tenuto per la caserma, e i lavoratori che lo costruiscono contavano come caserma già posseduta; il PC stampava solo ``vermine_nm_loop``.
- **Cambio**: le righe ``get`` di edifici posseduti si completano; un municipio da lavoratore non è una caserma. I summon da abilità (``can_use_skill`` → ``termitiere``) contano come maker.
- **Ambito**: piano del PC e maker; l’IA zerg CrazyMod toglie ``get larve`` extra (il hatchery genera le larve).

**Correzione: abilità senza bersaglio (larva) non facevano nulla**

- **Problema**: ``effect_target`` vuoto lasciava ``UseOrder`` senza bersaglio (``a_larve`` CrazyMod).
- **Cambio**: senza bersaglio / ``self`` si applica al lanciatore.
- **Ambito**: ``worldorders/skills.py``.

**Cambio: unità a distanza CrazyMod con velocità del proiettile**

- **Problema**: mancava ``rdg_projectile_speed``; i colpi colpivano subito.
- **Cambio**: aggiunti ``rdg_projectile`` / ``rdg_projectile_speed`` in base alla gittata.
- **Ambito**: ``mods/crazyMod9beta10/rules.txt``.

**Cambio: l’IA StarCraft usa i nomi del mod**

- **Problema**: ``ai.txt`` chiedeva ``peasant`` / ``footman`` / ``townhall`` del pacchetto base.
- **Cambio**: script terran/protoss/zerg con SCV, sonda, drone, marine, ecc. ``addon_grants_train`` conta come maker (``get tank`` costruisce la fabbrica).
- **Ambito**: ``mods/starcraft/ai.txt`` e ricerca maker.

**Cambio: mappe StarCraft con minerali/vespene; il peasant iniziale spawna**

- **Problema**: mappe con ``goldmines`` / ``woods``; ``peasant`` iniziale non esiste (``couldn't create an initial unit``).
- **Cambio**: mappe multi con ``mineral_field`` / ``geyser``; la tabella fazione mappa ``peasant`` su SCV / sonda / drone.
- **Ambito**: mappe multi, ``equivalent_type``, parse iniziale.

**Cambio: tempi e raccolta StarCraft allineati a SC2 Faster**

- **Problema**: tempi e raccolta erano ancora vicini a SC1.
- **Cambio**: SC2 Faster (5 minerali, 4 gas / 2 esaurito, geyser 2250); proiettili a distanza.
- **Ambito**: ``mods/starcraft/rules.txt``.

**Correzione: il PC principiante su jl1 alternava oro e legno**

- **Problema**: il feudale chiedeva oro e legno; ogni turno rubava gli stessi contadini, i viaggi non finivano.
- **Cambio**: non si ruba un lavoratore da un’altra risorsa ancora mancante e sotto il cap.
- **Ambito**: ``_send_workers_toward_resources``.

**Correzione: ``time_cost -5`` feudale saltava 2 e 8 sulla barra**

- **Problema**: il bonus si applicava due volte (giocatore + ``_phase_bonus_pool``); il fante da 12s diventava 2s e la barra ``0 1 3 4 5 6 7 9 10``.
- **Cambio**: il pool tiene solo stats di combattimento; si riempiono i ``completeness`` 0–10 saltati.
- **Ambito**: pool dell’era e ``ProductionOrder``.

**Correzione: il primo sblocco achievement annunciava anche la ripetizione**

- **Problema**: ``evaluate_new_unlocks`` scriveva ``once_keys`` prima di ``evaluate_repeat_completions``.
- **Cambio**: prima le ripetizioni, poi i nuovi sblocchi. Il soldato semplice resta a 0 slot carte (il tenente ne ha 1).
- **Ambito**: ``process_game_end_achievements``.

**Correzione: pittura con la palette terreno della console**

- **Problema**: la foresta senza ``is_dynamic 1`` restava bloccata. Il pennello miniera perdeva il legno. Dopo un lago la foresta cercava spazio come acqua.
- **Cambio**: foresta dinamica; la palette imposta terra/acqua prima delle risorse; miniere e alberi senza collisione.
- **Ambito**: applicazione palette, ``ensure_resources``; ``forest`` in base / AoE2 / StarCraft / CrazyMod.


1.4.9.0
---------

**Cambio: ``*_vs`` dello splash si applica all’unità colpita**

- **Problema**: ``mdg_splash_vs`` / ``mdg_splash_decay_min_vs`` usavano il bersaglio mirato per cambiare l’intero pool.
- **Cambio**: ``mdg_splash`` / ``rdg_splash`` resta ripartito a caso; ``*_splash_vs`` e ``*_splash_decay_min_vs`` valgono per **ogni unità splashata**. Stesso per lo splash di carica.
- **Ambito**: ``combat/splash.py`` e splash di carica.

**Bilanciamento: ripristino dei danni DE della linea mangonel**

- **Problema**: 1.4.8.7 ha tagliato ~25% come se lo splash fosse pieno per ogni unità; è un pool condiviso.
- **Cambio**: Mangonel / Onager / Siege Onager di nuovo 40 / 50 / 75; ``mdg_splash`` uguale al corpo a corpo.
- **Ambito**: linea mangonel in ``mods/aoe2/rules.txt``.

**Bilanciamento: splash AoE2 allineato all’attacco principale**

- **Problema**: i mangonel già usavano ``mdg_splash`` = mischia; cannoni da bombardamento, galeoni, dromon, navi tartaruga, Warwolf, elefanti/arieti e torri bombardiera avevano splash ``1`` (flag).
- **Cambio**: il pool splash uguaglia ``mdg`` / ``rdg``; Logistica 9/12; torre bombardiera 120 e raggio 0.5. Petardi e navi demolizione già corretti.
- **Ambito**: ``mods/aoe2/rules.txt``.

1.4.8.9
--------

**Correzione: crash del PC nel requisire pescherecci per impalcature a terra (``KeyError: deep_fish()``)**

- **Problema**: la riparazione di cantieri dimenticati requisiva qualsiasi ``Worker``, inclusi pescherecci su ``deep_fish``. ``_gathered_deposits`` conta solo contadini; il decremento crashava.
- **Cambio**: i lavoratori d’acqua non vanno su impalcature terrestri; il conteggio raccolta scende solo se l’ordine è accettato e il giacimento era tracciato.
- **Ambito**: ``order()`` di riparazione del PC.

**Correzione: le regole di perforazione dello scorpione venivano scartate al load**

- **Problema**: ``rdg_pierce_line`` / ``rdg_pierce_width`` erano in regole e tabelle, ma ``Soldier``/``Creature`` non avevano l’attributo; warning e cancellazione.
- **Cambio**: campi di perforazione su ``Creature`` e sulle istanze; scorpione / scorpione pesante aoe2 tengono i flag.
- **Ambito**: attributi unità e scorpioni aoe2.

**Correzione: raccogliere pesce costiero dalla memoria nebbia avvisava lo spostamento dell’oggetto reale**

- **Problema**: senza visione dell’acqua, il gather usava una copia ``shore_fish``; svuotandola ``delete()`` sulla copia e l’avviso ``Will move the real object instead of its memorized version``.
- **Cambio**: ``extract_resource`` sulla memoria addebita il giacimento reale.
- **Ambito**: raccolta giacimenti (pesce costiero, ecc.).

**Correzione: il menu unità (mago, ecc.) crashava se ``player`` era None**

- **Problema**: ``EnableAutoExplore.is_allowed`` leggeva ``unit.player.is_human``; memoria nebbia, cadaveri e unità senza proprietario hanno ``player is None`` e alzavano ``AttributeError``. ``_menu`` abortiva il ciclo e si perdevano gli ordini successivi.
- **Cambio**: ``player`` mancante trattato come non umano, ritorno False; stessa guardia su disattiva auto-esplorazione e su quella del PC.
- **Ambito**: menu comandi unità.

**Correzione: crash del menu ordini su EnableAutoExplore quando ``player`` è None (mago)**

- **Problema**: ``EnableAutoExplore.is_allowed`` leggeva ``unit.player.is_human``; memoria nebbia, cadaveri e unità senza proprietario hanno ``player is None`` e alzavano ``AttributeError``. ``_menu`` catturava tutto il ciclo e gli ordini successivi andavano persi.
- **Cambio**: restituisce False se ``player`` è None o non è umano; stessa guardia su disattiva auto-esplorazione e auto-esplorazione del PC.
- **Ambito**: menu ordini (interruttore auto-esplorazione).


1.4.8.8
--------

**Cambio: annullare «attacco melee 0 vs armatura negativa»**

- **Problema**: permettere ``mdg 0`` contro ``mdf`` negativo rendeva strano l’«attacco 0».
- **Cambio**: ``mdg == 0`` (senza explode) non avvia più il melee; resta ``max(1, attacco−armatura)``. Arcieri aoe2 senza ``mdg_range`` melee gratis.
- **Ambito**: gate d’attacco / cache AI / arcieri aoe2. Perforazione scorpione e nerf mangonel di 1.4.8.7 restano.

**Miglioramento: attributi «tecnologie usabili» filtrate a quelle ricercabili dalla civ**

- **Problema**: ``can_use_tech`` spesso include tech uniche straniere per gli effetti, e gli attributi le leggevano.
- **Cambio**: l’elenco mostra solo ciò che questa civ può ricercare (più ``team_share_research`` alleato e già ricercato). Applicazione reale e condivisione alleata invariate. Tech arcieri sul segheria condivisa (base / crazyMod) restano in elenco.
- **Ambito**: elenco attributi e indici di navigazione.


1.4.8.7
--------

**Miglioramento: perforazione a linea dei proiettili (scorpione), da regole**

- **Problema**: lo scorpione AoE2 deve attraversare le unità sulla linea di tiro; c’era solo splash circolare.
- **Cambio**: ``rdg_pierce_line`` / ``mdg_pierce_line``, ``*_pierce_width``, ``*_pierce_max``. Colpi extra sul segmento di mira (escluso il primario). aoe2 scorpion / heavy scorpion con ``rdg_pierce_line 1``.
- **Ambito**: combattimento e scorpioni aoe2; splash ancora solo nemici.

**Bilanciamento: meno danno mangonel (senza fuoco amico)**

- **Problema**: lo splash già non colpisce alleati; il danno base DE rendeva la linea troppo forte.
- **Cambio**: mangonel / onager / siege onager ~−25% (40→30, 50→38, 75→56).
- **Ambito**: ``mods/aoe2/rules.txt``.

**Miglioramento: attacco melee 0 può colpire armatura negativa (arieti)**

- **Problema**: ``mdg 0`` era bloccato prima dell’armatura; arieti con ``mdf -3`` non prendevano 3.
- **Cambio**: con ``mdg_range`` (o explode) il melee è permesso se il danno post-armatura > 0. Monaci senza range melee no. Arcieri / skirmisher / arcieri a cavallo con ``mdg_range 1``. 0 vs 0 armatura resta minimo 1.
- **Ambito**: gate d’attacco / aoe2 arcieri e arieti.


1.4.8.6
--------

**Correzione: aoe2 Hand Cannoneer addestrabile al Campo di tiro**

- **Problema**: gli Hand Cannoneer non comparivano nell’elenco addestramento; alcune civ li mettevano in ``can_research`` e richiedevano solo Età Imperiale (non Chimica).
- **Cambio**: ``hand_cannoneer`` richiede ``imperial_age chemistry``; Campo generico e gusci civ con l’unità lo elencano in ``can_train`` (bizantini, giapponesi, franchi, teutoni, portoghesi, maliani, …). Britanni, cinesi, mongoli, vichinghi, vietnamiti, aztechi e celti restano senza (albero DE).
- **Ambito**: ``mods/aoe2/rules.txt`` Campo di tiro e Hand Cannoneer.

**Correzione: il dettaglio «può costruire» risolve il guscio civ**

- **Problema**: il menu tiene nomi semantici (es. ``aoe_castle``). Aprendo il dettaglio si leggeva il guscio generico: castello britanno solo Trebuchet fino alla costruzione (Longbowman).
- **Cambio**: ``_show_unit_detail`` usa ``resolve_buildable_type`` (``aoe_castle`` → ``briton_castle``, ecc.) così addestramento/ricerca coincidono con l’edificio reale.
- **Ambito**: dettagli tipo da può costruire / può addestrare.

**Correzione: il dettaglio tipo applica bonus età / civ**

- **Problema**: milizia, arciere, ecc. dal può addestrare mostravano solo stats base, senza armatura pierce maliana, gittata britanna e altri ``on_phase``.
- **Cambio**: il proxy riusa ``Player._phase_bonus_pool`` con ``Phase.apply_pool_*`` come in ``Player.add``.
- **Ambito**: dettagli tipo (non tech/abilità).


1.4.8.5
--------

**Miglioramento: il riquadro preferisce i militari; gli sprite ammassati si rimpiccioliscono**

- **Problema**: il trascinamento selezionava villici, soldati ed edifici insieme, a differenza di Age of Empires II DE. I PNG di ``ui/map`` sono più grandi del punto di collisione e si coprono.
- **Cambio**: se il riquadro ha militari (``class soldier``), solo militari; altrimenti lavoratori (``class worker``); altrimenti edifici. Il clic non cambia. Gli sprite si riducono se molti condividono la casella, con un punto colore squadra.
- **Ambito**: riquadro mouse Ctrl+F2 / F8 e disegno mappa. Tastiera e TTS invariati.

**Miglioramento: animazioni spritesheet unità (Spine opzionale)**

- **Problema**: ``ui/anims/`` aveva solo documentazione; Ctrl+F2 restava su PNG statici ``ui/map``; ``go`` non passava a ``walk``.
- **Cambio**: ``python tools/gen_unit_anims.py`` scrive fogli a 4 direzioni (idle/walk/attack/gather) per unità mobili base e aoe2. ``go``/``use`` → ``walk``; ``dirs: 4`` in meta; ``backend: spine`` torna al spritesheet nella stessa cartella senza runtime.
- **Ambito**: ``game_unit_anim.py``, ``res/ui/anims/``, ``mods/aoe2/ui/anims/``. TTS / gioco cieco invariati.

**Correzione: fattoria in auto-coltivazione non mostra più «avvia auto-coltivazione» in eccesso**

- **Problema**: con la fattoria già in modalità auto-coltivazione (anche tra i replant), la scheda mostrava sia «avvia auto-coltivazione» sia «ferma coltivazione».
- **Cambio**: se ``current_production_mode`` è già ``auto``, nascondere l’avvio e lasciare solo stop. Stesso per ``auto_produce`` / ``manual_produce``.
- **Ambito**: menu ``AutoCultivateOrder`` / ``StopCultivateOrder`` e produzione equivalente.

**Correzione: ordine predefinito del villico su fattoria è gather, non go**

- **Problema**: con un villico selezionato, clic destro su fattoria inviava ``go`` invece di ``gather``.
- **Cambio**: ``Worker.get_default_order`` controlla depositi/edifici raccoglibili (fattorie con ``can_gather_building``) prima del ``go`` generico per unità vive.
- **Ambito**: clic destro predefinito del villico; obiettivi esauriti o vietati restano ``go``.

**Correzione: alias gratuiti fattoria franchi aoe2 non soddisfacevano il requisito padre**

- **Problema**: dopo ``frank_horse_collar`` (``is_a horse_collar``, gratis), Aratro pesante / Rotazione chiedevano ancora ``horse_collar`` / ``heavy_plow``. Altre civ col nome padre ok.
- **Cambio**: ``player.has()`` considera ``is_a`` / ``expanded_is_a`` delle tech ricercate. Tech fattoria gratis (bonus franchi) invariati.
- **Ambito**: requisiti di ricerca (alias di civ).


1.4.8.4
--------

**Prestazioni: vista mappa Ctrl+F2 e simulazione del mondo**

- **Problema**: con Ctrl+F2 e molti computer, disegno mappa e aggiornamento del mondo non tenevano il tempo reale. Il percorso caldo usava ``__getattr__`` di EntityView, ricostruiva la nebbia ogni tick e riclassificava ogni oggetto e sprite. ``decide`` e lo spazio delle caselle giravano troppo spesso.
- **Cambio**: la vista legge tipo e coordinate dal modello (``stamp_map_view_cache``, ``_map_kind``). ``display_objects`` dipinge a strati; le risorse saltano animazione unità e barre vita. La nebbia salta oggetti invariati e memorizza ``is_memory``, sprite ed etichette. ``memory_for_display`` è in cache per tick. Le unità oziose ritardano ``decide`` (``_next_decide_time``). Le caselle memorizzano ``used_square_space``. Gli aggiornamenti di stato senza combattimento usano un percorso economico. Il ritaglio per cella (``visible_cell_range``) è stato provato; il ciclo oggetti è diventato più lento e non è stato tenuto.
- **Ambito**: vista Ctrl+F2, nebbia client, aggiornamenti del computer. TTS e regole di gioco invariati.


1.4.8.3
--------

**aoe2: arte HUD / mappa e set di architettura DE**

- **Problema**: la mod Age of Empires II DE non aveva PNG propri per carta comandi né mappa; Ctrl+F2 usava l’arte base. Le civiltà condividono tipi come ``militia``; un miliziano distinto per civ non coincide con DE (set regionali, non ID per civ).
- **Cambio**: i layer di risorse successivi coprono PNG omonimi. aoe2 include ``mods/aoe2/ui/icons`` e ``ui/map``. Geometria iniziale: ``python tools/gen_aoe2_hud_icons.py``; PNG propri non richiedono lo script. ``ui/architecture.txt`` raggruppa le civ (es. ``western_european``); si cerca ``ui/map/<set>/<tipo>.png``. Civ dello stesso set condividono l’arte. Giacimenti e fauna neutrale restano in cima. I RGB (``rim``, ecc.) influenzano solo il generatore. Mod stile StarCraft con tipi distinti per razza (``marine`` / ``zergling`` / ``zealot``) non servono sottocartelle di architettura.
- **Ambito**: caricamento PNG HUD/mappa; arte aoe2 e ``architecture.txt``. TTS / gioco cieco invariati.


1.4.8.2
--------

**aoe2: pesca guidata dalle rules (pesce di riva / mare profondo)**

- **Problema**: la mod DE aveva solo vivai del peschereccio. Non c’erano giacimenti di riva né di mare profondo; i villici non pescavano da terra. Molo e vivaio erano feudali, quindi niente pesca in Età Oscura.
- **Cambio**: un giacimento con ``gather_from_shore 1`` è raccolto da lavoratori di terra su una casella terrestre adiacente. aoe2: ``shore_fish`` (200 cibo) e ``deep_fish`` (225, solo navi). Reti da imbrocco e il ritmo giapponese coprono le tre fonti. Molo e vivaio in Età Oscura (trasporto / galea / cocca mercantile restano feudali).
- **Ambito**: raccolta/IA/mappe casuali; rules aoe2 e mappe d’acqua.

**Correzione: raccolta / costruzione / riparazione / deposito suonano sul bersaglio**

- **Problema**: i loop stavano sul villico, così lo stereo suonava sul lavoratore. La pesca di riva suonava a terra.
- **Cambio**: ``noise_when_exploiting_*`` / ``noise_when_building`` (opzionale ``noise_when_repairing``) sul lavoratore; coordinate sul giacimento o edificio. ``store_resource1`` … su villico/peschereccio **o** magazzino; se ci sono entrambi, vince il lavoratore. Stereo dal magazzino. ``store_resource_0`` è obsoleto.
- **Ambito**: tutte le mod.

**Correzione: le mappe con solo starting_squares usavano sempre uno spawn fisso**

- **Problema**: le mappe multiplayer AoE2 DE elencano ``starting_squares`` e omettono ``starting_units`` (valori della razza). Gli slot vuoti perdevano la cella, così centro cittadino / villici della fazione usavano sempre ``starting_squares[indice_giocatore]``. ``random_starts 1`` non mescolava.
- **Cambio**: ogni slot di generazione ricorda la propria cella. Con avvii casuali predefiniti quelle celle vengono mescolate e i valori della razza finiscono su quella estratta. ``random_starts 0`` segue ancora l’ordine dell’elenco.
- **Ambito**: tutte le mappe che usano ``starting_squares`` senza unità per slot (incluso aoe2).


1.4.8.1
--------

**Miglioramento: raggio di reclamo delle pecore allineato ad AoE2 DE (4 m + raggi di collisione)**

- **Problema**: le pecore usavano ``claim_range 12000`` (un intero quadrato da 12 m), ben oltre il raggio di ricerca DE (~4 caselle). Il quadrato da 12 m è una cella di navigazione per il gioco senza vista; le coordinate restano continue, circa 1 m per casella. Il reclamo confrontava solo i centri, senza raggi di collisione.
- **Cambio**: le pecore usano ``claim_range 4000`` (~4 m). Reclamo/furto è bordo-bordo: distanza tra centri ≤ ``claim_range`` + entrambi i ``radius`` (175 mm ciascuno se c’è collisione).
- **Ambito**: rules di base e pecore aoe2; tutto il bestiame ``claimable`` con ``claim_range``.

**Correzione: i nomi numerici di salvataggi/replay venivano letti come ID di tts.txt**

- **Problema**: rinominare un salvataggio in ``1`` diceva «sei» / «you are» (id 1 di tts.txt) invece del numero 1. Stesso buco nei replay.
- **Cambio**: i nomi scelti dal giocatore (salvataggi e replay, conferma di cancellazione inclusa) usano ``literal_text_msg``. I nomi automatici ``replayN_timestamp`` e i vecchi file solo con timestamp lungo continuano a leggere ora e indice.
- **Ambito**: menu carica partita e replay.


1.4.8.0
--------

**Correzione: la TTS del buff alla raccolta leggeva i millesimi di vita**

- **Problema**: su td2, raccogliere una spada diceva danno da mischia +7000000. Le rules ``stat mdg`` / ``v 7000`` memorizzano 7_000_000 millesimi; l’annuncio usava quel valore interno come cifra a schermo.
- **Cambio**: i buff temporanei dividono le stat di precisione (hp, mdg, ecc.) per ``PRECISION`` prima della TTS. Gli accumulatori di produzione restano in unità a schermo.
- **Ambito**: TTS all’ottenimento di un buff in tutti i mod.

**Computer: attirare le prede che contrattaccano al deposito cibo prima di ucciderle**

- **Problema**: i villici oziosi attaccavano gli animali ``is_huntable`` sul posto. I cinghiali con ``pursue_attacker`` combattono in campo. Non c’era «colpisci una volta e trascina a casa».
- **Cambio**: un cacciabile che non è ``herdable`` / ``claimable`` e ha ``pursue_attacker`` (cinghiali aoe2) viene colpito una volta; il villico corre a un edificio che deposita la risorsa 3 (centro cittadino, mulino, ecc.) e lo uccide lì. I cacciabili che non contrattaccano (cervi) si uccidono ancora sul posto. Le pecore si portano ancora al deposito. Nessun nome di tipo fisso. Il corridore non si gira a combattere lungo la strada.
- **Ambito**: giocatori computer; mod con quei flag (incluso aoe2).

**Mappa tasti: stato della risorsa 4**

- **Problema**: aoe2 assegnava già la pietra a Maiusc+X, ma il catalogo di riassegnazione elencava solo le risorse 1–3.
- **Cambio**: i cataloghi globale e classico includono lo stato della risorsa 4. In aoe2 il predefinito resta Maiusc+X.
- **Ambito**: riassegnazione tasti; id TTS 5508.

**Tasti classici: Maiusc destro+C / B copiano la voce secondaria**

- **Problema**: i tasti a strati potevano copiare la voce secondaria negli appunti; il ``legacy_bindings.txt`` classico non aveva quei tasti.
- **Cambio**: ``res/ui`` e ``mods/aoe2/ui`` ``legacy_bindings.txt`` aggiungono Maiusc destro+C copia e Maiusc destro+B accoda la voce secondaria.
- **Ambito**: schema tasti classico.


1.4.7.9
--------

**Miglioramento: reclamo/furto di pecore annuncia civiltà e nemico**

- **Problema**: reclamare o rubare una pecora diceva sempre «pecora , reclamato», senza sapere quale civiltà se la fosse presa.
- **Cambio**: il reclamo proprio resta breve. Se un nemico se la prende (e vedi chi reclama) si dice «pecora reclamata bizantini , nemico»; un alleato nomina la civ e «alleato». I mod a una sola fazione omettono il nome della civ ma dicono comunque nemico/alleato. Nella nebbia, se non vedi chi reclama, nessun annuncio.
- **Ambito**: TTS del client; tutti i mod con bestiame ``claimable`` (incluse le pecore aoe2).

**Miglioramento: la cattura degli edifici annuncia nome e quantità (come le morti)**

- **Problema**: la cattura riproduceva solo un suono, senza dire quale edificio fosse stato preso.
- **Cambio**: se perdi il tuo: «1 municipio occupato». Se prendi uno nemico: «1 centro cittadino catturato». Più dello stesso tipo nello stesso momento: «2 caserme occupate / catturate». Il conteggio segue le morti: i tipi numerati includono la quantità; i ``no_number`` unici omettono l’«1». Vedere altri catturare resta solo il suono.
- **Ambito**: TTS del client; tutti gli edifici catturabili (incluse mura, porte e centri cittadini aoe2).


1.4.7.8
--------

**Correzione: il server elencava ancora la partita in corso dopo la fine**

- **Problema**: a fine partita multigiocatore il client a volte non inviava ``quit_game`` (errore nella TTS del punteggio, fallimento nel caricare la mappa, o il comando partiva solo dopo il riepilogo). Se qualcuno restava in lobby, la stanza restava nell’elenco in corso / spettatore.
- **Cambio**: la stanza viene cancellata prima della TTS del punteggio; uscendo dall’UI di partita si reinvia ``quit_game`` se non era partito. I comandi della lobby e una pulizia del server chiudono le stanze senza nessuno in gioco. Un ``quit_game`` duplicato dalla lobby viene ignorato (nessun avviso).
- **Ambito**: server e client multigiocatore.

**Pacchetto: l’installazione Windows non duplica più Tcl/Tk**

- **Problema**: ``tcl8`` / ``tcl8.6`` / ``tk8.6`` esistevano sia nella radice di installazione sia in ``share/``, copie identiche, circa 5 MB in più.
- **Cambio**: resta solo la copia di cx_Freeze in ``share/``; la finestra di aggiornamento preferisce ``share/``.
- **Ambito**: pacchetto Windows.


1.4.7.7
--------

**Motore: salva di guarnigione dell’edificio (guidato dalle rules, indipendente dall’arma)**

- **Problema**: i centri cittadini aoe2 vuoti sparavano comunque (danno a distanza dell’edificio), a differenza della DE. Le +5 salve teutoniche a centro vuoto e Tigui maliano +8 non si potevano esprimere nelle rules. Un campo chiamato arrows non andrebbe per un edificio a cannone.
- **Cambio**: con ``garrison_shots 1``, colpi = ``base_shots`` + unità di guarnigione che sparano, tetto ``max_garrison_shots`` (predefinito 10). Un edificio vuoto con ``base_shots 0`` non spara; teutoni ``base_shots 5``; Tigui usa l’esistente ``effect bonus base_shots 8``. Il tipo di danno resta il ``rdg`` dell’edificio (freccia, cannone o altro a distanza). La salva è dell’edificio, non tiri dei passeggeri. Il motore non testa i nomi di civiltà.
- **Ambito**: tutti i mod; i centri cittadini aoe2 lo attivano. Castelli e torri sparano ancora da vuoti.

**aoe2: Maliani**

- **Problema**: il mod non aveva la civiltà maliana.
- **Cambio**: tredicesima civ. Edifici −15 % legno tranne fattorie; milizia/lancieri della caserma +1/+2/+3 armatura perforante Feudale/Castello/Imperiale (non Gbeto); villici depositano +10 % oro; ricerca universitaria di squadra 80 % più veloce (``team_on_phase`` + ``time_cost -44%``). Unità unica Gbeto; tecnologia del castello Tigui (200 cibo 300 legno, ``base_shots`` +8 sul centro); tecnologia imperiale Farimba (mischia di cavalleria +5). Introduzione ``8532``.
- **Ambito**: mod aoe2.

**aoe2: gli involucri di edifici civ non avevano titolo di stile**

- **Problema**: involucri come ``malian_barracks`` non ereditavano il titolo, quindi l’edificio finito era senza nome. Fattorie/centri teutonici e il monastero bizantino mancavano di ``is_a`` in ``style.txt``.
- **Cambio**: quegli involucri puntano con ``is_a`` all’edificio generico; un test richiede titoli sugli involucri successivi.
- **Ambito**: stile UI aoe2.


1.4.7.6
--------

**aoe2: bonus delle dodici civiltà allineati alla Definitive Edition attuale**

- **Problema**: i bonus civ seguivano ancora uno snapshot ~2022 (es. cinesi 10/15/20 % sulle tecnologie, centri cittadini 10 di popolazione), non la DE attuale. Il motore non poteva esprimere ricerca condivisa di squadra, furto di gregge presidiato né sconti di costo per età.
- **Cambio**: le dodici civ (britanni, franchi, cinesi, mongoli, bizantini, giapponesi, teutoni, vichinghi, vietnamiti, portoghesi, aztechi, celti) usano bonus e bonus di squadra DE attuali. Dove le rules non bastavano, il motore aggiunge campi senza nomi di civ: ``team_on_phase``, ``grant_tech_on_phase``, ``team_share_research`` (tecnologia e edifici ospite opzionali, es. fromboliere imperiale vietnamita per gli alleati), ``team_farm_food_pct``, ``reveal_enemy_town_centers``, ``research_cost_zero_slot`` / ``research_time_percent``, ``gather_byproduct``, resistenza di squadra alla conversione, ecc.
- **Ambito**: mod aoe2; i nuovi campi razza sono usabili da altri mod.

**Motore: reclamare / rubare greggi (guidato dalle rules)**

- **Problema**: l’appartenenza per prossimità ``claimable`` non era nel ciclo unità. Il «non si ruba un gregge presidiato / si ruba se non è protetto» di AoE2 non aveva flag.
- **Cambio**: gli animali ``claimable`` neutrali passano a un giocatore non neutrale vicino. Il gregge posseduto si può rubare: chiunque se non c’è guardia; bloccato se c’è un’unità viva del proprietario; razza ``herdable_steal_ignore_guards 1`` ignora quella guardia; ``herdable_steal_protected 1`` (default 0) blocca quel bonus sui propri animali. Il motore non testa i nomi di civiltà.
- **Ambito**: tutti i mod; i Celti aoe2 attivano entrambi i flag.

**aoe2: avvio Età oscura come AoE2 (compresi i Cinesi)**

- **Problema**: l’avvio era 1 villico, una casa e nessuno scout. I Cinesi avevano 4 villici (+3 su una base di 1), non i 6 + scout della DE.
- **Cambio**: civ standard: centro cittadino + 3 villici + cavalleria esploratrice. Cinesi: 6 villici + scout (−50 legno, −200 cibo, centro 15 di popolazione). Aztechi: 3 villici + esploratore aquila, +50 oro. Niente casa iniziale (popolazione dal centro). Gli script di campagna e i villici extra della difficoltà IA restano.
- **Ambito**: ``starting_units`` / ``starting_resources`` predefiniti delle razze aoe2.

**aoe2: testi del selettore fazione in tutti i pacchetti lingua del mod**

- **Problema**: i testi G delle civiltà c’erano solo in inglese e cinese.
- **Cambio**: id ``8520``–``8531`` in tutti i pacchetti UI aoe2 (en, zh, de, fr, es, it, ru, be, pl, cs, sk, pt-BR, vi).


1.4.7.5
--------

**Correzione: l’ordine predefinito del lavoratore su un edificio danneggiato non era riparare**

- **Problema**: la modifica della caccia rendeva ``go`` qualsiasi bersaglio vivo con proprietario. Edifici alleati danneggiati (e cantieri) finivano in quel ramo, quindi il villico camminava invece di riparare.
- **Cambio**: risolvere prima la riparazione predefinita per i cantieri e i bersagli ``is_repairable`` con ``hp < hp_max`` (restano ``can_repair`` / ``can_build``; esclusi i nemici). Edifici intatti, fauna e nemici restano ``go``.
- **Ambito**: ordine predefinito dei lavoratori in tutti i mod.


1.4.7.4
--------

**Prestazioni: velocità del tasto F all’avvio (loop client)**

- **Problema**: All’inizio, passi/ambienti al primo decode OGG potevano bloccare il client per un frame lungo, ritardare la richiesta al mondo e far cadere la velocità relativa di F.
- **Cambio**: Svuotare gli eventi server con un budget breve (``voila`` al frame successivo); spartire l’animazione delle unità; decodificare passi/ambiente (priorità ≤ −10) in background e non rubare canali del mixer.
- **Ambito**: client locale in tutti i mod.

**Limite SFX: fuoco/colpo, conferma ordini, passi, noise in loop**

- **Problema**: Nei combattimenti densi il thread principale eseguiva comunque notify / animazione per suoni che il mixer non può sovrapporre.
- **Cambio**: Fuoco/colpo al massimo 16 per tick (8 per casella); ``order_ok`` / ``order_impossible`` 2 per tick; passi 8 per onda di animazione (4 per casella); noise in loop al massimo 3 per tipo di unità/edificio (i tipi non condividono il tetto; nessun tetto globale di tipi). Morte, caduta, proporzione HP e allarme unità propria attaccata non sono limitati.
- **Ambito**: client locale in tutti i mod.

**Correzione: a volte non si sentivano colpo, proporzione HP e morte**

- **Problema**: Evitare il decode OGG sul thread principale silenziava gli SFX di combattimento se non erano ancora in cache.
- **Cambio**: La riproduzione non decodifica nel loop. Gli stili di combattimento (colpo / ``proportion_*`` / morte, ecc.) si precaricano in background; un miss si ritenta da una coda breve. Lo svuotamento eventi resta.

**Correzione: dopo l’obiettivo non si annunciavano coordinate né riepilogo della casella iniziale**

- **Problema**: Il primo refresh della telecamera saltava la voce per non bloccare l’animazione, metteva in coda la frase e non la pronunciava mai.
- **Cambio**: Dopo aver svuotato gli eventi server, annunciare una volta la casella iniziale (coordinate, terreno, contadini / case / municipio / miniera d’oro, ecc.).

**Correzione: la caserma del res di base addestrava arcieri oscuri invece di arcieri**

- **Problema**: La risoluzione della linea di addestramento in stile AoE2 trattava qualsiasi ``can_upgrade_to`` come la forma che l’edificio doveva addestrare. Il morph archer→darkarcher (torre dei maghi) finiva sulla caserma.
- **Cambio**: Solo le forme con ``line_upgrade`` / ``no_auto_upgrade`` sostituiscono lo slot di addestramento (milizia→uomo d’arme sta nelle rules del mod aoe2). La caserma di base addestra ancora gli arcieri; l’arciere oscuro resta un upgrade degli arcieri esistenti. Le idee di un mod non devono riscrivere il gioco base né i menu degli altri mod.

**Correzione: Opzioni → libreria vocale secondaria diceva 5762 e 5778**

- **Problema**: aprendo l’editor della voce secondaria da Opzioni si leggevano gli id ``5762`` / ``5778`` come cifre, non «libreria vocale secondaria» e il suggerimento sui tasti.
- **Cambio**: risolvere i msgparts prima di parlare. L’editor è un elenco di sottomenu normale; il feedback usa la voce del menu così un canale secondario muto non sembra una schermata vuota.


1.4.7.3
--------

**Prestazioni: conteggi e memo del turno IA**

- **Problema**: con molti computer, ``Computer.play`` scansava ripetutamente ``nb`` / ``future_nb`` e ricalcolava edifici/riserva legno della riga get più volte per turno.
- **Cambio**: indice tipi per turno IA; ``check_type`` più economico; memo delle query di piano (maker in sospeso, legno, ecc.), invalidato dopo train/build. Combattimento e percezione invariati.
- **Ambito**: computer in tutti i mod.

**aoe2: IA per età — addestra e attacca**

- **Problema**: ``mods/aoe2/ai.txt`` mescolava età su una sola get; il risparmio cibo rimandava l’esercito e il watchdog saltava get incomplete.
- **Cambio**: onde Dark / Feudal / Castle; il watchdog non taglia l’eco dell’età Oscura; l’esercito feudale della riga corrente non resta bloccato dal castello successivo; dopo il castello, riserva legno per l’officina d’assedio senza congelare le fattorie. Script e difficoltà aggiornati.
- **Nota**: l’avanzamento età può condividere il motore, ma risparmio/onde aoe2 seguono le proprie rules — altri mod con età non devono comportarsi allo stesso modo.

**Correzione: res di base costruiva la caserma e non addestrava**

- **Problema**: la logica «maker non pagato» aoe2 trattava maker unità→unità (``darkarcher``) e cantieri navali su mappe terrestri come edifici da risparmiare, rimandando fanti/arcieri.
- **Cambio**: solo edifici veri; su mappe senza acqua, ignora unità/dock aquatici. Il res di base addestra e attacca con la caserma pronta; la riserva legno officina aoe2 resta.

**Correzione: computer bloccati sulla get feudale — niente castello / arieti**

- **Problema**: il piano tiene volutamente l’esercito feudale corrente dal cliccare Età dei Castelli. Se i soldati muoiono alla base nemica, il get non si completa mai. Intanto ``_watchdog_should_wait`` trattava il legno dell’officina successiva e cibo/legno di addestramento come «ancora in corso», azzerando il timer, così il watchdog non saltava la get feudale e l’onda castello (fabbro, Età dei Castelli, officina, arieti) non partiva.
- **Cambio**: se la get corrente non richiede più un’età ma un’onda successiva richiede il castello, il timer aspetta solo edifici di produzione della riga corrente non pagati (caserma / tiro, ecc.), non il legno officina né l’addestramento. Le get d’assedio restano in pausa correttamente con officina pronta e legno ariete mancante.
- **Ambito**: computer in tutti i mod. Qualsiasi script aoe2 «esercito feudale → truppe/assedio castello» ne beneficia.

**Correzione: i computer non riportano le pecore proprie al centro civico prima di abbatterle**

- **Problema**: molti mod (incluso aoe2) lasciano ``can_herd 0`` e usano ``claimable``. L’IA non inviava le pecore possedute come unità controllabili al deposito cibo e le metteva in ``auto_explore`` / ondate d’attacco, così vagavano o morivano in campo invece di lasciare ``food_livestock`` al centro civico.
- **Cambio**: il bestiame posseduto (``herdable`` / ``claimable``) fa ``go`` da solo verso un edificio che conserva cibo; i villager uccidono solo lì e poi raccolgono. Pecore claimable neutre: prima ``go`` per reclamare. Escluse da esploratori e combattenti idle. Non richiede ``can_herd``; il percorso di pastorizia resta.
- **Ambito**: computer in tutti i mod; pecore aoe2 e pascoli mongoli ne beneficiano.


1.4.7.2
--------

**aoe2 / motore: impacchettare / spacchettare il trabucco (da regole) + progresso proportion**

- **Problema**: le unità d’assedio «packable» ritardavano solo il primo colpo dopo lo spostamento; non c’era uno stato reale né ``proportion_*``.
- **Cambio**: regole ``packable``, ``unpack_time`` / ``pack_time``, opzionali ``packed_mdf`` / ``packed_rdf``, ``spawn_packed``. Impacchettato = solo muoversi; spacchettato = solo attaccare. Progresso ``completeness`` → ``proportion_*``. UI: impacchettare / spacchettare.
- **Docs**: ``mod/modding.htm``.

**aoe2: correzione di Collare / Aratro pesante / Rotazione colture duplicati sui villager**

- **Problema**: ``can_use_tech`` del contadino elencava sia le tech del mulino generiche sia gli alias franchi a costo 0 (``frank_horse_collar`` ecc.). Gli alias condividono il titolo, quindi la schermata attributi leggeva ogni nome due volte.
- **Cambio**: i villager non franchi tengono solo ``horse_collar`` / ``heavy_plow`` / ``crop_rotation``. I Franchi usano ``frank_villager``, con i soli alias gratuiti.

**Correzione: ``gather_byproduct`` (es. Banconote) assente dagli attributi**

- **Problema**: l’effetto è una terna (deposito, ritmo). L’UI la leggeva come coppia, usava il deposito come valore, perdeva il ritmo e nascondeva la riga.
- **Cambio**: si mostrano deposito, risorsa secondaria e ritmo al secondo (Banconote: deposito legno, oro, +0.014/s). Le rules restano sul tipo di deposito (es. ``wood``).

**Novità: ascoltare i bonus di civiltà scegliendo la fazione**

- Le frecce leggono solo il nome. Con ``intro``, premi **G** per un sottomenu e usa su/giù frase per frase (Invio ripete; Esc torna indietro). Senza ``intro``, nessun cambiamento.
- aoe2: le dodici civ hanno testi in inglese e cinese.

**aoe2: pastori e cacciatori usano depositi carcassa distinti (guidato dalle rules)**

- **Problema**: pecore e cervi/cinghiali condividevano ``food_carcass``, quindi il bonus pastori britanni e quello cacciatori mongoli acceleravano entrambi i lavori.
- **Cambio**: gli ``herdable`` lasciano ``food_livestock``; la caccia resta su ``food_carcass``. Britanni: ``gather_time_food_livestock -20%``. Mongoli: ``gather_time_food_carcass -29%``. Il motore abbina ``gather_time_<deposito>`` e la caccia IA dalle rules (``food_deposit`` / ``is_huntable``), senza hardcode dei nomi civ.
- **Docs**: ``player/hunting.htm``, ``mod/modding.htm``.

**Novità: ``pursue_attacker`` — i cinghiali inseguono tra le caselle (stile AoE2)**

- **Problema**: i cinghiali contrattaccavano in ``guard``, ma ``AttackAction`` inseguiva tra le caselle solo in modalità ``chase``, quindi uscendo il villager la caccia si interrompeva e non si poteva attirarli al centro cittadino.
- **Cambio**: il flag rules ``pursue_attacker 1`` mantiene l’attacco inseguendo tra le caselle (senza richiedere inimicizia diplomatica). I cinghiali in rules base e aoe2 lo attivano; cervi/pecore restano su ``flee_on_hit``.
- **Docs**: ``player/hunting.htm``, ``mod/modding.htm``.

**Novità: ``pursue_leash_range`` — deaggro aprendo distanza**

- **Problema**: con solo ``pursue_attacker``, ``last_attacker`` teneva l’inseguimento anche a grande distanza (non il deaggro LOS di AoE2).
- **Cambio**: intero rules ``pursue_leash_range`` (mm; ``0`` = illimitato). Oltre, dimentica l’attaccante, ferma l’attacco e torna a casa. I cinghiali usano ``48000`` (~4 caselle).
- **Docs**: ``player/hunting.htm``, ``mod/modding.htm``.

**Novità: ``claimable`` + pascolo (reclamo AoE2 / pascolo AoE4, guidato dalle rules)**

- **Problema**: la pastorizia seguiva senza cambiare proprietario; mancavano reclamo a distanza e pascoli che generano bestiame.
- **Cambio**: animali ``claimable`` neutrali passano a qualsiasi unità non neutrale vicina (``claim_range``; ``can_herd`` resta separato). Edifici: ``spawns_unit`` + ``spawn_player_cap`` / ``spawn_immediate`` (aoe2: pecora ``claimable``; ``pasture`` mongolo).
- **Docs**: ``player/hunting.htm``, ``mod/modding.htm``.


1.4.7.1
--------

- **Problema**: il cantiere (``BuildingSite``) esponeva il menu addestra/ricerca dell’edificio bersaglio, quindi una caserma poteva addestrare prima di essere finita.
- **Cambio**: i cantieri incompiuti non elencano addestramento/ricerca e non possono produrre.
- **Ambito**: tutti i mod (incluso aoe2).
- **Codice / test**: ``world_build_rules.py`` (``is_unfinished_building``, ``effective_can_train`` / ``effective_can_research`` / ``building_can_operate``); ``test_can_train_upgrade.py``.

**Correzione: a fine costruzione l’edificio ha i PF con bonus, non da riparare**

- **Problema**: al completamento i PF attuali usavano l’``hp_max`` di classe (es. caserma 1200), mentre l’``hp_max`` di istanza includeva già i bonus (bizantini Dark Age +10% → 1320). I villager riparavano il «buco».
- **Cambio**: al completamento si usa l’``hp_max`` di istanza (meno i danni in cantiere). Come in AoE2: si finisce a PF pieni con bonus, non si ripara dopo.
- **Ambito**: tutti i mod.
- **Codice / test**: ``worldcreature.py`` (``BuildingSite._complete_construction``); ``test_z5_byzantine_barracks_hp.py``.

**aoe2: civiltà Celti; campagna di William Wallace come Celti**

- Celti: UU Predone woad; UT Fortezza / Furor Celtica; bonus fanteria, boscaioli e assedio.
- Campagna Wallace: giocatore ``default_faction celts``; PC inglesi ``faction britons``.
- Mappe: ``computer_only … faction <nome> …`` assegna la civiltà per computer. Vedi ``mod/mapmaking``.


1.4.7.0
--------

**Miglioria: SFX di passaggio/blocco in sovrapposizione alle coordinate in esplorazione mappa**

- **Problema**: con le frecce, il suono di passaggio (es. ponte) o di blocco era in coda nella voce e finiva prima di coordinate / nomi, con ritardo percepito.
- **Cambio**: quegli effetti partono subito sul mixer SFX; coordinate e nomi restano in coda voce, così iniziano insieme.
- **Ambito**: esplorazione normale, cambio casella in zoom, blocco in prima persona.
- **Codice**: ``clientgame/game_navigation.py`` (``_play_movement_sfx``), ``clientgamefocus.py``, ``clientgame/game_audio.py``.


**Novità: ricompensa risorsa all’uccisione ``kill_resource_vs`` (senza oro hardcoded)**

- **Uso**: uccidendo un tipo corrispondente, l’uccisore ottiene una **risorsa scelta** (es. Capi tribù: oro sui villager); il motore **non** fissa «oro» né ``resource1``.
- **Sintassi**: ``effect bonus kill_resource_vs <tipo> <risorsa> <quantità>``, es. ``kill_resource_vs peasant resource1 5``. Risorsa ``resourceN`` o alias ``gold`` / ``wood`` / ``food`` / ``stone``. Match via ``type_name`` / ``is_a``.
- **Archiviazione**: ``tipo_vittima → { resourceN: quantità }``; all’uccisione ``store`` ed evento ``resourceN_reward``.
- **aoe2**: Capi tribù usa ``kill_resource_vs … resource1 5`` (villager / carretto / nave / monaco).
- **TTS / UI**: «bonus risorsa all’uccisione vs» (niente chiave grezza ``kill_gold``).
- **Doc**: ``mod/modding``. Codice / test come nella versione inglese.


1.4.6.9
--------

**Novità: predizione proiettili guidata dalle regole e velocità di volo per corsia**

- **Volo**: ``rdg_projectile_speed`` / ``mdg_projectile_speed`` sono **velocità** (caselle/s), non «secondi di volo»; solo con il flag ``*_projectile`` corrispondente. Tempo all’impatto = distanza ÷ velocità. ``projectile_speed`` condiviso e ``*_delay`` legacy sono deprecati (migrati al caricamento).
- **Predizione**: ``projectile_lead 0|1`` (solo proiettili a distanza). Nessun ``ballistics`` hardcoded.
- **Tech / UI**: ``effect bonus projectile_lead 1``; ``effect info``.
- **Doc**: `Predizione proiettili <mod/projectile-lead.htm>`_; ``mod/modding``.

**Novità: mercato configurabile (compra/vendita, tributo, commercio di tratta)**


- Parametri ``market_currency``, ``market_commodities``, ``trade_hubs``, ``trade_rewards``, ecc. — niente risorse fisse nel motore.
- Ordini ``market_buy`` / ``market_sell`` / ``tribute`` / ``trade``. Doc: ``mod/market-system``, ``player/market-and-trade``; ``mods/aoe2/SOURCES.md``.

**Miglioria: rinomina filtri bonus in ``phase_bonus_targets`` / ``effect_bonus_targets``**

- Nomi principali abbinati a ``phase bonus`` / ``effect bonus``.
- Alias ancora validi: ``phase_targets``, ``tech_effect_targets``, ``effect_targets``.

**Novità: modalità duali di raccolta ``gather_mode trip|continuous``**

- Predefinito ``trip``: un impulso ``gather_qty`` poi consegna (comportamento precedente).
- ``continuous``: riempie ``carry_capacity`` a un ritmo al secondo, poi consegna (stile AoE II/IV).
- Rules: ``gather_mode``, ``carry_capacity``, ``carry_capacity_<type>``, ``gather_rate`` — vedi doc di modding.
- ``mods/aoe2`` abilita continuous (carico 10, carcassa di caccia 35).



**Miglioria: annuncio della fazione dopo civ casuale**

- Solo se in lobby si è scelto Casuale **e** il mod ha più di una fazione: dopo l’obiettivo iniziale “sei” + civ; scelta manuale o una sola fazione (es. ``res`` base) resta silenzioso. ``Alt+C`` (``faction_status``) stessa regola.
- Codice: ``faction_announce.py``, ``worldplayerbase/base.py`` (``faction_was_random``), ``game_resources.py``, ``game_interface_base.py``; test ``test_faction_status_announce.py``.

**Miglioria: sentire la civ nemica nei mod multi-civ**

- Con più di una fazione, il titolo unità nemiche/alleate include la civ; ``F11`` e la selezione diplomatica dicono la civ dopo il nome.
- Codice: ``faction_announce.py``, ``properties.py``, ``game_audio.py``.

**Novità: ``on_phase`` e ``research_cost_discount`` / ``advance_cost_discount``**

- Ricompense per civ su ``class race``/``faction`` senza nomi hardcodati nel motore.
- ``on_phase`` / ``research_cost_discount`` / ``advance_cost_discount``; ``phase bonus clear``; ``no_auto_upgrade 1``.
- Codice: ``worldphase.py``, ordini, ``definitions.py``; test ``test_faction_age_cost_discounts.py``.

**Novità: template fazione ``abstract`` e eredità ``is_a`` per start**

- **Uso**: default ``starting_resources`` / ``starting_units`` su un padre astratto (es. ``Civilization``); ogni civ ``is_a`` quel padre. Ciò che scrive il figlio prevale; il resto si eredita. Mappe senza unità iniziali usano ancora il default di razza.
- **``abstract 1``**: solo template — **nascosto dal selettore**; ``abstract`` non si eredita.
- **Eredità**: ``class race`` = ``class faction``; catene ``is_a``. La mappa esplicita ha priorità.
- **Codice / test**: ``definitions.py``, ``test_faction_starting_inheritance.py``.

**Miglioramento: isolare mappe e campagne con un mod attivo (niente fallback su ``res``)**

- **Problema**: se un mod non aveva ``multi/`` o ``single/`` propri, i menu elencavano ancora il contenuto base di ``res``.
- **Cambio**: con qualsiasi mod attivo si elencano solo ``mods/<mod>/multi`` e ``mods/<mod>/single``; se mancano, le liste restano vuote — **senza** ricadere su ``res`` o download. Senza mod, invariato.
- **Codice / test**: ``lib/resource.py``, ``game.py``, ``test_mod_map_campaign_isolation.py``.

**Correzione: ``starting_resources`` della razza ignorate se la mappa le omette (inizio a 0)**

- **Problema**: le razze avevano ``starting_resources`` nelle rules, ma le mappe senza quella riga partivano da 0.
- **Causa**: ``_parse_map`` precompilava ``[0, 0, …]``; ``populate_map`` usa il default di razza solo se la lista è vuota.
- **Correzione**: lista vuota ``[]`` finché la mappa non definisce ``starting_resources``; una riga esplicita (anche ``0``) ha priorità.
- **Codice / test**: ``world_map.py``, ``test_race_starting_resources.py``.

**Correzione: commentare ``LSHIFT C`` / ``LSHIFT B`` copiava ancora la voce in partita**

- **Problema**: ``global_bindings.txt`` commenta di default Left Shift+C/B (copia / append della libreria vocale primaria), ma in partita funzionavano ancora.
- **Causa**: ``game_input_handler`` chiamava ``voice_libs.handle_hotkey`` prima dei bindings, aggirando la tabella tasti.
- **Correzione**: in partita Shift+C/B seguono **solo i bindings**; un ``;`` iniziale li disattiva. I menu mantengono Left/Right Shift+C/B hardcoded. Right Shift+C/B (libreria secondaria) restano attivi di default.
- **Codice / test**: ``game_input_handler.py``, ``clientmenu.py``, ``voice_libs.handle_hotkey``, ``test_lshift_rshift_bindings.py``.


1.4.6.8
--------

**Novità: abilità automatiche alla morte/distruzione (``trigger_timing on_death``)**

- **Uso**: unità o edifici possono attivare effetti alla morte — es. un deposito di munizioni che esplode con danno ad area; anche evocazioni, ``effect deploy``, ecc.
- **Configurazione**: su ``class skill``, ``auto_trigger 1``, ``manual_use 0``, ``trigger_timing on_death``, poi collegare con ``can_use_skill`` (o il legacy ``death_trigger_skills``). Esempio: ``effect harm_area 40 6`` (danno fisso 40, raggio 6); funzionano anche ``deploy`` / ``summon`` / ``buffs``.
- **Comportamento**: si attiva in ``die()`` prima della cancellazione; consente HP già a 0; **ignora mana e cooldown**; centro su sé stessa (per AoE usare ``effect_target self``); le uccisioni a catena possono far scattare altri ``on_death``. Diverso da ``mdg_explode`` / ``rdg_explode`` (solo quando si attacca). Lo stesso skill può essere ``manual_use 1`` + ``on_death`` (es. deposito che si fa esplodere): un cast manuale riuscito viene registrato così l’autodistruzione **non esplode di nuovo**; distrutto dal nemico scatta una volta.
- **Codice / test**: ``world_attributes.py``, ``worldcreature.py``, ``worldskill.py``; ``GENERIC_SKILL_SYSTEM.md``; ``test_death_skills.py``.


1.4.6.7
--------

**Correzione: attaccare un NPC neutrale della trama non lo rendeva ostile**

- Nella campagna di Raynor (cap. 25) le guardie rispondevano al fuoco ma restavano ``neutral``, quindi l’esercito non le attaccava in automatico.
- Causa: il duello impostava solo ``set_ai_mode offensive`` senza togliere ``Player.neutral``.
- Nuovo ``(set_neutral 0|1 [player])``; la neutralità è legata a guard — passare a offensivo/difensivo/inseguimento (UI o ``set_ai_mode``) la toglie; anche se colpiti da una parte non neutrale (non fauna); cap. 25 usa ``set_neutral 0`` all’inizio del duello e ``set_neutral 1 computer1`` se si rifiuta l’alleanza.
- **Codice / test**: ``worldplayerbase/base.py``, ``triggers.py``, ``25.txt``, ``test_campaign_alliance_transfer_triggers.py``, ``test_neutral_no_auto_attack.py``.

**Correzione: le scorte di Marco attaccavano Raynor nel duello (cap. 27)**

- Dovevano lasciare l’arena; ``_notify_guard_units`` le coinvolgeva nel contrattacco e l’ordine spostava solo 8 su 12.
- Nuovo ``(set_counterattack 0|1 …)``; all’inizio del duello si disattiva il contrattacco per tutte e 12 e partono con ``imperative go``.
- **Codice / test**: ``triggers.py``, ``27.txt``, ``test_campaign_alliance_transfer_triggers.py``.

**Correzione: con i cheat attivi, una freccia saltava più caselle**

- Su mappe grandi (es. cap. 28) con cheatmode, Right una volta faceva a1→b1→c1→d1.
- Causa: ``select_square`` lento + key-repeat di pygame; il loop di gioco non puliva i KEYDOWN ripetuti (il menu sì).
- Ora si tiene solo il primo KEYDOWN per tasto nel batch e si fa ``clear([KEYDOWN])`` dopo la gestione.
- **Codice / test**: ``game_input_handler.py``, ``test_game_keydown_repeat_collapse.py``.


1.4.6.6
--------

**Correzione: il controllo all’avvio a volte non rilevava una versione più recente**

- Con il controllo all’avvio attivo, a volte nessun avviso dopo il lancio, mentre Opzioni → Controlla ora trovava correttamente la versione.
- Causa: la richiesta a GitHub può richiedere ~20 s, ma il thread principale aspettava solo ~8 s; il timeout veniva trattato come «già aggiornato».
- Ora il controllo parte prima, attende il completamento (~30 s) e, se ancora in corso, usa lo stesso controllo sincrono del menu.
- **Codice / test**: ``auto_update.py``, ``clientversion.py``, ``clientmain.py``, ``test_auto_update.py``.

**Miglioramento: avvisi di aggiornamento visibili a schermo**

- Non più solo voce: testo a schermo, pulsanti Yes/No (cliccabili), note del changelog visibili, e tentativo di portare la finestra in primo piano.
- **Codice**: ``pygame_ui.py``, ``clientmenu.py``, ``clientversion.py``.

**Correzione: scegliendo di ascoltare le note di aggiornamento non venivano lette**

- Dopo aver confermato un aggiornamento, accettare di ascoltare le note non riproduceva il body del Release GitHub (o veniva interrotto subito dal prompt di continuare).
- Causa: lista di ``literal_text_msg`` annidata di troppo, e ``voice.item`` non bloccante preemptato dal prompt successivo.
- Ora si usa ``voice.menu(literal_text_msg(...))`` (bloccante fino a fine o salto), poi la conferma di continuare.
- **Codice / test**: ``clientversion.py``, ``test_auto_update.py``.

**Correzione: scorrimento delle traduzioni TTS (chiave ``5750``)**

- In de / es / fr / it / pt-BR, la chiave ``5750`` (lingua) riportava per errore il testo «uno contro molti» per uno sfasamento di righe.
- Corretto in ``res/ui-de``, ``ui-es``, ``ui-fr``, ``ui-it``, ``ui-pt-BR`` ``tts.txt`` → Sprache / idioma / langue / lingua / linguagem.

**Correzione: revisione TTS multilingue (id mancanti e errori chiari)**

- Diverse lingue erano indietro rispetto al ``tts.txt`` inglese (circa 27 id più recenti: suolo/aria invalicabili, minaccia, conto alla rovescia della vittoria, voce di accessibilità, lingua predefinita di sistema, ecc.), con errori o confusioni (es. italiano: fante come bracciante, furtivo = invisibile, raduno = riorganizza; es/pt: furtivo come «rubato»; tedesco: raduno come «lei comanda»; popolazione vs cibo; velocità vocale = velocità unità; lunghi aiuti delle librerie vocali ancora in inglese).
- Completati gli id mancanti in ``ui-it``, ``ui-fr``, ``ui-es``, ``ui-de``, ``ui-pt-BR``, ``ui-ru``, ``ui-pl``, ``ui-cs``, ``ui-sk``, ``ui-be``, ``ui-vi`` (il cinese era già completo); corretti gli errori evidenti; tradotti gli aiuti voce/aggiornamento ancora in inglese.
- **Allineamento i18n**: eseguito ``python tools/i18n/extract_pot.py`` così ``i18n/tts.pot`` e ciascun ``i18n/tts-*.po`` corrispondono a ``res/ui-*/tts.txt``; rieseguire ``build_tts.py`` non cancellerà questi aggiornamenti.
- **File**: ``res/ui-*/tts.txt``, ``i18n/tts.pot``, ``i18n/tts-*.po``.


1.4.6.5
--------

**Correzione / novità: il gas del mod StarCraft si esaurisce (estrattori generici)**

- **Problema**: Assimilator / Extractor / Refinery producevano vespene illimitato a ``production_qty`` (predefinito 8) — a differenza di StarCraft.
- **Regole**: il geyser ha una riserva (predefinito ``deposit_volume 5000``; ``geyser 1`` sulla mappa è un marcatore e usa quel valore, oppure ``geyser 5000``); ogni ciclo scala dalla riserva; a zero, la resa scende a ``depleted_production_qty`` (2).
- **Parole chiave**: ``is_an_extractor``, ``deposit_volume``, ``depleted_production_qty`` (riutilizzabili in altri mod).
- **Codice / test / docs**: vedi note in inglese/cinese; ``mods/starcraft/readme.txt``.

**Miglioramento: spawn larva/hatchery generico con ``spawns_unit``**

- Niente più nomi fissi ``hatchery``/``larva``; qualsiasi edificio può usare ``spawns_unit`` + ``larva_cap`` + ``larva_spawn_time``.


1.4.6.4
--------

**Novità: Opzioni → Controlla aggiornamenti ora**

- Se disattivi il controllo all’avvio, puoi comunque controllare GitHub manualmente da Opzioni; se c’è una versione più nuova, il flusso di conferma è lo stesso.
- Annuncia se hai già l’ultima versione o se il controllo fallisce.

**Miglioramento / correzione: build Windows con finestra di aggiornamento separata (con avanzamento)**

- Dopo la conferma il gioco esce e ``soundrts.exe --soundrts-update`` apre **SoundRTS Update** per scaricare/scompattare con barra di avanzamento (evita «Non risponde» e blocchi sul caricamento del modulo). L’installazione usa ``tasklist`` senza ``find`` (conflitto con Git), salta ``user`` e riavvia. Temporanei in ``user/tmp/`` (o ``%APPDATA%\\SoundRTS\\tmp/``).
- **Codice**: ``update_window.py``, ``update_core.py``, ``auto_update.py``, ``clientversion.py``, ``clientmain.py``, ``soundrts.py``, ``msgparts.py``, ``tts.txt`` (``5794``–``5798``).
- **Test**: ``test_auto_update.py``.

**Correzione: lentezza nel menu Biblioteche vocali con le frecce**

- In Opzioni → biblioteche vocali, su/giù risultava lento anche su voci corte, finché restava visibile il lungo testo di aiuto.
- Ogni ridisegno tronca le righe lunghe con un ciclo lineare di ``font.size``.
- Ora l’adattamento del testo del menu usa ricerca binaria e cache.
- **Codice**: ``lib/pygame_ui.py`` (``_fit_menu_text``).
- **Test**: ``test_voice_libs_menu_arrow_profile.py``.

**Miglioramento: testi di biblioteche vocali / controllo aggiornamenti come id TTS multilingue**

- Alcune stringhe erano solo letterali cinesi in ``msgparts.py`` e non seguivano la lingua UI via ``tts.txt``.
- Ora sono id numerici (circa ``5760``–``5793``) in ``res/ui`` e in ogni ``ui-*`` ``tts.txt`` (zh/en completi; altre lingue traducono le etichette brevi, con inglese di riserva per i testi lunghi).
- **Codice**: ``msgparts.py``, ``tts.txt`` per lingua.


1.4.6.3
--------

**Novità: controllo aggiornamenti GitHub all’avvio e installazione con un tasto (build Windows)**

- All’avvio interroga il Release GitHub ``tuohai/soundrts-ultimate-version``. Se la versione online è più recente: **Invio** per aggiornare, **Esc** per annullare.
- Opzionale: ascoltare le note del Release prima del download.
- **Build Windows**: scarica e scompatta in ``tmp`` della configurazione (portatile ``user/tmp/``, installato ``%APPDATA%\\SoundRTS\\tmp/``); all’uscita uno script breve sovrascrive la cartella e riavvia. La cartella ``user`` viene **saltata** (salvataggi/impostazioni locali). Dopo l’applicazione i temporanei vengono eliminati.
- **Esecuzione dal codice sorgente**: apre solo la pagina di download (non sovrascrive il progetto).
- Menu opzioni: **Controlla aggiornamenti all’avvio del gioco** (attivo di default; Invio attiva/disattiva). Voce ``check_updates_on_start`` in ``SoundRTS.ini``.
- **Codice**: ``auto_update.py``, ``clientversion.py``, ``clientmain.py``, ``config.py``.
- **Test**: ``test_auto_update.py``.

**Miglioramento: scorrimento ai bordi e zoom con rotella sulle mappe grandi Ctrl+F2 (stile Age of Empires)**

- Sulle mappe grandi, passare il mouse sulle caselle **non salta più la telecamera**.
- La vista si sposta solo col puntatore sul **bordo della mappa**; rotella su/giù per zoom avanti/indietro.
- Clic sulla minimappa e salti da tastiera centrano ancora la vista.
- **Codice**: ``clientgamegridview.py``, ``game_input_handler.py``, ``game_navigation.py``.
- **Test**: ``test_gridview_viewport.py``, ``test_zoom_mouse.py``.


1.4.6.2
--------

**Novità: cambio lingua dell’interfaccia dal menu opzioni**

- Menu principale → **Opzioni** → **Lingua**: scegli una lingua o **Predefinita di sistema** senza modificare i file nella cartella di installazione.
- La preferenza viene salvata in ``language.txt`` dell’utente (``user/language.txt`` oppure ``%APPDATA%\\SoundRTS\\language.txt``). ``cfg/language.txt`` resta un ripiego in sola lettura.
- Il file utente ha priorità su ``cfg/language.txt``.
- **Codice**: ``clientmain.py``, ``lib/resource.py``, ``paths.py``.

**Miglioramento: pannello attributi / zaino e equipaggiamento / viewport mappe grandi**

- Pannello attributi in selezione; zaino/equipaggiamento col mouse; mappe grandi stile Age of Empires (senza rimpicciolire).

**Correzione: salvataggio automatico «continua partita» falliva sulle mappe grandi**

- Uscendo a metà partita su mappe grandi (es. ``cw1-mm`` 100×100), il salvataggio di ripresa falliva e il log riportava erroneamente «mondo troppo grande».
- **Causa**: veniva serializzato ``local_client.interface`` (font/lock pygame).
- **Correzione**: ``interface`` non viene salvata (ricostruita al caricamento); solo ``RecursionError`` / ``MemoryError`` vengono segnalati come mappa troppo grande.
- **Codice**: ``worldclient.py``, ``game.py``, ``clientgame/game_resources.py``.


1.4.6.1
--------

**Correzione / miglioramento: unità sulla mappa Ctrl+F2 e livelli grafici**

- **Correzione**: unità/edifici della mappa principale quasi bloccati sul bordo superiore per conversione mondo→schermo errata; l’asse Y ora coincide con le caselle.
- **Mouse / HUD / F8**: selezione, griglia comandi 5×3, coda; ``ui/icons`` (HUD) vs ``ui/map`` (mappa) vs ``ui/anims``.
- **Codice**: ``clientgamegridview.py``, ``game_hud.py``, ``game_unit_anim.py``, ecc.


1.4.6.0
--------

**Nuovo / miglioramento: qualità visuale Ctrl+F2 (vista dall’alto)**

Rispetto alla vecchia mappa di debug (blocchi piatti, muri neri, puntini), questa versione alza leggibilità e densità di informazione:

- **Terreno e atmosfera**: colori di default leggibili senza ``color`` in style; alture più chiare e leggermente calde; nebbia scurita ma con tinta; mappa centrata con margini.
- **Struttura**: griglia; muri vs uscite/passaggi distinti.
- **Unità e risorse**: forme distinte; colori squadra; selezione; barre vita; marker aerei.
- **Etichette e pannello**: coordinate base 1 (es. 2,7), nomi e risorse; pannello sinistro al passaggio del mouse.
- **Minimappa e pulsante obiettivi**: come nel manuale.
- **Codice**: ``clientgamegridview.py``, ``game_visual_fx.py``, ecc.

**Nuovo: F4 attiva/disattiva la voce di accessibilità nei menu**

- In **qualsiasi menu** (incluso il menu di pausa), **F4** o la voce «attiva/disattiva voce di accessibilità» spegne/accende tutto il TTS.
- **Spento**: nessuna voce; SFX e musica restano; utile con Ctrl+F2.
- **Predefinito attivo**; salvato in ``SoundRTS.ini`` (``speech_enabled``).
- **F4 in partita invariato** (tasti a livelli: ancora Aiuto); solo nei menu.
- **Codice**: ``config.py``, ``lib/voice.py``, ecc.; TTS 5740–5743.
- **Docs**: ``player/voice-libraries.rst``, manuali.

**Nuovo: menu visuali pygame e mouse (senza wxPython)**

- Menu principale/sotto/pausa disegnano un elenco nella finestra SDL (~960×640).
- **Mouse**: evidenzia al passaggio; clic seleziona e annuncia; altro clic o doppio clic conferma. Tastiera invariata.
- Gioco non vedente: TTS + tastiera; il testo a schermo è pixel e **di solito non arriva a screen reader/braille**.
- **Codice**: ``lib/pygame_ui.py``, ``clientmenu.py``, ``lib/screen.py``.

**Nuovo: cut-scene / sinossi / obiettivi a schermo**

- ``synopsis`` campagna, ``sequence``, ``intro`` mappa, obiettivo iniziale e F9 in partita mostrano testo.
- **Obiettivo iniziale**: sempre scroll; in partita si può rileggere.
- **Cut-scene / sinossi / intro**: locale / allenamento / solo vs PC: Enter / Esc; online (due o più umani): scroll.
- **Codice**: ``lib/voice.py`` (play_cutscene_line / play_scrolling_line / play_narrative_line), ``clientmedia.py``, ``campaign.py``, ecc.

**Miglioramento: Ctrl+F2 persistente**

- Salvato come ``display_enabled`` in ``SoundRTS.ini``; ripristinato all’avvio.
- **Codice**: ``config.py``, ``clientmedia.py``.

**Correzione: ritardo salto mappe per lettera**

- Liste lunghe ~0,8 s per scansione TTS globale; ora etichette locali + cache.
- **Codice**: ``lib/pygame_ui.py``, ``clientmenu.py``.


1.4.5.9
--------

**Miglioramento: ``space`` della casella conteggiato per alleanza**

- **Prima**: Capacità condivisa; l’artiglieria nemica che riempie una casella bloccava melé/cavalleria.
- **Ora**: Ogni alleanza ha il proprio budget fino a ``square_width``; l’occupazione nemica non usa il tuo. Es. con ``square_width 12``, ogni fazione può avere dodici ``space 1``. Gli alleati condividono un budget.
- **Codice**: ``worldroom.py``; addestramento/spawn passano il giocatore.
- **Test**: ``test_unit_square_space.py``, ``test_train_square_space.py``.

**Correzione: risorse raccolte depositate senza magazzino**

- **Sintomo**: Dopo la raccolta, i lavoratori potevano aggiungere risorse allo stock anche senza municipio / segheria o altro edificio di deposito.
- **Causa**: A terra, ``bring_back`` chiamava ancora ``_store_cargo()`` se ``nearest_warehouse`` non trovava nulla. In 1.3.8.1 il carico veniva svuotato e l’ordine falliva; una riscrittura successiva depositava per errore.
- **Correzione**: Senza magazzino non si deposita; il carico resta, si notifica una volta ``order_impossible`` e ci si ferma. La consegna riprende dopo la costruzione di un magazzino.
- **Codice**: ``worldorders/gathering.py``.
- **Test**: ``test_gather_requires_warehouse.py``.


1.4.5.8
--------

**Novità: occupazione astratta della casella (``space``)**

- La proprietà ``space`` (precision; ammessi decimali) usa le **stesse unità di ``square_width``**. ``square_width 12`` = ogni casella (es. a1) misura 12; ``space 1`` ne occupa 1 (al massimo 12); ``space 0.5`` → al massimo 24.
- Predefinito ``space 0`` = illimitato (legacy). La capacità è per alleanza (vedi 1.4.5.9); se il tuo lato è pieno, non puoi entrare né addestrare lì. Voce: ``not_enough_space`` (TTS 5338); etichetta TTS 5733.
- Vanilla: peasant/footman ``space 0.25``; catapult ``space 1``.
- **Codice**: ``definitions.py``, ``worldentity.py``, ``worldroom.py``, ``worldunit/world_movement.py``, ``worldorders/production.py``, ``worldplayercomputer_water.py``, ``msgparts.py``; ``res/rules.txt``, ``res/ui/style.txt``, ``res/ui*/tts.txt``.
- **Documentazione**: ``mod/modding.rst``, ``mod/mapmaking.rst``, manuali (tutte le lingue).
- **Test**: ``test_unit_square_space.py``, ``test_train_square_space.py``.

**Novità: conto alla rovescia di vittoria edificio (``victory_time``) e Meraviglia**

- Qualsiasi edificio completato con ``victory_time N`` (secondi) avvia un conto alla rovescia. Se il timer scade e l’edificio è ancora in piedi, vince il proprietario (e il campo di vittoria alleata). Distruggere l’edificio annulla il conto alla rovescia e lo annuncia.
- ``wonder`` (Meraviglia) in vanilla (Età Imperiale): edificio tardivo costoso; ``victory_time 300`` (5 minuti). Scorciatoia ``o``.
- Voci 5720–5722 (avvio / annullamento / rimanente); avvisi a 120/60/30/10 s e 5…1.
- **Codice**: ``building_victory.py``, ``worldunit/worldcreature.py``, ``world/world_core.py``, ``world/world_game.py``, ``definitions.py``, ``msgparts.py``; ``res/rules.txt``, ``res/ui/style.txt``, ``res/ui/tts.txt``, ``res/ui-zh/tts.txt``.
- **Documentazione**: ``mod/modding.rst`` (``victory_time``), manuali giocatore.
- **Test**: ``test_building_victory.py``.

**Novità: requisiti ``any_buildings`` per gruppo**

- ``requirements`` può usare ``any_buildings <n> <group>_buildings``: il giocatore deve possedere almeno ``<n>`` edifici distinti del gruppo (AND con altri nomi semplici sulla stessa riga).
- Appartenenza: edifici il cui ``requirements`` semplice elenca ``<chiave>`` (dopo aver tolto il suffisso ``_buildings``). Esempio: ``requirements castle_age`` entra in ``castle_age_buildings``.
- Vanilla: ``imperial_age`` e ``castle`` (keep→castle) usano ``any_buildings 2 castle_age_buildings``.
- Voce: style ``parameters.any`` / ``parameters.buildings_of`` (TTS 5730–5731).
- **Codice**: ``worldrequirements.py``, ``worldplayerbase/base.py``, ``worldphase.py``, ``worldplayercomputer.py``, ``clientgameorder.py``, ``attributes/display_interface.py``, ``definitions.py``, ``worldunit/worldcreature.py``; ``res/rules.txt``, ``res/ui/style.txt``, ``res/ui/tts.txt``, ``res/ui-zh/tts.txt``.
- **Documentazione**: ``mod/modding.rst`` (tutte le lingue).
- **Test**: ``test_any_buildings_requirements.py``.


1.4.5.7
--------

**Correzione: unità bloccate ad attaccare edifici senza minaccia invece dei combattenti**

- **Sintomo**: mentre le unità demoliscono una fattoria, municipio o edificio simile, i combattenti nemici possono avvicinarsi e ucciderle; gli attaccanti continuano a colpire l’edificio invece di cambiare bersaglio.
- **Causa**: in 1.4 si saltava la riselezione del bersaglio durante l’ingaggio (prestazioni). Gli edifici contano come nemici vivi, quindi l’ingaggio restava sulle fattorie. 1.3.8.1 restava solo su bersagli con ``menace > 0`` e riselezionava se il bersaglio corrente non aveva minaccia.
- **Correzione**: ripristinato il comportamento 1.3.8.1—ingaggio sticky e cache decisioni solo con ``menace > 0``; edifici a minaccia 0 possono essere riselezionati, preferendo le unità da combattimento. Contro unità minacciose si esce ancora in anticipo (hot path invariato).
- **Codice**: ``worldunit/world_ai_decision.py``.
- **Test**: ``test_retarget_zero_menace.py``.

**Miglioramento: i bindings distinguono Shift sinistro/destro (``LSHIFT`` / ``RSHIFT``)**

- Oltre a ``SHIFT``, si possono usare ``LSHIFT`` e ``RSHIFT`` come modificatori (non mescolare con ``SHIFT`` sulla stessa riga).
- La ricerca preferisce il lato specifico, poi cade su ``SHIFT`` generico.
- Attivi di default: ``RSHIFT C`` / ``RSHIFT B`` (copia/aggiungi **secondaria**).
- ``LSHIFT C`` / ``LSHIFT B`` (primaria) sono **commentati** in ``res/ui/global_bindings.txt``; togliere il ``;`` iniziale per attivarli.
- **Consiglio:** usare uno screen reader come voce primaria per non impegnare ``F9``–``F12`` sulla primaria; i tasti sono densissimi. Vedi ``player/voice-libraries.rst``.
- **Codice**: ``lib/bindings.py``, ``res/ui/global_bindings.txt``, ``hotkey_editor.py``.
- **Test**: ``test_lshift_rshift_bindings.py``.

**Miglioramento: volume minimo per caselle lontane nel pan vocale**

- Le avvisaglie parlate con posizione non si attenuano senza limite: il volume resta vicino a quello di una casella adiacente (un po’ più basso consentito). I beep della minimappa usano ancora l’attenuazione completa.
- **Codice**: ``lib/sound.py``, ``clientgame/game_resources.py``, ``clientgame/game_unit_control.py``.
- **Test**: ``test_spatial_voice_alerts.py``.

**Miglioramento: moltiplicatore ``build_time`` in ``ai.txt``**

- Nuova direttiva ``build_time <pct>`` (a inizio partita, fuori dal loop): percentuale della durata normale di costruzione (``100`` = normale, ``50`` = il doppio di veloce).
- Esempi: advanced/expert ``build_time 50``; nightmare ``build_time 40``.
- **Test**: ``test_ai_start_settings.py``, ``test_ai_train_research_hp.py``.

**Miglioramento: moltiplicatore ``gather_time`` in ``ai.txt``**

- Nuova direttiva ``gather_time <pct>``: percentuale della durata normale di raccolta (``100`` = normale, ``50`` = il doppio di veloce). Diversa dal campo ``gather_time`` dei lavoratori in ``rules.txt``.
- Esempi: advanced/expert ``gather_time 50``; nightmare ``gather_time 40``.
- **Test**: ``test_ai_start_settings.py``, ``test_ai_train_research_hp.py``.


1.4.5.6
--------

**Correzione: Alt+Z poteva mettere in coda un solo addestramento in più**

- **Sintomo**: dopo aver confermato l’addestramento di un contadino, Alt+Z (``do_again now``) aggiungeva solo un’altra voce in coda; le pressioni successive non allungavano la coda (sostituivano l’unico follow-up in coda).
- **Causa**: in 1.4, dietro una testa imperativa era consentito un solo ordine normale (per proteggere ``auto_explore``). Gli ordini di produzione (train/research) sono anch’essi ``is_imperative``, quindi venivano colpiti per errore. 1.3.8.1 non aveva questo limite.
- **Correzione**: gli ordini di produzione con ``never_forget_previous`` possono accumularsi; lo slot singolo resta per i follow-up normali dietro vere teste imperative.
- **Codice**: ``worldunit/world_order.py``.
- **Test**: ``test_train_queue_repeat.py``.

**Correzione: primo Alt+Z (e simili) blocco ~0.6–1s**

- **Sintomo**: all’inizio partita, il primo Alt+Z congela ~0.5–1s; 1.3.8.1 Alt+G non lo faceva.
- **Causa**: ``LALT`` → ``history_stop_primary`` → ``needs_sapi32`` avviava a freddo l’helper SAPI 32-bit (PowerShell) anche con Nuance.
- **Correzione**: le voci Nuance saltano il probe; cache di ``needs_sapi32``.
- **Codice**: ``lib/game_tts.py``.
- **Test**: ``test_nuance_skip_sapi32_probe.py``.


1.4.5.5
--------

**Miglioramento: avvisi di casella con pan stereo (segue la vista)**

- Linee passive legate a casella (nemico, perdite, scout, allarmi) panoramizzate rispetto alla casella di vista corrente.
- Il pan si aggiorna se cambi casella a metà frase.
- **Codice**: ``lib/voicechannel.py``, ``lib/message.py``, ``lib/game_tts.py``, ``lib/nuance_tts.py``, ``clientgame/game_unit_control.py``, ``clientgame/game_navigation.py``, ``tools/nuance_ve``, ``tools/sapi32``.
- **Documentazione**: ``player/voice-libraries.rst``.
- **Test**: ``test_spatial_voice_alerts.py``.

**Miglioramento: la secondaria si concentra sul campo di battaglia (economia/produzione → primaria)**

- Completamento unità/edificio, ricerca, avanzamento era, risorse e «menu cambiato» passano alla libreria **primaria**.
- **Documentazione**: ``player/voice-libraries.rst``.

**Miglioramento: Alt sinistro / Alt destro filtrano primaria vs secondaria**

- **Alt sinistro** salta/ferma la primaria; **Alt destro** salta/ferma la secondaria.
- **Con secondaria disattivata**: entrambi gli Alt saltano la riga corrente.
- **Documentazione**: ``player/voice-libraries.rst``.

**Miglioramento: buffer e frequenza mixer configurabili (meno stutter degli SFX in partita)**

- In ``SoundRTS.ini`` ``[audio]``: ``mixer_buffer`` (default ``2048``) e ``mixer_frequency`` (default ``44100``), applicati all'avvio con ``pygame.mixer.pre_init``.
- Buffer più grande = audio più stabile, latenza un po' più alta (``1024`` / ``2048`` / ``4096``). Valori non validi vanno al più vicino tra ``512/1024/2048/4096/8192``.
- Canali SFX: ``[general] num_channels`` (default ``16``; prova ``32`` se serve).
- Dopo la modifica **riavvia il gioco**.
- **Codice**: ``config.py``, ``lib/sound.py``, ``clientmedia.py``.
- **Documentazione**: ``mod/audio-management.rst``.


1.4.5.4
--------

**Miglioramento: librerie vocali primaria / secondaria e interruttore**

- In partita: le operazioni del giocatore usano la libreria **primaria**; gli eventi passivi (perdite, scoperte…) usano la **secondaria** (possono sovrapporsi; solo Alt interrompe la secondaria).
- Opzioni → Impostazioni libreria vocale: volume / tono / velocità / voce / dispositivo per libreria; attiva o disattiva la secondaria.
- **F3 nei menu** attiva/disattiva la secondaria (non in partita); disattivata, la primaria annuncia tutto.
- Installa voci SAPI o pacchetti ``voice.ini`` in ``user/voices``; uno screen reader rilevato può assumere la primaria.
- **Codice**: ``lib/voice.py``, ``lib/voicechannel.py``, ``lib/game_tts.py``, ``lib/voice_libs.py``, ``lib/voice_packs.py``, ``clientmenu.py``, ``clientmain.py``, ``config.py``.
- **Documentazione**: ``player/voice-libraries.rst``.
- **Test**: ``test_secondary_voice_toggle.py``, ``test_secondary_alt_interrupt.py``.

**Miglioramento: i rinforzi delle carte e ``starting_units`` dell’IA consumano popolazione**

- Le unità da carte ``spawn`` / ``train_bonus`` usano il normale ``population_cost`` (non sono più gratuite in popolazione).
- I bonus ``starting_units`` in ``ai.txt`` consumano anch’essi popolazione (come le unità iniziali di mappa); alza il tetto con ``starting_population`` se serve.
- **Codice**: ``card_loadout.py``, ``worldplayercomputer.py``.
- **Documentazione**: ``player/loadout-cards.rst``, ``mod/aimaking.rst``, ``mod/delayed-card-loadout.rst``, ``mod/achievement-system.rst``.
- **Test**: ``test_card_loadout.py``, ``test_ai_start_settings.py``.

**Miglioramento: moltiplicatori ``train_time``, ``research_time`` e ``unit_hp`` in ``ai.txt``**

- Nuove direttive one-shot (all’avvio partita, fuori dal loop dello script):
  - ``train_time <pct>`` — percentuale della durata normale di addestramento (``100`` = normale, ``50`` = metà tempo)
  - ``research_time <pct>`` — percentuale della durata normale di ricerca/avanzamento (``80`` = 20% più veloce)
  - ``unit_hp <pct>`` — percentuale dei PV normali delle unità di questo computer (``120`` = +20% PV)
- Esempi in ``res/ai.txt``: advanced ``train_time 50`` / ``research_time 80``; expert anche ``unit_hp 120``; nightmare ``train_time 40`` / ``research_time 60`` / ``unit_hp 140``.
- **Codice**: ``definitions.py``, ``worldplayercomputer.py``, ``worldorders/base.py``, ``worldorders/production.py``, ``worldunit/worldcreature.py``; ``res/ai.txt``.
- **Documentazione**: ``mod/aimaking.rst``.
- **Test**: ``test_ai_start_settings.py``, ``test_ai_train_research_hp.py``.


1.4.5.3
--------

**Correzione: soldati del computer intermedio bloccati su auto_explore (attacchi molto ritardati o instabili)**

- **Sintomo**: Su mappe melee piccole (es. ``jl1``), invitando un computer intermedio con umano idle, il primo attacco era molto instabile (~6 min a volte, 16–22 min altre). In 1.3.8.1 il computer aggressivo attaccava in modo stabile verso i 7–9 minuti nello stesso scenario.
- **Causa**: Dal 1.4, ``take_order`` protegge l’ordine imperativo in testa (``auto_explore`` è imperativo): un ``go`` normale viene solo messo in coda e non può sostituire l’esplorazione. ``_send_explorer`` richiamava ancora il vecchio esploratore con ``go``, falliva e assegnava nuovi esploratori finché quasi tutti i soldati erano in ``auto_explore``, quindi ``constant_attacks`` non aveva combattenti idle.
- **Correzione**: ``_send_explorer`` emette ``stop`` prima del richiamo e rimuove gli esploratori in eccesso, così di norma esplora una sola unità.
- **Codice**: ``worldplayercomputer.py`` (``_send_explorer``).
- **Verifica**: Confronto headless multi-seed vs 1.3.8.1; dopo la correzione, il primo danno dell’intermedio su jl1 è circa 5–7 minuti con span ~1,5 minuti.

**Correzione: il salto per iniziale nel menu mappe saltava la prima voce e ritardava al cambio lettera**

- **Sintomo**: In Giocatore singolo → Avvia una partita su (elenco mappe), una pressione di lettera finiva spesso sulla seconda corrispondenza (es. ``m`` → ``m2`` invece di ``m1``, ``p`` → ``pm2`` invece di ``pm1``); premendo un’altra lettera c’era una pausa di circa 0,7–1 secondo prima del salto.
- **Causa**: L’annuncio del titolo con ``keep_key`` rimetteva in coda tutti i ``KEYDOWN`` di auto-ripetizione, quindi una pressione fisica veniva gestita due volte; ricordare l’ultima mappa inseriva un duplicato in cima all’elenco, che vinceva se condivideva la lettera. ``_first_letter`` chiamava ``translate_sound_number`` → ``_global_lookup_text`` sui nomi file mappa, costando ~1 secondo su una lista di centinaia di voci.
- **Correzione**: Conservare solo il primo ``KEYDOWN`` all’interruzione della voce e cancellare le ripetizioni dopo il salto per lettera; con selezione fresca, cercare la prima corrispondenza dall’inizio dell’elenco; ricordare con ``default_choice_index`` invece di un duplicato; prendere il primo carattere del nome mappa e cercare gli id TTS numerici solo nel layer locale.
- **Codice**: ``clientmenu.py``, ``lib/voice.py``.
- **Test**: ``test_menu_first_letter_jump.py``.


1.4.5.2
--------


**Miglioramento: menace multidimensionale e override opzionali in rules**

- Il ``menace`` predefinito non è più solo il danno: include danno, cover/precisione, cooldown, wind-up (``*_ready``), HP, armatura, schivata, portata e velocità (scelta bersaglio e minaccia per casella).
- Campi opzionali: ``menace`` / ``menace_vs`` (assoluto), ``menace_mult`` / ``menace_mult_vs`` (peso sulla base auto). Parametri: ``menace_armor_weight``, ``menace_dodge_weight``, ``menace_range_weight``, ``menace_speed_weight``, ``menace_hp_ref``.
- **Documentazione**: ``mod/modding.rst``, ``mod/aimaking.rst`` (EN/ZH).

**Miglioramento: inseguimento continuo tra caselle (inseguimento reale)**

- **Prima**: In modalità ``chase``, quando il nemico lasciava la casella l’IA emetteva ``go`` automatici verso le caselle vicine e poi attaccava di nuovo — ancora guidato da ordini; l’unità poteva restare «in attacco» senza uscire.
- **Ora**: ``chase`` mantiene un solo ``AttackAction`` sul nemico bloccato e segue tramite uscite tra caselle, senza spam di ``go``.
- **Hold**: ``position_to_hold`` alla creazione blocca ancora l’uscita in offensiva / guardia. Difensiva / inseguimento sono esenti (l’inseguimento azzera l’hold quando attraversa). ``go`` / ``attack`` normali chiamano ancora ``stop()`` e azzerano l’hold.
- **Codice**: ``worldaction.py``, ``worldunit/world_ai_decision.py``, ``worldunit/world_movement.py``.
- **Documentazione**: ``player/unit-default-behavior.rst``.
- **Test**: ``test_chase_continuous_pursuit.py``.

**Miglioramento: schermata attributi con valori terreno in tempo reale**

- Alt+V mostra ``mdg_on_terrain`` / ``rdg_on_terrain`` / ``mdg_cd_on_terrain`` / ``rdg_cd_on_terrain`` e modificatori di carica per terreno.
- Il terreno della casella attuale (``mdg_vs`` / ``rdg_vs`` / ecc.) e ``*_on_terrain`` alimentano danno, cooldown e velocità in UI (``*_vs`` terreno = percentuale decimale; ``speed_on_terrain`` resta velocità assoluta).
- **Codice**: ``attributes/terrain_effective.py``, ``attributes/combat_attributes.py``, ``attributes/basic_attributes.py``, ``attributes/bonus_handler.py``.
- **Test**: ``test_terrain_attributes_ui.py``, ``test_terrain_effective_attributes.py``.

**Correzione: Tab non trova più uscite su caselle mai esplorate**

- **Sintomo**: Su caselle mai visitate, Tab poteva annunciare uscite dall’altro lato.
- **Causa**: La nebbia memorizzava le uscite opposte prima dell’ingresso reale.
- **Correzione**: Senza ``scouted_squares`` né ``scouted_before_squares``, riepilogo / visibilità vuoti; la nebbia statica dopo una visita permette ancora Tab.
- **Codice**: ``clientgame/game_unit_control.py``.
- **Test**: ``test_unknown_square_tab_blank.py``.

**Correzione: beep ``order_impossible`` dopo aver ucciso un animale con Backspace**

- **Sintomo**: Dopo l’attacco predefinito a un animale cacciabile, suonava ``order_impossible``.
- **Causa**: ``AttackOrder`` trattava la scomparsa del bersaglio come fallimento.
- **Correzione**: Completare l’ordine se il bersaglio sparisce o ``hp <= 0``.
- **Codice**: ``worldorders/movement.py``.
- **Test**: ``test_hunting.py``.

**Correzione: ordine predefinito sui neutrali e danno di caccia**

- ``go`` normale / predefinito sui neutrali (non imperativo) si limita a muovere, senza AttackAction a danno zero.
- ``attack`` normale su ``is_huntable`` (inclusa caccia predefinita con Backspace) infligge danno; solo l’attacco imperativo fa trattare i neutrali come bersagli auto all’IA.
- **Codice**: ``worldunit/world_ai_decision.py``, ``worldunit/worldcreature.py``.
- **Documentazione**: ``player/hunting.rst``, ``player/unit-default-behavior.rst``.
- **Test**: ``test_neutral_no_auto_attack.py``, ``test_neutral_go_and_hunt_attack.py``.

**Correzione: crash nell'aggiornamento della percezione del giocatore Computer (manca ``_buckets``)**

- **Sintomo**: A partita in corso (specie con IA ``computer_only`` della mappa, alleati IA o dopo un caricamento) poteva crashare nella fase di percezione del loop principale con ``AttributeError: 'Computer' object has no attribute '_buckets'``.
- **Causa**: L'indice spaziale del giocatore ``_buckets`` era inizializzato solo nel wrapper ``Player.__init__``; salvataggio/caricamento rimuove quel campo di cache; i controlli di visibilità alleata in blocco (``bulk_visibility_check``) chiamano ``_potential_neighbors`` degli alleati e sollevavano l'eccezione se un ``Computer`` non aveva ancora ``_buckets``.
- **Correzione**: Pre-inizializzare ``_buckets`` in ``BasePlayer.__init__`` insieme alle altre cache di percezione; ``_potential_neighbors`` usa un dizionario vuoto se manca; ``update_alliance`` azzera la cache di istanza ``allied_vision`` per evitare liste di alleati obsolete dopo un cambio di alleanza.
- **Codice**: ``worldplayerbase/base.py``, ``worldplayerbase/perception.py``, ``worldplayerbase/__init__.py``.
- **Test**: ``test_meteors_computer_only.py``, ``test_phase3_parity.py``, ``test_neutral_passive_creep.py``.


1.4.5.1
--------

**Miglioramento: copertura terreno, modificatori per unità e notazione percentuale**

- ``class terrain`` in ``rules.txt`` supporta ``cover <terra> <aria>``, come ``speed``: ``terrain marsh h8`` sulla mappa eredita la copertura predefinita; le righe ``cover`` della mappa sovrascrivono ancora le caselle singole.
- Il terreno può modificare **tipi di unità** con ``speed_vs``, ``cover_vs``, ``dodge_vs``, ``mdg_vs``, ``rdg_vs``, ``mdg_cd_vs``, ``rdg_cd_vs`` (es. ``speed_vs knight .25 archer .5``). Si possono usare solo ``*_vs`` senza ``speed``/``cover`` globali.
- Quei ``*_vs`` e ``mdg_on_terrain`` / ``rdg_on_terrain`` / ``mdg_cd_on_terrain`` / ``rdg_cd_on_terrain`` (e ``charge_*_terrain``) usano **percentuali decimali 0–1** (``.5`` = ±50%%, ``.1`` = ±10%%) rispetto al danno o cooldown base attuale dell'unità.
- ``speed_on_terrain`` resta una **velocità assoluta** (diversa da ``speed_vs`` in percentuale).
- ``speed`` / ``cover`` sulla mappa valgono per **tutte** le unità sulla casella; le differenze per unità vanno nelle def terreno o unità in ``rules.txt``.
- **Codice**: ``worldterrain.py``, ``lib/square_terrain_rules.py``, ``world/world_map.py``, ``combat/hit_miss.py``, ``combat/damage_calculation.py``, ``combat/attack_action.py``, ``worldunit/world_movement.py``; mappe casuali emettono righe ``cover`` (``rmg_templates.terrain_cover_line``).
- **Documentazione**: ``mod/building-land-terrain.rst``; commenti in ``res/ui/editor_palette.txt``.
- **Test**: ``test_terrain_cover_defaults.py``, ``test_terrain_unit_vs.py``, ``test_unit_on_terrain_percent.py``; ``test_combat_terrain_modifiers.py`` aggiornato a casi percentuali.

Correzioni di bug e miglioramenti UX voce/audio:

**Correzione: cooldown attacco corpo a corpo/a distanza (``mdg_cd`` / ``rdg_cd``) più lento delle rules**

- **Sintomo**: Con 1 secondo di cooldown nelle rules (es. contadino ``mdg_cd 1``), l'intervallo reale era sensibilmente maggiore che in 1.3.8.1 (~1,5 s vs ~1,2 s; quest'ultimo è solo quantizzazione del tick da 300 ms).
- **Causa**: (1) Con ``mdg_ready`` / ``rdg_ready`` a 0, il ramo di preparazione consumava un tick extra prima di colpire; (2) i colpi istantanei (``mdg_delay`` / ``rdg_delay`` 0) passavano da un minimo di 100 ms in ``_schedule_ballistic_hit``; (3) ``attack_action.aim()`` e ``damage_effects._schedule_ballistic_hit`` impostavano entrambi il cooldown, con una seconda scrittura dopo il ritardo che allungava ``next_attack_time``.
- **Correzione**: saltare la preparazione quando ``ready=0`` e attaccare subito; nessun minimo di 100 ms per colpi istantanei; il cooldown si imposta una sola volta in ``attack_action.aim()`` all'avvio dell'attacco.
- **Nota**: ``charge_mdg_cd`` / ``charge_rdg_cd`` usano un percorso separato (``receive_hit`` immediato, senza preparazione/schedulazione balistica) e non erano interessati; il ritmo misto carica + attacco normale migliora indirettamente con la correzione del CD normale.
- **Codice**: ``combat/attack_action.py``, ``combat/damage_effects.py``.
- **Test**: ``test_attack_cooldown_timing.py``.

**Miglioramento: rifiuto ordini go e feedback vocale su terreno non transitabile**

- Unità di terra con ``go`` / ``patrol`` verso caselle ``is_ground 0``, o aeree verso ``is_air 0``: ordine rifiutato in coda con ``ground_impassable`` / ``air_impassable``.
- Terreno con ``passable_units``: unità fuori lista → «\<tipo unità\>, cannot pass» (titolo unità + messaggio 5701); tipi in lista (anche via ``is_a``) possono ancora ``go``.
- **Codice**: ``worldorders/base.py``, ``lib/square_terrain_rules.py``, ``clientgameentity/events.py``. **Test**: ``test_water_impassable_order.py``.

**Correzione: fantasma di nebbia senza nome dopo il suicidio di un'unità**

- **Sintomo**: Dopo il suicidio di un'unità, ciclare i bersagli con Tab nella stessa casella poteva ancora selezionare un oggetto senza nome leggibile.
- **Causa**: Dopo la morte ``place is None``, la memoria della nebbia di guerra non veniva cancellata in tempo; gli oggetti in memoria potevano avere un ``title`` (suffisso nebbia) ma un ``short_title`` vuoto, e Tab li trattava comunque come selezionabili.
- **Correzione**: ``perception.py`` dimentica la memoria quando ``initial_model.place is None``; le unità che lasciano la percezione non vengono memorizzate quando ``place is None`` o quando sono unità morte del giocatore; ``game_unit_control.py`` ``is_visible`` richiede un ``short_title`` non vuoto.
- **Test**: ``test_suicide_fog_ghost.py`` (percorsi memoria nebbia cadavere e audio ambientale preservati).

**Correzione: HP del muro che oscillano su e giù durante l'attacco**

- **Sintomo**: Attaccare ``wall`` e altri edifici ``is_repairable`` poteva far salire e scendere intermittentemente HP o suoni di variazione vita.
- **Causa**: I muri ereditano ``is_repairable=True`` dagli edifici, quindi attacco / riparazione / soglia di cattura potevano interagire; la sync HP nebbia (``_sync_memory_hp_from_live``) senza portare ``previous_hp`` tra scambi percezione/memoria causava falsi feedback di variazione vita.
- **Correzione**: ``world_order.py`` / ``worldcreature.py`` / ``worldworker.py`` — edifici riparabili nemici di default ``go``, imperativo di default ``attack``; percorsi riparazione protetti con ``not is_an_enemy(target)``; ``game_navigation.py`` preserva il tracking HP sugli aggiornamenti nebbia (``_take_hp_tracking`` / ``_apply_hp_tracking``).
- **Test**: ``test_imperative_attack.py`` (attacco imperativo sui muri).

**Correzione: ordine go normale interrompeva erroneamente l'attacco imperativo**

- **Sintomo**: Con un'unità in attacco forzato (es. municipio), un ``go`` normale interrompeva l'attacco ma la selezione gruppo (es. F) annunciava ancora «attacca il municipio, vai a \<casella\>» — comportamento e voce incoerenti.
- **Causa**: ``take_order`` con ``forget_previous=True`` chiamava ``cancel_all_orders()``, rimuovendo l'attacco imperativo e accodando ``go``, mentre ``AttackAction`` poteva restare sull'unità.
- **Correzione**: Con ordine imperativo attivo, i comandi normali (eccetto ``stop``) vengono accodati automaticamente (``forget_previous=False``) senza sostituire la testa imperativa; l'unità completa l'attacco forzato prima del comando in coda. Dopo un imperativo è consentito **un solo** comando in coda; un nuovo comando normale **sostituisce** quello già accodato (come in 1.3.8.1).
- **Codice**: ``worldunit/world_order.py`` ``take_order``.
- **Test**: ``test_imperative_attack.py`` (``test_normal_go_queues_behind_imperative_attack``, ``test_only_one_queued_order_behind_imperative_attack``, ecc.).

**Miglioramento: descrizioni vocali del comportamento delle unità**

- Dopo aver selezionato un bersaglio con Tab, Ctrl+Backspace o go + Ctrl+Enter conferma «attacca \<bersaglio\>» invece di «vai» per unità/edifici nemici.
- Selezione gruppo da tasto rapido (es. F per i fanti): «Controlli N fanti che attaccano il municipio»; se si muovono mentre combattono, aggiunge «vai a c6».
- **Codice**: ``clientgameentity/base.py`` ``_attack_action_title_msg``; ``properties.py`` ``orders_txt``; ``game_orders.py`` ``_say_validate_confirmation`` / ``_say_default_confirmation``; ``game_unit_control.py`` ``say_group``.
- **Test**: ``test_attack_orders_txt.py``, ``test_imperative_attack.py``.

**Miglioramento: urla di battaglia a livelli**

- Tre livelli: ``shout_bg`` (sfondo campo di battaglia), ``shout_unit`` (voce unità), ``shout_event`` (primo scontro / carica / crit in evidenza); cooldown globali e per casella; ``formation_sound_queue`` sfasa i burst così le urla non si sovrappongono ai suoni di colpo nello stesso frame.
- **Codice**: ``battle_shout_audio.py``, ``combat.py``, ``formation_sound_queue.py``.
- **Documentazione**: ``mod/battle-shouts.rst``.
- **Test**: ``test_battle_shout_audio.py``.

**Miglioramento: refactor motore audio P0–P2**

- **Correzione**: bozze precedenti descrivevano P0–P2 come livelli di *priorità* ambientale/combattimento/avvisi; sono in realtà **tre fasi di refactor** del motore audio, distinte dalle urla a livelli sopra e da ``psounds.play(..., priority=…)``. Vedi ``mod/audio-management.rst``.
- **P0 struttura**: ``lib/music_resolver.py``; ``sound_cache.clear_decoded()`` al cambio mod/mappa; fix stato mutabile in ``SoundSource`` / ``SoundManager``.
- **P1 UX**: ``audio/sfx_volume`` separato da ``main_volume``; attesa voce con event pump; fallback musica menu unificato.
- **P2 polish**: LFO ambiente; ``lib/battle_music.py``; pulizia ``music_resolver``; SFX in ``ui/`` con ``.ogg`` / ``.wav`` / ``.mp3`` (``.ogg`` preferito) e precaricamento (``preload_sounds`` / ``tick_preload``).
- **Tasti**: Home/End per SFX; Alt+Home/Alt+End per musica.
- **Test**: ``test_music_resolver.py``, ``test_audio_settings.py``, ``test_voice_pump.py``, ``test_ambient_stereo_volume.py``, ``test_battle_music.py``, ``test_sfx_formats.py``.

1.4.5.0
--------

Terreno configurabile, contenitori di trasporto, ``attack_inside_chance`` e mappe casuali:

**Terreno a caselle configurabile**

- Il terreno è ``class terrain`` in ``rules.txt`` più le def corrispondenti in ``style.txt``; nessun terreno di default del motore su ogni cella.
- La mappa ``terrain <name>`` applica transitabilità, acqua, velocità e terreno elevato dalle rules; ``class building_land`` estende prati e siti edificabili.
- Editor mappe e sintassi sotto-cella ``square/x,y``: ``mod/building-land-terrain.rst``.

**Contenitori di trasporto**

- ``passenger_attack_types``: tipi di unità che possono attaccare bersagli esterni mentre sono nel contenitore.
- ``load_bonus``: per ogni unità caricata, aggiunge stats al contenitore.
- ``passenger_bonus``: stats aggiunte al passeggero mentre è dentro; rimosse allo scarico. Stessa sintassi di ``load_bonus``; combinabile con ``load_bonus``.

**``attack_inside_chance``**

- Proprietà contenitore aperto: gli attacchi esterni colpiscono i passeggeri dentro a questa percentuale (es. muro ``attack_inside_chance 40``).

**Generatore di mappe casuali**

- I template integrati elencano ogni terreno ``rmg_terrain 1`` dalle rules; il piazzamento usa le proprietà delle rules.
- File ``random_map_template`` personalizzati in ``cfg/randommap/`` o ``mods/.../randommap/``.
- Codici di condivisione: ``RMG1`` (abbreviazioni integrate) / ``RMG2`` (nomi personalizzati completi).

Vedi ``mod/building-land-terrain.rst``, ``mod/randommap.rst``, ``mod/modding.rst`` (Transport containers); test ``test_transport_bonus.py``, ``test_attack_inside_chance.py``, ``test_randommap.py``.

**Costruire ponti sull'acqua**

- I lavoratori possono posare tratti di ``wooden_bridge`` casella per casella su fiumi, laghi e oceani (``is_buildable_on_water_only`` + ``bridge_terrain bridge_deck``).
- Fase ponteggio: costruzione camminabile, nessun passaggio fino al completamento; i tratti finiti si collegano alla riva / ad altri ponti; neutrali per tutti i giocatori.
- TTS del sito come le altre voci ``buildingsite``; i passi usano ``bridge_deck`` / ``big_bridge`` ``ground wood``.
- Documentazione: ``mod/water-bridge-building.rst``; test: ``test_bridge_terrain.py``.

**Modificatori di combattimento unità sul terreno**

- ``mdg_on_terrain`` / ``rdg_on_terrain``, ``mdg_cd_on_terrain`` / ``rdg_cd_on_terrain``, ``charge_mdg_terrain`` / ``charge_rdg_terrain``, ``charge_mdg_cd_on_terrain`` / ``charge_rdg_cd_on_terrain``: bonus di attacco, cooldown e carica per terreno per la **casella corrente dell'attaccante** (stessa sintassi elenco ``terrain value …`` di ``speed_on_terrain``).
- I modificatori di danno negativi indeboliscono gli attacchi; ``*_cd_on_terrain`` positivi allungano il cooldown.
- Documentazione: ``mod/building-land-terrain.rst``; test: ``test_combat_terrain_modifiers.py``.

**Passi e suoni di caduta sul terreno**

- ``move_on_<key>`` / ``falling_on_<key>`` accettano ora **nomi di tipo terreno** (es. ``ocean``) e categorie ``ground`` di ``style.txt`` (es. ``water``, ``grass``); il nome tipo è provato per primo.
- Correzione: su terreni senza ``ground`` (es. ``ocean``), ``falling_on_ocean`` non corrispondeva mai e suonava solo il generico ``falling``.
- Documentazione: ``mod/modding.rst`` (Combat sound system); test: ``test_falling_terrain_sound.py``.

**Urla di battaglia (riproduzione a livelli)**

- Tre livelli in combattimento: sfondo campo di battaglia, voce unità, evidenziazioni evento; cooldown globali/per casella.
- ``ui/style.txt``: ``shouts`` su ``def walking_unit``; si attiva quando almeno un lato ha ≥5 unità in combattimento nella casella.
- Codice: ``battle_shout_audio.py``, ``combat.py``, ``formation_sound_queue.py``; test: ``test_battle_shout_audio.py``.
- Documentazione: ``mod/battle-shouts.rst``.

1.4.4.9
--------

Corretto un bug per cui la distanza minima effettiva di carica non funzionava.

Documentazione aggiornata.

1.4.4.8
--------

Terreno sotto-cella per autori di mappe e editor mappe:

Terreno sotto-cella dentro una casella

- I comandi terreno possono mirare a un'area dentro una casella con sintassi ``square/x,y``, ad esempio ``high_grounds a1/1,1 a1/1,2``.
- ``subcell_precision N`` controlla la suddivisione. Default ``3``, valori da ``2`` a ``20``.
- Comandi supportati: ``terrain``, ``high_grounds``, ``speed``, ``cover``, ``water``, ``ground`` e ``no_air``.
- Combattimento, movimento, velocità terreno, cover e controlli terreno elevato possono usare la sotto-cella effettiva dell'unità.

Navigazione zoom e comportamento editor

- La navigazione mappa in modalità zoom annuncia il terreno sotto-cella corrente, incluso terreno elevato parziale.
- Nell'editor mappe sperimentale, Invio applica il terreno selezionato alla sotto-cella corrente mentre lo zoom è attivo.
- Le mappe salvate scrivono le override sotto-cella con sintassi ``square/x,y``.

1.4.4.7
--------

Formule soglia XP eroe (``xp_threshold_growth``) e reset XP dopo salita di livello (``level_up_reset_xp``):

``Formule soglia XP eroe (``xp_threshold_growth``)``

- Le def eroe possono impostare ``max_level`` + ``xp_threshold_growth``; il caricamento di ``rules.txt`` riempie automaticamente ``xp_thresholds`` così i modder non devono elencare a mano decine o centinaia di valori XP cumulativi.
- Tipi di curva: ``linear``, ``quadratic``, ``polynomial``, ``geometric`` (vedi Heroes in ``modding.rst``).
- Retrocompatibile con ``xp_thresholds`` esplicito (l'elenco esplicito vince). Le def figlie possono ereditare ``xp_threshold_growth`` via ``is_a`` e sovrascrivere solo ``max_level``.
- Implementazione: ``soundrts/xp_threshold_growth.py``, ``soundrts/definitions.py``; test: ``test_xp_threshold_growth.py``.

``Reset XP dopo salita di livello (``level_up_reset_xp``)``

- Opzionale ``level_up_reset_xp 1`` sulle def eroe: l'XP corrente diventa 0 dopo ogni salita di livello in combattimento; default ``0`` mantiene l'XP cumulativa.
- Quando ``1``, preferire ``xp_thresholds`` per livello, non totali cumulativi.
- Implementazione: ``soundrts/worldunit/world_status_update.py``; test: ``test_level_up_combat_stats.py``.

1.4.4.6
--------

Pulizia nomi suoni mod, sistema abilità unificato, effetti abilità generici, filtri bersaglio abilità ed esclusioni -tag, scaling stats a salita di livello, sblocco abilità per livello, trasporto eroi di campagna, suoni uso oggetti zaino, suoni ready/prep personalizzati, toggle tasto zaino/equipaggiamento, livello iniziale eroe e display XP livello 0:

Rinomina chiavi suoni di attacco

- I suoni di attacco in ``ui/style.txt`` preferiscono ora le chiavi ``mdg`` / ``rdg``:
  ``launch_mdg`` / ``launch_rdg``, ``mdg_hit`` / ``rdg_hit``,
  ``mdg_hit_vs`` / ``rdg_hit_vs``, ``mdg_missed`` / ``rdg_missed``,
  e ``mdg_dodge`` / ``rdg_dodge``.
- I suoni di carica usano ``launch_charge_mdg`` / ``launch_charge_rdg`` e
  ``charge_mdg_hit`` / ``charge_rdg_hit``.
- I file ``style.txt`` in bundle sono stati migrati; le vecchie chiavi ``matk`` / ``ratk`` restano compatibili come fallback.

Suoni ready personalizzati

- Le abilità con ``ready \<seconds\>`` possono definire ``ready \<sound\>`` sullo style dell'abilità; trigger manuali e automatici lo riproducono all'inizio della prep.
- La prep di attacco normale può riprodurre i suoni ``mdg_ready`` / ``rdg_ready`` dello style unità.

Sistema abilità unificato

- Una ``class skill`` può essere sia usata manualmente sia auto-triggerata; non servono liste gemelle separate.
- Campi abilità: ``auto_trigger 1``, ``manual_use 1`` (default 1), ``trigger_timing``.
- ``trigger_timing``: ``on_hit`` | ``on_attack`` | ``on_attack_replace`` | ``on_damaged``.
- Le abilità apprese vivono in ``can_use_skill``; il menu comandi mostra solo le abilità ``manual_use 1``.
- Le liste legacy funzionano ancora: ``active_trigger_skills``, ``attack_trigger_skills``,
  ``attack_replace_skills``,   ``passive_trigger_skills`` restano compatibili insieme ai nuovi campi.

Effetti abilità generici

- Danno fisso ``harm_target N`` / ``harm_area N R``; danno di combattimento ``harm_target mdg`` / ``harm_area mdg R`` (pipeline completa).
- Combo ``burst mdg N (interval X)`` o `` (delays …)``; knockback ``push``; ``buffs`` / ``debuffs``; ``deploy``; ``summon``.
- Legacy ``teleportation`` / ``recall`` / ``conversion`` / ``raise_dead`` / ``resurrection`` funzionano ancora.
- Tassi di trigger, condizioni HP, liste buff/debuff a inizio attacco restano compatibili; vedi ``mod/skills-and-effects.htm``.

``Filtri tipo bersaglio ed esclusioni (``-tag``)``

- ``class skill`` supporta ``harm_target_type`` su ``burst`` / ``harm_target`` / ``harm_area`` / ``push``; di default solo nemici se non impostato.
- Il prefisso ``-`` esclude un tag (es. ``-building``). Si applica a ``harm_target_type``, ``heal_target_type``, ``mdg_targets`` / ``rdg_targets``, ``target_type`` di buff/debuff.
- Esclusioni diplomatiche: ``-enemy``, ``-allied``, ``-neutral``.
- Esempi: ``harm_target_type enemy unit -building``; ``heal_target_type unit -undead``; ``mdg_targets -building``.

**Bonus stats a salita di livello (``*_per_level``)**

- Le unità possono impostare ``\<stat\>\_per_level`` in ``rules.txt`` per la maggior parte delle stats di combattimento, vita, mana, heal/harm e regen; ogni salita di livello aggiunge un passo.
- Esempi: ``hp_max_per_level``, ``mdg_per_level``, ``charge_mdg_per_level``, ``mdg_crit_rate_per_level``, ``mana_max_per_level``, ``heal_cd_per_level``, ecc.
- Il ripristino eroe di campagna riapplica i bonus cumulativi fino al livello salvato.

Livello iniziale eroe e display stato

- ``level`` / ``xp`` sulle def eroe in ``rules.txt`` (richiede ``xp_thresholds``); ``level \> 1`` applica i ``*_per_level`` cumulativi allo spawn.
- ``level 0``: inizia sotto il livello 1; lo stato Tab mostra livello 0 e XP verso ``xp_thresholds[0]``.
- Gli eroi con ``xp_thresholds`` annunciano sempre il livello nello stato Tab (incluso 0 e 1).

``Guarigione completa a salita di livello (``level_up_heal_full``)``

- Opzionale ``level_up_heal_full 1`` sulle def eroe: ripristina HP e mana completi a ogni salita di livello; default ``0`` mantiene solo il guadagno incrementale HP/mana.

Sblocco abilità per livello e libri abilità

- Unità ``level_skills \<level\> \<skill\> …``: aggiunta automatica a ``can_use_skill`` al raggiungimento di quel livello (con notifica vocale).
- Unità ``learn_level_skills``: gate aggiuntivo di apprendimento da libro (il più restrittivo con ``learn_level`` dell'oggetto).
- Libri abilità: apprendimento permanente via ``use_item`` nello zaino; il pickup non concede se gated.
- Non duplicare la stessa abilità su ``level_skills`` e su un libro.

Trasporto eroi di campagna

- Def eroe: ``campaign_carryover 1`` (opzionali ``campaign_carryover_stats``, ``campaign_carryover_inventory``, ``campaign_carryover_id``).
- In vittoria, livello/XP e zaino salvati in ``user/campaigns.ini``; il capitolo successivo ripristina; la coop non persiste.
- Opzionale ``hero_min_level 13:2 …`` in ``campaign.txt`` per pavimenti di livello per capitolo.

Suoni uso oggetti zaino (style.txt)

- Stessa ricerca a tre livelli di pickup/drop: oggetto ``use`` / ``on_use`` → unità ``use_\<item type\>`` → globale ``item_used`` (``def thing``).
- I suoni suonano solo dopo successo confermato dal server; nessuna voce ottimistica «usato» su Invio.
- Libri abilità: suono uso + titolo abilità + ``skill_learned``; altri consumabili: titolo oggetto + «usato».
- I consumabili sono rimossi dall'inventario al successo; ``unequip`` del libro abilità non toglie più le abilità apprese permanentemente.

Tasti rapidi zaino / equipaggiamento

- Shift+V cicla tra zaino ed equipaggiamento (classico e a livelli); Ctrl+V rimosso; F3 a livelli funziona ancora.

Documentazione: ``mod/modding.rst``, ``mod/modding.rst``, ``mod/skills-and-effects.htm``, ``mod/campaign-hero-carryover.htm``
Test: ``test_level_skills.py``, ``test_level_up_combat_stats.py``, ``test_campaign_hero.py``, ``test_wuxia_skills.py``, ``test_worldskill_deploy.py``, ``test_target_type_exclusions.py``, ``test_hit_vs_buff_sounds.py``, ``test_damage_seq_burst.py``,
``test_changelog_138x.py``, ``test_skill_trigger_sounds.py``, ``test_inventory_backpack.py``


1.4.4.5
--------

Gameplay mappe casuali stile HoMM/Civ5, ordine cattura predefinito, operazioni anfibie IA, correzione scoring Ctrl+Shift+F4, editor mappatura tasti:

Mappe casuali: ispirazione HoMM / Civ5

- menu modalità vittoria: conquest / economic / exploration / survival (TTS 5425–5430)
- POI mappa: rovine antiche, caserme catturabili, creep centrali, tesoro opzionale
- codici di condivisione: 11° campo vittoria; ``res/rules.txt``: ``ancient_ruin``, ``captured_barracks``
- documentazione: ``player/英雄无敌与文明5玩法说明.htm``; ``randommap.rst``
- test: ``test_randommap.py``

Ordine cattura predefinito (can_capture)

- ``capture_hp_threshold 100``: ``can_capture 1`` → occupazione predefinita; ``can_capture 0`` → solo attacco/movimento
- soglie sotto 100 richiedono ancora combattimento fino alla soglia di cattura
- documentazione: ``mod/modding.rst``; giocatori ``player/unit-default-behavior.htm`` §4
- test: ``test_capture_default_order.py``

Operazioni IA oltre l'acqua

- raccolta anfibia, assalti con trasporto, mantenimento navale su mappe d'acqua
- test: ``test_worldplayercomputer_water.py``, ``test_ai_naval_m3.py``

Addestramento: scala il batch alla popolazione rimanente

- spazio popolazione insufficiente in addestramento a batch → addestra quanti ne entrano (es. 5 richiesti, 3 pop → 3 addestrati); zero spazio fallisce ancora
- ``worldorders/production.py`` (``TrainOrder._max_train_count_for_population``)
- test: ``test_train_population.py``

Correzione: cambio vista Ctrl+Shift+F4 vs scoring

- fissa l'umano di scoring; nessun premio vittoria IA/passivo dopo il cambio; baseline dei nemici di scoring sconfitti al primo cambio
- test: ``test_change_player_scoring.py``

Editor mappatura tasti

- Opzioni → Key mapping (accanto a Hotkey scheme); ``hotkey_remapping_menu.py``, ``hotkey_editor.py``, ``hotkey_catalogs.py``
- 8 livelli a livelli + ~179 binding classici; per mod ``user/hotkey_overrides/{mod_key}.json``; effettivo al prossimo avvio partita
- ricerca, varianti avanzate, chiavi alias (``binding_id@default_key``), import/export clipboard
- catalogo TTS 5500–5684; varianti avanzate classiche complete; correzioni etichette gruppi di controllo
- etichette: Alt+Space → modalità prima persona; Ctrl+F2 → toggle display
- documentazione: ``mod/hotkey-mapping-editor.htm``, ``player/layered-hotkeys.htm``
- test: ``test_hotkey_editor*.py``, ``test_hotkey_catalog_tts.py``, ``test_hotkey_editor_mod_isolation.py``

1.4.4.4
--------

Carte di carico ritardate, punteggio e voti, obiettivi per fazione, progressi meta, CrazyMod, correzioni UX:

Carte pre-missione ritardate

- ``cards.txt``: ``delay \<seconds\>``, ``delay_minutes \<n\>`` — programma effetti dopo tempo di gioco (``world.schedule_after``, rispetta ``timer_coefficient``)
- ``tech \<upgrade_id\>`` sulle carte; combinabile con ``spawn`` / ``resource`` sotto un delay condiviso
- voce all'applicazione: effetti dopo N minuti/secondi; allo scatto: effetto carta di carico attivato (TTS 5387–5393)
- vanilla: ``card_reinforcements_delayed`` (3 footman dopo 10 min), ``card_delayed_melee_weapon`` (``melee_weapon`` dopo 8 min)
- obiettivi: ``reinforcement_contract`` → rinforzi ritardati; ``defeat_expert`` → carta arma da mischia ritardata
- documentazione: ``mod/delayed-card-loadout.htm`` (giocatori: ``player/loadout-cards.htm``)
- test: ``test_cards.py``, ``test_card_loadout.py`` (``-k delay`` / ``-k delayed``)

Punteggio post-partita e voti a lettera

- documentazione: ``mod/score-grading-system.htm`` (giocatori: ``player/score-and-grades.htm``)
- le sette dimensioni base sono limitate a 800; il bonus sconfitta IA è extra ed escluso dal denominatore percentuale
- voto sconfitta limitato a D (``grade_total`` max 479)
- vittoria + utilizzo < 50%: dimensione efficienza frugale (TTS 5251)
- estrazione su mappe senza capacità deposito: proporzionale alla raccolta di riferimento (1000 = 100 pts); mappe campagna senza deposito invariate
- sopravvivenza 0 se nessuna unità prodotta; perdita/demolizione edifici 5 pts per edificio (era 10)
- rimossi helper score legacy inutilizzati da ``worldplayerbase/resources.py``
- test: ``test_score_breakdown.py``

Dati obiettivi e gradi

- Tenente (``rank_lieutenant``): 200 medaglie, 1 slot di carico
- ``defeat_beginner`` medaglia ripetuta 8; ``perfect_survival`` richiede sopravvivenza ≥90 e difesa edifici ≥90

Correzioni

- lavoratore ``can_gather all``: l'UI attributi non duplica più «all» quando le liste deposito ed edificio sono entrambe ``all``
- test: ``conftest`` ripristina ``res.mods`` dopo i test di cambio mod
- UX carico / fazione casuale; broadcast sconfitta PNG gated da ``broadcasts_defeat_and_quit``

Progressi per fazione e meta

- ``achievements_per_faction 1``, ``\_meta.json``, ``scope meta``; campagna esclusa

CrazyMod 9

- milestone per fazione, tier meta, ritocchi di bilanciamento

Documentazione (giocatore / sviluppatore)

- Indice: ``help-index.htm``, ``player/README.htm``, ``mod/README.htm``

Trasporto eroi di campagna (guidato dalle rules)

- ``rules.txt``: ``campaign_carryover 1`` (opzionali ``campaign_carryover_id``, ``campaign_carryover_stats``, ``campaign_carryover_inventory``)
- ``campaign.txt``: ``hero_min_level 13:2 …`` per livelli pavimento per capitolo
- salvato in vittoria in ``user/campaigns.ini`` (``hero_\<id\>\_xp`` / ``\_level`` / ``\_inventory``); ripristinato al capitolo successivo; la coop non persiste
- indipendente da ``campaign_flag`` / ``add_inventory_item``; vedi ``modding.rst``, ``mapmaking.rst``, ``mod/campaign-hero-carryover.htm``
- implementazione: ``soundrts/campaign_hero.py``; test: ``test_campaign_hero.py``

Correzioni e voce

- mappe lanes: ``has_entered`` con coordinate 1-based (es. ``8,2``) non collide più con chiavi griglia 0-based; i trigger rovine funzionano
- input di testo (codice condivisione, seed, ecc.): Ctrl+V incolla via API clipboard pygame-ce
- TTS HoMM/Civ5 e missioni secondarie campagna spostati da 5107–5123 a 5425–5441 per evitare conflitti ID

1.4.4.3
--------

Obiettivi e armeria (fasi 2–3: medaglie, gradi, carte, carico pre-missione):

- nuova voce menu principale Achievements: elenco obiettivi + armeria (grado, onori, totale medaglie, cariche carte)
- dopo scaramuccia / mappa casuale vs computer, gli sblocchi ``achievements.txt`` sono valutati; voce per sblocchi, medaglie, carte, promozione grado e slot di carico extra
- i progressi sono salvati per mod: ``user/achievements/\<mod\>.json``
- carico carte pre-missione: Single player → Start on map → Start, poi scegli fino a N carte per grado (Tenente = 1 slot, Capitano = 2, … in ``titles.txt``); solo TrainingGame (mappa personalizzata o casuale vs IA — non campagna o multigiocatore)
- gli effetti si applicano all'avvio partita: risorse bonus e/o unità vicino al tuo start; una carica spesa per carta usata
- gli spawn delle carte non usano popolazione; gli spawn fazione casuale usano equivalenti di fazione
- correzione: le carte di carico non venivano applicate perché il giocatore locale era rilevato solo dopo ``GameInterface``; ora applicate dopo il caricamento mappa, prima dell'apertura interfaccia
- armeria: sfogliare una carta ne annuncia l'effetto (bonus iniziale, spawn, grado richiesto se bloccata)
- completamento ripetuto: soddisfare di nuovo un obiettivo già sbloccato concede solo ``repeat_medal \<n\>`` medaglie (niente carta, onore o voce sblocco); le medaglie fanno avanzare comunque il grado
- opt-out mod: ``achievements_enabled 0`` in ``rules.txt`` nasconde la voce menu e salta carico / elaborazione post-partita
- ``I bonus ``starting_units`` IA in ``ai.txt`` non consumano popolazione`` (gli start mappa sì); ``starting_population`` è invariato
- dati: ``res/achievements.txt``, ``res/cards.txt``, ``res/titles.txt``; id TTS 5244–5367, ecc.
- documentazione: ``achievement-system.htm`` (``achievement-system.htm``)
- test: ``test_achievements.py``, ``test_cards.py``, ``test_titles.py``, ``test_card_loadout.py``

1.4.4.2
--------

Miratura counter IA (``counter_skill`` in ``ai.txt``):

- le unità computer usano ``mdg_vs`` / ``rdg_vs`` (e ereditarietà ``is_a``) nella scelta dei bersagli e nell'invio degli attacchi
- nuovo comando script ``counter_skill \<0-100\>``: ``0`` = ignora i counter (solo ``menace``), ``100`` = sceglie sempre il miglior counter; i valori intermedi mescolano entrambi
- tier vanilla in ``res/ai.txt``: beginner ``25``, intermediate ``50``, advanced ``75``, expert ``90``, nightmare ``100``; omesso in uno script mod default ``100``
- nuovi ``starting_resources`` / ``starting_units`` in ``ai.txt``: risorse e unità bonus aggiunte sopra lo start mappa per i computer invitati (stessa sintassi dei comandi mappa; applicati una volta all'avvio, non nel loop script)
- nuovo ``starting_population`` in ``ai.txt`` e mappe: tetto popolazione bonus (intero semplice, non ×1000) aggiunto sopra case/unità; ancora limitato da ``global_population_limit``
- start bonus vanilla: intermediate +50/+50 risorse; advanced +100/+100 e 2 footman 2 archer; expert +200/+200 e esercito 5/4/2; nightmare +400/+400 e esercito 8/6/4
- documentazione: ``doc_src/src/en/aimaking.rst``, ``doc_src/src/zh/aimaking.rst``
- test: ``test_ai_counter_targeting.py``, ``test_ai_loader_and_menu.py``, ``test_ai_start_settings.py``

1.4.3.9
--------

Tasti rapidi interfaccia a livelli (base globale + livello per modalità):

- un solo ``bindings.txt`` suddiviso in ``global_bindings.txt`` e sette file modalità (unit/building/command/skill/help/map/diplomacy); ordine di caricamento: globale → modalità corrente → ``cfg/bindings.txt`` → append mod
- cambio con tasti F: F1 unit↔building, F2 command↔skill, F3 inventory↔equipment, F4 help & query, F12 diplomacy, ESC entra/esci navigazione mappa; nome modalità annunciato al cambio
- il livello globale mantiene risorse (z/x/SHIFT z/c), movimento, salti casella, conferma comando, F9/F11, ecc.; i precedenti F1/F4 help e F12 diplomacy diretto entrano ora in modalità overlay dedicate
- modalità unità: lavoratori ``s``/``w`` (era ``d``/``e``); soldati 1–7 su ``d/e``…``;``/``p``; slot modalità edifici ``building1``–``building16`` (``d/f/g/h/j/k/l/;`` + ``e/r/t/y/u/i/o/p``)
- modalità comando 30 slot indice tasti; modalità mappa ``f/g/m/p`` cicla depositi/prati/passaggi sulla casella corrente (senza salti casella); ESC verso mappa annuncia il riepilogo casella e ripristina silenziosamente l'ultimo bersaglio mappa
- mod ``style.txt``: ``keyboard worker``, ``keyboard soldier1``–``7``, ``keyboard building1``–``16``; il corpo di ``bindings.txt`` è ora uno stub di compatibilità
- i sotto-schermi inventario/equipaggiamento/attributi chiamano ``restore_active_bindings`` all'uscita; i binding editor invariati
- tasti classici a file singolo: `````[general] layered_hotkeys = 0``` in ``user/SoundRTS.ini`` (default ``1`` = a livelli); oppure menu principale Options → Hotkey scheme — Layered hotkeys / Classic hotkeys (effettivo alla prossima partita); classico carica ``legacy_bindings.txt``, nessun livello modalità F, ESC non entra in navigazione mappa
- le mod possono personalizzare ogni schema: a livelli via ``ui/*_bindings.txt`` o append ``ui/bindings.txt``; classico via ``ui/legacy_bindings.txt`` o append ``ui/bindings.txt``
- documentazione: ``../player/layered-hotkeys.htm``, ``../player/layered-hotkeys.htm``
- test: ``test_layered_bindings.py``, ``test_map_browse_target_persist.py``

Campagne stile Age of Empires DE (single-player + coop):

- single-player: browser missioni (``synopsis``, cinque tier di difficoltà persistiti, capitoli completati/bloccati, riprova); HP/danno nemici scalano per tier (Standard + solo = 100%)
- coop: multigiocatore missione narrativa (slot giocatore + partner IA alleati, intro/cutscene/obiettivi condivisi, nessun trattato); difficoltà e numero umani scalano i nemici; TTS campagna caricato automaticamente per nomi luoghi localizzati
- vedi ``../player/campaign-menu.htm`` (``../player/campaign-menu.htm``)
- test: ``test_changelog_1429_coop_campaign_difficulty.py``, ``test_changelog_1429b_campaign_browser_difficulty.py``, ``test_changelog_1429c_coop_story_mission.py``, ``test_changelog_1429d_coop_player_slots.py``, ``test_coop_campaign_place_names.py``

1.4.3.8
--------

Campi di costruzione, obiettivi progressivi e tumori creep Zerg:

- ``build_field_radius`` (BFS a caselle) vs ``build_field_radius_m`` (metri da `` (x,y)``); i provider a metri dipingono marche quando ``build_field_persists`` / ``build_field_spreads`` — corregge i controlli costruzione creep a metri solo Hatchery
- Trigger ``register_objective`` registra i numeri primari per la vittoria senza F9/voce; la vittoria usa ``\_required_objective_numbers`` vs ``\_completed_objective_numbers`` (niente vittoria prematura quando gli obiettivi sono rivelati uno per uno)
- F9 / ``add_objective``: «Primary objective N:» con più obiettivi; due punti dopo il numero; un solo obiettivo omette il numero
- Mod StarCraft: Queen Spawn creep tumor / tumor Extend creep tumor; attr abilità ``summon_requires_build_field``, ``summon_requires_marked_field``
- documentazione: ``campaign/progressive-objectives.htm``, ``../player/starcraft-zerg-creep.htm``; ``modding.rst``, ``mapmaking.rst``
- test: ``test_build_rules.py`` (creep tumor), ``test_campaign_alliance_transfer_triggers.py`` (register_objective), ``test_objective_announce.py``

1.4.3.7
--------

Sistema di caccia ed etichette vocali fauna:

- Caccia stile Age of Empires: animali ``is_huntable`` lasciano depositi ``food_carcass``; i lavoratori li raccolgono; cervi/pecore fuggono; le pecore possono essere guidate (``can_herd`` / ``herdable``)
- Fauna annunciata come «animal» (es. «deer , animal»), non «neutral , NPC»; i riepiloghi casella usano un bucket animali separato
- Gli slot ``computer_only`` solo-fauna non entrano nell'alleanza ``"ai"`` (non con giocatori, creep ostili o altri branchi; slot misti invariati)
- Ctrl+Shift+F4 verso un giocatore solo-fauna dice «you are animal»; giocatori misti PNG + fauna dicono ancora «you are neutral NPC»
- Le mappe casuali spawnano fauna e frutteti vicino agli start; ``hunting_techniques`` migliora la raccolta carcasse
- documentazione: ``../player/hunting.htm``; sezione hunting di ``modding.rst``
- test: ``soundrts/tests/test_hunting.py``, ``test_hunting_herd.py``, ``test_wildlife_identification.py``, ``test_wildlife_alliance.py``

1.4.3.6
--------

Attacchi a raffica / sequenza (``damage_seq``):

- intervallo burst fisso: rules ``(interval …)`` ora rispettato (era hard-coded a 0,4 s)
- omettere ``(damage …)`` per suddividere automaticamente ``mdg`` / ``rdg`` base in parti uguali (supporta danno frazionario)
- ogni colpo in un burst attiva ``launch_mdg`` / ``launch_rdg``; elenca più ID suono in ``style.txt``
- rules base: nuovo ``repeating_crossbowman`` (upgrade da archer; stile Chu Ko Nu Age of Empires)
- test: ``soundrts/tests/test_damage_seq_burst.py``
- documentazione: ``../player/burst-attacks.htm``; sezione Combat system di ``modding.rst``

1.4.3.5
--------

IA di combattimento vs unità neutrali:

- le unità del giocatore in modalità ``offensive``, ``defensive`` o ``chase`` non attaccano automaticamente le unità
  neutrali (``computer_only ... neutral``)
- la modalità defensive non fugge quando sono presenti solo neutrali
- l'attacco forzato (``imperative`` go/attack, es. Ctrl+click sull'unità) funziona ancora
- i creep neutrali restano guard + contrattacco dal loro lato; vedi ``../player/unit-default-behavior.htm``

1.4.3.4
--------

Generatore procedurale di mappe casuali (RMG):

- Ingresso: menu principale Start a game → Random map; oppure Random map nell'elenco mappe crea-partita online
- Opzioni: template (standard/fast/macro/lanes), dimensione, numero giocatori, squadre 2v2, mostri, risorse, terreno, acqua, tesoro, seed, trattato
- Dopo la generazione, seed e codice di condivisione sono annunciati; F5/F6 li riproducono dalla cronologia vocale (ancora disponibili nel menu invita-IA)
- Importare il codice di condivisione salta i menu passo-passo; formato ``RMG1:…`` — vedi `Guida mappe casuali <randommap.htm>`_
- Gli input di testo nei menu (codice condivisione, seed, login, ecc.) supportano Ctrl+A/C/V/X seleziona tutto, copia, incolla, taglia
- Codice: ``soundrts/randommap.py``, ``soundrts/randommap_menu.py``; test ``soundrts/tests/test_randommap.py``

1.4.3.3
--------

Condizioni indicizzate (``killed_target`` / ``npc_has_item`` / ``unit_lost`` / ``building_lost`` / ``key_unit_killed``):

- Indice spawn globale (qualsiasi casella): ``(killed_target \<index\> \<type\> [enemy|ally])``, `` (npc_has_item \<index\> \<type\> \<item\>)``, `` (unit_lost \<index\> \<type\>)``, `` (building_lost \<index\> \<type\>)``, `` (key_unit_killed \<index\> \<type\>)``
- Indice casella: ``(killed_target \<square\> \<index\> \<type\>)``, `` (npc_has_item \<square\> \<index\> \<type\> \<item\>)``, ecc.
- Stesse regole di indice di ``killed_target`` / ``npc_has_item``; solo la N-esima unità/edificio spawnato in quella casella
- Esempio: ``(building_lost 1 townhall) (defeat)`` fallisce solo se il 1° municipio spawnato è distrutto (qualsiasi casella); `` (building_lost a1 1 townhall)`` è specifico di casella; `` (unit_lost 3 footman) (defeat)`` fallisce solo se muore il fante #3
- Demo: The Legend of Raynor capitolo 1; vedi ``campaign/unit-index.htm``
- Test: ``soundrts/tests/test_map_select_loss_triggers.py``

1.4.3.2
--------

Unità senza numero (rules.txt, ``no_number 1``):

- Si applica solo ai tipi unità con ``no_number 1``; le unità default (es. contadini) tengono sempre i numeri seriali («peasant 1 at a1»)
- Con ``no_number 1`` e una sola unità viva di quel tipo: nessun numero seriale («Guan Yu at a1», «knight leader at a1»)
- Con ``no_number 1`` e due o più di quel tipo: numeri seriali («Guan Yu 1», «Guan Yu 2»)
- I riepiloghi di gruppo, casella e battaglia seguono la stessa regola (es. «you control Guan Yu and 2 escort knights»)
- Vedi ``modding.rst``; esempi campagna ``raynor``, ``npc_knight_leader`` in ``The Legend of Raynor/rules.txt``

1.4.3.1
--------

Inventario ed equipaggiamento:

- Shift+V: zaino (tutti gli oggetti in inventario); Ctrl+V: equipaggiamento (armi e armature)
- mutuamente esclusivo con lo schermo proprietà Alt+V; richiede esattamente un'unità amica selezionata
- tasti in-schermo: frecce navigano, Invio equipaggia/usa, Shift+Invio diseqipaggia, Delete/Shift+Delete lascia, g legge l'intro
- modello oggetti unificato: ``class item`` con ``equippable_as_weapon 1`` / ``equippable_as_armor 1``; le stats si applicano all'equip
- ``weapons`` / ``armor`` iniziali che sono oggetti equipaggiabili entrano automaticamente in inventario; equipaggiati silenziosamente quando non c'è gear built-in di quel tipo e ``spawn_weapons_equipped`` / ``spawn_armor_equipped`` è 1 (default; serve ``inventory_capacity`` > 0)
- legacy ``class weapon`` / ``class armor`` restano built-in (sola lettura nello schermo equipaggiamento)
- gear misto built-in + oggetto: built-in equipaggiato allo spawn; con ``spawn_weapons_equipped 1``, le armi oggetto restano nello zaino e non possono essere equipaggiate; lo switch built-in solo con built-in, oggetto solo con oggetto, niente cross-switch (stesso per armature)

Comportamento predefinito unità (rules.txt):

- ``ai_mode``: modalità IA iniziale — ``offensive``, ``defensive``, ``guard`` o ``chase`` (non ``patrol``)
- ``auto_gather`` / ``auto_repair``: auto-raccolta e auto-riparazione lavoratori all'avvio partita (default 1)
- ``auto_explore``: le unità mobili partono con auto-explore attivo (default 0)
- ``can_auto_explore 1``: il menu unità offre comandi abilita/disabilita auto-explore

Dare oggetti ai PNG:

- ordine ``give``: clic destro su unità non ostile, menu comandi, o scorciatoia ``g``
- il bersaglio serve ``receive_items 1``; whitelist opzionale ``accepted_items`` e filtro relazione ``accept_from``
- condizione trigger ``npc_has_item``; demo multigiocatore ``res/multi/give_demo.txt``; campagna cap. 14–16 (``The Legend of Raynor/14.txt``\ –``16.txt``) per consegna alleato/neutrale/nemico
- sintassi indice unità ``npc_has_item`` / ``killed_target`` (``\<square\> \<index\> \<type\>``); demo The Legend of Raynor capitolo 28; vedi ``campaign/unit-index.htm``

Vittoria per oggetto trovato:

- condizione trigger ``has_item`` controlla l'inventario del giocatore per un dato tipo oggetto (conteggio opzionale)
- l'oggetto deve restare in inventario (``consume_on_pickup`` non deve essere 1)
- esempio: The Legend of Raynor capitolo 17 (``lost_amulet``)

Trasporto su casella e consegna narrativa:

- condizione trigger ``has_brought_item``: un'unità del giocatore arriva a una casella trasportando un oggetto (senza drop)
- azione trigger ``remove_item``: rimuove e distrugge oggetti dagli inventari del giocatore; usare con ``cut_scene`` per consegna narrativa
- azione trigger ``do``: esegue più sotto-azioni in ordine (``if`` non può sostituirlo)
- esempio: The Legend of Raynor capitolo 18 (``mana_potion`` al santuario c3)

Oggetti a terra e condizioni composte:

- azione trigger ``remove_ground_item``: elimina oggetti a terra su una casella (es. rimuovere il tesoro dopo l'apertura)
- condizione trigger ``and``: vera solo quando ogni sotto-condizione è vera
- sintassi ``find``: casella prima del tipo, anche dentro ``not``; ordine sbagliato rende le condizioni quasi sempre vere
- esempio: The Legend of Raynor capitolo 20 (lasciare tesoro, poi raccogliere tutte le monete d'oro)

Trigger diplomazia campagna e trasferimento unità:

- azione trigger ``alliance_request``: un giocatore richiede alleanza; in campagna l'umano accetta con Ctrl+F4 (nessuna selezione bersaglio F12)
- condizioni trigger ``alliance_with`` / ``alliance_request_pending``
- azione trigger ``transfer_units`` (alias ``convert_units``, ``change_owner``): cambia proprietà unità tra giocatori
- azione trigger ``allied_assist``: le unità alleate combattono da sole (guard→chase); selettore unità opzionale per switch parziale
- azione trigger ``allied_control``: concede comando diretto sull'esercito di un alleato (intero alleato o unità selezionate); le unità non abbinate passano a chase
- azione trigger ``add_inventory_item``: mette oggetti nell'inventario unità (trasporto inter-capitolo, ricompense missione)
- azioni trigger ``set_ai_mode`` / ``set_yield_on_defeat``: toggle modalità IA runtime e duello-resa
- condizioni ``units_yielded`` / ``units_yielded_by``, ``has_entered``; azioni ``stop_all_units`` / ``release_yielded_units``: conteggi resa (filtro per attaccante), ingresso casella, cessate il fuoco, ripristino combattimento
- The Legend of Raynor capitoli 24–27 (arco alleanza del nord); vedi ``../player/campaign-northern-arc.htm``

Sintassi esclusione ``phase_targets``:

- un ``-`` iniziale esclude una corrispondenza (es. ``phase_targets -building`` = tutte le unità tranne gli edifici)
- inclusioni ed esclusioni possono essere mescolate (es. ``phase_targets soldier -footman``)

Ereditarietà esclusione ``is_a`` prefisso ``-``:

- es. ``is_a footman(-hp_max)`` è equivalente a ``is_a footman(apart hp_max)``
- esclusioni multiple: ``is_a footman(-hp_max -mdg)``

Bug corretti:

- corretta la perdita di selezione unità dopo un upgrade ``can_upgrade_to`` o un morph ``can_change_to``: ad esempio, un archer selezionato con g resta selezionato dopo l'upgrade a dark archer, senza riselezionare


1.4.3.0
--------

Bug corretti:

- corretto un grave bug di vittoria campagna: quando una mappa campagna aveva due o più computer nemici, completare gli obiettivi non terminava la partita; la causa era la mutazione della lista giocatori durante l'iterazione nel settlement di vittoria
- corrette unità e oggetti che sparivano da una casella per 4–5 secondi dopo che un'unità se n'era andata
- in campagna, F12 (alleanza dinamica) non seleziona più alcun bersaglio; i computer da script trigger non sono veri giocatori avversari
- i computer trigger promossi da ``(ai easy)`` e trigger simili sono annunciati come «NPC» invece del nome interno ``ai_timers``; la loro sconfitta non è più annunciata in campagna
- Ctrl+Shift+F4 annuncia ora i computer trigger come «NPC»


1.4.2.9
--------

- le mappe scaricate da un server mantengono il nome originale
- le mappe con lo stesso contenuto di una mappa locale non vengono riscaricate
- i replay multigiocatore sono memorizzati come ``replay1``, ``replay2``, ``replay3``, ecc.


1.4.2.8
--------

- piccolo boost di prestazioni dalle ottimizzazioni Cython
- computer neutrali: aggiungere la parola chiave ``neutral`` a una riga ``computer_only``; le IA neutrali non attaccano a meno di essere attaccate per prime
- ``player_start \<N\> \<square\>`` fissa la casella di spawn per il giocatore N (vedi la guida alla creazione mappe)


1.4.2.7
--------

- salvataggi e replay possono essere rinominati (qualsiasi lingua/caratteri): modifica i file in ``user/saves`` o ``user/replays``, oppure premi Shift+Invio su un file nel menu ripristina/replay
- Delete chiede conferma; Shift+Delete elimina subito


1.4.2.6
--------

- fino a 10 slot di salvataggio per mod; ogni mod ha i propri salvataggi, punti memoria e replay
- annullare una partita crea un punto memoria; «continue unfinished game» compare nel menu principale
- anche i file replay sono specifici per mod


1.4.2.5
--------

- ``can_advance`` per upgrade di fase (distinto da ``can_research``); mostrato nell'interfaccia proprietà
- la fase iniziale predefinita è visualizzata all'avvio partita quando un edificio ha ``can_advance``
- ``hide_locked_commands`` in ``def parameters`` nasconde i comandi i cui requisiti non sono soddisfatti


1.4.2.4
--------

- nuova ``class phase`` (progressione stile età): ``phase_targets``, ``phase bonus``, ``units_auto_upgrade``
- alleanza dinamica: ogni richiesta di alleanza ha ora il proprio cooldown


1.4.2.3
--------

- alleanza dinamica durante una partita (F12 / Shift+F12 seleziona bersaglio; F4 richiede; Ctrl+F4 accetta; Shift+F4 annulla/rifiuta/lascia); le alleanze pre-partita non possono essere cambiate in-game
- correzioni bug campagne cooperative


1.4.2.2
--------

- modalità trattato: pace per una durata scelta (fino a 20 minuti), poi guerra
- campagna cooperativa sui server: qualsiasi giocatore che completa gli obiettivi contribuisce alla squadra


1.4.2.1
--------

Bug corretti:

- i suoni di passaggio non ritardano più gli annunci di nome luogo e coordinate
- le unità non guadagnano più bonus velocità a ogni revival
- le modifiche di upgrade a cost, time_cost e population_cost persistono ora dopo la ricerca
- gli upgrade heal e harm non si applicano più a ogni tipo di unità
- altitudine unità aeree ripristinata al comportamento 1.3.8.1


1.4.2.0
--------

Bug corretti:

- le unità rianimate possono di nuovo ricevere ordini
- gli auto-attacchi non attivano più il danno di carica
- gli upgrade sconto non influenzano più le unità senza la tech di sconto
- lo splash di carica a terra non colpisce più le unità aeree
- i trasporti con capacità ≥ 99 non si caricano più da soli


1.4.1.9
--------

- gerarchia ``square_name`` fino a 3 livelli (provincia / città / distretto); il TTS annuncia i nomi entrando da un'altra regione
- ulteriori ottimizzazioni di prestazioni


1.4.1.8
--------

- le coordinate mappa usano ``x,y`` (es. ``1,1``) invece di lettera+numero; la notazione legacy è ancora accettata
- ``square_name`` per nominare le caselle; traduzioni in ``tts.txt``
- unità e risorse iniziali di fazione possono essere definite in ``rules.txt`` (le definizioni mappa hanno priorità)


1.4.1.7
--------

- sistema abilità unificato (``class skill``) con ``effect_target`` e ``effect_range``
- buff multi-stat, buff aura (``buff_radius``), parametri harm/heal/regen ampliati


1.4.1.6
--------

- i debuff possono essere definiti sulle armi
- corretto fallimento caricamento salvataggio


1.4.1.5
--------

- parola chiave ``intro`` in ``style.txt`` per le descrizioni unità
- percezione diagonale ripristinata
- corretta UI produzione su edifici non produttori


1.4.1.4
--------

- trigger 1.3.5.2 migrati; mappe td1–td3 giocabili


1.4.1.3
--------

- sistema armi e armature; cambio arma manuale (A / Shift+A / B+X); ``auto_weapon_switch``
- sistema oggetti migrato da 1.3.5.2
- muri e cancelli di nuovo edificabili


1.4.1.2
--------

- ``can_repair`` sui lavoratori; pathfinding unità d'acqua e mining sulla riva migliorati
- più attributi nell'interfaccia proprietà


1.4.1.1
--------

- interfaccia proprietà potenziata con navigazione interattiva (can_train, skills, research, can_build)
- ``can_repair_ships`` per lavoratori ed edifici; riparazione navi sulla riva (distanza 6) e auto-riparazione edifici (distanza 8)


1.4.1
------

- la vista RPG in prima persona è a 360°; precisione di movimento migliorata


1.4.0.9
--------

- guida modalità RPG in prima persona; zoom dinamico F8 da 3×3 a 15×15; navigazione consapevole del percorso


1.4.0.8
--------

- ``minimal_mdg`` / ``minimal_rdg`` rinominati di nuovo in ``minimal_damage``
- tasti rapidi abilità RPG (1–0) in modalità prima persona


1.4.0.7
--------

- tassi di colpo critico corretti; crazy-Mod giocabile


1.4.0.6
--------

- modalità spettatore sui server; suoni vittoria/sconfitta in multigiocatore corretti


1.4.0.5
--------

- parole chiave ``food`` sostituite con ``population`` (es. ``population_cost``)
- economia più ricca: edifici risorsa, coltivazione e produzione auto/manuale
- ``rpg_bindings.txt`` riservato per futura personalizzazione tasti RPG


1.4.0.4
--------

- ``auto_production`` / ``manual_production``; ``is_gather`` / ``is_create``; ``class resource`` separato da ``class deposit``


1.4.0.3
--------

- musica di sfondo fazione e di battaglia (``\<faction\>\_music``, ``\<faction\>\_battle_music``)


1.4.0.2
--------

- suoni seleziona/conferma/indietro menu; musica di sfondo e di battaglia per menu


1.4.0.1
--------

- meccaniche di carica e contro-carica; tassi di trigger buff ampliati
- nuove condizioni di sconfitta: ``unit_lost``, ``key_unit_killed``, ``key_units_killed``, ``units_lost``, ``buildings_lost``, ``has_killed``; ``killed_target`` e ``has_killed`` supportano ``enemy`` / ``ally``


1.4
----

- rifacimento combattimento: ``mdg`` + ``mdg_vs`` (additivo), crit, piercing, explode
- sistema eroe e XP da 1.3.5.2 integrato
- ``title`` / campagna / parametri mappa accettano stringhe tra virgolette; formato traduzione ``tts.txt``
- mappe avanzate non impacchettate in ``multi/`` supportate
- corretti suoni riprodotti digitando nomi corrispondenti nelle caselle di input


1.3.9.8
--------

- sistema buff/debuff da 1.3.5.2 integrato
- i nemici appaiono subito entrando nella loro casella


1.3.9.7
--------

- ``can_train`` con quantità; ``can_change_to``; correzione menu ``can_use_tech`` / ``can_use_skill``


1.3.9.6
--------

- cost/time_cost/population_cost percentuali sugli upgrade; display risorse decimali


1.3.9.5
--------

- filtri oggetti (tasti M / N); selezione lingua ``cfg/language.txt``


1.3.9.3
--------

- correzioni cover/dodge terreno; la ricerca si applica alle unità future; suoni splash hit rimossi temporaneamente


1.3.9.2
--------

- effetti upgrade su cost/time/population; suoni splash hit; attributi float nell'UI proprietà


1.3.9.1
--------

- proprietà splash ``\_vs``; suono ``falling`` ritardato; regola attacco altezza proiettile


1.3.9.0
--------

- ``extraction_time`` / ``extraction_qty`` ripristinati; interfaccia proprietà Alt+V con ``attributes_bindings.txt``


1.3.8.8
--------

- ``can_gather`` / ``gather_time`` / ``gather_qty`` sui lavoratori; ``is_rewards`` / ``rewards_resource``


1.3.8.7
--------

- ricompense risorse per uccisione/distruzione; rimborso su auto-demolizione


1.3.8.5
--------

- mappe specifiche per mod via ``mods/\<mod\>/multi/``


1.3.8.4
--------

- produzione risorse edifici (``is_production``, ``production_type``, ecc.)


1.3.8.3
--------

- ereditarietà ``is_a`` flessibile (selettiva, esclusione, multi-genitore)


1.3.8.2
--------

- cattura proprietà; ``mdg_projectile`` / cover/dodge terreno; uscita contenitori migliorata
- grande rifacimento combattimento: sistema ``mdg``/``rdg``/``mdf``/``rdf``; sequenze danno; ``class skill``; modalità guard/chase; refactor sistema suoni


1.3.8.1
--------

Per le partite multigiocatore, questa versione richiede:

- client: 1.3.8 o successiva
- server: 1.2-c12 o successiva

Principali cambiamenti da 1.3.8:

Bug corretti:

- in una partita ripristinata, il tasto R selezionava qualsiasi soldato (grazie a Marco Oros per la segnalazione)
- quando costruire un menu richiede troppo tempo, i tasti ripetuti si accumulavano
- speriamo di evitare qualsiasi glitch di volume quando viene creata una sorgente sonora
- le mappe personalizzate appariranno dopo le mappe ufficiali
- eseguire server.py non richiede alcun pacchetto


1.3.8
------

Per le partite multigiocatore, questa versione richiede:

- client: 1.3.8 o successiva
- server: 1.2-c12 o successiva

Principali cambiamenti da 1.3.7:

- aggiunto tts_digit_coefficient in cfg/parameters.toml

Bug corretti:

- i percorsi tra terra e acqua saranno mantenuti se entrambe le caselle sono terra
- le unità fuggiranno più spesso verso la casella precedente
- gestione corretta dei file replay che non sono timestamp (grazie a dnl-nash)
- invio segnalazioni bug solo se il client è un eseguibile

Traduzioni:

- aggiunta traduzione bielorussa (grazie a Uladzimir)
- aggiornata traduzione slovacca (grazie a Marco Oros)


1.3.7
------

Per le partite multigiocatore, questa versione richiede:

- client: 1.3.7 o successiva
- server: 1.2-c12 o successiva

Cambiamenti da 1.3.6:

Ora le unità possono attaccare dall'interno di veicoli o edifici:

- le unità a distanza possono attaccare come al solito
- le unità da mischia possono attaccare solo da terra e senza portata aggiuntiva
- le unità da mischia non possono attaccare da veicoli aerei
- nel gioco predefinito: le unità possono entrare in muri, cancelli e torri

Problemi risolti con i contrattacchi verso una casella vicina:

- le unità che non possono contrattaccare resteranno silenziose
- le unità difensive non contrattaccheranno

Altro:

- ripristinata la notifica «attack!»
- correzione bug: un'unità non entrava in un edificio se l'ordine era dato da un'altra casella
- corretto: ripristino partita
- gli attacchi inter-casella potrebbero funzionare meglio

Modding:

- aggiunto armor_vs
- ora «damage_vs» funziona con «is_a» (inclusi diversi livelli di «inheritance» e «inheritance» multipla)

Creazione mappe:

- mappe ufficiali «multi» spostate in res/multi
- le «folder maps» multigiocatore devono essere zipate per essere giocate online
- rimosso il file «maperror.txt» (l'informazione è già nel messaggio di errore in-game).

Cambiamenti al formato campagna:

- mods.txt sostituito con la parola chiave «mods» in campaign.txt
- parola chiave «title» in campaign.txt
- nuovo vincolo: una mappa missione complessa deve essere memorizzata come file zip


1.3.6
------

Per le partite multigiocatore, questa versione richiede:

- client: 1.3.6 o successiva
- server: 1.2-c12 o successiva

Cambiamenti da 1.3.5:

Comportamento unità:

- bug corretto: le unità offensive vicine contrattaccheranno di nuovo automaticamente (si sposteranno nella casella dell'attaccante e poi torneranno alle posizioni di partenza)
- bug corretto: le unità difensive fuggiranno di nuovo

Interfaccia:

- la descrizione delle unità controllate sarà meno confusa
- seguito di gruppo migliorato (tasto spazio): l'interfaccia di solito seguirà il fronte del gruppo
- bug corretto: in style.txt, noise_if_very_damaged non suonava mai
- bug corretto: SAPI non funzionava

Acqua:

- d'ora in poi, il gioco non creerà percorsi anfibi (risolve il seguente problema: se il percorso più breve verso la destinazione includeva una casella d'acqua, le unità di terra camminavano in acqua e morivano)
- problema risolto: un mago poteva richiamare unità d'acqua su caselle non-acqua (Ora un mago richiamerà le unità d'acqua sulla casella d'acqua adiacente più vicina.)

Multigiocatore:

- avviare un server non privato auto-configurerà il router (funziona solo se UPnP è attivato sul router; la configurazione è rimossa automaticamente dal router dopo 20 minuti di inattività)
- configurazione più facile del server standalone
- auto-discovery server locale via broadcast UDP (Il server locale apparirà nel menu «choose a server in a list».)
- bug corretto: nelle partite multigiocatore, un giocatore non-admin poteva impostare una velocità più lenta

Traduzioni:

- aggiornate le traduzioni brasiliano-portoghese, cinese, ceca, italiana e slovacca

Creazione mappe:

- quando possibile, emettere un avviso invece di un errore mappa
- bug corretto: in alcuni casi, un trigger selezionava più unità di quelle specificate. Ad esempio, se ci sono 3 draghi e molti fanti in a1, (a1 10 dragon footman) selezionava 3 draghi e 7 fanti.


1.3.5
------

Per le partite multigiocatore, questa versione richiede:

- client: 1.3.5 o successiva
- server: 1.2-c12 o successiva

Cambiamenti da 1.3.4:

- bug corretto: non si poteva salvare una partita con terreno
- corretto: il suono di colpo non veniva emesso se uccideva il bersaglio
- corretto: il gioco si bloccava se non c'era abbastanza spazio in una casella per creare un'unità

Internazionalizzazione:

- convertiti tutti i file tts.txt in UTF-8 con firma BOM. La codifica è ancora definita esplicitamente nella prima riga come UTF-8. La firma BOM potrebbe aiutare alcuni editor di testo a selezionare UTF-8 automaticamente.
- userà sempre UTF-8 (o ASCII) per i file di testo diversi da tts.txt (rules.txt, style.txt, ecc.)
- aggiornata traduzione spagnola (grazie a Oscar Corona)


1.3.4
------

Per le partite multigiocatore, questa versione richiede:

- client: 1.3.4 o successiva
- server: 1.2-c12 o successiva

Cambiamenti da 1.3.3:

- probabilmente corretta la sintesi vocale in alcuni altri casi (segnalate se ancora non riuscite ad avviare il client)
- ripristinati salvataggio e ripristino (sembra funzionare, ma fate attenzione)
- ripristinate risorse e tech infinite per «aggressive computer 2» (più interessante)

Multigiocatore:

- il client ricorderà l'elenco server scaricato in precedenza e lo userà se il metaserver è temporaneamente giù
- in «enter the IP address of the server», inserire un indirizzo IP vuoto selezionerà il vostro computer (non serve digitare: «localhost»)
- server standalone: rimossa la dipendenza da pygame

Interfaccia:

- comando console: «a u_recall» aggiungerà l'upgrade recall al giocatore corrente
- bug minore corretto: l'interfaccia non seguiva un'unità dentro un trasporto (se l'unità era in modalità follow prima di essere trasportata)

Internazionalizzazione:

- aggiornata traduzione italiana (grazie a Luigi Russo)

Campagna principale:

- aggiunto capitolo 12, una mappa piccola per mostrare come funzionano le foreste dense (la regola è: «qualsiasi percorso tra due foreste dense è bloccato»)

Suggerimento: per controllare rapidamente i miglioramenti in un capitolo specifico di una campagna già giocata:

- premete il tasto «console» sotto Escape e premete «v» e Invio per una vittoria istantanea
- oppure modificate user/campaigns.ini: in [single_campaign] «chapter = 12» ad esempio


1.3.3
------

Per le partite multigiocatore, questa versione richiede:

- client: 1.3.3 o successiva (se compatibile)
- server: 1.2-c12, 1.3.0, 1.3.1, 1.3.2, 1.3.3 o successiva (se compatibile)

Cambiamenti da 1.3.2:

- bug corretto: un'unità non si fermava dopo aver usato un'abilità che richiedeva di avvicinarsi (deadly fog, exorcism...) e si muoveva verso il nemico...
- bug corretto: il gioco richiedeva un bersaglio per un'abilità centrata sul caster (ad esempio: raise dead)
- bug corretto: l'acqua non poteva essere vista da terreno basso (ad esempio nella mappa jl7)

L'interfaccia mappa dovrebbe risultare più naturale:

- muoversi nella mappa non causerà collisioni se controllate un'unità volante
- muoversi nella mappa non causerà collisioni se state definendo il bersaglio di un ordine recall (ad esempio)
- rimosse le collisioni tra acqua e terreno basso

Foreste dense:

- bug corretto: le foreste dense creavano percorsi quando venivano sgomberate (anche se non c'erano percorsi prima)
- ora le foreste sono dense se hanno almeno 7 woods (invece di 3)
- mappa multigiocatore 8: aggiornata (7 woods) e migliorata (economia più veloce)
- editor: palette terreno aggiornata (foresta densa se almeno 7 woods)

Internazionalizzazione:

- bug corretto: le mappe con caratteri non US-ASCII non potevano essere lette su piattaforme che usano GBK o UTF-8 di default (ora le mappe sono sempre lette come UTF-8 e gli errori sono sostituiti con «?»)
- convertite le seguenti mappe in UTF-8: bs2, can1, qc1, qc2 e qc3
- aggiornata traduzione polacca (grazie a Patryk Mojsiewicz)

Piccoli cambiamenti nella campagna principale:

- capitolo 9: con il bug «deadly fog» corretto, i necromanti dovrebbero essere più facili da gestire
- capitoli 5 e 10 leggermente migliorati

Suggerimento: per controllare rapidamente i miglioramenti in un capitolo specifico di una campagna già giocata:

- premete il tasto «console» sotto Escape e premete «v» e Invio per una vittoria istantanea
- oppure modificate user/campaigns.ini: in [single_campaign] «chapter = 11» ad esempio


1.3.2
------

Cambiamenti da 1.3.1:

Cambiamenti principali:

- il menu «choose a server» includerà qualsiasi server con una versione server compatibile (non solo la stessa versione) così i server non dovranno essere aggiornati così spesso
- i client compatibili con versioni diverse potranno giocare insieme
- i server «nearest» appariranno per primi nel menu «choose a server» (server con il ritardo di risposta più piccolo)
- il tempo impiegato per verificare se un server è disponibile sarà indicato (espresso in millisecondi) nel menu «choose a server» per confronto
- i server non disponibili non appariranno nel menu «choose a server»

Cambiamenti minori:

- leggermente ridotta la verbosità di server.log
- migliorata la guida al server standalone (ancora non perfetta però)
- aggiunte «release notes» alla documentazione

1.3.1
------

Cambiamenti da 1.3.0:

- probabilmente corretto: il gioco non partiva su Windows 7 (ImportError: DLL load failed while importing _socket)
- corretto: a volte il gioco non partiva finché non si eliminava la cartella «gen_py» in «appdata\local\Temp» (AttributeError: module 'win32com.gen_py...' has no attribute 'CLSIDToClassMap')
- corretto: poteva mancare vcruntime140.dll
- corretto: non si riusciva a ottenere l'elenco dei server
- corretto: premere A si comporta come prima e premere Control+A selezionerà solo gli ordini inattivi

1.3.0
------

Cambiamenti da 1.2-c12:

Cambiamenti principali:

- solo muri e cancelli possono essere costruiti sulle uscite (o qualsiasi edificio «buildable on exits only»)
- ora una torre può essere costruita solo al centro di una sotto-casella, e solo una torre per sotto-casella. La posizione di una torre può essere selezionata in diversi modi:

  - in modalità zoom: seleziona la sotto-casella corrente (deve essere libera)
  - in modalità casella: seleziona qualsiasi sotto-casella libera, partendo da quella centrale
  - se è selezionato un oggetto: seleziona la sotto-casella che lo racchiude (deve essere libera)

- ora lo screen reader è il TTS predefinito

Cambiamenti tecnici:

- migrato a Python 3
- sostituiti tutti i TTS con accessible_output2 (patchato per supportare Linux)

Bug corretti:

- non si poteva controllare un'unità resuscitata che era in un gruppo
- un lavoratore che aveva rimandato costruzione o raccolta per eliminare un intruso non tornava al suo compito e lo completava sul posto
- un'unità poteva vedere un plateau dal basso
- un'unità non poteva vedere in diagonale
- non si poteva selezionare una casella come bersaglio per costruire un cancello (verrà selezionata un'uscita libera)

Miglioramenti interfaccia:

- modalità zoom: validare un ordine di costruzione di un muro (o un cancello) senza selezionare un bersaglio specifico selezionerà automaticamente l'uscita locale (se non è bloccata)
- tab selezionerà prima qualsiasi nemico
- premere escape quando è selezionato un bersaglio selezionerà la casella corrente
- bug corretto: ora entrare o uscire dalla modalità zoom selezionerà la mini-casella o casella come bersaglio (invece di mantenere il bersaglio selezionato)
- aggiunte virgole in alcuni messaggi (per chiarezza)
- riepilogo nemici più breve
- bug corretto: diceva «building site» e non il tipo di edificio
- bug corretto: in modalità zoom, un ordine predefinito per un edificio non impostava il punto di raduno sulla sotto-casella ma sulla casella
- bug corretto: una partita in pausa non usciva
- bug corretto: premere Space dirà gli ordini esatti anche quando alcune unità hanno ordini diversi (Molto utile per controllare quanti lavoratori stanno raccogliendo oro, legno, ecc. (premendo D). Potrebbe essere utile sapere quante unità in un gruppo si stanno muovendo e quante sono arrivate. Premere Control + Shift + S darà un riepilogo completo degli ordini di soldati e lavoratori.)
- in modalità costruzione, tab selezionerà i prati prima delle uscite
- la descrizione di un ordine di pattuglia riepilogherà tutti i waypoint
- bug corretto: premere Tab selezionava le uscite bloccate
- bug corretto: non è più possibile costruire un altro muro sulla stessa uscita
- modalità zoom: se non si trova terreno edificabile mentre un ordine di costruzione è stato validato su una sotto-casella, verrà sollevato un errore (invece di cercare terreno edificabile nella casella che la racchiude
