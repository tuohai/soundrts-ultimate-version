
Notas de la versión
===================

.. contents::

1.5.3.5
-------

**Corregido: las mutaciones de larva en StarCraft 2 ahora exigen los edificios tecnologicos originales, entrada duplicada de viper eliminada, zergling de StarCraft 1 necesita spawning_pool**

- **Corregido**: en StarCraft 2 la ``larva`` podia mutar antes a casi cualquier unidad Zerg (``zergling``, cucaracha, hidralisco, mutalisco...) en cuanto habia recursos, sin edificio tecnologico, porque esas unidades no declaraban ``requirements``; las mismas unidades figuraban ademas en ``can_train`` de sus edificios, por lo que la ``viper`` aparecia dos veces en los menus: mutacion de larva sin requisito y entrenamiento en la Hive. Cada unidad mutable desde larva declara ahora su requisito canonico (``spawning_pool``, ``baneling_nest``, ``roach_warren``, ``hydralisk_den``, ``lurker_den``, ``infestor_pit``, ``spire``, ``ultralisk_cavern``, ``greater_spire``), ``can_upgrade_to`` de la larva es la unica via de produccion y se eliminan los ``can_train`` duplicados (la Hive conserva el entrenamiento de zangano). El ``ravager`` se suma a la lista de mutaciones tras ``roach_warren``.
- **Corregido**: StarCraft 1 fue auditado igual: salvo el ``zergling``, el resto ya tenia requisito de edificio; el zergling declara ahora ``requirements spawning_pool`` y la ``hatchery`` ya no entrena zerglings directamente.
- **Corregido**: Warcraft 1/2/3 tenian el mismo defecto: unidades avanzadas sin ``requirements`` entrenables en cuanto habia recursos. En WC1/WC2 los arqueros (``archer``/``spearman``) exigen ahora aserradero, los caballeros/saqueadores/ogros (``knight``/``raider``/``ogre``) exigen herreria y la ``catapult`` exige aserradero + herreria; en WC3 el ``knight`` exige castillo + aserradero + boveda arcana, el ``priest`` pasa al santuario arcano, el ``raider``/``shaman`` orcos pasan a la bestiaria/cabaña espiritual, ``troll_headhunter``/``troll_berserker`` exigen aserradero (el berserker ademas sala de nivel 2), los muertos ``abomination``/``necromancer`` se unen a banshee/gargoila/dragon helado con el matadero como unico productor (la cripta solo entrena necrófagos) y el ``druid_of_the_claw`` pasa al antiguo del saber: las unidades avanzadas ya no aparecen tambien en productores de bajo nivel (``lumber_mill``, ``blacksmith``, ``arcane_vault``, ``arcane_sanctum``, ``beastiary``, ``spirit_lodge``, ``slaughterhouse``, ``ancient_of_lore``).
- **Corregido**: las mejoras de edificios en Warcraft 1/2/3 y StarCraft 2 eran antes gratuitas: la orden cobra (costo total destino - costo total actual), pero las reglas guardaban solo la tarifa de mejora (normalmente menor que el total actual), asi que la diferencia se recortaba a 0. Las cadenas de ayuntamiento guardan ahora totales acumulados, y la diferencia equivale a la tarifa original: WC3 ``keep``/``castle``, ``stronghold``/``fortress``, ``halls_of_the_dead``/``black_citadel``, ``tree_of_ages``/``tree_of_eternity``; WC2 ``keep``/``castle``/``fortress``; WC1 ``keep``/``stronghold``; SC2 ``orbital_command``/``planetary_fortress``, ``warp_gate``, ``hatchery``->``lair``->``hive`` y ``greater_spire`` cobran ahora correctamente; la ``tower`` de WC2 exige ahora ``blacksmith``, como en el original. Los edificios de nivel 1 (necropolis, cripta, altar, zigurat...) no tienen requisitos en el original tampoco y no cambian; los cambios de forma de unidad (explorador, paladin...) tambien son gratuitos en el original y no cambian.
- **Nota**: la aparicion de larvas en la hatchery (tope 3, cada 11 segundos; igual en Lair/Hive) ya coincidia con el StarCraft 2 original y no cambia; esta version solo añade los requisitos y elimina los duplicados.
- **Verificado**: ``soundrts/tests/test_classic_rts_mods.py`` fija la tabla de requisitos de larva SC2, el productor unico de la ``viper`` (solo larva), los requisitos Zerg de SC1 y los requisitos/productor unico de unidades WC1/2/3; ``soundrts/tests/test_changelog_1535.py`` contrasta estas notas con las reglas y la tabla de tarifas de mejora de edificios.
- **Alcance**: ``mods/starcraft2/rules.txt``, ``mods/starcraft1/rules.txt``, ``mods/warcraft1/rules.txt``, ``mods/warcraft2/rules.txt``, ``mods/warcraft3/rules.txt``, ``soundrts/tests/test_classic_rts_mods.py``, ``soundrts/tests/test_changelog_1535.py``.

1.5.3.4
-------

**Corregido: los cinco mods RTS clasicos ahora aplican los requisitos originales de construccion**

- **Corregido**: los trabajadores en Warcraft 3 (las cuatro razas), Warcraft 1, Warcraft 2, StarCraft 1 y StarCraft 2 antes podian construir cualquier estructura en cuanto podian pagarla, porque los edificios avanzados no declaraban ``requirements``. Cada edificio del plantel ahora declara su requisito canonico del arbol tecnologico original (por ejemplo, el Castillo de Warcraft 3 necesita el Altar de Reyes, el Castillo de Warcraft 2 necesita Fortaleza, Cuartel, Aserradero, Herreria y Caballerizas, el Puertoespacial de StarCraft 2 necesita una Fabrica, y la Aguja/Incubadora Zerg necesita Guarida).
- **Corregido**: las casas municipales de nivel 2/3 de Warcraft 3 y Guarida/Colmena/Gran Aguja de StarCraft 2 solo se obtienen por evolucion y ya no son construibles directamente; la Incubadora de StarCraft 2 gano ``can_upgrade_to lair`` para mantener alcanzable la cadena Zerg.
- **Verificado**: ``soundrts/tests/test_classic_rts_mods.py`` fija la tabla canonica de requisitos para los cinco mods y comprueba que cada requisito exista en su mod.
- **Alcance**: ``mods/warcraft3/rules.txt``, ``mods/warcraft1/rules.txt``, ``mods/warcraft2/rules.txt``, ``mods/starcraft1/rules.txt``, ``mods/starcraft2/rules.txt``, ``soundrts/tests/test_classic_rts_mods.py``.

1.5.3.3
-------

**Añadido: efectos de sonido sintetizados para los cinco mods RTS clásicos, conectados a cada espacio de estilo**

- **Añadido**: efectos ``.ogg`` originales recién sintetizados en ``mods/starcraft1/ui/effects/``, ``mods/starcraft2/ui/effects/``, ``mods/warcraft1/ui/effects/``, ``mods/warcraft2/ui/effects/`` y ``mods/warcraft3/ui/effects/`` que cubren armas e impactos de unidades, hechizos, trabajo de edificios, recolección, entrega de recursos a la base, selección, movimiento y ambiente.
- **Añadido**: los sonidos de movimiento distinguen ahora el modo de locomoción (botas, cascos, ruedas, orugas, alas y pasos pesados), así que infantería, caballería, vehículos y unidades aéreas ya no comparten un único paso genérico.
- **Añadido**: los sonidos de recolección de minerales y gas vespeno, extracción de gas y entrega de recursos están vinculados en ambos mods de StarCraft, y los ruidos repetidos de recolección y ambiente suenan desde el primer golpe en lugar de permanecer mudos durante todo un viaje.
- **Corregido**: cada archivo de efecto de los cinco mods clásicos se referencia ahora desde el ``ui/style.txt`` de su mod; los sonidos antes huérfanos (54 archivos) están vinculados a espacios de ataque, impacto, recolección, almacenamiento, construcción o movimiento.
- **Ámbito**: ``mods/starcraft1/ui/``, ``mods/starcraft2/ui/``, ``mods/warcraft1/ui/``, ``mods/warcraft2/ui/``, ``mods/warcraft3/ui/``, ``tools/gen_classic_rts_sfx.py``, ``soundrts/tests/test_classic_rts_mods.py``.

**Corregido: los mapas de StarCraft siempre incluyen gas vespeno y las plataformas petrolíferas de Warcraft 2 producen petróleo**

- **Corregido**: los mapas multijugador de StarCraft 1 y StarCraft 2 incluyen ahora géiseres de gas vespeno junto a los campos de minerales, para que las líneas de unidades que dependen del gas estén realmente disponibles en juego normal.
- **Corregido**: los mapas multijugador de Warcraft 2 incluyen depósitos ``oil_patch``; una ``oil_rig`` terminada produce ahora petróleo de verdad. La plataforma lleva ``is_an_extractor 1``, ``is_gather 1`` y ``auto_production 1`` con ``production_type resource3``, así que la extracción automática comienza al terminar y descuenta el yacimiento sobre el que se construyó.
- **Ámbito**: ``mods/starcraft1/multi/``, ``mods/starcraft2/multi/``, ``mods/warcraft2/multi/``, ``mods/warcraft2/rules.txt``, ``soundrts/tests/test_classic_rts_mods.py``.

**Corregido: los héroes de Warcraft 3 pueden subir de nivel en juego normal y revivir a un precio razonable**

- **Problema**: los nueve héroes de Warcraft 3 (``paladin``, ``archmage``, ``mountain_king``, ``blade_master``, ``far_seer``, ``death_knight``, ``lich``, ``demon_hunter``, ``keeper_of_the_grove``) definían ``xp_thresholds`` y atributos de héroe, pero toda unidad ordinaria tenía ``xp_reward 0``, así que matar enemigos no otorgaba experiencia y los héroes en la práctica nunca subían de nivel.
- **Problema**: cinco héroes cobraban ``revival_cost 100000 0``, un precio imposible de pagar, mientras los otros cuatro no cobraban nada.
- **Corrección**: las 44 unidades de Warcraft 3 tienen ahora un ``xp_reward`` escalado por coste (unidades básicas 25, avanzadas 50–80, héroes 150), y los nueve héroes comparten ``revival_cost 150 50`` con ``revival_time 40``.
- **Corrección**: ``increase_xp`` en ``soundrts/worldunit/world_status_update.py`` liquida ahora en bucle en lugar de conceder un solo nivel, de modo que una gran recompensa aplica en orden las estadísticas y los bonus de atributo de cada nivel cruzado (una unidad con ``level_up_reset_xp`` sigue deteniéndose tras su primer nivel, como antes).
- **Verificado**: un ``paladin`` de nivel 1 que gana 600 XP llega al nivel 3 con sus atributos aumentados; tras morir revive en su altar a los 40 segundos, paga 150 de oro y 50 de madera, y conserva su nivel.
- **Ámbito**: ``mods/warcraft3/rules.txt``, ``soundrts/worldunit/world_status_update.py``, ``soundrts/tests/test_level_skills.py``, ``soundrts/tests/test_changelog_1533.py``.

1.5.3.2
-------

**Añadido: cinco mods clásicos de RTS — StarCraft 1, StarCraft 2, Warcraft 1, Warcraft 2 y Warcraft 3**

- **Añadido**: cinco conversiones totales independientes y basadas en reglas. Define ``mods = starcraft1``, ``mods = starcraft2``, ``mods = warcraft1``, ``mods = warcraft2`` o ``mods = warcraft3`` en ``SoundRTS.ini`` para jugarlas. Cada mod incluye 96 mapas multijugador y conjuntos completos de interfaz/TTS en 13 idiomas.
- **Añadido**: ``starcraft1`` (Brood War, título 776001) y ``starcraft2`` (Legacy of the Void, 776002) usan una economía de minerales y gas vespeno con las mecánicas compartidas de StarCraft — escudos, campos de creep y psiónicos, anexos, despegue de edificios, edificios en llamas y extracción de gas — además de sus propias unidades, habilidades y scripts de IA.
- **Añadido**: ``warcraft1`` (Orcs & Humans, 776003) tiene las facciones Humano y Orco con una economía de oro y madera y lanzadores de hechizos sencillos. ``warcraft2`` (Beyond the Dark Portal, 776004) añade petróleo, unidades navales y lanzadores de hechizos mago/clérigo. ``warcraft3`` (Reign of Chaos, 776005) tiene cuatro facciones (Humano, Orco, No Muerto, Elfo de la Noche) con oro y madera, impuesto de mantenimiento, héroes y lanzadores de hechizos.
- **Añadido**: los sonidos genéricos de combate y economía se reutilizan del juego base cuando conviene; cada sonido específico de hechizo en los mods nuevos es una síntesis original guardada en la carpeta ``ui/effects/`` de cada mod.
- **Ámbito**: ``mods/starcraft1/``, ``mods/starcraft2/``, ``mods/warcraft1/``, ``mods/warcraft2/``, ``mods/warcraft3/``, ``soundrts/tests/test_classic_rts_mods.py``.

**Añadido: mecánicas genéricas del motor — atributos de héroe, mantenimiento, extractores, efectos de habilidad y estados de combate**

- **Añadido**: atributos principales de héroe definidos por reglas: filas ``attribute`` (valor base y ganancia por nivel), filas ``attr_bonus`` que convierten cada punto de atributo en estadísticas derivadas, puertas de nivel ``xp_thresholds`` y héroes ``is_revivable`` cuyo cadáver solo resucita tras pagar ``revival_cost``. Ningún nombre de atributo está hardcodeado.
- **Añadido**: impuesto de mantenimiento con ``upkeep_tiers`` / ``upkeep_resources``: cuando la población usada de un jugador supera un umbral porcentual, ese mismo porcentaje se descuenta solo de los ingresos recolectados en los huecos de recurso indicados.
- **Añadido**: edificios extractores con ``is_an_extractor``, ``deposit_volume`` y ``depleted_production_qty`` (un extractor absorbe las reservas de su depósito, se agota con la producción y continúa al ritmo agotado), más control del ritmo de recolección: ``gather_slots`` (trabajadores extrayendo a la vez), ``gather_max_workers`` (trabajadores que la IA asigna en total) y ``gather_trip_interval_ms`` — las minas de oro de Warcraft 3 usan 1 / 5 / 1000 para que una mina nunca supere un viaje por segundo.
- **Añadido**: ``hp_regen_out_of_combat_delay`` / ``mana_regen_out_of_combat_delay`` para que la regeneración espere a que la unidad esté fuera de combate un tiempo.
- **Añadido**: estados de buff definidos por reglas — ``stop_actions``, ``invulnerable``, ``rooted``, ``block_ranged``, ``block_regen``, ``invisible``, ``attack_slow_percent``, ``speed_slow_percent``, ``spell_vuln_percent``, ``damage_taken_percent``, ``miss_chance_percent`` y ``explode_harm`` / ``explode_radius`` al expirar — y nuevos efectos de habilidad liquidados por las rutas heal / emp / purge / cleanse / blink / pull / chain / burn_mana / consume / steal / dark_ritual / debuffs_area.
- **Añadido**: nuevas mecánicas de combate — ``lifesteal_percent`` / ``lifesteal_flat``, aturdimiento cuerpo a cuerpo ``bash_chance_percent`` (con ``bash_damage_bonus``, ``bash_stun_ms`` y ``bash_stun_buff``), ``cleave_percent`` / ``cleave_radius``, detección ``true_sight``, auras mediante ``aura_buff`` / ``aura_buffs`` / ``aura_enemy`` / ``aura_include_self``, edificios en llamas, metamorfosis, fusión de unidades mediante ``can_merge_into`` / ``MergeIntoOrder`` (por ejemplo, dos Altos Templarios en un Archon) y unidades empaquetables que se despliegan/recogen con ``unpack_time`` / ``pack_time``.
- **Añadido**: cada parámetro nuevo aparece ahora en la interfaz de atributos, con etiquetas habladas en los 13 idiomas de interfaz.
- **Ámbito**: ``soundrts/world_hero_attributes.py``, ``soundrts/world_upkeep.py``, ``soundrts/definitions.py``, ``soundrts/worldbuff.py``, ``soundrts/worldskill.py``, ``soundrts/world_extractor.py``, ``soundrts/worldresource.py``, ``soundrts/msgparts.py``, ``soundrts/tests/test_classic_rts_engine.py``, ``soundrts/tests/test_classic_skill_settlement.py``, ``soundrts/tests/test_new_mechanic_attributes_ui.py``.

**Cambio: trabajo de rendimiento en percepción, decisiones de IA y actualización por tick de las unidades**

- **Cambio**: se eliminaron las búsquedas por reflexión más calientes (``getattr`` / ``hasattr``) de la selección de objetivos, de ``decide`` / ``can_attack``, del sistema de percepción (``known_enemies``, ``_update_perception``, ``_update_memory``), del cálculo de velocidad real y de las consultas de reglas, sustituyéndolas por lecturas directas de atributos con respaldo ``try`` / ``except AttributeError`` para objetos duck-typed. En el banco interno ``cw1`` (15 IA beginner, 5 minutos de juego) el tick medio bajó de unos 235 ms a unos 92 ms, y las llamadas a ``getattr`` en la misma ventana cayeron de unos 61 millones a unos 40 millones.
- **Ámbito**: ``soundrts/combat/targeting.py``, ``soundrts/combat/damage_calculation.py``, ``soundrts/definitions.py``, ``soundrts/worldplayerbase/perception.py``, ``soundrts/worldplayerbase/resources.py``, ``soundrts/worldunit/world_ai_decision.py``, ``soundrts/worldunit/worldcreature.py``, ``soundrts/worldunit/worldworker.py``, ``soundrts/world/world_game.py``.

**Corregido: la pantalla de atributos recuerda el foco izquierda/derecha al volver de un detalle**

- **Problema**: en la pantalla de atributos, al entrar en un subelemento (entrenar / investigar / usar / mejorar) con Enter y pulsar Esc, el foco volvía al primer subelemento en lugar de quedarse en el que habías abierto, porque la actualización por terreno reconstruía la lista y restablecía el índice de foco horizontal (izquierda/derecha) a 0. El detalle anidado también perdía el nivel exterior.
- **Solución**: al entrar en un detalle se guarda ahora el foco actual (``push_saved_attributes_state``) en una pila identificada por el propio subelemento, y Esc lo restaura por identidad, así el foco sigue en el mismo elemento aunque la lista reconstruida lo reordene. Los detalles anidados se desenrollan un nivel cada vez.
- **Ámbito**: ``soundrts/attributes/utils.py``, ``soundrts/attributes/key_bindings.py``, ``soundrts/attributes/display_interface.py``, ``soundrts/tests/test_attributes_focus_restore.py``.

**Corregido: los sonidos de recolección y ambiente en bucle ya no quedan mudos durante todo un viaje**

- **Problema**: los ruidos repetidos de recolección (``RepeatNoise``) esperaban un retraso aleatorio de hasta un intervalo (~1,5 s) antes del primer golpe, mientras que las fases de recolección en los mods WC/SC pueden durar solo 2 s: un viaje entero de minería/tala solía no sonar nada. Los sonidos aún decodificándose (o sin canal libre) también quemaban un intervalo completo en silencio, y los bucles de recoger/construir/reparar ni siquiera se precargaban.
- **Solución**: el primer golpe de un ruido repetido suena ahora al instante; si el sonido aún no está decodificado o no hay canal libre, reintenta a los 0,15 s en lugar de esperar un intervalo completo. El precargador de efectos diferidos carga también ``noise``, ``noise_when_building``, ``noise_when_repairing`` y cada bucle de recolección ``noise_when_exploiting_<type>`` del tipo de unidad.
- **Ámbito**: ``soundrts/animation.py``, ``soundrts/clientgameentity/sfx_deferred.py``.

**Corregido: The Legend of Raynor capítulo 28 — el Callejón del Asesino es transitable y el Cruce del Enviado es amistoso**

- **Problema**: los nueve objetivos ``demo_marker_footman`` del Callejón del Asesino aparecían en casillas de montaña/alturas (``ad30``) y se ahogaban en el primer tick, y entregar la espada corta al tercer mensajero en el Cruce del Enviado provocaba la represalia del campamento neutral de allí.
- **Problema**: en solitario, el paso de desintensificación cooperativo también reducía los objetivos puzle ``ad30 3 demo_marker_footman`` de 3 a 2 infantes, así que el objetivo ``killed_target 3`` nunca podía cumplirse como se diseñó.
- **Solución**: las casillas de montaña y alturas se movieron de ``ad30`` a ``31,30`` para que el Callejón del Asesino sea transitable, y el campamento neutral de ``o15`` se llama ahora ``envoy_camp`` con alianza 1, así el Cruce del Enviado ya no te ataca. Los textos de objetivo en chino e inglés se aclararon para coincidir.
- **Solución**: el capítulo 28 lleva ahora el marcador ``; solo: do not deintensify``, así el adaptador en solitario ya no divide por 1,5 sus cuentas ``computer_only``: ``ad30 3 demo_marker_footman`` permanece en 3 infantes en solitario en lugar de convertirse en silencio en 2. El marcador ``; solo: keep pinned start`` conserva igualmente ``random_starts 0`` para que el inicio fijado y sus disparadores propios sigan siendo alcanzables en solitario.
- **Solución**: pulsar Tab para inspeccionar estos PNJ anuncia ahora también su número: cuando existen varias unidades del mismo tipo, el título hablado informa del número que coincide con el ``map_select_index`` (dentro de la misma casilla) o ``map_select_global_index`` (en caso contrario) del disparador, contando desde 1, la misma numeración que usan los selectores ``killed_target`` / ``npc_has_item``. Un tipo que solo apareció una vez no lleva número.
- **Ámbito**: ``res/single/The Legend of Raynor/28.txt``, ``res/single/The Legend of Raynor/ui/tts.txt``, ``res/single/The Legend of Raynor/ui-zh/tts.txt``, ``soundrts/campaign_map_mode.py``, ``soundrts/clientgameentity/properties.py``, ``soundrts/tests/test_give_item_to_npc.py``.

**Corregido: las definiciones ``is_a`` cíclicas o autorreferentes ya no rompen el cargador**

- **Solución**: la búsqueda de herencia de reglas (``_val`` en ``soundrts/definitions.py``) registra ahora las definiciones visitadas, así una cadena ``is_a`` autorreferente (por ejemplo ``def footman`` / ``is_a footman`` en un archivo de estilo de mod) termina en lugar de recursar hasta ``RecursionError``.
- **Ámbito**: ``soundrts/definitions.py``.


**Corregido: los depósitos de los mapas RTS clásicos ahora contienen suficientes recursos**

- **Problema**: los mapas multijugador de Warcraft III, StarCraft I y AoE2 heredaron la escala original de 75 unidades, mientras sus trabajadores transportan 5-15 por viaje (los aldeanos de AoE2, 10), de modo que una mina de oro o un bosque inicial se agotaba tras solo unos viajes.
- **Corrección**: las cantidades de minas de oro, bosques y campos de minerales en los mapas multijugador de Warcraft III, StarCraft I y AoE2 se multiplican por 10 (261 mapas en total). En AoE2 solo se escalaron las líneas heredadas literalmente de los mapas originales; sus mapas de campaña y sus depósitos de piedra y bayas ya estaban en la escala correcta y no cambian.
- **Documentación**: ``mod/modding.rst`` (en los cinco idiomas) incorpora una referencia de mecánicas RTS clásicas que cubre atributos de héroe y resurrección, impuesto de mantenimiento, aturdimiento/golpe en área/robo de vida, porcentajes de buff, marcas de estado, auras, fusiones, transportes, ritmo de recolección, anexos de edificios y parámetros relacionados.
- **Alcance**: ``mods/warcraft3/multi/``, ``mods/starcraft1/multi/``, ``mods/aoe2/multi/``, ``doc_src/src/es/mod/modding.rst``.

1.5.3.1
-------

**Corregido: las unidades y edificios de AoE2 ahora tienen efectos de combate**

- **Problema**: muchas unidades y edificios de AoE2 no tenían sonidos de disparo ni de impacto. El caso más evidente era el castillo, que disparaba y acertaba sin sonido:; varias unidades DLC, fortificaciones y elefantes de guerra tenían el mismo problema. Las entradas vacías de ``mdg_hit`` / ``rdg_hit`` actuaban como valores terminales y bloqueaban la herencia de sonidos válidos.
- **Solución**: se añadieron efectos genéricos a las raíces compartidas y sonidos explícitos para castillos, torres, torres de cañón, unidades de castillo, unidades DLC y elefantes. Se agregaron veinte efectos cortos y los sonidos de caída. Las 381 unidades y edificios armados de AoE2 resuelven ahora sonidos de disparo, impacto y muerte.
- **Ámbito**: ``mods/aoe2/ui/style.txt``, ``mods/aoe2/ui/sounds/``, ``soundrts/tests/test_aoe2_combat_sfx.py``.

**Corregido: los nombres de acceso numéricos ya no se sustituyen por texto TTS**

- **Problema**: un nombre de acceso igual al nombre de un archivo de sonido o a una entrada numérica de ``tts.txt`` (por ejemplo ``4228``) se sustituía en el servidor por el texto correspondiente.
- **Solución**: los nombres de acceso ya no pasan por la resolución numérica de sonidos/TTS; se conserva el texto introducido.
- **Ámbito**: gestión del nombre de acceso y pruebas de regresión asociadas.

**Corregido: los objetivos de Barbarossa ya no se completan al inicio**

- **Problema**: el capítulo 1 usaba ``(has npc_barbarossa)`` para proteger la corona; el héroe empieza en el ejército del jugador, así que el objetivo se completaba inmediatamente. El capítulo 6 tenía el mismo problema con ``(has npc_emperor_body)``.
- **Solución**: se eliminaron ambas condiciones inválidas; los objetivos avanzan ahora mediante los disparadores correctos de victoria y derrota, con pruebas de regresión.
- **Ámbito**: ``mods/aoe2/single/Barbarossa/1.txt``, ``mods/aoe2/single/Barbarossa/6.txt``, ``soundrts/tests/test_barbarossa_campaign.py``.

**Cambio: se incluyen también datos, campañas, traducciones y correcciones del motor de AoE2**

- **Cambio**: esta compilación incluye el trabajo acumulado de civilizaciones, tecnologías, campañas, localización y nombres de mapa de AoE2, junto con las correcciones relacionadas del motor, la interfaz y las pruebas.
- **Validación**: la suite completa de pruebas pasa; solo se omiten las pruebas de localización en inglés previstas.

1.5.3.0
-------

**Corregido: los IDs de texto TTS ya no colisionan con los sonidos numéricos 6000-6010**

- **Problema**: ``res/ui/actor/6000.ogg`` a ``6010.ogg`` son grabaciones de los números del 0 al 10, pero los textos de resultado clasificado también usaban los IDs 6000-6002. La colisión hacía que el cargador omitiera esos OGG e imprimiera ``didn't load 6000.ogg (text exists)`` aunque los archivos estuvieran presentes.
- **Solución**: los tres textos de resultado se movieron a los IDs libres 6025-6027 en el ``tts.txt`` de todos los idiomas, y se actualizaron ``WIN_NOT_COUNTED`` / ``RANKED_LOSS_RECORDED`` / ``RANKED_DRAW_RECORDED``. La regla de carga de sonido no se cambió.
- **Ámbito**: ``soundrts/msgparts.py``, ``res/ui*/tts.txt``, ``soundrts/tests/test_tts_sound_id_conflict.py``.

**Corregido: el eco de teclas del lector de pantalla ya no interrumpe la partida cuando el TTS es el locutor**

- **Problema**: con un lector de pantalla activo y el locutor interno configurado como TTS, cada letra/número pulsado como atajo de juego (movimiento, atajos, menús) era leído por el lector e interrumpía la partida.
- **Solución**: al pulsar una letra o un número (A-Z, 0-9, teclado numérico) en la ventana del juego, se silencia brevemente la frase actual del lector. Las combinaciones Ctrl/Alt y las casillas de texto no se tocan, así que los comandos del lector y la escritura en chat/nombres siguen funcionando. Cuando el locutor es el lector de pantalla, su voz nunca se cancela.
- **Ámbito**: ``soundrts/lib/tts.py``, ``soundrts/lib/voice.py``, ``soundrts/clientgame/game_input_handler.py``, ``soundrts/clientmenu.py``, ``soundrts/clientmain.py``, ``soundrts/tests/test_sr_owns_primary.py``.

**Modificado: la salida de depuración está disponible de nuevo**

- **Modificación**: los registros de depuración suprimidos en la versión anterior vuelven: los mensajes ``didn't load NNNN.ogg (text exists)`` de la caché de sonido, el nivel de depuración en consola (no solo avisos) y las trazas ``DEBUG: ...`` de los detalles de unidad. Vuelven a servir para diagnosticar problemas de sonido, TTS y atributos.
- **Ámbito**: ``soundrts/lib/sound_cache.py``, ``soundrts/clientmain.py``, ``soundrts/attributes/unit_detail.py``.

1.5.2.9
-------

**Añadido: jugadores en línea, chat privado, amigos y un resultado oficial de clasificación**

- **Añadido**: el vestíbulo tiene ahora una **lista de jugadores en línea** (una entrada «jugadores»): quién está conectado, su estado (en el vestíbulo, en una sala, jugando, inactivo, invisible), su relación contigo (amigo / bloqueado), y una pantalla de **detalles del jugador** con su perfil y su historial.
- **Añadido**: **chat privado** (``whisper``) con cualquier jugador en línea, y el servidor guarda una lista de **amigos** y otra de jugadores **bloqueados** (``friend`` / ``block``). Añadir un amigo es inmediato -- sin solicitud que aceptar -- porque en un servidor sin cuentas una solicitud mutua no demuestra nada; el otro jugador conserva la última palabra mediante la lista de bloqueados. Un jugador bloqueado no puede susurrarte.
- **Añadido**: un modo **invisible** (``invisible``) -- no apareces en las listas de los demás.
- **Añadido**: el servidor decide ahora el **resultado oficial de una partida multijugador**. No simula nada: cada cliente envía su propio ``match_result`` (victoria / derrota / empate) al terminar, el servidor compara los informes y, cuando coinciden, anota una victoria al ganador y una derrota al perdedor en el historial de los jugadores, y luego envía a ambos el resultado oficial. Cuando los informes **no coinciden** (dos jugadores se atribuyen la victoria), nadie recibe una victoria. El resultado también se muestra como título de rango de clasificación.
- **Alcance**: ``soundrts/serverroom.py``, ``soundrts/servermain.py``, ``soundrts/serverclient.py``, ``soundrts/clientservermenu.py``, ``soundrts/player_records.py``, ``soundrts/player_social.py``, ``soundrts/player_text.py``, ``soundrts/tests/test_online_players.py``, ``soundrts/tests/test_official_match_result.py``.

**Añadido: el panel de chat (F7)**

- **Añadido**: **F7** abre un panel de chat sobre la partida: una caja de entrada y la lista de mensajes con la que comparte pantalla (Tab cambia entre las dos, Esc cierra). Los mensajes públicos y privados se marcan como tales, y se pueden consultar los mensajes anteriores.
- **Corregido**: en partida, la lista de mensajes de F7 podía quedarse **vacía** aunque el chat se locutara, porque el chat de los demás jugadores llega como mensaje importante y solo los avisos normales se guardaban en la lista. Ahora se guardan ambos caminos (los avisos de alianza siguen fuera de ella), y Tab sigue recorriendo la lista.
- **Corregido**: Tab podía dejar de funcionar en el panel de chat de la partida tras añadir el canal de alianza (una constante de tecla sin definir en la ventana nativa). Tab recorre la lista de mensajes y Ctrl+Tab cambia de canal.
- **Añadido**: un **canal de alianza** en partida. **Ctrl+Tab** alterna el panel entre el chat público y el chat de alianza, y **Mayús+F7** lo abre directamente en el canal de alianza: un mensaje enviado ahí solo llega a los jugadores de tu alianza, nunca a los demás. Sin ningún aliado humano, el canal vuelve al chat público (y lo avisa). Las líneas de alianza se locutan con la marca «(alianza)» y se guardan aparte, para poder verlas de nuevo en la ventana.
- **Alcance**: ``soundrts/msgparts.py`` (``CHAT_*``), ``soundrts/serverroom.py``, ``soundrts/serverclient.py``, ``soundrts/worldplayerbase/commands.py``, ``soundrts/clientgame/game_audio.py``, ``soundrts/clientmenu.py``, ``soundrts/native_input.py``, ``soundrts/tests/test_chat_panel.py``, ``soundrts/tests/test_team_chat_channel.py``, ``soundrts/tests/test_say_team_allowed_states.py``.

**Corregido: los menús se abrían uno encima de otro en el vestíbulo**

- **Problema**: salir del menú de amigos acababa en la lista de jugadores en línea en vez del vestíbulo («un lugar vacío donde ninguna tecla hace nada»), y el menú de jugadores abría otro menú de jugadores desde dentro de su propio bucle, así que Esc nunca volvía al vestíbulo.
- **Solución**: el menú de amigos vuelve al vestíbulo, y el menú de jugadores se refresca en el sitio.
- **Problema**: se perdían líneas leídas entre menús: tras una partida se perdía la línea de invitaciones refrescada (una invitación a una sala que ya no existía) y la respuesta de jugadores (el menú de jugadores se abría vacío).
- **Solución**: las líneas leídas mientras se espera el resultado oficial se conservan en vez de descartarse.
- **Alcance**: ``soundrts/clientservermenu.py``, ``soundrts/tests/test_friends_menu.py``, ``soundrts/tests/test_server_menu_line_polling.py``.

**Corregido: las salas multijugador terminadas seguían en la lista de partidas del servidor**

- **Solución**: una partida terminada sale de ``games`` / ``list_games`` del servidor.
- **Alcance**: ``soundrts/serverroom.py``, ``soundrts/tests/test_server_game_cleanup.py``.

**Corregido: el panel de chat (F7)**

- **Problema**: en una partida, abrir el panel de chat pausaba el juego: el panel de pygame ejecutaba su propio bucle y bloqueaba el bucle del juego, así que nada avanzaba hasta cerrarlo.
- **Solución**: en una partida el panel de pygame ahora avanza paso a paso: el bucle del juego le pasa las teclas mientras el juego sigue funcionando (temporizadores, unidades, actualizaciones del servidor). En los menús y el vestíbulo el panel conserva su comportamiento bloqueante.
- **Problema**: en el vestíbulo, un mensaje enviado desde el panel de pygame solo se hablaba al cerrarlo (el eco del servidor lo leía el bucle del menú, que el panel bloqueaba).
- **Solución**: el panel lee las líneas de chat mientras está abierto, así que el eco y los mensajes de los demás jugadores se hablan de inmediato.
- **Cambio**: enviar un mensaje ya no anuncia "enviado": el eco del mensaje es suficiente.
- **Alcance**: ``soundrts/clientmenu.py``, ``soundrts/clientgame/game_input_handler.py``, ``soundrts/clientgame/game_audio.py``, ``soundrts/clientgame/game_interface_base.py``, ``soundrts/tests/test_chat_panel.py``.

1.5.2.8
-------

**Añadido: el ajuste de locutor (lector de pantalla, TTS o automático)**

- **Añadido**: los ajustes de la biblioteca de voz tienen ahora una opción de **locutor**: elegir **lector de pantalla**, **TTS** o **automático** (el que esté disponible). Se guarda en ``SoundRTS.ini`` como ``speaker``.
- **Alcance**: ``soundrts/clientmain.py``, ``soundrts/msgparts.py`` (``VOICE_SPEAKER*``).

**Corregido: el TTS no leía el historial (F5) y se saltaba el objetivo inicial**

- **Problema**: en modo TTS, F5 no repetía el mensaje anterior.
- **Causa 1**: cuando aún no se había dicho nada (partida nueva, ``current`` al final de la lista), ``previous()`` retrocedía desde la primera entrada en vez de empezar por la última.
- **Causa 2**: los trozos de la línea interrumpida que seguían en cola se confundían con el final de la línea repetida, así que la reproducción la sobrepasaba y F5 nunca podía retroceder.
- **Solución**: ``previous()`` ahora empieza por el último mensaje cuando aún no se ha dicho nada, y la cola se vacía al repetir una línea.
- **Problema**: al pulsar Iniciar se saltaba el objetivo inicial y se pasaba directamente a la partida, y los mensajes en cola tras repetir con F5 no se reproducían solos.
- **Causa 3**: la parada del TTS se ejecutaba un momento tarde en el hilo de voz y borraba el estado «aún hablando» de una línea **más reciente**, así que el objetivo se daba por terminado de inmediato.
- **Causa 4**: la tecla Enter que confirmaba el elemento de menú se quedaba en la cola de eventos y el objetivo desplazable la leía como «saltar».
- **Solución**: la parada lleva ahora un contador de generación y solo borra el estado de la línea que detuvo; los eventos Enter/Esc sobrantes se descartan al empezar el objetivo; y los mensajes en cola siguen con normalidad tras repetir.
- **Alcance**: ``soundrts/lib/voice.py``, ``soundrts/lib/voicechannel.py``, ``soundrts/lib/game_tts.py``.

1.5.2.7
-------

**Corregido: quedaba un jugador «fantasma» en el servidor tras un corte de red**

- **Problema**: al esperar jugadores en el vestíbulo de un servidor ajeno, si la red se cae (se desenchufa el cable, se pierde el Wi-Fi), el cliente tarda un rato en avisar de «conexión interrumpida». Al recuperar la red y volver a entrar al mismo servidor, se descubre que **el jugador original sigue ahí, sin haber sido expulsado** -- así que tu nombre queda ocupado y al reconectar te renombran a «jugador2».
- **Causa 1 (el cliente nunca cerraba el socket)**: ``connect_and_play()`` cerraba la conexión sólo en el camino feliz, así que una conexión terminada con «conexión interrumpida» se quedaba abierta hasta que el recolector de basura pasaba. Un socket abierto mantiene al servidor listando a ese jugador como conectado.
- **Causa 2 (el servidor no tenía forma de enterarse)**: un cliente que espera en el vestíbulo no envía ningún dato de juego. Si su red muere, la conexión TCP no necesariamente se cierra -- no llega FIN ni RST, y la conexión queda *semiabierta*. El servidor no ve nada y conserva al jugador en sus listas para siempre.
- **Causa 3 (la limpieza nunca se ejecutaba)**: el servidor sólo limpiaba sus listas cuando pasaba algo. Un servidor cuyo vestíbulo está lleno de jugadores inactivos ve muy poca actividad, así que la limpieza no llegaba a correr.
- **Solución**: se añadió un **latido** (heartbeat). El cliente envía un ``ping`` cada 20 segundos y el servidor responde con un ``pong``.
    - **Lado del servidor**: el servidor anota cuándo oyó por última vez a cada cliente. Un cliente que lleva más de 60 segundos en silencio se desconecta -- sus paquetes ya no llegan al servidor. El servidor ahora también barre **con un temporizador**, en vez de esperar a que pase algo.
    - **Lado del cliente**: escribir en un socket muerto *tiene éxito* (los datos van al búfer de envío del sistema y se pierden por el camino), así que el cliente no puede saber que el servidor se fue escribiendo; sólo puede saberlo **esperando una respuesta**. Cuando el servidor deja de responder el latido, el cliente avisa de «conexión interrumpida» en vez de dejar al jugador en un menú congelado.
    - **El latido también mantiene a raya a las pasarelas NAT**: sus paquetes de sondeo también son tráfico, así que la conexión ociosa no se descarta tan fácilmente -- y esa conexión ociosa descartada es la causa más común de la conexión semiabierta descrita arriba.
- **Los jugadores que esperan nunca son expulsados**: esto **no** es un «15 minutos inactivo y te echan».
    - El cliente **sigue** enviando latidos, así que esperar una hora en el vestíbulo no tiene ningún problema.
    - Sólo se juzga a un cliente que **realmente ha enviado un latido**. Una versión antigua (1.5.2.6) o un cliente de terceros nunca envía ``ping``, y para ellos «silencio» es el estado normal -- así que **nunca son juzgados ni expulsados**. Sigue siendo totalmente compatible con los demás jugadores del vestíbulo.
    - El límite es generoso (varios intervalos de latido), así que un cliente que sólo está ocupado un momento (un mapa enorme, un disco lento, un tirón) nunca se cae.
- **Nuevo**: ``ping`` se acepta en **todos** los estados -- el vestíbulo, la preparación, la espera del comienzo de la partida, jugando, observando, e incluso antes de iniciar sesión. Así un cliente atascado en la pantalla de inicio de sesión también puede demostrar que está vivo.
- **Ámbito**: ``soundrts/liveness.py`` (nuevo), ``soundrts/serverclient.py``, ``soundrts/serverroom.py``, ``soundrts/servermain.py``, ``soundrts/clientserver.py``, ``soundrts/clientservermenu.py``, ``soundrts/worldclient.py``, ``soundrts/tests/test_lobby_ghost_disconnect.py`` (nuevo), ``soundrts/tests/test_client_ghost_disconnect.py`` (nuevo).

**Verificación**

- ``soundrts/tests/test_lobby_ghost_disconnect.py`` -- pruebas nuevas: el latido mantiene vivo a un cliente; un cliente antiguo que nunca hace ping nunca es expulsado; el servidor desconecta a un cliente que no responde sobre sockets reales; el nombre vuelve a quedar libre tras retirar al fantasma (la reconexión no se renombra a ``tester2``); y, con un **proxy que se puede congelar y que corta la red de verdad** (la conexión sigue ESTABLISHED, sin FIN ni RST -- exactamente lo que es un fantasma), el servidor olvida al cliente y el nombre queda libre.
- ``soundrts/tests/test_client_ghost_disconnect.py`` -- pruebas nuevas: el socket se cierra en la salida normal, en la salida abortada y en la salida por error inesperado; cuándo se envía el latido; que el cliente informa de la conexión rota cuando el servidor deja de responder; y que un servidor que **nunca** responde el latido nunca se da por muerto (los servidores antiguos siguen funcionando).

1.5.2.6
-------

**Corregido: construir un edificio costaba el doble, y el segundo cobro usaba el precio sin descuento**

- **Problema**: con 10 de oro en la Edad Feudal, ordenar un ayuntamiento anunciaba "10 de oro" y dejaba al jugador con **-2 de oro**. El coste en las reglas del ayuntamiento es ``cost 12 16``, y la Edad Feudal da un descuento de 2 de oro (``phase bonus ... cost -2 0 ...``), así que el precio que se *mostraba* (10) no era el precio que se *cobraba* (12).
- **Causa 1 (los recursos se cobraron dos veces)**: la orden de construcción reservaba el coste **con descuento** (10) por adelantado, y lo devolvía cuando el obrero llegaba al terreno. La ``BuildingSite`` cobraba entonces el **coste crudo de las reglas** (12) otra vez. El edificio se facturaba dos veces, y la segunda factura iba al precio sin descuento -- por eso el jugador acababa con 12 gastados de 10.
- **Causa 2 (la devolución usaba el precio actual, no el que se había pagado)**: la devolución de la reserva recalculaba el coste de la orden en vez de recordar lo que realmente se había cobrado. Si el coste cambiaba entre la reserva y la devolución (un ascenso de edad, una tecnología, una bonificación de civilización), la diferencia creaba o destruía recursos en silencio.
- **Corrección**: la orden de construcción ahora pasa al terreno de construcción la cantidad que realmente cobró (``paid_cost``), y el terreno cobra exactamente esa cantidad -- el precio que se le mostró al jugador. La reserva guarda esa cantidad como instantánea (``reserved_cost``) y la devolución devuelve exactamente esa instantánea.
- **Corrección**: cancelar un edificio en construcción (``cancel_building``) también devuelve ahora exactamente la cantidad cobrada, en vez del coste crudo de las reglas.
- **Alcance**: ``soundrts/worldunit/worldcreature.py``, ``soundrts/worldorders/production.py``, ``soundrts/worldorders/base.py``, ``soundrts/worldorders/immediate.py``, ``soundrts/worldplayerbase/resources.py``, ``soundrts/tests/test_build_cost_not_double_charged.py``.

**Verificación**

- ``soundrts/tests/test_build_cost_not_double_charged.py`` -- pruebas nuevas: reservar y luego liberar un proyecto devuelve exactamente lo que se tomó, un cambio de coste entre la reserva y la devolución no filtra recursos, y un escenario feudal completo -- 10 de oro dentro, ayuntamiento ordenado, 0 de oro al final -- nunca lleva al jugador al oro negativo.
- El mismo escenario reproducido con el comportamiento antiguo reproduce exactamente los **-2 de oro** del reporte; con la corrección el jugador termina en **0 de oro**.

1.5.2.5
-------

**Añadido: tiempo de existencia para cadáveres de caza y objetos en el suelo**

- **Añadido**: el cadáver cosechable que queda en el suelo cuando muere un animal (ciervo / oveja / jabalí) ahora **desaparece pasado un tiempo**. La nueva palabra clave es ``deposit_decay`` (se escribe en una ``class deposit``, en **segundos**; ``0`` significa "nunca desaparece"). En el mod de AoE2, tanto ``food_carcass`` como ``food_livestock`` tienen ``deposit_decay 120`` (dos minutos); los depósitos normales del mapa (minas de oro, bosques) no se ven afectados.
- **Añadido**: los objetos tirados en el suelo ahora **desaparecen pasado un tiempo** también. La nueva palabra clave es ``item_decay`` (se escribe en una ``class item``, en **segundos**; ``0`` significa "nunca desaparece"). La cuenta atrás **sólo corre mientras el objeto está en el suelo** — recogerlo la detiene, y volver a tirarlo la reinicia.
- **Corregido**: los objetos del suelo **nunca se actualizaban** — la clase ``Item`` no tenía métodos ``update`` / ``slow_update``, así que ``world.register_entity`` no lo añadía a ``active_objects`` y el bucle del mundo nunca lo llamaba. Esa era la causa real de que "las cosas del suelo nunca desaparecieran". Ahora ambos métodos existen, así que los objetos se registran como objetos activos y la cuenta atrás sí corre.
- **Nota**: el ``relic`` del mod de AoE2 **no** lleva ``item_decay`` a propósito — las campañas tratan las reliquias como objetivos obligatorios (p. ej. el capítulo 12 de *The Legend of Raynor* espera que el jugador entregue un ``gold_coin`` al comerciante, y el capítulo 22 espera que aún quede un ``gold_coin`` en el suelo); si un objeto así expira, la campaña no se puede completar. ``treasure_chest`` / ``gold_pile`` / ``gold_coin`` en ``res/rules.txt`` se quedan en ``0`` igualmente. Escribe ``item_decay <segundos>`` en tu propio mod si quieres una duración limitada.
- **Alcance**: ``soundrts/worldresource.py``, ``soundrts/worlditem.py``, ``soundrts/worldunit/world_order.py``, ``soundrts/worldunit/world_status_update.py``, ``soundrts/definitions.py``, ``mods/aoe2/rules.txt``, ``res/rules.txt``, ``soundrts/tests/test_ground_item_decay.py``.

**Corregido: una oveja reclamada se anunciaba como soldado perdido, y una oveja muerta como enemigo neutralizado**

- **Problema**: una oveja que el jugador había reclamado (tomado el control de) era una **unidad militar** a efectos de las estadísticas y de la voz. Cuando una caballería de exploradora enemiga la mataba, el juego anunciaba "oveja neutralizada en 2 , 1" y "oveja perdida en 2 , 1", y las estadísticas finales mostraban "4 unidades producidas, 1 perdida, 0 neutralizadas" -- una pérdida fantasma que además hundía la puntuación de supervivencia. Matar una oveja, por otro lado, contaba como "neutralizar a un enemigo", inflando la puntuación de combate.
- **Causa**: la oveja generada por el jugador neutral de fauna lleva una marca ``_stats_counted_produced`` obsoleta de aquel momento, y la transferencia de propiedad no la borraba. El ganado también pasaba por los mismos contadores ``lost`` / ``killed`` que los soldados.
- **Mejora (estadísticas)**: el ganado (animales que se pueden pastorear / reclamar) queda ahora excluido por completo de los contadores de unidades -- nunca cuenta como producido, perdido ni neutralizado, muera como muera. La transferencia de propiedad de una unidad borra la marca de producción obsoleta. Las estadísticas finales muestran ahora "4 unidades producidas, 0 perdidas, 0 neutralizadas" en el mismo escenario.
- **Mejora (anuncios)**: la muerte de un animal tiene su propio anuncio: el juego dice "1 oveja sacrificada en 2 , 1" en lugar de la formulación militar "neutralizada" / "perdida". El número se pronuncia como de costumbre (varias muertas a la vez se agrupan en "2 ovejas sacrificadas" / "20 ovejas sacrificadas"), igual que "N enemigos neutralizados" -- las ovejas / ciervos / jabalíes de AoE2 llevan ``no_number 1`` en las reglas (sin índice cuando sólo hay uno de ese tipo), lo cual se aplica a los anuncios habituales de manada pero no al anuncio de muerte. **Una unidad propia (tuya o de un aliado) que mata una oveja tuya ya no se anuncia** -- no hace falta informarte de tu propia mano; matar una oveja neutral (sin reclamar todavía) sí se sigue anunciando, porque eso es cazar. Las unidades militares conservan sus anuncios anteriores.
- **Ámbito**: ``soundrts/worldplayerbase/base.py``, ``soundrts/worldunit/world_attributes.py``, ``soundrts/worldunit/worldbase.py``, ``soundrts/worldunit/worldcreature.py``, ``soundrts/clientgameentity/events.py``, ``soundrts/clientgame/game_interface_base.py``, ``soundrts/clientgame/game_unit_control.py``, ``soundrts/msgparts.py``, ``res/ui*/tts.txt`` (13 idiomas), ``soundrts/tests/test_livestock_kill_stats.py``, ``soundrts/tests/test_livestock_death_announcement.py``.

**Verificación**

- ``soundrts/tests/test_ground_item_decay.py`` -- nuevas pruebas: las dos palabras clave nuevas se interpretan como segundos, un cadáver de caza caduca a tiempo, un depósito o un objeto sin límite configurado nunca caduca, un objeto empieza a contar al soltarlo y se detiene al recogerlo.
- ``soundrts/tests/test_livestock_kill_stats.py`` y ``soundrts/tests/test_livestock_death_announcement.py`` -- la muerte del ganado no cuenta como pérdida ni como enemigo neutralizado, el anuncio de muerte de un animal lleva la cantidad, y el fuego amigo contra tus propias ovejas no dice nada.

**Añadido: reaparición de enemigos (revivir monstruos al estilo RPG)**

- **Añadido**: las unidades y los edificios ahora pueden **volver a aparecer después de ser destruidos** — como las manadas infinitas de monstruos de un RPG. La nueva palabra clave de las reglas es ``respawn_time <segundos>`` (se escribe en una definición de ``class``; ``0`` significa "nunca reaparece"). Una unidad destruida reaparece **en la casilla donde cayó**, pasado ese número de segundos, como una unidad **completamente nueva**: vida completa, sin buffs sobrantes y sin conservar el nivel ni la XP.
- **Añadido**: la línea de mapa ``computer_only`` acepta la nueva sintaxis ``respawn <tipo> <segundos>``, así que el retraso de reaparición se puede ajustar **por tipo de unidad**. Por ejemplo ``computer_only 0 0 b3 20 footman 20 archer respawn footman 20 respawn archer 30`` significa que los infantes de esa ranura vuelven tras 20 segundos y los arqueros tras 30; ``respawn <tipo> 0`` significa que ese tipo nunca vuelve. El ajuste del mapa tiene prioridad sobre el ``respawn_time`` de las reglas.
- **Añadido**: un **ejército que reaparece nunca pierde** — aniquilarlo no hace que el juego declare derrotado a ese ordenador, porque sus unidades están a punto de volver. La comprobación también cubre la antigua reanimación de héroes (``is_revivable`` + ``revival_time``): una unidad **a la espera de ser reanimada también mantiene vivo a su bando**. Antes esto era un fallo: un ordenador cuya única unidad podía ser reanimada se declaraba derrotado en cuanto esa unidad moría, aunque iba a volver enseguida.
- **Mejora**: si la casilla está llena cuando vence el temporizador (hay un jugador ahí), la reaparición se **aplaza** al siguiente tick en vez de apilar unidades.
- **Ejemplo**: la guarnición de b3 del mapa "zombie planet" (``res/multi/z5.txt``) ahora reaparece — infantes y arqueros tras 20 segundos, caballeros tras 25, catapultas tras 40, dragones tras 45, magos y sacerdotes tras 30. La fauna neutra de la misma casilla (ciervo / oveja / jabalí) no reaparece.
- **Ámbito**: ``soundrts/world_respawn.py``, ``soundrts/worldunit/worldcreature.py``, ``soundrts/worldunit/world_attributes.py``, ``soundrts/worldplayerbase/base.py``, ``soundrts/worldplayerbase/triggers.py``, ``soundrts/world/world_map.py``, ``soundrts/world/world_core.py``, ``soundrts/world/world_objects.py``, ``soundrts/world/world_game.py``, ``soundrts/definitions.py``, ``res/multi/z5.txt``.

**Verificación**

- ``soundrts/tests/test_respawn.py`` y ``soundrts/tests/test_respawn_end_to_end.py`` -- pruebas nuevas: ``respawn_time`` se interpreta como segundos, la sintaxis ``respawn`` del mapa se extrae de la lista de unidades y anula el valor de las reglas, una unidad muerta entra en la cola de reaparición, al vencer el temporizador aparece una unidad nueva con vida completa en la casilla vieja, la cola sobrevive a un guardado / carga y sigue reapareciendo, ni un ejército que reaparece ni un héroe a la espera de reanimación hacen que el enemigo pierda, y un jugador normal sin unidades sigue perdiendo.

- ``soundrts/tests/test_respawn_group.py`` y ``soundrts/tests/test_z5_group_respawn.py`` -- las pruebas de reaparición de facción: ``respawn_group`` se extrae de la lista de unidades, es mutuamente excluyente con el ``respawn`` por tipo (con un aviso), la guarnición vuelve entera después de ser aniquilada, no cuenta como derrotada mientras espera, y la guarnición que vuelve puede ser aniquilada otra vez.
**Añadido: reaparecer  una facción entera (la guarnición vuelve como un todo)**

- **Añadido**: además del reaparecimiento por unidad, ahora una **facción entera** puede volver después de ser derrotada — como un punto de aparición de jefe en un RPG. La línea de mapa ``computer_only`` acepta la nueva sintaxis ``respawn_group <segundos>``: ``computer_only 0 0 b3 20 footman 20 archer respawn_group 60`` significa que el reloj empieza en el instante en que **se destruyen todas las unidades** de esa facción, y 60 segundos después su **guarnición original** vuelve a su sitio: los mismos tipos de unidad, las mismas cantidades, en las mismas casillas (los edificios incluidos).
- **Añadido**: todo lo que vuelve es **completamente nuevo**: vida completa, sin buffs sobrantes y sin conservar el nivel ni la XP. Mientras la facción espera, **no** cuenta como derrotada — va a volver. La guarnición que vuelve puede ser aniquilada otra vez, lo que encola otro reaparecimiento; se repite.
- **Nota**: ``respawn_group`` y el ``respawn <tipo> <segundos>`` por tipo son **mutuamente excluyentes**. Si una ranura tiene los dos, gana ``respawn_group`` y se descartan los ajustes por tipo (el cargador del mapa avisa). La razón es simple: el reaparecimiento por unidad implica que la facción nunca llega a estar realmente derrotada. En una ranura que use ``respawn_group``, el ``respawn_time`` de las reglas tampoco se aplica.
- **Ejemplo**: la guarnición de b3 del mapa «zombie planet» (``res/multi/z5.txt``) usa ahora ``respawn_group 60`` — los 140 enemigos (20 infantes, 20 arqueros, 20 caballeros, 20 catapultas, 20 dragones, 20 magos, 20 sacerdotes) vuelven a b3 sesenta segundos después de ser aniquilados. La fauna neutral de la misma casilla (ciervos / ovejas / jabalíes) no reaparece.

**Mejorado: la IA ya no ejecuta una búsqueda de ruta completa solo para preguntar si una unidad puede caminar hasta allí**

- **Problema**: la IA solo hacía una pregunta de sí o no — «¿puede esta unidad caminar hasta esa casilla?» — pero pagaba el coste completo del A* de búsqueda de rutas. Esa búsqueda inserta la casilla de origen y la casilla de destino en el grafo compartido del mundo, lo explora y después reconstruye la ruta entera a través de la cadena ``came_from``. Tanto la cirugía del grafo como la reconstrucción son trabajo desperdiciado para una pregunta cuya respuesta es un único booleano.
- **Mejora**: una búsqueda de alcanzabilidad dedicada (``Square.can_reach``) responde ahora la pregunta sobre el grafo de salidas sin tocar el grafo compartido y sin reconstruir nada, y se detiene en cuanto alcanza el destino. Las respuestas también se memorizan en cubos de 1500 ms — la misma ventana que ya usa la caché de rutas, así que un cubo abarca dos ticks.
- **Mejora**: la IA también dejó de copiar todo su conjunto de percepción y memoria en cada barrido. Recorrer los dos conjuntos directamente visita las mismas entidades sin materializar una copia de varios miles de objetos cada vez.
- **Alcance**: ``soundrts/worldroom.py``, ``soundrts/worldplayercomputer.py``, ``soundrts/tests/test_square_can_reach.py``.

**Verificación**

- ``soundrts/tests/test_square_can_reach.py`` — nuevas pruebas: la búsqueda de alcanzabilidad coincide con la búsqueda de ruta completa en casillas enlazadas directamente, casillas desconectadas, cadenas de varios saltos, pasillos bloqueados y salidas bloqueadas por bosques, el objetivo igual a uno mismo y el destino ``None``, y la memorización de 1500 ms responde una consulta repetida sin volver a buscar.
- Prueba diferencial contra ``shortest_path_to(places=True)`` — 230.162 llamadas en vivo durante una partida de 10 minutos, 0 discrepancias; y 142.191 pares de casillas entre todos los jugadores, 0 discrepancias.
- Ambas implementaciones reproducidas sobre el *mismo* mundo congelado y las *mismas* consultas (para que la comparación no se vea afectada por la no determinismo inherente del motor): la búsqueda de alcanzabilidad cuesta entre un 1,6 y un 7,4 por ciento menos por consulta, con una media de alrededor del 4 por ciento.
- La prueba completa de 40 minutos en cw1 (15 ordenadores principiantes) pasó de 2319,9 s a 2273,6 s de reloj real, mientras que la propia función de búsqueda de rutas bajó de 338,4 s de tiempo acumulado en 358.578 llamadas a 243,3 s en 200.176 llamadas — y la partida optimizada terminó con 1474 unidades en lugar de 1197, así que hizo más trabajo en menos tiempo.

1.5.2.4
-------

**Añadido: una capa de escudo (escudos de plasma de los Protoss / escudos de SC2)**

- **Añadido**: una unidad puede llevar ahora un **depósito de escudos** delante de sus puntos de vida. El daño se resta primero del escudo; sólo el excedente llega a la vida. Las nuevas palabras clave son ``shield_max`` (tamaño del depósito), ``shield_start`` (el escudo con el que aparece), ``shield_regen`` (puntos restaurados por tick), ``shield_regen_cd`` (espera entre dos ticks), ``shield_regen_ready`` (preparación antes del primer tick) y ``shield_pierce`` (daño que ignora por completo el depósito de escudos del **defensor**, como una tormenta psiónica).
- **Añadido**: el escudo se regenera **fuera de combate**. Recibir daño reinicia el temporizador, así que la unidad sólo recupera el escudo tras ``shield_regen_ready`` + ``shield_regen_cd`` segundos sin recibir golpes: exactamente el comportamiento del escudo de plasma de StarCraft.
- **Añadido**: una mejora puede aumentar el depósito con la fila existente ``effect bonus shield_max N``. El bonus escala también el escudo **actual**, de modo que una unidad que ya tenía escudo no se queda con un depósito más pequeño tras la investigación.
- **Ámbito**: ``soundrts/combat/damage_effects.py``, ``soundrts/worldunit/world_status_update.py``, ``soundrts/worldunit/worldcreature.py``, ``soundrts/worldupgrade/attribute_effects.py``, ``soundrts/definitions.py``.

**Añadido: aparición por salto y canal de nydus (invocación instantánea)**

- **Añadido**: un edificio puede ahora teletransportar unidades a una casilla remota. La **puerta de salto** protoss y el **canal de nydus** zerg son la misma primitiva del motor, y ninguno de los dos está codificado en el código: el edificio declara qué puede invocar.
- **Añadido**: las nuevas palabras clave son ``warp_in_types`` (los tipos de unidad que puede invocar), ``warp_in_charge`` (cuántas unidades antes de recargar), ``warp_in_recharge`` (el tiempo de recarga en segundos), ``warp_in_needs_field`` (el campo de construcción que debe tener la casilla destino — ``psi`` para la puerta de salto, ``creep`` para el nydus), ``warp_in_field_radius_m`` (el radio del campo que proyecta el edificio), ``warp_in_effect`` (una clase de efecto desplegada en el destino) y ``warp_in_skill`` (la palabra clave de la orden, ``warp_in`` o ``nydus_in``).
- **Añadido**: un edificio que declara ``warp_in_types`` recibe automáticamente la orden correspondiente en su menú de comandos — clic derecho en el edificio, elegir el tipo de unidad y luego la casilla de destino. El destino debe llevar el campo de construcción requerido y estar dentro de ``warp_in_field_radius_m``.
- **Ámbito**: ``soundrts/world_warp_in.py``, ``soundrts/worldorders/warp_in.py``, ``soundrts/definitions.py``.

**Añadido: edificios en llamas (los edificios con poca vida arden)**

- **Añadido**: un edificio cuya vida baja de un umbral se prende fuego y sigue perdiendo vida hasta explotar: el comportamiento de «edificio en llamas» de StarCraft 1 y 2. Las nuevas palabras clave son ``burn_hp_threshold_pct`` (el porcentaje de la vida máxima por debajo del cual empieza el fuego; 33 por defecto), ``burn_damage`` (la vida perdida por tick) y ``burn_interval`` (los segundos entre dos ticks).
- **Ámbito**: ``soundrts/world_building_burn.py``, ``soundrts/worldunit/world_status_update.py``, ``soundrts/definitions.py``.

**Mejorado: el mod de StarCraft ahora cubre StarCraft 1 y StarCraft 2**

- **Añadido**: el archivo de reglas del mod de StarCraft lleva ahora **escudos de plasma** en las unidades y edificios Protoss, y las mejoras ``protoss_plasma_shields`` 1 a 3 aumentan el depósito de escudos.
- **Añadido**: se completa la plantilla de SC2 — Orbital Command, MULE, Reaper, Banshee, Raven, Cyclone, Sentry, Stalker, Immortal, Void Ray, Baneling, Infestor, Ravager, Viper y Brood Lord.
- **Añadido**: los edificios de puerta de salto y de nydus, conectados al menú de comandos.
- **Cambiado**: las unidades de combate ya no se bloquean entre sí (``collision 0`` en las clases base ligera / blindada / pesada), que es el modelo de movimiento de StarCraft. Los edificios siguen bloqueando.
- **Cambiado**: los soldados y trabajadores zerg reciben regeneración natural fuera de combate (``hp_regen 0.5``, ``hp_regen_cd 5``, ``hp_regen_ready 8``) mediante una nueva clase base ``zerg_unit``.
- **Ámbito**: ``mods/starcraft/rules.txt``, ``res/ui/style.txt``, ``res/ui*/tts.txt``.

**Añadido: documentadas las nuevas palabras clave**

- La guía de modding ganó una sección **«Palabras clave para mods de StarCraft»** que cubre la capa de escudo, la aparición por salto / nydus, los edificios en llamas, la regeneración fuera de combate y la colisión entre unidades, con una tabla y un ejemplo de reglas para cada una. Se escribió en **los 5 idiomas de documentación** (inglés, chino, español, italiano y portugués de Brasil).
- **Añadido**: pruebas de regresión para cada primitiva nueva: ``test_starcraft_shields.py``, ``test_starcraft_warp_in.py`` y ``test_starcraft_building_burn.py``, más la auditoría de notas de versión ``test_changelog_1524.py``.
- **Ámbito**: ``doc_src/src/*/mod/modding.rst``.

**Corregido: con una formación, las unidades anunciaban «atacando» sin atacar, y algunas se quedaban paradas a medio camino**

- **Problema**: después de dar una formación al ejército, una orden de mover o atacar hacía que la interfaz anunciara «atacando XXX» una y otra vez mientras las unidades ni combatían ni avanzaban. A veces algunas unidades se quedaban paradas a medio camino y nunca alcanzaban a la fuerza principal: por ejemplo, en la partida guardada ``测试2``, de 28 unidades de combate marchando hacia a1, **exactamente 3 arqueros siempre se detenían en d2**. Sin formación esto nunca ocurría.
- **Causa 1 (la comprobación de la casilla de formación se salía de rango)**: una casilla de formación se convierte en un objetivo de sub-cuadrantalla de zoom (``ZoomTarget``). ``zoom_cell_contains()`` decidía «¿está este punto en la misma sub-cuadrantalla?» plegando las coordenadas en un índice de celda y recortándolo a la cuadrícula, **sin comprobar antes que el punto esté realmente dentro de la casilla objetivo**. Una unidad que seguía en d2 (a cuatro casillas de a1) se plegaba sobre la **celda del borde** de a1, ``contains()`` informaba «llegada», y la orden ``go`` se completaba: la unidad se detenía para siempre. Una formación en línea aprieta las casillas contra el borde de la casilla, así que todas las unidades que caían en la misma celda de esquina se veían afectadas a la vez.
- **Causa 2 (mantener la posición no cruzaba casillas)**: ``formation_stand_ground()`` sólo miraba si la unidad estaba en modo ``guard`` e ignoraba una orden **explícita de cruzar casilla** del jugador. Ordenar a una unidad cuerpo a cuerpo que atacara un castillo en la casilla contiguera quedaba vetado por la regla «nunca salir de esta casilla», así que la unidad se quedaba quieta mientras la interfaz anunciaba «atacando castillo».
- **Causa 3 (la casilla estaba más lejos del objetivo que el alcance del arma)**: las unidades de los extremos de una línea ancha pueden estar a más de diez metros del objetivo (un castillo), más lejos que su propio alcance de arma. Aguantar la casilla para siempre significaba no entrar nunca en alcance: otra vez «atacando» en pantalla y ningún daño en la realidad.
- **Causa 4 (la acción de contraataque hambraba a las demás órdenes)**: una unidad que mantiene la posición y recibe un golpe de un atacante lejano construía un ``AttackAction`` contra un atacante al que **nunca podía alcanzar**. Esa acción nunca termina, y ``update()`` se salta ``_execute_orders()`` mientras se ejecuta un ``AttackAction``, así que las órdenes propias de la unidad quedaban hambrientas para siempre.
- **Corrección**: ``zoom_cell_contains()`` y ``ZoomTarget.contains()`` exigen ahora que el punto consultado **esté dentro de los límites de esa casilla** y rechazan cualquier cosa exterior; ``formation_stand_ground()`` recibe un argumento ``target``, de modo que una orden explícita de cruzar casilla levanta el veto «nunca salir de la casilla»; la nueva ``_slot_can_reach_target()`` y la nueva ``_close_in_on_target()`` hacen que la unidad acorte la distancia cuando su casilla queda más allá de su alcance de arma en lugar de aguantar la casilla; la nueva ``_can_reach_attacker()`` impide que un atacante inalcanzable cree una acción sin salida (y limpia ``last_attacker``), de modo que volver a recibir un golpe la rearma.
- **Ámbito**: ``soundrts/worldroom.py``, ``soundrts/world_formation.py``, ``soundrts/worldunit/world_movement.py``, ``soundrts/worldunit/world_ai_decision.py``, ``soundrts/worldorders/movement.py``.

**Corregido: cargar una partida devolvía la cámara al punto de aparición**

- **Problema**: el jugador estaba mirando una casilla (digamos ``d1`` o ``10,5``) al guardar; al cargar esa partida la cámara saltaba de vuelta al punto de aparición (el centro urbano en a1).
- **Causa**: ``_Savable.__getstate__()`` elimina el ``interface`` entero del pickle (arrastra la superficie de pygame y el estado de los hilos, así que no se puede serializar), y **la casilla que se está mirando es ``interface.place``**: se iba con él. Al cargar, ``set_obs_pos()`` recurría a ``_initial_observer_place()``, que devuelve la casilla de la primera unidad controlable, es decir el punto de aparición.
- **Mejora**: el nuevo ``soundrts/clientgame/focus_persistence.py`` captura el foco como **datos puros** (el identificador de la casilla, más las coordenadas opcionales de sub-cuadrantalla del zoom) y lo guarda en el campo ``_saved_focus`` de la partida; al cargar se busca la casilla por identificador y se restaura ``interface.place``, recentrando la cámara libre sobre ella. Las partidas antiguas no tienen ese campo, así que la restauración se omite sin errores.
- **Ámbito**: ``soundrts/clientgame/focus_persistence.py``, ``soundrts/game.py``.

**Corregido: la casilla restaurada se anunciaba como «desconocida» al cargar una partida**

- **Problema**: con el foco restaurado, cargar una partida cuyo foco estaba en ``10,5`` hacía que el cliente anunciara primero «10 , 5 , desconocido».
- **Causa**: el anuncio ocurría antes de que llegara el primer dato de niebla de guerra del servidor (evento ``voila``), así que ``scouted_squares`` seguía vacío y la casilla se informaba como inexplorada.
- **Mejora**: ``GameInterface`` ganó un indicador ``_fog_synced``, que se activa al llegar el primer ``voila``; el foco restaurado ya no se anuncia de inmediato, sino que se encola en la ranura de anuncios pendientes que el bucle principal del cliente vacía cada fotograma, marcada con «esperar a la niebla». ``flush_pending_square_announce()`` sólo habla cuando ya hay datos de niebla; si para entonces el jugador ya se ha movido a otra casilla, el anuncio se descarta.
- **Ámbito**: ``soundrts/clientgame/game_interface_base.py``, ``soundrts/clientgame/game_navigation.py``, ``soundrts/clientgame/focus_persistence.py``.

**Corregido: el campamento neutral del capítulo 2 de AoE2 DE «Joan of Arc» atacaba al jugador**

- **Problema**: el puesto de Orleans h7 (milicia + torre de vigilancia) del capítulo 2 se dibujaba como **neutral** en la interfaz y, sin embargo, atacaba al jugador en cuanto lo veía; en cuanto el jugador le golpeaba, se convertía en «francés».
- **Causa 1 (las casillas del mapa iban desplazadas)**: el campamento de Blois estaba repartido en **tres** líneas ``computer_only`` mientras el mapa sólo declaraba nueve líneas ``trigger computerN``. ``trigger computerN`` se enlaza por **orden de archivo** con la línea ``computer_only`` número N, así que la línea sobrante desplazaba una posición todas las casillas posteriores: Orleans h7 recibía la **alianza enemiga** (conservando además la palabra clave ``neutral``, de ahí que se dibujara como neutral pero se comportara como enemigo), el puesto de Borgoña f3 recibía la alianza del propio jugador (por lo que nunca atacaba), el monasterio de Blois recibía la alianza enemiga, y el puesto avanzado inglés l6 no tenía ningún disparador y se quedaba en la alianza ``ai`` por defecto.
- **Causa 2 (los alias se resolvían por posición)**: incluso con un nombre en la casilla, el motor buscaba al jugador por **posición** en la lista ``world.players``. Un ordenador derrotado se elimina de esa lista, así que la lista se acorta y cada **alias posterior** pasa a apuntar silenciosamente a la **casilla equivocada**: el capítulo 2 tiene un disparador de derrota «no queda ningún enemigo», así que bastaba con arrasar el pequeño puesto de f3 para que ``orleans_h7`` se resolviera al inglés k5, y el ``transfer_units orleans_h7 player1`` del objetivo 2 entregaba al jugador **el castillo y el ejército ingleses**.
- **Causa 3 (facción y alianza son cosas distintas)**: ``note_combat_with`` borra la marca ``neutral`` en cuanto el campamento ha sido golpeado, así que el jugador veía «francés»: la *facción* francia y «alianza 1 / alianza 2» son independientes, y dos facciones francesas pueden ser perfectamente enemigas.
- **Mejora (motor)**: la línea ``computer_only`` acepta la nueva palabra clave ``name <alias>``, así que un mapa puede escribir ``trigger <alias> ...`` directamente y el alias sobrevive a insertar o quitar una línea ``computer_only``; el motor enlaza cada casilla con el Player que creó **por identidad de objeto** (``world.computer_slot_players`` / ``world.human_slot_players``), de modo que los alias ya no dependen de la posición en una lista que se acorta; la carga del mapa ganó dos **diagnósticos**: un aviso cuando un ``trigger computerN`` menciona una casilla propiedad de otra casilla, y un aviso cuando la alianza de una casilla contradice su propia condición de ``neutral`` (un campamento neutral en la alianza enemiga, un campamento hostil en la alianza del jugador).
- **Mejora (mapa)**: ``mods/aoe2/single/Joan of Arc/2.txt`` fusiona las dos líneas de Blois en una, restaurando las nueve casillas; ahora cada casilla lleva un alias y cada disparador se refiere a ella por su alias.
- **Ámbito**: ``soundrts/world/world_map.py``, ``soundrts/world/world_core.py``, ``soundrts/world/world_objects.py``, ``soundrts/worldplayerbase/triggers.py``, ``mods/aoe2/single/Joan of Arc/2.txt``.

**Corregido: el objetivo 3 del capítulo 2 de Joan of Arc, «avanzar a la Edad del Castillo», era imposible**

- **Problema**: el jugador informaba «mi objetivo principal 3 — avanzar a la Edad del Castillo — no se puede completar, porque no hay un Centro Urbano».
- **Causa**: el capítulo empezaba **sin un solo edificio**. Sólo ``town_center`` y ``townhall`` declaran ``can_advance feudal_age castle_age imperial_age``, así que sin Centro Urbano el menú de avances **no tenía ninguna opción «avanzar a la Edad Feudal»**, no había almacén donde los peasants depositasen lo que recogían, y no había menú de construcción para una casa, un molino o una granja. La única forma de tener un Centro Urbano era terminar el objetivo 2 (escoltar los carros de Blois a Orleans, unos quince cuadrados de caminata) — y para entonces el jugador aún tenía que pagar 500 de comida para la Feudal más 800 de comida y 200 de oro para el Castillo, en un mapa cuya única comida era un huerto **finito** de 200 de comida, sin molino ni granja (el molino necesita un Centro Urbano, la granja necesita un molino). El capítulo era **imposible por construcción**.
- **Mejora (motor)**: ``soundrts/world_build_rules.py`` ganó ``_auto_enable_farm_cultivation()``: un edificio recolector que declara ``auto_cultivate`` (una granja) entra en cultivo automático en cuanto existe. Antes, el ``current_production_mode`` de una granja era ``None``, un caso que ``world_status_update.py`` no contemplaba, así que una vez cosechados los 175 de comida la granja **nunca volvía a sembrarse**: el jugador tenía que pulsar a mano «iniciar cultivo automático» en cada granja, y cualquier granja olvidada no producía más comida para siempre.
- **Mejora (mapa)**: Chinon empieza ahora como una ciudad francesa de verdad, como los demás capítulos de Joan: un Centro Urbano, 4 peasants, 4 casas, un molino, 3 granjas y 300 de oro / 300 de madera / 1000 de comida / 150 de piedra; Orleans h6 recibe un molino y 2 granjas, h7 recibe un mercado (la Edad del Castillo exige «dos edificios distintos de la Edad Feudal», y el mercado completa la pareja junto con la torre de vigilancia); el mapa gana además dos huertos (g6 / h5, 300 de comida cada uno).
- **Ámbito**: ``soundrts/world_build_rules.py``, ``mods/aoe2/single/Joan of Arc/2.txt``.

**Corregido: el objetivo 4 del capítulo 2 de Joan of Arc, «destruye un castillo inglés», se completaba solo**

- **Problema**: justo después del objetivo 2, el objetivo 4 se completaba por su cuenta — el jugador no había destruido ningún castillo inglés; el castillo y el ejército ingleses habían acabado pasando a manos del jugador por el desplazamiento de casillas descrito arriba.
- **Causa**: ``enemy_building_destroyed <casilla> <tipo>`` significa «ya no hay un edificio **enemigo** de este tipo en esa casilla», así que también se cumple cuando el edificio simplemente **cambia de dueño** (entrega / captura): el edificio ya no es enemigo, pero tampoco ha sido destruido.
- **Mejora**: la condición del objetivo 4 exige ahora además ``(killed_target k5 1 aoe_castle enemy)`` (y lo mismo para l5), de modo que el castillo tiene que haber sido realmente **destruido** por el bando del jugador.
- **Ámbito**: ``mods/aoe2/single/Joan of Arc/2.txt``.

**Verificación**

- ``soundrts/tests/test_formation_slot_and_save_focus.py`` -- pruebas nuevas: una casilla de formación no debe confundir las coordenadas de otra casilla con «estar dentro de la casilla», una formación en línea completa llega a la casilla lejana, el foco sobrevive a un ciclo de guardado, no se anuncia ninguna casilla mientras la niebla es desconocida y el anuncio pendiente se descarta si el jugador se ha movido.
- ``soundrts/tests/test_joan_ch2_computer_slots.py`` y ``soundrts/tests/test_joan_ch2_computer_slots_runtime.py`` -- pruebas nuevas: se comprueban uno a uno la casilla / alianza / marca de neutral de las nueve casillas del capítulo 2, los alias se resuelven bien en tiempo de ejecución, el campamento neutral de h7 no considera enemigo al jugador mientras que el puesto hostil de f3 sí, y los dos diagnósticos del motor suenan de verdad.
- ``soundrts/tests/test_joan_ch2_objective3_reachable.py`` -- prueba nueva: construye el mundo real del capítulo 2 y afirma paso a paso que el jugador empieza con Centro Urbano, con margen de población, con molino y granjas, que las granjas se resiembran solas al agotarse, que tras la entrega de Orleans el jugador posee dos edificios distintos de la Edad Feudal y que ambos avances son pagables.
- ``soundrts/tests/test_joan_ch2_objective4_requires_destruction.py`` y ``soundrts/tests/test_joan_ch2_full_flow.py`` -- pruebas nuevas / ampliadas: el objetivo 4 **no** debe completarse cuando el castillo sólo cambió de dueño, y sí cuando es realmente destruido.

1.5.2.3
-------

**Añadido: contenido de escenario que depende de la dificultad**

- **Añadido**: el motor ya puede bifurcar el *contenido* de un escenario según la dificultad que eligió el jugador, igual que el original de Age of Empires II Definitive Edition. La nueva condición de disparador es ``(difficulty <nivel>)``: ``(difficulty standard)`` solo es cierta en el nivel estándar, ``(difficulty >= hard)`` es cierta desde el nivel difícil en adelante (y por tanto también en el extremo), y ``(difficulty != easy)`` es cierta en todos menos el fácil. Un disparador acepta exactamente **una** condición, así que las pruebas compuestas usan los combinadores booleanos ``(and ...)`` y ``(or ...)`` -- por ejemplo ``(and (difficulty >= hard) (timer 30))`` es «desde el nivel difícil en adelante **y** después de 30 marcas de tiempo».
- **Añadido**: el **nivel semántico** ``story``. ``(difficulty story)`` es cierta en **fácil y estándar** -- los dos niveles que reciben el «regalo del nivel estándar» del DE. El nivel fácil equivale al Story mode del DE y es incluso más generoso que el estándar, así que ambos niveles reciben el regalo. ``story`` no tiene orden, por lo que ``(difficulty >= story)`` siempre es falsa; solo funcionan la igualdad y la desigualdad. La comparación exacta ``(difficulty standard)`` conserva su sentido antiguo: solo coincide con el nivel estándar.
- **Los cinco niveles**: las claves de dificultad de la campaña individual son ``easy``, ``standard``, ``moderate``, ``hard`` y ``extreme``, en ese orden (``easy < standard < moderate < hard < extreme``). Eso es lo que escribe un script de mapa, por ejemplo ``(difficulty standard)``, ``(difficulty moderate)``, ``(difficulty >= hard)`` o ``(difficulty extreme)``.
- **Añadido**: la acción de disparador ``(remove_unit <casilla> <tipo> [cantidad])``. Borra las unidades o edificios de ese tipo que estén en esa casilla, con la misma correspondencia por ``is_a`` que el resto del motor (así ``man_at_arms`` se borra con ``militia``), y los borra de verdad: el objeto sale de la lista de su dueño y devuelve su población, lo que además desbloquea los caminos de forma determinista. Hasta ahora el motor solo podía quitar *objetos* del suelo (``remove_ground_item``), así que «en Estándar no hay Torres de Guardia en la ciudad borgoñona» no se podía expresar.
- **Alcance**: ``soundrts/worldplayerbase/triggers.py``, ``soundrts/coop_difficulty.py``.

**Mejorado: la dificultad de la campaña individual vuelve a tener cinco niveles**

- **Cambiado**: la campaña individual ofrece de nuevo **cinco** niveles de dificultad -- fácil, estándar, medio, difícil y extremo -- y se conserva el extremo. Las campañas del DE solo tienen tres dificultades, pero eso no debe costar al jugador esos dos niveles adicionales.
- **Cambiado**: el «regalo del nivel estándar» del DE se expresa con el nuevo nivel semántico ``story``, que cubre **fácil + estándar**, así que el regalo no se pierde en silencio ahora que fácil es seleccionable otra vez.
- **Alcance**: ``soundrts/coop_difficulty.py``, ``soundrts/campaign.py``.

**Añadido: las diferencias de dificultad de las campañas de AoE2, capítulo por capítulo**

Las tres campañas de AoE2 -- **19 capítulos** en total -- siguen ahora los «Differences between difficulty levels» documentados en el original de Age of Empires II Definitive Edition. Las diferencias se implementan con las nuevas condiciones de disparador y la nueva acción ``remove_unit``; cuando un efecto del DE no tiene equivalente directo en un capítulo local, la correspondencia está documentada en el propio archivo de mapa.

- **El Cid** (``mods/aoe2/single/El Cid/``), 6 capítulos: capítulo 1 *Brother against Brother* (el jugador empieza con Agujeros para Disparar en el nivel story), capítulo 2 *The Enemy of my Enemy* (sin diferencia), capítulo 3 *The Exile of the Cid* (al jugador se le da un Trebuchet para el campamento GATA en el nivel story), capítulo 4 *Black Guards* (la base del rey Alfonso tiene un Castillo y el jugador empieza con Agujeros para Disparar en el nivel story), capítulo 5 *King of Valencia* (sin diferencia), capítulo 6 *Reconquista* (la flota inicial cambia según el nivel: 3 galeras de guerra, 3 naves de fuego rápido, 2 arietes de asedio y 4 picas en el nivel story; 3 galeras de guerra, 3 naves de fuego, 2 arietes con testa y 4 picas en medio; 2 galeras de guerra, 2 naves de fuego y 2 arietes de asedio en difícil y extremo).
- **Joan of Arc** (``mods/aoe2/single/Joan of Arc/``), 6 capítulos: capítulo 1 *An Unlikely Messiah* (sin Torres de Guardia en los puestos ingleses en el nivel story), capítulo 2 *The Maid of Orleans* (Agujeros para Disparar desde el nivel difícil en adelante), capítulo 3 *The Cleansing of the Loire* (sin Escorpión en el nivel story, un Ariete con testa en medio, un Ariete con testa más un Ariete de asedio en difícil y extremo), capítulo 4 *The Rising* (sin diferencia), capítulo 5 *The Siege of Paris* (sin Onager ni Trebuchet en la fortaleza central y sin Onager en la emboscada en el nivel story; un Castillo, una Torre de Bombarda y dos Monjes en difícil y extremo), capítulo 6 *A Perfect Martyr* (el jugador recibe 2 trebuchets y 6 cañones de bomarda, reducidos a 1 trebuchet y 3 cañones en difícil y extremo; el anillo de asedio inglés recibe 3 cañones de bomarda y una Torre de Guardia en difícil y extremo; los ingleses construyen un segundo Centro Urbano a los 15 minutos en difícil y extremo, escrito como ``(and (difficulty >= hard) (timer 30))``).
- **William Wallace** (``mods/aoe2/single/William Wallace/``), 7 capítulos: capítulo 4 *Research and Technology* (por encima del nivel estándar la milicia inglesa que ataca se sustituye por Hombres con Armas); los otros seis capítulos no tienen diferencia documentada y quedan sin cambios.
- **Alcance**: ``mods/aoe2/single/El Cid/``, ``mods/aoe2/single/Joan of Arc/``, ``mods/aoe2/single/William Wallace/``.

**Corregido: una tecnología otorgada por un disparador llega de verdad a las unidades del jugador**

- **Corregido**: ``(add_units <tecnología>)`` solo añadía el nombre de la tecnología a ``player.upgrades``; los edificios y unidades que el jugador ya tenía conservaban sus estadísticas sin modificar. Ahora la tecnología se aplica realmente a las unidades existentes -- los Agujeros para Disparar sí quitan el alcance mínimo de las torres de vigilancia y los castillos que hereda el jugador, en vez de quedarse solo «registrados».
- **Alcance**: ``soundrts/worldplayerbase/triggers.py``.

**Corregido: los guiones de las campañas de AoE2 tenían fallos silenciosos y textos obsoletos**

Las campañas Joan of Arc y William Wallace se auditaron capítulo por capítulo contra el original de Age of Empires II Definitive Edition. Se encontraron varios defectos que hacían que los capítulos se comportaran de forma distinta al original — o que no se comportaran en absoluto — y ahora todos están corregidos.

- **Corregido**: en el capítulo 7 de *William Wallace* (el del castillo) se disparaba un ``(victory)`` en cuanto el jugador terminaba de construir un castillo, lo que terminaba el capítulo mucho antes de que se pudiera alcanzar el segundo objetivo. Ahora la victoria viene del gestor de objetivos, como en todos los demás capítulos.
- **Corregido**: en el capítulo 4 de *Joan of Arc* la condición de derrota usaba ``(campaign_defeat)``, que **no** es una acción que el motor conozca. El disparador parecía funcionar pero no hacía nada, así que el capítulo no se podía perder. Ahora es ``(defeat)``, de modo que perder al delfín termina de verdad el capítulo.
- **Corregido**: en el capítulo 2 de *Joan of Arc* el plazo de los carros de comercio estaba escrito como ``(timer 600)``, pero ese temporizador se multiplica por el ``timer_coefficient 40`` del mapa — el plazo real eran 24 000 segundos de juego (400 minutos), es decir, código muerto. Ahora es ``(timer 15)``, que son exactamente los 600 segundos previstos.
- **Corregido**: el capítulo 1 de *Joan of Arc* tenía un único objetivo para algo que el original divide en dos tareas distintas: llegar a la guarnición de Robert en Vaucouleurs y después entregar la carta sagrada al delfín en Chinon. Ahora el capítulo registra ambos, como objetivo 1 (id de texto ``8820``) y objetivo 2 (id de texto ``8821``).
- **Corregido**: el texto de introducción del capítulo 2 de *Joan of Arc* describía todavía el diseño *antiguo* del capítulo (milicia y torres de vigilancia) en vez de lo que el capítulo es ahora: marchar a Blois para recoger el ejército y los seis carros de suministros, cruzar el puente sobre el Loira hasta Orleans y levantar su propia ciudad hasta la Edad del Castillo. El texto (id ``8811``) se reescribió en los **13 idiomas** de la campaña. El límite de población del capítulo también se fijó en el límite de la Edad del Castillo, 125, con ``global_population_limit 125``.
- **Corregido**: el segundo objetivo del capítulo 4 de *Joan of Arc* usaba el texto del objetivo «destruye la emboscada» de otro capítulo, y la escena cinemática que se reproducía al entregar la reliquia era la del castillo de *Orleans*. Ahora ambos tienen entradas propias: el objetivo 2 usa el id ``8904`` («escolta al delfín hasta la catedral de Reims») y la escena cinemática usa el id ``8905`` («la consagración del altar de Reims»), escritos en los **13 idiomas**.
- **Corregido**: en los capítulos 1, 4, 5, 6 y 7 de *William Wallace* los ingleses eran ordenadores de solo disparador: tenían una fuerza inicial pero **ninguna IA**, así que se quedaban quietos y nunca atacaban. Ahora reciben una IA real (``(ai intermediate)``) y — en los capítulos donde la necesitan — un centro urbano, casas, una granja, un cuartel, un campo de tiro y recursos iniciales, para que los ingleses puedan construir y atacar de verdad.
- **Corregido**: el capítulo 6 de *William Wallace* no tenía economía de comercio: el jugador no tenía mercado, ni molino, ni carro de comercio, y el pago del aliado escocés por las reliquias nunca se había escrito en el guion. El capítulo ahora ofrece el mercado, el molino y el carro de comercio, y el aliado paga un tributo al jugador cada vez que se entrega una reliquia.
- **Alcance**: ``mods/aoe2/single/Joan of Arc/``, ``mods/aoe2/single/William Wallace/``.

**Añadido: las palabras clave desconocidas de los disparadores ahora avisan en vez de fallar en silencio**

- **Añadido**: una acción de disparador cuya palabra clave el motor no conoce solía descartarse sin decir nada. Un error de escritura como ``(campaign_defeat)`` por lo tanto parecía funcionar mientras no hacía nada. Ahora el motor registra una advertencia que nombra la palabra clave desconocida. La advertencia se emite una vez por palabra clave y por dueño del disparador, así que un disparador que se activa cada segundo no inunda el registro.
- **Alcance**: ``soundrts/worldplayerbase/triggers.py``.

**Añadido: cámara, realces, revelar niebla y tributo roteirizables**

Cuatro nuevas acciones de disparador dan al guion de una campaña el control sobre lo que el jugador *ve* y sobre el flujo de recursos entre aliados. Son primitivas del motor y funcionan en cualquier mod, no sólo en las campañas de AoE2.

- **Añadido**: ``(camera <casilla>)`` mueve la vista del jugador a una casilla y la selecciona. Es un efecto **sólo del cliente** — el servidor sólo envía el identificador de la casilla — por lo que nunca puede desincronizar la partida.
- **Añadido**: ``(flash <casilla> [r,g,b])`` dibuja un anillo temporal en expansión sobre una casilla, para llamar la atención del jugador hacia un lugar. El color es opcional y por omisión es un amarillo cálido ``255,220,90``.
- **Añadido**: ``(reveal_map)`` levanta la niebla de guerra sobre el mapa entero, y ``(reveal_area <casilla> [radio])`` la levanta sobre una vecindad de *radio* casillas (por omisión 1, es decir la casilla misma; omita la casilla para revelarlo todo). El terreno revelado pasa a ser terreno *explorado*, exactamente igual que el modo tramposo «mostrar el mapa entero»; no cambia las condiciones de victoria o derrota.
- **Añadido**: ``(tribute <recurso> <cantidad> <destino>)`` mueve recursos del dueño del disparador hacia el *destino*. El recurso se nombra con su nombre interno del motor (``resource1`` … ``resourceN``) o con uno de los nombres que el mod declara en ``parameters resource_names`` (``gold``, ``wood``, ``food``, ``stone`` en AoE2). Dos formas adicionales hacen explícita la dirección cuando el dueño del disparador *no* es quien paga: ``(tribute from <pagador> <recurso> <cantidad> <receptor>)`` y ``(tribute to <pagador> <recurso> <cantidad> <receptor>)``. No se transfiere nada cuando el pagador no tiene suficiente: la cantidad se recorta a la que realmente hay.
- **Alcance**: ``soundrts/worldplayerbase/triggers.py``, ``soundrts/clientgame/game_resources.py``, ``soundrts/clientgame/game_visual_fx.py``, ``soundrts/clientgamegridview.py``.

**Documentación**

- La documentación de creación de mapas ahora describe la condición ``(difficulty ...)`` y la acción ``(remove_unit ...)``, en los cinco idiomas documentados: ``doc_src/src/zh/mod/mapmaking.rst``, ``doc_src/src/en/mod/mapmaking.rst``, ``doc_src/src/es/mod/mapmaking.rst``, ``doc_src/src/it/mod/mapmaking.rst``, ``doc_src/src/pt-BR/mod/mapmaking.rst``.
- La documentación de creación de mapas ahora también describe las nuevas acciones ``(camera ...)``, ``(flash ...)``, ``(reveal_map ...)``, ``(reveal_area ...)`` y ``(tribute ...)``, y la advertencia que el motor ahora registra para una palabra clave de disparador desconocida, en esos mismos cinco idiomas.

**Verificación**

- ``soundrts/tests/test_campaign_difficulty_tiers.py`` -- la nueva prueba carga los **19 capítulos** en los cinco niveles de dificultad y comprueba capítulo por capítulo que el nivel story recibe de verdad el regalo del nivel estándar, que los niveles más duros reciben de verdad los enemigos adicionales y que los capítulos que el DE lista como «sin diferencia» no se bifurcan en absoluto.
- ``soundrts/tests/test_difficulty_trigger.py`` -- actualizado para los cinco niveles y el nivel semántico ``story``, más pruebas nuevas de la acción ``(remove_unit ...)`` (correspondencia de tipos por la cadena ``is_a``, el argumento de cantidad, el nombre de casilla y el orden de borrado determinista).
- ``soundrts/tests/test_changelog_1523.py`` -- la prueba de auditoría: comprueba que las notas de versión de los cinco idiomas nombran todos los temas de esta versión, y que el motor se comporta realmente como se describe.
- ``soundrts/tests/test_campaign_script_primitives_and_fixes.py`` -- la nueva prueba para este lote de correcciones: ejercita las acciones ``(camera ...)``, ``(flash ...)``, ``(reveal_map ...)``, ``(reveal_area ...)`` y ``(tribute ...)`` (incluidas la forma ``from`` y el recorte en cero), afirma que una palabra clave de disparador desconocida avisa y avisa sólo una vez, comprueba uno a uno los ocho defectos de mapa corregidos, verifica que el tributo de Wallace llega de verdad a la bolsa del jugador, comprueba los nuevos identificadores de texto de Joan en los **13 idiomas** y construye los 6 capítulos de Joan y los 7 de Wallace.

1.5.2.2
-------

**Añadido: la campaña argumental de AoE2 DE «El Cid»**

- **Contenido**: una sexta campaña de AoE2, tomada de la campaña «El Cid» de *Age of Empires II: The Conquerors* (Edición Definitiva). Tiene seis capítulos, cada uno escrito a partir de los hechos reales de los escenarios de la Wiki de la Serie Age of Empires: capítulo 1, *Brother against Brother* (1072 — el torneo donde el Cid, a pie, gana su combate singular, y luego vuelve a salir montado en Babieca); capítulo 2, *The Enemy of my Enemy* (1081 — Toledo se ha rebelado y el Cid debe comprarse la ayuda del imán con cuatro reliquias santas); capítulo 3, *The Exile of the Cid* (1082–1084 — el Cid está exiliado y entra solo en la ciudad de Tahar); capítulo 4, *Black Guards* (1086–1089 — escoltar al rey Alfonso a casa mientras se destruyen los seis muelles de la Guardia Negra); capítulo 5, *King of Valencia* (1087–1094 — Denia no se puede sostener, así que el Cid huye hacia el sur cruzando el Ebro hacia Valencia); capítulo 6, *Reconquista* (1094 — Ximena Díaz defiende Valencia mientras el prodigio debe terminarse antes de que acabe el asedio).
- **Cambio de civilización**: esta campaña cambia de civilización entre capítulos — españoles en los capítulos 1, 2, 5 y 6, sarracenos en los capítulos 3 y 4. Por eso los archivos de mapa admiten una nueva palabra clave ``player_faction <facción>``: el ``default_faction`` de ``campaign.txt`` rige para toda la campaña, pero el ``player_faction`` del propio mapa manda en ese capítulo. El motor sólo tenía el valor por defecto de toda la campaña y no podía expresar «cambiar de civilización a mitad de camino».
- **Operadores de comparación en los disparadores**: el analizador de mapas avisaba de ``>=`` en ``(var x >= 3)`` como si fuera un tipo de unidad desconocido. Ahora los operadores de comparación (``==`` ``!=`` ``<=`` ``>=`` ``<`` ``>``) se reconocen como operadores y ya no se reporta mal.
- **Ficheros acompañantes**: un ``rules.txt`` propio de la campaña (el Cid, el Cid Campeador montado, el cadáver del Cid, el castillo de Valencia y las demás unidades ``npc_*``), ``campaign.txt``, ``ui/style.txt`` (nombres de lugares y personas) y ``ui*/tts.txt`` en **13 idiomas** (inglés, alemán, español, francés, italiano, portugués de Brasil, polaco, checo, eslovaco, ruso, ucraniano, bielorruso, vietnamita y chino).
- **Alcance**: ``mods/aoe2/single/El Cid/``, ``soundrts/game.py``, ``soundrts/world/world_map.py``, ``soundrts/tests/test_el_cid_campaign.py``.
- **Verificación**: el nuevo ``soundrts/tests/test_el_cid_campaign.py`` — capítulo por capítulo comprueba que los mapas se analizan, que el tamaño de la cuadrícula es correcto, que ningún camino da la vuelta, que la contabilidad de objetivos (principales / secundarios) es coherente, que la civilización del capítulo coincide con el original de DE, que cada unidad ``npc_*`` tiene nombre en ``ui/style.txt`` (sin él no se puede ni seleccionar ni apuntar), que cada identificador de texto referenciado existe en el fichero inglés y en las 12 carpetas localizadas, y que los identificadores del Cid no chocan con los de las otras dos campañas de AoE2.

**Corregido: las tecnologías exclusivas de una civilización se filtraban a las unidades de otras**

- **Problema**: el trebuchet britón ofrecía «Primera Cruzada», una tecnología única siciliana. ``first_crusade`` la investiga el donjon siciliano, pero el donjon no es una variante de la tabla de razas de ninguna civilización (los sicilianos lo construyen mediante el ``can_build`` de ``sicilian_villager``), así que ``is_tech_researchable_by_player()`` se saltaba la comprobación de raza y recurría directamente a mirar ``donjon.can_research``. Eso autorizaba la tecnología a las 42 civilizaciones.
- **Corrección**: la lógica de reserva ahora comprueba además que la civilización puede **alcanzar** ese productor: o la tabla de razas mapea el productor para esa civilización, o alguna unidad propia de ella lo lista en ``can_build``. Una civilización que no puede construir un edificio nunca puede investigar lo que ese edificio investiga.
- **Medido**: contra una verdad de referencia independiente deducida de los datos del mod (tabla de razas + ``can_build`` + ``can_research``) para las 42 civilizaciones x 249 tecnologías: 207 discrepancias corregidas, 0 nuevas. En el panel de atributos el filtro elimina ahora 11460 entradas filtradas y muestra 0 tecnologías que la civilización no puede investigar.
- **Alcance**: ``soundrts/attributes/utils.py``, ``soundrts/definitions.py``, ``soundrts/tests/test_can_use_tech_civ_filter.py``.

**Corregido: el prólogo 0.txt no aparecía en el menú de campañas y la primera misión no se podía desbloquear**

- **Problema**: el menú de campañas de un jugador tenía tres defectos superpuestos que hacían imposible empezar una campaña. Primero, el bucle del menú usaba ``continue`` para saltarse todos los ``CutSceneChapter``, así que el prólogo 0.txt **no aparecía en absoluto** en el menú y el jugador no tenía forma de reproducirlo. Segundo, la rama de «jugable ahora mismo» era código muerto: el menú usaba ``ch_idx <= bookmark`` para «completado» y ``ch_idx == bookmark`` para «jugable ahora», y ``chapters[0]`` era precisamente el prólogo saltado — así que «jugable ahora» nunca coincidía con un capítulo de misión y la primera misión quedaba «bloqueada» para siempre. Tercero, ``unlock_next()`` guardaba el índice del capítulo recién completado, de modo que el capítulo que acababas de terminar aparecía como «jugable ahora» y el verdadero siguiente quedaba detrás del marcador como «bloqueado», y la campaña no podía avanzar.
- **Corrección**: el marcador significa ahora una sola cosa en todas partes: «el índice del siguiente capítulo jugable dentro de ``chapters``», igual que la ruta de campañas cooperativas ya existente (``unlock_next_coop`` / ``_available_coop_chapters``): índice < marcador -> completado, índice == marcador -> jugable ahora, índice > marcador -> bloqueado. ``unlock_next()`` avanza al siguiente capítulo jugable y salta los capítulos de cinemateca (una cinemateca no ocupa una posición jugable). El prólogo 0.txt ahora se muestra y se puede elegir (las cinematecas no cuentan para el marcador; son sólo un punto de entrada).
- **Corregido de paso**: cinco fugas de descriptores de archivo en la lectura/escritura de ``campaigns.ini`` — los objetos devueltos por ``open()`` no los cerraba ni ``configparser`` ni nosotros, lo que agota los descriptores rápidamente en Windows y hacía que pytest elevase ``ResourceWarning`` a error. Usar ``with`` además coincide con el estilo ``encoding="utf-8"`` que ya usa ``campaign_hero.py``.
- **Verificación**: el nuevo ``soundrts/tests/test_campaign_chapter_unlock.py`` — construye el menú real de campañas y lo comprueba capítulo por capítulo. En una partida nueva se puede elegir 8800 (el prólogo) y 1–6 están todos «bloqueados»; tras jugar 0.txt, 8800 queda «completado», el capítulo 1 es elegible y «continuar» apunta al capítulo 1; tras terminar el capítulo 1, el capítulo 1 queda «completado», el capítulo 2 es elegible y «continuar» avanza al capítulo 2. Se comprobaron las seis campañas (Joan of Arc, William Wallace, Raynor, nathan tech, crazyMod, sc_campaign) capítulo por capítulo, incluidas cinemat intermedias (nathan cap. 13) y capítulos de mapa aleatorio (Raynor cap. 29).
- **Alcance**: ``soundrts/campaign.py``, ``soundrts/tests/test_campaign_chapter_unlock.py``.

**Corregido: la pantalla de atributos anunciaba «bonus de daño» para los bonuses de precisión**

- **Problema**: la etiqueta de una fila ``*_vs`` en la pantalla de atributos se adivinaba a partir del nombre del atributo — «¿contiene ``mdg`` o ``rdg``?». ``rdg_hit_rate`` (precisión a distancia) contiene ``rdg`` por supuesto, así que su etiqueta era ``RDG_VS`` (``4406`` "bonus de daño a distancia"): una **precisión** se anunciaba como **bonus de daño**. En la pantalla de atributos del trebuchet (``rdg_hit_rate_vs building 65``) el jugador oía «bonus de daño a distancia contra edificio 65», cuando lo correcto es «bonus de precisión a distancia contra edificio 65».
- **Alcance real**: la adivinanza etiquetaba mal **todos** los atributos ``rdg_`` / ``mdg_`` cuyo significado no es el daño — precisión, evasión, intervalo de ataque, alcance, críticos, perforación de armadura, daño de embestida. Treinta etiquetas se anunciaban como «bonus de daño cuerpo a cuerpo / a distancia».
- **Corrección**: la etiqueta ya no se adivina. ``STAT_TTS_NAMES`` en ``soundrts/attributes/utils.py`` ya contenía el mapa autoritativo de cada atributo ``*_vs`` (``mdg_hit_rate_vs`` → ``MDG_COVER_VS``, ``rdg_hit_rate_vs`` → ``RDG_COVER_VS``, …), y ``VsHandler._vs_msg_for_attr()`` ahora consulta primero esa tabla, y solo recurre a la antigua adivinanza para los atributos que la tabla no conoce.
- **Alcance**: ``soundrts/attributes/vs_handler.py``.
- **Verificación**: el nuevo ``soundrts/tests/test_vs_handler_hit_rate_labels.py`` — comprueba que las etiquetas ``*_vs`` de precisión y evasión **no** son las de daño, que las etiquetas de daño no cambian, que las variantes con ``_bonus`` siguen llevar la palabra «bonus», y construye el texto hablado en chino con el ``res/ui-zh/tts.txt`` real para confirmar que dice «precisión a distancia» y no «daño a distancia».

**Mejora: la suite de pruebas ya no depende del orden de importación**

- **Problema**: ``soundrts/lib/resource.py`` construye el singleton global ``res`` en el momento de **importarlo**, y esa construcción llama a ``load_rules_and_ai()`` → ``rules.load(<reglas base>)``. El objeto ``rules`` es un singleton de proceso, así que importar el módulo **sustituye** las reglas que otro módulo de prueba había cargado. Cuando esa importación era perezosa —dentro de un fixture— podía caer después de que un fixture de ámbito de módulo ya hubiera instalado las reglas del mod AoE2, y las tablas de AoE2 se sustituían en silencio por las básicas: la clase ``scorpion`` desaparecía de las reglas y ``rules.get("scorpion", "can_use_tech")`` no devolvía nada.
- **Mejora**: la pila de recursos se importa ahora en el **momento de importar conftest**, lo que hace que la carga de las reglas base sea un suceso único que ocurre durante la recolección, antes de que ningún fixture pueda instalar reglas de mod. La suite ya es independiente del orden respecto a esta importación.
- **Alcance**: ``soundrts/tests/conftest.py``.

1.5.2.1
-------

**Cambio: se elimina el código de red con reversión por instantáneas; la partida vuelve al lockstep determinista**

- **Problema**: la reversión es una arquitectura pensada para los juegos de lucha (y más tarde para unos pocos juegos de estrategia en tiempo real), y la medición en este proyecto mostró que costaba más que el problema que resolvía. Medido contra un servidor real, clientes reales y sockets reales: la instantánea cuesta **48,4 ms por fotograma** en el mapa grande ``cw1`` -- un 16% del presupuesto de fotograma de 300 ms ocupado de forma permanente --, mientras que en ``jl1`` sólo cuesta 1,95 ms por fotograma; conservar un historial de 64 fotogramas cuesta 27 MB en ``jl1`` y **260 MB** en ``cw1``. Y el problema que debía resolver ("una pausa larga todavía se puede revertir") **no se puede alcanzar** en ``cw1``: una instantánea ocupa unos 4,1 MB, así que una ventana de 256 fotogramas significa alrededor de 1 GB de memoria, y resimular una pausa de 58 segundos (193 fotogramas) se extrapola a **10,9 segundos de congelación**. La profundidad de la reversión no es un parámetro libre: el tamaño del mapa la bloquea a la vez por memoria y por CPU.
- **Decisión**: volver al **lockstep determinista**: el servidor espera a que todos los jugadores entreguen las órdenes del turno y luego las transmite a todos. Así es como siempre han jugado los juegos clásicos de estrategia en tiempo real (Age of Empires 1/2/4, StarCraft 1/2; mira las notas de la 1.5.1.9). El precio de "esperar al jugador más lento" no es tan grande como parece: el servidor escala ``fpct`` con el ping, de modo que un ping de 200 ms equivale a un turno de 2 fotogramas (600 ms) y 300 ms o más a 3 fotogramas (900 ms). Con poca latencia, el lockstep se disimula bastante bien.
- **Mejora**: desaparece todo el paquete ``soundrts/net/`` (``rollback.py``, ``snapshot.py``, ``session.py``, ``input_stream.py``, ``headless.py``), junto con la negociación de protocolo y los números de revisión (``negotiate_protocol``), el comando ``input``, el bucle de predicción del cliente y reversión por instantáneas, y la opción ``use_rollback_netcode``. Los datos multijugador vuelven a la barrera de ``Orders`` más la difusión de ``all_orders``. **No hay instantáneas, ni ventana de historial, ni resimulación, así que el estado "el mundo se ha bifurcado y no se puede revertir" ya no existe**: bajo lockstep, un cliente retrasado sólo ralentiza a todos, nunca bifurca el mundo.
- **Se conserva**: las tres correcciones del formato de repetición (una línea por orden, marcas de tiempo monótonas y un lector que ordena los registros por tiempo y los almacena en un búfer) **se conservan**: son independientes del protocolo y una repetición con lockstep se beneficia igual. ``replay_read_line()`` distingue una línea en blanco del final del archivo, y una orden de varias líneas ya no mata la repetición a mitad. Las notas de la 1.5.1.9 y de la 1.5.2.0 se quedan como el registro histórico de lo que publicó cada versión.
- **Alcance**: ``soundrts/net/`` (el paquete entero), ``soundrts/version.py``, ``soundrts/serverroom.py``, ``soundrts/serverclient.py``, ``soundrts/clientserver.py``, ``soundrts/clientservermenu.py``, ``soundrts/game.py``, ``soundrts/worldclient.py``, ``soundrts/clientgame/game_interface_base.py``, ``soundrts/clientgame/game_input_handler.py``, ``soundrts/config.py``.
- **Verificación de extremo a extremo**: el nuevo ``soundrts/tests/test_net_lockstep_end_to_end.py`` maneja el **servidor real** y los **clientes reales** sobre **sockets loopback reales**: los dos clientes se identifican con la línea ``<version> <login>`` a secas, el anfitrión crea la sala, el invitado se registra, el anfitrión inicia la partida, ambos lados reconstruyen su mundo a partir de los bytes que envió el servidor y luego responden turno de comunicación tras turno de comunicación, reciben ``all_orders`` y avanzan la simulación. Al final comprueba que los dos mundos tienen el **mismo resumen** (el resumen cubre los recursos de cada jugador y el id y la posición de cada unidad), es decir, que las dos simulaciones coinciden de verdad. Es la única prueba que puede demostrar que esta operación no rompió el formato de la línea.

**Añadido: un test de regresión del protocolo para el lockstep**

- **Mejora**: ``soundrts/tests/test_net_protocol.py`` ahora cubre el camino del lockstep puro: la línea de login se sigue interpretando como ``<version> <login>``, y la barrera de ``Orders`` sigue esperando las órdenes de **todos** los jugadores antes de dejar pasar el turno.
- **Alcance**: ``soundrts/tests/test_net_protocol.py``.

**Corregido: la pantalla de atributos anunciaba «bonus de daño» para los bonuses de precisión**

- **Problema**: la etiqueta de una fila ``*_vs`` en la pantalla de atributos se adivinaba a partir del nombre del atributo — «¿contiene ``mdg`` o ``rdg``?». ``rdg_hit_rate`` (precisión a distancia) contiene ``rdg`` por supuesto, así que su etiqueta era ``RDG_VS`` (``4406`` "bonus de daño a distancia"): una **precisión** se anunciaba como **bonus de daño**. En la pantalla de atributos del trebuchet (``rdg_hit_rate_vs building 65``) el jugador oía «bonus de daño a distancia contra edificio 65», cuando lo correcto es «bonus de precisión a distancia contra edificio 65».
- **Alcance real**: la adivinanza etiquetaba mal **todos** los atributos ``rdg_`` / ``mdg_`` cuyo significado no es el daño — precisión, evasión, intervalo de ataque, alcance, críticos, perforación de armadura, daño de embestida. Treinta etiquetas se anunciaban como «bonus de daño cuerpo a cuerpo / a distancia».
- **Corrección**: la etiqueta ya no se adivina. ``STAT_TTS_NAMES`` en ``soundrts/attributes/utils.py`` ya contenía el mapa autoritativo de cada atributo ``*_vs`` (``mdg_hit_rate_vs`` → ``MDG_COVER_VS``, ``rdg_hit_rate_vs`` → ``RDG_COVER_VS``, …), y ``VsHandler._vs_msg_for_attr()`` ahora consulta primero esa tabla, y solo recurre a la antigua adivinanza para los atributos que la tabla no conoce.
- **Alcance**: ``soundrts/attributes/vs_handler.py``.
- **Verificación**: nuevo ``soundrts/tests/test_vs_handler_hit_rate_labels.py`` — comprueba que las etiquetas ``*_vs`` de precisión y evasión **no** son las de daño, que las etiquetas de daño no cambian, que las variantes con ``_bonus`` siguen llevar la palabra «bonus», y construye el texto hablado en chino con el ``res/ui-zh/tts.txt`` real para confirmar que dice «precisión a distancia» y no «daño a distancia».

1.5.2.0
-------

**Corregido: la partida se congelaba para siempre cuando una reversión volvía al primer fotograma**

- **Problema**: el código de red con reversión toma una instantánea del mundo en cada fotograma, y la restaura cuando el servidor contradice una predicción. La instantánea del fotograma 0 se tomaba *antes* de que la simulación se hubiera ejecutado alguna vez, así que algunos contadores todavía no existían -- los crea ``World.update()`` bajo demanda. La instantánea los capturaba como ``None``, porque el respaldo que usaba (leer el atributo de clase) devuelve ``None`` para un atributo que no existe ni en la instancia ni en la clase.
- **El fallo**: al restaurar, ese ``None`` se escribía en el diccionario de la instancia del mundo, que *sombrea* el atributo de clase y anula la inicialización bajo demanda. El siguiente paso de simulación calculaba entonces ``self.time - None`` y lanzaba ``TypeError: unsupported operand type(s) for -: 'int' and 'NoneType'``. El hilo del mundo captura la excepción y sólo la registra, así que el mundo dejaba de avanzar mientras el cliente seguía corriendo: **una partida congelada, sin ningún error mostrado al jugador**. Los contadores afectados eran ``_last_full_terrain_update`` (el barrido periódico del terreno) y ``_last_perception_cleanup`` (la limpieza periódica de la percepción).
- **Mejora**: un atributo que falta ya no se captura, de modo que tras la restauración la inicialización bajo demanda vuelve a ejecutarse igual que en un mundo nuevo. El lado de la restauración también filtra los valores ``None``, así que una instantánea escrita por una versión anterior tampoco puede envenenar el mundo. Además, los contadores de inicialización bajo demanda tienen ahora valores por defecto a nivel de clase (``_last_full_terrain_update = 0``, ``_last_perception_cleanup = 0``, ``previous_previous_state``), de modo que la instantánea y la simulación coinciden en su valor.
- **Alcance**: ``soundrts/net/snapshot.py``, ``soundrts/world/world_core.py``.

**Corregido: el cliente se separaba de los demás jugadores sin avisar a nadie**

- **Problema**: el código de red con reversión sólo puede rebobinar hasta donde llega su ventana de historial (64 fotogramas, es decir 19,2 s de tiempo virtual). Un cliente que se retrasa más -- por ejemplo porque estuvo pausado con F10 mucho tiempo -- ya no puede volver al fotograma sucio. Su mundo guarda entonces una predicción que el servidor acaba de contradecir, y ese mundo es *demonstrablemente incorrecto* durante el resto de la partida.
- **El fallo**: el gestor de reversión ya lo señalaba (``unrecoverable_desync``) y lo contabilizaba, pero **nadie leía esa señal**. El cliente sencillamente seguía jugando con el mundo equivocado, divergiendo en silencio de todos los demás clientes y del servidor. Ningún error, ningún aviso, nada -- la partida simplemente dejaba de tener sentido.
- **Mejora**: el coordinador expone la señal, y la interfaz de juego la comprueba antes de simular cada fotograma. Cuando salta, se le dice al jugador qué ha pasado ("fuiste desincronizado con tu rival: demasiado atrasado para revertir, la partida ha terminado"), se informa también de las estadísticas (cuántas reversiones hubo y cuál fue la más profunda), y la partida termina en lugar de seguir con un mundo sin sentido.
- **Alcance**: ``soundrts/worldclient.py``, ``soundrts/clientgame/game_interface_base.py``, ``soundrts/clientgame/game_input_handler.py``.

**Corregido: la repetición de una partida con reversión no se podía reproducir**

- **Problema**: el escritor de repeticiones escribía una cadena de órdenes de varias líneas como *una sola* línea física. Una cadena de órdenes puede contener varias órdenes (una orden *control* más la *order* que provoca, por ejemplo), y escribirlas juntas dejaba un salto de línea en crudo dentro del archivo de repetición. El lector lee *líneas*, así que se encontraba con una línea de continuación sin tiempo ni índice de jugador, y al analizarla lanzaba ``ValueError: invalid literal for int() with base 10: 'order'``. La repetición moría en la primera línea así.
- **Mejora**: ahora cada orden ocupa su propia línea física, cada una con su propio tiempo y su propio índice de jugador. Así, una repetición de una partida con reversión se puede reproducir de principio a fin.
- **Alcance**: ``soundrts/worldclient.py``.

**Corregido: la repetición de una partida con reversión se quedaba atascada en la primera reversión**

- **Problema**: el escritor de repeticiones sellaba cada registro con el tiempo del mundo. Una reversión rebobina el mundo y vuelve a simular los fotogramas que había rebobinado, así que el tiempo del mundo *retrocede* un momento. Por tanto las marcas de tiempo de la repetición no eran monótonas -- aparecía un registro escrito *después* de otro más tardío --, y el lector, que esperaba a que la marca de tiempo coincidiera exactamente con el tiempo del mundo, se quedaba atascado en el primer registro que retrocedía y nunca reproducía el resto de la repetición.
- **Mejora**: del lado de la escritura, la marca de tiempo se deriva ahora del *número de fotograma* (``frame * 300`` ms) en lugar de leerse del mundo. El número de fotograma es monótono por construcción, así que la repetición también lo es. Del lado de la lectura, el lector aplica ahora todos los registros cuyo tiempo es *anterior o igual* al tiempo del mundo (en vez de esperar una coincidencia exacta), guarda en un búfer los que todavía no tocan, y aplica el archivo entero en orden cronológico -- de modo que un registro que retrocede se aplica en el momento correcto en lugar de perderse. Un registro cuya marca de tiempo no sea múltiplo de 300 ms ya no bloquea tampoco los registros que vienen detrás.
- **Compatibilidad hacia atrás**: las repeticiones escritas por el escritor antiguo siguen reproduciéndose. Las líneas de continuación se reconocen y se vuelven a convertir en órdenes del mismo jugador en el mismo instante, y el nuevo ``replay_read_line()`` distingue una línea vacía del final del archivo.
- **Alcance**: ``soundrts/worldclient.py``, ``soundrts/game.py``.

**Añadido: pruebas de regresión para esta publicación**

- **Alcance**: ``soundrts/tests/test_rollback_defects_regression.py``.


1.5.1.9
-------

**Añadido: el código de red con reversión -- la partida ya no espera al jugador más lento**

- **Problema**: el protocolo lockstep heredado hace que el servidor espere a *todos* los jugadores antes de difundir un turno. Con una conexión lenta la partida entera se detiene esperando al más lento, aunque ese jugador no esté haciendo nada interesante.
- **Mejora**: un nuevo protocolo con autoridad del anfitrión. El servidor ya no simula el mundo: marca cada entrada entrante con un identificador de fotograma autoritativo y la difunde de inmediato. El cliente aplica sus propias órdenes al instante y *predice* las entradas de los demás jugadores; cuando el servidor confirma una entrada que contradice la predicción, el cliente restaura la instantánea del primer fotograma divergente y vuelve a simular hasta el presente. La barrera de esperar al más lento desaparece.
- **Predeterminado**: el protocolo de reversión es ahora el predeterminado. Se puede desactivar en el archivo de configuración (``use_rollback_netcode = 0``).
- **Ambos protocolos siguen conviviendo**: un cliente que no anuncie el protocolo de reversión juega el lockstep heredado, y el servidor vuelve a lockstep cuando los jugadores de una partida no todos hablan reversión -- así que un cliente antiguo todavía puede jugar contra un anfitrión nuevo.
- **Verificado sobre sockets reales**: toda la cadena -- un socket TCP real, el servidor real, el formato de cable real, dos clientes simulando a la vez -- la ejercita ``soundrts/tests/test_net_rollback_live.py``, con cuatro escenarios: convergencia de referencia (idéntico bit a bit, cero reversiones), latencia alta (el cliente predice, revierte, vuelve a simular y aun así converge), una desconexión a mitad de partida (el superviviente sigue siendo coherente con una partida de referencia en la que nadie se fue) y un espectador que entra a mitad de partida.
- **Alcance**: ``soundrts/net/input_stream.py``, ``soundrts/net/rollback.py``, ``soundrts/net/session.py``, ``soundrts/net/headless.py``, ``soundrts/serverroom.py``, ``soundrts/worldclient.py``, ``soundrts/game.py``, ``soundrts/config.py``, ``soundrts/version.py``.

**Añadido: el lugar de la arquitectura de reversión dentro del género**

- **Contexto**: los juegos clásicos de estrategia en tiempo real (Age of Empires 1/2/4, StarCraft 1/2) han usado siempre el lockstep determinista: cada cliente ejecuta por su cuenta la simulación completa y por la red sólo viajan las órdenes, con el precio de que cualquier tirón de red hace que toda la partida espere a la conexión más lenta. La reversión (rollback) viene del género de lucha (la familia GGPO) y sólo llegó al género de estrategia en tiempo real en los últimos años: Mushroom Wars 2, lanzado en 2016, ya usaba un híbrido de lockstep y reversión, y Stormgate activó la reversión en su alfa cerrada en octubre de 2023, y fue ampliamente reconocido como el primer juego de estrategia en tiempo real en hacerlo.
- **Este proyecto**: desde la 1.5.1.9, SoundRTS usa una arquitectura con autoridad del anfitrión, predicción del cliente y reversión por instantáneas, que es la misma línea técnica que esos dos juegos. Los títulos clásicos sólo pueden comparar sumas de verificación y expulsar al jugador cuya simulación se desvió; bajo una arquitectura de reversión el servidor tiene la autoridad, así que puede reparar la divergencia automáticamente dentro de la ventana de historial, y cuando la divergencia es demasiado antigua para repararla lo dice y termina la partida limpiamente en vez de dejar un mundo que se bifurca en silencio.
- **La ventana de historial**: la reversión tiene que conservar un tramo de instantáneas del mundo al que poder volver -- un concepto que sencillamente no existe en el lockstep, porque allí un cliente retrasado nunca se desincroniza, sólo ralentiza a todos. La ventana de este proyecto es de 64 fotogramas de 300 milisegundos cada uno, es decir, 19,2 segundos de tiempo de juego; un cliente que se retrase dentro de esa ventana se revierte y se vuelve a simular en silencio, y el jugador nunca se entera.
- **Alcance**: sólo documentación, ningún cambio de código.

**Añadido: las instantáneas por capas del mundo y el resumen fuerte**

- **Problema**: el código de red con reversión tiene que rebobinar la simulación hasta un fotograma arbitrario y reproducirlo, lo que exige capturar y restaurar exactamente todo el estado mutable del mundo -- y una forma de *demostrar* que una restauración reprodujo el estado de forma exacta.
- **Mejora**: ``soundrts/net/snapshot.py`` captura el mundo por capas -- L0 los escalares y el estado del RNG, L1 el estado de los jugadores, L2 los ``__dict__`` de las entidades calientes más copias de los contenedores en los que viven, L3 los cambios de estructura, L4 los mapas de colisión y el estado de los cierres de eventos programados. La restauración es el inverso exacto, y ``strong_digest()`` hashea el resultado (recursos, población, mejoras y el id / posición / ángulo / puntos de vida de cada unidad, además del estado del RNG -- no es un hash superficial), de modo que un mundo restaurado se puede comparar con uno recién simulado. Las pruebas afirman igualdad bit a bit tras una ida y vuelta.
- **Alcance**: ``soundrts/net/snapshot.py``.

**Añadido: la negociación de protocolo y las revisiones de protocolo**

- **Problema**: hasta ahora lo único que anunciaba un cliente era el *nombre* del protocolo, así que no había forma de distinguir "un cliente que habla el mismo código de red" de "un cliente que habla el mismo código de red pero una versión distinta". El segundo caso es el peligroso: los dos lados discreparían sobre qué es un fotograma, o sobre el orden en que se aplican las entradas, y la partida se corrompería en silencio -- sin error, solo un mundo que se va separando poco a poco.
- **Mejora**: se añadió una *revisión* junto al nombre del protocolo. El cliente anuncia ``<protocolo>/<revisión>`` en la línea de login, y el servidor anuncia el protocolo negociado antes de ``start_game`` y antes de ``start_spectating``. ``negotiate_protocol()`` usa el protocolo de reversión solo cuando todos los jugadores lo hablan *y* todos dicen la misma revisión; una discrepancia vuelve a lockstep, que todo el mundo entiende, y queda registrado. Un nombre de protocolo suelto sigue aceptándose y significa revisión 1, así que un cliente antiguo sigue funcionando sin cambios.
- **Alcance**: ``soundrts/version.py``, ``soundrts/serverroom.py``, ``soundrts/servermain.py``, ``soundrts/clientservermenu.py``, ``soundrts/clientserver.py``.

**Añadido: el modo espectador en vivo bajo el protocolo de reversión**

- **Problema**: bajo lockstep, un espectador reconstruye la partida reproduciendo los turnos de comunicación que el servidor guardó en su historial de órdenes. Bajo el protocolo de reversión no hay turnos de comunicación: la partida es una secuencia de fotogramas, cada uno con un conjunto de entradas por jugador, así que un espectador no tenía nada que reproducir.
- **Mejora**: el servidor envía todo el historial de entradas a un espectador que entra a una partida de reversión, y sigue difundiendo las entradas en vivo a los espectadores -- sin eso, un espectador se congelaría en el fotograma al que había alcanzado. La sesión de espectador (``SpectatorSession``) no predice ni da pasos especulativos: espera las entradas autoritativas del fotograma que va a reproducir y luego las aplica.
- **Alcance**: ``soundrts/net/session.py``, ``soundrts/serverroom.py``, ``soundrts/worldclient.py``, ``soundrts/game.py``, ``soundrts/tests/test_net_rollback_spectator.py``.

**Corregido: el cliente se separaba del servidor después de que alguien se fuera**

- **Problema**: tres defectos relacionados hacían que el cliente se separara del servidor -- y de todos los espectadores -- después de que un jugador se fuera o de que entrara un espectador. No se lanzaba ningún error: sencillamente los mundos deixavam de coincidir.
- **Mejora**: cuatro cambios. El servidor ya no difunde una entrada *vacía* para los fotogramas que el que se fue ya había respondido, porque esa entrada contradice el registro autoritativo de ese fotograma. El que se va pasa a una lista de "partidas" y permanece en el vector de entradas de los fotogramas que respondió, así que volver a simular esos fotogramas no aplica una orden menos de las que aplicó el servidor. Una retransmisión ya no puede sobrescribir la entrada de un fotograma: ahora gana la *primera* confirmación, incluso si una copia posterior difiere; una copia que difiere solo puede venir de una fuente que discrepa del registro autoritativo (por ejemplo la entrada vacía sintetizada al irse un jugador), y aceptarla corrompería el fotograma en silencio. Y el servidor ahora envía al espectador también los fotogramas a medio responder, en lugar de descartar las entradas que ya habían llegado antes de que el espectador entrara y nunca volverían a enviarse.
- **Alcance**: ``soundrts/net/input_stream.py``, ``soundrts/net/rollback.py``, ``soundrts/serverroom.py``.

**Corregido: "error de conexión con el servidor" al crear una partida como anfitrión**

- **Problema**: ``soundrts/clientservermenu.py`` hacía ``from ..version import ...``. Ese archivo vive directamente en el paquete ``soundrts``, así que ``..`` significa "un nivel por encima de soundrts" -- que no existe. El import está dentro de una función, así que solo se evaluaba cuando el servidor enviaba de verdad la línea "protocol", es decir, cuando un anfitrión creaba una partida. El cliente moría entonces con ``ImportError: attempted relative import beyond top-level package`` y el menú informaba de un "error durante la conexión con el servidor".
- **Mejora**: el mismo error existía en otros cuatro sitios, todos bombas de ejecución latentes (``soundrts/worldaction.py``, ``soundrts/attributes/key_bindings.py``, ``soundrts/worldunit/world_status_update.py``). Todos están reparados, y una prueba nueva recorre todo el paquete con el AST y falla ante cualquier import relativo que suba por encima del paquete que lo contiene, así que esta clase de error no puede volver.
- **Alcance**: ``soundrts/clientservermenu.py``, ``soundrts/worldaction.py``, ``soundrts/attributes/key_bindings.py``, ``soundrts/worldunit/world_status_update.py``, ``soundrts/tests/test_net_protocol.py``.

**Corregido: el archivo de texto del mapa no se cerraba nunca**

- **Problema**: ``_load_from_text_file`` mantenía vivo el objeto de archivo después de leerlo, fugando un ``ResourceWarning`` en cada carga de mapa.
- **Mejora**: se usa un gestor de contexto, así que el manejador se cierra en cuanto el mapa queda analizado. Ahora importa más de lo habitual: la prueba de red multincliente sin interfaz carga el mapa repetidamente y los manejadores fugados se acumulaban.
- **Alcance**: ``soundrts/mapfile.py``.

**Corregido: la prueba de teclas rápidas dependía del teclado de la máquina**

- **Problema**: ``key_event_to_binding_string()`` le pregunta a Windows qué tecla *física* de Mayúsculas está pulsada, para distinguir LSHIFT de RSHIFT -- las teclas por capas necesitan esa distinción. La prueba afirmaba el "CTRL SHIFT d" genérico, así que solo pasaba cuando por casualidad ninguna de las dos teclas estaba pulsada en ese instante. En una terminal, donde el texto se selecciona con Mayúsculas casi siempre, eso era una moneda al aire: el mismo commit salía verde una vez y rojo al siguiente.
- **Mejora**: la prueba neutraliza ahora la consulta de tecla física, así que comprueba la *lógica* y no el estado de la máquina en la que se ejecuta.
- **Alcance**: ``soundrts/tests/test_hotkey_editor.py``.

**Añadido: la IA mantiene varios edificios de producción ocupados a la vez**

- **Problema**: la IA entrenaba su ejército por una *sola* fábrica: la primera que podía construir la unidad recibía la orden, y todas las demás quedaban ociosas. Con dos barracas eso significaba desperdiciar media capacidad de producción, y el ejército crecía a la mitad de la velocidad que el jugador espera.
- **Mejora**: ``_maintain_multi_queue_production()`` abre una segunda, tercera, ... cola, una por edificio de producción propio, para las dificultades que tienen permiso para hacerlo. Es deliberadamente dirigido por las reglas: los edificios se localizan mediante ``effective_can_train`` y no por nombre de tipo, así que un barraco de AoE2, una fábrica de StarCraft y un garaje de CrazyMod se tratan igual; las unidades son las que pide el *plan* y se respeta la cuota del plan, así que la IA nunca construye más de lo que quería la orden de construcción; el coste viene de las reglas, así que se respeta la economía del propio mod; y el tipo se compara mediante ``equivalent()``, porque un mod puede llamar ``militia`` a su soldado mientras el edificio lista la piel de la civilización. El edificio menos cargado recibe el siguiente pedido, así que la producción queda equilibrada en vez de machacar siempre la primera fábrica.
- **Grado por dificultad**: ``beginner`` / ``timers`` mantienen una sola cola (comportamiento sin cambios), ``intermediate`` puede abrir una cola extra, ``advanced`` dos, ``expert`` tres, ``nightmare`` cuatro.
- **Alcance**: ``soundrts/worldplayercomputer.py``, ``soundrts/world_ai_economy.py``, ``soundrts/tests/test_ai_economy_scheduling.py``.

**Añadido: la IA reparte a sus trabajadores entre las fuentes de comida**

- **Problema**: todo aldeano que estaba en el mismo recuadro era enviado al *mismo* objetivo de recolección, así que toda la economía funcionaba sobre una granja mientras el huerto contiguo se quedaba vacío.
- **Mejora**: dos cambios. El objetivo de recolección se memoriza ahora por *trabajador* y no por recuadro (el *barrido* de candidatos sigue siendo compartido entre los trabajadores de un turno, así que repartir a los trabajadores cuesta una elección barata cada uno en vez de un barrido completo cada uno). Y el equilibrio de carga ocurre en el nivel de la *selección*: los candidatos se agrupan por su carga actual, solo se considera el grupo menos cargado y se elige el objetivo más cercano de ese grupo. El primer trabajador va a la fuente más cercana; el segundo ve que ya hay alguien allí y va a la siguiente. La carga se cuenta con el contador genérico de unidades del motor, así que funciona en cualquier mod.
- **Grado por dificultad**: ``beginner`` / ``timers`` mantienen a los trabajadores amontonados (una IA fácil debería ser fácil de derrotar), ``intermediate`` los reparte entre las fuentes del recurso que hace falta, ``advanced`` y superiores los reparten entre todas las fuentes, incluida la segunda mejor.
- **Alcance**: ``soundrts/worldplayercomputer.py``, ``soundrts/world_ai_economy.py``, ``soundrts/tests/test_ai_economy_scheduling.py``, ``soundrts/tests/test_ai_gather_target_determinism.py``.

**Añadido: la IA gestiona automáticamente el número de bases principales**

- **Problema**: la IA solo abría bases principales adicionales cuando ``ai.txt`` decía "expand N". Casi ningún mapa lo dice, así que la IA se quedaba con una base hasta que se quedaba atascada.
- **Mejora**: ``_maintain_expansions()`` tiene ahora dos fuentes para el número objetivo. El "expand N" de ``ai.txt`` sigue ganando cuando está presente; si no, decide ``_automatic_base_target()``, a partir del nivel de dificultad (``expansion_headroom()``: una IA principiante nunca se expande sola, una experta puede abrir tres bases extra), de la presión de población (la vivienda debe estar al 75 % llena) y del atributo de reglas de la propia base ``ai_base_worth_expanding``, para que un mod pueda prohibir la expansión de una base concreta. Dos salvaguardas evitan que la expansión automática rompa la orden de construcción: el coste de la base debe ser pagable, y la madera que el plan está ahorrando para su próximo edificio no se gasta en la base. Todo es dirigido por las reglas: el tipo de base se localiza a través del trabajador principal, así que un mod con un incubador o un centro de mando funciona igual.
- **Alcance**: ``soundrts/worldplayercomputer.py``, ``soundrts/world_ai_economy.py``, ``soundrts/tests/test_ai_economy_scheduling.py``.

**Añadido: un módulo de política económica de la IA dirigido por las reglas**

- **Cambio**: ``soundrts/world_ai_economy.py`` es una capa de política agnóstica de mod para el jugador computadora. Contiene las ayudas de graduación por dificultad (``balancing_tier``, ``balances_workers``, ``balances_strictly``), la política de expansión de bases (``expansion_headroom()``, ``population_is_pressured()``, ``expansion_is_worthwhile()``), las ayudas de introspección de reglas (``read_bool_attr`` / ``read_int_attr``, que leen atributos ``ai_*`` personalizados de una clase de reglas sin inundar la salida de depuración, más ``base_supplies()`` y ``base_is_worth_expanding()``) y la política de multcola (``multi_queue_limit()``, ``production_queue_depth()``, ``can_queue_on_host()``, ``balanced_production_key()``, ``extra_queue_budget()``).
- **Agnóstico de mod**: aquí no se referencia ninguna unidad ni edificio por su nombre; todas las capacidades se derivan de las reglas cargadas, así que la misma política sirve para AoE2, StarCraft, CrazyMod, orc, wuxia y prismalab.
- **Alcance**: ``soundrts/world_ai_economy.py``.

**Corregido: la comprobación de presión de población nunca disparaba**

- **Problema**: la expansión automática de bases comparaba la vivienda de la IA con ``world.population_limit``. Ese límite es el tope *global* compartido por todos los jugadores (el mapa cw1 de AoE2 usa 1999), así que la vivienda propia de la IA -- 140 plazas en cw1 -- estaba siempre muy por debajo del 75 % de ese valor y la expansión nunca se disparaba.
- **Mejora**: la vivienda del propio jugador es ``player.population`` (lo que dan sus edificios) y ``player.used_population`` (lo que consumen sus unidades), así que ``population_is_pressured()`` toma ahora esos dos números y avisa de presión cuando se acaba el margen. El límite del mundo deja de usarse a propósito: no dice nada sobre la vivienda de la IA.
- **Alcance**: ``soundrts/world_ai_economy.py``, ``soundrts/worldplayercomputer.py``.

**Corregido: el límite de multcola contaba el total en vez de las colas extra**

- **Problema**: ``multi_queue_limit()`` está documentado como el número de colas de producción *extra* que una dificultad puede abrir, pero ``extra_queue_budget()`` restaba uno del límite como si fuera un *total*. Y el que lo llama en ``_maintain_multi_queue_production()`` volvía a restar los anfitriones ya ocupados, así que una IA intermedia (límite 1) nunca podía abrir una segunda cola: la cola de la ruta normal del plan ya se había gastado todo el presupuesto.
- **Mejora**: el límite cuenta ahora directamente las colas extra, y el presupuesto es ``min(límite, anfitriones_libres)``. Una IA intermedia ya puede abrir una cola extra en cuanto posee un segundo edificio de producción, que es lo que promete la tabla de política.
- **Alcance**: ``soundrts/world_ai_economy.py``, ``soundrts/worldplayercomputer.py``.

**Corregido: la computadora nunca atacaba cuando no había visto al enemigo**

- **Problema**: en ``res/multi/jl1.txt`` la computadora intermedia atacaba a los ~8 min cuando sus aldeanos exploraban, pero solo a los ~13-15 min cuando no lo hacían. No era aleatoriedad: ``constant_attacks 1`` hace que la IA ataque ``_enemy_presence`` en cada tick, y esa lista solo contiene los recuadros donde la IA ha *visto* a un enemigo. Sin explorador la lista se quedaba vacía, ``_eventually_attack([])`` asignaba todo el ejército a la guardia de casa, y el ejército se quedaba en su base hasta que algo se colaba en su línea de visión.
- **Mejora**: ``_blind_attack_targets`` recurre ahora a los recuadros de inicio enemigos, así que un ejército que no ve al enemigo sale a buscarlo. Los recuadros se resuelven por *jugador* (``Player._map_start_square``) y no por ranura de inicio, porque ``world.players_starts`` y ``world.players`` no coinciden una vez que ``random_starts`` los ha barajado, y solo se consideran los jugadores hostiles, así que la IA nunca marcha hacia la ciudad de un aliado. ``_ensure_housing`` pide ahora también a los trabajadores los recursos que le faltan a una casa: la IA solía pagar el barraco y luego no poder pagar ni el siguiente aldeano ni la siguiente casa, dejando la población topada durante minutos sin que pasara nada.
- **Esto es lo que produjo la franja de ~13-15 min**: medido en jl1 desactivando esta corrección y la siguiente por separado, desactivar esta hace volver la diferencia entre "explorando" y "sin explorar" a 3-7 minutos, mientras que con ella la diferencia se mantiene por debajo de un minuto.
- **Alcance**: ``soundrts/worldplayercomputer.py``, ``soundrts/worldplayerbase/base.py``, ``soundrts/tests/test_ai_jl1_blind_attack.py``, ``soundrts/tests/test_ai_jl1_attack_attribution.py``.

**Corregido: el plan de apertura de la IA volvía a-sortearse según si exploraba**

- **Problema**: ``goto_random`` sorteaba su rama del ``world.random`` -- el flujo de simulación *compartido*. Cuántos números había consumido ya ese flujo cuando se hacía el sorteo dependía de lo que la IA hubiera hecho en los segundos anteriores: un aldeano enviado a ``auto_explore`` gasta dos números más (medido: exactamente dos en las 20 semillas), lo que desplaza el flujo compartido exactamente dos posiciones y hace que la IA elija una rama de apertura *distinta* -- ``very_early_rush`` (3 aldeanos + 1 infante), ``early_rush`` (4 + 5 infantes), ``rush`` (9 + 5 infantes) o ``phase2`` (9 aldeanos + 15 arqueros). Cada rama necesita un ejército distinto antes de poder completar su línea ``attack``, así que explorar o no exploraba cambiaba sustancialmente cómo abría la IA: una decisión sin relación no debería decidir la apertura.
- **Mejora**: la rama se sortea ahora del flujo propio de la IA, con semilla derivada de la semilla de la partida y de la identidad del jugador, así que no depende ni de la decisión de explorar ni de nada que la simulación hiciera antes. El flujo se guarda como un entero simple (y no como un objeto ``random.Random``) para que la maquinaria de instantáneas de reversión, que captura los atributos del jugador por valor, pueda rebobinarlo correctamente. Medido en jl1 con 20 semillas, la rama de apertura es ahora idéntica con y sin exploración en 20/20 casos (antes era 5/20).
- **Es un problema distinto del anterior**: el sorteo en sí seguía la regla y nunca fue un error; el error era que el *momento* del sorteo se desplazaba por una decisión sin relación. Medido con la rama de apertura fijada, explorar o no explorar mueve el primer ataque menos de un minuto -- así que esta entrada por sí sola **no** fue lo que produjo la franja de ~13-15 min. Esa franja viene del repliegue a ciegas de la entrada anterior.
- **Alcance**: ``soundrts/worldplayercomputer.py``, ``soundrts/tests/test_ai_plan_rng_decoupled.py``, ``soundrts/tests/test_ai_jl1_attack_attribution.py``.

**Añadido: dos bancos de pruebas sin interfaz**

- **Cambio**: ``bench_ai_features.py`` ejecuta una partida real sin interfaz (controlador SDL dummy, sin ventana de juego) y mide lo que hacen realmente las tres nuevas funciones de la IA: cuántos pedidos de cola extra se hacen y cómo se reparten entre los edificios de producción; cuántos objetivos de recolección usan los trabajadores y cuál es el más grande; y el número de bases principales a lo largo del tiempo. ``--ab`` ejecuta la misma IA dos veces, una con la multcola desactivada, para medir lo que vale la multcola. ``bench_jl1_sweep.py`` recorre las semillas de ``res/multi/jl1.txt`` e informa del minuto en que la IA intermedia saca por primera vez su ejército de su base, con y sin que sus aldeanos exploren; ``--old-rng`` restituye el comportamiento previo a la corrección para poder reproducir el fallo a voluntad, ``--seed-list`` reproduce una lista explícita de semillas y ``--force-branch`` fija la rama de apertura (``very_early_rush`` / ``early_rush`` / ``rush`` / ``phase2``) para poder responder a la pregunta "¿es la propia rama la causa principal del retraso?".
- **Alcance**: ``bench_ai_features.py``, ``bench_jl1_sweep.py``.

**Añadido: el documento de arquitectura del código de red con reversión**

- **Cambio**: ``_NET_ROLLBACK_PLAN.md`` recoge los costes de instantánea medidos que justificaron el diseño por capas, el plan de instantáneas por capas, la estrategia de compatibilidad, el desglose por fases y la lista de riesgos.
- **Alcance**: ``_NET_ROLLBACK_PLAN.md``.

**Añadido: pruebas de regresión para esta versión**

- **Alcance**: ``soundrts/tests/test_net_protocol.py``, ``soundrts/tests/test_net_input_stream_server.py``, ``soundrts/tests/test_net_rollback.py``, ``soundrts/tests/test_net_rollback_session.py``, ``soundrts/tests/test_net_rollback_spectator.py``, ``soundrts/tests/test_net_rollback_wiring.py``, ``soundrts/tests/test_net_rollback_live.py``, ``soundrts/tests/test_ai_economy_scheduling.py``, ``soundrts/tests/test_ai_jl1_blind_attack.py``, ``soundrts/tests/test_ai_plan_rng_decoupled.py``, ``soundrts/tests/test_ai_jl1_attack_attribution.py``.

1.5.1.8
-------

**Corregido: las unidades de asedio no mostraban «desplegándose» durante un ataque forzado**

- **Problema**: con un trebuchet, un ataque forzado (``ctrl`` + retroceso) despliega primero la unidad y luego dispara, pero la interfaz nunca mencionaba el despliegue: ni «desplegándose» ni ningún estado en la barra de progreso. Solo al pulsar «desplegar» en el menú de comandos aparecía esa información.
- **Causa**: pulsar «desplegar» encola una orden ``unpack``, así que la interfaz sabe que la unidad se está desplegando leyendo la cola de órdenes. El despliegue automático del ataque forzado ocurre dentro de ``soundrts/combat/attack_action.py`` (``ensure_unpacked``); la cola de órdenes sólo contiene el ataque, así que la interfaz no tenía forma de saberlo.
- **Corregido**: la interfaz lee ahora directamente el estado de asedio de la unidad (``_siege_mode``), de modo que muestra y anuncia **desplegándose** (``siege_unpacking``) tanto si la transición la inició una orden manual como si la inició un ataque. Se conectaron tres puntos de visualización: el resumen hablado de órdenes (``orders_txt``), la línea de estado del panel de selección de abajo a la izquierda y la fila de «estados especiales» de la pantalla de atributos.
- **Sin molestar**: el estado se anuncia **sólo cuando el jugador consulta la unidad** (por ejemplo, al controlar un trebuchet con el atajo se dice «controlas el trebuchet 1 en a1, desplegándose»). El plegado y el despliegue ya no anuncian nada por sí solos al comenzar, y su finalización ya no dice «plegado» / «desplegado».
- **Sin duplicados**: cuando la cola de órdenes ya contiene la orden pack / unpack correspondiente, «plegándose» / «desplegándose» ya no va seguido de un repetido «plegar» / «desplegar».
- **Ámbito**: ``soundrts/clientgameentity/base.py``, ``soundrts/clientgameentity/properties.py``, ``soundrts/clientgameentity/events.py``, ``soundrts/clientgame/game_hud.py``, ``soundrts/attributes/unit_detail.py``, ``soundrts/tests/test_siege_forced_attack_unpack_status.py``.

**Añadido: la velocidad de recolección del panel de atributos sigue a las tecnologías**

- **Problema**: las tecnologías del campamento minero y del aserradero (Gold Mining, Stone Mining, Double Bit Axe, etc. del mod de AoE2) sí funcionaban, pero el panel de atributos del aldeano siempre mostraba el valor estático del archivo de reglas. Investigar Gold Mining realmente hace que el aldeano sea ~15% más rápido extrayendo oro, y sin embargo la pantalla seguía anunciando 0,38 por segundo, así que el jugador no podía saber si la tecnología surtía efecto.
- **Mejora**: el panel de atributos muestra ahora la velocidad de recolección **efectiva**. Tras Gold Mining la fila de la mina de oro pasa a 0,44 por segundo, y tras Double Bit Axe la fila de la madera pasa a 0,47 por segundo; sin tecnología se sigue mostrando el valor original. La simulación en vivo y el panel de atributos comparten ahora una única implementación de resolución de bonificaciones (``soundrts/gather_rate.py``), de modo que la pantalla ya no puede apartarse de la velocidad real. El aviso por atajo también indica la velocidad efectiva.
- **Corregido además**: las bonificaciones de recolección escritas con un **nombre de recurso** (``gold`` / ``wood`` / ``food`` / ``stone``) nunca surtían efecto: el motor sólo las buscaba por ranura de recurso (``resource1``) y por tipo de depósito (``goldmine``). Por eso los etíopes con "50% más rápido el oro desde la Edad de la Castillo", los romanos con "5% más rápido en todo" y los sicilianos con "23% más rápido la comida" no llegaban a ninguna parte. Ahora estas bonificaciones sí funcionan.
- **Impulsado por reglas**: el motor ya no lleva codificados los nombres de los recursos. Un archivo de reglas declara cómo se llaman sus recursos con ``parameters resource_names resource1 gold resource2 wood resource3 food resource4 stone``, y el motor los resuelve a partir de esa declaración. Se admiten **ambas** formas: la **ranura de recurso** (``gather_time_resource1``) para todo un recurso (las tecnologías del campamento minero y del aserradero, el bonus romano de todo) y el **tipo de depósito** (``gather_time_goldmine``) para un depósito concreto (el bonus pastor de los britanos). Las tecnologías mineras y de aserradero del mod AoE2 pasaron a la forma de ranura de recurso, de modo que ya no nombran un único tipo de depósito.
- **Corregido: el panel de atributos no coincidía con la simulación**: las bonificaciones se buscaban en dos órdenes distintos — la simulación consultaba primero la ranura de recurso y el panel de atributos primero el tipo de depósito. Con el "5% más rápido en todo" de los romanos (``gather_time_resource1``) y la tecnología del campamento minero (``gather_time_resource1 -13%``) activas a la vez, cada lado elegía una bonificación **distinta**, así que la pantalla anunciaba una velocidad que el aldeano nunca alcanzaba. Ahora ambos comparten un único orden: **gana la clave más específica** (tipo de depósito → ranura de recurso → nombre de recurso → ``all``).
- **Corregido: una bonificación de tecnología y una de fase de civilización podían borrarse mutuamente**: ambas se guardaban en un único dict plano, así que la tecnología del campamento minero (``gather_time_resource1``) y el "50% más rápido en oro desde la Edad del Castillo" de los etíopes (``gather_time_resource1``) escribían la misma clave, y la que se aplicaba después borraba en silencio a la otra: la tecnología de minería de oro de un etíope dejaba de funcionar en la Edad del Castillo. Ahora las dos fuentes se guardan aparte y **ambas se aplican**: los porcentajes se multiplican (un -13% de la tecnología más un -50% de la civilización da -56,5% del tiempo). Cada fuente sigue eligiendo su propia clave más específica, así que una clave estrecha (``goldmine``) ya no oculta una amplia (``resource1``) de la otra fuente.
- **Alcance**: ``soundrts/gather_rate.py``, ``soundrts/worldunit/worldworker.py``, ``soundrts/attributes/gather_rate_display.py``, ``soundrts/attributes/gather_handler.py``, ``soundrts/worldmarket.py``, ``soundrts/definitions.py``, ``soundrts/worldphase.py``, ``soundrts/worldupgrade/attribute_effects.py``, ``mods/aoe2/rules.txt``, ``res/rules.txt``, ``soundrts/tests/test_gather_rate_dynamic_attributes.py``.

**Añadido: atacar rompe el sigilo (al estilo de AoE3)**

- **Problema**: el motor no tenía ninguna forma de obligar a una unidad oculta a delatarse. Una unidad invisible o camuflada podía atacar indefinidamente sin ser detectada nunca, de modo que el sigilo era siempre mejor que ser una unidad visible con las mismas estadísticas.
- **Mejora**: dos campos de reglas nuevos y el soporte del motor. ``reveal_stealth_on_attack 1`` (int, 0 por defecto) hace que una unidad oculta se descubra al atacar, y ``stealth_reveal_time N`` (segundos con escala de precisión, 3 por defecto) indica cuánto tiempo permanece descubierta (``0`` = para siempre). La revelación se dispara con ataques cuerpo a cuerpo, a distancia y de carga, y volver a atacar mientras está descubierta renueva el temporizador. Mientras la ventana está abierta, los ``is_invisible`` / ``is_cloaked`` / ``is_cloakable`` de la unidad se sobrescriben a nivel de instancia, así que es visible para todos y un ocultador cercano no puede volver a esconderla; al cerrarse la ventana se restaura el estado natural. Este es el comportamiento del espía / del ninja / del acechador de jaguar de Age of Empires III.
- **Alcance**: ``soundrts/definitions.py``, ``soundrts/worldentity.py``, ``soundrts/world/world_game.py``, ``soundrts/combat/attack_action.py``, ``soundrts/combat/damage_effects.py``, ``soundrts/tests/test_stealth_reveal_on_attack.py``.

**Añadido: el Caballero No-Muerto, una unidad que se descubre al atacar**

- **Problema**: el juego base no tenía ninguna unidad que mostrara el nuevo mecanismo, así que la función nunca podía verse en acción.
- **Mejora**: una nueva ``undead_knight`` en ``res/rules.txt``: un caballero invisible de la era imperial que entrena el necrópolis (20 de comida / 20 de oro, 55 de vida, 8 de daño cuerpo a cuerpo). Es invisible mientras descansa y queda descubierto 3 segundos después de cada ataque, así que puede golpear desde las sombras pero tiene que retirarse antes del siguiente. Se le añadió la definición de estilo y el título TTS en los 13 idiomas.
- **Alcance**: ``res/rules.txt``, ``res/ui/style.txt``, ``res/ui*/tts.txt``, ``soundrts/tests/test_res_undead_knight.py``.

**Corregido: solo el aldeano Burgundy puede mejorarse a Militia Flamenca**

- **Problema**: el mod de AoE2 ponía ``can_upgrade_to flemish_militia`` en la clase base compartida ``peasant``, así que toda civilización cuyo aldeano heredase de ella -- los vietnamitas incluidos -- ofrecía una mejora manual a Militia Flamenca, aunque la Revolución Flamenca es una investigación Burgundy.
- **Mejora**: la línea de mejora se movió de ``peasant`` a ``burgundian_villager``. La investigación sigue transformando a los aldeanos Burgundy como manda DE, y las otras 41 civilizaciones ya no ven el botón.
- **Alcance**: ``mods/aoe2/rules.txt``, ``soundrts/tests/test_aoe2_flemish_militia_upgrade.py``.

**Corregido: el castillo Magyar ofrecía una tecnología que no existe**

- **Problema**: el Castillo Magyar listaba una tecnología llamada ``mercenaries`` en su lista ``can_research``, pero no existe ningún ``def mercenaries`` en las reglas. Seleccionar esa entrada en el menú de tecnologías reventaba con ``AttributeError: 'NoneType' object has no attribute 'cost'``.
- **Mejora**: se elimina el nombre colgante, y una prueba nueva exige que toda tecnología que ofrece un edificio resuelva a una clase de reglas real.
- **Alcance**: ``mods/aoe2/rules.txt``, ``soundrts/tests/test_aoe2_castle_research_defs_exist.py``.

**Corregido: las unidades y tecnologías de DE que no se anunciaban**

- **Problema**: once unidades y tecnologías de AoE2 DE estaban definidas en las reglas pero no tenían entrada en el archivo de estilo, así que no tenían ni título ni atajo, y la voz nunca las anunciaba.
- **Mejora**: se añadieron las definiciones de estilo que faltaban (``ordonnance_companies``, ``cranequins``, ``pirotechnia``, ``mounted_crossbowman``, ``heavy_mounted_crossbowman``, ``flemish_militia``, ``flaming_camel``, ``warrior_priest``, ``dragon_ship``, ``savar``, ``bulgarian_mill``) junto con sus anuncios TTS en el rango de ID 9122-9131, para los 13 idiomas.
- **Alcance**: ``mods/aoe2/ui/style.txt``, ``mods/aoe2/ui*/tts.txt``, ``soundrts/tests/test_aoe2_de_unit_announcements.py``.

**Corregido: la IA ahora destruye las bases enemigas ocultas**

- **Problema**: en crazyMod la computadora barría todas las unidades visibles pero nunca atacaba la incubadora camuflada del jugador, y la partida se bloqueaba.
- **Mejora**: cuatro capas hacen accesible la base oculta. Se recluta un detector móvil (``is_a_detector`` / ``detection_range``) que barre los recuadros sospechosos, y su orden sobrevive al ``cancel_all_orders()`` de la rutina de combate habitual. Una unidad detectada una vez permanece en la memoria del propietario del detector, así que se puede seguir atacando después de que el detector se haya ido. Al mejorar un edificio camuflado, las notas de edificio oculto se re-vinculan a la nueva entidad. Y el ataque va ligado al identificador de la unidad, así que no se pierde cuando la percepción camuflada parpadea.
- **Alcance**: ``soundrts/worldplayercomputer.py``, ``soundrts/world/world_game.py``, ``soundrts/worldplayerbase/base.py``, ``soundrts/worldplayerbase/perception.py``, ``soundrts/worldplayerbase/perception_fast.pyx``, ``soundrts/combat/targeting.py``, ``soundrts/combat/combat_fast.pyx``, ``soundrts/worldroom.py``.

**Corregido: la IA de AoE2 jl3 nunca llegaba a la edad feudal**

- **Problema**: en el mapa AoE2 jl3 las tres IA intermedias nunca atacaban: el clic de 500 de comida para la edad feudal se colaba más allá de los 24 minutos. Varios defectos independientes se sumaban. La petición de recolección oscilaba entre la pasada de comida y la de madera, así que ninguno de los dos recursos llegaba a acumularse. La granja nunca se construía porque el molino que necesita no es productor de comida por sí mismo. El coste de replantación se cargaba contra la reserva del próximo edificio de producción, lo que clavaba a cada leñador en los árboles. Y el planificador de oro sólo veía edificios como sumideros de oro, así que nadie minaba, mientras 4 milicianos + 8 arqueros necesitan 440 de oro.
- **Mejora**: la comprobación de "ya está recolectando X" conoce ahora el tope de cada recurso, una cuadrilla llena se omite de entrada, un trabajador que lleva carga nunca se reasigna, y un trabajador que ya recolecta del mismo objetivo conserva su orden en curso. El molino se levanta ahora antes que la granja. La replantación cuenta como demanda y no como reserva, y cualquier reserva positiva cuenta. El planificador de oro valora también a los soldados de la línea de recolección.
- **Alcance**: ``soundrts/worldplayercomputer.py``, ``soundrts/tests/test_ai_aoe2_jl3_no_wood_food_pingpong.py``, ``soundrts/tests/test_aoe2_farm_is_not_a_warehouse.py``.

**Corregido: el explorador de res jl1 oscilaba para siempre entre dos recuadros**

- **Problema**: el explorador de la IA consultaba ``player.strictly_observed_squares`` -- los recuadros vistos *en este fotograma* -- en lugar del acumulado ``strictly_observed_before_squares``, así que volvía a elegir el mismo recuadro una y otra vez. El primer descubrimiento en jl1 ocurría entre 8m07s y 16m59s en lugar de unos 3m32s uniformes.
- **Mejora**: el explorador usa ahora el conjunto acumulado monótono. Las unidades de la edad de castillo pasan también a su propia ola, de modo que la primera ola militar ya no queda bloqueada detrás de ellas.
- **Alcance**: ``soundrts/worldunit/worldcreature.py``, ``res/ai.txt``, ``mods/aoe2/ai.txt``, ``soundrts/tests/test_ai_res_jl1_attack_timing.py``, ``soundrts/tests/test_ai_aoe2_dark_age_eco.py``.

**Corregido: el informe de estado de la unidad no listaba las tecnologías de effect_bonus_targets**

- **Problema**: una tecnología cuyo alcance está definido por ``effect_bonus_targets`` (el Collar de Caballo / Arado Pesado / Rotación de Cultivos de AoE2, cuyo objetivo es ``farm``) se aplica a la unidad objetivo aunque la unidad no repita la tecnología en ``can_use_tech``. El informe de estado (tecla ``v``) sólo listaba las tecnologías clásicas de ``can_use`` / ``can_use_tech``, así que la granja nunca mencionaba el Collar de Caballo después de que el molino lo hubiera investigado.
- **Mejora**: el informe de estado lista ahora también las tecnologías investigadas cuyas filas de efecto filtrado nombran el tipo de esta unidad. La vía clásica sigue siendo la autorizada, una tecnología nunca se lista dos veces y se conserva el orden de investigación.
- **Alcance**: ``soundrts/worldunit/world_attributes.py``, ``soundrts/worldupgrade/effect_bonus_parse.py``, ``soundrts/tests/test_effect_bonus_targets_status_report.py``.

**Corregido: la reconstrucción del espectador compartía las cachés de percepción y de decisión de IA con la partida en vivo**

- **Problema**: una partida en vivo y una reconstrucción de espectador se ejecutan en paralelo en el mismo proceso y reparten los *mismos* identificadores de jugador y de unidad. Las cachés de percepción y la caché de decisión de IA eran atributos de clase indexados por esos identificadores, así que los dos mundos leían el estado del otro y sus simulaciones divergían: en un mundo una unidad decidió atacar, en el otro la misma clave de caché retornaba pronto y la unidad nunca eligió objetivo; y un valor de amenaza cacheado hacía que un mundo atacara donde el otro huía.
- **Mejora**: las cachés de percepción pasan a la instancia del mundo, accesibles mediante el nuevo ``PerceptionCachesMixin``, y la caché de decisión de IA vive también en el mundo (el atributo de clase queda sólo como respaldo para los stubs de prueba sin mundo). Un espectador puro nunca combate ni tiene unidades, así que ya no lee ``.menace`` de nadie.
- **Alcance**: ``soundrts/worldplayerbase/perception_caches.py``, ``soundrts/worldplayerbase/perception.py``, ``soundrts/worldplayerbase/perception_fast.pyx``, ``soundrts/worldplayerbase/base.py``, ``soundrts/world/world_core.py``, ``soundrts/worldunit/world_ai_decision.py``.

**Corregido: el juego no salía de la partida inmediatamente al perder**

- **Problema**: al ser derrotado no se salía de inmediato: la partida esperaba a que se recitara toda la cola de voz (más de 30 alertas de combate en cola) antes de que apareciera la pantalla de estadísticas.
- **Mejora**: los mensajes de voz pendientes se descartan sin pronunciarse (``Voice.discard_pending()``), así que el rezago pasivo de combate no retrasa la transición; el aviso de derrota se sigue pronunciando sincrónicamente. El aviso de "progreso guardado" usa la biblioteca de voz principal, que sobrevive al desmontaje.
- **Alcance**: ``soundrts/lib/voice.py``, ``soundrts/clientgame/game_interface_base.py``, ``soundrts/clientgame/game_resources.py``.

**Rendimiento: el camino crítico, rondas 4 a 7**

- **Problema**: el perfil de cw1 de 40 minutos seguía señalando las mismas funciones una y otra vez.
- **Mejora**: ocho cambios dirigidos. Los valores por defecto de los atributos del camino crítico se declaran en la clase base ``Entity`` en lugar de buscarlos con ``getattr``. Los edificios de aura del mundo se mantienen en un registro en vez de recorrer todas las unidades de todos los jugadores (1,2e8 llamadas en una partida). El ``Exit`` pareja se guarda directamente y la comprobación de bloqueo hace cortocircuito cuando ninguno de los dos lados tiene bloqueadores (44M y 56,4M de llamadas en la misma partida). La comprobación de bloqueadores y la heurística del A* se inlinean en lugar de pasar por un cierre y una lambda (240M + 82M + 55,6M de llamadas). La vista de cuadrícula fusiona su memorización de tamaño de icono e inlinea sus auxiliares de una sola línea. Y las fuentes Cython generadas se regeneran, de modo que el C versionado coincide con el ``.pyx`` versionado.
- **Alcance**: ``soundrts/worldentity.py``, ``soundrts/world_aura.py``, ``soundrts/worldexit.py``, ``soundrts/worldroom.py``, ``soundrts/clientgamegridview.py``, ``soundrts/clientgame/game_navigation.py``, ``soundrts/worldplayerbase/base.py``, ``soundrts/worldplayerbase/perception.py``, ``soundrts/worldplayerbase/resources.py``, ``soundrts/worldplayercomputer.py``, ``soundrts/worldunit/world_ai_decision.py``, ``soundrts/worldunit/world_attributes.py``, ``soundrts/worldunit/world_status_update.py``, ``soundrts/worldunit/worldcreature.py``, ``soundrts/world/world_ecs.py``, ``soundrts/world_formation.py``, ``soundrts/combat/damage_calculation.py``, ``PERF_ROUND7_SUMMARY.md``.

**Mapa: el ejército solo-computadora de z5 fue reequilibrado**

- **Cambio**: el jugador computadora en z5 recibe ahora un inventario real de asedio y magia en lugar de cinco caballeros y cuatro dragones, y el jugador humano empieza con una máquina voladora junto al ejército inicial.
- **Alcance**: ``res/multi/z5.txt``.

**Añadido: el mecanismo de sigilo está documentado en la guía de modificación**

- **Problema**: la guía de modificación nunca mencionaba el subsistema de sigilo, así que los modders no tenían forma de enterarse de ``is_invisible``, ``is_cloakable``, ``is_a_cloaker``, ``cloaking_range``, ``is_a_detector`` o ``detection_range``, y menos aún del nuevo mecanismo de ruptura de sigilo al atacar.
- **Mejora**: los cinco idiomas (``en``, ``zh``, ``es``, ``it``, ``pt-BR``) de ``doc_src/src/*/mod/modding.rst`` recibieron una nueva sección *stealth* que explica todo el subsistema -- ``is_invisible``, ``is_cloakable``, ``is_a_cloaker`` con ``cloaking_range``, ``is_a_detector`` con ``detection_range`` -- y el nuevo mecanismo de ruptura de sigilo al atacar con ``reveal_stealth_on_attack`` y ``stealth_reveal_time``, con un ejemplo de espía.
- **Alcance**: ``doc_src/src/*/mod/modding.rst``.

**Añadido: los campos de sigilo ahora se anuncian en la pantalla de atributos**

- **Problema**: La pantalla de atributos leía ``mp.CLOAKING_RANGE`` y ``mp.DETECTION_RANGE``, pero ninguna de esas dos constantes estaba definida en ``msgparts.py``. El ``AttributeError`` resultante lo tragaba el ``try/except`` que rodea cada paso de los atributos, así que el alcance de camuflaje y el alcance de detección nunca se anunciaban: ni en una unidad que se camufla, ni en un detector.
- **Mejora**: El subsistema de sigilo ya tiene sitio en la pantalla de atributos. ``cloaking_range`` y ``detection_range`` se anuncian sólo para las unidades que realmente los tienen, y también se anuncian los nuevos campos de ruptura de sigilo: ``reveal_stealth_on_attack`` (sí / no) y ``stealth_reveal_time`` (los segundos que la unidad permanece descubierta; «expuesto en permanencia» para ``0``). Las filas sólo aparecen en unidades que están ocultas o que rompen su sigilo, así que las unidades normales no se ensucian. Los 13 idiomas de la interfaz recibieron las cinco nuevas entradas de TTS (5869-5873).
- **Alcance**: ``soundrts/msgparts.py``, ``soundrts/attributes/basic_attributes.py``, ``soundrts/attributes/display_interface.py``, ``res/ui*/tts.txt``, ``soundrts/tests/test_stealth_attributes_ui.py``.

**Añadido: pruebas de regresión para esta versión**

- **Alcance**: ``soundrts/tests/test_changelog_1518.py``, ``soundrts/tests/test_stealth_reveal_on_attack.py``, ``soundrts/tests/test_res_undead_knight.py``, ``soundrts/tests/test_aoe2_flemish_militia_upgrade.py``, ``soundrts/tests/test_aoe2_castle_research_defs_exist.py``, ``soundrts/tests/test_aoe2_de_unit_announcements.py``, ``soundrts/tests/test_ai_hidden_enemy_detector.py``, ``soundrts/tests/test_ai_gather_target_determinism.py``, ``soundrts/tests/test_ai_stalled_plan_fallback.py``, ``soundrts/tests/test_ai_aoe2_jl3_no_wood_food_pingpong.py``, ``soundrts/tests/test_aoe2_farm_is_not_a_warehouse.py``, ``soundrts/tests/test_ai_res_jl1_attack_timing.py``, ``soundrts/tests/test_ai_aoe2_dark_age_eco.py``, ``soundrts/tests/test_effect_bonus_targets_status_report.py``, ``soundrts/tests/test_defeat_immediate_stats_exit.py``, ``soundrts/tests/test_end_game_voice_flush.py``, ``soundrts/tests/test_resume_saved_voice_notice.py``, ``soundrts/tests/test_incremental_buckets.py``.

1.5.1.7
-------

**Cambio: las descripciones de las 42 civilizaciones usan ahora el texto oficial de AoE2 DE**

- **Problema**: las descripciones de civilización en ``mods/aoe2/ui*/tts.txt`` (unidad única, tecnologías únicas, bonuses de civilización, bonus de equipo) eran copias escritas a mano que se habían separado de DE: a algunas civilizaciones les faltaban sus tecnologías únicas, otras listaban unidades de la era AoE1, y las cifras y la redacción no coincidían con el texto oficial.
- **Mejora**: una nueva canalización de datos de referencia oficiales de DE (``_build_de_civ_data.py`` y ``_build_de_civ_names.py``) extrae las descripciones directamente de las tablas de cadenas oficiales de DE (``_de_strings/``) y de los árboles tecnológicos oficiales de cada civilización (``_de_trees/``), y las trece variantes de idioma que se distribuyen (``ui.txt`` más ``ui-be/cs/de/es/fr/it/pl/pt-BR/ru/sk/vi/zh.txt``) se reescriben con el texto de DE. ``_gen_civ_intros.py`` las regenera y ``_verify_de_civs.py`` las comprueba una a una (0 problemas en los 13 idiomas). Las tablas de cadenas y los árboles provienen del conjunto de datos SiegeEngineers/aoe2techtree y se incluyen en el repositorio, de modo que la canalización es reproducible desde una clonación limpia.
- **Alcance**: ``mods/aoe2/ui*/tts.txt``, ``_build_de_civ_data.py``, ``_build_de_civ_names.py``, ``_gen_civ_intros.py``, ``_verify_de_civs.py``, ``_de_strings/``, ``_de_trees/``, ``_de_civ_data.json``, ``_de_civ_names.json``, ``_ut_canonical.json``, ``soundrts/tests/test_aoe2_civ_intro_de_alignment.py``, ``soundrts/tests/test_aoe2_civ_intro_i18n.py``.

**Añadido: las unidades y tecnologías únicas de DE que las descripciones prometían y que no existían**

- **Problema**: las descripciones de civilización anunciaban un conjunto de unidades y tecnologías que el archivo de reglas no definía en absoluto: la Houfnice bohemia (``houfnice`` -- en DE es una mejora del cañón de bombardeo en el taller de asedio, no una unidad aparte), el Misionero español (``missionary`` -- un monje montado sin versión de élite y sin inventario), los Fereters armenios (``fereters``), los colmillos de colmillo jemer, las balistas rumanas, la thalassocracy y elforced levy malayos, el Guerrero Karambit malayo y muchos más. La tabla de referencia además contenía tecnologías de AoE1 e inventadas (``boiling_oil``, ``mahouts``, ``atikulu``, ``obsidian_arrows``, ``el_dorado``, ``frontier_defense``, ``fogarasi_mercenaries``) mientras faltaban las reales de DE (``citadels``, ``kamandaran``, ``atheism``, ``hulche_javelineers``, ``holcans``, ``grand_trunk_road``, ``recurve_bow``).
- **Mejora**: se definen todas las unidades y tecnologías únicas de DE que faltaban con sus datos de DE, y se añade para cada una la definición de estilo correspondiente en ``mods/aoe2/ui/style.txt`` (sin definición de estilo no hay título ni atajo). Se eliminan las entradas inventadas y se añaden las reales de DE.
- **Alcance**: ``mods/aoe2/rules.txt``, ``mods/aoe2/ui/style.txt``, ``soundrts/tests/test_aoe2_14_civs_full_uu_ut.py``, ``soundrts/tests/test_aoe2_tech_effect_engine.py``.

**Corregido: ``can_use_tech`` declarado en varias líneas era sobrescrito por la última**

- **Problema**: ``can_use_tech`` era una propiedad de lista de cadenas simple, así que varias declaraciones sobre la misma unidad se sobrescribían en vez de acumularse: con las tecnologías propias de la civilización en una línea y la línea de mejoras genérica en otra, la primera línea se perdía en silencio, y el miliciaba perdía ``bagains``, ``forced_levy`` y ``first_crusade``.
- **Mejora**: ``can_use_tech`` pasa a ser una propiedad de lista de cadenas aditiva, de modo que varias líneas de declaración se combinan.
- **Alcance**: ``soundrts/definitions.py``.

**Corregido: las filas de efecto de Citadels se descartaban en silencio y el tiempo de entrenamiento de la Houfnice nunca se leía**

- **Problema**: ambos eran pérdida silenciosa de datos: el cargador de reglas avisaba y luego descartaba los datos problemáticos. La fila de Citadels ``effect bonus mdg_vs siege_ram capped_ram battering_ram 3`` nombraba tres objetivos en una sola fila, pero ``effect bonus <stat> <target> <value>`` admite exactamente un objetivo por fila, así que el analizador no podía saber dónde terminaba la bonificación y descartaba la fila entera; además el castillo ataca a distancia (``rdg 11``, ``mdg 0``), así que una fila ``mdg`` nunca habría surtido efecto aunque se hubiera analizado. El ``train_time`` de la Houfnice nunca se registró como propiedad de reglas, así que también se descartó y la unidad se entrenaba en sus 140 s de *investigación* en lugar de los 56 s de DE.
- **Mejora**: las filas de Citadels son ahora ``rdg`` / ``rdg_vs`` con un objetivo cada una (una sola clave ``battering_ram`` cubre toda la línea de arietes, porque la búsqueda recorre la cadena ``expanded_is_a``), y el "recibe -25% de daño adicional" de DE se modela como armadura (mdf + rdf), la misma convención que ya usaba el bonus siciliano. ``train_time`` se declara ahora en la clase base ``Creature`` y se registra como propiedad de precisión, así que la Houfnice se entrena en los 56 s de DE mientras las demás unidades siguen recurriendo a la duración de su línea.
- **Alcance**: ``mods/aoe2/rules.txt``, ``soundrts/definitions.py``, ``soundrts/worldunit/worldcreature.py``, ``soundrts/world_build_rules.py``, ``soundrts/tests/test_aoe2_rules_load_warnings.py``.

**Añadido: los bonus de equipo de AoE2 DE ahora se aplican de verdad**

- **Problema**: un bonus de equipo de DE se aplica al jugador *y a todos sus aliados*, pero en el motor estos bonuses faltaban o eran incorrectos.
- **Mejora**: siete campos de reglas nuevos con el soporte de motor correspondiente: las reparaciones de edificios cuestan -25% (georgianos, ``team_repair_cost_pct``), los edificios militares salvo los castillos dan +5 de población (eslavos, ``team_military_building_pop``), los puestos avanzados no cuestan piedra (etíopes, ``team_free_stone_buildings``), se empieza con una llama gratis (incas, ``team_start_free_llama``), las reliquias también generan comida (burgundios, ``team_relic_food``), las reliquias son visibles al inicio (birmanos, ``team_relic_visible``), los arqueros montados y las unidades de pólvora se entrenan un 25% más rápido (magiares y turcos, ``team_train_speed_pct``). Cada helper toma el valor *más fuerte* entre el jugador y sus aliados (un descuento negativo cuenta como el más negativo), de modo que ningún descuento se pierde al tener varios aliados.
- **Alcance**: ``mods/aoe2/rules.txt``, ``soundrts/definitions.py``, ``soundrts/world_civ_bonuses.py``, ``soundrts/worldplayerbase/base.py``, ``soundrts/worlditem.py``, ``soundrts/worldorders/base.py``, ``soundrts/worldorders/production.py``, ``soundrts/worldunit/world_attributes.py``, ``soundrts/tests/test_aoe2_team_bonuses_alignment.py``.

**Corregido: los efectos ``can_train`` filtraban sus nombres de objetivo como unidades entrenables**

- **Problema**: los objetivos de filtro de una fila ``effect bonus can_train ...`` aparecían en el menú de producción como si fueran unidades entrenables; al mismo tiempo, cada unidad coincidente añadía otra copia de la misma entrada ``research_cost_tech_discount``, y los duplicados se multiplicaban al calcular el coste de investigación (75 de comida se convertían en unas 4x). El almacenamiento de la sobrescritura de ``can_train`` además tenía un fallo con ``None``.
- **Mejora**: los nombres de objetivo ya no se filtran al menú de producción, solo se conserva una copia de cada entrada de coste de investigación y el almacenamiento de la sobrescritura trata explícitamente el caso ``None``.
- **Alcance**: ``soundrts/worldupgrade/effect_bonus_parse.py``, ``soundrts/worldupgrade/attribute_effects.py``, ``soundrts/world_build_rules.py``.

**Corregido: las unidades desbloqueadas por una investigación no se integraban en el edificio anfitrión**

- **Problema**: una unidad desbloqueada por una investigación solo existía en la sobrescritura, y la fusión la filtraba contra la lista base de entrenamiento del edificio, de modo que el desbloqueo se descartaba en silencio: el Huskarl de la Anarquía de los godos y el Sargento de la Primera Cruzada de los sicilianos no se podían entrenar en absoluto.
- **Mejora**: la fusión ahora incorpora también las claves propias de la sobrescritura a la lista de entrenamiento.
- **Alcance**: ``soundrts/world_build_rules.py``.

**Corregido: el porcentaje de recompensa de comercio se inflaba 250x**

- **Problema**: ``trade_reward_bonus_pct`` era una propiedad de precisión, así que se multiplicaba por 1000 al cargarse: el valor 25 de las reglas se convertía en 25000, y la liquidación del mercado (``amount * (1 + bonus / 100)``) pagaba 250x de más.
- **Mejora**: el campo vuelve a ser un porcentaje en bruto (25 significa +25%), pasa a las propiedades enteras y sigue siendo una estadística válida de ``effect bonus`` / ``on_phase``.
- **Alcance**: ``soundrts/definitions.py``, ``mods/aoe2/rules.txt``.

**Cambio: los nombres de las tecnologías en chino se alinean con la tabla de cadenas de DE**

- **Problema**: los nombres de las tecnologías en chino estaban copiados a mano y no coincidían con la tabla de cadenas oficial de DE, de modo que quien siguiera una guía oficial no encontraba la tecnología.
- **Mejora**: los nombres chinos se corrigen uno a uno contra la tabla de cadenas oficial de DE.
- **Alcance**: ``mods/aoe2/ui-zh/tts.txt``.

**Corregido: los iconos de las unidades únicas y la clase de unidad del Monaspa eran incorrectos**

- **Problema**: varias unidades únicas apuntaban al icono equivocado, y el Monaspa estaba declarado como una clase de unidad equivocada.
- **Mejora**: los iconos y la clase de unidad se corrigen según los datos de DE.
- **Alcance**: ``mods/aoe2/ui/style.txt``, ``mods/aoe2/rules.txt``.

**Corregido: las tecnologías del molino solo alcanzaban a las granjas construidas después**

- **Problema**: el Collar de Caballo, el Arado Pesado y la Rotación de Cultivos solo aumentaban la capacidad de comida de las granjas construidas *después* de la investigación, mientras que AoE2:DE otorga a las granjas ya existentes una cantidad de comida menor y proporcional.
- **Mejora**: al completar la tecnología ahora se refrescan las granjas que el jugador ya posee: una granja llena obtiene la bonificación completa, una parcialmente vacía obtiene la bonificación reducida que prescribe DE, y la capacidad de la granja (``resource_volume_max``) y el rendimiento de la resiembra se mantienen sincronizados.
- **Alcance**: ``soundrts/worldupgrade/base.py``, ``soundrts/world_build_rules.py``, ``soundrts/world_extractor.py``, ``soundrts/tests/test_aoe2_farm_food_retroactive.py``.

**Añadido: el Donjon siciliano**

- **Problema**: la descripción siciliana prometía un Donjon construible en la Edad Oscura que sustituía la línea de torres de vigilancia, pero el juego ofrecía la línea de torres.
- **Mejora**: un nuevo ``donjon`` (2x2, construible desde la Edad Oscura, 625 PV, 175 piedra, entrena Sargento / Lancero / Piquero / Alabardero, investiga Primera Cruzada / Cota de malla / Sargento de élite / Fortificaciones); los aldeanos sicilianos construyen el Donjon y ya no construyen la línea de torres. El PV y la armadura por edad del Donjon usan deltas *fijos* (625 / 1250 / 1500 / 2250), porque una fila de porcentaje se multiplica entre edades. Además, las bonificaciones por edad ahora llegan también a los edificios (un edificio no tiene instancias de arma ni armadura, así que su ``update_weapons()`` / ``update_armors()`` retornaba antes y la bonificación se perdía).
- **Alcance**: ``mods/aoe2/rules.txt``, ``mods/aoe2/ui/style.txt``, ``mods/aoe2/ui*/tts.txt``, ``soundrts/worldphase.py``, ``soundrts/attributes/utils.py``, ``soundrts/tests/test_aoe2_sicilians_donjon.py``.

**Añadido: los nueve edificios únicos / regionales de DE que faltaban y un aura de edificio dirigido por datos**

- **Problema**: nueve edificios únicos / regionales de DE faltaban por completo: el ``krepost`` búlgaro, el ``caravanserai`` persa y el hindustani, el ``folwark`` polaco, el ``mule_cart`` armenio y georgiano, la ``fortified_church`` armenia y georgiana, y el ``settlement`` inca. Sin ellos esas civilizaciones no tenían ni su edificio económico propio ni las relaciones de sustitución de DE.
- **Mejora**: se implementan los nueve con los datos de DE: el Krepost es una fortificación similar al castillo con guarnición de 20 unidades que entrena al Konnik y la Pólvora de Schnecke; el Folwark hereda el Molino (``is_a mill``), el Carro de Mula hereda el Campamento de leñadores y la Mina, la Iglesia Fortificada hereda el Monasterio, y el Asentamiento hereda el Molino, el Campamento de leñadores y la Mina: la herencia múltiple mantiene funcionando requisitos como "necesita molino" (la Granja, el Mercado, las tecnologías agrícolas) a lo largo de la cadena ``expanded_is_a``. El aura del Caravasarai es **dirigido por datos**: el nuevo ``soundrts/world_aura.py`` lee los cinco campos de reglas ``aura_radius``, ``aura_heal_level``, ``aura_heal_cd``, ``aura_speed_bonus_pct`` y ``aura_target_types``, y se engancha en las rutas de movimiento, de recursos y de actualización de estado, de modo que el texto oficial de DE "cura y aumenta la velocidad de los carros mercantes en un radio de 8 casillas" son datos de reglas y no lógica codificada en el motor.
- **Alcance**: ``mods/aoe2/rules.txt``, ``mods/aoe2/ui/style.txt``, ``mods/aoe2/ui*/tts.txt``, ``soundrts/world_aura.py``, ``soundrts/definitions.py``, ``soundrts/worldunit/worldcreature.py``, ``soundrts/worldunit/world_movement.py``, ``soundrts/worldplayerbase/resources.py``, ``soundrts/worldunit/world_status_update.py``, ``soundrts/tests/test_aoe2_unique_buildings_alignment.py``.

**Corregido: la línea de mejora del Elefante Acorazado no estaba conectada**

- **Problema**: el Elefante Acorazado hindustani declaraba ``can_upgrade_to elite_armored_elephant``, pero la forma de élite no llevaba ni ``line_upgrade 1`` ni ``no_auto_upgrade 1``, así que investigarla no desbloqueaba ninguna casilla de entrenamiento, no transformaba los elefantes en el campo ni reasignaba las órdenes de producción en cola.
- **Mejora**: la forma de élite lleva ahora ``line_upgrade 1`` y ``no_auto_upgrade 1``; al completarse la investigación, ``apply_unit_line_upgrade`` desbloquea la casilla, transforma las unidades vivas de esa línea y reescribe las órdenes de producción en cola. Siguiendo el árbol tecnológico de DE, el Elefante Acorazado es una unidad del taller de asedio y no del castillo: el castillo conserva solo el Ghulam, el Trebuchet y la Pólvora de Schnecke.
- **Alcance**: ``mods/aoe2/rules.txt``, ``soundrts/world_build_rules.py``, ``soundrts/worldorders/production.py``, ``soundrts/worldplayerbase/resources.py``.

**Cambio: la lista de objetivos de una fila de efecto filtrada es ahora su única autorización**

- **Problema**: una fila con ``effect_bonus_targets`` tenía dos nociones independientes de "alcance": la unidad enumeraba la tecnología en ``can_use_tech`` o coincidía con la lista de objetivos de la fila. Ambas debían mantenerse en sincronía a mano, y en cuanto se desincronizaban el efecto o no se aplicaba o se filtraba a otras unidades: la Anarquía de los godos nombraba la clase base ``barracks`` en su lista de objetivos (el ancestro de los 41 cuarteles de las civilizaciones), así que una bonificación pensada para el cuartel godo alcanzaba a todos.
- **Mejora**: la lista de objetivos de una fila filtrada es ahora la única definición de su alcance: una unidad que coincide con ella disfruta del efecto sin tener que repetir la tecnología en ``can_use_tech``. Es exactamente el comportamiento que ya tenían las filas de coste filtradas. La capa de mejoras, la agregación de coste / población / tiempo de la capa de órdenes, el panel de atributos y la navegación por teclado comparten ahora los mismos helpers de autorización, así que la lista de tecnologías del panel y la lista alcanzable por teclado siguen alineadas.
- **Alcance**: ``soundrts/worldupgrade/effect_bonus_parse.py``, ``soundrts/worldupgrade/base.py``, ``soundrts/worldorders/base.py``, ``soundrts/attributes/utils.py``, ``soundrts/attributes/equipment_abilities.py``, ``soundrts/attributes/key_bindings.py``, ``soundrts/worldunit/world_attributes.py``, ``soundrts/tests/test_effect_bonus_self_authorize.py``, ``soundrts/tests/test_effect_bonus_target_redundancy.py``.

**Añadido: tests de regresión de esta versión**

- **Alcance**: ``soundrts/tests/test_aoe2_civ_intro_de_alignment.py``, ``soundrts/tests/test_aoe2_civ_intro_i18n.py``, ``soundrts/tests/test_aoe2_rules_de_alignment.py``, ``soundrts/tests/test_aoe2_rules_load_warnings.py``, ``soundrts/tests/test_aoe2_team_bonuses_alignment.py``, ``soundrts/tests/test_aoe2_sicilians_donjon.py``, ``soundrts/tests/test_aoe2_unique_buildings_alignment.py``, ``soundrts/tests/test_aoe2_unique_unit_marker_alignment.py``, ``soundrts/tests/test_aoe2_conscription_target_alignment.py``, ``soundrts/tests/test_aoe2_mounted_crossbowman.py``, ``soundrts/tests/test_aoe2_goth_anarchy_huskarl.py``, ``soundrts/tests/test_aoe2_farm_food_retroactive.py``, ``soundrts/tests/test_effect_bonus_self_authorize.py``, ``soundrts/tests/test_effect_bonus_target_redundancy.py``.


1.5.1.6
-------

**Corregido: los edificios de las civs de AoE2 añadidos más tarde no tenían título ni atajo de teclado**

- **Problema**: ``rules.txt`` da a cada civ su propio edificio contenedor (``barracks roman_barracks``) y su propia piel de unidad (``knight japanese_knight``), pero ``mods/aoe2/ui/style.txt`` sólo tenía definiciones de estilo para ``britons``..``turks``. Un contenedor sin definición de estilo no hereda nada, así que no tenía título hablado (el edificio mudo) ni ranura de teclado (los atajos W / de soldado nunca llegaban a él): el bug reportado era que el cuartel de los Romanos (骡马) no se anunciaba al pulsar W.
- **Mejora**: añadir ``def <contenedor>`` + ``is_a <base semántico>`` para los 142 contenedores de civ que faltaban, de modo que el nombre genérico del edificio y la ranura de atajo se hereden de la base.
- **Alcance**: ``mods/aoe2/ui/style.txt`` (142 definiciones de estilo nuevas), ``soundrts/tests/test_aoe2_civ_building_shell_titles.py`` (8 tests de regresión que auditan cada contenedor de civ de la tabla de razas).

**Corregido: los módulos de test se filtraban entre sí el estado de mod / mapa / campaña**

- **Problema**: varios módulos de test cambiaban el gestor global de recursos a otro mod y no lo restauraban: ``test_aoe2_age_rewards.py`` y ``test_faction_age_cost_discounts.py`` dejaron ``config.mods = "aoe2"`` puesto, mientras que ``test_build_rules.py`` cargaba además el mod de StarCraft con su mapa (tres tests) y dejaba ambos activos. Más tarde, un fixture que usaba ``config.mods`` como base de restauración dejó las reglas de AoE2 cargadas durante el resto de la sesión, así que todos los módulos posteriores leyeron las reglas equivocadas: fallaron 28 tests de ``test_bridge_terrain.py`` y compañía.
- **Mejora**: cada test que filtraba estado restaura ahora lo que cambió (``try/finally``), y el fixture ``_isolate_resource_mods`` de ``conftest`` restaura además ``config.mods``, la capa de mapa y la de campaña como red de seguridad para los módulos restantes que cambian de mod.
- **Alcance**: ``soundrts/tests/conftest.py``, ``soundrts/tests/test_aoe2_age_rewards.py``, ``soundrts/tests/test_build_rules.py``, ``soundrts/tests/test_faction_age_cost_discounts.py``.

**Corregido: los efectos de coste / tiempo con filtro de unidad se filtraban a todas las unidades**

- **Problema**: un efecto de coste con un filtro ``effect_bonus_targets`` se incorporaba a las bonificaciones de nivel de jugador, así que un descuento o una reducción de tiempo de entrenamiento pensado para un único tipo de unidad (por ejemplo ``scorpion``) se aplicaba también a todas las unidades del jugador.
- **Mejora**: los efectos de coste con filtro se guardan ahora por separado junto con su propia lista de objetivos, y la capa de órdenes los contrasta con el tipo de unidad antes de que surtan efecto. Los efectos sin filtro siguen funcionando como bonificaciones para todo el jugador.
- **Alcance**: ``soundrts/worldupgrade/base.py``, ``soundrts/worldupgrade/cost_effects.py``, ``soundrts/worldorders/base.py``, ``soundrts/worldorders/production.py``.

**Corregido: de un efecto de tecnología con varias filas sólo se aplicaba la primera**

- **Problema**: la clave de deduplicación era sólo ``"<tecnología>:<nivel>"``. Una tecnología puede declarar varias filas ``effect`` (por ejemplo ``magyar_raid`` tiene una fila ``kill_resource_vs`` *y* una fila ``time_cost``), de modo que la primera fila marcaba la clave y todas las siguientes se omitían en silencio: los efectos de varias filas perdían todas menos la primera.
- **Mejora**: la clave es ahora ``"<tecnología>:<nivel>:<índice de fila>"``, así que cada fila se aplica exactamente una vez.
- **Alcance**: ``soundrts/worldupgrade/base.py``.

**Añadido: los aliados de un italiano pueden entrenar el Condottiero**

- **Problema**: los italianos sólo tenían ``race_grants_team_free_unit``, que dejaba el Condottiero gratis para cualquier aliado, pero el Cuartel de un aliado no ofrecía la unidad en absoluto, así que la bonificación de equipo no amounted a nada.
- **Mejora**: un nuevo campo de regla ``team_share_train <unidad> <edificio…>`` (una fila por línea) lo leen ``world_civ_bonuses.team_share_train_entries`` y lo ofrece ``world_build_rules.effective_can_train``: un jugador aliado de un italiano puede entrenar el Condottiero en su propio Cuartel (Edad Imperial), y además le sale gratis.
- **Alcance**: ``soundrts/definitions.py``, ``soundrts/world_civ_bonuses.py``, ``soundrts/world_build_rules.py``.

**Corregido: la bonificación de velocidad de construcción de la raza nunca se aplicaba**

- **Problema**: el campo de raza ``build_speed_pct N`` (AoE2 DE: Romanos +5%, Españoles +30%) no lo leía el motor. ``Building.time_cost`` lee ``player.build_speed_pct``, pero nadie asignaba ese atributo, así que toda la bonificación de raza era un no-op.
- **Mejora**: el jugador lee ahora el ``build_speed_pct`` de su raza al crearse y lo guarda en ``player.build_speed_pct``; las razas sin ese campo conservan el valor neutro 0.
- **Alcance**: ``soundrts/worldplayerbase/base.py``.

**Cambiado: los Romanos quedan alineados con AoE2 DE (Return of Rome)**

- **Problema**: el árbol tecnológico romano, las estadísticas de sus unidades y sus bonificaciones de civ no coincidían con DE: el Cuartel no tenía la unidad avanzada, varios edificios ofrecían tecnologías que DE no da a los Romanos, el Campamento de Arqueros no tenía Ballesta, el Castillo no tenía Centurión, y las bonificaciones de civ eran una variante obsoleta de "todos los edificios -15% de madera".
- **Mejora**: todo el árbol romano se rehace con los datos de DE. Cuartel: ``militia -> man_at_arms -> long_swordsman -> legionary`` -- el Legionario es una unidad de Cuartel de Edad Imperial que sustituye a Espadón y Campeón, así que los Romanos no tienen ninguno de los dos -- más ``pikeman`` y ``halberdier``. Campamento de Arqueros: ``aoe_archer -> crossbowman``, ``skirmisher -> elite_skirmisher``, ``cavalry_archer -> heavy_cavalry_archer``. Establos: ``scout_cavalry -> light_cavalry -> aoe_knight -> cavalier``. Castillo: ``centurion`` (Edad del Castillo) y ``elite_centurion`` (Edad Imperial, se investiga), ``trebuchet``, ``conscription``, ``sappers``, ``spies``. Dos tecnologías únicas: ``ballistas`` (Edad del Castillo: los Escorpiones atacan un 33% más rápido, línea de galeras +2 de ataque) y ``comitatenses`` (Edad Imperial: la línea de Milicia, la de Caballo y los Centuriones se entrenan un 50% más rápido). Se añaden ``centurion`` (85 de oro, 75 de comida, 24s) y ``elite_centurion`` (900 de oro, 1100 de comida, 60s de investigación); ``legionary`` hereda ahora de ``long_swordsman`` para que le apliquen el coste y el tiempo de entrenamiento de la línea. Las bonificaciones de civ también se reescriben según DE: recogida y construcción un 5% más rápidas, doble efecto de las mejoras de armadura del Herrero sobre la infantería, -50% de oro para los Escorpiones, +1/+1 de armadura para la línea de galeras, y una bonificación de equipo que reduce en 1 el alcance mínimo del Escorpión.
- **Alcance**: ``mods/aoe2/rules.txt`` (árbol romano, ``centurion`` / ``elite_centurion`` / ``legionary``, ``ballistas`` / ``comitatenses``, bonificaciones de civ y de equipo), ``mods/aoe2/ui/style.txt``, ``mods/aoe2/ui*/tts.txt`` (13 idiomas).

**Cambiado: el Konnik de DE sustituye al inexistente "Baluarte"**

- **Problema**: el mod definía una unidad ``bulwark`` que no existe en AoE2, mientras que el ``konnik`` real de DE estaba definido como arquero montado: ninguno de los dos coincidía con el original.
- **Mejora**: ``bulwark`` / ``elite_bulwark`` se eliminan y se sustituyen por el Konnik de caballería pesada de DE: 70 de oro, 60 de comida, 16s, 100 de vida, 12 de ataque, 2 de armadura, velocidad 1.35; el Konnik Superior se investiga en el Castillo (750 de oro, 1000 de comida, 70s). Que el Konnik siga combatiendo como infantería al caer no está modelado. El Castillo búlgaro ahora entrena e investiga al Konnik.
- **Alcance**: ``mods/aoe2/rules.txt``, ``mods/aoe2/ai.txt``, ``mods/aoe2/ui/style.txt``, ``mods/aoe2/ui*/tts.txt`` (13 idiomas).

**Añadido: los Indostanos reciben el Ghulam**

- **Problema**: los Indostanos no tenían ninguna unidad única propia.
- **Mejora**: se añaden ``ghulam`` (infantería de lanza anti-arquero: 45 de oro, 30 de comida, 12s, se entrena en el Castillo, +5 contra arqueros, +2 contra edificios normales) y ``elite_ghulam`` (investigación en el Castillo en Edad Imperial: 575 de oro, 950 de comida, 45s, +6 contra arqueros). Conforme a DE (Dynasties of India) se elimina de los Indostanos la línea de Arquero de Elefante -- es una unidad regional sólo de los Bengalíes, Dravidianos y Gújares -- y el Establo ofrece ahora ``imperial_camel_rider``.
- **Alcance**: ``mods/aoe2/rules.txt``, ``mods/aoe2/ui/style.txt``, ``mods/aoe2/ui*/tts.txt`` (13 idiomas).

**Cambiado: el Kamayuk y el Slinguero incas quedan alineados con DE**

- **Problema**: el Kamayuk y el Slinguero tenían estadísticas, coste y lugar de desbloqueo equivocados: el Kamayuk era una unidad de Edad del Castillo en el Campamento de Arqueros, y el Slinguero era un arquero de Edad del Castillo en el Castillo.
- **Mejora**: el Kamayuk tiene ahora los valores de DE (30 de oro, 70 de comida, 10s, 70 de vida, 7 de ataque, +8 contra caballería, +6 contra camellos, +20 contra elefantes de guerra), se entrena en el Castillo e investiga ``elite_kamayuk`` en Edad Imperial (500 de oro, 900 de comida, 45s). El Slinguero (``slinger``) pasó a ser la unidad única del Campamento de Arqueros (25 de madera, 50 de comida, 25s, +4 contra infantería, +1 contra lanceros, +4 contra monjes, +3 contra asedio) y conserva su alcance mínimo de 2, que le impide atacar cuerpo a cuerpo.
- **Alcance**: ``mods/aoe2/rules.txt``, ``mods/aoe2/ui/style.txt``, ``mods/aoe2/ui*/tts.txt`` (13 idiomas).

**Corregido: el Condottiero italiano tenía estadísticas erróneas**

- **Problema**: el ataque del Condottiero (``condottiero``) era 12 en vez de los 10 de DE, y sólo tenía daño extra contra los mosqueteros: nada contra cañones, órganos ni edificios.
- **Mejora**: ahora se usan los valores de DE: 35 de oro, 50 de comida, 18s, 80 de vida, 10 de ataque, 1 de armadura cuerpo a cuerpo; +10 contra mosqueteros, cañones de bombardeo, galeones con cañón y órganos, y +2 contra edificios normales. El Condottiero no tiene versión superior. El Cuartel italiano puede entrenarlo.
- **Alcance**: ``mods/aoe2/rules.txt``.

**Añadido: el Dromón lo ofrecen los astilleros de Return of Rome**

- **Problema**: el ``dromon`` estaba definido pero ninguna civ podía entrenarlo en un astillero, y sus estadísticas no quadtaban.
- **Mejora**: el Dromón se rehace con los datos de DE (150 de oro, 175 de madera, 65s, Edad Imperial, 125 de vida, 8 de ataque, 1 de armadura cuerpo a cuerpo, 6 perforante, alcance 12, alcance mínimo 3: un barco de demolición de largo alcance contra edificios que no puede atacar de cerca) y se completan sus daños extra contra unidades de asedio, murallas, puertas y castillos. Los astilleros armenio, bizantino, gótico, hun y romano ya lo entrenan.
- **Alcance**: ``mods/aoe2/rules.txt``.

**Corregido: las ranuras de edificio de los sarracenos apuntaban a clases base inexistentes**

- **Problema**: la raza sarracena definía sus ranuras de Cuartel, Campamento de Arqueros, Establo, Herrero, Universidad, Taller, Astillero y Monasterio como ``aoe_barracks`` / ``aoe_archery`` / ``aoe_stables`` / ``aoe_blacksmith`` / ``aoe_university`` / ``aoe_workshop`` / ``aoe_dock`` / ``aoe_monastery``, pero ninguna de esas clases existe en ``rules.txt``. La cadena de herencia estaba rota, así que esos edificios no heredaban ningún atributo de su clase base.
- **Mejora**: todos apuntan ahora a las clases base reales (``barracks`` / ``archery_range`` / ``stables`` / ``blacksmith`` / ``university`` / ``workshop`` / ``shipyard`` / ``monastery``), igual que el resto de civs.
- **Alcance**: ``mods/aoe2/rules.txt``.

**Añadido: tests de regresión para las nuevas unidades de civ, el árbol romano y el motor de efectos de tecnología**

- **Problema**: las unidades únicas y tecnologías recién añadidas (Konnik, Condottiero, Kamayuk, Slinguero, Ghulam, Dromón, todo el árbol romano, las dos tecnologías únicas romanas, los efectos de coste con filtro y los efectos de tecnología de varias filas) no tenían ninguna cobertura de regresión.
- **Mejora**: cuatro módulos de test nuevos -- ``test_aoe2_civ_unique_units_alignment.py`` (36 tests), ``test_aoe2_romans_alignment.py`` (47 tests), ``test_aoe2_tech_effect_engine.py`` (15 tests) y ``test_aoe2_civ_building_shell_titles.py`` (8 tests).
- **Alcance**: ``soundrts/tests/test_aoe2_civ_unique_units_alignment.py``, ``soundrts/tests/test_aoe2_romans_alignment.py``, ``soundrts/tests/test_aoe2_tech_effect_engine.py``, ``soundrts/tests/test_aoe2_civ_building_shell_titles.py``.


1.5.1.5
-------

**Añadido: colocación de objetos con cantidad delante en los mapas (``<cantidad> <objeto> <casillas…>``)**

- **Problema**: el analizador de mapas sólo entendía ``<objeto> [cantidad] <casillas…>``: la cantidad tenía que ir *entre* el tipo de objeto y las coordenadas. Colocar un mismo tipo de objeto en varias casillas resultaba incómodo de leer, y la forma con la cantidad delante que un cartógrafo escribiría de forma natural no se reconocía en absoluto: una línea como ``4 joan_relic a1 b1 d2`` se tomaba como una orden llamada ``4``, registraba ``unknown command: 4`` y no colocaba nada en el mapa.
- **Mejora**: añadir ``expand_item_qty_first()`` en ``soundrts/lib/map_tokens.py``, junto al ya existente ``expand_deposit_plurals()`` (que hace el mismo tipo de reescritura para ``goldmines`` → ``goldmine``). Reescribe cualquier línea de la forma ``<número> <tipo_de_objeto> <resto…>`` a la forma nativa del motor ``<tipo_de_objeto> <número> <resto…>`` antes de analizarla, de modo que la rama de objetos existente la gestiona sin cambios. Cada casilla indicada recibe esa cantidad, así que ``4 joan_relic a1 b1 d2`` coloca 4 reliquias en a1, 4 en b1 y 4 en d2. Los nombres de los tipos de objeto se leen de ``rules`` en tiempo de ejecución (``item_names()``, el mismo enfoque que ``deposit_plural_names()``) en lugar de estar codificados, porque varían según el mod y la campaña: la campaña Joan of Arc define ``joan_relic``, ``mods/aoe2/rules.txt`` define ``relic`` y ``res/rules.txt`` define ``treasure_chest`` / ``gold_pile`` / ``gold_coin``. Ambos órdenes siguen siendo válidos y pueden mezclarse en un mismo mapa; la cantidad aún puede omitirse por completo (un objeto por casilla). Sólo se reescriben las líneas que empiezan por un número inmediatamente seguido de un nombre de objeto conocido, de modo que ninguna línea de un mapa existente puede ser capturada (un barrido de ``mods/`` no encontró ninguna colisión de este tipo).
- **Alcance**: ``soundrts/lib/map_tokens.py`` (nuevos ``item_names()`` + ``expand_item_qty_first()``), ``soundrts/world/world_map.py`` (``_parse_map`` llama a la reescritura justo después de ``expand_deposit_plurals``), ``soundrts/tests/test_player_start.py`` (5 pruebas de regresión: corrección de la reescritura, que el orden nativo no se reescriba dos veces, cantidad por casilla, cantidad-delante ≡ orden nativo, y que al omitir la cantidad siga habiendo uno por casilla).

**Corregido: límite de capacidad ``space`` de las unidades de AoE2 (completa el cambio de 1.5.0.5)**

- **Problema**: la versión 1.5.0.5 anunció que las líneas ``space`` de las unidades se comentarían en ``mods/aoe2/rules.txt`` y en ``res/rules.txt``, para que los ejércitos grandes pudieran apilarse en una casilla. El ``res/rules.txt`` original sí se actualizó como se prometió, pero ``mods/aoe2/rules.txt`` no: allí las 73 líneas ``space`` seguían activas. Como el ``space`` de una unidad es una capacidad *abstracta* por alianza (el presupuesto es ``square_width``), un ejército grande de AoE2 podía ver rechazada la entrada en una casilla que debería ocupar, y el límite de entrenamiento ``_max_train_count_for_square_space`` podía silenciosamente capping cuántos unidades podía producir un edificio.
- **Mejora**: comentar las 73 líneas ``space`` de ``mods/aoe2/rules.txt`` como ``;space``, exactamente como especificó 1.5.0.5. Un ``space`` omitido sigue valiendo ``0`` (sin ocupación abstracta), así que la restricción queda desactivada para el mod de AoE2 pero sigue disponible para cualquier mod que la quiera — descomentar una línea restaura el límite para esa unidad. **La colisión física y las ranuras de formación no cambian**; esto solo desactiva la capacidad abstracta por alianza. La prueba de auditoría ``test_changelog_15.py::test_aoe2_and_res_rules_comment_out_unit_space`` ahora pasa para ambos ficheros de reglas.
- **Alcance**: ``mods/aoe2/rules.txt`` (73 líneas ``space`` → ``;space``), ``soundrts/tests/test_changelog_15.py`` (la prueba de auditoría existente pasa).

**Corregido: ``monk`` / ``missionary`` anunciaban un ataque a distancia inexistente**

- **Problema**: ambas unidades tienen ``rdg 0`` (sin arma a distancia), pero las reglas seguían fijando ``rdg_cd 1.6`` / ``rdg_range 9`` (y ``rdg_range 7`` para el missionary). La pantalla de atributos mostraba por ello líneas engañosas de "cooldown de distancia 1.6 / alcance 9" en una unidad que no puede disparar, y la IA trataba a los monjes como unidades a distancia. Los valores del missionary además anulaban los que heredaba de ``is_a monk``, sin ningún propósito.
- **Mejora**: fijar ``rdg_cd 0`` / ``rdg_range 0`` en ``monk`` y ``missionary``. Sus operaciones "a distancia" se rigen por sus propios cooldowns y alcances (``a_conversion`` con ``time_cost 6``; ``heal_*`` con ``heal_cd 0.4`` y ``effect_range 9`` / ``heal_range 8``), que no se ven afectados.
- **Alcance**: ``mods/aoe2/rules.txt`` (``def monk`` y ``def missionary``).

**Corregido: edificios no transportistas mostraban atributos de transporte**

- **Problema**: ``passenger_attack_types`` se asignaba a la clase base compartida ``Building`` en vez de a cada clase, así que los edificios que no lo definen — ``mining_camp``, ``lumbermill``, ``mill``, ``market``, ``house`` — lo heredaban por el MRO del último edificio procesado (normalmente ``aoe_castle``). La pantalla de atributos de una mina mostraba por ello las "unidades atacables del contenedor: archer_unit, peasant" del centro de la ciudad.
- **Mejora**: dos capas. La causa raíz está en ``CreatureAttributes.interpret``: un ``passenger_attack_types`` definido explícitamente ahora se escribe en el diccionario ``d`` de la propia clase en vez de en ``cls = Building``, de modo que la copia por clase vía ``type(name, (base,), v)`` es su propietaria. Como refuerzo, la capa de presentación (``DisplayInterface._add_transport_container_attributes``) ahora retorna antes de tiempo salvo que la unidad tenga realmente ``transport_capacity > 0``. Los contenedores de transporte reales (centro de la ciudad, castillo, torre de vigilancia) siguen mostrando los atributos.
- **Alcance**: ``soundrts/worldunit/world_attributes.py`` (causa raíz), ``soundrts/attributes/display_interface.py`` (guarda de presentación), ``soundrts/tests/test_transport_attributes_screen.py`` (2 pruebas de regresión: los edificios no transportistas no muestran nada, los transportes reales siguen mostrándolo todo).

**Corregido: una ranura de computadora con una unidad sin resolver se trataba como ranura de fauna**

- **Problema**: ``computer_start_is_wildlife_only()`` recopilaba las clases de unidad resolubles de una ranura ``computer_only`` y devolvía ``all(...)``. Cuando la clase de unidad de la rancha seguía siendo un token de cadena sin resolver (como ``npc_dauphin`` / ``npc_baudricourt`` en la campaña), la lista recopilada quedaba vacía — y ``all([])`` es ``True`` en Python. La ranura se clasificaba por tanto como fauna, se saltaba ``init_alliance``, su alianza se quedaba en ``None`` y ``relation_to`` seguía devolviendo "neutral" o "enemy" — la ranura nunca podía recibir ``accept_from ally``.
- **Mejora**: una lista ``unit_classes`` vacía se trata ahora explícitamente como "no es una ranura de fauna confirmada" y devuelve ``False``, de modo que ``populate_map`` tome la ruta normal de ``alliance = "ai"``.
- **Alcance**: ``soundrts/worldplayerbase/base.py``.

**Corregido: el cálculo de amenaza enemiga (menace) podía fallar con un jugador sin inicializar**

- **Problema**: el cálculo de menace recorría ``p.units`` de cada jugador enemigo. En algunos caminos un ``Player`` enemigo aún no tenía sus unidades inicializadas, así que faltaba el atributo y el bucle lanzaba una excepción.
- **Mejora**: usar ``getattr(p, "units", None) or ()`` — la misma forma defensiva ya usada en ``worldplayercomputer.py``.
- **Alcance**: ``soundrts/worldplayerbase/perception.py``.

**Cambiado: las campañas de AoE2 reequilibradas y retituladas según las misiones de DE**

- **Joan of Arc**: los títulos de los capítulos 8802–8807 usan ahora los nombres oficiales de misión de AoE2 DE (An Unlikely Messiah, The Maid of Orleans, The Cleansing of the Loire, The Rising, The Siege of Paris, A Perfect Martyr) en los 13 idiomas de interfaz; el capítulo 4 recuperó el título de misión que le faltaba, ``8805`` (The Rising), en lugar de recurrir al número de capítulo. Las tres líneas de colocación de ``joan_relic`` usan ahora el orden nativo del motor ``<objeto> <cantidad> <casillas…>``.
- **William Wallace**: recursos iniciales reajustados por capítulo (3: 100/200/500/0, 4: 250/200/450/200, 5: 500/400/500/400, 6: 500/500/500/500, 7: 200/200/800/200) para que cada lección se pueda jugar y el capítulo de la Edad del Castillo pueda permitirse su castillo. El capítulo 5 ahora también se gana al destruir la torre de vigilancia inglesa, y los capítulos 5 y 7 declaran su victoria explícitamente junto al objetivo completado.
- **Alcance**: ``mods/aoe2/single/Joan of Arc/4.txt``; ``mods/aoe2/single/Joan of Arc/ui*/tts.txt`` (13 idiomas); ``mods/aoe2/single/William Wallace/{3,4,5,6,7}.txt``.

**Corregido: el objetivo principal 2 del capítulo 5 de Juana de Arc era una frase de cut_scene, no una misión**

- **Problema**: ``mods/aoe2/single/Joan of Arc/5.txt`` declaraba ``(add_objective 2 8830)``, pero el identificador de texto ``8830`` es la línea de **cut_scene del capítulo 1** («El Delfín lee la carta y cae de rodillas. Francia resurgirá. La guerra por el reino ha comenzado de verdad, y Juana cabalga a su cabeza.»). La lista de objetivos de F9 mostraba por tanto un fragmento de narración en lugar de un objetivo completable. La causa raíz era una colisión de identificadores: ``8830`` contenía originalmente el texto del objetivo del capítulo 5 y más tarde pasó a ser una línea de cut_scene mediante ``_tools/update_ch1_tts.py``, mientras ``5.txt`` seguía haciendo referencia a él.
- **Mejora**: las descripciones de objetivos tienen ahora identificadores propios y nunca se comparten con los diálogos de cut_scene. Los tres objetivos del capítulo 5 usan ``8856``-``8858`` («Toma Meung-sur-Loire» / «Toma Beaugency» / «Toma Jallains»), que corresponden a las tres ciudades-puente inglesas que el capítulo pide atacar; los antiguos objetivos 1 y 3 usaban ``8829`` / ``8831``, que describen otro conjunto de metas («Destruir el puesto avanzado inglés en el bajo Loira» / «Destruir cada torre y castillo inglés») y no coincidían con el juego real. Los identificadores de objetivo del capítulo 2 (``8839`` / ``8853``-``8855``) se añadieron además a **los 13 idiomas de interfaz**: antes solo existían en ``ui-zh/tts.txt``, de modo que los jugadores de los demás idiomas leían los objetivos del capítulo 2 en el texto de reserva en inglés.
- **Alcance**: ``mods/aoe2/single/Joan of Arc/5.txt`` (identificadores de objetivo cambiados a 8856-8858), ``mods/aoe2/single/Joan of Arc/ui*/tts.txt`` (texto de objetivo añadido para 13 idiomas), ``soundrts/tests/test_joan_objective_tts_ids.py`` (nuevas pruebas de regresión).

**Corregido: un tenedor neutral ya no inicia la cuenta atrás de victoria**

- **Problema**: tras entregar las tres reliquias a la catedral de Reims, el jugador de computadora neutral (`Neutral 1`) acababa con todos los objetos de victoria, así que el motor lo tomaba por el bando ganador y anunciaba "ha comenzado la cuenta atrás de victoria de Neutral 1, quedan 16 minutos y 40 segundos". Los neutrales de mapa y las computadoras de disparador de campaña no son participantes de la partida y no deben ganar por recoger objetos de victoria.
- **Mejora**: `soundrts/world_inventory_victory.py` incorpora `_holder_can_win` , que `controlling_team` consulta ahora para cada tenedor antes de declarar un ganador: los jugadores neutrales (`neutral`), los NPC de campaña (`is_campaign_npc`) y los jugadores no humanos de los mapas de campaña quedan excluidos. Los rivales controlados por computadora en mapas normales no se ven afectados, de modo que la victoria por reliquias de AoE2 sigue funcionando allí.
- **Alcance**: `soundrts/world_inventory_victory.py` (nueva `_holder_can_win` , `controlling_team` corregido), `soundrts/tests/test_inventory_victory.py` (nuevas pruebas de regresión).

**Añadido: progreso dinámico en los objetivos de misión (`0/3` → `1/3` → `3/3`)**

- **Problema**: los objetivos eran una única descripción estática, sin forma de mostrar que ya se había completado una parte. El objetivo 1 del capítulo 4 de Juana de Arc es "Entrega las tres reliquias en la catedral de Reims"; al pulsar F9 sólo se veía la frase, sin saber cuántas reliquias se habían entregado ya.
- **Mejora**: el motor ahora busca el disparador de finalización que hay detrás de un objetivo, reconoce las condiciones **de conteo** y las evalúa en vivo, añadiendo el progreso como fragmento de texto literal tras la descripción del objetivo. Las tres condiciones de conteo reconocidas son `npc_has_items` , `has_item` y `has_brought_item` ; un objetivo obtiene su display de progreso en cuanto la acción de una condición de conteo contiene `objective_complete` . La locución por voz de F9 y el texto narrativo del HUD se actualizan al mismo tiempo, y el progreso no requiere cambios en ninguna tabla de localización estática. `Objective.progress` conserva además una entrada para fijar el progreso de forma explícita.
- **Alcance**: `soundrts/worldplayerbase/triggers.py` (nuevos `objective_progress` y `_counting_progress` ), `soundrts/objective_announce.py` (nuevo `objective_progress_parts` ), `soundrts/worldplayerbase/base.py` (el campo `Objective.progress` ), `soundrts/tests/test_objective_progress.py` (nuevas pruebas de regresión).

**Corregido: el capítulo 4 de Juana de Arc registraba dos objetivos inexistentes**

- **Problema**: `mods/aoe2/single/Joan of Arc/4.txt` declaraba `register_objective 1 2 3 4` , pero el capítulo sólo tiene dos objetivos principales, de modo que el 3 y el 4 sobrantes dejaban entradas vacías en la lista de objetivos.
- **Mejora**: la declaración pasa a ser `register_objective 1 2` , coincidiendo con los dos objetivos que realmente existen en el capítulo; también se corrigió en el mismo mapa una referencia `square_name` que apuntaba a un identificador de texto inexistente.
- **Alcance**: `mods/aoe2/single/Joan of Arc/4.txt` .

**Cambiado: los conjuntos de arquitectura de AoE2 por fin tienen sus propios colores**

- **Problema**: la pasada de arte en alta resolución de la línea 1.4.9 instaló el *mismo* sprite de prueba en cada directorio ``mods/aoe2/ui/map/<set>/`` y ``mods/aoe2/ui/icons/<set>/``, así que los ocho conjuntos de arquitectura DE (europeo occidental, europeo central, asiático oriental, mediterráneo, asiático central, sudeste asiático, mesoamericano, africano) se dibujaban de forma idéntica y las paletas de ``mods/aoe2/ui/architecture.txt`` no tenían ningún efecto visible. Cada jugador veía un único arte azul y gris, sin importar el conjunto que el mapa pidiera.
- **Mejora**: el arte instalado ahora se regradea por conjunto. Una nueva herramienta, ``tools/tint_aoe2_arch_sets.py``, gira el tono de los píxeles opacos hacia el color de acento del conjunto y ajusta ligeramente la saturación, de modo que cada conjunto de arquitectura se lee como su propio esquema de color, conservando el sombreado y el detalle del arte real de AoE2. Los tonos objetivo de los ocho conjuntos se reparten por la rueda de color, y el resultado es reproducible: al volver a ejecutar la herramienta sobre el arte previo al regrado se obtiene exactamente el arte comprometido.
- **Alcance**: ``tools/tint_aoe2_arch_sets.py`` (herramienta nueva), ``mods/aoe2/ui/icons/<set>/*.png`` y ``mods/aoe2/ui/map/<set>/*.png`` (4496 archivos regradeados en los ocho conjuntos), ``soundrts/tests/test_aoe2_arch_set_art.py`` (nuevos tests de regresión: los ocho conjuntos ya no son idénticos píxel a píxel, y cada uno tiene su propio color dominante).


1.5.1.4
-------

**Añadido: campo de reglas ``research_cost_tech_discount`` (descuento de coste de investigación por tecnología y por slot)**

- **Problema**: en 1.5.1.3 el motor sólo tenía dos granularidades de coste de investigación: (1) ``research_cost_discount <phase> <pct>`` — descuento global por edad que afecta a **todas** las investigaciones (p. ej. Chinos feudal -5%); (2) ``research_cost_zero_slot <slot> <tech>…`` — anula el slot de recurso nombrado para las tecnologías nombradas (p. ej. tecnologías eco de Vietnamitas). Para expresar «Búlgaros: tecnologías de molino -50% de comida» (sólo ``horse_collar / heavy_plow / crop_rotation``, **sólo** el slot de comida 0, **no** madera/oro/piedra) había que usar un hack — escribir ``research_cost 0 -50% 0`` y re-envolver con ``can_train`` — algo enrevesado y poco amigable con las edades.
- **Mejora**: añadir un nuevo campo de reglas ``research_cost_tech_discount`` registrado como tupla de 4 ``(slot, pct, flat, [tech_names…])`` y apilado al final de ``apply_research_cost_modifiers``: por cada entrada cuyo ``tech_name`` (o cualquier padre ``is_a`` suyo) el jugador investigue, multiplica el coste en el ``slot`` nombrado por ``1 + pct`` (``-50%`` ⇒ ×0,5) y **luego** resta ``flat``; es aditivo con el ``research_cost_zero_slot`` existente. Formato: ``research_cost_tech_discount <slot> <pct> <flat> <tech>…``; puede aparecer en cualquier cadena ``on_phase``, en un ``def`` de ``upgrade``, o en un ``def <race>`` de civilización; ``pct`` acepta el estilo de cadena ``-33%`` (``pct * 100`` lo analiza ``effect_bonus_parse``). **No** colisiona con ``research_cost_discount`` (global por edad): ambos se aplican de forma independiente, el coste final es ``base × (1 + age_discount_pct) × (1 + tech_discount_pct) − zero_slot_value − tech_flat``.
- **Alcance**: ``soundrts/definitions.py`` (declaración del campo, opcional), ``soundrts/worldupgrade/effect_bonus_parse.py`` (lista ``_EXTRA_EFFECT_STATS`` + ruta de análisis ``is_effect_bonus_stat``), ``soundrts/worldupgrade/attribute_effects.py`` (``AttributeEffectsMixin`` analiza y escribe ``player.research_cost_tech_discount_entries``), ``soundrts/world_civ_bonuses.py`` (``apply_research_cost_modifiers`` consume las entradas); ``doc_src/src/zh/mod/modding.rst`` (se añadió la documentación del campo tras la tabla de campos ``on_phase`` + un ejemplo de ``def`` de Búlgaros); ``mods/aoe2/rules.txt`` (aterrizaje en el bloque ``def bulgarians``: ``on_phase dark_age research_cost_tech_discount 0 -50% 0 horse_collar heavy_plow crop_rotation``).

**Añadido: 14 civilizaciones más del AoE2 DE (Búlgaros → Romanos), completando el roster completo de DE de 42**

- **Problema**: en 1.5.1.3 ``mods/aoe2/rules.txt`` incluía 14 civilizaciones tardías del DE (Godos, Persas, Eslavos, Cumanos, Hunos, Coreanos, Mayas, Indostanos, Españoles, Magiares, Polacos, Italianos, Bohemios, Turcos), que sumadas a las 13 originales + Saracenos daban 28 civilizaciones; las 14 civilizaciones restantes del DE (Búlgaros, Lituanos, Tártaros, Bereberes, Etíopes, Jemer, Malayos, Birmanos, Borgoñones, Sicilianos, Armenios, Georgianos, Incas, Romanos) sólo tenían campos sueltos en ``res/rules.txt`` — sin bloques ``def`` completos, sin unidades únicas, sin tecnologías únicas, sin planes de IA. El bloque ``def`` de Saracenos estaba desde 1.5.1.0, pero ``mods/aoe2/ai.txt`` carecía de los 5 ``def`` de IA por dificultad, por lo que escoger Saracenos caía a la IA por defecto.
- **Mejora**: en ``mods/aoe2/rules.txt`` completar las 14 civilizaciones (Búlgaros / Lituanos / Tártaros / Bereberes / Etíopes / Jemer / Malayos / Birmanos / Borgoñones / Sicilianos / Armenios / Georgianos / Incas / Romanos) con bloques ``def`` completos (edificios / unidades / tecnologías / voz de facción) según el diseño DE: bonuses de ``on_phase`` (oscura / feudal / castillo / imperial / equipo), ``can_research``, ``can_train``, relaciones ``is_a``; el -50% de comida de los Molinos de los Búlgaros aterriza mediante el nuevo campo ``research_cost_tech_discount``. Sincronización de ``mods/aoe2/ai.txt``: (1) eliminar el duplicado muerto de 260 líneas de ``incas + romans`` al final; (2) añadir los 5 ``def`` de IA completos ``saracens_beginner / intermediate / advanced / expert / nightmare`` (estilo Britons, ``longbowman`` cambiado por ``mameluke``); (3) las 41 civilizaciones existentes × 5 dificultades = 205 ``def`` + los 5 ``def`` de Saracenos = 210 ``def`` todos presentes. El conjunto ``_VIL`` de ``soundrts/tests/test_aoe2_ai_get_aliases.py`` se amplía de 5 nombres de aldeano a 19 (cubriendo los 14 type-names de aldeano dedicado de las 21 civilizaciones de aldeano dedicado); el ``test_aoe2_ai_txt_dark_vil_targets_above_de_start`` que antes fallaba ahora pasa 10/10.
- **Alcance**: ``mods/aoe2/rules.txt`` (14 bloques ``def`` completos de civilización + aterrizaje de ``research_cost_tech_discount`` de Molinos de Búlgaros), ``mods/aoe2/ai.txt`` (eliminar duplicado de 260 líneas + añadir 5 dificultades de Saracenos), ``soundrts/tests/test_aoe2_ai_get_aliases.py`` (``_VIL`` 5→19), ``soundrts/world_civ_bonuses.py`` (``apply_research_cost_modifiers`` consume ``research_cost_tech_discount_entries``), ``soundrts/worldupgrade/attribute_effects.py`` (ruta de análisis), ``soundrts/worldupgrade/effect_bonus_parse.py`` (declaración de campo ``_EXTRA_EFFECT_STATS``), ``doc_src/src/zh/mod/modding.rst`` (documentación del campo ``research_cost_tech_discount`` + ejemplo de ``def`` de Búlgaros).

1.5.1.3
-------

**Añadido: 14 civilizaciones tardías del AoE2 Definitive Edition**

- **Problema**: las 14 civilizaciones añadidas más tarde al AoE2 DE (Godos, Persas, Eslavos, Cumanos, Hunos, Coreanos, Mayas, Indostanos, Españoles, Magiares, Polacos, Italianos, Bohemios, Turcos) sólo tenían campos sueltos en ``res/rules.txt`` en 1.5.1.2 — sin bloques ``def`` completos, sin árbol tecnológico, sin unidades únicas, sin tecnologías únicas, sin voz de facción. Quien las escogiera en campañas estilo DE o mapas aleatorios notaba inmediatamente unidades faltantes, tecnologías faltantes y voz en silencio.
- **Mejora**: en ``mods/aoe2/rules.txt`` se implementan por completo las 14 civilizaciones (38 bloques ``def``: 14 identidades de civilización + 9 defs compartidos de edificios/tecnologías) con todos los bonuses de ``on_phase`` (oscuro/feudal/castillo/imperial/equipo), ``can_research``, ``can_train``, ``is_a`` según el diseño de DE. Las unidades únicas (Huskarl, Elefante de Guerra, Boyardo, Kipchak, Tarkán, Carro de Guerra, Arquero de Plumas, Conquistador, Husár Magiar, Husár Alado, Ballestero Genovés, Carro Husita, Janízaros) viven en ``mods/aoe2/ui/style.txt`` como ``def <unit>`` + ``title 9014+``, totalmente alineadas con el diseño de las 13 civilizaciones originales «unidad + unidad elite compartiendo title 8000+». Los aldeanos adoptan el enfoque «``def <civ>_villager`` def independiente + ``title 8159`` etiqueta compartida de aldeano»: los ``def`` de las 14 civilizaciones dan a las referencias ``peasant <civ>_villager`` / ``on_phase`` de ``rules.txt`` su propio type_name, pero la locución usa uniformemente 8159 («aldeano»). ``mods/aoe2/ai.txt`` +2086 líneas cubre los planes de IA de las 14 civilizaciones (asignación de aldeanos, escuadrones militares, prioridades de investigación). Los 13 ``ui-xx/tts.txt`` reflejan las introducciones de las 14 civilizaciones (IDs 8700-8713) y las etiquetas compartidas de unidades únicas / elite (IDs 8334-8345).
- **Alcance**: ``mods/aoe2/rules.txt``, ``mods/aoe2/ai.txt``, ``mods/aoe2/ui/style.txt``, ``mods/aoe2/ui/tts.txt``, 13 ficheros ``mods/aoe2/ui-xx/tts.txt``.

**Añadido: 5 nuevos campos dirigidos por reglas (de extremo a extremo, del motor a la documentación de modding)**

- **Problema**: en 1.5.1.2 el motor no tenía un punto de entrada dirigido por reglas para estos 5 mecanismos de DE / tardíos: (1) Kipchak / Conquistador de DE estilo «disparar en movimiento»; (2) unidades de guardia de DE que contraatacan al detectar al enemigo (sin perseguir a través de casillas); (3) tecnología única de Cuman Mercenaries «construir un 2º Centro Urbano en la Edad Feudal»; (4) Huns Atheism «los relicarios nunca se pierden al destruirse el monasterio»; (5) bonificación de recompensas del carro comercial de DE (efectos de civilización porcentuales al estilo Silk Road).
- **Mejora**: 5 nuevos campos, todos siguiendo la cadena completa «declaración en ``definitions.py`` + consumidor en el motor + aterrizaje en ``mods/aoe2/rules.txt`` + sincronización en ``modding.rst``»:
    - ``can_fire_on_move`` (``int`` 0/1, por defecto 0): cuando una unidad a distancia en ``MoveAction`` se topa con un enemigo dentro de ``rdg_range``, **no** se detiene a apuntar; sigue cerrando la distancia mientras apunta automáticamente al hostil más cercano en rango. Implementado en ``world_movement.py`` (rama de colisión de movimiento) + ``worldaction.py`` (nuevo ``_fire_on_move_if_applicable``). Lo usan Kipchak / Conquistador de DE.
    - ``agro_on_sight`` (``int`` 0/1, por defecto 1, en un ``def`` de unidad): una unidad de guardia (``ai_mode == "guard"``) con ``formations 1`` que detecta a un enemigo toma ``_stand_ground_target()`` y luego ``_attack``, pero **no** persigue por su cuenta a través de casillas; se conserva el camino de contraataque ``last_attacker``. Lo usan Godos / Teutones de DE y otras civilizaciones de «mantenerse firmes al contacto». (Ya documentado en 1.5.0.x modding.rst; este lanzamiento sólo lo reutiliza.)
    - ``allow_extra_town_center`` (``int`` 0/N, por defecto 0, en un ``def`` de ``upgrade``): tras la investigación, ``Upgrade.upgrade_player`` incrementa ``player.town_center_max`` en N (por defecto 1). El futuro límite de construcción de CU lee ``player.town_center_max``; por defecto 1 (sin cambios). Lo usa Cuman Mercenaries de DE.
    - ``relic_loss_immunity`` (``int`` 0/1, por defecto 0, en un ``def`` de ``upgrade``): tras la investigación, ``Upgrade.upgrade_player`` pone ``player.relic_loss_immunity = 1``; el camino de pérdida por monasterio en ``world_relic.py`` consulta este flag y mantiene los relicarios. Lo usa Huns Atheism de DE.
    - ``trade_reward_bonus_pct`` (``float``, porcentaje, en un ``def`` de ``upgrade`` o cadena ``on_phase``): ``attribute_effects.AttributeEffectsMixin`` lo analiza como lista ``player.trade_reward_bonus_pct`` (aditiva) por jugador, consultada en la liquidación del mercado / carro comercial. Lo usan Italians Silk Road de DE y efectos similares.
- **Alcance**: ``soundrts/definitions.py`` (declaraciones), ``soundrts/worldunit/world_movement.py``, ``soundrts/worldunit/world_ai_decision.py``, ``soundrts/worldaction.py``, ``soundrts/worldupgrade/base.py``, ``soundrts/worldupgrade/attribute_effects.py``, ``soundrts/worldupgrade/effect_bonus_parse.py``; ``doc_src/src/zh/mod/modding.rst`` (documentación de 4 nuevos campos con 4 ejemplos ``def``); ``mods/aoe2/rules.txt`` (aterrizaje de campos de las 14 civilizaciones).

**Arreglo: los avisos de inicio del modo tratado «Tratado X minutos / Tratado en vigor, no atacar» se cortaban**

- **Problema**: en 1.5.1.2, ``srv_quit`` llamaba a ``voice.silent_flush()`` al salir, y la semántica de ``silent_flush`` es «vacía la cola pero **no** espera a que termine el habla pendiente» — lo que causaba dos bugs visibles: (1) en aperturas con modo tratado, «Tratado 5 minutos / Tratado en vigor, no atacar» lo tragaba silenciosamente la ruta de silent-flush justo después de la voz de objetivo/facción, así que los jugadores nunca oían el aviso del tratado antes de entrar al juego; (2) cuando los jugadores salían (guardando progreso), el aviso de «progreso guardado» también era tragado, y la pantalla de estadísticas que sigue a ``_record_stats`` llegaba al dispositivo de audio justo cuando el mundo se estaba desmontando, así que el orden del habla quedaba enmarañado.
- **Mejora**: (1) ``srv_quit`` ahora usa ``voice.flush()`` (vacía la cola sincrónicamente) antes de salir, así el aviso de «progreso guardado» termina en flujos de salida-con-guardado; (2) las aperturas con modo tratado en ``srv_start_game`` encolan sincrónicamente el aviso de tratado ``TREATY + minutes + MINUTES + TREATY_ACTIVE`` y llaman a ``voice.flush(interruptible=True)`` después de la voz de objetivo/facción pero antes de que arranque ``world.loop`` — el jugador puede pulsar cualquier tecla para saltar pero por defecto oye el anuncio completo de «Tratado X minutos, no atacar»; (3) tras ``game._record_stats`` y antes de ``game.post_run()`` se llama a ``voice.flush()`` para que el último segmento (voz de salida-guardado o post-partida) termine antes de que el mundo se desmonte.
- **Alcance**: ``soundrts/clientgame/game_interface_base.py`` (rutas ``srv_quit``, ``srv_start_game``, ``post_run``).

1.5.1.2
-------

**Cambio: Python actualizado a 3.12.8 con una pequeña ganancia de rendimiento**

- **Problema**: la versión se publicaba antes con Python 3.11.8. CPython 3.12 introdujo un intérprete adaptativo con especialización que optimiza los puntos de llamada inline más frecuentes, lo que encaja bien con los bucles calientes de cada tick en SoundRTS (perception, decisión de IA, y mundo). Seguir ejecutando en el intérprete 3.11 dejaba en la mesa unos pocos puntos porcentuales de rendimiento, sobre todo en cw1 largo con ~1500 unidades, donde el p95 por tick y el TPS con ejércitos grandes ya eran el cuello de botella.
- **Cambio**: el runtime de Python soportado sube a 3.12.8. Los builds de Windows y la CI ya apuntan a 3.12 (``.github/workflows/build-game.yml``); ``README.txt``, ``soundrts.bat`` y los scripts de MSVC se alinean con 3.12. El paquete cx_Freeze se reempaqueta con 3.12.8 para que el usuario final reciba el nuevo intérprete sin un paso de instalación adicional. En la ejecución headless de cw1 a 20 minutos, la mediana por tick baja de ~44 ms (3.11.8) a ~41 ms (3.12.8) — alrededor de un 7 % de mejora — y el p95 baja de ~135 ms a ~95 ms (~30 % de mejora). El TPS con grandes ejércitos al final de la partida sube aproximadamente un 30 %. No se han hecho cambios de código; la mejora viene del propio intérprete.
- **Alcance**: ``README.txt``, ``soundrts.bat``, ``build_msvc.cmd``, ``.github/workflows/build-game.yml`` y el paquete cx_Freeze de 1.5.1.2.


1.5.1.1
-------

**Cambio: el minimapa Ctrl+F2 ya no se entrecorta en mapas enormes**

- **Problema**: en mapas enormes como ``ms1000`` (1000×1000), abrir el minimapa con Ctrl+F2 hacía que la media por tick subiera de 9 ms a 635 ms (p95 hasta 1746 ms). ``cProfile`` localizó dos puntos calientes: ``clientgamegridview._display()`` iteraba ``for xc in range(cols): for yc in range(rows)`` sobre el millón completo de casillas en cada fotograma (incluyendo ``grid[(xc,yc)]`` y un millón de llamadas a ``pygame.draw.rect`` por fotograma); y la clave de caché del terreno en ``_draw_minimap`` incluía ``len(obs)/len(before)``, por lo que el conjunto de niebla se invalidaba con que creciera una sola casilla por tick y forzaba una reconstrucción completa del millón de casillas.
- **Cambio**: el minimapa ahora se dibuja en dos etapas. La capa base del terreno (que depende solo de ``square.type_name`` + ``high_ground`` y nunca cambia tras cargar el mapa) se almacena en caché de forma independiente y solo se reconstruye cuando ``(cols, rows, cell)`` cambian realmente. La capa de niebla usa ``id(obs)/id(before)`` como clave de instantánea: si la referencia del conjunto no cambia, se reutiliza la superficie anterior, y solo cuando ``update_perception`` sustituye el conjunto (en la práctica, cada ~4 ticks) se repintan, mediante el diff ``prev_obs ^ obs``, únicamente las casillas cuyo estado realmente haya cambiado. El ``_display()`` del mapa principal y el trazado de la cuadrícula iteran ahora solo el rango ``xc/yc`` visible en la cámara actual, en lugar de barrer todo el mapa. En ``ms1000`` la media por tick de Ctrl+F2 baja de 635 ms a 3,5 ms (aceleración ~180x); el p95 baja de 1746 ms a 5 ms. No hay regresiones en ``ms500`` ni en ``cw1``.
- **Alcance**: ``soundrts/clientgamegridview.py`` (``_display``, ``_draw_minimap``, ``__init__``).


1.5.1.0
-------

**Cambio: Las partidas en mapas enormes ahora se guardan sin agotar la pila C**

- **Problema**: Guardar partida usaba ``cloudpickle`` para serializar todo el grafo de objetos ``World``. En mapas muy grandes (p. ej. 500x500, 1000x1000), el grafo de rutas ``World.g``, las cachés de vecinos ``Square.neighbors``, las cadenas de referencias de combate ``last_attacker`` y los cubos ECS formaban decenas de miles de niveles de recursión de objetos. El recorrido en profundidad de cloudpickle agotaba la pila de llamadas C, causando fallos de guardado o bloqueo del programa.
- **Cambio**: Se agregó ``soundrts/save_pickle.py``. El módulo elimina del ``__getstate__`` los índices reconstruibles y las referencias transitorias (``World.g``, ``Square.neighbors``, ``last_attacker``, cubos ECS, etc.), conservando solo los datos de estado de juego esenciales. ``__setstate__`` reconstruye todo al cargar. Ahora los mapas de 500x500 y 1000x1000 se guardan y cargan correctamente.
- **Alcance**: ``soundrts/save_pickle.py``; ``soundrts/worldroom.py``; ``soundrts/world/world_core.py``; ``soundrts/worldaction.py``; ``soundrts/worldplayerbase/base.py``; ``soundrts/tests/test_save_resume_pickle.py``.

**Cambio: los mapas enormes ya no conectan inicio y fin como atajo perimetral**

- **Problema**: los mapas generados `ms200`, `ms500` y `ms1000` incluían entradas limítrofes 1-based `(N, fila)` / `(col, N)` en sus líneas `west_east_paths` / `south_north_paths`. Tras la reescritura 1-based a 0-based de `_normalize_square_token`, esas entradas pasan a ser `(N-1, fila)` y disparan la rama de portal `cx+1 == nb_columns` en `_create_we_passage`, que las envuelve silenciosamente de vuelta a `(0, fila)`. El resultado era un anillo toroidal oculto en el borde: un jugador podía alcanzar la esquina rival en 1-2 pasos caminando por el borde, evitando todos los estrangulamientos del centro.
- **Cambio**: se eliminaron todas las entradas limítrofes `(N, fila)` / `(col, N)` / `(0, fila)` / `(col, 0)` de los tres mapas. `tools/gen_ms500.py` ahora usa `range(1, n)` para los corredores principales (en lugar de `range(1, n+1)`) y descarta ramas secundarias cuyo ancla aleatoria caiga en el borde 0 / N, de modo que una nueva ejecución con la misma semilla no reintroduzca el wrap. Las distancias mínimas entre esquinas iniciales vuelven a ser "atravesando el mapa" (esquinas adyacentes ~160 / 400 / 800 pasos, diagonales ~320 / 800 / 1600), sin atajo perimetral.
- **Alcance**: `res/multi/ms200.txt`; `res/multi/ms500.txt`; `res/multi/ms1000.txt`; `tools/gen_ms500.py`; `soundrts/tests/test_ms_maps_no_wrap.py`.

**Cambio: Rendimiento de la ruta caliente de percepción**

- **Problema**: ``_update_perception_and_memory`` reconstruía incondicionalmente todo el diccionario ``current_unit_positions`` y sobrescribía ``_last_unit_positions`` cada tick, incluso cuando ninguna unidad se había movido. En mapas enormes como ``ms500`` la función se llama decenas de miles de veces por segundo y la asignación y copia del diccionario consumían el presupuesto del hilo principal sin necesidad.
- **Cambio**: primero se calcula un agregado fold (suma de ``pos_hash`` de las posiciones de las unidades); solo cuando el agregado cambia respecto al tick anterior se asigna y rellena ``current_unit_positions``. La escritura ``self._last_unit_positions = current_unit_positions`` está protegida por ``position_changed``; los ticks sin cambios saltan la asignación por completo. El tiempo de pared de ``_update_perception_and_memory`` baja notablemente en ms500 y mapas enormes similares.
- **Alcance**: ``soundrts/worldplayerbase/perception.py`` (``_update_perception_and_memory``, ``_last_unit_positions``, ``current_unit_positions``, ``position_changed``).


1.5.0.9
-------

**Cambio: Tab prioriza los cadáveres de animales en la casilla**

- **Problema**: Tras matar a un animal, el ``food_carcass`` / ``food_livestock`` que cae es un depósito de alimento de un solo uso, pero ``_priority`` ordenaba por ``resource_id`` (oro → piedra → comida). Cuando la caída aterrizaba junto a una mina de oro o piedra, Tab se saltaba el cadáver en el primer ciclo y resultaba incómodo de localizar.
- **Cambio**: Se añadió una rama de cadáver en ``_priority`` entre pickup (0.25) / enemigo (0.5) y los demás depósitos (≥1.0) con prioridad fija ``p = 0.75``. Tab ahora aterriza en el cadáver de comida sin importar qué otros depósitos compartan la casilla.
- **Alcance**: `soundrts/clientgame/game_unit_control.py`; `soundrts/tests/test_tab_target_carcass_priority.py`.

1.5.0.8
-------

**Cambio: ningún ataque automático de la IA durante el tratado en ningún modo**

- **Problema**: ``AttackOrder.execute`` ya tenía una puerta de tratado, pero las decisiones de la IA (``_attack()``) y ``AttackAction.update()`` en curso aún podían emitir/continuar ataques contra unidades enemigas. Una vez arreglado el modo guardia, al cambiar aldeanos a modo persecución/defensivo/ataque podían auto-atacar y matar enemigos durante el tratado.
- **Cambio**: Se añadió una comprobación de ``treaty_until_time`` al inicio tanto de ``AttackActionMixin._attack()`` como de ``AttackAction.update()``. Las unidades enemigas de jugadores se bloquean (con exención para ``is_wildlife_unit``) y los ``AttackAction`` en curso contra enemigos se completan. Todos los modos de IA (guardia/persecución/defensivo/ataque) ya no pueden atacar automáticamente a enemigos durante el tratado.
- **Alcance**: ``soundrts/combat/attack_action.py``; ``soundrts/worldaction.py``.

**Cambio: el modo defensivo no se retira durante el tratado**

- **Problema**: El modo defensivo huía con una orden ``go`` cuando el balance era malo. Durante el tratado, que un enemigo se acerque no debería hacer que nuestras unidades se retiren automáticamente; eso no encaja con el diseño del modo Treaty de AoE2 DE.
- **Cambio**: Se añadió una exención de tratado a la condición de retirada en modo defensivo en ``decide()``. Ninguna unidad de la IA puede huir de una amenaza mientras ``treaty_until_time`` esté vigente.
- **Alcance**: ``soundrts/worldunit/world_ai_decision.py``.

1.5.0.7
-------

**Cambio: se puede cazar fauna durante el tratado**

- **Problema**: El modo Treaty de AoE2 DE permite cazar, pero las comprobaciones de ``treaty_until_time`` en las cinco puertas bloqueaban las órdenes de ataque, la aplicación de daño, el daño AOE, el daño a objetivo único y la selección de objetivo de la IA, así que no se podía golpear a los ciervos durante el tratado.
- **Cambio**: Se añadió una exención de ``is_wildlife_unit`` a las cinco puertas del tratado. En ``AttackOrder.execute``, ``receive_hit``, AOE, daño a objetivo único y ``can_attack``, si el atacante o el objetivo es fauna ``is_huntable`` / ``herdable``, la acción se permite. Los ataques entre jugadores enemigos reales siguen bloqueados.
- **Alcance**: ``worldorders/movement.py``; ``combat/damage_effects.py``; ``worldunit/world_status_update.py``; ``worldunit/world_ai_decision.py``; ``test_changelog_1422_treaty_coop.py``.

**Cambio: el panel Ctrl+F2 muestra la ocupación aliada**

- **Problema**: El panel de información de casilla (Ctrl+F2) mostraba el uso de espacio de cuadro de las unidades propias en una casilla, pero no el de las aliadas. Los jugadores no podían saber, sin probar, por qué una casilla rechazaba sus órdenes: ¿eran ellos o un aliado quien la había saturado?
- **Cambio**: Cuando la casilla consultada tiene unidades aliadas consumiendo espacio de cuadro, se añade una línea extra ``Space (ally): X / Y`` debajo de la línea de unidades propias. La capacidad (``Y``) es el ``square_space`` de la casilla; el recuento (``X``) es la parte ocupada por aliados (redondeado al alza a unidades enteras). Se omiten las líneas con cero uso aliado para mantener el panel silencioso en el caso habitual. La línea es solo visual: el TTS nunca la lee.
- **Alcance**: ``soundrts/clientgamegridview.py``.

**Cambio: el patrol anuncia "sin espacio" cuando las casillas de destino y salida están llenas**

- **Problema**: ``_on_square_space_blocked`` solo se disparaba cuando la unidad llegaba a la casilla de *destino* y la encontraba llena. En un camino de patrulla (p. ej. 1 → 2 → 3 → 1), si la unidad ya estaba en la casilla de destino y una casilla *vecina* del camino se llenaba, la orden se estancaba en silencio sin aviso, dejando al jugador sin saber por qué la unidad se detuvo.
- **Cambio**: Se añadió una segunda rama a ``_on_square_space_blocked``: si la unidad ya está en la casilla de destino y cualquier ``new_place`` adyacente del camino no tiene espacio de cuadro suficiente, la orden también se marca como imposible con ``not_enough_space`` y la unidad se detiene, con el mismo limitador de un solo anuncio (``_notified_square_space``). La orden sigue hablando solo una vez por orden, sin importar cuántas casillas estén bloqueadas.
- **Alcance**: ``soundrts/worldunit/world_movement.py``; ``soundrts/tests/test_unit_square_space.py``.

1.5.0.6
-------

**Cambio: el alcance del campana de pueblo es el edificio pulsado**

- **Problema**: Tocar cualquier edificio ``town_bell`` unía el ``town_bell_range`` de todas las campanas. Tocar a1 metía en b3 a aldeanos que solo estaban en las dos casillas de b3.
- **Cambio**: ``ring_town_bell`` mide ``town_bell_range`` solo desde el edificio pulsado (AoE2 sigue usando ``24`` metros como equivalente local de unas 25 casillas). Los trabajadores en ese radio entran en el edificio guarnecible más cercano con sitio. ``workers_to_garrison`` exige ese edificio.
- **Alcance**: ``world_town_bell.py``; ``worldorders/immediate.py``; ``test_town_bell.py``; ``test_changelog_15.py``.

1.5.0.5
-------

**Cambio: recorte del camino caliente sin ventana**

- **Problema**: Con muchos IA, ``known_enemies`` recorría todas las unidades interiores y llamaba ``container_visible_from_place`` por casilla; el cebo de jabalí, agua/anfibio y ``can_reach`` se recalculaban cada turno; ``update`` reimportaba ``VIRTUAL_TIME_INTERVAL``.
- **Cambio**: ``index_inside_units_visible_from_places`` indexa por casilla. ``known_enemies`` usa ``_enemy_inside_index``. El cebo, transportes de agua/aire y ``can_reach`` usan ``_play_memo_get``. Mapas terrestres omiten obreros de agua y desembarcos anfibios. ``menace_versus`` usa ``getattr``. ``VIRTUAL_TIME_INTERVAL`` se importa a nivel de módulo.
- **Alcance**: ``open_container.py``; ``worldplayerbase/perception.py``; ``worldplayerbase/base.py``; ``save_pickle.py``; ``combat/targeting.py``; ``worldplayercomputer.py``; ``world/world_game.py``; ``worldunit/world_ai_decision.py``; ``test_attack_inside_chance.py``; ``test_ai_naval_skip.py``; ``test_changelog_15.py``.

**Cambio: AoE2 y las reglas base comentan el space de las unidades**

- **Problema**: El ``space`` de unidad ocupaba capacidad abstracta por alianza, y un ejército grande no cabía en una casilla.
- **Cambio**: Las líneas ``space`` de ``mods/aoe2/rules.txt`` y ``res/rules.txt`` quedan como ``;space``. Si se omite, ``space`` sigue en ``0`` (sin ocupación abstracta). La colisión física y las ranuras de formación no cambian. Descomente para volver al límite de capacidad.
- **Alcance**: ``mods/aoe2/rules.txt``; ``res/rules.txt``; ``test_changelog_15.py``.

**Cambio: las invocaciones que caducan no cuentan como bajas**

- **Problema**: Al vencer ``time_limit``, los efectos llamaban ``die()`` y sumaban ``lost``. Las invocaciones normales usaban ``on_disappear``, pero ``lang_add_units`` aún las metía en ``produced``, así que supervivencia y producción enemiga se torcían con tropas temporales.
- **Cambio**: El caducar ``on_disappear`` no suma ``lost``; ``uncount_expired_unit_produced`` revierte ``produced``. El tiempo de los efectos también usa ``on_disappear``. Morir en combate sigue contando ``lost`` / ``killed``.
- **Alcance**: ``worldplayerstats.py``; ``worldunit/world_status_update.py``; ``worldunit/worldeffect.py``; ``worldunit/world_attributes.py``; ``worldunit/worldcreature.py``; ``test_score_breakdown.py``; ``test_changelog_15.py``; ``score-grading-system.rst`` y ``score-and-grades.rst`` en las cinco lenguas.

1.5.0.4
-------

**Cambio: los campos de acierto pasan a mdg_hit_rate / rdg_hit_rate**

- **Problema**: el acierto en rules era ``mdg_cover`` / ``rdg_cover`` (0 = 100%), fácil de confundir con el ocultamiento de terreno ``cover`` / ``cover_vs``.
- **Cambio**: Pasan a ``mdg_hit_rate`` / ``rdg_hit_rate``, más ``*_hit_rate_vs``, ``*_hit_rate_on_terrain``, ``*_hit_rate_bonus``. Sin alias ``*_cover``. El ``cover`` / ``cover_vs`` de terreno no cambia. Los ids TTS siguen ``MDG_COVER``; el ``msgid`` de gettext pasa a ``mdg_hit_rate_vs`` / ``*_hit_rate_on_terrain``.
- **Alcance**: ``combat/hit_miss.py``; ``definitions.py``; ``worldunit``; ``mods/aoe2/rules.txt``; ``i18n/tts.pot``; ``tts-*.po``; ``test_unit_vs_params_runtime.py``; ``test_changelog_15.py``; ``modding.rst`` en los cinco idiomas.

**Cambio: los campos de esquiva pasan a mdg_dodge_rate / rdg_dodge_rate**

- **Problema**: la esquiva en rules era ``mdg_dodge`` / ``rdg_dodge``, fácil de confundir con los sonidos de esquiva de style ``mdg_dodge`` / ``rdg_dodge`` y el ``dodge_vs`` de terreno.
- **Cambio**: Pasan a ``mdg_dodge_rate`` / ``rdg_dodge_rate``, más ``*_dodge_rate_vs``, ``*_dodge_rate_on_terrain``, ``*_dodge_rate_bonus``. Sin alias de atributo. El ``dodge_vs`` de terreno y los sonidos de esquiva de style no cambian. Los ids TTS siguen ``MDG_DODGE``; el ``msgid`` de gettext pasa a ``mdg_dodge_rate_vs`` / ``*_dodge_rate_on_terrain``.
- **Alcance**: ``combat/hit_miss.py``; ``definitions.py``; ``worldunit``; ``worldweapon.py``; ``i18n/tts.pot``; ``tts-*.po``; ``test_unit_vs_params_runtime.py``; ``test_changelog_15.py``; ``modding.rst`` en los cinco idiomas.

**Cambio: los rangos de formación son totalmente de rules**

- **Problema**: los nombres de rango estaban fijos como ``melee`` / ``ranged`` / ``siege``. La búsqueda ``formation_rank_*``, el respaldo por alcance, el frente de combate y las etiquetas de voz no se podían renombrar ni añadir un cuarto rango.
- **Cambio**: ``def parameters`` lista los rangos en ``formation_ranks`` (si se omite, se infieren de las claves ``formation_rank_<nombre>``). Cada nombre tiene una tabla ``is_a`` ``formation_rank_<nombre>``. Opcionales ``formation_default_rank``, ``formation_range_rank`` (cuando ``rdg_range`` es mayor que ``mdg_range``) y ``formation_front_rank``. El frente de combate usa el primer rango de ``ranks`` de la formación actual. Un ``class formation`` sin ``ranks`` usa ``formation_ranks``. Los nombres propios usan ``title`` de style; ``melee`` / ``ranged`` / ``siege`` siguen con TTS interno. El mod AoE2 escribe ``formation_ranks melee ranged siege`` de forma explícita.
- **Alcance**: ``world_formation.py``; ``definitions.py``; ``mods/aoe2/rules.txt``; ``test_world_formation.py``; ``test_changelog_15.py``; ``modding.rst`` en los cinco idiomas.

1.5.0.3
-------

**Cambio: las bonificaciones de formación solo aplican al llegar al hueco**

- **Problema**: al cambiar de formación se ligaba ``_formation_combat_spec`` al instante. Quien aún andaba al hueco nuevo ya usaba el ``mdg`` / ``speed`` y el ``mdg_vs`` de formación nuevos, así que el bonus cambiaba sin tiempo de reordenar.
- **Cambio**: ``formation_ranks_formed`` usa el mismo radio de llegada que el combate (``FORMATION_SLOT_ARRIVE_MM``, o ``radius + 50``, el mayor). Flats, velocidad y contrarrestos por nombre de formación solo en el hueco; no al caminar. ``keep_pace`` sigue durante el trayecto. Romper filas, perseguir y fuego concentrado siguen sin bonus.
- **Alcance**: ``world_formation.py``; ``worldunit/world_attributes.py``; ``worldunit/world_movement.py``; ``test_world_formation.py``; ``test_changelog_15.py``.

**Cambio: agresión del jabalí ``agro_on_sight`` (AoE2 DE)**

- **Problema**: con ``formations 1``, ``guard`` es stand ground y dispara a enemigos a rango. Los jabalíes mordían en la misma casilla sin ser golpeados, y los jabalíes vecinos se unían.
- **Cambio**: entero de rules ``agro_on_sight`` (por defecto ``1``). ``0`` omite ``formation_stand_ground`` / ``unit_agro_on_sight``, solo pelea a ``last_attacker``, y ``_notify_units_in_place`` no comparte aggro con esa unidad. Ciervo / oveja / jabalí ponen ``agro_on_sight 0``; depredadores ``1`` u omitir. Tras un golpe, ``pursue_attacker`` sigue atrayendo al centro urbano.
- **Alcance**: ``definitions.py``; ``world_formation.py``; ``worldunit/world_ai_decision.py``; ``worldunit/worldcreature.py``; ``res/rules.txt``; ``test_hunting.py``; ``test_world_formation.py``; ``test_changelog_15.py``.

**Cambio: mdg_vs–rdf_vs de formación puede contrarrestar otra formación**

- **Problema**: ``mdg_vs`` / ``rdg_vs`` / ``mdf_vs`` / ``rdf_vs`` en ``class formation`` solo buscaban tipos de unidad, así que una línea no podía contrarrestar una cuña por formación.
- **Cambio**: Con filas mantenidas, esas claves vs también coinciden con el nombre ``class formation`` actual del otro (p. ej. ``formation_wedge``) y la forma (``cone`` / ``wedge`` / ``arc``, …). El vs por tipo de unidad y el vs de formación se suman; si coinciden varias claves de forma, solo vale la más específica (nombre de tipo, luego alias, luego ``shape`` canónico). Se escriben identificadores, no títulos traducidos. Sin bonus si el otro ha roto filas, persigue o concentra fuego. Los cuatro tipos de AoE2 siguen sin contrarrestos.
- **Alcance**: ``world_formation.py``; ``damage_calculation.py``; ``formation_detail.py``; ``test_world_formation.py``; ``test_changelog_15.py``.

1.5.0.2
-------

**Cambio: la duración del tratado coincide con Age of Empires II DE, con opción personalizada**

- **Problema**: el tratado previo solo ofrecía 0/5/10/15/20 minutos; 20 era corto para partidas lentas, y valores como 12 o 75 había que redondearlos al peldaño más cercano.
- **Cambio**: las opciones coinciden con AoE2 DE: ``TREATY_MINUTE_CHOICES`` son pasos de 5 minutos hasta 60, más 90. Bajo las predefinidas, «tratado personalizado» acepta un entero de 5 a 90 (``parse_custom_treaty_minutes``); fuera de rango o no entero suena un aviso y vuelve al menú de tratado, y Esc cancela igual. El protocolo sigue pasando minutos a milisegundos; valores por encima de 90 se recortan a 90.
- **Alcance**: ``treaty.py``; ``clientservermenu.py``; ``clientmain.py``; ``randommap_menu.py``; ``game.py``; ``serverroom.py``; ``msgparts.py`` ``ENTER_TREATY_MINUTES``; ``test_changelog_1422_treaty_coop.py``; ``test_changelog_15.py``.

**Cambio: formaciones gobernadas por reglas (class formation genérico)**

- **Problema**: un grupo militar seleccionado se movía como unidades sueltas. No había línea / caja / escalonada / flancos, ni filas de cuerpo a cuerpo, a distancia y asedio. Una geometría nueva clavada en el motor obligaría a parchearlo por cada tipo definido por el jugador.
- **Cambio**: se activa con ``formations 1`` en ``def parameters``. El menú lista cada ``class formation`` de las reglas (``formation_line`` / ``formation_box`` / ``formation_staggered`` / ``formation_flank`` del mod AoE2 son ejemplos que un mod puede cambiar o ampliar). ``shape`` es cartesiano line / box / staggered / flank, o polar ``ring`` / ``arc`` (alias ``circle`` / ``round``, ``wedge`` / ``cone``). Un nombre desconocido con ``radius`` / ``arc_span`` / ``rings`` sigue usando empaquetado polar, sin parchear el motor. Distancias (``spacing``, ``rank_gap``, ``flank_gap``, ``radius``) en metros; ``arc_span`` en grados. ``ranks`` es el orden de filas. ``formation_units`` y ``formation_rank_melee`` / ``formation_rank_ranged`` / ``formation_rank_siege`` usan ``is_a``; una unidad también puede llevar ``use_formation 1`` o ``formation_rank``. El ``go`` de grupo escribe un ``ZoomTarget`` por unidad en la casilla de destino, mirando al movimiento; ``keep_pace`` iguala al más lento. El menú solo lista los tipos con nombre de ``set_formation`` (elegir el actual reordena en el sitio). ``cycle_formation`` no entra en el menú hablado y se puede asignar (por defecto ``CTRL SHIFT f``). El mod AoE2 usa línea por defecto.
- **Alcance**: ``world_formation.py``; ``worldorders/immediate.py``; ``definitions.py``; ``mods/aoe2/rules.txt``; ``hotkey_catalogs.py``; ``test_world_formation.py``.

**Cambio: mantener filas al estilo Age of Empires II al combatir**

- **Problema**: las formaciones solo colocaban huecos en el ``go``. Las unidades ``offensive`` luego corrían cada una un ``AttackAction`` al objetivo, así que los arqueros de atrás entraban a cuerpo a cuerpo y una línea luchaba como un montón. ``keep_pace`` ponía ``_formation_speed_cap`` pero el andar usaba ``actual_speed`` sin tope, así que la caballería llegaba primero.
- **Cambio**: un ``attack`` de grupo (o un movimiento sobre un enemigo) mira la amenaza con cuerpo a cuerpo delante y a distancia/asedio detrás (``apply_combat_formation``). Quien está a rango dispara en el sitio; quien no, anda a su hueco en vez de amontonarse en un objetivo. ``chase`` sigue cerrando. ``actual_speed`` / ``current_speed`` aplican el tope al leerse.
- **Alcance**: ``world_formation.py``; ``worldunit/world_movement.py``; ``worldunit/world_attributes.py``; ``combat/attack_action.py``; ``worldorders/movement.py``; ``test_formation_combat.py``; ``test_world_formation.py``.

**Cambio: formaciones más cerca del bloqueo, fuego concentrado y mantener posición de AoE2**

- **Problema**: las filas no tenían muro de colisión, así que las unidades atravesaban la línea enemiga hasta la fila de atrás. Clicar un enemigo concreto mantenía huecos en vez de amontonarse. Con formaciones, ``guard`` ni disparaba a rango ni se quedaba plantado: la formación de combate seguía empujando.
- **Cambio**: un enemigo formado en el segmento de marcha es la intercepción (``formation_blocker``). El ``go`` de grupo a una casilla conserva filas; ``go`` / ``attack`` sobre una unidad llama ``break_formation_hold`` y se concentra. El ``offensive`` ocioso al contactar sigue en filas. ``guard`` con ``formations 1`` es mantener posición: dispara si ``_near_enough_to_aim``, nunca anda.
- **Alcance**: ``world_formation.py``; ``worldunit/world_movement.py``; ``worldunit/world_ai_decision.py``; ``worldorders/movement.py``; ``test_world_formation.py``; ``test_formation_combat.py``.

**Cambio: cambiar de formación con todo el ejército seleccionado reordena en cada casilla**

- **Problema**: tras Ctrl+S, elegir línea (u otro tipo) ejecutaba ``apply_idle_rearrange`` alrededor del centroide del ejército, así que unidades en casillas lejanas andaban a una sola casilla.
- **Cambio**: al reordenar unidades ociosas se agrupa por la casilla en la que están (``_units_grouped_by_place``). Cada casilla se alinea en el sitio; las demás no se mueven. Las unidades ya en ``go`` se agrupan por destino, así que marchas a casillas distintas no se fusionan.
- **Alcance**: ``world_formation.py``; ``test_world_formation.py``.

**Cambio: class formation puede definir stats de combate y speed (absolutos o porcentajes)**

- **Problema**: las formaciones solo colocaban huecos, sin canje de daño/armadura cuerpo a cuerpo o a distancia ni de velocidad. ``mdg 2`` / ``speed -1.5`` absolutos dan los mismos puntos a infantería y caballería.
- **Cambio**: ``class formation`` puede definir ``mdg`` / ``rdg`` / ``mdf`` / ``rdf`` y ``mdg_vs`` / ``rdg_vs`` / ``mdf_vs`` / ``rdf_vs``, más ``speed`` (puede ser negativo). Valores absolutos como ``mdg 2`` y ``speed -1.5``, o porcentajes como ``mdg 20%`` y ``speed -30%`` de la stat de esa unidad. Solo al mantener huecos (``speed`` después del tope ``keep_pace``, en ``actual_speed``); se pierde con ``break_formation_hold`` / fuego concentrado. Por defecto 0.
- **Alcance**: ``world_formation.py``; ``combat/damage_calculation.py``; ``worldunit/world_attributes.py``; ``test_world_formation.py``.

**Cambio: Alt+V muestra tipos de formación y efectos**

- **Problema**: la pantalla de propiedades no listaba la formación actual, los tipos disponibles ni la forma y los efectos de combate/velocidad de ``class formation``.
- **Cambio**: las unidades que pueden formar muestran la formación actual, las formaciones disponibles (izquierda/derecha, Intro para detalles) y la fila de esa unidad. El detalle lista forma, separación, mantener el paso, y bonificaciones como ``mdg`` / ``speed`` (absolutas o porcentajes).
- **Alcance**: ``formation_detail.py``; ``AVAILABLE_FORMATIONS``; ``class formation``; ``test_formation_attributes_ui.py``.

**Cambio: las bonificaciones de HP por edad también suben la vida actual**

- **Problema**: el ``on_phase feudal_age hp_max 20% cavalry`` franco solo subía el techo. Un explorador 45/45 pasaba a 45/54 al Feudal; la caballería nueva salía igual.
- **Cambio**: las bonificaciones de HP de civ usan ``hp 20% cavalry`` (como Bloodlines ``effect bonus hp 20`` y Gran Muralla ``hp 30%``): máximo y actual crecen el mismo delta. Explorador lleno 45/45 → 54/54. Igual para exploradores mongoles, infantería vikinga, arqueros vietnamitas, barcos portugueses y barcos de pesca japoneses.
- **Alcance**: ``mods/aoe2/rules.txt``; ``test_hp_max_bonus_current_hp.py``.

1.5.0.1
-------

**Cambio: variables de disparador, if/else, bucles y disparadores repetibles**

- **Problema**: los disparadores de campaña solo disparaban una vez; ``if`` / ``do`` no bastaban para contadores y oleadas con ramas. Sin un segundo lenguaje, el autor tenía que partir muchas líneas ``trigger``.
- **Cambio**: variables enteras ``set_var`` / ``add_var`` / ``var`` (jugador) y ``set_global`` / ``add_global`` / ``global`` (mundo). ``or``, ``true``, ``false``; ``repeat N``, ``while`` (``trigger_loop_limit``, por defecto 32). ``trigger … repeat`` dispara en flanco de subida; ``repeat 30`` es enfriamiento en segundos. Las palabras clave ``on_death_add_var`` y el skill ``effect add_var`` escriben las mismas variables.
- **Alcance**: ``trigger_script.py``; ``worldplayerbase/triggers.py``; ``world/world_map.py``; ``worldskill.py``; ``definitions.py``; ``test_trigger_script.py``.

**Cambio: el esquema de teclas clásico es el predeterminado**

- **Problema**: Opciones → Esquema de teclas activaba por defecto el modo en capas; muchos jugadores prefieren el clásico de un solo archivo.
- **Cambio**: ``layered_hotkeys`` pasa a ``0`` (clásico) por defecto; los mods sin override también. El modo en capas (``1``) sigue disponible en Opciones.
- **Alcance**: ``config.py``; ``hotkey_editor.py``; ``user/SoundRTS.ini``.

1.5
---

**Problema: el aviso de animal salvaje no coincidía con DE**

- **Problema**: ``attack_warning_wild_animal`` estaba en el ``alert`` de ciervo / oveja / jabalí. El motor reproduce el ``alert`` de la **víctima** al herir a tu unidad, así que un jabalí mordiendo a un aldeano usaba ``attack_warning_general``.
- **Cambio**: el style de la víctima puede poner ``alert_<tipo atacante>``, recorriendo el ``is_a`` del atacante (lo más concreto primero). AoE2: ``def animal``, jabalí / ciervo / oveja ``is_a animal``, aldeano ``alert_animal attack_warning_wild_animal``; también ``alert_boar`` / ``alert_wolf``. Los aldeanos de civ ``is_a peasant`` lo heredan. Los edificios siguen con ``alert`` (``attack_warning_base``). La espera de 10 s no cambia.
- **Alcance**: ``clientgameentity/combat.py``; ``mods/aoe2/ui/style.txt``; ``test_wild_attack_alert.py``.

**Cambio: bengala con tecla, voz y nombre / sonido por reglas**

- **Problema**: tras el overlay AoE2, ``CTRL+SHIFT+N`` no hacía nada y los esquemas no tenían ``flare``. Solo ``parameters.signal_flare`` panorámico no decía la casilla. Nombre y sonido estaban fijos, así que otros mods no podían apagarlo ni cambiarlos.
- **Cambio**: se activa con ``signal_flare 1`` en ``rules.txt`` ``def parameters``. En style, ``parameters.signal_flare`` es el efecto; ``signal_flare_title`` es el nombre (TTS ``SIGNAL_FLARE`` / 5842 por defecto). Los aliados oyen «bengala en <casilla>» (si la lanza otro, el nombre va primero). AoE2 por capas / clásico / RPG enlaza ``CTRL SHIFT n: flare``; en el mapa sigue ``N``. Los esquemas solo lo listan si está activo.
- **Alcance**: ``flare_announce.py``; ``hotkey_editor.py``; ``hotkey_catalogs.py``; ``mods/aoe2/rules.txt``; ``mods/aoe2/ui/style.txt``; ``mods/aoe2/ui/*_bindings.txt``; ``test_flare_announce.py``; ``test_changelog_15.py``.

**Problema: unidades sin mochila oían «mochila vacía» / «equipo vacío»**

- **Problema**: sin ``inventory_capacity`` no hay mochila ni barra de equipo. ``F3`` por capas o ``Shift+V`` clásico igual decía «mochila vacía».
- **Cambio**: si ``inventory_capacity`` es 0 (por defecto si no se escribe), solo pita; no abre pantallas ni dice ``EMPTY_BACKPACK`` / equipo vacío. Con capacidad y bolsa vacía sí se oyen esos avisos.
- **Alcance**: ``attributes/inventory_screen.py`` ``unit_has_inventory``; ``equipment_screen.py``; ``game_gear_hud.py``; ``test_inventory_backpack.py``.

1.4.9.9
--------

**Problema: al subir de edad no sonaba age_advance**

- **Problema**: el paquete AoE2 tenía ``age_advance.mp3`` en ``ui/music/``. Subir de edad usa la caché SFX de ``upgrade_complete``, que antes solo indexaba ``.ogg`` bajo ``ui/`` y no trataba ``ui/music/`` como SFX cortos, así que el toque no sonaba.
- **Cambio**: la caché SFX indexa ``.ogg`` / ``.wav`` (``.ogg`` gana si hay el mismo stem) y sigue omitiendo ``ui/music/`` (BGM en bucle, mp3 permitido). Los SFX cortos van en ``ui/sounds/``. ``age_advance`` y ``wolf`` están en ``.ogg``. ``upgrade_complete age_advance`` del centro urbano no cambia.
- **Alcance**: ``sound_cache.py``; ``mods/aoe2/ui/sounds/age_advance.ogg``; ``test_ui_sfx_stem.py``; ``test_changelog_1499.py``.

1.4.9.8
--------

**Cambio: campana del pueblo gobernada por reglas**

- **Problema**: los centros urbanos de AoE2 pueden meter a los aldeanos cercanos en edificios y luego devolverlos al trabajo. El motor no tenía esa orden, así que ``town_bell1`` / ``town_bell2`` no tenían dónde sonar.
- **Cambio**: los edificios con ``town_bell 1`` obtienen tocar / volver al trabajo. El alcance es en metros euclidianos (``town_bell_range``, mm PRECISION; ``0`` = todo el mapa), no BFS por casillas. Por defecto llama a trabajadores de tierra (no barcos); ``town_bell_units`` filtra tipos. El primer toque mete a los cercanos en el edificio guarnecible más cercano con sitio y guarda sus órdenes; los aldeanos que ya están dentro también se marcan. El segundo saca a esos aldeanos y restaura recolectar/construir (los soldados guarnecidos a mano se quedan). Tras meter aldeanos en el centro urbano aún puedes tocar; Volver al trabajo los saca. Los centros urbanos AoE2 usan ``24`` metros (unas dos casillas). SFX: ``town_bell1`` / ``town_bell2``.
- **Alcance**: ``world_town_bell.py``; ``worldorders/immediate.py``; ``definitions.py``; ``worldunit/worldcreature.py``; ``mods/aoe2/rules.txt``; ``test_town_bell.py``.

**Cambio: SFX de derrota ajena, diplomacia, objetivos, bengala, punto de reunión y población llena**

- **Problema**: ``playerdefeated``, ``diplomacy_change``, ``objective_change``, ``signal_flare``, ``gather_point`` y ``population_limit`` no tenían eventos. La población llena seguía usando ``error``.
- **Cambio**: si otro jugador se rinde o es eliminado, suena ``parameters.player_defeated`` (tu victoria/derrota sigue con ``victory`` / ``defeat``). Formar o romper una alianza suena ``diplomacy_change``. Añadir, completar o abandonar un objetivo suena ``objective_change``. ``CTRL+SHIFT+N`` en la casilla actual (``N`` al explorar el mapa) avisa a los aliados. Fijar el punto de reunión suena ``rallying_point`` (AoE2: ``gather_point``). Población llena suena ``population_limit``. Cada mod los mapea en ``parameters`` de ``style``; no chocan con el paquete res.
- **Alcance**: ``worldplayerbase``; ``clientgame``; ``mods/aoe2/ui/style.txt``; ``test_changelog_1498.py``.

1.4.9.7
--------

**Cambio: los campesinos voladores siguen contando como trabajadores de tierra**

- **Problema**: las ``fee`` elementales de CrazyMod vuelan. La IA solo metía campesinos terrestres en ``_workers``, tomaba al primer aldeano terrestre de las reglas (``serf``) como trabajador principal y ``get`` recursaba por ``keep`` / ``castle``, registrando ``AI has trouble getting: 1 ['castle']``.
- **Cambio**: los trabajadores de la economía terrestre incluyen campesinos de tierra y voladores; siguen excluyéndose los barcos. Sin campesinos vivos, se prefiere el tipo que pueda entrenar un ayuntamiento propio.
- **Alcance**: ``worldplayercomputer.py`` ``is_land_economy_worker`` / ``_primary_worker_type_name``; ``test_crazymod_pra1_ai.py``.

**Cambio: la IA sigue entrenando cuando el edificio de producción actual ya está**

- **Problema**: con la torre de tierra lista, la IA retenía ``get elemental_de_terre`` para siempre por un ``tour_du_feu`` de una línea posterior; la torre quedaba ociosa y el stock se acumulaba.
- **Cambio**: la reserva total de oro/madera solo aplica si la línea ``get`` actual aún necesita un edificio de producción (asedio AoE2 en la misma línea). Los edificios de líneas posteriores solo aplazan un entrenamiento si esa unidad gastaría el almacén.
- **Alcance**: ``worldplayercomputer.py`` ``_current_get_line_has_unpaid_production_building`` / ``_defer_plan_get_token``; ``test_crazymod_pra1_ai.py``.

**Cambio: el teletransporte no peta si ya hay aliados en el destino**

- **Problema**: ``a_passe_muraille`` (``effect teleportation``) llamaba ``move_to(destino, None, None)`` a los aliados cercanos. Quienes ya estaban en esa casilla hacían ``None - int`` al calcular la carga, y fallaba toda la habilidad.
- **Cambio**: si el movimiento es a la misma casilla con coordenadas ``None``, se omite esa cuenta. El teletransporte ignora unidades que ya están en el destino.
- **Alcance**: ``worldunit/worldcreature.py`` ``move_to``; ``worldskill.py`` ``_execute_teleportation``; ``test_teleport_skill.py``.

**Cambio: una derrota en solitario ya no registra un aviso falso de admin**

- **Problema**: tras perder en solitario el jugador local sale de ``world.players`` (o se vacía ``client.player``). El siguiente ``is_admin`` fallaba y registraba ``couldn't be sure if this client is the admin of the game``.
- **Cambio**: si el jugador ya no está o la lista está vacía, se trata como admin y no se avisa.
- **Alcance**: ``clientgame/game_interface_base.py`` ``is_admin``; ``test_is_admin_after_defeat.py``.

**Cambio: la conversión de monjes AoE2 tira por intervalos (reglas)**

- **Problema**: al terminar el canal la conversión siempre acertaba; no había calentamiento ni fallos por intervalo al estilo Definitive Edition, ni éxito garantizado al máximo.
- **Cambio**: si la habilidad tiene ``conversion_interval``, cada intervalo tira ``conversion_chance`` tras ``conversion_min_intervals``. Un fallo sigue el canto (``conversion_miss``). En ``conversion_max_intervals`` el éxito es seguro salvo ``conversion_fail_at_max 1`` (entonces ``conversion_fail``). El objetivo puede cambiar intervalos, probabilidad y resistencia; Fe y el bono de equipo teutón suman intervalos. Sin ``conversion_interval`` sigue acertando al terminar el canal.
- **Alcance**: ``world_conversion.py`` ``conversion_roll_params`` / ``conversion_roll_after_interval``; ``worldorders/skills.py``; ``mods/aoe2/rules.txt``; ``test_conversion_interval_roll.py``.

**Cambio: en mods multirraciales la IA ya no persigue el ayuntamiento de otra raza**

- **Problema**: las obreras insecto de CrazyMod (``ouvriere_marcheuse``) no tienen ``can_build`` (los edificios salen de habilidades de la incubadora). La IA unía las listas de todos los aldeanos, iba a por ``elevage`` / ``mairie`` técnicos y registraba ``AI has trouble getting: 1 ['point_de_depart', 'townhall', 'travailleur']``.
- **Cambio**: con trabajadores vivos solo cuenta su ``can_build`` (aunque esté vacío). Sin trabajadores, solo el ``peasant`` de la tabla de facción; no se recorren todas las razas.
- **Alcance**: ``worldplayercomputer.py`` ``_worker_buildable_type_names`` / ``_faction_peasant_type_name``; ``test_crazymod_pra1_ai.py``.


1.4.9.6
--------

**Cambio: los scripts de la IA pueden usar un cerebro adaptativo**

- **Problema**: la IA solo ejecutaba las líneas ``get`` de arriba abajo; ver caballeros no hacía entrenar contras primero; los autores no podían ramificar el script según el reconocimiento.
- **Cambio**: ``brain plan|adaptive``. ``adaptive`` sigue completando todos los tokens de la línea ``get`` actual, pero entrena primero las mejores contras ``mdg_vs`` / ``rdg_vs`` contra enemigos explorados. Nuevos saltos: ``if_enemy`` / ``if_not_enemy`` / ``if_attacked``. Experto y pesadilla vainilla usan ``brain adaptive``. Principiante a avanzado siguen en ``plan``.
- **Alcance**: ``soundrts/ai_brain.py``; ``worldplayercomputer.py`` ``_follow_plan``; ``res/ai.txt``; ``mod/aimaking.rst``.

**Cambio: el cerebro adaptativo inyecta un contra entrenable; experto activado por defecto**

- **Problema**: ``adaptive`` solo reordenaba tipos ya escritos en la línea ``get``. El feudal experto de AoE2 es milicia + arqueros, ver caballería no añadía lanceros; la mayoría de mods no ponen ``brain adaptive`` en experto.
- **Cambio**: En una línea ``get`` militar, añade como máximo un tipo extra de ``can_train`` de los entrenadores propios que contraataque a los luchadores explorados (no en aperturas solo de aldeanos). Experto y pesadilla pasan a ``adaptive`` en ``set_ai``; el script aún puede ``brain plan``. Experto/pesadilla vainilla de ``res/ai.txt`` saltan con ``if_attacked`` / ``if_enemy dragon|flyingmachine|knight`` tras la primera oleada.
- **Alcance**: ``soundrts/ai_brain.py`` ``inject_counter_pairs``; ``worldplayercomputer.py`` ``set_ai`` / ``_follow_plan``; ``res/ai.txt``; ``mod/aimaking.rst``.

**Cambio: el cerebro adaptativo elige la mano por utilidad**

- **Problema**: Aun con ``adaptive``, cada turno seguía el script, empujaba ataques y pulsaba la edad a la vez; un raid en casa aún podía ``constant_attacks`` hacia fuera, y con pocos aldeanos se entrenaba ejército primero.
- **Cambio**: ``adaptive`` / ``utility`` puntúa defender, edad, eco, producir y atacar cada turno y usa solo esa mano (la recolección no cambia). Raids o enemigos en la plaza del ayuntamiento defienden; ahorrar para la edad se queda en casa y pulsa la edad; pocos aldeanos priorizan eco. ``brain plan`` sigue usando todas las manos.
- **Alcance**: ``soundrts/ai_brain.py`` ``choose_utility_goal``; ``worldplayercomputer.py`` ``_play_body``; ``mod/aimaking.rst``.

**Cambio: el ordenador divide ataques solo si el segundo frente aún supera el ratio**

- **Problema**: El ataque enviaba todo el grupo ocioso a la primera casilla ordenada y volvía, así que una segunda amenaza quedaba sin cubrir; partir a ciegas dejaba ambos frentes por debajo de ``attack_ratio``.
- **Cambio**: ``assign_attack_groups`` abre un frente solo si su amenaza es estrictamente mayor que la enemiga × ``attack_ratio``. Lo que no cubre otro frente vuelve al primero. Como máximo dos frentes. Una unidad no va a dos sitios.
- **Alcance**: ``soundrts/ai_brain.py`` ``assign_attack_groups``; ``worldplayercomputer.py`` ``_eventually_attack``; ``test_ai_attack_split.py``.

**Cambio: el ordenador elige la mano del turno con un árbol selector**

- **Problema**: las puntuaciones de utilidad eran cinco números y un máximo, así que la prioridad defender/eco inicial era difícil de leer y de extender con pasos ordenados.
- **Cambio**: ``tick_behavior_tree`` es un selector fijo: raid o enemigo en la plaza del ayuntamiento → defender; menos de 6 aldeanos → eco; ahorrar para la edad → edad; por debajo del objetivo de aldeanos → eco; ``constant_attacks`` con enemigos conocidos → atacar; si no, producir. ``brain tree`` comparte el árbol con ``adaptive``. La recolección no cambia.
- **Alcance**: ``soundrts/ai_brain.py`` ``BEHAVIOR_TREE``; ``worldplayercomputer.py`` ``brain``; ``mod/aimaking.rst``.

**Cambio: los ataques dejan primero una guarnición en casa**

- **Problema**: Tras elegir Atacar, los luchadores ociosos iban primero a la casilla enemiga con más amenaza. Una casa en calma (amenaza 0) quedaba última, el resto se iba al raid y la base se vaciaba. Defender solo saltaba cuando ya se percibía el raid.
- **Cambio**: ``peel_home_guard`` deja un grupo en casa si hay ayuntamientos. La guardia debe superar la amenaza enemiga en casa × ``attack_ratio`` (en calma queda 1 unidad con amenaza > 0). Si el ejército no puede cubrir casa, todos se quedan y no hay raid. Con guardia, como máximo un frente de raid (casa + raid = dos destinos); el resto del raid vuelve al raid, no a la guardia.
- **Alcance**: ``soundrts/ai_brain.py`` ``peel_home_guard`` / ``assign_attack_groups_with_home``; ``worldplayercomputer.py`` ``_home_base_places`` / ``_eventually_attack``; ``test_ai_attack_split.py``.

**Cambio: el centinela de casa no lo sustituye un recluta al tick siguiente**

- **Problema**: la guarnición volvía a partir a los ociosos por id cada tick. Un recluta nuevo con id menor pasaba a centinela y el que ya estaba en el ayuntamiento salía, dejando casa vacía hasta que el recluta volviera.
- **Cambio**: ``_sticky_guard_order`` deja primero a quienes ya están en casa o van hacia ella, luego los ``_home_guard_ids`` del tick anterior, y después el resto. Los de más en casa pueden salir cuando casa ya está cubierta.
- **Alcance**: ``soundrts/ai_brain.py`` ``_sticky_guard_order`` / ``peel_home_guard``; ``worldplayercomputer.py`` ``_home_guard_ids``; ``test_ai_attack_split.py``.

**Cambio: el cerebro adaptativo explora antes de entrenar ejército**

- **Problema**: el árbol podía ejecutar ``get`` militar antes de ver un luchador enemigo. Inyectar contras e ``if_enemy`` necesitan reconocimiento; los exploradores ya salían cada tick, pero la producción no esperaba.
- **Cambio**: Tras 6 aldeanos, si no hay enemigo de combate conocido, el selector usa ``scout``: sigue el eco y envía al explorador, no ejecuta el ``get`` del script y no ataca. Tras avistar, o ``SCOUT_THEN_PRODUCE_MS`` (60 s), vuelve a eco / atacar / producir. Defender, eco inicial y edad siguen primero.
- **Alcance**: ``soundrts/ai_brain.py`` ``_tree_scout`` / ``SCOUT_THEN_PRODUCE_MS``; ``worldplayercomputer.py`` ``_scout_sequence_started`` / ``_play_body``; ``mod/aimaking.rst``.

**Cambio: los scripts experto/pesadilla de AoE2 saltan al explorar**

- **Problema**: el motor ya tenía ``if_enemy`` / ``if_attacked`` y el experto/pesadilla vainilla de ``res/ai.txt`` los usaba; ``mods/aoe2/ai.txt`` seguía una sola línea por edad, ver caballería o arqueros no cambiaba el feudal.
- **Cambio**: En cada civ, experto y pesadilla, tras el primer ``attack`` feudal: ``if_attacked`` hace torres de vigilancia y lanceros; ``if_enemy cavalry`` entrena lanceros; ``if_enemy archer_unit`` entrena hostigadores. Luego vuelven a la línea de Castillo. Principiante a avanzado siguen lineales.
- **Alcance**: ``mods/aoe2/ai.txt``; ``mod/aimaking.rst``.

1.4.9.5
--------

**Cambio: la exploración automática ya no es una orden imperativa**

- **Problema**: marcar la exploración como cabeza de cola imperativa hacía que un movimiento o ataque normal a menudo se encolara y nunca se ejecutara; eso chocaba con «reanudar al quedar inactivo».
- **Cambio**: ``AutoExploreOrder`` deja de ser imperativa; las demás órdenes toman el relevo al instante. El indicador ``auto_explore`` sigue activo; ``decide()`` vuelve a emitir exploración al quedar inactivo. La IA sigue haciendo stop antes de requisar.
- **Alcance**: ``worldorders/computer.py``; comentarios de la cola.

**Cambio: Intro para exploración automática normal, Ctrl+Intro para imperativa**

- **Problema**: al dejar de ser imperativa, ya no se podía hacer que un explorador siguiera explorando hasta nueva orden.
- **Cambio**: Intro en habilitar exploración automática inicia exploración normal (se sustituye al instante; se reanuda al quedar inactivo). Ctrl+Intro inicia exploración imperativa (las órdenes normales se encolan detrás hasta detener, desactivar u otra orden imperativa). Al reemitir en idle se conserva el modo (``auto_explore_imperative``).
- **Alcance**: ``enable_auto_explore`` / ``disable_auto_explore``; reemisión en ``decide()``; cola de órdenes.

**Corrección: Auto Scout de aoe2 en las líneas de explorador/águila, no en Mangudai**

- **Problema**: la línea de águila no tenía Auto Scout; Mangudai lo tenía por error.
- **Cambio**: línea ``eagle_scout`` (incluido el águila azteca en Edad Oscura) ``can_auto_explore 1``; ``mangudai`` ``can_auto_explore 0``. La línea de caballería de exploración no cambia. Este mod no tiene Camel Scout; los camellos siguen sin él.
- **Alcance**: ``mods/aoe2/rules.txt``.

**Corrección: francos/británicos de aoe2 tenían mejoras de arquería en el establo**

- **Problema**: ballestero, arbalestero, hostigador de élite (y un caballería arquera pesada suelta) aparecían en ``can_research`` del establo; la lista del campo de tiro estaba vacía.
- **Cambio**: vueltos al campo de tiro; el establo conserva ganadería y la línea de caballería. Francos/británicos siguen sin anillo de pulgar ni CA pesada (DE). Identificadores: ``crossbowman`` ``arbalester``.
- **Alcance**: ``mods/aoe2/rules.txt`` campo de tiro y establo francos y británicos.


1.4.9.4
--------

**Corrección: cambiar la velocidad en Opciones no se aplicaba hasta reiniciar**

- **Problema**: ``Game.run(speed=config.speed)`` congelaba el valor al importar. Pasar de personalizado 6 a 1 en Opciones escribía ``SoundRTS.ini``, pero solo/campaña ``run()`` seguía usando el 6 del arranque.
- **Cambio**: leer ``current_game_speed()`` al iniciar la partida.
- **Alcance**: ``game.py`` ``run``; ``game_interface_base.py`` ``GameInterface``.

**Corrección: unirse después de que el anfitrión arrancara solo pitaba**

- **Problema**: abrir el menú de acciones de una sala en espera, esperar a que el anfitrión arranque y entonces elegir Unirse seguía enviando ``register`` con la instantánea antigua. El servidor respondía ``register_error``; el cliente solo pitaba.
- **Cambio**: si la partida ya está ``started``, el servidor envía ``game_already_started`` y el cliente anuncia que la partida ya ha empezado. Espectar no cambia.
- **Alcance**: ``serverclient.py`` ``cmd_register``; ``clientservermenu.py`` ``srv_game_already_started``; ``GAME_ALREADY_STARTED`` (5834).

**Corrección: la lista de salas avisaba maps / invitations**

- **Problema**: en la lista de salas (o su submenú), al arrancar el anfitrión se seguían enviando ``maps``, ``invitations`` y ``update_menu`` de vestíbulo. La lista no es ``ServerMenu``, así que las dos primeras daban WARNING; ``update_menu`` redibujaba el instantáneo viejo y seguía ofreciendo Unirse.
- **Cambio**: los menús anidados ignoran ``maps`` / ``invitations``; la lista pide ``list_rooms`` en ``update_menu``.
- **Alcance**: ``clientservermenu.py`` ``_ServerMenu`` ``srv_maps`` / ``srv_invitations``; ``RoomListMenu.srv_update_menu``.

**Cambio: velocidad de juego predeterminada en Opciones**

- **Problema**: solitario y campaña usaban ``speed`` de ``SoundRTS.ini``, pero Opciones no lo cambiaba y se quedaba en 1.
- **Cambio**: Opciones → **Velocidad de juego predeterminada**: 1, 1.5, 2, 2.5, 3, 3.5, 4, y **Personalizado** para escribir 0.1–10. Se guarda como ``speed``. El multijugador sigue eligiendo al crear la sala.
- **Alcance**: ``config.py`` ``game_speed_type``; ``clientmain.py`` ``default_game_speed_menu``; ``DEFAULT_GAME_SPEED`` (5835–5837).

**Cambio: voz de accesibilidad y visualización en Opciones**

- **Problema**: la voz de accesibilidad solo estaba en el menú de partida / F4, y la vista de mapa solo con Ctrl+F2.
- **Cambio**: Opciones tiene **Voz de accesibilidad** y **Visualización**; Intro las conmuta. Misma config (``speech_enabled``, ``display_enabled``). Ctrl+F2 y F4 del menú siguen.
- **Alcance**: ``clientmain.py`` ``options_menu``; ``DISPLAY_TOGGLE`` (5838).


1.4.9.3
--------

**Corrección: el espectador en multijugador robaba ids de entidad**

- **Problema**: crear el jugador espectador consumía ``world.get_next_id()``, así que las unidades entrenadas o construidas después tenían un id más alto que en la partida real. Las órdenes humanas eligen por id, así que el historial ``all_orders`` golpeaba el objetivo equivocado; el orden de ``active_objects`` por id también podía divergir.
- **Cambio**: tras crear el espectador se restaura la secuencia numérica de ids y se le marca ``pure_spectator``. Sigue sin consumir ``world.random`` ni ocupar un hueco de jugador.
- **Alcance**: ``game.py`` ``_create_spectator_player``; prueba headless ``test_multiplayer_spectate.py``.

**Corrección: el espectador repetía «está espectando» y luego se quedaba mudo**

- **Problema**: el retraso de puesta al día oscilaba en el umbral y volvía a anunciar ``YOU_ARE_SPECTATING``. Restaurar el audio solo con cola 1 dejaba el espectador en vivo mudo (la cola suele quedar en 2–3); flechas/Tab/F10 parecían muertas hasta volver al vestíbulo.
- **Cambio**: se anuncia una sola vez y se restaura el audio al estar dentro del umbral; ``spectate_success`` tardío se ignora en silencio. En partida, ``spectator_joined`` / ``spectator_left`` se anuncian en vez de un WARNING.
- **Alcance**: ``game_interface_base.py``, ``worldclient.py``.

**Corrección: al entrar no había casilla y las flechas no hacían nada**

- **Problema**: el espectador puro no tiene unidades, así que ``interface.place`` quedaba vacío hasta PageUp / PageDown.
- **Cambio**: la cámara abre en la casilla inicial de un jugador real.
- **Alcance**: ``game_navigation._initial_observer_place``.

**Cambio: una lista de salas en el vestíbulo, contraseña opcional para unirse y espectar**

- **Problema**: pública/privada era confuso, y espectar vivía en otro menú. «Pública» invitaba a todos; las privadas solo por invitación.
- **Cambio**: al crear ya no se elige pública/privada: después del mapa/velocidad/tregua se pone contraseña o se omite. El vestíbulo tiene una **lista de salas**: las que esperan se pueden unir o espectar (el espectador espera a que el anfitrión arranque), las empezadas se espectan. Las salas con contraseña siguen en la lista; unirse y espectar piden la clave. Los invitados no la necesitan al unirse. El anfitrión sigue pudiendo invitar.
- **Alcance**: ``serverroom.py``, ``serverclient.py``, ``clientservermenu.py``, ``room_password.py``; prueba ``test_open_rooms_lobby.py``.

**Corrección: la espera de espectador no tenía salir y Esc no hacía nada**

- **Problema**: el menú de espera no aplicaba ``make_menu()``, así que no había opciones. Esc solo confirma el último ítem.
- **Cambio**: al entrar se aplica «salir / dejar esta partida»; Esc lo confirma como en el menú de invitado.
- **Alcance**: ``clientservermenu.py`` ``WaitingToSpectateMenu``.

**Corrección: «está espectando» se cortaba con el anuncio de casilla**

- **Problema**: al terminar el catch-up, ``voice.info()`` encolaba ``YOU_ARE_SPECTATING`` y el siguiente ``voice.item()`` lo interrumpía.
- **Cambio**: se habla con ``voice.alert()`` para que termine antes de los ítems; sigue anunciándose una sola vez.
- **Alcance**: ``game_interface_base.py`` ``_update_catch_up_audio``.


1.4.9.2
--------

**Cambio: rebote por reglas (Glaive del Mutalisk)**

- **Problema**: el motor tenía splash circular y penetración en línea, pero no un salto a enemigos cercanos con daño decreciente; el Mutalisk era de un solo objetivo.
- **Cambio**: ``rdg_bounce`` / ``mdg_bounce`` (saltos extra), ``*_bounce_range`` (0 = alcance de ataque), ``*_bounce_decay`` (porcentaje que queda; 0 = 33, p. ej. 9→3→1). Solo tras el impacto principal; no hiere aliados; no se golpea dos veces en la misma cadena; filtros ``rdg_targets``.
- **Alcance**: ``combat/bounce.py`` y combate; Mutalisk StarCraft ``rdg_bounce 2``, alcance 3, decay 33.

**Cambio: Lurker y Coloso StarCraft con penetración en línea**

- **Problema**: existía ``rdg_pierce_line`` estilo escorpión AoE2, pero el mod no tenía Lurker ni Coloso.
- **Cambio**: Lurker Den + Lurker / Lurker enterrado (ancho 0.5); Robotics Facility / Robotics Bay + Coloso (ancho 0.6). El Hydralisk transforma y la larva puede mejorar; la IA expert / nightmare los construye.
- **Alcance**: ``mods/starcraft/rules.txt``, UI, IA.

**Cambio: extras del escorpión AoE2 al 50 % tras la armadura**

- **Problema**: los golpes extra de penetración usaban daño completo, no el original (objetivo apuntado lleno, el resto la mitad tras armadura, como flecha desviada).
- **Cambio**: ``rdg_pierce_decay`` / ``mdg_pierce_decay`` es el porcentaje que queda en extras tras la armadura; 0 = 100 %. Escorpión / Escorpión pesado usan 50. Lurker / Coloso lo omiten y siguen a pleno en la línea.
- **Alcance**: ``combat/pierce_line.py``, ``hit_scale`` de ``receive_hit``; ``mods/aoe2/rules.txt``.

**Cambio: la pantalla de atributos muestra penetración en línea, rebote y campos de pasto**

- **Problema**: penetración en línea, rebote y el pasto AoE2 solo existían en reglas; la pantalla de atributos no los listaba.
- **Cambio**: si las reglas están puestas, lista los campos (omite los vacíos):

  - Penetración: ``rdg_pierce_line`` / ``mdg_pierce_line``, ``*_pierce_width``, ``*_pierce_max``, ``*_pierce_decay`` (0 muestra 100 %)
  - Rebote: ``rdg_bounce`` / ``mdg_bounce``, ``*_bounce_range``, ``*_bounce_decay`` (0 muestra 33 %)
  - Pasto / generación: ``spawns_unit``, ``larva_spawn_time``, ``larva_cap``, ``spawn_player_cap``, ``spawn_immediate``; almacenable ``storable_resource_types``; oveja ``claimable``; pastor ``can_herd``

- **Alcance**: pantalla de atributos, ``msgparts`` 5800–5821.

**Cambio: las mejoras de línea reescriben la cola de producción (AoE2 DE)**

- **Problema**: investigar Onager solo transformaba mangoneles en el campo; los que seguían en cola en el taller salían como mangoneles.
- **Cambio**: al completar, las órdenes ``train`` de la misma línea pasan a la forma nueva; al salir se resuelve el nivel más alto desbloqueado. Coste y tiempo restante ya pagados no cambian.
- **Alcance**: ``apply_unit_line_upgrade``, ``TrainOrder.complete``.

**Corrección: los exploradores águila aztecas no pasaban a guerreros águila**

- **Problema**: la línea de milicia tenía ``can_upgrade_to man_at_arms``; el explorador águila tenía ``can_upgrade_to`` vacío. Investigar guerrero águila no transformaba a ``aztec_eagle_scout``.
- **Cambio**: ``eagle_scout`` → ``eagle_warrior`` → ``elite_eagle_warrior``; jaguar → élite. El águila azteca de Edad Oscura ``is_a eagle_scout`` hereda la cadena.
- **Alcance**: ``mods/aoe2/rules.txt``.


1.4.9.1
--------

**Corrección: el PC de CrazyMod en pra1 se congelaba en el ayuntamiento**

- **Problema**: ``get chatelet 10 serf`` no terminaba: el ayuntamiento propio se trataba como soldado reservado para el cuartel, y los trabajadores que lo construyen contaban como cuartel ya poseído; el PC solo imprimía ``vermine_nm_loop``.
- **Cambio**: las líneas ``get`` de edificios propios se completan; un ayuntamiento de trabajador no es un cuartel. Las invocaciones por habilidad (``can_use_skill`` → ``termitiere``) cuentan como fabricantes.
- **Alcance**: plan del PC y fabricantes; la IA zerg de CrazyMod quita ``get larve`` extra (el criadero genera larvas).

**Corrección: habilidades sin objetivo (larva) no hacían nada**

- **Problema**: ``effect_target`` vacío dejaba ``UseOrder`` sin objetivo (``a_larve`` de CrazyMod).
- **Cambio**: sin objetivo / ``self`` se aplica al lanzador.
- **Alcance**: ``worldorders/skills.py``.

**Cambio: unidades a distancia de CrazyMod con velocidad de proyectil**

- **Problema**: faltaba ``rdg_projectile_speed``; los disparos impactaban al instante.
- **Cambio**: se añade ``rdg_projectile`` / ``rdg_projectile_speed`` según el alcance.
- **Alcance**: ``mods/crazyMod9beta10/rules.txt``.

**Cambio: la IA de StarCraft usa los nombres del mod**

- **Problema**: ``ai.txt`` pedía ``peasant`` / ``footman`` / ``townhall`` del paquete base.
- **Cambio**: scripts terran/protoss/zerg con SCV, sonda, zángano, marine, etc. ``addon_grants_train`` cuenta como fabricante (``get tank`` construye la fábrica).
- **Alcance**: ``mods/starcraft/ai.txt`` y búsqueda de fabricantes.

**Cambio: mapas StarCraft con minerales/vespeno; el peasant inicial aparece**

- **Problema**: mapas con ``goldmines`` / ``woods``; ``peasant`` inicial no existe (``couldn't create an initial unit``).
- **Cambio**: mapas multijugador con ``mineral_field`` / ``geyser``; la tabla de facción mapea ``peasant`` a SCV / sonda / zángano.
- **Alcance**: mapas multi, ``equivalent_type``, parseo inicial.

**Cambio: tiempos y recolección StarCraft alineados con SC2 Faster**

- **Problema**: tiempos y recolección seguían más cerca de SC1.
- **Cambio**: SC2 Faster (5 minerales, 4 gas / 2 agotado, géiser 2250); proyectiles a distancia.
- **Alcance**: ``mods/starcraft/rules.txt``.

**Corrección: el PC principiante en jl1 alternaba oro y madera**

- **Problema**: el feudal pedía oro y madera; cada turno robaba a los mismos campesinos, los viajes no acababan.
- **Cambio**: no se roba a un trabajador de otro recurso que aún falta y no supera su tope.
- **Alcance**: ``_send_workers_toward_resources``.

**Corrección: ``time_cost -5`` feudal saltaba 2 y 8 en la barra**

- **Problema**: el bonus se aplicaba dos veces (jugador + ``_phase_bonus_pool``); el peón de 12s pasaba a 2s y la barra ``0 1 3 4 5 6 7 9 10``.
- **Cambio**: el pozo solo guarda stats de combate; se rellenan los ``completeness`` 0–10 saltados.
- **Alcance**: pozo de era y ``ProductionOrder``.

**Corrección: el primer desbloqueo de logro anunciaba también repetición**

- **Problema**: ``evaluate_new_unlocks`` escribía ``once_keys`` antes de ``evaluate_repeat_completions``.
- **Cambio**: primero repeticiones, luego desbloqueos. El soldado raso sigue con 0 huecos de cartas (el teniente tiene 1).
- **Alcance**: ``process_game_end_achievements``.

**Corrección: pintar con la paleta de terreno de la consola**

- **Problema**: el bosque no tenía ``is_dynamic 1`` y al pintar se bloqueaba el terreno. El pincel de mina soltaba la madera. Pintar bosque tras un lago buscaba espacio como agua.
- **Cambio**: bosque dinámico; la paleta cambia tierra/agua antes de colocar recursos; minas y árboles sin colisión.
- **Alcance**: aplicación de paleta, ``ensure_resources``; ``forest`` en base / AoE2 / StarCraft / CrazyMod.


1.4.9.0
--------

**Cambio: ``*_vs`` de splash se aplica a la unidad alcanzada**

- **Problema**: ``mdg_splash_vs`` / ``mdg_splash_decay_min_vs`` usaban el objetivo apuntado para cambiar todo el pozo.
- **Cambio**: ``mdg_splash`` / ``rdg_splash`` sigue repartido al azar; ``*_splash_vs`` y ``*_splash_decay_min_vs`` aplican a **cada unidad salpicada**. Igual en splash de carga.
- **Alcance**: ``combat/splash.py`` y splash de carga.

**Equilibrio: restaurar el daño DE de la línea mangonel**

- **Problema**: 1.4.8.7 recortó ~25% asumiendo splash completo por objetivo; el splash es un pozo compartido.
- **Cambio**: Mangonel / Onager / Siege Onager vuelven a 40 / 50 / 75; ``mdg_splash`` igual al cuerpo a cuerpo.
- **Alcance**: línea mangonel en ``mods/aoe2/rules.txt``.

**Equilibrio: el splash de AoE2 iguala el ataque principal**

- **Problema**: mangonel ya usaba ``mdg_splash`` = cuerpo a cuerpo; cañón de asedio, galeones de cañón, dromon, barcos tortuga, Warwolf, elefantes/arietes y torres de bombardas tenían splash ``1`` (bandera).
- **Cambio**: el pozo de splash iguala ``mdg`` / ``rdg``; Logistica 9/12; torre de bombardas 120 y radio 0.5. Petardos y barcos de demolición ya estaban bien.
- **Alcance**: ``mods/aoe2/rules.txt``.

1.4.8.9
-------

**Corrección: crash del PC al requisar barcos de pesca para andamios terrestres (``KeyError: deep_fish()``)**

- **Problema**: la reparación de obras olvidadas requisaba cualquier ``Worker``, incluidos barcos en ``deep_fish``. ``_gathered_deposits`` solo cuenta campesinos; al restar petaba.
- **Cambio**: los trabajadores de agua no van a andamios de tierra; el recuento de recolección solo baja si la orden se acepta y el yacimiento estaba registrado.
- **Alcance**: ``order()`` de reparación del PC.

**Corrección: las reglas de perforación del escorpión se perdían al cargar**

- **Problema**: ``rdg_pierce_line`` / ``rdg_pierce_width`` estaban en reglas y tablas, pero ``Soldier``/``Creature`` no tenían el atributo; se advertía y se borraban.
- **Cambio**: campos de perforación en ``Creature`` y en instancias; escorpión / escorpión pesado aoe2 conservan los flags.
- **Alcance**: atributos de unidad y escorpiones aoe2.

**Corrección: recolectar pez de costa en memoria de niebla avisaba al mover el objeto real**

- **Problema**: sin visión del agua, el gather usaba una copia de ``shore_fish``; al vaciarla ``delete()`` de la copia y el aviso ``Will move the real object instead of its memorized version``.
- **Cambio**: ``extract_resource`` sobre memoria descuenta el yacimiento real.
- **Alcance**: recolección de yacimientos (pez de costa, etc.).

**Corrección: el menú de unidades (mago, etc.) petaba si ``player`` era None**

- **Problema**: ``EnableAutoExplore.is_allowed`` leía ``unit.player.is_human``; memoria de niebla, cadáveres y unidades sin dueño tienen ``player is None`` y lanzaban ``AttributeError``. ``_menu`` abortaba el bucle y se perdían órdenes posteriores.
- **Cambio**: si falta ``player``, se trata como no humano y se devuelve False; misma guarda al desactivar auto-exploración y en la del PC.
- **Alcance**: menú de órdenes de unidad.

**Corrección: crash del menú de órdenes en EnableAutoExplore cuando ``player`` es None (mago)**

- **Problema**: ``EnableAutoExplore.is_allowed`` leía ``unit.player.is_human``; memoria de niebla, cadáveres y unidades sin dueño tienen ``player is None`` y lanzaban ``AttributeError``. ``_menu`` capturaba todo el bucle y se perdían órdenes posteriores.
- **Cambio**: devolver False si ``player`` es None o no es humano; misma guarda al desactivar auto-exploración y en auto-exploración del PC.
- **Alcance**: menú de órdenes (conmutador de auto-exploración).


1.4.8.8
-------

**Cambio: revertir «ataque cuerpo a cuerpo 0 vs armadura negativa»**

- **Problema**: permitir ``mdg 0`` contra ``mdf`` negativo hacía raro el «ataque 0».
- **Cambio**: ``mdg == 0`` (sin explode) ya no inicia melee; se mantiene ``max(1, ataque−armadura)``. Los arqueros aoe2 sin ``mdg_range`` melee gratis.
- **Alcance**: puertas de ataque / caché AI / arqueros aoe2. Perforación de escorpión y nerf de mangonel de 1.4.8.7 se conservan.

**Mejora: atributos «tecnologías usables» filtradas a las investigables de la civ**

- **Problema**: ``can_use_tech`` a menudo incluye tecnologías únicas ajenas para efectos, y los atributos las leían.
- **Cambio**: la lista solo muestra lo que esta civ puede investigar (más ``team_share_research`` aliado y ya investigado). La aplicación real y el compartir aliado no cambian. Techs de arquería del aserradero compartido (base / crazyMod) siguen listándose.
- **Alcance**: lista de atributos e índices de navegación.


1.4.8.7
-------

**Mejora: perforación en línea de proyectiles (escorpión), por reglas**

- **Problema**: el escorpión de AoE2 debe atravesar unidades en la línea de tiro; solo había splash circular.
- **Cambio**: ``rdg_pierce_line`` / ``mdg_pierce_line``, ``*_pierce_width``, ``*_pierce_max``. Golpes extra a lo largo del segmento (sin el objetivo principal). aoe2 scorpion / heavy scorpion con ``rdg_pierce_line 1``.
- **Alcance**: combate y escorpiones aoe2; el splash sigue sin aliados.

**Equilibrio: menos daño de mangonel (sin fuego amigo)**

- **Problema**: el splash ya no hiere aliados; el daño base DE dejaba la línea demasiado fuerte.
- **Cambio**: mangonel / onager / siege onager ~−25% (40→30, 50→38, 75→56).
- **Alcance**: ``mods/aoe2/rules.txt``.

**Mejora: ataque cuerpo a cuerpo 0 puede golpear armadura negativa (arietes)**

- **Problema**: ``mdg 0`` se bloqueaba antes de la armadura; arietes con ``mdf -3`` no recibían 3.
- **Cambio**: con ``mdg_range`` (o explode) se permite melee si el daño tras armadura > 0. Monjes sin rango melee no. Arqueros / skirmishers / arqueros a caballo con ``mdg_range 1``. 0 vs 0 armadura sigue en mínimo 1.
- **Alcance**: puertas de ataque / aoe2 arqueros y arietes.


1.4.8.6
-------

**Corrección: aoe2 Hand Cannoneer entrenable en el Campo de tiro**

- **Problema**: los Hand Cannoneer no salían en la lista de entrenamiento; algunas civs los ponían en ``can_research`` y solo pedían Edad Imperial (sin Química).
- **Cambio**: ``hand_cannoneer`` exige ``imperial_age chemistry``; el Campo genérico y las civs que lo tienen lo listan en ``can_train`` (bizantinos, japoneses, francos, teutones, portugueses, malíes, …). Britanos, chinos, mongoles, vikingos, vietnamitas, aztecas y celtas siguen sin ellos (árbol DE).
- **Alcance**: ``mods/aoe2/rules.txt`` Campo de tiro y Hand Cannoneer.

**Corrección: el detalle de «puede construir» resuelve el edificio de la civ**

- **Problema**: el menú guarda nombres genéricos (p. ej. ``aoe_castle``). Al abrir el detalle se leía el cascarón genérico: el castillo britano solo mostraba el Trebuchet hasta construirlo (Longbowman).
- **Cambio**: ``_show_unit_detail`` usa ``resolve_buildable_type`` (``aoe_castle`` → ``briton_castle``, etc.) para que entrenar/investigar coincidan con el edificio real.
- **Alcance**: detalles de tipo desde puede construir / puede entrenar.

**Corrección: el detalle de tipo aplica bonos de edad / civ**

- **Problema**: al mirar milicia, arquero, etc. desde puede entrenar solo se veían stats base, sin armadura de proyectil malí, alcance britano u otros bonos ``on_phase``.
- **Cambio**: el proxy de detalle reutiliza ``Player._phase_bonus_pool`` con ``Phase.apply_pool_*`` como al crear unidades.
- **Alcance**: detalles de tipo (no tech/habilidad).


1.4.8.5
-------

**Mejora: el recuadro prioriza militares; los sprites apiñados se reducen**

- **Problema**: el arrastre seleccionaba aldeanos, soldados y edificios a la vez, a diferencia de Age of Empires II DE. Los PNG de ``ui/map`` son mayores que el punto de colisión y se tapan.
- **Cambio**: si el recuadro tiene militares (``class soldier``), solo militares; si no, trabajadores (``class worker``); si no, edificios. El clic no cambia. Los sprites se encogen si hay muchos en la misma casilla, con un punto de color de equipo.
- **Alcance**: recuadro con ratón Ctrl+F2 / F8 y dibujo del mapa. Teclado y TTS igual.

**Mejora: animaciones spritesheet de unidades (Spine opcional)**

- **Problema**: ``ui/anims/`` solo tenía documentación; Ctrl+F2 seguía con PNG estáticos de ``ui/map``; ``go`` no activaba ``walk``.
- **Cambio**: ``python tools/gen_unit_anims.py`` genera hojas 4 direcciones (idle/walk/attack/gather) para tipos móviles base y aoe2. ``go``/``use`` → ``walk``; ``dirs: 4`` en meta; ``backend: spine`` vuelve al spritesheet de la misma carpeta sin runtime.
- **Alcance**: ``game_unit_anim.py``, ``res/ui/anims/``, ``mods/aoe2/ui/anims/``. TTS / juego a ciegas sin cambios.

**Corrección: granja en auto-cultivo ya no muestra «empezar auto-cultivo» de más**

- **Problema**: con la granja ya en modo auto-cultivo (incluso entre replantíos), la carta mostraba «empezar auto-cultivo» y «parar cultivo» a la vez.
- **Cambio**: si ``current_production_mode`` ya es ``auto``, ocultar el comando de inicio y dejar solo parar. Igual para ``auto_produce`` / ``manual_produce``.
- **Alcance**: menús ``AutoCultivateOrder`` / ``StopCultivateOrder`` y producción equivalente.

**Corrección: el comando por defecto del aldeano sobre granja es gather, no go**

- **Problema**: con un aldeano seleccionado, clic derecho en granja emitía ``go`` en lugar de ``gather``.
- **Cambio**: ``Worker.get_default_order`` comprueba depósitos/edificios recolectables (granjas con ``can_gather_building``) antes del ``go`` genérico para unidades vivas.
- **Alcance**: clic derecho por defecto del aldeano; objetivos vacíos o prohibidos siguen con ``go``.

**Corrección: alias gratuitos de granja francos aoe2 no cumplían el requisito padre**

- **Problema**: tras investigar ``frank_horse_collar`` (``is_a horse_collar``, gratis), Arado pesado / Rotación seguían pidiendo ``horse_collar`` / ``heavy_plow``. Otras civs con el nombre padre iban bien.
- **Cambio**: ``player.has()`` cuenta ``is_a`` / ``expanded_is_a`` de mejoras investigadas. Techs de granja gratis (bono franco) sin cambio.
- **Alcance**: requisitos de investigación (alias de civ).


1.4.8.4
-------

**Rendimiento: vista de mapa Ctrl+F2 y simulación del mundo**

- **Problema**: con Ctrl+F2 y muchos ordenadores, pintar el mapa y actualizar el mundo no llegaban a tiempo real. La ruta caliente usaba ``__getattr__`` de EntityView, reconstruía la niebla cada tick y reclasificaba cada objeto y sprite. ``decide`` y el espacio de casilla corrían demasiado.
- **Cambio**: la vista lee tipo y coordenadas del modelo (``stamp_map_view_cache``, ``_map_kind``). ``display_objects`` pinta por capas; los recursos omiten animación de unidad y barras de vida. La niebla salta objetos sin cambio y guarda ``is_memory``, sprites y etiquetas. ``memory_for_display`` se guarda por tick. Unidades ociosas retrasan ``decide`` (``_next_decide_time``). Las casillas guardan ``used_square_space``. Los estados sin combate van por una vía barata. El recorte por celda (``visible_cell_range``) se probó; el bucle de objetos fue más lento y no se conservó.
- **Alcance**: vista Ctrl+F2, niebla del cliente, actualizaciones del ordenador. TTS y reglas de juego sin cambios.


1.4.8.3
-------

**aoe2: arte HUD / mapa y conjuntos de arquitectura DE**

- **Problema**: el mod Age of Empires II DE no tenía PNG propios de carta de órdenes ni de mapa; Ctrl+F2 caía en el arte base. Las civilizaciones comparten tipos como ``militia``; un miliciano distinto por civ no coincide con DE (conjuntos regionales, no IDs por civ).
- **Cambio**: las capas de recursos posteriores cubren PNG del mismo nombre. aoe2 incluye ``mods/aoe2/ui/icons`` y ``ui/map``. Geometría inicial: ``python tools/gen_aoe2_hud_icons.py``; PNG propias no necesitan el script. ``ui/architecture.txt`` agrupa civs (p. ej. ``western_european``); se busca ``ui/map/<conjunto>/<tipo>.png``. Civs del mismo conjunto comparten arte. Depósitos y fauna neutrales quedan en la raíz. Los RGB (``rim``, etc.) solo afectan al generador. Mods estilo StarCraft con tipos distintos por raza (``marine`` / ``zergling`` / ``zealot``) no necesitan subcarpetas de arquitectura.
- **Alcance**: carga de PNG HUD/mapa; arte aoe2 y ``architecture.txt``. TTS / juego a ciegas sin cambios.


1.4.8.2
-------

**aoe2: pesca según rules (peces de orilla / mar profundo)**

- **Problema**: el mod DE solo tenía viveros de barco pesquero. No había yacimientos de orilla ni de mar profundo; los aldeanos no pescaban desde tierra. El muelle y el vivero eran feudales, así que no había pesca en Edad Oscura.
- **Cambio**: un yacimiento con ``gather_from_shore 1`` lo recolectan trabajadores de tierra en una casilla terrestre adyacente. aoe2: ``shore_fish`` (200 comida) y ``deep_fish`` (225, solo barcos). Redes de enmalle y el ritmo japonés cubren las tres fuentes. Muelle y vivero en Edad Oscura (transporte / galera / nao mercantil siguen feudales).
- **Alcance**: recolección/IA/mapas aleatorios; rules aoe2 y mapas de agua.

**Corrección: recolectar / construir / reparar / depositar suenan en el objetivo**

- **Problema**: los bucles iban en el aldeano, así que el estéreo sonaba en el trabajador. La pesca de orilla sonaba en tierra.
- **Cambio**: ``noise_when_exploiting_*`` / ``noise_when_building`` (opcional ``noise_when_repairing``) en el trabajador; coordenadas en el yacimiento o edificio. ``store_resource1`` … en aldeano/barco **o** almacén; si hay ambas, gana el trabajador. Estéreo en el almacén. ``store_resource_0`` está obsoleto.
- **Alcance**: todos los mods.

**Corrección: los mapas con solo starting_squares siempre usaban un nacimiento fijo**

- **Problema**: los mapas multijugador de AoE2 DE listan ``starting_squares`` y omiten ``starting_units`` (valores de la raza). Los huecos vacíos perdían la casilla, así que el centro urbano / aldeanos de la facción usaban siempre ``starting_squares[índice_de_jugador]``. ``random_starts 1`` no barajaba.
- **Cambio**: cada ranura de nacimiento recuerda su casilla. Con inicios aleatorios por defecto se barajan esas casillas y los valores de la raza caen en la sorteada. ``random_starts 0`` sigue el orden de la lista.
- **Alcance**: todos los mapas que usan ``starting_squares`` sin unidades por ranura (incluido aoe2).


1.4.8.1
-------

**Mejora: el alcance al reclamar ovejas coincide con AoE2 DE (4 m + radios de colisión)**

- **Problema**: las ovejas usaban ``claim_range 12000`` (un cuadrado entero de 12 m), mucho más que el radio de búsqueda de DE (~4 casillas). El cuadrado de 12 m es una celda de navegación para juego sin ver; las coordenadas siguen continuas, unos 1 m por casilla. El reclamo comparaba solo centros, sin radios de colisión.
- **Cambio**: las ovejas usan ``claim_range 4000`` (~4 m). Reclamar/robar es borde a borde: distancia entre centros ≤ ``claim_range`` + ambos ``radius`` (175 mm cada uno si hay colisión).
- **Alcance**: rules base y ovejas aoe2; todo ganado ``claimable`` con ``claim_range``.

**Corrección: los nombres numéricos de partidas/replays se leían como IDs de tts.txt**

- **Problema**: al renombrar una partida a ``1`` se decía «estás» / «you are» (id 1 de tts.txt) en lugar del número 1. Lo mismo en los replays.
- **Cambio**: los nombres elegidos por el jugador (partidas y replays, incluida la confirmación al borrar) usan ``literal_text_msg``. Los nombres automáticos ``replayN_timestamp`` y los archivos antiguos solo con marca de tiempo larga siguen leyendo la hora y el índice.
- **Alcance**: menús de cargar partida y de replay.


1.4.8.0
-------

**Corrección: la TTS de un buff al recogerlo leía milipuntos de vida**

- **Problema**: en td2, recoger una espada decía daño cuerpo a cuerpo +7000000. Las rules ``stat mdg`` / ``v 7000`` guardan 7_000_000 milipuntos; el anuncio tomaba ese valor interno como el de pantalla.
- **Cambio**: los buffs temporales dividen las stats de precisión (hp, mdg, etc.) por ``PRECISION`` antes de la TTS. Los acumuladores de producción siguen en unidades de pantalla.
- **Alcance**: TTS al ganar un buff en todos los mods.

**Ordenador: atraer presas que contraatacan al depósito de comida antes de matarlas**

- **Problema**: los aldeanos ociosos atacaban animales ``is_huntable`` in situ. Los jabalíes con ``pursue_attacker`` pelean en el campo. No había «golpear una vez y arrastrar a casa».
- **Cambio**: un cazable que no es ``herdable`` / ``claimable`` y tiene ``pursue_attacker`` (jabalíes aoe2) recibe un golpe; el aldeano corre a un edificio que guarda el recurso 3 (centro urbano, molino, etc.) y lo mata allí. Los cazables que no contraatacan (ciervos) se siguen matando in situ. Las ovejas se siguen llevando al depósito. Sin nombres de tipo fijos. El corredor no se gira a pelear de camino.
- **Alcance**: jugadores ordenador; mods con esos flags (incluido aoe2).

**Asignación de teclas: estado del recurso 4**

- **Problema**: aoe2 ya asignaba la piedra a Mayús+X, pero el catálogo de reasignación solo listaba los recursos 1–3.
- **Cambio**: los catálogos global y clásico incluyen el estado del recurso 4. En aoe2 el valor por defecto sigue siendo Mayús+X.
- **Alcance**: reasignación de teclas; id TTS 5508.

**Teclas clásicas: Mayús derecho+C / B copian la voz secundaria**

- **Problema**: las teclas por capas podían copiar la voz secundaria al portapapeles; el ``legacy_bindings.txt`` clásico no tenía esas teclas.
- **Cambio**: ``res/ui`` y ``mods/aoe2/ui`` ``legacy_bindings.txt`` añaden Mayús derecho+C copiar y Mayús derecho+B añadir al portapapeles la voz secundaria.
- **Alcance**: esquema de teclas clásico.


1.4.7.9
-------

**Mejora: al reclamar/robar ovejas se anuncia la civilización y si es enemigo**

- **Problema**: reclamar o robar una oveja siempre decía «oveja , reclamado», sin saber qué civilización se la llevaba.
- **Cambio**: la reclamación propia sigue corta. Si un enemigo se la lleva (y ves al que reclama) se dice «oveja reclamada bizantinos , enemigo»; un aliado nombra la civ y «aliado». Mods de una sola facción omiten el nombre de civ pero siguen diciendo enemigo/aliado. En la niebla, si no ves al que reclama, no hay anuncio.
- **Alcance**: TTS del cliente; todos los mods con ganado ``claimable`` (incluidas las ovejas aoe2).

**Mejora: al capturar edificios se anuncia el nombre y la cantidad (igual que las muertes)**

- **Problema**: la captura solo reproducía un sonido, sin decir qué edificio se había tomado.
- **Cambio**: si pierdes el tuyo: «1 ayuntamiento ocupado». Si tomas uno enemigo: «1 centro urbano capturado». Varios del mismo tipo en el mismo momento: «2 cuarteles ocupados / capturados». La cantidad sigue las muertes: los tipos con número la incluyen; los ``no_number`` únicos omiten el «1». Ver a otros capturar sigue siendo solo el sonido.
- **Alcance**: TTS del cliente; todos los edificios capturables (incluidos muros, puertas y centros urbanos aoe2).


1.4.7.8
-------

**Corrección: el servidor seguía mostrando la partida en curso después de terminar**

- **Problema**: al acabar una partida multijugador, el cliente a veces no enviaba ``quit_game`` (error al leer la puntuación, fallo al cargar el mapa, o el comando iba después del recuento). Si alguien seguía en el vestíbulo, la sala permanecía en la lista de partidas en curso / espectar.
- **Cambio**: se da de baja la sala antes de la TTS de puntuación; al salir de la UI de partida se envía ``quit_game`` otra vez si no se había enviado. Los comandos del vestíbulo y una limpieza del servidor cierran salas sin nadie jugando. Un ``quit_game`` duplicado desde el vestíbulo se ignora (sin aviso).
- **Alcance**: servidor y cliente multijugador.

**Empaquetado: la instalación de Windows ya no duplica Tcl/Tk**

- **Problema**: ``tcl8`` / ``tcl8.6`` / ``tk8.6`` estaban en la raíz de la instalación y también en ``share/``, copias idénticas, unos 5 MB de más.
- **Cambio**: solo se conserva la copia de cx_Freeze en ``share/``; la ventana de actualización prefiere ``share/``.
- **Alcance**: paquete de Windows.


1.4.7.7
-------

**Motor: andanada de guarnición del edificio (por reglas, sin tipo de arma)**

- **Problema**: los centros urbanos aoe2 vacíos seguían disparando (daño a distancia del edificio), a diferencia de DE. Las +5 disparos teutones con el centro vacío y Tigui maliense +8 no se podían expresar en rules. Un campo llamado arrows no valdría para un edificio de cañón.
- **Cambio**: con ``garrison_shots 1``, disparos = ``base_shots`` + unidades de guarnición que disparan, tope ``max_garrison_shots`` (por defecto 10). Un edificio vacío con ``base_shots 0`` no dispara; teutones ``base_shots 5``; Tigui usa el ``effect bonus base_shots 8`` existente. El tipo de daño sigue siendo el ``rdg`` del edificio (flecha, cañón u otro a distancia). La andanada es del edificio, no disparos de pasajeros. El motor no comprueba nombres de civilización.
- **Alcance**: todos los mods; los centros urbanos aoe2 lo activan. Castillos y torres siguen disparando vacíos.

**aoe2: malienses**

- **Problema**: el mod no tenía la civilización maliense.
- **Cambio**: decimotercera civ. Edificios −15 % de madera salvo granjas; milicia/lanceros del cuartel +1/+2/+3 de armadura perforante Feudal/Castillo/Imperial (no Gbeto); aldeanos entregan +10 % de oro; investigación universitaria de equipo 80 % más rápida (``team_on_phase`` + ``time_cost -44%``). Unidad única Gbeto; tecnología de castillo Tigui (200 comida 300 madera, ``base_shots`` +8 en el centro); tecnología imperial Farimba (cuerpo a cuerpo de caballería +5). Introducción ``8532``.
- **Alcance**: mod aoe2.

**aoe2: las cáscaras de edificios de civ no tenían título de estilo**

- **Problema**: cáscaras como ``malian_barracks`` no heredaban título, así que el edificio terminado no tenía nombre. Granjas/centros teutones y el monasterio bizantino tampoco tenían ``is_a`` en ``style.txt``.
- **Cambio**: esas cáscaras apuntan con ``is_a`` al edificio genérico; una prueba exige títulos en cáscaras posteriores.
- **Alcance**: estilo UI aoe2.


1.4.7.6
-------

**aoe2: bonos de las doce civilizaciones alineados con Definitive Edition actual**

- **Problema**: los bonos aún seguían una instantánea ~2022 (p. ej. chinos 10/15/20 % en tecnologías, centros urbanos 10 de población), no la DE actual. El motor tampoco podía expresar investigación compartida de equipo, robo de rebaño vigilado ni descuentos de coste por edad.
- **Cambio**: las doce civs (britanos, francos, chinos, mongoles, bizantinos, japoneses, teutones, vikingos, vietnamitas, portugueses, aztecas, celtas) usan bonos y bonos de equipo DE actuales. Donde las rules no bastaban, el motor añade campos sin nombres de civ: ``team_on_phase``, ``grant_tech_on_phase``, ``team_share_research`` (tecnología y edificios anfitrión opcionales, p. ej. hondero imperial vietnamita para aliados), ``team_farm_food_pct``, ``reveal_enemy_town_centers``, ``research_cost_zero_slot`` / ``research_time_percent``, ``gather_byproduct``, resistencia de equipo a la conversión, etc.
- **Alcance**: mod aoe2; los campos nuevos sirven a otros mods.

**Motor: reclamar / robar rebaños (por reglas)**

- **Problema**: la pertenencia por proximidad ``claimable`` no estaba en el bucle de unidad. El «no se puede robar un rebaño vigilado / sí se puede si no está protegido» de AoE2 no tenía flags.
- **Cambio**: los animales ``claimable`` neutrales pasan a un jugador no neutral cercano. El rebaño con dueño se puede robar: cualquiera si no hay guarda; bloqueado si hay una unidad viva del dueño; raza ``herdable_steal_ignore_guards 1`` ignora esa guarda; ``herdable_steal_protected 1`` (por defecto 0) impide ese bono sobre tus propios animales. El motor no comprueba nombres de civilización.
- **Alcance**: todos los mods; los celtas aoe2 activan ambos flags.

**aoe2: inicio en Edad Oscura como AoE2 (incluidos chinos)**

- **Problema**: el inicio era 1 aldeano, una casa y sin explorador. Los chinos tenían 4 aldeanos (+3 sobre una base de 1), no los 6 + explorador de DE.
- **Cambio**: civs estándar: centro urbano + 3 aldeanos + caballería de exploración. Chinos: 6 aldeanos + explorador (−50 madera, −200 comida, centro 15 de población). Aztecas: 3 aldeanos + explorador águila, +50 oro. Sin casa inicial (población del centro urbano). Los guiones de campaña y aldeanos extra de dificultad de la IA no cambian.
- **Alcance**: ``starting_units`` / ``starting_resources`` por defecto de las razas aoe2.

**aoe2: textos del selector de facción en todos los idiomas del mod**

- **Problema**: las fichas G de civilización solo estaban en inglés y chino.
- **Cambio**: ids ``8520``–``8531`` en todos los paquetes UI de aoe2 (en, zh, de, fr, es, it, ru, be, pl, cs, sk, pt-BR, vi).


1.4.7.5
-------

**Corrección: la orden por defecto del aldeano sobre un edificio dañado no era reparar**

- **Problema**: el cambio de caza hacía que cualquier objetivo vivo con dueño fuera ``go``. Los edificios aliados dañados (y las obras) caían ahí, así que el aldeano caminaba en vez de reparar.
- **Cambio**: resolver primero la reparación por defecto en obras y objetivos ``is_repairable`` con ``hp < hp_max`` (sigue exigiendo ``can_repair`` / ``can_build``; se excluyen enemigos). Edificios intactos, fauna y enemigos siguen en ``go``.
- **Alcance**: orden por defecto de los trabajadores en todos los mods.


1.4.7.4
-------

**Rendimiento: velocidad de la tecla F al inicio (bucle del cliente)**

- **Problema**: Al inicio, muchos pasos/ambientes decodificando OGG por primera vez podían bloquear el cliente un fotograma largo, retrasar la siguiente petición al mundo y bajar la velocidad relativa de F.
- **Cambio**: Vaciar avisos del servidor con un presupuesto corto (dejar ``voila`` para el fotograma siguiente); repartir la animación de unidades; decodificar pasos/ambiente (prioridad ≤ −10) en segundo plano y no robar canales del mezclador.
- **Alcance**: cliente local en todos los mods.

**Límite de SFX: disparo/impacto, confirmación, pasos, noise en bucle**

- **Problema**: En combates densos el hilo principal seguía ejecutando notify / animación de sonidos que el mezclador no puede superponer.
- **Cambio**: Disparo/impacto como máximo 16 por tick (8 por casilla); ``order_ok`` / ``order_impossible`` 2 por tick; pasos 8 por oleada de animación (4 por casilla); noise en bucle como máximo 3 por tipo de unidad/edificio (los tipos no comparten tope; sin techo global de tipos). Muerte, caída, proporción de HP y alerta de unidad propia atacada no se limitan.
- **Alcance**: cliente local en todos los mods.

**Corrección: a veces no sonaban impacto, proporción de HP ni muerte**

- **Problema**: Evitar decodificar OGG en el hilo principal callaba el SFX de combate si aún no estaba en caché.
- **Cambio**: La reproducción no decodifica en el bucle. Se precargan estilos de combate (impacto / ``proportion_*`` / muerte, etc.) en segundo plano; si falta, se reintenta desde una cola breve. Se mantiene el vaciado de eventos.

**Corrección: tras el objetivo no se anunciaban coordenadas ni resumen de la casilla inicial**

- **Problema**: El primer refresco de cámara omitía el habla para no trabar la animación, guardaba la frase y nunca la decía.
- **Cambio**: Tras vaciar eventos del servidor, anunciar una vez la casilla inicial (coordenadas, terreno, aldeanos / casas / centro urbano / mina de oro, etc.).

**Corrección: el cuartel del res base entrenaba arqueros oscuros en vez de arqueros**

- **Problema**: La resolución de línea de entrenamiento al estilo AoE2 trataba cualquier ``can_upgrade_to`` como la forma que el edificio debía entrenar. El morph archer→darkarcher (torre de magos) se aplicaba al cuartel.
- **Cambio**: Solo las formas con ``line_upgrade`` / ``no_auto_upgrade`` sustituyen la ranura de entrenamiento (milicia→hombre de armas vive en las rules del mod aoe2). El cuartel base sigue entrenando arqueros; el arquero oscuro sigue siendo una mejora de arqueros existentes. Las ideas de un mod no deben reescribir el juego base ni los menús de otros mods.

**Corrección: Opciones → biblioteca de voz secundaria leía 5762 y 5778**

- **Problema**: al abrir el editor de voz secundaria desde Opciones se leían los ids ``5762`` / ``5778`` como dígitos, no como «biblioteca de voz secundaria» y la pista de teclas.
- **Cambio**: resolver msgparts antes de hablar. El editor es una lista de submenú normal; la voz del menú da el feedback para que un canal secundario silenciado no parezca una pantalla vacía.


1.4.7.3
-------

**Rendimiento: conteos y memo del turno de la IA**

- **Problema**: con muchos ordenadores, ``Computer.play`` recorría una y otra vez ``nb`` / ``future_nb`` y recalculaba edificios/reserva de madera de la línea get varias veces por turno.
- **Cambio**: índice de tipos por turno de IA; ``check_type`` más barato; memo de las consultas del plan (makers pendientes, madera, etc.), invalidado tras entrenar/construir. Sin cambiar combate ni percepción.
- **Alcance**: ordenadores en todos los mods.

**aoe2: IA por edades — entrena y ataca**

- **Problema**: ``mods/aoe2/ai.txt`` mezclaba edades en una sola get; el ahorro de comida aplazaba el ejército y el watchdog saltaba gets incompletos.
- **Cambio**: oleadas Dark / Feudal / Castle; el watchdog no corta la eco de la Edad Oscura; el ejército feudal de la línea actual no queda retenido por el castillo siguiente; tras el castillo, reserva madera para el taller de asedio sin congelar granjas. Scripts y dificultades actualizados.
- **Nota**: el avance de edad puede compartir el motor, pero el ahorro/oleadas de aoe2 siguen sus propias rules — otros mods con edades no tienen que comportarse igual.

**Corrección: el res base construía cuartel y no entrenaba**

- **Problema**: la lógica de «maker sin pagar» de aoe2 trataba makers unidad→unidad (``darkarcher``) y astilleros en mapas terrestres como edificios a ahorrar, aplazando peones/arqueros.
- **Cambio**: solo edificios reales; en mapas sin agua, ignora unidades/muelles acuáticos. El res base entrena y ataca con el cuartel listo; la reserva de madera del taller en aoe2 se mantiene.

**Corrección: ordenadores atrapados en la get feudal — no llegan a castillo / arietes**

- **Problema**: el plan mantiene a propósito el ejército feudal actual sin pulsar Edad de los Castillos. Si las tropas mueren en la base enemiga, el get nunca se completa. A la vez ``_watchdog_should_wait`` trataba la madera del taller posterior y la comida/madera de entrenamiento como «aún progresando», reiniciando el temporizador, de modo que el watchdog no saltaba la get feudal y no arrancaba la oleada de castillo (herrería, Edad de los Castillos, taller, arietes).
- **Cambio**: si la get actual ya no necesita una edad pero una oleada posterior sí necesita castillo, el temporizador solo espera edificios de producción de la línea actual sin pagar (cuartel / campo de tiro, etc.), no la madera del taller ni el entrenamiento. Las gets de asedio siguen pausando correctamente con el taller listo y madera de ariete pendiente.
- **Alcance**: ordenadores en todos los mods. Cualquier script aoe2 «ejército feudal → tropas/asedio de castillo» se beneficia.

**Corrección: los ordenadores no llevan las ovejas propias al centro urbano antes de matarlas**

- **Problema**: muchos mods (incluido aoe2) dejan ``can_herd 0`` y usan ``claimable``. La IA no enviaba ovejas propias como unidades controlables al depósito de comida, y las metía en ``auto_explore`` / oleadas de ataque, así que vagaban o morían en el campo en lugar de dejar ``food_livestock`` en el centro urbano.
- **Cambio**: el ganado propio (``herdable`` / ``claimable``) hace ``go`` solo al edificio que guarda comida; los aldeanos solo matan allí y luego recolectan. Ovejas neutrales claimable: primero ``go`` para reclamar. Quedan fuera de exploradores y luchadores idle. No exige ``can_herd``; el pastoreo por seguimiento sigue disponible.
- **Alcance**: ordenadores en todos los mods; ovejas aoe2 y pastos mongoles se benefician.


1.4.7.2
-------

**aoe2 / motor: empacar / desempacar el trabuquete (por reglas) + progreso proportion**

- **Problema**: las unidades asedio «packable» solo retrasaban el primer disparo tras moverse; no había estado real empacado/desempacado ni barra ``proportion_*``.
- **Cambio**: reglas ``packable``, ``unpack_time`` / ``pack_time``, opcionales ``packed_mdf`` / ``packed_rdf``, ``spawn_packed``. Empacado = solo mover; desempacado = solo atacar. Progreso ``completeness`` → ``proportion_*``. UI: empacar / desempacar.
- **Docs**: ``mod/modding.htm``.

**aoe2: corrección de Collar de caballo / Arado pesado / Rotación de cultivos duplicados en aldeanos**

- **Problema**: el ``can_use_tech`` del campesino incluía las mejoras de molino genéricas y los alias francos a coste 0 (``frank_horse_collar``, etc.). Los alias comparten título, así que la pantalla de atributos leía cada nombre dos veces.
- **Cambio**: los aldeanos no francos conservan solo ``horse_collar`` / ``heavy_plow`` / ``crop_rotation``. Los francos usan ``frank_villager``, con las alias gratuitas.

**Corrección: ``gather_byproduct`` (p. ej. Papel moneda) no aparecía en atributos**

- **Problema**: el efecto es un triple (depósito, ritmo). La UI lo leía como par, tomaba el depósito como valor, perdía el ritmo y ocultaba la fila.
- **Cambio**: se muestran depósito, recurso secundario y ritmo por segundo (Papel moneda: depósito de madera, oro, +0.014/s). Las reglas siguen usando el tipo de depósito (p. ej. ``wood``).

**Novedad: oír las bonificaciones de civilización al elegir facción**

- Las flechas solo leen el nombre. Con ``intro``, pulse **G** para un submenú y suba/baje frase a frase (Enter repite; Esc vuelve). Sin ``intro``, sin cambios.
- aoe2: las doce civs tienen texto en inglés y chino.

**aoe2: pastores y cazadores usan depósitos de cadáver distintos (por reglas)**

- **Problema**: ovejas y ciervos/jabalíes compartían ``food_carcass``, así que el bonus de pastores britanos y el de cazadores mongoles aceleraban ambos trabajos.
- **Cambio**: los ``herdable`` dejan ``food_livestock``; la caza sigue con ``food_carcass``. Britanos: ``gather_time_food_livestock -20%``. Mongoles: ``gather_time_food_carcass -29%``. El motor empareja ``gather_time_<depósito>`` y la caza de la IA desde las rules (``food_deposit`` / ``is_huntable``), sin hardcodear civs.
- **Docs**: ``player/hunting.htm``, ``mod/modding.htm``.

**Novedad: ``pursue_attacker`` — jabalíes persiguen entre casillas (estilo AoE2)**

- **Problema**: los jabalíes contraatacaban en ``guard``, pero ``AttackAction`` solo perseguía entre casillas en modo ``chase``, así que al salir el aldeano se cortaba la persecución y no se podía atraer al centro urbano.
- **Cambio**: el flag de rules ``pursue_attacker 1`` mantiene el ataque siguiendo entre casillas (sin exigir enemistad diplomática). Jabalíes en rules base y aoe2 lo activan; ciervos/ovejas siguen con ``flee_on_hit``.
- **Docs**: ``player/hunting.htm``, ``mod/modding.htm``.

**Novedad: ``pursue_leash_range`` — soltar agresión al abrir distancia**

- **Problema**: solo con ``pursue_attacker``, ``last_attacker`` mantenía la persecución aunque abrieras un gran hueco (no es el deaggro por LOS de AoE2).
- **Cambio**: entero de rules ``pursue_leash_range`` (mm; ``0`` = ilimitado). Más allá, olvida al atacante, detiene el ataque y vuelve a casa. Jabalíes usan ``48000`` (~4 casillas).
- **Docs**: ``player/hunting.htm``, ``mod/modding.htm``.

**Novedad: ``claimable`` + pastizal (reclamo AoE2 / pastizal AoE4, por reglas)**

- **Problema**: el pastoreo solo seguía sin cambiar de dueño; no había reclamo al acercarse ni pastizales que críen ganado.
- **Cambio**: animales ``claimable`` neutrales pasan a cualquier unidad no neutral cercana (``claim_range``; ``can_herd`` sigue aparte). Edificios: ``spawns_unit`` + ``spawn_player_cap`` / ``spawn_immediate`` (aoe2: oveja ``claimable``; ``pasture`` mongol).
- **Docs**: ``player/hunting.htm``, ``mod/modding.htm``.


1.4.7.1
-------

- **Problema**: el solar (``BuildingSite``) mostraba el menú de entrenamiento/investigación del edificio objetivo, así que un cuartel podía entrenar antes de terminarse.
- **Cambio**: los solares inacabados no listan entrenamiento/investigación y no pueden producir.
- **Alcance**: todos los mods (incluido aoe2).
- **Código / pruebas**: ``world_build_rules.py`` (``is_unfinished_building``, ``effective_can_train`` / ``effective_can_research`` / ``building_can_operate``); ``test_can_train_upgrade.py``.

**Corrección: al terminar, el edificio nace con el HP de bonificación, no a medio reparar**

- **Problema**: al completar se escribía el HP actual con el ``hp_max`` de la clase (p. ej. cuartel 1200), mientras el ``hp_max`` de instancia ya incluía bonificaciones (bizantinos Edad Oscura +10% → 1320). Los aldeanos reparaban el «hueco».
- **Cambio**: al completar se usa el ``hp_max`` de instancia (menos el daño durante la obra). Como en AoE2: termina a HP lleno con bonus, no se repara después.
- **Alcance**: todos los mods.
- **Código / pruebas**: ``worldcreature.py`` (``BuildingSite._complete_construction``); ``test_z5_byzantine_barracks_hp.py``.

**aoe2: civilización Celtas; campaña de William Wallace como celtas**

- Celtas: UU merodeador con tinte; UT Fortaleza / Furor celta; bonus de infantería, leñadores y asedio.
- Campaña Wallace: jugador ``default_faction celts``; PCs ingleses ``faction britons``.
- Mapas: ``computer_only … faction <nombre> …`` asigna civilización por PC. Ver ``mod/mapmaking``.


1.4.7.0
-------

**Mejora: el sonido de paso/bloqueo se solapa con las coordenadas al recorrer el mapa**

- **Problema**: al navegar con las flechas, el sonido de paso (p. ej. puente) o de bloqueo iba en la cola de voz y terminaba antes de las coordenadas / nombres, con sensación de retraso.
- **Cambio**: esos efectos se reproducen al instante en el mezclador de SFX; coordenadas y nombres siguen en la cola de voz, de modo que empiezan a la vez.
- **Alcance**: recorrido normal, cruce de casilla en zoom, bloqueo en primera persona.
- **Código**: ``clientgame/game_navigation.py`` (``_play_movement_sfx``), ``clientgamefocus.py``, ``clientgame/game_audio.py``.


**Novedad: recompensa de recurso al matar ``kill_resource_vs`` (sin oro hardcodeado)**

- **Uso**: al matar un tipo coincidente, el asesino gana un **recurso elegido** (p. ej. Caudillos: oro al matar aldeanos); el motor **no** fija «oro» ni ``resource1``.
- **Sintaxis**: ``effect bonus kill_resource_vs <tipo> <recurso> <cantidad>``, p. ej. ``kill_resource_vs peasant resource1 5``. El recurso puede ser ``resourceN`` o alias ``gold`` / ``wood`` / ``food`` / ``stone``. Coincidencia por ``type_name`` / ``is_a``.
- **Almacenamiento**: ``tipo_víctima → { resourceN: cantidad }``; al matar, ``store`` y evento ``resourceN_reward``.
- **aoe2**: Caudillos usa ``kill_resource_vs … resource1 5`` (aldeano / carreta / barco / monje).
- **TTS / UI**: «bonificación de recurso al matar vs» (sin clave cruda ``kill_gold``).
- **Docs**: ``mod/modding``. Código / pruebas alineados con la versión inglesa.


1.4.6.9
-------

**Novedad: predicción de proyectiles por reglas y velocidad de vuelo por vía**

- **Vuelo**: ``rdg_projectile_speed`` / ``mdg_projectile_speed`` son **velocidades** (casillas/s), no «segundos de vuelo»; solo con el flag ``*_projectile`` correspondiente. Tiempo hasta impacto = distancia ÷ velocidad. ``projectile_speed`` compartido y ``*_delay`` legado están obsoletos (migrados al cargar).
- **Predicción**: ``projectile_lead 0|1`` (solo proyectiles a distancia). Sin ``ballistics`` hardcodeado.
- **Tech / UI**: ``effect bonus projectile_lead 1``; ``effect info``.
- **Docs**: `Predicción de proyectiles <mod/projectile-lead.htm>`_; ``mod/modding``.

**Novedad: mercado configurable por reglas (compra/venta, tributo, rutas)**


- Mods eligen mercancías, moneda, impuestos, tributos y qué recursos/hubs usan las unidades de comercio — sin nombres fijos en el motor ni oro obligatorio.
- Parámetros ``market_*`` / ``tribute_*`` / ``trade_*``; atributos ``is_market``, ``trade_hubs``, ``trade_rewards``; órdenes ``market_buy`` / ``market_sell`` / ``tribute`` / ``trade``.
- Docs: ``mod/market-system``, ``player/market-and-trade``; aoe2 en ``SOURCES.md``.

**Mejora: renombrar filtros de bonus a ``phase_bonus_targets`` / ``effect_bonus_targets``**

- Nombres principales emparejados con ``phase bonus`` / ``effect bonus``.
- Alias aún válidos: ``phase_targets``, ``tech_effect_targets``, ``effect_targets``.

**Novedad: modos duales de recolección ``gather_mode trip|continuous``**

- Predeterminado ``trip``: un pulso ``gather_qty`` y entrega (comportamiento anterior).
- ``continuous``: llena ``carry_capacity`` a un ritmo por segundo, luego entrega (estilo AoE II/IV).
- Reglas: ``gather_mode``, ``carry_capacity``, ``carry_capacity_<type>``, ``gather_rate`` — ver docs de modding.
- ``mods/aoe2`` activa continuous (carga 10, carroña de caza 35).



**Mejora: anunciar la facción resuelta tras civ aleatoria**

- Solo si en el lobby se eligió Aleatoria **y** el mod tiene más de una facción: tras el objetivo inicial se dice “eres” + civ; elección manual o un solo bando (p. ej. ``res`` base) no anuncia. ``Alt+C`` (``faction_status``) usa la misma regla.
- Código: ``faction_announce.py``, ``worldplayerbase/base.py`` (``faction_was_random``), ``game_resources.py``, ``game_interface_base.py``; tests ``test_faction_status_announce.py``.

**Mejora: oír la civ enemiga en mods multi-civ**

- Con más de una facción, el título de unidades enemigas/aliadas incluye la civ; ``F11`` y la selección diplomática también dicen la civ tras el nombre.
- Código: ``faction_announce.py``, ``properties.py``, ``game_audio.py``.

**Novedad: ``on_phase`` y ``research_cost_discount`` / ``advance_cost_discount``**

- Recompensas por civ en ``class race``/``faction`` sin nombres hardcodeados en el motor.
- ``on_phase`` / ``research_cost_discount`` / ``advance_cost_discount``; ``phase bonus clear``; ``no_auto_upgrade 1``.
- Código: ``worldphase.py``, órdenes, ``definitions.py``; tests ``test_faction_age_cost_discounts.py``.

**Novedad: plantillas de facción ``abstract`` e herencia ``is_a`` de inicio**

- **Uso**: defaults de ``starting_resources`` / ``starting_units`` en un padre abstracto (p. ej. ``Civilization``); cada civ ``is_a`` ese padre. Lo que escriba el hijo prevalece; lo omitido se hereda. Mapas sin unidades iniciales siguen usando el default de raza.
- **``abstract 1``**: solo plantilla — **no aparece en el selector**; ``abstract`` no se hereda.
- **Herencia**: ``class race`` = ``class faction``; cadenas ``is_a``. El mapa explícito sigue ganando.
- **Código / pruebas**: ``definitions.py``, ``test_faction_starting_inheritance.py``.

**Mejora: aislar mapas y campañas con un mod activo (sin fallback a ``res``)**

- **Problema**: si un mod no tenía ``multi/`` o ``single/`` propios, los menús seguían listando el contenido base de ``res``.
- **Cambio**: con cualquier mod activo solo se listan ``mods/<mod>/multi`` y ``mods/<mod>/single``; si no hay, las listas quedan vacías — **sin** volver a ``res`` ni descargas. Sin mod, igual que antes.
- **Código / pruebas**: ``lib/resource.py``, ``game.py``, ``test_mod_map_campaign_isolation.py``.

**Corrección: se ignoraba ``starting_resources`` de la raza si el mapa no lo definía (inicio en 0)**

- **Problema**: las razas tenían ``starting_resources`` en rules, pero mapas sin esa línea empezaban en 0.
- **Causa**: ``_parse_map`` rellenaba ``[0, 0, …]``; ``populate_map`` solo usa el valor de raza si la lista está vacía.
- **Corrección**: lista vacía ``[]`` hasta que el mapa defina ``starting_resources``; una línea explícita del mapa (incluso ``0``) sigue ganando.
- **Código / pruebas**: ``world_map.py``, ``test_race_starting_resources.py``.

**Corrección: comentar ``LSHIFT C`` / ``LSHIFT B`` seguía copiando voz en partida**

- **Problema**: ``global_bindings.txt`` comenta por defecto Left Shift+C/B (copiar / añadir de la biblioteca de voz primaria), pero en partida seguían funcionando.
- **Causa**: ``game_input_handler`` llamaba a ``voice_libs.handle_hotkey`` antes de bindings y saltaba la tabla de teclas.
- **Corrección**: en partida Shift+C/B solo siguen **bindings**; un ``;`` al inicio las desactiva. Los menús conservan Left/Right Shift+C/B hardcodeados. Right Shift+C/B (biblioteca secundaria) siguen activos por defecto.
- **Código / pruebas**: ``game_input_handler.py``, ``clientmenu.py``, ``voice_libs.handle_hotkey``, ``test_lshift_rshift_bindings.py``.


1.4.6.8
-------

**Novedad: habilidades automáticas al morir/destruir (``trigger_timing on_death``)**

- **Uso**: unidades o edificios pueden lanzar efectos al morir — p. ej. un depósito de munición que explota con daño en área; también invocaciones, ``effect deploy``, etc.
- **Configuración**: en ``class skill``, ``auto_trigger 1``, ``manual_use 0``, ``trigger_timing on_death``, y enlazar con ``can_use_skill`` (o el legado ``death_trigger_skills``). Ejemplo: ``effect harm_area 40 6`` (daño fijo 40, radio 6); también sirven ``deploy`` / ``summon`` / ``buffs``.
- **Comportamiento**: se dispara en ``die()`` antes de borrar la entidad; permite HP ya en 0; **no usa maná ni enfriamiento**; centra en sí misma (para AoE, ``effect_target self``); las muertes en cadena pueden encadenar más ``on_death``. Distinto de ``mdg_explode`` / ``rdg_explode`` (solo al atacar). El mismo skill puede ser ``manual_use 1`` + ``on_death`` (p. ej. depósito que se detona): un lanzamiento manual exitoso se registra para que la autodestrucción **no vuelva a explotar**; destruido por el enemigo sí dispara una vez.
- **Código / pruebas**: ``world_attributes.py``, ``worldcreature.py``, ``worldskill.py``; ``GENERIC_SKILL_SYSTEM.md``; ``test_death_skills.py``.


1.4.6.7
-------

**Corrección: atacar un NPC neutral de historia no lo volvía hostil**

- En la campaña de Raynor (cap. 25), los guardias devolvían el golpe pero seguían ``neutral``, así que el ejército no los atacaba solo.
- Causa: el duelo solo hacía ``set_ai_mode offensive`` sin quitar ``Player.neutral``.
- Nuevo ``(set_neutral 0|1 [player])``; la neutralidad va con guardia — pasar a ofensivo/defensivo/persecución (UI o ``set_ai_mode``) la quita; también al ser golpeado por un bando no neutral (no fauna); cap. 25 usa ``set_neutral 0`` al duelo y ``set_neutral 1 computer1`` al rechazar la alianza.
- **Código / pruebas**: ``worldplayerbase/base.py``, ``triggers.py``, ``25.txt``, ``test_campaign_alliance_transfer_triggers.py``, ``test_neutral_no_auto_attack.py``.

**Corrección: los escoltas de Marco atacaban a Raynor en el duelo (cap. 27)**

- Debían salir de la arena; ``_notify_guard_units`` los metía en el contraataque y la orden solo movía 8 de 12.
- Nuevo ``(set_counterattack 0|1 …)``; al empezar el duelo se desactiva el contraataque de los 12 escoltas y salen con ``imperative go``.
- **Código / pruebas**: ``triggers.py``, ``27.txt``, ``test_campaign_alliance_transfer_triggers.py``.

**Corrección: con trucos activos, una flecha saltaba varias casillas**

- En mapas grandes (p. ej. cap. 28) con cheatmode, Right una vez hacía a1→b1→c1→d1.
- Causa: ``select_square`` lento + key-repeat de pygame; el bucle de juego no limpiaba KEYDOWN repetidos (el menú sí).
- Ahora se conserva el primer KEYDOWN por tecla del lote y se hace ``clear([KEYDOWN])`` tras manejarlo.
- **Código / pruebas**: ``game_input_handler.py``, ``test_game_keydown_repeat_collapse.py``.


1.4.6.6
-------

**Corrección: la comprobación al iniciar a veces no detectaba una versión nueva**

- Con la comprobación al inicio activa, a veces no había aviso tras arrancar, pero Opciones → Comprobar ahora sí encontraba la versión.
- Causa: la petición a GitHub puede tardar ~20 s y el hilo principal solo esperaba ~8 s; el tiempo agotado se trataba como «ya actualizado».
- Ahora la comprobación arranca antes, espera a terminar (~30 s) y, si sigue pendiente, usa la misma comprobación síncrona que el menú.
- **Código / pruebas**: ``auto_update.py``, ``clientversion.py``, ``clientmain.py``, ``test_auto_update.py``.

**Mejora: avisos de actualización visibles en pantalla**

- Los avisos ya no son solo por voz: texto en pantalla, botones Yes/No (clic), notas del changelog visibles, e intento de traer la ventana al frente.
- **Código**: ``pygame_ui.py``, ``clientmenu.py``, ``clientversion.py``.

**Corrección: al elegir leer las notas de actualización no se oían**

- Tras confirmar una actualización nueva, aceptar «leer las notas» no reproducía el cuerpo del Release de GitHub (o se cortaba al instante por el aviso de continuar).
- Causa: lista de ``literal_text_msg`` anidada de más, y ``voice.item`` no bloqueante interrumpido por el siguiente aviso.
- Ahora se usan ``voice.menu(literal_text_msg(...))`` (bloqueo hasta terminar o saltar) y luego la confirmación de continuar.
- **Código / pruebas**: ``clientversion.py``, ``test_auto_update.py``.

**Corrección: desplazamiento de traducción en TTS (clave ``5750``)**

- En de / es / fr / it / pt-BR, la clave ``5750`` (idioma) decía erróneamente texto de «uno contra muchos» por un desfase de líneas.
- Corregido en ``res/ui-de``, ``ui-es``, ``ui-fr``, ``ui-it``, ``ui-pt-BR`` ``tts.txt`` → Sprache / idioma / langue / lingua / linguagem.

**Corrección: auditoría TTS multilingüe (ids faltantes y errores claros)**

- Varios idiomas iban detrás del ``tts.txt`` inglés (unas 27 claves nuevas: terreno/aire intransitables, amenaza, cuenta regresiva de victoria, voz de accesibilidad, idioma predeterminado del sistema, etc.), con errores o confusiones (p. ej. italiano: soldado raso como peón, sigilo = invisible, reunión = reorganizar; es/pt: sigilo como «robado»; alemán: reunión como «usted comanda»; población vs comida; velocidad del habla = velocidad de unidad; ayuda larga de bibliotecas de voz aún en inglés).
- Se completaron las claves faltantes en ``ui-it``, ``ui-fr``, ``ui-es``, ``ui-de``, ``ui-pt-BR``, ``ui-ru``, ``ui-pl``, ``ui-cs``, ``ui-sk``, ``ui-be``, ``ui-vi`` (el chino ya estaba completo); se corrigieron errores claros; se tradujo la ayuda de voz/actualización que seguía en inglés.
- **Alineación i18n**: se ejecutó ``python tools/i18n/extract_pot.py`` para que ``i18n/tts.pot`` y cada ``i18n/tts-*.po`` coincidan con ``res/ui-*/tts.txt``; volver a ejecutar ``build_tts.py`` no borrará estas actualizaciones.
- **Archivos**: ``res/ui-*/tts.txt``, ``i18n/tts.pot``, ``i18n/tts-*.po``.


1.4.6.5
-------

**Corrección / novedad: el gas del mod StarCraft se agota (extractores genéricos)**

- **Problema**: Assimilator / Extractor / Refinery producían vespeno ilimitado a ``production_qty`` (8 por defecto) — a diferencia de StarCraft.
- **Reglas**: el geyser tiene reserva (por defecto ``deposit_volume 5000``; ``geyser 1`` en el mapa es marcador y usa ese valor, o ``geyser 5000``); cada ciclo descuenta de la reserva; al vaciarse, el rendimiento baja a ``depleted_production_qty`` (2).
- **Palabras clave**: ``is_an_extractor``, ``deposit_volume``, ``depleted_production_qty`` (reutilizables en otros mods).
- **Código / pruebas / docs**: ver notas en inglés/chino; ``mods/starcraft/readme.txt``.

**Mejora: generación larva/hatchery genérica con ``spawns_unit``**

- Ya no se usan nombres fijos ``hatchery``/``larva``; cualquier edificio puede usar ``spawns_unit`` + ``larva_cap`` + ``larva_spawn_time``.


1.4.6.4
-------

**Novedad: Opciones → Comprobar actualizaciones ahora**

- Si desactivas la comprobación al iniciar, aún puedes comprobar GitHub manualmente desde Opciones; si hay versión nueva, el flujo de confirmación es el mismo.
- Anuncia si ya tienes la última versión o si falla la comprobación.

**Mejora / corrección: paquete Windows usa una ventana de actualización aparte (con progreso)**

- Tras confirmar, el juego sale y ``soundrts.exe --soundrts-update`` abre **SoundRTS Update** para descargar/descomprimir con barra de progreso (evita «No responde» y cuelgues al cargar el módulo de actualización). La instalación usa ``tasklist`` sin ``find`` (conflicto con Git), omite ``user``, y reinicia. Temporal en ``user/tmp/`` (o ``%APPDATA%\\SoundRTS\\tmp/``).
- **Código**: ``update_window.py``, ``update_core.py``, ``auto_update.py``, ``clientversion.py``, ``clientmain.py``, ``soundrts.py``, ``msgparts.py``, ``tts.txt`` (``5794``–``5798``).
- **Pruebas**: ``test_auto_update.py``.

**Corrección: lentitud al recorrer el menú de bibliotecas de voz con las flechas**

- En Opciones → bibliotecas de voz, subir/bajar se notaba lento aunque la fila activa fuera corta, porque el texto de ayuda largo seguía visible.
- Cada redibujado truncaba líneas largas con un bucle lineal de ``font.size``.
- Ahora el ajuste de texto del menú usa búsqueda binaria y caché.
- **Código**: ``lib/pygame_ui.py`` (``_fit_menu_text``).
- **Pruebas**: ``test_voice_libs_menu_arrow_profile.py``.

**Mejora: textos de bibliotecas de voz / comprobar actualizaciones pasan a ids TTS multilingües**

- Algunos textos estaban solo en chino en ``msgparts.py`` y no seguían el idioma de la interfaz vía ``tts.txt``.
- Ahora son ids numéricos (aprox. ``5760``–``5793``) en ``res/ui`` y cada ``ui-*`` ``tts.txt`` (zh/en completos; otras lenguas traducen etiquetas cortas, con inglés de reserva en textos largos).
- **Código**: ``msgparts.py``, ``tts.txt`` por idioma.


1.4.6.3
-------

**Novedad: comprobar actualizaciones de GitHub al iniciar e instalar con un clic (paquete Windows)**

- Al iniciar, consulta el Release de GitHub ``tuohai/soundrts-ultimate-version``. Si hay versión más nueva: **Intro** para actualizar, **Esc** para cancelar.
- Opcionalmente se puede oír el changelog del Release antes de descargar.
- **Paquete Windows**: descarga y descomprime en ``tmp`` de la configuración (portable ``user/tmp/``, instalado ``%APPDATA%\\SoundRTS\\tmp/``); al salir un script corto sobrescribe la carpeta e inicia de nuevo. Se **omite** la carpeta ``user`` (partidas/ajustes locales). Tras aplicar, se borran esos temporales.
- **Ejecución desde el código fuente**: solo abre la página de descarga (no sobrescribe el proyecto).
- Menú de opciones: **Comprobar actualizaciones al iniciar el juego** (activado por defecto; Intro alterna). Opción ``check_updates_on_start`` en ``SoundRTS.ini``.
- **Código**: ``auto_update.py``, ``clientversion.py``, ``clientmain.py``, ``config.py``.
- **Pruebas**: ``test_auto_update.py``.

**Mejora: scroll por bordes y zoom con rueda en mapas grandes Ctrl+F2 (estilo Age of Empires)**

- En mapas grandes, pasar el ratón por las casillas ya **no salta la cámara**.
- La vista solo se desplaza con el puntero en el **borde del mapa**; rueda arriba/abajo para acercar/alejar.
- Clic en el minimapa y saltos con teclado siguen centrando la vista.
- **Código**: ``clientgamegridview.py``, ``game_input_handler.py``, ``game_navigation.py``.
- **Pruebas**: ``test_gridview_viewport.py``, ``test_zoom_mouse.py``.


1.4.6.2
-------

**Novedad: cambiar el idioma de la interfaz desde el menú de opciones**

- Menú principal → **Opciones** → **Idioma**: elige un idioma o **Predeterminado del sistema** sin editar archivos de la carpeta de instalación.
- La preferencia se guarda en ``language.txt`` del usuario (``user/language.txt`` o ``%APPDATA%\\SoundRTS\\language.txt``). ``cfg/language.txt`` sigue siendo un respaldo de solo lectura.
- El archivo de usuario tiene prioridad sobre ``cfg/language.txt``.
- **Código**: ``clientmain.py``, ``lib/resource.py``, ``paths.py``.

**Mejora: panel de atributos / mochila y equipo / viewport de mapas grandes**

- Panel de atributos al seleccionar; mochila/equipo con ratón; mapas grandes estilo Age of Empires (sin encoger).

**Corrección: fallo al guardar la partida para continuar en mapas grandes**

- Al salir a mitad de partida en mapas grandes (p. ej. ``cw1-mm`` 100×100), el autoguardado de «continuar partida» fallaba y el registro decía erróneamente «mundo demasiado grande».
- **Causa**: se serializaba ``local_client.interface`` (fuentes/bloqueos de pygame).
- **Corrección**: no se guarda ``interface`` (se reconstruye al cargar); solo ``RecursionError`` / ``MemoryError`` se informan como mapa demasiado grande.
- **Código**: ``worldclient.py``, ``game.py``, ``clientgame/game_resources.py``.


1.4.6.1
-------

**Corrección / mejora: unidades en mapa Ctrl+F2 y capas de arte**

- **Corrección**: unidades/edificios del mapa principal casi pegados al borde superior por conversión mundo→pantalla incorrecta; el eje Y ahora coincide con las casillas.
- **Ratón / HUD / F8**: selección, rejilla de comandos 5×3, cola; ``ui/icons`` (HUD) vs ``ui/map`` (mapa) vs ``ui/anims``.
- **Código**: ``clientgamegridview.py``, ``game_hud.py``, ``game_unit_anim.py``, etc.


1.4.6.0
-------

**Nuevo / mejora: calidad visual Ctrl+F2 (vista cenital)**

Respecto al mapa de depuración antiguo (bloques planos, muros negros, puntos), esta versión mejora legibilidad e información:

- **Terreno y ambiente**: colores por defecto legibles sin ``color`` en style; terreno alto más claro y ligeramente cálido; niebla oscurecida pero con tono; mapa centrado con márgenes.
- **Estructura**: rejilla; muros vs salidas/pasos diferenciados.
- **Unidades y recursos**: formas distintas; colores de equipo; selección; barras de vida; marcadores aéreos.
- **Etiquetas y panel**: coordenadas base 1 (p. ej. 2,7), nombres y recursos; panel izquierdo al pasar el ratón.
- **Minimapa y botón de objetivos**: como en el manual.
- **Código**: ``clientgamegridview.py``, ``game_visual_fx.py``, etc.

**Nuevo: F4 conmuta la voz de accesibilidad en menús**

- En **cualquier menú** (incluido el menú de pausa), **F4** o el ítem «conmutar voz de accesibilidad» apaga/enciende todo el TTS.
- **Apagado**: sin voz; SFX y música siguen; útil con Ctrl+F2.
- **Por defecto activado**; se guarda en ``SoundRTS.ini`` (``speech_enabled``).
- **F4 en partida sin cambios** (teclas por capas: sigue siendo Ayuda); solo en menús.
- **Código**: ``config.py``, ``lib/voice.py``, etc.; TTS 5740–5743.
- **Docs**: ``player/voice-libraries.rst``, manuales.

**Nuevo: menús visuales pygame y ratón (sin wxPython)**

- Menús principal/sub/pausa dibujan una lista en la ventana SDL (~960×640).
- **Ratón**: resalta al pasar; clic selecciona y anuncia; otro clic o doble clic confirma. Teclado sin cambios.
- Juego a ciegas: TTS + teclado; el texto en pantalla es de píxeles y **suele no llegar a lectores/braille**.
- **Código**: ``lib/pygame_ui.py``, ``clientmenu.py``, ``lib/screen.py``.

**Nuevo: escenas / sinopsis / objetivos en pantalla**

- ``synopsis`` de campaña, ``sequence`` de corte, ``intro`` de mapa, objetivo inicial y F9 en partida muestran texto.
- **Objetivo inicial**: siempre scroll; en partida se puede volver a ver.
- **Escenas / sinopsis / intro**: local / entrenamiento / solo vs PCs: Enter / Esc; en línea (dos o más humanos): scroll.
- **Código**: ``lib/voice.py`` (play_cutscene_line / play_scrolling_line / play_narrative_line), ``clientmedia.py``, ``campaign.py``, etc.

**Mejora: Ctrl+F2 persistente**

- Se guarda ``display_enabled`` en ``SoundRTS.ini``; se restaura al reiniciar.
- **Código**: ``config.py``, ``clientmedia.py``.

**Corrección: retraso al saltar mapas por letra**

- Listas largas ~0,8 s por escaneo TTS global; ahora etiquetas locales + caché.
- **Código**: ``lib/pygame_ui.py``, ``clientmenu.py``.


1.4.5.9
-------

**Mejora: ``space`` de casilla contado por alianza**

- **Antes**: La capacidad era compartida; la artillería enemiga llenando una casilla impedía entrar a melé/caballería.
- **Ahora**: Cada alianza tiene su propio cupo hasta ``square_width``; la ocupación enemiga no usa el tuyo. P. ej. con ``square_width 12``, cada bando puede tener doce ``space 1``. Los aliados comparten un cupo.
- **Código**: ``worldroom.py``; entrenamiento/aparición pasan el jugador.
- **Pruebas**: ``test_unit_square_space.py``, ``test_train_square_space.py``.

**Corrección: recursos recolectados se almacenaban sin almacén**

- **Síntoma**: Tras recolectar, los trabajadores podían añadir recursos al almacén aunque no hubiera ayuntamiento / aserradero u otro edificio de almacenamiento.
- **Causa**: En tierra, ``bring_back`` seguía llamando a ``_store_cargo()`` si ``nearest_warehouse`` devolvía ninguno. En 1.3.8.1 se vaciaba la carga y fallaba la orden; una reescritura posterior almacenaba por error.
- **Corrección**: Sin almacén no se guarda; se conserva la carga, se avisa una vez ``order_impossible`` y se detiene. La entrega continúa cuando haya almacén.
- **Código**: ``worldorders/gathering.py``.
- **Pruebas**: ``test_gather_requires_warehouse.py``.


1.4.5.8
-------

**Novedad: ocupación abstracta de casilla (``space``)**

- La propiedad ``space`` (precisión; admite decimales) usa las **mismas unidades que ``square_width``**. ``square_width 12`` = cada casilla (p. ej. a1) mide 12; ``space 1`` ocupa 1 de esos 12 (máx. 12); ``space 0.5`` → máx. 24.
- Por defecto ``space 0`` = ilimitado (legado). La capacidad es por alianza (véase 1.4.5.9); si tu bando está lleno, no puedes entrar ni entrenar allí. Voz: ``not_enough_space`` (TTS 5338); etiqueta TTS 5733.
- Vanilla: peasant/footman ``space 0.25``; catapult ``space 1``.
- **Código**: ``definitions.py``, ``worldentity.py``, ``worldroom.py``, ``worldunit/world_movement.py``, ``worldorders/production.py``, ``worldplayercomputer_water.py``, ``msgparts.py``; ``res/rules.txt``, ``res/ui/style.txt``, ``res/ui*/tts.txt``.
- **Docs**: ``mod/modding.rst``, ``mod/mapmaking.rst``, manuales (todos los idiomas).
- **Pruebas**: ``test_unit_square_space.py``, ``test_train_square_space.py``.

**Novedad: cuenta atrás de victoria de edificio (``victory_time``) y Maravilla**

- Cualquier edificio terminado con ``victory_time N`` (segundos) inicia una cuenta atrás. Si el temporizador termina y el edificio sigue en pie, gana su dueño (y el bando de victoria aliada). Destruir el edificio cancela la cuenta atrás y lo anuncia.
- ``wonder`` (Maravilla) en vanilla (Edad Imperial): edificio tardío costoso; ``victory_time 300`` (5 minutos). Atajo ``o``.
- Voces 5720–5722 (inicio / cancelación / restante); avisos a 120/60/30/10 s y 5…1.
- **Código**: ``building_victory.py``, ``worldunit/worldcreature.py``, ``world/world_core.py``, ``world/world_game.py``, ``definitions.py``, ``msgparts.py``; ``res/rules.txt``, ``res/ui/style.txt``, ``res/ui/tts.txt``, ``res/ui-zh/tts.txt``.
- **Docs**: ``mod/modding.rst`` (``victory_time``), manuales de jugador.
- **Pruebas**: ``test_building_victory.py``.

**Novedad: requisitos ``any_buildings`` por grupo**

- ``requirements`` admite ``any_buildings <n> <group>_buildings``: el jugador debe poseer cualesquiera ``<n>`` edificios distintos del grupo (AND con otros nombres simples en la misma línea).
- Pertenencia: edificios cuyo ``requirements`` simple incluye ``<clave>`` (tras quitar el sufijo ``_buildings``). Ejemplo: ``requirements castle_age`` entra en ``castle_age_buildings``.
- Vanilla: ``imperial_age`` y ``castle`` (keep→castle) usan ``any_buildings 2 castle_age_buildings``.
- Voz: style ``parameters.any`` / ``parameters.buildings_of`` (TTS 5730–5731).
- **Código**: ``worldrequirements.py``, ``worldplayerbase/base.py``, ``worldphase.py``, ``worldplayercomputer.py``, ``clientgameorder.py``, ``attributes/display_interface.py``, ``definitions.py``, ``worldunit/worldcreature.py``; ``res/rules.txt``, ``res/ui/style.txt``, ``res/ui/tts.txt``, ``res/ui-zh/tts.txt``.
- **Docs**: ``mod/modding.rst`` (todos los idiomas).
- **Pruebas**: ``test_any_buildings_requirements.py``.


1.4.5.7
-------

**Corrección: unidades atrapadas atacando edificios sin amenaza en vez de combatientes**

- **Síntoma**: al destruir una granja, ayuntamiento u otro edificio similar, los combatientes enemigos pueden acercarse y matar a tus unidades; estas siguen golpeando el edificio en lugar de cambiar de objetivo.
- **Causa**: en 1.4 se omitía el reescaneo de objetivos mientras ya había combate (rendimiento). Los edificios cuentan como enemigos vivos, así que el combate se pegaba a granjas. 1.3.8.1 solo se pegaba a objetivos con ``menace > 0`` y reelegía si el objetivo actual no tenía amenaza.
- **Corrección**: se restaura el comportamiento de 1.3.8.1—enganche sticky y caché de decisión solo con ``menace > 0``; edificios con amenaza 0 pueden reescanearse y se prefieren unidades de combate. Atacar unidades amenazantes sigue devolviendo pronto (ruta caliente intacta).
- **Código**: ``worldunit/world_ai_decision.py``.
- **Pruebas**: ``test_retarget_zero_menace.py``.

**Mejora: bindings distinguen Shift izquierdo/derecho (``LSHIFT`` / ``RSHIFT``)**

- Además de ``SHIFT``, se pueden usar ``LSHIFT`` y ``RSHIFT`` como modificadores (no mezclar con ``SHIFT`` en la misma línea).
- La búsqueda prioriza el lado concreto y luego cae a ``SHIFT`` genérico.
- Activos por defecto: ``RSHIFT C`` / ``RSHIFT B`` (copiar/añadir **secundaria**).
- ``LSHIFT C`` / ``LSHIFT B`` (principal) están **comentados** en ``res/ui/global_bindings.txt``; quite el ``;`` inicial para activarlos.
- **Consejo:** use un lector de pantalla como voz principal para no gastar ``F9``–``F12`` en la principal; las teclas están muy saturadas. Véase ``player/voice-libraries.rst``.
- **Código**: ``lib/bindings.py``, ``res/ui/global_bindings.txt``, ``hotkey_editor.py``.
- **Pruebas**: ``test_lshift_rshift_bindings.py``.

**Mejora: suelo de volumen para casillas lejanas en pan de voz**

- Las alertas habladas con posición no se atenúan sin límite: el volumen se mantiene cerca del de una casilla adyacente (un poco más bajo permitido). Los pitidos del minimapa siguen atenuándose por distancia completa.
- **Código**: ``lib/sound.py``, ``clientgame/game_resources.py``, ``clientgame/game_unit_control.py``.
- **Pruebas**: ``test_spatial_voice_alerts.py``.

**Mejora: ``ai.txt`` multiplicador ``build_time``**

- Nueva directiva ``build_time <pct>`` (al inicio, fuera del bucle): porcentaje de la duración normal de construcción (``100`` = normal, ``50`` = el doble de rápido).
- Ejemplos: advanced/expert ``build_time 50``; nightmare ``build_time 40``.
- **Pruebas**: ``test_ai_start_settings.py``, ``test_ai_train_research_hp.py``.

**Mejora: ``ai.txt`` multiplicador ``gather_time``**

- Nueva directiva ``gather_time <pct>``: porcentaje de la duración normal de recolección (``100`` = normal, ``50`` = el doble de rápido). Distinto del campo ``gather_time`` de trabajadores en ``rules.txt``.
- Ejemplos: advanced/expert ``gather_time 50``; nightmare ``gather_time 40``.
- **Pruebas**: ``test_ai_start_settings.py``, ``test_ai_train_research_hp.py``.


1.4.5.6
-------

**Corrección: Alt+Z solo podía encolar un entrenamiento más**

- **Síntoma**: tras confirmar entrenar campesino en el ayuntamiento, Alt+Z (``do_again now``) solo añadía una unidad más a la cola; pulsaciones siguientes no alargaban la cola (reemplazaban el único seguimiento encolado).
- **Causa**: en 1.4 se limitó a «un solo orden normal tras una cabeza imperativa» para proteger ``auto_explore``. Los órdenes de producción (train/research) también son ``is_imperative``, así que se vieron afectados por error. 1.3.8.1 no tenía ese límite.
- **Corrección**: los órdenes de producción con ``never_forget_previous`` pueden apilarse; el hueco único sigue aplicando a seguimientos normales tras cabezas imperativas reales.
- **Código**: ``worldunit/world_order.py``.
- **Pruebas**: ``test_train_queue_repeat.py``.

**Corrección: primer Alt+Z (y similares) tirón ~0.6–1s**

- **Síntoma**: al empezar, el primer Alt+Z congela ~0.5–1s; 1.3.8.1 Alt+G no lo hacía.
- **Causa**: ``LALT`` → ``history_stop_primary`` → ``needs_sapi32`` arrancaba en frío el helper SAPI 32-bit (PowerShell) incluso con Nuance.
- **Corrección**: voces Nuance omiten el sondeo; caché de ``needs_sapi32``.
- **Código**: ``lib/game_tts.py``.
- **Pruebas**: ``test_nuance_skip_sapi32_probe.py``.


1.4.5.5
-------

**Mejora: alertas de casilla con pan estéreo (sigue la vista)**

- Anuncios pasivos ligados a casilla (enemigo, bajas, scout, alertas de combate) se panoramizan respecto a la casilla de vista actual.
- El pan se actualiza si cambias de casilla a mitad del anuncio.
- **Código**: ``lib/voicechannel.py``, ``lib/message.py``, ``lib/game_tts.py``, ``lib/nuance_tts.py``, ``clientgame/game_unit_control.py``, ``clientgame/game_navigation.py``, ``tools/nuance_ve``, ``tools/sapi32``.
- **Documentos**: ``player/voice-libraries.rst``.
- **Pruebas**: ``test_spatial_voice_alerts.py``.

**Mejora: la secundaria se centra en el campo de batalla (economía/producción → principal)**

- Completar unidad/edificio, investigación, avance de era, cambios de recursos y «menú cambiado» pasan a la biblioteca **principal**.
- **Documentos**: ``player/voice-libraries.rst``.

**Mejora: Alt izquierdo / Alt derecho filtran principal vs secundaria**

- **Alt izquierdo** omite/para la principal; **Alt derecho** omite/para la secundaria.
- **Con secundaria desactivada**: ambos Alt omiten la línea actual.
- **Documentos**: ``player/voice-libraries.rst``.

**Mejora: búfer y frecuencia del mixer configurables (menos cortes de SFX en partida)**

- En ``SoundRTS.ini`` ``[audio]``: ``mixer_buffer`` (por defecto ``2048``) y ``mixer_frequency`` (por defecto ``44100``), aplicados al iniciar con ``pygame.mixer.pre_init``.
- Más búfer = audio más estable y un poco más de latencia (``1024`` / ``2048`` / ``4096``). Valores inválidos se ajustan al más cercano de ``512/1024/2048/4096/8192``.
- Canales SFX: ``[general] num_channels`` (por defecto ``16``; prueba ``32`` si hace falta).
- Tras cambiar, **reinicia el juego**.
- **Código**: ``config.py``, ``lib/sound.py``, ``clientmedia.py``.
- **Documentos**: ``mod/audio-management.rst``.


1.4.5.4
-------

**Mejora: bibliotecas de voz principal / secundaria y interruptor**

- En partida: las operaciones del jugador usan la biblioteca **principal**; los eventos pasivos (bajas, descubrimientos…) usan la **secundaria** (pueden solaparse; solo Alt interrumpe la secundaria).
- Opciones → Ajustes de biblioteca de voz: volumen / tono / velocidad / voz / dispositivo por biblioteca; activar o desactivar la secundaria.
- **F3 en menús** activa/desactiva la secundaria (no en partida); desactivada, la principal anuncia todo.
- Instala voces SAPI o paquetes ``voice.ini`` en ``user/voices``; un lector de pantalla detectado puede asumir la principal.
- **Código**: ``lib/voice.py``, ``lib/voicechannel.py``, ``lib/game_tts.py``, ``lib/voice_libs.py``, ``lib/voice_packs.py``, ``clientmenu.py``, ``clientmain.py``, ``config.py``.
- **Documentos**: ``player/voice-libraries.rst``.
- **Pruebas**: ``test_secondary_voice_toggle.py``, ``test_secondary_alt_interrupt.py``.

**Mejora: los refuerzos de cartas y ``starting_units`` de la IA consumen población**

- Las unidades de cartas ``spawn`` / ``train_bonus`` usan el ``population_cost`` normal (ya no son gratis en población).
- Los bonus ``starting_units`` de ``ai.txt`` también consumen población (igual que el inicio del mapa); sube el tope con ``starting_population`` si hace falta.
- **Código**: ``card_loadout.py``, ``worldplayercomputer.py``.
- **Documentos**: ``player/loadout-cards.rst``, ``mod/aimaking.rst``, ``mod/delayed-card-loadout.rst``, ``mod/achievement-system.rst``.
- **Pruebas**: ``test_card_loadout.py``, ``test_ai_start_settings.py``.

**Mejora: multiplicadores ``train_time``, ``research_time`` y ``unit_hp`` en ``ai.txt``**

- Nuevas directivas de una sola vez (al inicio de la partida, fuera del bucle del script):
  - ``train_time <pct>`` — porcentaje de la duración normal de entrenamiento (``100`` = normal, ``50`` = mitad de tiempo)
  - ``research_time <pct>`` — porcentaje de la duración normal de investigación/avance (``80`` = 20% más rápido)
  - ``unit_hp <pct>`` — porcentaje de PV normales de las unidades de este ordenador (``120`` = +20% PV)
- Ejemplos en ``res/ai.txt``: avanzado ``train_time 50`` / ``research_time 80``; experto también ``unit_hp 120``; pesadilla ``train_time 40`` / ``research_time 60`` / ``unit_hp 140``.
- **Código**: ``definitions.py``, ``worldplayercomputer.py``, ``worldorders/base.py``, ``worldorders/production.py``, ``worldunit/worldcreature.py``; ``res/ai.txt``.
- **Documentos**: ``mod/aimaking.rst``.
- **Pruebas**: ``test_ai_start_settings.py``, ``test_ai_train_research_hp.py``.


1.4.5.3
-------

**Corrección: soldados de la IA intermedia atrapados en autoexploración (ataques muy tardíos o inestables)**

- **Síntoma**: En mapas pequeños (p. ej. ``jl1``), al invitar un ordenador intermedio con el humano inactivo, el primer ataque era muy inestable (~6 min a veces, 16–22 min otras). En 1.3.8.1 el ordenador agresivo atacaba de forma estable hacia 7–9 min en el mismo escenario.
- **Causa**: Desde 1.4, ``take_order`` protege el orden imperativo en cabeza (``auto_explore`` es imperativo): un ``go`` normal solo se encola y no puede sustituir la exploración. ``_send_explorer`` seguía recordando al explorador antiguo con ``go``, fallaba y asignaba nuevos exploradores hasta que casi todos los soldados estaban en ``auto_explore``, de modo que ``constant_attacks`` no tenía combatientes libres.
- **Corrección**: ``_send_explorer`` hace ``stop`` antes de recordar y limpia exploradores sobrantes para que normalmente explore solo una unidad.
- **Código**: ``worldplayercomputer.py`` (``_send_explorer``).
- **Verificación**: Comparación sin interfaz con varios seeds frente a 1.3.8.1; tras el arreglo, el primer daño de la IA intermedia en jl1 ronda 5–7 min con ~1,5 min de dispersión.

**Corrección: el salto por letra inicial en el menú de mapas saltaba el primer mapa y se retrasaba al cambiar de letra**

- **Síntoma**: En Un jugador → Iniciar una partida en (lista de mapas), una pulsación de letra a menudo caía en la segunda coincidencia (p. ej. ``m`` → ``m2`` en lugar de ``m1``, ``p`` → ``pm2`` en lugar de ``pm1``); al pulsar otra letra había una pausa de unos 0,7–1 s antes de saltar.
- **Causa**: El anuncio del título con ``keep_key`` devolvía a la cola todos los ``KEYDOWN`` de autocorrección, así que una pulsación se procesaba dos veces; recordar el último mapa insertaba un duplicado al frente de la lista, que ganaba si compartía la letra. ``_first_letter`` llamaba a ``translate_sound_number`` → ``_global_lookup_text`` sobre los nombres de mapa, costando ~1 s al recorrer una lista de cientos de entradas.
- **Corrección**: Conservar solo el primer ``KEYDOWN`` al interrumpir el habla y limpiar repeticiones tras el salto por letra; con selección fresca, buscar la primera coincidencia desde el inicio de la lista; recordar con ``default_choice_index`` en lugar de un duplicado; tomar el primer carácter del nombre del mapa y consultar los id TTS numéricos solo en la capa local.
- **Código**: ``clientmenu.py``, ``lib/voice.py``.
- **Pruebas**: ``test_menu_first_letter_jump.py``.


1.4.5.2
-------


**Mejora: amenaza (menace) multidimensional y overrides opcionales en rules**

- El ``menace`` por defecto ya no es solo el daño: combina daño, cobertura/acierto, enfriamiento, preparación (``*_ready``), HP, armadura, esquiva, alcance y velocidad (selección de objetivo y amenaza por casilla).
- Campos opcionales: ``menace`` / ``menace_vs`` (absoluto), ``menace_mult`` / ``menace_mult_vs`` (peso sobre la base auto). Parámetros: ``menace_armor_weight``, ``menace_dodge_weight``, ``menace_range_weight``, ``menace_speed_weight``, ``menace_hp_ref``.
- **Docs**: ``mod/modding.rst``, ``mod/aimaking.rst`` (EN/ZH).

**Mejora: persecución continua entre casillas (persecución real)**

- **Antes**: En modo ``chase``, al salir el enemigo de la casilla la IA emitía ``go`` automáticos a casillas vecinas y volvía a atacar — seguía siendo por órdenes, y la unidad podía quedarse «atacando» sin cruzar.
- **Ahora**: ``chase`` mantiene un solo ``AttackAction`` sobre el enemigo bloqueado y sigue por salidas entre casillas, sin spam de ``go``.
- **Hold**: ``position_to_hold`` al nacer sigue bloqueando salir en ofensivo / guardia. Defensivo / persecución están exentos (la persecución limpia el hold al cruzar). ``go`` / ``attack`` normales siguen llamando ``stop()`` y limpian el hold.
- **Código**: ``worldaction.py``, ``worldunit/world_ai_decision.py``, ``worldunit/world_movement.py``.
- **Docs**: ``player/unit-default-behavior.rst``.
- **Pruebas**: ``test_chase_continuous_pursuit.py``.

**Mejora: la pantalla de atributos muestra estadísticas con terreno en vivo**

- Alt+V muestra ``mdg_on_terrain`` / ``rdg_on_terrain`` / ``mdg_cd_on_terrain`` / ``rdg_cd_on_terrain`` y modificadores de carga por terreno.
- El terreno de la casilla actual (``mdg_vs`` / ``rdg_vs`` / etc.) y ``*_on_terrain`` alimentan daño, enfriamiento y velocidad en la UI (``*_vs`` de terreno = porcentaje decimal; ``speed_on_terrain`` sigue siendo velocidad absoluta).
- **Código**: ``attributes/terrain_effective.py``, ``attributes/combat_attributes.py``, ``attributes/basic_attributes.py``, ``attributes/bonus_handler.py``.
- **Pruebas**: ``test_terrain_attributes_ui.py``, ``test_terrain_effective_attributes.py``.

**Corrección: Tab ya no encuentra salidas en casillas nunca exploradas**

- **Síntoma**: En casillas nunca visitadas, Tab podía anunciar salidas del otro lado.
- **Causa**: La niebla recordaba salidas opuestas antes de entrar realmente.
- **Corrección**: Sin ``scouted_squares`` ni ``scouted_before_squares``, resumen / visibilidad en blanco; la niebla estática tras visitar sigue permitiendo Tab.
- **Código**: ``clientgame/game_unit_control.py``.
- **Pruebas**: ``test_unknown_square_tab_blank.py``.

**Corrección: pitido ``order_impossible`` tras matar un animal con Retroceso**

- **Síntoma**: Tras el ataque por defecto a un animal cazable, sonaba ``order_impossible``.
- **Causa**: ``AttackOrder`` trataba la desaparición del objetivo como fallo.
- **Corrección**: Completar la orden si el objetivo desaparece o ``hp <= 0``.
- **Código**: ``worldorders/movement.py``.
- **Pruebas**: ``test_hunting.py``.

**Corrección: orden por defecto sobre neutrales y daño de caza**

- ``go`` normal / por defecto sobre neutrales (no imperativo) solo mueve, sin AttackAction sin daño.
- ``attack`` normal sobre ``is_huntable`` (incluida caza por defecto con Retroceso) hace daño; solo el ataque imperativo hace que la IA trate neutrales como objetivos automáticos.
- **Código**: ``worldunit/world_ai_decision.py``, ``worldunit/worldcreature.py``.
- **Docs**: ``player/hunting.rst``, ``player/unit-default-behavior.rst``.
- **Pruebas**: ``test_neutral_no_auto_attack.py``, ``test_neutral_go_and_hunt_attack.py``.

**Solución: fallo al actualizar la percepción del jugador Computer (falta ``_buckets``)**

- **Síntoma**: Durante la partida (sobre todo con IA ``computer_only`` del mapa, aliados IA o tras cargar una partida) podía fallar en la fase de percepción del bucle principal con ``AttributeError: 'Computer' object has no attribute '_buckets'``.
- **Causa**: El índice espacial del jugador ``_buckets`` solo se inicializaba en el envoltorio ``Player.__init__``; guardar/cargar elimina ese campo de caché; las comprobaciones de visibilidad aliada en bloque (``bulk_visibility_check``) llaman a ``_potential_neighbors`` de los aliados y fallaban si un ``Computer`` aún no tenía ``_buckets``.
- **Solución**: Preinicializar ``_buckets`` en ``BasePlayer.__init__`` junto con las demás cachés de percepción; ``_potential_neighbors`` usa un diccionario vacío si falta; ``update_alliance`` borra la caché de instancia ``allied_vision`` para que un cambio de alianza no siga usando listas de aliados obsoletas.
- **Código**: ``worldplayerbase/base.py``, ``worldplayerbase/perception.py``, ``worldplayerbase/__init__.py``.
- **Pruebas**: ``test_meteors_computer_only.py``, ``test_phase3_parity.py``, ``test_neutral_passive_creep.py``.


1.4.5.1
-------

**Mejora: cobertura de terreno, modificadores por unidad y notación porcentual**

- ``class terrain`` en ``rules.txt`` admite ``cover <suelo> <aire>``, igual que ``speed``: ``terrain marsh h8`` en el mapa hereda cobertura por defecto; las líneas ``cover`` del mapa siguen anulando casillas concretas.
- El terreno puede modificar **tipos de unidad** con ``speed_vs``, ``cover_vs``, ``dodge_vs``, ``mdg_vs``, ``rdg_vs``, ``mdg_cd_vs``, ``rdg_cd_vs`` (p. ej. ``speed_vs knight .25 archer .5``). Basta con ``*_vs`` sin ``speed``/``cover`` global.
- Esos ``*_vs`` y ``mdg_on_terrain`` / ``rdg_on_terrain`` / ``mdg_cd_on_terrain`` / ``rdg_cd_on_terrain`` (y ``charge_*_terrain``) usan **porcentajes decimales 0–1** (``.5`` = ±50%%, ``.1`` = ±10%%) respecto al daño o enfriamiento base actual de la unidad.
- ``speed_on_terrain`` sigue siendo **velocidad absoluta** (distinto de ``speed_vs`` en porcentaje).
- ``speed`` / ``cover`` del mapa afectan a **todas** las unidades de la casilla; las diferencias por unidad van en el terreno o en el def de la unidad en ``rules.txt``.
- **Código**: ``worldterrain.py``, ``lib/square_terrain_rules.py``, ``world/world_map.py``, ``combat/hit_miss.py``, ``combat/damage_calculation.py``, ``combat/attack_action.py``, ``worldunit/world_movement.py``; mapas aleatorios emiten líneas ``cover`` (``rmg_templates.terrain_cover_line``).
- **Documentación**: ``mod/building-land-terrain.rst``; comentarios en ``res/ui/editor_palette.txt``.
- **Pruebas**: ``test_terrain_cover_defaults.py``, ``test_terrain_unit_vs.py``, ``test_unit_on_terrain_percent.py``; ``test_combat_terrain_modifiers.py`` actualizado a casos porcentuales.

Corrección de errores y mejoras en la experiencia de usuario de voz/audio:

**Corrección: enfriamiento de ataque cuerpo a cuerpo/a distancia (``mdg_cd`` / ``rdg_cd``) más lento que en rules**

- **Síntoma**: Con 1 s de enfriamiento en rules (p. ej. campesino ``mdg_cd 1``), el intervalo real era notablemente mayor que en 1.3.8.1 (~1,5 s frente a ~1,2 s; lo segundo es solo cuantización del tick de 300 ms).
- **Causa**: (1) Con ``mdg_ready`` / ``rdg_ready`` en 0, la rama de preparación consumía un tick extra antes de golpear; (2) los impactos instantáneos (``mdg_delay`` / ``rdg_delay`` 0) pasaban por un mínimo de 100 ms en ``_schedule_ballistic_hit``; (3) ``attack_action.aim()`` y ``damage_effects._schedule_ballistic_hit`` establecían ambos el enfriamiento, con una segunda escritura tras el retraso que alargaba ``next_attack_time``.
- **Corrección**: omitir preparación cuando ``ready=0`` y atacar al instante; sin suelo de 100 ms para impactos instantáneos; el enfriamiento se establece una sola vez en ``attack_action.aim()`` al iniciar el ataque.
- **Nota**: ``charge_mdg_cd`` / ``charge_rdg_cd`` usan otra ruta (``receive_hit`` inmediato, sin preparación/programación balística) y no se vieron afectados; el ritmo mixto carga + ataque normal mejora indirectamente con la corrección del CD normal.
- **Código**: ``combat/attack_action.py``, ``combat/damage_effects.py``.
- **Pruebas**: ``test_attack_cooldown_timing.py``.

**Mejora: rechazo de órdenes go y aviso de voz en terreno intransitable**

- Las unidades terrestres que ordenan ``go`` / ``patrol`` a casillas con ``is_ground 0``, o las aéreas a ``is_air 0``, reciben rechazo al encolar con ``ground_impassable`` / ``air_impassable``.
- Terreno con ``passable_units``: unidades fuera de la lista escuchan el título del tipo de unidad más «no puede pasar» (p. ej. footman, knight); los tipos en la lista (incl. ``is_a``) siguen pudiendo ``go``.
- **Código**: ``worldorders/base.py``, ``lib/square_terrain_rules.py``, ``clientgameentity/events.py``. **Voz**: ``messages`` 4979, 5700, 5701. **Pruebas**: ``test_water_impassable_order.py``.

**Solución: fantasma de niebla sin nombre después del suicidio de la unidad**

- **Síntoma**: Después de que una unidad se suicida, los objetivos que se mueven con tabulaciones en el mismo cuadrado aún podrían seleccionar un objeto sin un nombre legible.
- **Causa**: Después de la muerte ``place is None``, la memoria de la niebla de guerra no se borró a tiempo; Los objetos de memoria podían tener un ``title`` (sufijo de niebla) pero un ``short_title`` vacío, pero Tab aún los trataba como seleccionables.
- **Solución**: ``perception.py`` olvida la memoria cuando ``initial_model.place is None``; las unidades que salen de la percepción no se memorizan cuando ``place is None`` o cuando son las unidades muertas del propio jugador; ``game_unit_control.py`` ``is_visible`` requiere un ``short_title`` que no esté vacío.
- **Pruebas**: ``test_suicide_fog_ghost.py`` (se conservan la memoria de niebla del cadáver y las rutas de audio ambiental).

**Solución: el HP de la pared parpadeaba hacia arriba y hacia abajo mientras se ataca**

- **Síntoma**: Atacar ``wall`` y otros edificios ``is_repairable`` podría hacer que los HP o los sonidos que cambian la vida suban y bajen de forma intermitente.
- **Causa**: Los muros heredan ``is_repairable=True`` de los edificios, por lo que la lógica de ataque/reparación/umbral de captura podría interactuar; La sincronización de HP de niebla (``_sync_memory_hp_from_live``) sin llevar ``previous_hp`` a través de los intercambios de vista de percepción/memoria causó comentarios falsos sobre el cambio de vida.
- **Solución**: ``world_order.py`` / ``worldcreature.py`` / ``worldworker.py``: los edificios enemigos reparables por defecto son ``go``, los imperativo por defecto son ``attack``; reparar caminos vigilados con ``not is_an_enemy(target)``; ``game_navigation.py`` conserva el seguimiento de HP en las actualizaciones de niebla (``_take_hp_tracking`` / ``_apply_hp_tracking``).
- **Pruebas**: ``test_imperative_attack.py`` (ataque imperativo a paredes).

**Solución: la orden go normal interrumpía incorrectamente el ataque imperativo**

- **Síntoma**: Con una unidad en ataque forzado (p. ej. ayuntamiento), un ``go`` normal detenía el ataque, pero la selección de grupo (p. ej. F) seguía anunciando «atacar el ayuntamiento, ir a \<casilla\>» — comportamiento y voz incoherentes.
- **Causa**: ``take_order`` con ``forget_previous=True`` llamaba a ``cancel_all_orders()``, eliminando el ataque imperativo y encolando ``go``, mientras ``AttackAction`` podía permanecer en la unidad.
- **Solución**: Con una orden imperativa activa, los comandos normales (excepto ``stop``) se encolan automáticamente (``forget_previous=False``) sin reemplazar la cabeza imperativa; la unidad termina el ataque forzado antes del comando en cola. Tras un imperativo solo se permite **un** comando en cola; un nuevo comando normal **reemplaza** el ya encolado (igual que en 1.3.8.1).
- **Código**: ``worldunit/world_order.py`` ``take_order``.
- **Pruebas**: ``test_imperative_attack.py`` (``test_normal_go_queues_behind_imperative_attack``, ``test_only_one_queued_order_behind_imperative_attack``, etc.).

**Mejora: descripciones de voz del comportamiento de la unidad**

- Después de seleccionar un objetivo con la tecla Tab, Ctrl+Retroceso o ir + Ctrl+Entrar confirma "atacar \<objetivo\>" en lugar de "ir" para las unidades/edificios enemigos.
- Selección de grupo de teclas de acceso rápido (por ejemplo, F para lacayos): "Tú controlas N lacayos que atacan el ayuntamiento"; si se mueve mientras pelea, agrega "ir a c6".
- **Código**: ``clientgameentity/base.py`` ``_attack_action_title_msg``; ``properties.py`` ``orders_txt``; ``game_orders.py`` ``_say_validate_confirmation`` / ``_say_default_confirmation``; ``game_unit_control.py`` ``say_group``.
- **Pruebas**: ``test_attack_orders_txt.py``, ``test_imperative_attack.py``.

**Mejora: gritos de batalla en capas**

- Tres capas: ``shout_bg`` (fondo del campo de batalla), ``shout_unit`` (voz de la unidad), ``shout_event`` (primer choque/carga/críticos destacados); tiempos de reutilización globales y por cuadrado; ``formation_sound_queue`` escalona las ráfagas para que los gritos no se acumulen con los sonidos de los golpes en el mismo cuadro.
- **Código**: ``battle_shout_audio.py``, ``combat.py``, ``formation_sound_queue.py``.
- **Documentos**: ``mod/battle-shouts.rst``.
- **Pruebas**: ``test_battle_shout_audio.py``.

**Mejora: refactorización del motor de audio P0–P2**

- **Corrección**: borradores anteriores describían P0–P2 como capas de *prioridad* ambiental/combate/alertas; en realidad son **tres fases de refactorización** del motor de audio, distintas de los gritos en capas anteriores y de ``psounds.play(..., priority=…)``. Ver ``mod/audio-management.rst``.
- **P0 estructura**: ``lib/music_resolver.py``; ``sound_cache.clear_decoded()`` al cambiar mod/mapa; corrección de estado mutable en ``SoundSource`` / ``SoundManager``.
- **P1 UX**: ``audio/sfx_volume`` separado de ``main_volume``; espera de voz por event pump; fallback de música de menú unificado.
- **P2 pulido**: LFO de ambiente; ``lib/battle_music.py``; limpieza de ``music_resolver``; SFX en ``ui/`` con ``.ogg`` / ``.wav`` / ``.mp3`` (``.ogg`` preferido) y precarga en caliente (``preload_sounds`` / ``tick_preload``).
- **Atajos**: Home/End para SFX; Alt+Home/Alt+End para música.
- **Pruebas**: ``test_music_resolver.py``, ``test_audio_settings.py``, ``test_voice_pump.py``, ``test_ambient_stereo_volume.py``, ``test_battle_music.py``, ``test_sfx_formats.py``.

1.4.5.0
-------

Terreno configurable, contenedores de transporte, ``attack_inside_chance`` y mapas aleatorios:

**Terreno cuadrado configurable**

- El terreno es ``class terrain`` en ``rules.txt`` más las definiciones coincidentes de ``style.txt``; no hay terreno predeterminado en todo el motor en cada celda.
- El mapa ``terrain <name>`` aplica la transitabilidad, el agua, la velocidad y el terreno elevado según las reglas; ``class building_land`` amplía prados y zonas de construcción.
- Editor de mapas y subcelda ``square/x,y`` sintaxis: ``mod/building-land-terrain.rst``.

**Contenedores de transporte**

- ``passenger_attack_types``: tipos de unidades que pueden atacar objetivos externos mientras están dentro del contenedor.
- ``load_bonus``: por unidad cargada, agrega estadísticas al contenedor.
- ``passenger_bonus``: estadísticas agregadas al pasajero mientras está dentro; eliminado durante la descarga. Misma sintaxis que ``load_bonus``; Se puede combinar con ``load_bonus``.

**``attack_inside_chance``**

- Propiedad de contenedores abiertos: los ataques externos afectan a los pasajeros que se encuentran dentro en este porcentaje (por ejemplo, la pared ``attack_inside_chance 40``).

**Generador de mapas aleatorios**

- Las plantillas integradas enumeran cada terreno ``rmg_terrain 1`` según las reglas; La ubicación utiliza propiedades de reglas.
- Archivos ``random_map_template`` personalizados en ``cfg/randommap/`` o ``mods/.../randommap/``.
- Códigos compartidos: ``RMG1`` (abreviaturas integradas) / ``RMG2`` (nombres personalizados completos).

Véase ``mod/building-land-terrain.rst``, ``mod/randommap.rst``, ``mod/modding.rst`` (Contenedores de transporte); pruebas ``test_transport_bonus.py``, ``test_attack_inside_chance.py``, ``test_randommap.py``.

**Construyendo puentes sobre el agua**

- Los trabajadores pueden colocar tramos de ``wooden_bridge`` losa por losa en ríos, lagos y océanos (``is_buildable_on_water_only`` + ``bridge_terrain bridge_deck``).
- Fase de andamio: construcción transitable, sin paso hasta que esté completo; los tramos terminados se conectan con la costa o con otras cubiertas; neutral para todos los jugadores.
- El TTS del sitio coincide con otras entradas ``buildingsite``; pasos use ``bridge_deck`` / ``big_bridge`` ``ground wood``.
- Documentos: ``mod/water-bridge-building.rst``; pruebas: ``test_bridge_terrain.py``.

**Modificadores de combate de unidades en el terreno**

- ``mdg_on_terrain`` / ``rdg_on_terrain``, ``mdg_cd_on_terrain`` / ``rdg_cd_on_terrain``, ``charge_mdg_terrain`` / ``charge_rdg_terrain``, ``charge_mdg_cd_on_terrain`` / ``charge_rdg_cd_on_terrain``: ataque por terreno, enfriamiento y bonificaciones de carga para el **cuadro actual del atacante** (igual ``terrain value …`` enumera la sintaxis como ``speed_on_terrain``).
- Los modificadores de daño negativos debilitan los ataques; positivo ``*_cd_on_terrain`` alarga el tiempo de reutilización.
- Documentos: ``mod/building-land-terrain.rst``; pruebas: ``test_combat_terrain_modifiers.py``.

**Pasos del terreno y sonidos de caídas**

- ``move_on_<key>`` / ``falling_on_<key>`` ahora aceptan **nombres de tipo de terreno** (por ejemplo, ``ocean``) y categorías ``style.txt`` ``ground`` (por ejemplo, ``water``, ``grass``); Primero se prueba el nombre del tipo.
- Solución: en terrenos sin ``ground`` (por ejemplo, ``ocean``), ``falling_on_ocean`` nunca había coincidido anteriormente y solo se jugaba el ``falling`` genérico.
- Documentos: ``mod/modding.rst`` (Sistema de sonido de combate); pruebas: ``test_falling_terrain_sound.py``.

**Gritos de batalla (reproducción en capas)**

- Tres capas de combate: fondo del campo de batalla, voz de la unidad, momentos destacados del evento; tiempos de reutilización globales/por cuadrado.
- ``ui/style.txt``: ``shouts`` en ``def walking_unit``; Se activa cuando cualquiera de los bandos tiene ≥5 unidades de combate en el cuadrado.
- Código: ``battle_shout_audio.py``, ``combat.py``, ``formation_sound_queue.py``; pruebas: ``test_battle_shout_audio.py``.
- Documentos: ``mod/battle-shouts.rst``.

1.4.4.9
-------

Se corrigió un error por el cual la distancia mínima de carga efectiva no funcionaba.

Se actualizó la documentación.

1.4.4.8
-------

Terreno de subceldas para autores de mapas y el editor de mapas:

Terreno de subcelda dentro de un cuadrado.

- Los comandos de terreno pueden apuntar a un área dentro de un cuadrado con sintaxis ``square/x,y``, por ejemplo ``high_grounds a1/1,1 a1/1,2``.
- ``subcell_precision N`` controla la subdivisión. El valor predeterminado es ``3`` y acepta valores de ``2`` a ``20``.
- Comandos admitidos: ``terrain``, ``high_grounds``, ``speed``, ``cover``, ``water``, ``ground`` y ``no_air``.
- El combate, el movimiento, la velocidad del terreno, la cobertura y las comprobaciones en terreno elevado pueden utilizar la subcélula real de la unidad.

Comportamiento del editor y navegación de Zoom

- La exploración del mapa en modo zoom anuncia el terreno actual de la subcelda, incluido el terreno elevado parcial.
- En el editor de mapas experimental, Enter aplica el terreno seleccionado a la subcelda actual mientras el modo de zoom está habilitado.
- Los mapas guardados escriben anulaciones de subceldas con la sintaxis ``square/x,y``.

1.4.4.7
-------

Fórmulas de umbral de XP de héroe (``xp_threshold_growth``) y restablecimiento de XP posterior al nivel (``level_up_reset_xp``):

``Hero XP threshold formulas (``xp_threshold_growth``)``

- Las definiciones de héroe se pueden configurar ``max_level`` + ``xp_threshold_growth``; ``rules.txt`` carga los autocompletados ``xp_thresholds`` para que los modders no tengan que enumerar a mano docenas o cientos de valores de XP acumulativos.
- Tipos de curvas: ``linear``, ``quadratic``, ``polynomial``, ``geometric`` (ver Héroes en ``modding.rst``).
- Compatible con versiones anteriores con ``xp_thresholds`` explícito (la lista explícita gana). Las definiciones secundarias pueden ``is_a`` heredar ``xp_threshold_growth`` y anular solo ``max_level``.
- Implementación: ``soundrts/xp_threshold_growth.py``, ``soundrts/definitions.py``; pruebas: ``test_xp_threshold_growth.py``.

``Post-level-up XP reset (``level_up_reset_xp``)``

- Opcional ``level_up_reset_xp 1`` en definiciones de héroe: la XP actual se vuelve 0 después de cada nivel de combate; El valor predeterminado ``0`` mantiene XP acumulativo.
- Cuando ``1``, prefiera ``xp_thresholds`` por nivel, no totales acumulativos.
- Implementación: ``soundrts/worldunit/world_status_update.py``; pruebas: ``test_level_up_combat_stats.py``.

1.4.4.6
-------

Limpieza de nombres de sonido de mod, sistema de habilidades unificado, efectos de habilidades genéricas, filtros de objetivos de habilidades y exclusiones de etiquetas, escalamiento de estadísticas de nivel, desbloqueo de habilidades de nivel, transferencia de héroe de campaña, sonidos de uso de elementos de mochila, sonidos de preparación/listo personalizados, alternancia de teclas de acceso rápido de mochila/equipo, nivel inicial de héroe y visualización de XP de nivel 0:

Cambio de nombre de clave de sonido de ataque

- Los sonidos de ataque ``ui/style.txt`` ahora prefieren las teclas ``mdg`` / ``rdg``:
  ``launch_mdg`` / ``launch_rdg``, ``mdg_hit`` / ``rdg_hit``,
  ``mdg_hit_vs`` / ``rdg_hit_vs``, ``mdg_missed`` / ``rdg_missed``,
  y ``mdg_dodge`` / ``rdg_dodge``.
- Los sonidos de carga usan ``launch_charge_mdg`` / ``launch_charge_rdg`` y
  ``charge_mdg_hit`` / ``charge_rdg_hit``.
- Se han migrado los archivos empaquetados ``style.txt``; Las antiguas claves ``matk`` / ``ratk`` siguen siendo compatibles como alternativa.

Sonidos listos para personalizar

- Las habilidades con ``ready \<seconds\>`` pueden definir ``ready \<sound\>`` en el estilo de habilidad; Los disparadores manuales y automáticos lo reproducen cuando comienza la preparación.
- La preparación de ataque normal puede reproducir sonidos del estilo de unidad ``mdg_ready`` / ``rdg_ready``.

Sistema de habilidades unificado

- Un ``class skill`` puede usarse tanto manualmente como activarse automáticamente; no se requieren listas de gemelos separadas.
- Campos de habilidad: ``auto_trigger 1``, ``manual_use 1`` (predeterminado 1), ``trigger_timing``.
- ``trigger_timing``: ``on_hit`` | ``on_attack`` | ``on_attack_replace`` | ``on_damaged``.
- Las habilidades aprendidas se encuentran en ``can_use_skill``; el menú de comandos muestra solo las habilidades ``manual_use 1``.
- Las listas heredadas aún funcionan: ``active_trigger_skills``, ``attack_trigger_skills``,
  ``attack_replace_skills``, ``passive_trigger_skills`` siguen siendo compatibles junto con los nuevos campos.

Efectos de habilidades genéricas

- Se corrigió el daño ``harm_target N`` / ``harm_area N R``; daño de combate ``harm_target mdg`` / ``harm_area mdg R`` (tubería completa).
- Combinaciones ``burst mdg N (interval X)`` o `` (delays …)``; retroceso ``push``; ``buffs`` / ``debuffs``; ``deploy``; ``summon``.
- Legacy ``teleportation`` / ``recall`` / ``conversion`` / ``raise_dead`` / ``resurrection`` todavía funciona.
- Las tasas de activación, las condiciones de HP y las listas de ventajas/desventajas de inicio de ataque siguen siendo compatibles; ver ``mod/skills-and-effects.htm``.

``Target type filters and exclusions (``-etiqueta``)``

- ``class skill`` admite ``harm_target_type`` en ``burst`` / ``harm_target`` / ``harm_area`` / ``push``; enemigos predeterminados solo cuando no están configurados.
- El prefijo ``-`` excluye una etiqueta (por ejemplo, ``-building``). Se aplica a ``harm_target_type``, ``heal_target_type``, ``mdg_targets`` / ``rdg_targets``, mejora/desventaja ``target_type``.
- Exclusiones de diplomacia: ``-enemy``, ``-allied``, ``-neutral``.
- Ejemplos: ``harm_target_type enemy unit -building``; ``heal_target_type unit -undead``; ``mdg_targets -building``.

**Bonificaciones de estadísticas por subir de nivel (``*_per_level``)**

- Las unidades pueden configurar ``\<stat\>\_per_level`` en ``rules.txt`` para la mayoría de las estadísticas de combate, vida, maná, curación/daño y regeneración; cada nivel sube agrega un paso.
- Ejemplos: ``hp_max_per_level``, ``mdg_per_level``, ``charge_mdg_per_level``, ``mdg_crit_rate_per_level``, ``mana_max_per_level``, ``heal_cd_per_level``, etc.
- La restauración del héroe de campaña vuelve a aplicar bonificaciones acumulativas hasta el nivel guardado.

Nivel inicial del héroe y visualización de estado.

- ``level`` / ``xp`` en definiciones de héroe en ``rules.txt`` (requiere ``xp_thresholds``); ``level \> 1`` aplica ``*_per_level`` acumulativo al generar.
- ``level 0``: empezar por debajo del nivel 1; El estado de la pestaña muestra el nivel 0 y XP hacia ``xp_thresholds[0]``.
- Los héroes con ``xp_thresholds`` siempre anuncian el nivel en el estado de pestaña (incluidos 0 y 1).

``Full heal on level up (``level_up_heal_full``)``

- Opcional ``level_up_heal_full 1`` en definiciones de héroe: restaura HP y maná completos en cada nivel superior; El valor predeterminado ``0`` mantiene solo la ganancia incremental de HP/maná.

Desbloqueos de habilidades de nivel y libros de habilidades.

- Unidad ``level_skills \<level\> \<skill\> …``: se agrega automáticamente a ``can_use_skill`` cuando se alcanza ese nivel (con notificación de voz).
- Unidad ``learn_level_skills``: puerta de nivel de aprendizaje de libros adicional (más estricta con el elemento ``learn_level``).
- Libros de habilidades: aprendizaje permanente mediante mochila ``use_item``; la recogida no se concede cuando está cerrada.
- No dupliques la misma habilidad en ``level_skills`` y un libro.

Transferencia de héroe de campaña

- Definiciones de héroe: ``campaign_carryover 1`` (opcional ``campaign_carryover_stats``, ``campaign_carryover_inventory``, ``campaign_carryover_id``).
- Al ganar, el nivel/XP y la mochila se guardan en ``user/campaigns.ini``; el próximo capítulo se restaura; La cooperativa no persiste.
- Opcional ``hero_min_level 13:2 …`` en ``campaign.txt`` para pisos nivelados por capítulo.

Sonidos de uso de elementos de mochila (style.txt)

- Misma búsqueda de tres niveles que recoger/entregar: artículo ``use`` / ``on_use`` → unidad ``use_\<item type\>`` → global ``item_used`` (``def thing``).
- Los sonidos se reproducen sólo después de que el servidor haya confirmado el éxito; no hay voz optimista "usada" en Enter.
- Libros de habilidades: usar sonido + título de habilidad + ``skill_learned``; otros consumibles: título del artículo + "usado".
- Los consumibles se eliminan del inventario en caso de éxito; El libro de habilidades ``unequip`` ya no elimina las habilidades aprendidas permanentemente.

Teclas de acceso rápido para mochila/equipo

- Shift+V alterna entre mochila y equipo (clásico y en capas); Ctrl+V eliminado; F3 en capas todavía funciona.

Documentos: ``mod/modding.rst``, ``mod/modding.rst``, ``mod/skills-and-effects.htm``, ``mod/campaign-hero-carryover.htm``
Pruebas: ``test_level_skills.py``, ``test_level_up_combat_stats.py``, ``test_campaign_hero.py``, ``test_wuxia_skills.py``, ``test_worldskill_deploy.py``, ``test_target_type_exclusions.py``, ``test_hit_vs_buff_sounds.py``, ``test_damage_seq_burst.py``,
``test_changelog_138x.py``, ``test_skill_trigger_sounds.py``, ``test_inventory_backpack.py``

1.4.4.5
-------

Mapa aleatorio estilo HoMM/Civ5, orden de captura predeterminado, operaciones anfibias de IA, corrección de puntuación Ctrl+Shift+F4, editor de mapas de teclas de acceso rápido:

Mapa aleatorio: inspirado en HoMM/Civ5

- menú del modo victoria: conquista / económico / exploración / supervivencia (TTS 5425–5430)
- PDI del mapa: ruinas antiguas, cuarteles capturables, creeps centrales, tesoro opcional
- compartir códigos: 11º campo de victoria; ``res/rules.txt``: ``ancient_ruin``, ``captured_barracks``
- documentos: ``player/homm-civ5-play.htm``; ``randommap.rst``
- pruebas: ``test_randommap.py``

Orden de captura predeterminado (can_capture)

- ``capture_hp_threshold 100``: ``can_capture 1`` → ocupación predeterminada; ``can_capture 0`` → atacar/mover solo
- los umbrales por debajo de 100 aún requieren combate para capturar el umbral
- documentos: ``mod/modding.rst``; jugadores ``player/unit-default-behavior.htm`` §4
- pruebas: ``test_capture_default_order.py``

Operaciones de IA entre aguas

- reunión anfibia, asaltos de transporte, mantenimiento naval en mapas acuáticos
- pruebas: ``test_worldplayercomputer_water.py``, ``test_ai_naval_m3.py``

Tren: escalar lote a la población restante

- espacio insuficiente para el pop cuando se entrena por lotes → entrenar tantos como sea posible (por ejemplo, 5 solicitados, 3 pop → 3 entrenados); El margen cero sigue fallando
- ``worldorders/production.py`` (``TrainOrder._max_train_count_for_population``)
- pruebas: ``test_train_population.py``

Solución: Ctrl+Shift+F4 cambio de vista frente a puntuación

- puntuación humana; sin recompensas de victoria pasivas o de IA después del cambio; Línea de base de enemigos derrotados que puntúan en el primer cambio.
- pruebas: ``test_change_player_scoring.py``

Editor de mapeo de teclas de acceso rápido

- Opciones → Mapeo de teclas (hermano del esquema de teclas de acceso rápido); ``hotkey_remapping_menu.py``, ``hotkey_editor.py``, ``hotkey_catalogs.py``
- 8 capas en capas + ~179 fijaciones clásicas; por mod ``user/hotkey_overrides/{mod_key}.json``; inicio efectivo del próximo juego
- búsqueda, variantes avanzadas, claves de alias (``binding_id@default_key``), importación/exportación del portapapeles
- catálogo TTS 5500–5684; variantes avanzadas clásicas completas; correcciones de etiquetas de grupo de control
- etiquetas: Alt+Espacio → modo en primera persona; Ctrl+F2 → alternar pantalla
- documentos: ``mod/hotkey-mapping-editor.htm``, ``player/layered-hotkeys.htm``
- pruebas: ``test_hotkey_editor*.py``, ``test_hotkey_catalog_tts.py``, ``test_hotkey_editor_mod_isolation.py``

1.4.4.4
-------

Tarjetas de carga retrasadas, puntuación y calificaciones, logros por facción, metaprogreso, CrazyMod, correcciones de UX:

Tarjetas previas a la misión retrasadas

- ``cards.txt``: ``delay \<seconds\>``, ``delay_minutes \<n\>`` — efectos del programa después del tiempo de juego (``world.schedule_after``, respeta ``timer_coefficient``)
- ``tech \<upgrade_id\>`` en tarjetas; combinable con ``spawn`` / ``resource`` bajo un retardo compartido
- voz al aplicar: efectos después de N minutos/segundos; en llamas: efecto de tarjeta de equipamiento activado (TTS 5387–5393)
- vainilla: ``card_reinforcements_delayed`` (3 lacayos después de 10 min), ``card_delayed_melee_weapon`` (``melee_weapon`` después de 8 min)
- logros: ``reinforcement_contract`` → refuerzos retrasados; ``defeat_expert`` → tarjeta de arma cuerpo a cuerpo retrasada
- documentos: ``mod/delayed-card-loadout.htm`` (jugadores: ``player/loadout-cards.htm``)
- pruebas: ``test_cards.py``, ``test_card_loadout.py`` (``-k delay`` / ``-k delayed``)

Puntuación y calificaciones con letras después del juego

- documentos: ``mod/score-grading-system.htm`` (jugadores: ``player/score-and-grades.htm``)
- base de siete dimensiones con límite de 800; La bonificación por derrota de la IA es adicional y está excluida del denominador porcentual.
- grado de derrota limitado a D (``grade_total`` máx. 479)
- ganar + utilización < 50%: dimensión de eficiencia frugal (TTS 5251)
- minería en mapas sin capacidad de depósito: proporcional a la recopilación de referencia (1000 = 100 pts); mapas de campaña sin depósito sin cambios
- supervivencia 0 si no se producen unidades; pérdida/demolición de edificios 5 puntos por edificio (en lugar de 10)
- Se eliminaron los ayudantes de puntuación heredados no utilizados de ``worldplayerbase/resources.py``.
- pruebas: ``test_score_breakdown.py``

Logros y datos de clasificación

- Teniente (``rank_lieutenant``): 200 medallas, 1 espacio de equipamiento
- ``defeat_beginner`` repetir medalla 8; ``perfect_survival`` requiere supervivencia ≥90 y construcción de defensa ≥90

Correcciones

- trabajador ``can_gather all``: la interfaz de usuario del atributo ya no duplica "todos" cuando las listas de depósito y construcción son ambas ``all``
- pruebas: ``conftest`` restaura ``res.mods`` después de las pruebas de cambio de mod
- equipamiento/UX de facción aleatoria; Transmisión de derrota de NPC bloqueada por ``broadcasts_defeat_and_quit``

Progreso por facción y meta

- ``achievements_per_faction 1``, ``\_meta.json``, ``scope meta``; campaña excluida

LocoMod 9

- hitos por facción, metaniveles, ajustes de equilibrio

Documentación (reproductor/desarrollador)

- Índice: ``help-index.htm``, ``player/README.htm``, ``mod/README.htm``

Transferencia de héroe de campaña (según reglas)

- ``rules.txt``: ``campaign_carryover 1`` (opcional ``campaign_carryover_id``, ``campaign_carryover_stats``, ``campaign_carryover_inventory``)
- ``campaign.txt``: ``hero_min_level 13:2 …`` para niveles de piso de capítulos
- salvado en victoria a ``user/campaigns.ini`` (``hero_\<id\>\_xp`` / ``\_level`` / ``\_inventory``); restaurado el siguiente capítulo; la cooperativa no persiste
- independiente de ``campaign_flag`` / ``add_inventory_item``; ver ``modding.rst``, ``mapmaking.rst``, ``mod/campaign-hero-carryover.htm``
- implementación: ``soundrts/campaign_hero.py``; pruebas: ``test_campaign_hero.py``

Correcciones y voz

- mapas de carriles: ``has_entered`` con coordenadas basadas en 1 (por ejemplo, ``8,2``) ya no choca con las claves de cuadrícula basadas en 0; la ruina desencadena el trabajo
- entradas de texto (compartir código, semilla, etc.): Ctrl+V pegar a través de la API del portapapeles pygame-ce
- HoMM/Civ5 y TTS de misiones secundarias de campaña se movieron de 5107–5123 a 5425–5441 para evitar conflictos de identificación.

1.4.4.3
-------

Logros y arsenal (fases 2 y 3: medallas, rangos, cartas, equipamiento previo a la misión):

- nueva entrada de Logros del menú principal: lista de logros + armería (rango, honores, total de medallas, cargos de tarjeta)
- después de una escaramuza/mapa aleatorio contra computadora, se evalúan los desbloqueos de ``achievements.txt``; voz para desbloqueos, medallas, tarjetas, ascensos de rango y espacios de equipamiento adicionales
- el progreso se guarda por mod: ``user/achievements/\<mod\>.json``
- Carga de cartas previa a la misión: Un jugador → Iniciar en el mapa → Iniciar, luego recoger hasta N cartas por rango (Teniente = 1 espacio, Capitán = 2,… en ``titles.txt``); Solo TrainingGame (mapa personalizado o aleatorio versus IA, no campaña ni multijugador)
- los efectos se aplican al inicio del juego: recursos adicionales y/o unidades cerca de tu inicio; un cargo gastado por tarjeta utilizada
- la generación de cartas no utiliza población; los engendros aleatorios de facciones usan equivalentes de facciones
- solución: las tarjetas de equipamiento no se aplicaron porque el jugador local solo se detectó después de que existiera ``GameInterface``; ahora se aplica después de cargar el mapa, antes de que se abra la interfaz
- Armería: al explorar una carta se habla de su efecto (bonificación inicial, aparición, rango requerido si está bloqueado)
- Repetir finalización: volver a alcanzar un logro ya desbloqueado otorga solo medallas ``repeat_medal \<n\>`` (sin tarjeta, honor ni voz de desbloqueo); las medallas aún avanzan en el rango
- exclusión voluntaria del mod: ``achievements_enabled 0`` en ``rules.txt`` oculta la entrada del menú y omite el procesamiento de carga/post-juego
- ``AI ``starting_units`` bonuses in ``ai.txt`` do not consume population`` (los inicios del mapa todavía funcionan); ``starting_population`` no ha cambiado
- datos: ``res/achievements.txt``, ``res/cards.txt``, ``res/titles.txt``; Identificadores TTS 5244–5367, etc.
- documentos: ``achievement-system.htm`` (``achievement-system.htm``)
- pruebas: ``test_achievements.py``, ``test_cards.py``, ``test_titles.py``, ``test_card_loadout.py``

1.4.4.2
-------

Contraobjetivo de IA (``counter_skill`` en ``ai.txt``):

- las unidades informáticas utilizan ``mdg_vs`` / ``rdg_vs`` (y herencia ``is_a``) al seleccionar objetivos y enviar ataques
- nuevo comando de script ``counter_skill \<0-100\>``: ``0`` = ignorar contadores (solo ``menace``), ``100`` = elegir siempre el mejor contador; Los valores intermedios combinan ambos.
- niveles básicos en ``res/ai.txt``: principiante ``25``, intermedio ``50``, avanzado ``75``, experto ``90``, pesadilla ``100``; omitido en un script mod por defecto es ``100``
- nuevo ``starting_resources`` / ``starting_units`` en ``ai.txt``: recursos y unidades adicionales agregados en la parte superior del inicio del mapa para las computadoras invitadas (la misma sintaxis que los comandos del mapa; se aplica una vez al inicio del juego, no en el bucle del script)
- nuevo ``starting_population`` en ``ai.txt`` y mapas: límite de población adicional (entero simple, no ×1000) agregado encima de las casas/unidades; todavía limitado por ``global_population_limit``
- inicios de bonificación básica: recursos intermedios +50/+50; avanzado +100/+100 y 2 lacayos 2 arqueros; experto +200/+200 y ejército 5/4/2; pesadilla +400/+400 y 8/6/4 ejército
- documentos: ``doc_src/src/en/aimaking.rst``, ``doc_src/src/zh/aimaking.rst``
- pruebas: ``test_ai_counter_targeting.py``, ``test_ai_loader_and_menu.py``, ``test_ai_start_settings.py``

1.4.3.9
-------

Teclas de acceso rápido de interfaz en capas (base global + capa por modo):

- ``bindings.txt`` único dividido en ``global_bindings.txt`` y siete archivos de modo (unidad/edificio/comando/skill/help/map/diplomacy); orden de carga: global → modo actual → ``cfg/bindings.txt`` → mod anexar
- Cambio de tecla F: unidad F1↔edificio, comando F2↔habilidad, inventario F3↔equipo, ayuda y consulta F4, diplomacia F12, exploración de mapa de entrada/salida ESC; nombre del modo anunciado en el interruptor
- la capa global mantiene recursos (z/x/SHIFT z/c), movimiento, saltos cuadrados, confirmación de comando, F9/F11, etc.; La antigua ayuda F1/F4 y la diplomacia directa F12 ahora ingresan a modos de superposición dedicados.
- modo de unidad: trabajadores ``s``/``w`` (antes ``d``/``e``); soldados 1 a 7 en ``d/e``…``;``/``p``; ranuras de modo de construcción ``building1``–``building16`` (``d/f/g/h/j/k/l/;`` + ``e/r/t/y/u/i/o/p``)
- modo comando teclas de acceso rápido de índice de 30 ranuras; modo de mapa ``f/g/m/p`` realiza un ciclo de depósitos/prados/pasajes en el cuadrado actual (sin saltos de cuadrado); ESC al mapa anuncia el resumen del cuadrado y restaura silenciosamente el último objetivo del mapa
- mod ``style.txt``: ``keyboard worker``, ``keyboard soldier1``–``7``, ``keyboard building1``–``16``; ``bindings.txt`` el cuerpo ahora es un código auxiliar de compatibilidad
- las subpantallas de inventario/equipo/atributos llaman a ``restore_active_bindings`` al salir; enlaces del editor sin cambios
- teclas de acceso rápido clásicas de un solo archivo: `````[general] layered_hotkeys = 0``` en ``user/SoundRTS.ini`` (predeterminado ``1`` = en capas); o menú principal Opciones → Esquema de teclas de acceso rápido: teclas de acceso rápido en capas/teclas de acceso rápido clásicas (efectivo en el próximo juego); cargas clásicas ``legacy_bindings.txt``, sin capas de modo de tecla F, ESC no ingresa a la exploración del mapa
- Los mods pueden personalizar cada esquema: en capas a través de ``ui/*_bindings.txt`` o agregar ``ui/bindings.txt``; clásico a través de ``ui/legacy_bindings.txt`` o agregar ``ui/bindings.txt``
- documentos: ``../player/layered-hotkeys.htm``, ``../player/layered-hotkeys.htm``
- pruebas: ``test_layered_bindings.py``, ``test_map_browse_target_persist.py``

Campañas estilo Age of Empires DE (un jugador + cooperativo):

- un jugador: navegador de misiones (``synopsis``, cinco niveles de dificultad persistentes, capítulos completados/bloqueados, reintento); HP enemigo/escala de daño por nivel (Estándar + solo = 100%)
- cooperativo: multijugador de historia y misión (espacios para jugadores + socios aliados de IA, introducción/escenas/objetivos compartidos, sin tratado); la dificultad y el número de enemigos escalan enemigos; TTS de campaña cargado automáticamente para nombres de lugares localizados
- ver ``../player/campaign-menu.htm`` (``../player/campaign-menu.htm``)
- pruebas: ``test_changelog_1429_coop_campaign_difficulty.py``, ``test_changelog_1429b_campaign_browser_difficulty.py``, ``test_changelog_1429c_coop_story_mission.py``, ``test_changelog_1429d_coop_player_slots.py``, ``test_coop_campaign_place_names.py``

1.4.3.8
-------

Campos de construcción, objetivos progresivos y tumores de fluencia Zerg:

- ``build_field_radius`` (mosaico BFS) vs ``build_field_radius_m`` (metros de `` (x,y)``); Los proveedores de medidores pintan marcas cuando ``build_field_persists`` / ``build_field_spreads``: corrige las comprobaciones de construcción de fluencia de medidores exclusivas de Hatchery.
- El disparador ``register_objective`` registra números primarios para la victoria sin F9/voz; la victoria usa ``\_required_objective_numbers`` vs ``\_completed_objective_numbers`` (no hay victoria prematura cuando los goles se revelan uno por uno)
- F9 / ``add_objective``: "Objetivo principal N:" cuando hay múltiples objetivos; dos puntos después del número; objetivo único omite número
- Mod de StarCraft: tumor de fluencia / tumor de Queen Spawn Extender tumor de fluencia; atributos de habilidad ``summon_requires_build_field``, ``summon_requires_marked_field``
- documentos: ``campaign/progressive-objectives.htm``, ``../player/starcraft-zerg-creep.htm``; ``modding.rst``, ``mapmaking.rst``
- pruebas: ``test_build_rules.py`` (tumor arrastrado), ``test_campaign_alliance_transfer_triggers.py`` (register_objective), ``test_objective_announce.py``

1.4.3.7
-------

Etiquetas de voz del sistema de caza y vida silvestre:

- Caza al estilo Age of Empires: ``is_huntable`` los animales dejan ``food_carcass`` depósitos; los trabajadores los recogen; los ciervos/ovejas huyen; las ovejas pueden ser pastoreadas (``can_herd`` / ``herdable``)
- Vida silvestre anunciada como "animal" (por ejemplo, "ciervo, animal"), no como "neutral, NPC"; los resúmenes cuadrados utilizan un cubo de animales separado
- Las máquinas tragamonedas ``computer_only`` exclusivas para vida silvestre no se unen a la alianza ``"ai"`` (no con jugadores, criaturas hostiles u otras manadas; las máquinas tragamonedas mixtas no cambian)
- Ctrl+Shift+F4 para un jugador solo de vida silvestre dice "eres un animal"; Los jugadores mixtos de NPC + vida silvestre todavía dicen "eres NPC neutral"
- Los mapas aleatorios generan vida silvestre y huertos cerca de los inicios; ``hunting_techniques`` mejora la recolección de cadáveres
- documentos: ``../player/hunting.htm``; ``modding.rst`` sección de caza
- pruebas: ``soundrts/tests/test_hunting.py``, ``test_hunting_herd.py``, ``test_wildlife_identification.py``, ``test_wildlife_alliance.py``

1.4.3.6
-------

Ataques de ráfaga/secuencia (``damage_seq``):

- intervalo de ráfaga fijo: ahora se respetan las reglas ``(interval …)`` (se codificaron en 0,4 s)
- omitir ``(damage …)`` para dividir automáticamente la base ``mdg`` / ``rdg`` de manera uniforme (admite daño fraccional)
- cada disparo en ráfaga activa ``launch_mdg`` / ``launch_rdg``; enumerar múltiples ID de sonido en ``style.txt``
- reglas básicas: nuevo ``repeating_crossbowman`` (actualización de arquero; estilo Age of Empires Chu Ko Nu)
- pruebas: ``soundrts/tests/test_damage_seq_burst.py``
- documentos: ``../player/burst-attacks.htm``; ``modding.rst`` Sección del sistema de combate

1.4.3.5
-------

Combate AI contra unidades neutrales:

- Las unidades de jugador en modo ``offensive``, ``defensive`` o ``chase`` no atacan automáticamente a neutrales.
  unidades (``computer_only ... neutral``)
- el modo defensivo no huye cuando solo hay neutrales presentes
- El ataque forzado (``imperative`` ir/atacar, por ejemplo, Ctrl+hacer clic en la unidad) todavía funciona
- los creeps neutrales permanecen en guardia + contraataque de su lado; ver ``../player/unit-default-behavior.htm``

1.4.3.4
-------

Generador de mapas aleatorios de procedimientos (RMG):

- Entrada: menú principal Iniciar un juego → Mapa aleatorio; o Mapa aleatorio en la lista de mapas de creación de juegos en línea
- Opciones: plantilla (estándar/rápida/macro/carriles), tamaño, número de jugadores, equipos 2 contra 2, monstruos, recursos, terreno, agua, tesoro, semillas, tratado.
- Después de la generación, se anuncian el código semilla y compartido; F5/F6 reproducirlos desde el historial de voz (aún disponible en el menú de invitación AI)
- Importar código compartido salta los menús paso a paso; formato ``RMG1:…`` — consulte `Random map guide <randommap.htm>`_
- Las entradas de texto del menú (compartir código, semilla, inicio de sesión, etc.) admiten Ctrl+A/C/V/X seleccionar todo, copiar, pegar, cortar
- Código: ``soundrts/randommap.py``, ``soundrts/randommap_menu.py``; pruebas ``soundrts/tests/test_randommap.py``

1.4.3.3
-------

Condiciones indexadas (``killed_target`` / ``npc_has_item`` / ``unit_lost`` / ``building_lost`` / ``key_unit_killed``):

- Índice de generación global (cualquier cuadrado): ``(killed_target \<index\> \<type\> [enemy|ally])``, `` (npc_has_item \<index\> \<type\> \<item\>)``, `` (unit_lost \<index\> \<type\>)``, `` (building_lost \<index\> \<type\>)``, `` (key_unit_killed \<index\> \<type\>)``
- Índice cuadrado: ``(killed_target \<square\> \<index\> \<type\>)``, `` (npc_has_item \<square\> \<index\> \<type\> \<item\>)``, etc.
- Mismas reglas de índice que ``killed_target`` / ``npc_has_item``; solo la enésima unidad/edificio generado en esa casilla
- Ejemplo: ``(building_lost 1 townhall) (defeat)`` falla sólo si el primer ayuntamiento generado es destruido (cualquier casilla); `` (building_lost a1 1 townhall)`` es específico de un cuadrado; `` (unit_lost 3 footman) (defeat)`` falla sólo si el lacayo n.º 3 muere
- Demostración: La leyenda de Raynor capítulo 1; ver ``campaign/unit-index.htm``
- Pruebas: ``soundrts/tests/test_map_select_loss_triggers.py``

1.4.3.2
-------

Unidades sin numerar (rules.txt, ``no_number 1``):

- Se aplica sólo a tipos de unidades con ``no_number 1``; las unidades predeterminadas (por ejemplo, campesinos) siempre mantienen números de serie ("campesino 1 en a1")
- Con ``no_number 1`` y sólo una unidad de vivienda de ese tipo: sin número de serie ("Guan Yu en a1", "caballero líder en a1")
- Con ``no_number 1`` y dos o más de ese tipo: números de serie ("Guan Yu 1", "Guan Yu 2")
- Los resúmenes de grupo, cuadro y batalla siguen la misma regla (por ejemplo, "tú controlas a Guan Yu y 2 caballeros de escolta")
- Véase ``modding.rst``; ejemplos de campaña ``raynor``, ``npc_knight_leader`` en ``The Legend of Raynor/rules.txt``

1.4.3.1
-------

Inventario y equipo:

- Shift+V: mochila (todos los artículos en el inventario); Ctrl+V: equipamiento (armas y armaduras)
- mutuamente excluyentes con la pantalla de propiedades Alt+V; requiere exactamente una unidad amiga seleccionada
- Teclas en pantalla: flechas para explorar, Ingresar equipar/usar, Mayús+Ingresar desequipar, Eliminar/Mayús+Eliminar soltar, g lee la introducción
- modelo de artículo unificado: ``class item`` con ``equippable_as_weapon 1`` / ``equippable_as_armor 1``; las estadísticas se aplican al equipar
- a partir de ``weapons`` / ``armor`` que son elementos equipables que ingresan automáticamente al inventario; equipado silenciosamente cuando no hay equipo incorporado de ese tipo y ``spawn_weapons_equipped`` / ``spawn_armor_equipped`` es 1 (predeterminado; necesita ``inventory_capacity`` > 0)
- ``class weapon`` / ``class armor`` heredados permanecen integrados (solo lectura en la pantalla del equipo)
- equipo mixto incorporado + elemento: incorporado equipado en el momento del desove; con ``spawn_weapons_equipped 1``, las armas de los objetos permanecen en la mochila y no se pueden equipar; interruptores incorporados solo con elemento incorporado, solo con elemento, sin conmutación cruzada (lo mismo para armadura)

Comportamiento predeterminado de la unidad (rules.txt):

- ``ai_mode``: inicio del modo AI — ``offensive``, ``defensive``, ``guard`` o ``chase`` (no ``patrol``)
- ``auto_gather`` / ``auto_repair``: trabajador que se reúne y repara automáticamente al inicio del juego (predeterminado 1)
- ``auto_explore``: las unidades móviles comienzan con la exploración automática activada (predeterminado 0)
- ``can_auto_explore 1``: el menú de la unidad ofrece habilitar/deshabilitar comandos de exploración automática

Dar artículos a los NPC:

- Orden ``give``: haga clic derecho en una unidad no hostil, menú de comando o acceso directo ``g``
- necesidades objetivo ``receive_items 1``; Lista blanca ``accepted_items`` opcional y filtro de relación ``accept_from``
- condición de activación ``npc_has_item``; demostración multijugador ``res/multi/give_demo.txt``; campaña cap. 14–16 (``The Legend of Raynor/14.txt``\ –``16.txt``) para entrega aliada/neutral/enemiga
- ``npc_has_item`` / ``killed_target`` sintaxis de índice de unidad (``\<square\> \<index\> \<type\>``); demostración La leyenda de Raynor capítulo 28; ver ``campaign/unit-index.htm``

Victoria por encontrar objetos:

- la condición de activación ``has_item`` verifica el inventario del jugador para un tipo de artículo determinado (recuento opcional)
- el artículo debe permanecer en el inventario (``consume_on_pickup`` no debe ser 1)
- ejemplo: La leyenda de Raynor capítulo 17 (``lost_amulet``)

Transporte a plaza y entrega de historia:

- condición de activación ``has_brought_item``: la unidad del jugador llega a un cuadrado mientras lleva un objeto (sin caída)
- acción desencadenante ``remove_item``: eliminar y destruir elementos de los inventarios de los jugadores; utilizar con ``cut_scene`` para entrega narrativa
- acción desencadenante ``do``: ejecuta múltiples subacciones en orden (``if`` no puede reemplazar esto)
- ejemplo: La leyenda de Raynor capítulo 18 (``mana_potion`` en el santuario c3)

Elementos del terreno y condiciones compuestas:

- acción desencadenante ``remove_ground_item``: eliminar elementos en el suelo en un cuadrado (por ejemplo, eliminar el tesoro después de abrirlo)
- condición de activación ``and``: verdadera solo cuando todas las subcondiciones son verdaderas
- Sintaxis ``find``: cuadrado antes del tipo, incluso dentro de ``not``; El orden incorrecto hace que las condiciones casi siempre sean verdaderas.
- ejemplo: La Leyenda de Raynor capítulo 20 (solta el tesoro, luego recoge todas las monedas de oro)

Desencadenantes de la diplomacia de campaña y la transferencia de unidades:

- acción desencadenante ``alliance_request``: un jugador solicita alianza; en campañas el humano acepta con Ctrl+F4 (sin selección de objetivo F12)
- condiciones de activación ``alliance_with`` / ``alliance_request_pending``
- acción desencadenante ``transfer_units`` (alias ``convert_units``, ``change_owner``): cambiar la propiedad de la unidad entre jugadores
- acción desencadenante ``allied_assist``: las unidades aliadas luchan solas (guardia→persecución); selector de unidad opcional para interruptor parcial
- acción desencadenante ``allied_control``: otorga mando directo sobre el ejército de un aliado (todo el aliado o unidades seleccionadas); unidades incomparables cambian a persecución
- acción desencadenante ``add_inventory_item``: poner elementos en el inventario de la unidad (transporte entre capítulos, recompensas de misiones)
- acciones de activación ``set_ai_mode`` / ``set_yield_on_defeat``: modo AI en tiempo de ejecución y alternancia de duelo de rendimiento
- condiciones ``units_yielded`` / ``units_yielded_by``, ``has_entered``; acciones ``stop_all_units`` / ``release_yielded_units``: recuentos de rendimiento (filtrar por atacante), entrada en casilla, alto el fuego, restaurar el combate
- La Leyenda de Raynor capítulos 24-27 (arco de la alianza del norte); ver ``../player/campaign-northern-arc.htm``

``phase_targets`` sintaxis de exclusión:

- un ``-`` inicial excluye una coincidencia (por ejemplo, ``phase_targets -building`` = todas las unidades excepto los edificios)
- incluye y excluye se pueden mezclar (por ejemplo, ``phase_targets soldier -footman``)

``is_a`` herencia de exclusión ``-`` prefijo:

- p.ej. ``is_a footman(-hp_max)`` es equivalente a ``is_a footman(apart hp_max)``
- múltiples exclusiones: ``is_a footman(-hp_max -mdg)``

Errores solucionados:

- Se corrigió la pérdida de la selección de unidad después de una actualización ``can_upgrade_to`` o una transformación ``can_change_to``: por ejemplo, un arquero seleccionado con g permanece seleccionado después de actualizar a un arquero oscuro, sin volver a seleccionar

1.4.3.0
-------

Errores solucionados:

- Se corrigió un error grave en la victoria de la campaña: cuando un mapa de campaña tenía dos o más computadoras enemigas, completar los objetivos no terminaba el juego; la causa principal fue mutar la lista de jugadores mientras se iteraba durante la liquidación de la victoria.
- Se corrigieron unidades y objetos que desaparecían de un cuadrado durante 4 a 5 segundos después de que una unidad se marchaba.
- en campañas, F12 (alianza dinámica) ya no selecciona ningún objetivo; Las computadoras con script de activación no son jugadores oponentes reales.
- los equipos desencadenantes promovidos por ``(ai easy)`` y desencadenantes similares se anuncian como "NPC" en lugar del nombre interno ``ai_timers``; su derrota ya no se anuncia en las campañas
- Ctrl+Shift+F4 ahora anuncia las computadoras activadoras como "NPC"

1.4.2.9
-------

- los mapas descargados de un servidor mantienen su nombre original
- los mapas con el mismo contenido que un mapa local no se vuelven a descargar
- las repeticiones multijugador se almacenan como ``replay1``, ``replay2``, ``replay3``, etc.

1.4.2.8
-------

- pequeño aumento de rendimiento gracias a las optimizaciones de Cython
- computadoras neutrales: agregue la palabra clave ``neutral`` a una línea ``computer_only``; Las IA neutrales no atacan a menos que sean atacadas primero.
- ``player_start \<N\> \<square\>`` arregla el cuadrado de generación para el jugador N (consulte la guía de creación de mapas)

1.4.2.7
-------

- Se puede cambiar el nombre de las partidas guardadas y reproducidas (cualquier idioma/caracteres): edite archivos en ``user/saves`` o ``user/replays``, o presione Shift+Enter en un archivo en el menú de restauración/reproducción
- Eliminar pide confirmación; Mayús+Suprimir elimina inmediatamente

1.4.2.6
-------

- hasta 10 espacios para guardar por mod; Cada mod tiene sus propios guardados, puntos de memoria y repeticiones.
- cancelar un juego crea un punto de memoria; "Continuar juego sin terminar" aparece en el menú principal.
- Los archivos de reproducción también son específicos del mod.

1.4.2.5
-------

- ``can_advance`` para actualizaciones de fase (distintas de ``can_research``); se muestra en la interfaz de propiedades
- La fase inicial predeterminada se muestra al inicio del juego cuando un edificio tiene ``can_advance``
- ``hide_locked_commands`` en ``def parameters`` oculta comandos cuyos requisitos no se cumplen

1.4.2.4
-------

- nuevo ``class phase`` (progresión de estilo de edad): ``phase_targets``, ``phase bonus``, ``units_auto_upgrade``
- alianza dinámica: cada solicitud de alianza ahora tiene su propio tiempo de reutilización

1.4.2.3
-------

- alianza dinámica durante un juego (F12 / Shift+F12 seleccionar objetivo; F4 solicitar; Ctrl+F4 aceptar; Shift+F4 cancelar/rechazar/dejar); Las alianzas previas al juego no se pueden cambiar en el juego.
- correcciones de errores de campaña cooperativa

1.4.2.2
-------

- modo tratado: paz por una duración determinada (hasta 20 minutos), luego guerra
- campaña cooperativa en servidores: cualquier jugador que complete objetivos contribuye al equipo

1.4.2.1
-------

Errores solucionados:

- Los sonidos de los pasajes ya no retrasan los anuncios de nombres de lugares y coordenadas.
- Las unidades ya no obtienen bonificación de velocidad con cada resurrección.
- Los cambios de actualización en costo, costo_tiempo y costo_población ahora persisten después de la investigación.
- Las mejoras de curación y daño ya no se aplican a todos los tipos de unidades.
- altitud de la unidad aérea restaurada al comportamiento 1.3.8.1

1.4.2.0
-------

Errores solucionados:

- las unidades revividas pueden recibir órdenes nuevamente
- Los autoataques ya no provocan daño de carga.
- Las actualizaciones con descuento ya no afectan a las unidades sin la tecnología de descuento.
- La salpicadura de carga terrestre ya no golpea a las unidades aéreas.
- los transportes con capacidad ≥ 99 ya no se cargan solos

1.4.1.9
-------

- ``square_name`` jerarquía hasta 3 niveles (provincia/ciudad/distrito); TTS anuncia nombres al ingresar desde otra región
- más optimizaciones de rendimiento

1.4.1.8
-------

- las coordenadas del mapa utilizan ``x,y`` (por ejemplo, ``1,1``) en lugar de letra+número; La notación heredada todavía se acepta.
- ``square_name`` para nombrar cuadrados; traducciones en ``tts.txt``
- Las unidades iniciales y los recursos de la facción se pueden definir en ``rules.txt`` (las definiciones del mapa tienen prioridad)

1.4.1.7
-------

- sistema de habilidades unificado (``class skill``) con ``effect_target`` y ``effect_range``
- mejoras de estadísticas múltiples, mejoras de aura (``buff_radius``), parámetros ampliados de daño/curación/regeneración

1.4.1.6
-------

- Las desventajas se pueden definir en las armas.
- Se corrigió el error de carga del juego guardado.

1.4.1.5
-------

- Palabra clave ``intro`` en ``style.txt`` para descripciones de unidades
- percepción diagonal restaurada
- UI de producción fija en edificios no productivos

1.4.1.4
-------

- 1.3.5.2 activadores migrados; Mapas td1-td3 jugables

1.4.1.3
-------

- sistema de armas y armaduras; cambio manual de arma (A / Shift+A / B+X); ``auto_weapon_switch``
- sistema de elementos migrado desde 1.3.5.2
- muros y puertas reconstruibles

1.4.1.2
-------

- ``can_repair`` sobre los trabajadores; Búsqueda mejorada de rutas de unidades de agua y minería costera.
- más atributos en la interfaz de propiedades

1.4.1.1
-------

- interfaz de propiedades mejorada con navegación interactiva (can_train, skills, research, can_build)
- ``can_repair_ships`` para trabajadores y edificios; reparación de barcos en tierra (distancia 6) y reparación de automóviles de edificios (distancia 8)

1.4.1
-----

- La vista RPG en primera persona es de 360°; precisión de movimiento mejorada

1.4.0.9
-------

- guía del modo RPG en primera persona; Zoom dinámico F8 de 3×3 a 15×15; navegación con reconocimiento de ruta

1.4.0.8
-------

- ``minimal_mdg`` / ``minimal_rdg`` renombrado nuevamente a ``minimal_damage``
- Teclas de acceso rápido para habilidades RPG (1–0) en modo primera persona

1.4.0.7
-------

- tasas de aciertos críticos fijadas; Mod loco jugable

1.4.0.6
-------

- modo espectador en servidores; Sonidos de victoria/derrota en multijugador arreglados.

1.4.0.5
-------

- Palabras clave ``food`` reemplazadas por ``population`` (por ejemplo, ``population_cost``)
- economía más rica: construcción de recursos, cultivo y producción automáticos/manuales
- ``rpg_bindings.txt`` reservado para futuras personalizaciones de teclas de acceso rápido de RPG

1.4.0.4
-------

- ``auto_production`` / ``manual_production``; ``is_gather`` / ``is_create``; ``class resource`` separado de ``class deposit``

1.4.0.3
-------

- Fondo de facción y música de batalla (``\<faction\>\_music``, ``\<faction\>\_battle_music``)

1.4.0.2
-------

- sonidos de selección/confirmación/retorno de menú; Música de fondo por menú y música de batalla.

1.4.0.1
-------

- mecánica de carga y contracarga; tasas de activación de mejoras ampliadas
- nuevas condiciones de derrota: ``unit_lost``, ``key_unit_killed``, ``key_units_killed``, ``units_lost``, ``buildings_lost``, ``has_killed``; ``killed_target`` y ``has_killed`` admiten ``enemy`` / ``ally``

1.4

- reelaboración del combate: ``mdg`` + ``mdg_vs`` (aditivo), crítico, perforador, explotar
- sistema hero y XP desde 1.3.5.2 integrado
- Los parámetros ``title``/campaña/mapa aceptan cadenas entrecomilladas; ``tts.txt`` formato de traducción
- Se admiten mapas avanzados desempaquetados en ``multi/``
- Se corrigieron los sonidos que se reproducían al escribir nombres coincidentes en los cuadros de entrada.

1.3.9.8
-------

- sistema de mejora/desventaja de 1.3.5.2 integrado
- Los enemigos aparecen inmediatamente al entrar en su casilla.

1.3.9.7
-------

- ``can_train`` con cantidades; ``can_change_to``; Corrección del menú ``can_use_tech`` / ``can_use_skill``

1.3.9.6
-------

- costo porcentual/coste_tiempo/coste_población en las actualizaciones; visualización de recursos decimales

1.3.9.5
-------

- filtros de objetos (teclas M / N); ``cfg/language.txt`` selección de idioma

1.3.9.3
-------

- correcciones de cobertura/esquiva del terreno; la investigación se aplica a unidades futuras; sonidos de salpicaduras eliminados temporalmente

1.3.9.2
-------

- efectos de la mejora en coste/tiempo/población; sonidos de salpicaduras; atributos flotantes en la interfaz de usuario de propiedades

1.3.9.1
-------

- propiedades de salpicadura ``\_vs``; sonido retrasado ``falling``; regla de ataque de altura del proyectil

1.3.9.0
-------

- ``extraction_time`` / ``extraction_qty`` restaurado; Interfaz de propiedades Alt+V con ``attributes_bindings.txt``

1.3.8.8
-------

- ``can_gather`` / ``gather_time`` / ``gather_qty`` sobre los trabajadores; ``is_rewards`` / ``rewards_resource``

1.3.8.7
-------

- matar/destruir recompensas de recursos; reembolso por autodemolición

1.3.8.5
-------

- mapas específicos de mod a través de ``mods/\<mod\>/multi/``

1.3.8.4
-------

- producción de recursos de construcción (``is_production``, ``production_type``, etc.)

1.3.8.3
-------

- herencia flexible ``is_a`` (selectiva, de exclusión, multiparental)

1.3.8.2
-------

- capturar la propiedad; ``mdg_projectile`` / cobertura del terreno/esquivar; contenedores de salida mejorados
- importantes modificaciones de combate: sistema ``mdg``/``rdg``/``mdf``/``rdf``; secuencias de daño; ``class skill``; modos de guardia/persecución; refactorización del sistema de sonido

1.3.8.1
-------

Para juegos multijugador, esta versión requiere:

- cliente: 1.3.8 o posterior
- servidor: 1.2-c12 o posterior

Principales cambios desde 1.3.8:

Errores solucionados:

- en un juego restaurado, la tecla R seleccionaría a cualquier soldado (gracias a Marco Oros por informar del error)
- cuando crear un menú lleva demasiado tiempo, se acumularían teclas repetidas
- con suerte evitar cualquier problema de volumen cuando se crea una fuente de sonido
- Los mapas personalizados aparecerán después de los mapas oficiales.
- ejecutar server.py no requiere ningún paquete

1.3.8
-----

Para juegos multijugador, esta versión requiere:

- cliente: 1.3.8 o posterior
- servidor: 1.2-c12 o posterior

Principales cambios desde 1.3.7:

- agregado tts_digit_coficient en cfg/parameters.toml

Errores solucionados:

- Los caminos entre el suelo y el agua se mantendrán si ambos cuadrados son de tierra.
- las unidades huirán a la casilla anterior con más frecuencia
- Manejar adecuadamente archivos de reproducción que no son marcas de tiempo (gracias a dnl-nash).
- enviar informes de errores sólo si el cliente es un ejecutable

Traducciones:

- se agregó traducción al bielorruso (gracias a Uladzimir)
- traducción al eslovaco actualizada (gracias a Marco Oros)

1.3.7
-----

Para juegos multijugador, esta versión requiere:

- cliente: 1.3.7 o posterior
- servidor: 1.2-c12 o posterior

Cambios desde 1.3.6:

Ahora las unidades pueden atacar desde el interior de vehículos o edificios:

- las unidades a distancia pueden atacar como de costumbre
- Las unidades cuerpo a cuerpo sólo pueden atacar desde el suelo y sin ningún alcance adicional.
- las unidades cuerpo a cuerpo no pueden atacar desde vehículos aéreos
- en el juego predeterminado: las unidades pueden entrar por muros, puertas y torres

Se solucionaron problemas con los contraataques a una plaza cercana:

- Las unidades que no puedan contraatacar permanecerán en silencio.
- las unidades defensivas no contraatacarán

Otro:

- restauró el "¡ataque!" notificación
- corrección de error: una unidad no entraría a un edificio si la orden se daba desde otra casilla
- arreglado: restaurar el juego
- los ataques entre cuadros podrían funcionar mejor

Modificación:

- añadido Armor_vs
- ahora "damage_vs" funciona con "is_a" (incluidos varios niveles de "herencia" y "herencia" múltiple)

Elaboración de mapas:

- mapas oficiales "multi" movidos a res/multi
- Los "mapas de carpetas" multijugador deben estar comprimidos para poder jugar en línea
- Se eliminó el archivo "maperror.txt" (la información ya está en el mensaje de error del juego).

Cambios en el formato de la campaña:

- mods.txt reemplazado con la palabra clave "mods" en Campaign.txt
- Palabra clave "título" en campaña.txt
- nueva restricción: un mapa de misión complejo debe almacenarse como un archivo zip

1.3.6
-----

Para juegos multijugador, esta versión requiere:

- cliente: 1.3.6 o posterior
- servidor: 1.2-c12 o posterior

Cambios desde 1.3.5:

Comportamiento de la unidad:

- error solucionado: las unidades ofensivas cercanas contraatacarán automáticamente nuevamente (se moverán a la casilla del atacante y luego regresarán a sus posiciones iniciales)
- error solucionado: las unidades defensivas huirán nuevamente

Interfaz:

- la descripción de las unidades controladas será menos confusa
- seguimiento de grupo mejorado (tecla de espacio): la interfaz generalmente seguirá al frente del grupo
- error solucionado: en style.txt, noise_if_very_damged nunca se reproduciría
- error solucionado: SAPI no funcionaba

Agua:

- de ahora en adelante, el juego no creará caminos anfibios (resuelve el siguiente problema: si el camino más corto al destino incluyera un cuadrado de agua, las unidades terrestres caminarían hacia el agua y morirían)
- Problema solucionado: un mago podía retirar unidades de agua a casillas que no fueran de agua (ahora un mago retirará unidades de agua a la casilla de agua adyacente más cercana).

Multijugador:

- iniciar un servidor no privado configurará automáticamente el enrutador (funciona solo si UPnP está activado en el enrutador; el enrutador elimina automáticamente la configuración después de 20 minutos de inactividad)
- configuración más sencilla del servidor independiente
- descubrimiento automático del servidor local mediante transmisión UDP (el servidor local aparecerá en el menú "elegir un servidor en una lista").
- error solucionado: en juegos multijugador, un jugador que no sea administrador podría establecer una velocidad más lenta

Traducciones:

- Traducciones actualizadas al portugués brasileño, chino, checo, italiano y eslovaco.

Elaboración de mapas:

- cuando sea posible, emitir una advertencia en lugar de un error de mapa
- error solucionado: en algunos casos, un disparador seleccionaba más unidades de las especificadas. Por ejemplo, si hay 3 dragones y muchos lacayos en a1, (a1 10 lacayos dragón) seleccionaría 3 dragones y 7 lacayos.

1.3.5
-----

Para juegos multijugador, esta versión requiere:

- cliente: 1.3.5 o posterior
- servidor: 1.2-c12 o posterior

Cambios desde 1.3.4:

- error solucionado: no se podía guardar un juego con terreno
- Corregido: el sonido del golpe no se emitía si mataba al objetivo.
- arreglado: el juego se congelaría si no había suficiente espacio en un cuadrado para crear una unidad

Internacionalización:

- convirtió todos los archivos tts.txt a UTF-8 con firma BOM. La codificación todavía está definida explícitamente en la primera línea como UTF-8. La firma BOM puede ayudar a algunos editores de texto a seleccionar UTF-8 automáticamente.
- siempre usará UTF-8 (o ASCII) para archivos de texto distintos de tts.txt (rules.txt, style.txt, etc.)
- traducción al español actualizada (gracias a Oscar Corona)

1.3.4
-----

Para juegos multijugador, esta versión requiere:

- cliente: 1.3.4 o posterior
- servidor: 1.2-c12 o posterior

Cambios desde 1.3.3:

- probablemente se corrigió el habla en algunos casos más (infórmenos si aún no puede iniciar el cliente)
- guardado y restaurado restaurado (parece estar funcionando, pero tenga cuidado)
- recursos y tecnología infinitos restaurados para "computadora agresiva 2" (más interesante)

Multijugador:

- el cliente recordará la lista de servidores descargada previamente y la usará si el metaservidor está temporalmente inactivo
- en "ingrese la dirección IP del servidor", al ingresar una dirección IP vacía se seleccionará su computadora (no es necesario escribir: "localhost")
- servidor independiente: se eliminó la dependencia de pygame

Interfaz:

- comando de consola: "a u_recall" agregará la actualización de recuperación al jugador actual
- error menor solucionado: la interfaz no seguía a una unidad dentro de un transporte (si la unidad estaba en modo de seguimiento antes de ser transportada)

Internacionalización:

- traducción italiana actualizada (gracias a Luigi Russo)

Campaña principal:

- se agregó el capítulo 12, un pequeño mapa para mostrar cómo funcionan los bosques densos (la regla es: "cualquier camino entre dos bosques densos está bloqueado")

Consejo: para comprobar rápidamente si hay mejoras en un capítulo específico de una campaña que ya has jugado:

- presione la tecla "consola" debajo de Escape y presione "v" y Enter para una victoria instantánea
- o editar user/campaigns.ini: en [single_campaign] "chapter = 12", por ejemplo

1.3.3
-----

Para juegos multijugador, esta versión requiere:

- cliente: 1.3.3 o posterior (si es compatible)
- servidor: 1.2-c12, 1.3.0, 1.3.1, 1.3.2, 1.3.3 o posterior (si es compatible)

Cambios desde 1.3.2:

- error solucionado: una unidad no se detenía después de usar una habilidad que requería acercarse (niebla mortal, exorcismo...) y se movía hacia el enemigo...
- error solucionado: el juego requeriría un objetivo para una habilidad centrada en el lanzador (por ejemplo: resucitar a los muertos)
- error solucionado: no se podía ver el agua desde terreno bajo (por ejemplo en el mapa jl7)

La interfaz del mapa debería parecer más natural:

- Moverse en el mapa no causará colisiones si controlas una unidad voladora.
- Moverse en el mapa no causará colisiones si estás definiendo el objetivo de una orden de retirada (por ejemplo)
- Se eliminaron las colisiones entre el agua y el terreno bajo.

Bosques densos:

- error solucionado: los bosques densos crearían caminos cuando se despejaran (incluso si no había caminos antes)
- ahora los bosques son densos si tienen al menos 7 bosques (en lugar de 3)
- mapa multijugador 8: actualizado (7 bosques) y mejorado (economía más rápida)
- editor: paleta de terreno actualizada (bosque denso si hay al menos 7 bosques)

Internacionalización:

- error solucionado: los mapas con caracteres que no sean US-ASCII no se podían leer en plataformas que usan GBK o UTF-8 de forma predeterminada (ahora los mapas siempre se leen como UTF-8 y los errores se reemplazan con "?")
- convirtió los siguientes mapas a UTF-8: bs2, can1, qc1, qc2 y qc3
- traducción polaca actualizada (gracias a Patryk Mojsiewicz)

Pequeños cambios en la campaña principal:

- Capítulo 9: con el error de "niebla mortal" solucionado, los nigromantes deberían ser más fáciles de manejar
- capítulos 5 y 10 ligeramente mejorados

Consejo: para comprobar rápidamente si hay mejoras en un capítulo específico de una campaña que ya has jugado:

- presione la tecla "consola" debajo de Escape y presione "v" y Enter para una victoria instantánea
- o editar usuario/campañas.ini: en [single_campaign] "chapter = 11", por ejemplo

1.3.2
-----

Cambios desde 1.3.1:

Principales cambios:

- el menú "elegir un servidor" incluirá cualquier servidor con una versión de servidor compatible (no solo la misma versión), por lo que los servidores no tendrán que actualizarse con tanta frecuencia
- Los clientes compatibles con diferentes versiones podrán jugar juntos.
- los servidores "más cercanos" aparecerán primero en el menú "elegir un servidor" (servidores con el menor retraso de respuesta)
- el tiempo necesario para comprobar si un servidor está disponible se mencionará (expresado en milisegundos) en el menú "elegir un servidor" para comparar
- Los servidores no disponibles no aparecerán en el menú "elegir un servidor".

Cambios menores:

- disminuyó ligeramente la detalle de server.log
- Se mejoró la guía del servidor independiente (aunque todavía no es perfecta)
- Se agregaron "notas de la versión" a la documentación.

1.3.1
-----

Cambios desde 1.3.0:

- probablemente solucionado: el juego no se iniciaba en Windows 7 (ImportError: falló la carga de DLL al importar _socket)
- solucionado: a veces el juego no iniciaba hasta que se elimina la carpeta "gen_py" en "appdata\local\Temp" (AttributeError: el módulo 'win32com.gen_py...' no tiene el atributo 'CLSIDToClassMap')
- solucionado: podría faltar vcruntime140.dll
- arreglado: no se pudo obtener la lista de servidores
- arreglado: presionar A se comportará como antes y presionar Control+A solo seleccionará órdenes inactivas

1.3.0
-----

Cambios desde 1.2-c12:

Principales cambios:

- sólo se pueden construir muros y puertas en las salidas (o cualquier edificio "construible sólo en las salidas")
- ahora sólo se puede construir una torre en el centro de un subcuadrado y sólo una torre por subcuadrado. La ubicación de una torre se puede seleccionar de varias formas:

  - en modo zoom: selecciona el subcuadrado actual (debe estar libre)
  - en modo cuadrado: selecciona cualquier subcuadrado libre, comenzando por el central
  - si se selecciona algún objeto: selecciona el subcuadrado circundante (debe estar libre)

- ahora el lector de pantalla es el TTS predeterminado

Cambios técnicos:

- migró a Python 3
- reemplazó todos los TTS con access_output2 (parcheado para soportar Linux)

Errores solucionados:

- no podía controlar una unidad resucitada que estaba en un grupo
- un trabajador que pospusiera la construcción o reunión para eliminar a un intruso no regresaría a su tarea y la completaría en el lugar
- una unidad podría ver una meseta desde abajo
- una unidad no podía ver en diagonal
- No se pudo seleccionar un cuadrado como objetivo para construir una puerta (se seleccionará una salida libre)

Mejoras en la interfaz:

- modo zoom: validar una orden de construcción de un muro (o una puerta) sin seleccionar un objetivo específico seleccionará automáticamente la salida local (si no está bloqueada)
- La pestaña seleccionará cualquier enemigo primero.
- Al presionar Escape cuando se selecciona un objetivo, se seleccionará el cuadrado actual.
- error solucionado: ahora al entrar o salir del modo zoom se seleccionará el minicuadrado o cuadrado como objetivo (en lugar de mantener el objetivo seleccionado)
- se agregaron comas en algunos mensajes (para mayor claridad)
- resumen enemigo más corto
- error solucionado: diría "sitio de construcción" y no el tipo de edificio
- error solucionado: en el modo zoom, un orden predeterminado para un edificio no establecía el punto de reunión en la subcuadrada sino en la plaza
- error solucionado: un juego pausado no se cerraba
- error solucionado: presionar Espacio indicará las órdenes exactas incluso cuando algunas unidades tienen órdenes diferentes (Esto es muy útil para verificar cuántos trabajadores están recolectando oro, madera, etc. (presionando D). Esto podría ser útil para saber cuántas unidades en un grupo se están moviendo y cuántas han llegado. Presionando Control + Shift + S obtendrá un resumen completo de las órdenes de los soldados y trabajadores).
- en el modo de construcción, la pestaña seleccionará prados antes de las salidas
- la descripción de una orden de patrulla recapitulará todos los puntos de ruta
- error solucionado: al presionar Tab se seleccionarían salidas bloqueadas
- error solucionado: ya no es posible construir otro muro en la misma salida
- modo zoom: si no se encuentra ningún terreno edificable mientras se ha validado una orden de construcción en una subcuadra, se generará un error (en lugar de buscar un terreno edificable en la plaza circundante)
