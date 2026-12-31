
Notas de lançamento
==================

.. contents::

1.5.3.5
-------

**Corrigido: as metamorfoses da larva em StarCraft 2 agora exigem os edificios tecnologicos originais, entrada duplicada da viper removida, zergling de StarCraft 1 precisa de spawning_pool**

- **Corrigido**: em StarCraft 2 a ``larva`` podia antes mutar para quase qualquer unidade Zerg (``zergling``, barata, hidralisco, mutalisco...) assim que houvesse recursos, sem nenhum edificio tecnologico, porque essas unidades nao declaravam ``requirements``; as mesmas unidades tambem figuravam em ``can_train`` dos seus edificios, por isso a ``viper`` aparecia duas vezes nos menus: metamorfose de larva sem requisito e treinamento na Hive. Cada unidade obtivel da larva declara agora seu requisito canonico (``spawning_pool``, ``baneling_nest``, ``roach_warren``, ``hydralisk_den``, ``lurker_den``, ``infestor_pit``, ``spire``, ``ultralisk_cavern``, ``greater_spire``), o ``can_upgrade_to`` da larva e o unico caminho de producao e as entradas ``can_train`` duplicadas foram removidas (a Hive mantem o treinamento de zangoes). O ``ravager`` entra na lista de metamorfoses atras de ``roach_warren``.
- **Corrigido**: StarCraft 1 foi auditado da mesma forma: exceto o ``zergling``, o restante ja tinha requisito de edificio; o zergling declara agora ``requirements spawning_pool`` e a ``hatchery`` nao treina mais zerglings diretamente.
- **Corrigido**: Warcraft 1/2/3 tinha o mesmo defeito: unidades avancadas sem ``requirements`` treinaveis assim que houvesse recursos. Em WC1/WC2 os arqueiros (``archer``/``spearman``) exigem agora serraria, cavalheiros/saqueadores/ogros (``knight``/``raider``/``ogre``) exigem ferraria e a ``catapult`` exige serraria + ferraria; em WC3 o ``knight`` exige castelo + serraria + cofre arcano, o ``priest`` treina no santuario arcano, ``raider``/``shaman`` orcs passam para beastiario/cabana espiritual, ``troll_headhunter``/``troll_berserker`` exigem serraria (o berserker tambem salao de nivel 2), os mortos-vivos ``abomination``/``necromancer`` juntam-se a banshee/gargoyle/dragao gelido com o matadouro como unico produtor (a cripta treina apenas carniceiros) e o ``druid_of_the_claw`` passa ao ancestral do conhecimento: unidades avancadas ja nao surgem tambem em produtores de baixo nivel (``lumber_mill``, ``blacksmith``, ``arcane_vault``, ``arcane_sanctum``, ``beastiary``, ``spirit_lodge``, ``slaughterhouse``, ``ancient_of_lore``).
- **Corrigido**: as melhorias de edificios em Warcraft 1/2/3 e StarCraft 2 eram antes gratuitas: a ordem cobra (custo total destino - custo total atual), mas as regras guardavam apenas a taxa de melhoria (normalmente menor que o total atual), entao a diferenca era cortada para 0. As cadeias das prefeituras guardam agora totais cumulativos, e a diferenca equivale a taxa original: WC3 ``keep``/``castle``, ``stronghold``/``fortress``, ``halls_of_the_dead``/``black_citadel``, ``tree_of_ages``/``tree_of_eternity``; WC2 ``keep``/``castle``/``fortress``; WC1 ``keep``/``stronghold``; SC2 ``orbital_command``/``planetary_fortress``, ``warp_gate``, ``hatchery``->``lair``->``hive`` e ``greater_spire`` cobram agora corretamente; a ``tower`` de WC2 exige agora ``blacksmith``, como no original. Os edificios de nivel 1 (necropole, cripta, altar, zigurate...) nao tem requisitos no original tambem e nao mudam; as mudancas de forma de unidade (explorador, paladino...) tambem sao gratuitas no original e nao mudam.
- **Nota**: o surgimento continuo de larvas na hatchery (limite 3, a cada 11 segundos; igual em Lair/Hive) ja correspondia ao StarCraft 2 original e nao muda; esta versao apenas acrescenta os requisitos e remove os duplicados.
- **Verificado**: ``soundrts/tests/test_classic_rts_mods.py`` fixa a tabela de requisitos da larva SC2, o produtor unico da ``viper`` (somente larva), os requisitos Zerg de SC1 e os requisitos/produtor unico das unidades WC1/2/3; ``soundrts/tests/test_changelog_1535.py`` confere estas notas contra as regras e a tabela de taxas de melhoria de edificios.
- **Escopo**: ``mods/starcraft2/rules.txt``, ``mods/starcraft1/rules.txt``, ``mods/warcraft1/rules.txt``, ``mods/warcraft2/rules.txt``, ``mods/warcraft3/rules.txt``, ``soundrts/tests/test_classic_rts_mods.py``, ``soundrts/tests/test_changelog_1535.py``.

1.5.3.4
-------

**Corrigido: os cinco mods RTS classicos agora aplicam os requisitos originais de construcao**

- **Corrigido**: os trabalhadores em Warcraft 3 (as quatro racas), Warcraft 1, Warcraft 2, StarCraft 1 e StarCraft 2 antes podiam construir qualquer estrutura assim que pudessem pagar, porque os edificios avancados nao declaravam ``requirements``. Cada edificio do elenco agora declara seu requisito canonico da arvore tecnologica original (por exemplo, o Castelo do Warcraft 3 precisa do Altar of Kings, o Castelo do Warcraft 2 precisa de Keep, Barracks, Lumber Mill, Blacksmith e Stable, o Starport do StarCraft 2 precisa de uma Factory, Spire/Infestor Pit Zerg precisam de Lair e Hive precisa de Infestation Pit).
- **Corrigido**: as casas municipais de nivel 2/3 do Warcraft 3 e Lair/Hive/Greater Spire do StarCraft 2 agora sao obtidos apenas por evolucao e nao sao mais construtiveis diretamente; Hatchery do StarCraft 2 ganhou ``can_upgrade_to lair`` para manter alcancavel a cadeia evolutiva Zerg.
- **Verificado**: ``soundrts/tests/test_classic_rts_mods.py`` fixa a tabela canonica de requisitos para os cinco mods e verifica se cada pre-requisito existe no mod correspondente.
- **Escopo**: ``mods/warcraft3/rules.txt``, ``mods/warcraft1/rules.txt``, ``mods/warcraft2/rules.txt``, ``mods/starcraft1/rules.txt``, ``mods/starcraft2/rules.txt``, ``soundrts/tests/test_classic_rts_mods.py``.

1.5.3.3
-------

**Adicionado: efeitos sonoros sintetizados para os cinco mods RTS clássicos, ligados a cada slot de estilo**

- **Adicionado**: efeitos ``.ogg`` originais recém-sintetizados em ``mods/starcraft1/ui/effects/``, ``mods/starcraft2/ui/effects/``, ``mods/warcraft1/ui/effects/``, ``mods/warcraft2/ui/effects/`` e ``mods/warcraft3/ui/effects/`` cobrindo armas e impactos de unidades, feitiços, trabalho de edifícios, coleta, entrega de recursos à base, seleção, movimento e ambiente.
- **Adicionado**: os sons de movimento agora distinguem o modo de locomoção (botas, cascos, rodas, esteiras, asas e passos pesados), de modo que infantaria, cavalaria, veículos e unidades aéreas não compartilham mais um único passo genérico.
- **Adicionado**: os sons de coleta de minerais e gás vespeno, extração de gás e entrega de recursos estão ligados nos dois mods de StarCraft, e os ruídos repetidos de coleta e ambiente tocam desde o primeiro golpe em vez de ficarem mudos por uma viagem inteira.
- **Corrigido**: cada arquivo de efeito nos cinco mods clássicos agora é referenciado pelo respectivo ``ui/style.txt``; os sons antes órfãos (54 arquivos) estão ligados a slots de ataque, impacto, coleta, armazenamento, construção ou movimento.
- **Escopo**: ``mods/starcraft1/ui/``, ``mods/starcraft2/ui/``, ``mods/warcraft1/ui/``, ``mods/warcraft2/ui/``, ``mods/warcraft3/ui/``, ``tools/gen_classic_rts_sfx.py``, ``soundrts/tests/test_classic_rts_mods.py``.

**Corrigido: os mapas de StarCraft sempre incluem gás vespeno e as plataformas de petróleo de Warcraft 2 produzem petróleo**

- **Corrigido**: os mapas multiplayer de StarCraft 1 e StarCraft 2 agora incluem gêiseres de gás vespeno ao lado dos campos de minerais, para que as linhas de unidades que dependem de gás estejam realmente disponíveis no jogo normal.
- **Corrigido**: os mapas multiplayer de Warcraft 2 incluem depósitos ``oil_patch``; uma ``oil_rig`` concluída agora produz petróleo de verdade. A plataforma carrega ``is_an_extractor 1``, ``is_gather 1`` e ``auto_production 1`` com ``production_type resource3``, de modo que a extração automática começa na conclusão e debita o depósito onde foi construída.
- **Escopo**: ``mods/starcraft1/multi/``, ``mods/starcraft2/multi/``, ``mods/warcraft2/multi/``, ``mods/warcraft2/rules.txt``, ``soundrts/tests/test_classic_rts_mods.py``.

**Corrigido: os heróis de Warcraft 3 podem subir de nível no jogo normal e reviver a um preço razoável**

- **Problema**: os nove heróis de Warcraft 3 (``paladin``, ``archmage``, ``mountain_king``, ``blade_master``, ``far_seer``, ``death_knight``, ``lich``, ``demon_hunter``, ``keeper_of_the_grove``) definiam ``xp_thresholds`` e atributos de herói, mas toda unidade comum tinha ``xp_reward 0``, então matar inimigos não concedia experiência e os heróis na prática nunca subiam de nível.
- **Problema**: cinco heróis cobravam ``revival_cost 100000 0``, um preço impossível de pagar, enquanto os outros quatro não cobravam nada.
- **Correção**: todas as 44 unidades de Warcraft 3 agora têm um ``xp_reward`` escalonado pelo custo (unidades básicas 25, avançadas 50–80, heróis 150), e os nove heróis compartilham ``revival_cost 150 50`` com ``revival_time 40``.
- **Correção**: ``increase_xp`` em ``soundrts/worldunit/world_status_update.py`` agora liquida em loop em vez de conceder apenas um nível, de modo que uma grande recompensa aplica em ordem as estatísticas e os bônus de atributo de cada nível cruzado (uma unidade com ``level_up_reset_xp`` ainda para após o primeiro nível, como antes).
- **Verificado**: um ``paladin`` nível 1 que ganha 600 XP chega ao nível 3 com os atributos crescidos; após morrer, revive em seu altar depois de 40 segundos, paga 150 de ouro e 50 de madeira e conserva o nível.
- **Escopo**: ``mods/warcraft3/rules.txt``, ``soundrts/worldunit/world_status_update.py``, ``soundrts/tests/test_level_skills.py``, ``soundrts/tests/test_changelog_1533.py``.

1.5.3.2
-------

**Adicionado: cinco mods clássicos de RTS — StarCraft 1, StarCraft 2, Warcraft 1, Warcraft 2 e Warcraft 3**

- **Adicionado**: cinco conversões totais independentes e baseadas em regras. Defina ``mods = starcraft1``, ``mods = starcraft2``, ``mods = warcraft1``, ``mods = warcraft2`` ou ``mods = warcraft3`` no ``SoundRTS.ini`` para jogá-las. Cada mod inclui 96 mapas multiplayer e conjuntos completos de interface/TTS em 13 idiomas.
- **Adicionado**: ``starcraft1`` (Brood War, título 776001) e ``starcraft2`` (Legacy of the Void, 776002) usam uma economia de minerais e gás vespeno com as mecânicas compartilhadas de StarCraft — escudos, campos de creep e psiônicos, anexos, decolagem de edifícios, edifícios em chamas e extração de gás — além de suas próprias unidades, habilidades e scripts de IA.
- **Adicionado**: ``warcraft1`` (Orcs & Humans, 776003) tem as facções Humana e Orquesca com uma economia de ouro e madeira e lançadores de feitiços simples. ``warcraft2`` (Beyond the Dark Portal, 776004) adiciona petróleo, unidades navais e lançadores mago/clérigo. ``warcraft3`` (Reign of Chaos, 776005) tem quatro facções (Humana, Orquesca, Morta-Viva, Elfo da Noite) com ouro e madeira, imposto de manutenção, heróis e lançadores de feitiços.
- **Adicionado**: os sons genéricos de combate e economia são reutilizados do jogo base quando apropriado; cada som específico de feitiço nos novos mods é uma síntese original guardada na pasta ``ui/effects/`` de cada mod.
- **Escopo**: ``mods/starcraft1/``, ``mods/starcraft2/``, ``mods/warcraft1/``, ``mods/warcraft2/``, ``mods/warcraft3/``, ``soundrts/tests/test_classic_rts_mods.py``.

**Adicionado: mecânicas genéricas do motor — atributos de herói, manutenção, extratores, efeitos de habilidade e estados de combate**

- **Adicionado**: atributos primários de herói definidos por regras: linhas ``attribute`` (valor base e ganho por nível), linhas ``attr_bonus`` que convertem cada ponto de atributo em estatísticas derivadas, limites de nível ``xp_thresholds`` e heróis ``is_revivable`` cujo cadáver só revive após pagar ``revival_cost``. Nenhum nome de atributo é fixo no código.
- **Adicionado**: imposto de manutenção com ``upkeep_tiers`` / ``upkeep_resources``: quando a população usada de um jogador passa de um limite percentual, o mesmo percentual é descontado apenas da renda coletada nos slots de recurso listados.
- **Adicionado**: edifícios extratores com ``is_an_extractor``, ``deposit_volume`` e ``depleted_production_qty`` (um extrator absorve as reservas do seu depósito, se esgota com a produção e continua no ritmo esgotado), além do ritmo de coleta: ``gather_slots`` (trabalhadores extraindo ao mesmo tempo), ``gather_max_workers`` (trabalhadores que a IA atribui no total) e ``gather_trip_interval_ms`` — as minas de ouro de Warcraft 3 usam 1 / 5 / 1000 para que uma mina nunca exceda uma viagem por segundo.
- **Adicionado**: ``hp_regen_out_of_combat_delay`` / ``mana_regen_out_of_combat_delay`` para que a regeneração espere até a unidade estar fora de combate por um tempo.
- **Adicionado**: estados de buff definidos por regras — ``stop_actions``, ``invulnerable``, ``rooted``, ``block_ranged``, ``block_regen``, ``invisible``, ``attack_slow_percent``, ``speed_slow_percent``, ``spell_vuln_percent``, ``damage_taken_percent``, ``miss_chance_percent`` e ``explode_harm`` / ``explode_radius`` ao expirar — e novos efeitos de habilidade liquidados pelas rotas heal / emp / purge / cleanse / blink / pull / chain / burn_mana / consume / steal / dark_ritual / debuffs_area.
- **Adicionado**: novas mecânicas de combate — ``lifesteal_percent`` / ``lifesteal_flat``, ``bash_chance_percent`` corpo a corpo (com ``bash_damage_bonus``, ``bash_stun_ms`` e ``bash_stun_buff``), ``cleave_percent`` / ``cleave_radius``, detecção ``true_sight``, auras por ``aura_buff`` / ``aura_buffs`` / ``aura_enemy`` / ``aura_include_self``, edifícios em chamas, metamorfose, fusão de unidades por ``can_merge_into`` / ``MergeIntoOrder`` (por exemplo, dois Altos Templários em um Archon) e unidades empacotáveis que desdobram/dobram com ``unpack_time`` / ``pack_time``.
- **Adicionado**: cada novo parâmetro agora aparece na interface de atributos, com rótulos falados nos 13 idiomas da interface.
- **Escopo**: ``soundrts/world_hero_attributes.py``, ``soundrts/world_upkeep.py``, ``soundrts/definitions.py``, ``soundrts/worldbuff.py``, ``soundrts/worldskill.py``, ``soundrts/world_extractor.py``, ``soundrts/worldresource.py``, ``soundrts/msgparts.py``, ``soundrts/tests/test_classic_rts_engine.py``, ``soundrts/tests/test_classic_skill_settlement.py``, ``soundrts/tests/test_new_mechanic_attributes_ui.py``.

**Alteração: trabalho de desempenho em percepção, decisões de IA e atualização por tick das unidades**

- **Alteração**: foram removidas as buscas por reflexão mais quentes (``getattr`` / ``hasattr``) da seleção de alvos, de ``decide`` / ``can_attack``, do sistema de percepção (``known_enemies``, ``_update_perception``, ``_update_memory``), do cálculo de velocidade real e das consultas de regras, substituindo-as por leituras diretas de atributos com fallback ``try`` / ``except AttributeError`` para objetos duck-typed. No bench interno ``cw1`` (15 IAs beginner, 5 minutos de jogo) o tick médio caiu de cerca de 235 ms para cerca de 92 ms, e as chamadas a ``getattr`` na mesma janela caíram de cerca de 61 milhões para cerca de 40 milhões.
- **Escopo**: ``soundrts/combat/targeting.py``, ``soundrts/combat/damage_calculation.py``, ``soundrts/definitions.py``, ``soundrts/worldplayerbase/perception.py``, ``soundrts/worldplayerbase/resources.py``, ``soundrts/worldunit/world_ai_decision.py``, ``soundrts/worldunit/worldcreature.py``, ``soundrts/worldunit/worldworker.py``, ``soundrts/world/world_game.py``.

**Corrigido: a tela de atributos lembra o foco esquerda/direita ao voltar de um detalhe**

- **Problema**: na tela de atributos, ao entrar num subitem (treinar / pesquisar / usar / melhorar) com Enter e apertar Esc, o foco voltava para o primeiro subitem em vez de ficar no que você abriu, porque a atualização por terreno reconstruía a lista e zerava o índice de foco horizontal (esquerda/direita). O detalhe aninhado também perdia o nível externo.
- **Solução**: ao entrar num detalhe, o foco atual passa a ser guardado (``push_saved_attributes_state``) numa pilha identificada pelo próprio subitem, e o Esc o restaura por identidade, então o foco continua no mesmo item mesmo que a lista reconstruída o reordene. Detalhes aninhados retrocedem um nível de cada vez.
- **Escopo**: ``soundrts/attributes/utils.py``, ``soundrts/attributes/key_bindings.py``, ``soundrts/attributes/display_interface.py``, ``soundrts/tests/test_attributes_focus_restore.py``.

**Corrigido: os sons de coleta e loops ambientes não ficam mais mudos por uma viagem inteira**

- **Problema**: os ruídos repetidos de coleta (``RepeatNoise``) esperavam um atraso aleatório de até um intervalo (~1,5 s) antes do primeiro golpe, enquanto as fases de coleta nos mods WC/SC podem durar apenas 2 s — uma viagem inteira de mineração/corte frequentemente não tocava som nenhum. Sons ainda não decodificados (ou sem canal livre) também queimavam um intervalo inteiro em silêncio, e os loops de coleta/construção/reparo nem sequer eram pré-carregados.
- **Solução**: o primeiro golpe de um ruído repetido agora toca imediatamente; se o som ainda não foi decodificado ou não há canal livre, tenta de novo após 0,15 s em vez de esperar um intervalo inteiro. O pré-carregador de efeitos adiados também carrega ``noise``, ``noise_when_building``, ``noise_when_repairing`` e cada loop de coleta ``noise_when_exploiting_<type>`` do tipo de unidade.
- **Escopo**: ``soundrts/animation.py``, ``soundrts/clientgameentity/sfx_deferred.py``.

**Corrigido: The Legend of Raynor capítulo 28 — Beco do Assassino transitável e Encruzilhada do Enviado amigável**

- **Problema**: os nove alvos ``demo_marker_footman`` do Beco do Assassino surgiam em quadrados de montanha/terras altas (``ad30``) e se afogavam no primeiro tick, e entregar a espada curta ao terceiro mensageiro na Encruzilhada do Enviado provocava a retaliação do acampamento neutro de lá.
- **Problema**: no solo, a etapa de desintensificação cooperativa também reduzia os alvos-puzzle ``ad30 3 demo_marker_footman`` de 3 para 2 soldados, então o objetivo ``killed_target 3`` nunca podia ser cumprido como foi projetado.
- **Solução**: os quadrados de montanha e terras altas foram movidos de ``ad30`` para ``31,30`` para que o Beco do Assassino seja transitável, e o acampamento neutro em ``o15`` agora se chama ``envoy_camp`` com aliança 1, então a Encruzilhada do Enviado não ataca mais. Os textos dos objetivos em chinês e inglês foram esclarecidos para combinar.
- **Solução**: o capítulo 28 agora carrega o marcador ``; solo: do not deintensify``, então o adaptador solo não divide mais suas contagens ``computer_only`` por 1,5: ``ad30 3 demo_marker_footman`` permanece com 3 soldados no solo em vez de virar silenciosamente 2. O marcador ``; solo: keep pinned start`` também mantém ``random_starts 0`` para que o início fixado e seus gatilhos próprios continuem alcançáveis no solo.
- **Solução**: pressionar Tab para inspecionar esses PNJs agora também anuncia seu número: quando existem várias unidades do mesmo tipo, o título falado informa o número correspondente ao ``map_select_index`` (no mesmo quadrado) ou ``map_select_global_index`` (caso contrário) do gatilho, a partir de 1 — a mesma numeração usada pelos seletores ``killed_target`` / ``npc_has_item``. Um tipo que apareceu apenas uma vez continua sem número.
- **Escopo**: ``res/single/The Legend of Raynor/28.txt``, ``res/single/The Legend of Raynor/ui/tts.txt``, ``res/single/The Legend of Raynor/ui-zh/tts.txt``, ``soundrts/campaign_map_mode.py``, ``soundrts/clientgameentity/properties.py``, ``soundrts/tests/test_give_item_to_npc.py``.

**Corrigido: definições ``is_a`` cíclicas ou autorreferentes não travam mais o carregador**

- **Solução**: a busca de herança das regras (``_val`` em ``soundrts/definitions.py``) agora registra as definições visitadas, então uma cadeia ``is_a`` autorreferente (por exemplo ``def footman`` / ``is_a footman`` num arquivo de estilo de mod) termina em vez de recursar até ``RecursionError``.
- **Escopo**: ``soundrts/definitions.py``.


**Corrigido: os depósitos dos mapas RTS clássicos agora têm recursos suficientes**

- **Problema**: os mapas multijogador de Warcraft III, StarCraft I e AoE2 herdaram a escala original de 75 unidades, enquanto os seus trabalhadores transportam 5-15 por viagem (os aldeões de AoE2 transportam 10), pelo que uma mina de ouro ou uma floresta inicial se esgotava após apenas algumas viagens.
- **Correção**: as quantidades de minas de ouro, florestas e campos de minerais nos mapas multijogador de Warcraft III, StarCraft I e AoE2 são multiplicadas por 10 (261 mapas no total). No AoE2 foram escaladas apenas as linhas herdadas literalmente dos mapas originais; os seus mapas de campanha e os depósitos de pedra e bagas já estavam na escala correta e permanecem inalterados.
- **Documentação**: ``mod/modding.rst`` (nas cinco línguas) inclui agora uma referência às mecânicas RTS clássicas que abrange atributos de herói e ressurreição, imposto de manutenção, atordoamento/golpe em área/drenagem, percentagens de buff, marcas de estado, auras, fusões, transportes, ritmo de recolha, anexos de edifícios e parâmetros relacionados.
- **Âmbito**: ``mods/warcraft3/multi/``, ``mods/starcraft1/multi/``, ``mods/aoe2/multi/``, ``doc_src/src/pt-BR/mod/modding.rst``.

1.5.3.1
-------

**Corrigido: unidades e edifícios de AoE2 agora têm efeitos sonoros de combate**

- **Problema**: muitas unidades e edifícios de AoE2 não tinham sons de disparo e impacto. O caso mais evidente era o castelo, que atirava e acertava sem som; várias unidades DLC, fortificações e elefantes de guerra tinham o mesmo problema. Entradas vazias de ``mdg_hit`` / ``rdg_hit`` atuavam como valores terminais e bloqueavam a herança de sons válidos.
- **Solução**: efeitos genéricos foram adicionados às raízes compartilhadas, além de sons explícitos para castelos, torres, torres de canhão, unidades de castelo, unidades DLC e elefantes. Foram adicionados vinte efeitos curtos e os sons de queda. Todas as 381 unidades e edifícios armados de AoE2 agora resolvem sons de disparo, impacto e morte.
- **Escopo**: ``mods/aoe2/ui/style.txt``, ``mods/aoe2/ui/sounds/``, ``soundrts/tests/test_aoe2_combat_sfx.py``.

**Corrigido: nomes de login numéricos não são mais substituídos por texto TTS**

- **Problema**: um nome de login igual ao nome de um arquivo de som ou a uma entrada numérica de ``tts.txt`` (por exemplo ``4228``) era substituído no servidor pelo texto correspondente.
- **Solução**: nomes de login não passam mais pela resolução numérica de som/TTS; o texto digitado é preservado.
- **Escopo**: tratamento do nome de login e testes de regressão relacionados.

**Corrigido: objetivos de Barbarossa não são mais concluídos no início**

- **Problema**: o capítulo 1 usava ``(has npc_barbarossa)`` para proteger a coroa; o herói começa no exército do jogador, então o objetivo era concluído imediatamente. O capítulo 6 tinha o mesmo problema com ``(has npc_emperor_body)``.
- **Solução**: ambas as condições inválidas de início foram removidas; os objetivos agora avançam pelos gatilhos corretos de vitória e derrota, com testes de regressão.
- **Escopo**: ``mods/aoe2/single/Barbarossa/1.txt``, ``mods/aoe2/single/Barbarossa/6.txt``, ``soundrts/tests/test_barbarossa_campaign.py``.

**Alteração: inclui também dados, campanhas, traduções e correções do motor de AoE2**

- **Alteração**: esta compilação inclui o trabalho acumulado de civilizações, tecnologias, campanhas, localização e nomes de mapas de AoE2, além das correções de motor, interface e testes já presentes na árvore de código.
- **Validação**: a suíte completa de testes passa; apenas os testes de localização em inglês esperados são ignorados.

1.5.3.0
-------

**Corrigido: os IDs de texto TTS não colidem mais com os sons numéricos 6000-6010**

- **Problema**: ``res/ui/actor/6000.ogg`` a ``6010.ogg`` são gravações dos números 0 a 10, mas os textos de resultado ranqueado também usavam os IDs 6000-6002. A colisão fazia o cache de som ignorar esses OGGs e imprimir ``didn't load 6000.ogg (text exists)`` embora os arquivos existissem.
- **Solução**: os três textos de resultado passaram para os IDs livres 6025-6027 no ``tts.txt`` de todos os idiomas, e ``WIN_NOT_COUNTED`` / ``RANKED_LOSS_RECORDED`` / ``RANKED_DRAW_RECORDED`` foram atualizados. A regra de carregamento de som não foi alterada.
- **Escopo**: ``soundrts/msgparts.py``, ``res/ui*/tts.txt``, ``soundrts/tests/test_tts_sound_id_conflict.py``.

**Corrigido: o eco de teclas do leitor de tela não interrompe mais o jogo quando o TTS é o locutor**

- **Problema**: com um leitor de tela ativo e o locutor interno definido como TTS, cada letra/número pressionado como atalho do jogo (movimento, atalhos, menus) era lido pelo leitor e interrompia a partida.
- **Solução**: ao pressionar uma letra ou número (A-Z, 0-9, teclado numérico) na janela do jogo, a fala atual do leitor é silenciada por um instante. Combinações Ctrl/Alt e caixas de texto não são afetadas, então comandos do leitor e a digitação em chat/nomes continuam funcionando. Quando o leitor de tela é o locutor, sua fala nunca é cancelada.
- **Escopo**: ``soundrts/lib/tts.py``, ``soundrts/lib/voice.py``, ``soundrts/clientgame/game_input_handler.py``, ``soundrts/clientmenu.py``, ``soundrts/clientmain.py``, ``soundrts/tests/test_sr_owns_primary.py``.

**Alterado: a saída de depuração está disponível novamente**

- **Alteração**: os registros de depuração suprimidos na versão anterior voltaram: as mensagens ``didn't load NNNN.ogg (text exists)`` do cache de som, o nível de depuração no console (não apenas avisos) e os rastreamentos ``DEBUG: ...`` dos detalhes da unidade. Eles voltam a ajudar a diagnosticar problemas de som, TTS e atributos.
- **Escopo**: ``soundrts/lib/sound_cache.py``, ``soundrts/clientmain.py``, ``soundrts/attributes/unit_detail.py``.

1.5.2.9
-------

**Adicionado: jogadores online, chat privado, amigos e um resultado oficial de ranking**

- **Adicionado**: o lobby agora tem uma **lista de jogadores online** (uma entrada «jogadores»): quem está conectado, seu estado (no lobby, em uma sala, jogando, inativo, invisível), sua relação com você (amigo / bloqueado) e uma tela de **detalhes do jogador** com o perfil e o histórico.
- **Adicionado**: **chat privado** (``whisper``) com qualquer jogador online, e o servidor mantém uma lista de **amigos** e outra de jogadores **bloqueados** (``friend`` / ``block``). Adicionar um amigo é imediato -- sem pedido para aceitar -- porque num servidor sem contas um pedido mútuo não prova nada; o outro jogador continua com a palavra final pela lista de bloqueados. Um jogador bloqueado não pode sussurrar para você.
- **Adicionado**: um modo **invisível** (``invisible``) -- você não aparece nas listas dos outros.
- **Adicionado**: o servidor agora decide o **resultado oficial de uma partida multijogador**. Ele não simula nada: cada cliente envia o seu ``match_result`` (vitória / derrota / empate) ao fim da partida, o servidor compara os relatos e, quando concordam, registra uma vitória para o vencedor e uma derrota para o perdedor no histórico dos jogadores, e então envia a ambos o resultado oficial. Quando os relatos **não concordam** (dois jogadores se dizem vencedores), ninguém recebe vitória. O resultado também aparece como título de patente no ranking.
- **Escopo**: ``soundrts/serverroom.py``, ``soundrts/servermain.py``, ``soundrts/serverclient.py``, ``soundrts/clientservermenu.py``, ``soundrts/player_records.py``, ``soundrts/player_social.py``, ``soundrts/player_text.py``, ``soundrts/tests/test_online_players.py``, ``soundrts/tests/test_official_match_result.py``.

**Adicionado: o painel de chat (F7)**

- **Adicionado**: **F7** abre um painel de chat sobre a partida: uma caixa de entrada e a lista de mensagens com que compartilha a tela (Tab alterna entre as duas, Esc fecha). Mensagens públicas e privadas são marcadas, e é possível voltar às mensagens anteriores.
- **Corrigido**: na partida, a lista de mensagens do F7 podia ficar **vazia** mesmo com o chat sendo falado, porque o chat dos outros jogadores chega como mensagem importante e só os avisos comuns eram guardados na lista. Agora os dois caminhos são guardados (os avisos da aliança continuam fora dela), e Tab continua percorrendo a lista.
- **Corrigido**: Tab podia parar de funcionar no painel de chat da partida depois do canal da aliança (uma constante de tecla indefinida na janela nativa). Tab percorre a lista de mensagens e Ctrl+Tab troca de canal.
- **Adicionado**: um **canal da aliança** na partida. **Ctrl+Tab** alterna o painel entre o chat público e o da aliança, e **Shift+F7** o abre direto no canal da aliança: uma mensagem enviada ali só chega aos jogadores da sua aliança, nunca aos outros. Sem nenhum aliado humano, o canal volta ao chat público (e avisa). As linhas da aliança são faladas com a marca «(aliança)» e guardadas à parte, para a janela poder mostrá-las novamente.
- **Escopo**: ``soundrts/msgparts.py`` (``CHAT_*``), ``soundrts/serverroom.py``, ``soundrts/serverclient.py``, ``soundrts/worldplayerbase/commands.py``, ``soundrts/clientgame/game_audio.py``, ``soundrts/clientmenu.py``, ``soundrts/native_input.py``, ``soundrts/tests/test_chat_panel.py``, ``soundrts/tests/test_team_chat_channel.py``, ``soundrts/tests/test_say_team_allowed_states.py``.

**Corrigido: os menus se abriam um sobre o outro no lobby**

- **Problema**: sair do menu de amigos caía na lista de jogadores online em vez do lobby («um lugar vazio onde nenhuma tecla faz nada»), e o menu de jogadores abria outro menu de jogadores de dentro do próprio laço, então o Esc nunca voltava ao lobby.
- **Solução**: o menu de amigos volta ao lobby e o menu de jogadores se atualiza no lugar.
- **Problema**: linhas lidas entre menus eram descartadas: depois de uma partida, a linha de convites atualizada se perdia (um convite para uma sala que já não existia) e a resposta de jogadores também (o menu de jogadores abria vazio).
- **Solução**: as linhas lidas enquanto se espera o resultado oficial são mantidas em vez de descartadas.
- **Escopo**: ``soundrts/clientservermenu.py``, ``soundrts/tests/test_friends_menu.py``, ``soundrts/tests/test_server_menu_line_polling.py``.

**Corrigido: salas multijogador terminadas ficavam na lista de partidas do servidor**

- **Solução**: uma partida encerrada sai de ``games`` / ``list_games`` do servidor.
- **Escopo**: ``soundrts/serverroom.py``, ``soundrts/tests/test_server_game_cleanup.py``.

**Corrigido: o painel de chat (F7)**

- **Problema**: em uma partida, abrir o painel de chat pausava o jogo: o painel pygame executava seu próprio laço e bloqueava o laço do jogo, então nada avançava até fechá-lo.
- **Solução**: em uma partida o painel pygame agora avança em passos: o laço do jogo entrega as teclas digitadas enquanto o jogo continua rodando (cronômetros, unidades, atualizações do servidor). Nos menus e no saguão o painel mantém o comportamento bloqueante anterior.
- **Problema**: no saguão, uma mensagem enviada pelo painel pygame só era falada depois de fechá-lo (o eco do servidor era lido pelo laço do menu, que o painel bloqueava).
- **Solução**: o painel lê as linhas de chat enquanto está aberto, então o eco e as mensagens dos outros jogadores são falados imediatamente.
- **Mudança**: enviar uma mensagem não anuncia mais "enviado": o eco da mensagem já basta.
- **Escopo**: ``soundrts/clientmenu.py``, ``soundrts/clientgame/game_input_handler.py``, ``soundrts/clientgame/game_audio.py``, ``soundrts/clientgame/game_interface_base.py``, ``soundrts/tests/test_chat_panel.py``.

1.5.2.8
-------

**Adicionado: a opção de locutor (leitor de tela, TTS ou automático)**

- **Adicionado**: as configurações da biblioteca de voz agora têm uma opção de **locutor**: escolher **leitor de tela**, **TTS** ou **automático** (o que estiver disponível). É salva em ``SoundRTS.ini`` como ``speaker``.
- **Escopo**: ``soundrts/clientmain.py``, ``soundrts/msgparts.py`` (``VOICE_SPEAKER*``).

**Corrigido: o TTS não lia o histórico (F5) e pulava o objetivo inicial**

- **Problema**: no modo TTS, o F5 não repetia a mensagem anterior.
- **Causa 1**: quando nada havia sido dito ainda (partida nova, ``current`` no fim da lista), ``previous()`` voltava a partir da primeira entrada em vez de começar pela última.
- **Causa 2**: os pedaços da linha interrompida que ainda estavam na fila eram confundidos com o fim da linha repetida, então a reprodução a ultrapassava e o F5 nunca conseguia voltar.
- **Solução**: ``previous()`` agora começa pela última mensagem quando nada foi dito ainda, e a fila é esvaziada ao repetir uma linha.
- **Problema**: clicar em Iniciar pulava o objetivo inicial e entrava direto na partida, e as mensagens na fila depois de repetir com F5 não eram lidas sozinhas.
- **Causa 3**: a parada do TTS era executada um instante atrasada na thread de voz e apagava o estado «ainda falando» de uma linha **mais recente**, então o objetivo era dado como concluído na hora.
- **Causa 4**: a tecla Enter que confirmava o item de menu ficava na fila de eventos e o objetivo rolável a lia como «pular».
- **Solução**: a parada agora carrega um contador de geração e só apaga o estado da linha que parou; os eventos Enter/Esc restantes são descartados ao iniciar o objetivo; e as mensagens na fila retomam normalmente depois de uma repetição.
- **Escopo**: ``soundrts/lib/voice.py``, ``soundrts/lib/voicechannel.py``, ``soundrts/lib/game_tts.py``.

1.5.2.7
-------

**Corrigido: sobrava um jogador "fantasma" no servidor depois de uma queda de rede**

- **Problema**: enquanto se espera por jogadores no saguão de um servidor alheio, se a rede cai (o cabo é puxado, o Wi-Fi some), o cliente leva um tempo para avisar que a "conexão foi interrompida". Quando a rede volta e se entra de novo no mesmo servidor, descobre-se que **o jogador original continua lá, sem ter sido expulso** -- então o seu nome fica ocupado e, ao reconectar, você é renomeado para "jogador2".
- **Causa 1 (o cliente nunca fechava o socket)**: ``connect_and_play()`` só fechava a conexão no caminho feliz, então uma conexão terminada com "conexão interrompida" ficava aberta até o coletor de lixo passar. Um socket aberto mantém o servidor listando aquele jogador como conectado.
- **Causa 2 (o servidor não tinha como perceber)**: um cliente que espera no saguão não envia nenhum dado de jogo. Se a rede dele morre, a conexão TCP nem sempre fecha -- não chega FIN nem RST, e a conexão fica *meio-aberta*. O servidor não vê nada e mantém o jogador nas suas listas para sempre.
- **Causa 3 (a limpeza nunca rodava)**: o servidor só limpava as listas quando acontecia alguma coisa. Um servidor com o saguão cheio de jogadores ociosos vê pouquíssima atividade, então a limpeza nem chegava a rodar.
- **Solução**: foi adicionado um **heartbeat**. O cliente envia um ``ping`` a cada 20 segundos e o servidor responde com um ``pong``.
    - **Lado do servidor**: o servidor registra quando ouviu cada cliente pela última vez. Um cliente em silêncio há mais de 60 segundos é desconectado -- os pacotes dele não chegam mais ao servidor. O servidor agora também faz a varredura **com um temporizador**, em vez de esperar que aconteça alguma coisa.
    - **Lado do cliente**: escrever num socket morto *tem sucesso* (os dados vão para o buffer de envio do sistema e se perdem no caminho), então o cliente não consegue saber que o servidor se foi escrevendo; só consegue saber **esperando uma resposta**. Quando o servidor para de responder ao heartbeat, o cliente avisa que a "conexão foi interrompida" em vez de deixar o jogador num menu congelado.
    - **O heartbeat também afasta os gateways NAT**: os pacotes de sondagem deles também são tráfego, então a conexão ociosa não é descartada tão facilmente -- e essa conexão ociosa descartada é a causa mais comum da conexão meio-aberta descrita acima.
- **Quem está esperando nunca é expulso**: isto **não** é um timeout do tipo "15 minutos ocioso e você é expulso".
    - O cliente **continua** mandando heartbeats, então esperar uma hora no saguão não é problema nenhum.
    - Só é julgado um cliente que **realmente enviou um heartbeat**. Uma versão antiga (1.5.2.6) ou um cliente de terceiros nunca envia ``ping``, e para eles o silêncio é o estado normal -- então **nunca são julgados nem expulsados**. Continua totalmente compatível com os outros jogadores do saguão.
    - O limite é generoso (vários intervalos de heartbeat), então um cliente que está apenas ocupado por um instante (um mapa enorme, um disco lento, uma engasgada) nunca é derrubado.
- **Novidade**: ``ping`` é aceito em **todos** os estados -- o saguão, a preparação da partida, a espera do início, jogando, assistindo, e até antes de entrar. Assim um cliente travado na tela de login também consegue provar que está vivo.
- **Escopo**: ``soundrts/liveness.py`` (novo), ``soundrts/serverclient.py``, ``soundrts/serverroom.py``, ``soundrts/servermain.py``, ``soundrts/clientserver.py``, ``soundrts/clientservermenu.py``, ``soundrts/worldclient.py``, ``soundrts/tests/test_lobby_ghost_disconnect.py`` (novo), ``soundrts/tests/test_client_ghost_disconnect.py`` (novo).

**Verificação**

- ``soundrts/tests/test_lobby_ghost_disconnect.py`` -- testes novos: o heartbeat mantém um cliente vivo; um cliente antigo que nunca faz ping nunca é expulso; o servidor desconecta um cliente que não responde sobre sockets reais; o nome volta a ficar livre depois que o fantasma é removido (a reconexão não é renomeada para ``tester2``); e, com um **proxy que pode ser congelado e que corta a rede de verdade** (a conexão continua ESTABLISHED, sem FIN e sem RST -- exatamente do que um fantasma é feito), o servidor esquece o cliente e o nome é liberado.
- ``soundrts/tests/test_client_ghost_disconnect.py`` -- testes novos: o socket é fechado na saída normal, na saída abortada e na saída por erro inesperado; quando o heartbeat é Due; que o cliente relata a conexão quebrada quando o servidor para de responder; e que um servidor que **nunca** responde ao heartbeat nunca é dado como morto (servidores antigos continuam funcionando).

1.5.2.6
-------

**Corrigido: construir um edifício custava o dobro, e a segunda cobrança usava o preço sem desconto**

- **Problema**: com 10 de ouro na Idade Feudal, ordenar um prefeitura anunciava "10 de ouro" e deixava o jogador com **-2 de ouro**. O custo nas regras da prefeitura é ``cost 12 16``, e a Idade Feudal dá um desconto de 2 de ouro (``phase bonus ... cost -2 0 ...``), então o preço que era *mostrado* (10) não era o preço que era *cobrado* (12).
- **Causa 1 (os recursos eram cobrados duas vezes)**: a ordem de construção reservava o custo **com desconto** (10) logo de início, e devolvia-o quando o trabalhador chegava ao terreno. A ``BuildingSite`` então cobrava de novo o **custo cru das regras** (12). O edifício era faturado duas vezes, e a segunda fatura vinha ao preço sem desconto -- por isso o jogador acabava com 12 gastos de 10.
- **Causa 2 (a devolução usava o preço atual, não o que tinha sido pago)**: a devolução da reserva recalculava o custo da ordem em vez de lembrar o que realmente tinha sido cobrado. Se o custo mudasse entre a reserva e a devolução (uma subida de idade, uma tecnologia, um bônus de civilização), a diferença criava ou destruía recursos em silêncio.
- **Correção**: a ordem de construção agora passa ao terreno de construção a quantidade que realmente cobrou (``paid_cost``), e o terreno cobra exatamente essa quantidade -- o preço mostrado ao jogador. A reserva guarda essa quantidade como instantâneo (``reserved_cost``), e a devolução devolve precisamente esse instantâneo.
- **Correção**: cancelar um edifício em construção (``cancel_building``) também devolve agora exatamente a quantidade cobrada, em vez do custo cru das regras.
- **Escopo**: ``soundrts/worldunit/worldcreature.py``, ``soundrts/worldorders/production.py``, ``soundrts/worldorders/base.py``, ``soundrts/worldorders/immediate.py``, ``soundrts/worldplayerbase/resources.py``, ``soundrts/tests/test_build_cost_not_double_charged.py``.

**Verificação**

- ``soundrts/tests/test_build_cost_not_double_charged.py`` -- novos testes: reservar e depois libertar um projeto devolve exatamente o que foi retirado, uma mudança de custo entre a reserva e a devolução não vaza recursos, e um cenário feudal completo -- 10 de ouro a entrar, prefeitura encomendada, 0 de ouro no fim -- nunca leva o jogador a ouro negativo.
- O mesmo cenário reproduzido com o comportamento antigo reproduz exatamente os **-2 de ouro** relatados; com a correção o jogador termina com **0 de ouro**.

1.5.2.5
-------

**Adicionado: tempo de vida para carcaças de caça e itens no chão**

- **Adicionado**: o cadáver coletável que fica no chão quando um animal (cervo / ovelha / javali) morre agora **desaparece depois de um tempo**. A nova palavra-chave é ``deposit_decay`` (escrita numa ``class deposit``, em **segundos**; ``0`` significa "nunca desaparece"). No mod de AoE2, tanto ``food_carcass`` quanto ``food_livestock`` têm ``deposit_decay 120`` (dois minutos); depósitos normais do mapa (minas de ouro, florestas) não são afetados.
- **Adicionado**: itens largados no chão agora **desaparecem depois de um tempo** também. A nova palavra-chave é ``item_decay`` (escrita numa ``class item``, em **segundos**; ``0`` significa "nunca desaparece"). A contagem regressiva só corre **enquanto o item está no chão** — recolhê-lo pára-a, e largá-lo de novo reinicia-a.
- **Corrigido**: os itens no chão **nunca eram atualizados** — a classe ``Item`` não tinha métodos ``update`` / ``slow_update``, por isso ``world.register_entity`` não os adicionava a ``active_objects`` e o ciclo do mundo nunca os chamava. Essa era a causa real de "as coisas no chão nunca desaparecerem". Agora ambos os métodos existem, por isso os itens são registados como objetos ativos e a contagem decorre mesmo.
- **Nota**: a ``relic`` do mod de AoE2 **não** tem ``item_decay`` de propósito — as campanhas tratam relíquias como objetivos obrigatórios (p. ex. o capítulo 12 de *The Legend of Raynor* espera que o jogador entregue uma ``gold_coin`` ao comerciante, e o capítulo 22 espera que ainda haja uma ``gold_coin`` no chão); se um item desses expira, a campanha não pode ser concluída. ``treasure_chest`` / ``gold_pile`` / ``gold_coin`` em ``res/rules.txt`` também ficam em ``0``. Escreva ``item_decay <segundos>`` no seu próprio mod se quiser uma duração limitada.
- **Âmbito**: ``soundrts/worldresource.py``, ``soundrts/worlditem.py``, ``soundrts/worldunit/world_order.py``, ``soundrts/worldunit/world_status_update.py``, ``soundrts/definitions.py``, ``mods/aoe2/rules.txt``, ``res/rules.txt``, ``soundrts/tests/test_ground_item_decay.py``.

**Corrigido: uma ovelha reivindicada era anunciada como soldado perdido, e uma ovelha morta como inimigo neutralizado**

- **Problema**: uma ovelha que o jogador havia reivindicado (assumido o controle) era uma **unidade militar** tanto para as estatísticas quanto para a voz. Quando uma cavalaria de exploração inimiga a matava, o jogo anunciava "ovelha neutralizada em 2 , 1" e "ovelha perdida em 2 , 1", e as estatísticas finais mostravam "4 unidades produzidas, 1 perdida, 0 neutralizadas" -- uma perda fantasma que ainda derrubava a pontuação de sobrevivência. Matar uma ovelha, por outro lado, contava como "neutralizar um inimigo", inflando a pontuação de combate.
- **Causa**: a ovelha gerada pelo jogador neutro de fauna carrega uma marca ``_stats_counted_produced`` obsoleta daquele momento, e a transferência de propriedade não a limpava. O gado também passava pelos mesmos contadores ``lost`` / ``killed`` dos soldados.
- **Melhoria (estatísticas)**: o gado (animais que podem ser arreados / reivindicados) agora fica totalmente fora dos contadores de unidades -- nunca é contado como produzido, perdido ou neutralizado, seja qual for a forma como morre. A transferência de propriedade de uma unidade limpa a marca de produção obsoleta. As estatísticas finais passam a mostrar "4 unidades produzidas, 0 perdidas, 0 neutralizadas" no mesmo cenário.
- **Melhoria (anúncios)**: a morte de um animal tem seu próprio anúncio: o jogo diz "1 ovelha abatida em 2 , 1" em vez da formulação militar "neutralizada" / "perdida". A quantidade é falada como de costume (várias mortas de uma vez viram "2 ovelhas abatidas" / "20 ovelhas abatidas"), igual a "N inimigos neutralizados" -- as ovelhas / veados / javalis do AoE2 carregam ``no_number 1`` nas regras (sem índice quando há apenas um do mesmo tipo), o que vale para os anúncios habituais do rebanho mas não para o anúncio de morte. **Uma unidade sua (sua ou de um aliado) matando uma ovelha sua deixa de ser anunciada** -- não é preciso informar o que você fez com as próprias mãos; matar uma ovelha neutra (ainda não reivindicada) continua sendo anunciado, porque isso é caçar. As unidades militares mantêm os anúncios anteriores.
- **Escopo**: ``soundrts/worldplayerbase/base.py``, ``soundrts/worldunit/world_attributes.py``, ``soundrts/worldunit/worldbase.py``, ``soundrts/worldunit/worldcreature.py``, ``soundrts/clientgameentity/events.py``, ``soundrts/clientgame/game_interface_base.py``, ``soundrts/clientgame/game_unit_control.py``, ``soundrts/msgparts.py``, ``res/ui*/tts.txt`` (13 idiomas), ``soundrts/tests/test_livestock_kill_stats.py``, ``soundrts/tests/test_livestock_death_announcement.py``.

**Verificação**

- ``soundrts/tests/test_ground_item_decay.py`` -- novos testes: as duas palavras-chave novas são interpretadas como segundos, uma carcaça de caça expira no prazo, um depósito ou item sem limite configurado nunca expira, um item começa a contar ao ser largado e para ao ser recolhido.
- ``soundrts/tests/test_livestock_kill_stats.py`` e ``soundrts/tests/test_livestock_death_announcement.py`` -- a morte do gado não conta como perda nem como inimigo neutralizado, o anúncio de morte de um animal traz a quantidade e o fogo amigo nas suas próprias ovelhas não fala.

**Adicionado: reaparecimento de inimigos (reviver monstros estilo RPG)**

- **Adicionado**: unidades e edifícios agora podem **voltar a aparecer depois de serem destruídos** — como as hordas infinitas de monstros de um RPG. A nova palavra-chave das regras é ``respawn_time <segundos>`` (escrita numa definição de ``class``; ``0`` significa "nunca reaparece"). Uma unidade destruída reaparece **no quadrado onde caiu**, passados esse número de segundos, como uma unidade **totalmente nova**: vida cheia, sem buffs remanescentes e sem conservar nível ou XP.
- **Adicionado**: a linha de mapa ``computer_only`` aceita a nova sintaxe ``respawn <tipo> <segundos>``, então o atraso do reaparecimento pode ser definido **por tipo de unidade**. Por exemplo ``computer_only 0 0 b3 20 footman 20 archer respawn footman 20 respawn archer 30`` significa que os footmen daquele slot voltam após 20 segundos e os arqueiros após 30; ``respawn <tipo> 0`` significa que esse tipo nunca volta. A definição do mapa tem precedência sobre o ``respawn_time`` das regras.
- **Adicionado**: um **exército que reaparece nunca perde** — aniquilá-lo não faz o jogo declarar aquele computador derrotado, porque as suas unidades estão prestes a voltar. A verificação também cobre a antiga ressurreição de heróis (``is_revivable`` + ``revival_time``): uma unidade **à espera de ressurreição também mantém o seu lado vivo**. Antes isso era um defeito: um computador cuja única unidade podia ser ressuscitada era declarado derrotado assim que ela morria, mesmo estando prestes a voltar.
- **Melhoria**: se o quadrado estiver cheio quando o temporizador expira (há um jogador ali), o reaparecimento é **adiado** para o próximo tick em vez de empilhar unidades.
- **Exemplo**: a guarnição de b3 do mapa "zombie planet" (``res/multi/z5.txt``) agora reaparece — footmen e arqueiros após 20 segundos, cavaleiros após 25, catapultas após 40, dragões após 45, magos e sacerdotes após 30. A fauna neutra do mesmo quadrado (cervo / ovelha / javali) não reaparece.
- **Escopo**: ``soundrts/world_respawn.py``, ``soundrts/worldunit/worldcreature.py``, ``soundrts/worldunit/world_attributes.py``, ``soundrts/worldplayerbase/base.py``, ``soundrts/worldplayerbase/triggers.py``, ``soundrts/world/world_map.py``, ``soundrts/world/world_core.py``, ``soundrts/world/world_objects.py``, ``soundrts/world/world_game.py``, ``soundrts/definitions.py``, ``res/multi/z5.txt``.

**Verificação**

- ``soundrts/tests/test_respawn.py`` e ``soundrts/tests/test_respawn_end_to_end.py`` -- novos testes: ``respawn_time`` é interpretado em segundos, a sintaxe ``respawn`` do mapa é extraída da lista de unidades e sobrescreve o valor das regras, uma unidade morta entra na fila de reaparecimento, ao vencer o temporizador aparece uma unidade nova com vida cheia no quadrado antigo, a fila sobrevive a um save / load e continua reaparecendo, nem um exército que reaparece nem um herói à espera de ressurreição fazem o inimigo perder, e um jogador normal sem unidades continua perdendo.

- ``soundrts/tests/test_respawn_group.py`` e ``soundrts/tests/test_z5_group_respawn.py`` -- os testes de reaparecimento de facção: ``respawn_group`` é retirado da lista de unidades, é mutuamente exclusivo com o ``respawn`` por tipo (com um aviso), a guarnição volta inteira depois de ser aniquilada, não conta como derrotada enquanto espera, e a guarnição que volta pode ser aniquilada de novo.
**Adicionado: reaparece r uma facção inteira (a guarnição volta como um todo)**

- **Adicionado**: além do reaparecimento por unidade, agora uma **facção inteira** pode voltar depois de ser derrotada — como um ponto de geração de chefe em um RPG. A linha de mapa ``computer_only`` aceita a nova sintaxe ``respawn_group <segundos>``: ``computer_only 0 0 b3 20 footman 20 archer respawn_group 60`` significa que o relógio começa no instante em que **todas as unidades** daquela facção são destruídas, e 60 segundos depois a sua **guarnição original** volta ao seu lugar: os mesmos tipos de unidade, as mesmas quantidades, nos mesmos quadrados (incluindo construções).
- **Adicionado**: tudo o que volta é **totalmente novo**: vida cheia, sem buffs remanescentes e sem conservar nível ou XP. Enquanto a facção espera, ela **não** conta como derrotada — está prestes a voltar. A guarnição que volta pode ser aniquilada de novo, o que enfileira outro reaparecimento; o ciclo se repete.
- **Observação**: ``respawn_group`` e o ``respawn <tipo> <segundos>`` por tipo são **mutuamente exclusivos**. Se um slot tiver os dois, ``respawn_group`` vence e as definições por tipo são descartadas (o carregador do mapa avisa). O motivo é simples: reaparecimento por unidade significa que a facção nunca chega a estar realmente derrotada. Em um slot que usa ``respawn_group``, o ``respawn_time`` das regras também não se aplica.
- **Exemplo**: a guarnição de b3 do mapa «zombie planet» (``res/multi/z5.txt``) usa agora ``respawn_group 60`` — os 140 inimigos (20 footmen, 20 arqueiros, 20 cavaleiros, 20 catapultas, 20 dragões, 20 magos, 20 sacerdotes) voltam para b3 sessenta segundos depois de serem aniquilados. A fauna neutra do mesmo quadrado (cervos / ovelhas / javalis) não reaparece.

**Melhorado: a IA não executa mais uma busca de caminho completa só para perguntar se uma unidade consegue caminhar até lá**

- **Problema**: a IA só fazia uma pergunta de sim ou não — «esta unidade consegue caminhar até aquele quadrado?» — mas pagava o custo completo da busca A* de caminhos. Essa busca insere o quadrado de origem e o quadrado de destino no grafo compartilhado do mundo, o explora e depois reconstrói o caminho inteiro através da cadeia ``came_from``. Tanto a manipulação do grafo quanto a reconstrução são trabalho desperdiçado para uma pergunta cuja resposta é um único booleano.
- **Melhoria**: uma busca de alcançabilidade dedicada (``Square.can_reach``) responde agora à pergunta sobre o grafo de saídas sem tocar no grafo compartilhado e sem reconstruir nada, e para assim que atinge o destino. As respostas também são memorizadas em baldes de 1500 ms — a mesma janela que a cache de caminhos já usa, então um balde abrange dois ticks.
- **Melhoria**: a IA também parou de copiar todo o seu conjunto de percepção e memória a cada varredura. Percorrer os dois conjuntos diretamente visita as mesmas entidades sem materializar uma cópia de vários milhares de objetos cada vez.
- **Escopo**: ``soundrts/worldroom.py``, ``soundrts/worldplayercomputer.py``, ``soundrts/tests/test_square_can_reach.py``.

**Verificação**

- ``soundrts/tests/test_square_can_reach.py`` — novos testes: a busca de alcançabilidade concorda com a busca de caminho completo em quadrados ligado diretamente, quadrados desconectados, cadeias de vários saltos, passagens bloqueadas e saídas bloqueadas por florestas, o alvo igual a si mesmo e o destino ``None``, e a memorização de 1500 ms responde a uma consulta repetida sem buscar de novo.
- Teste diferencial contra ``shortest_path_to(places=True)`` — 230.162 chamadas ao vivo durante uma partida de 10 minutos, 0 divergências; e 142.191 pares de quadrados entre todos os jogadores, 0 divergências.
- Ambas as implementações repetidas sobre o *mesmo* mundo congelado e as *mesmas* consultas (para que a comparação não seja afetada pela não determinismo inerente do motor): a busca de alcançabilidade custa entre 1,6 e 7,4 por cento menos por consulta, com média de cerca de 4 por cento.
- O benchmark completo de 40 minutos no cw1 (15 computadores iniciantes) passou de 2319,9 s para 2273,6 s de tempo real, enquanto a própria função de busca de caminhos caiu de 338,4 s de tempo acumulado em 358.578 chamadas para 243,3 s em 200.176 chamadas — e a partida otimizada terminou com 1474 unidades em vez de 1197, ou seja, fez mais trabalho em menos tempo.

1.5.2.4
-------

**Adicionado: uma camada de escudo (escudos de plasma dos Protoss / escudos de SC2)**

- **Adicionado**: uma unidade agora pode ter um **reservatório de escudo** à frente dos pontos de vida. O dano é descontado do escudo primeiro; só o excedente chega à vida. As novas palavras-chave são ``shield_max`` (tamanho do reservatório), ``shield_start`` (o escudo com que a unidade aparece), ``shield_regen`` (pontos restaurados por tique), ``shield_regen_cd`` (intervalo entre dois tiques), ``shield_regen_ready`` (preparação antes do primeiro tique) e ``shield_pierce`` (dano que ignora completamente o reservatório de escudo do **defensor**, como uma tempestade psiônica).
- **Adicionado**: o escudo se regenera **fora de combate**. Sofrer dano reinicia o temporizador, então a unidade só recupera o escudo depois de ``shield_regen_ready`` + ``shield_regen_cd`` segundos sem ser atingida: exatamente o comportamento do escudo de plasma de StarCraft.
- **Adicionado**: uma melhoria pode aumentar o reservatório com a linha já existente ``effect bonus shield_max N``. O bônus escala também o escudo **atual**, então uma unidade que já tinha escudo não fica com um reservatório menor depois da pesquisa.
- **Escopo**: ``soundrts/combat/damage_effects.py``, ``soundrts/worldunit/world_status_update.py``, ``soundrts/worldunit/worldcreature.py``, ``soundrts/worldupgrade/attribute_effects.py``, ``soundrts/definitions.py``.

**Adicionado: aparição por salto e canal nydus (invocação instantânea)**

- **Adicionado**: uma edificação agora pode teletransportar unidades para uma casa remota. O **portal de salto** protoss e o **canal nydus** zerg são a mesma primitiva do motor, e nenhum dos dois está codificado no código-fonte: a edificação declara o que pode invocar.
- **Adicionado**: as novas palavras-chave são ``warp_in_types`` (os tipos de unidade que ela pode invocar), ``warp_in_charge`` (quantas unidades antes de recarregar), ``warp_in_recharge`` (o tempo de recarga em segundos), ``warp_in_needs_field`` (o campo de construção que a casa de destino precisa ter — ``psi`` para o portal de salto, ``creep`` para o nydus), ``warp_in_field_radius_m`` (o raio do campo projetado pela edificação), ``warp_in_effect`` (uma classe de efeito aplicada no destino) e ``warp_in_skill`` (a palavra-chave da ordem, ``warp_in`` ou ``nydus_in``).
- **Adicionado**: uma edificação que declara ``warp_in_types`` recebe automaticamente a ordem correspondente no seu menu de comandos — clique direito na edificação, escolha do tipo de unidade e depois da casa de destino. O destino precisa ter o campo de construção exigido e ficar dentro de ``warp_in_field_radius_m``.
- **Escopo**: ``soundrts/world_warp_in.py``, ``soundrts/worldorders/warp_in.py``, ``soundrts/definitions.py``.

**Adicionado: edificações em chamas (edificações com pouca vida pegam fogo)**

- **Adicionado**: uma edificação cuja vida cai abaixo de um limiar pega fogo e continua perdendo vida até explodir: o comportamento de “edificação em chamas” de StarCraft 1 e 2. As novas palavras-chave são ``burn_hp_threshold_pct`` (a porcentagem da vida máxima abaixo da qual o fogo começa; 33 por padrão), ``burn_damage`` (a vida perdida por tique) e ``burn_interval`` (os segundos entre dois tiques).
- **Escopo**: ``soundrts/world_building_burn.py``, ``soundrts/worldunit/world_status_update.py``, ``soundrts/definitions.py``.

**Melhorado: o mod de StarCraft agora cobre StarCraft 1 e StarCraft 2**

- **Adicionado**: o arquivo de regras do mod de StarCraft agora traz **escudos de plasma** nas unidades e edificações Protoss, e as melhorias ``protoss_plasma_shields`` 1 a 3 aumentam o reservatório de escudo.
- **Adicionado**: o elenco de SC2 foi completado — Orbital Command, MULE, Reaper, Banshee, Raven, Cyclone, Sentry, Stalker, Immortal, Void Ray, Baneling, Infestor, Ravager, Viper e Brood Lord.
- **Adicionado**: as edificações de portal de salto e de nydus, ligadas ao menu de comandos.
- **Alterado**: as unidades de combate não se bloqueiam mais entre si (``collision 0`` nas classes base leve / blindada / pesada), que é o modelo de movimento de StarCraft. As edificações continuam bloqueando.
- **Alterado**: os soldados e trabalhadores zerg recebem regeneração natural fora de combate (``hp_regen 0.5``, ``hp_regen_cd 5``, ``hp_regen_ready 8``) por meio de uma nova classe base ``zerg_unit``.
- **Escopo**: ``mods/starcraft/rules.txt``, ``res/ui/style.txt``, ``res/ui*/tts.txt``.

**Adicionado: as novas palavras-chave foram documentadas**

- O guia de modding ganhou uma seção **“Palavras-chave para mods de StarCraft”** cobrindo a camada de escudo, a aparição por salto / nydus, as edificações em chamas, a regeneração fora de combate e a colisão entre unidades, com uma tabela e um exemplo de regras para cada uma. Foi escrita nos **5 idiomas da documentação** (inglês, chinês, espanhol, italiano e português do Brasil).
- **Adicionado**: testes de regressão para cada nova primitiva: ``test_starcraft_shields.py``, ``test_starcraft_warp_in.py`` e ``test_starcraft_building_burn.py``, mais a auditoria das notas de lançamento ``test_changelog_1524.py``.
- **Escopo**: ``doc_src/src/*/mod/modding.rst``.

**Corrigido: com formação, as unidades anunciavam «atacando» sem atacar, e algumas paravam no meio do caminho**

- **Problema**: depois de dar uma formação ao exército, uma ordem de mover ou atacar fazia a interface anunciar «atacando XXX» sem parar enquanto as unidades nem lutavam nem avançavam. Às vezes algumas unidades simplesmente paravam no meio do caminho e nunca alcançavam a força principal: por exemplo, no salvamento ``测试2``, de 28 unidades de combate marchando para a1, **exatamente 3 arqueiros sempre paravam em d2**. Sem formação isso nunca acontecia.
- **Causa 1 (a verificação da casa de formação saía dos limites)**: uma casa de formação é transformada num alvo de sub-quadrante de zoom (``ZoomTarget``). ``zoom_cell_contains()`` decidia «este ponto está no mesmo sub-quadrante?» dobrando as coordenadas num índice de célula e recortando-o na grade, **sem conferir antes que o ponto estivesse realmente dentro da casa alvo**. Uma unidade ainda em d2 (a quatro casas de a1) era dobrada sobre a **célula de borda** de a1, ``contains()`` informava «chegou» e a ordem ``go`` se completava: a unidade parava para sempre. Uma formação em linha espreme as casas contra a borda da casa, então todas as unidades que caíam na mesma célula de canto eram atingidas de uma vez.
- **Causa 2 (manter a posição não atravessava casas)**: ``formation_stand_ground()`` olhava apenas se a unidade estava no modo ``guard`` e ignorava uma ordem **explícita de atravessar a casa** dada pelo jogador. Mandar uma unidade corpo a corpo atacar um castelo na casa vizinha era vetado pela regra «nunca sair desta casa», então a unidade ficava parada enquanto a interface anunciava «atacando castelo».
- **Causa 3 (a casa estava mais longe do alvo do que o alcance da arma)**: as unidades nas pontas de uma linha larga podem estar a mais de dez metros do alvo (um castelo), mais longe que o alcance da própria arma. Segurar a casa para sempre significava nunca entrar no alcance: de novo «atacando» na tela e nenhum dano na realidade.
- **Causa 4 (a ação de contra-ataque passou fome nas outras ordens)**: uma unidade que mantém a posição e é atingida por um atacante distante construía um ``AttackAction`` contra um atacante que **nunca conseguia alcançar**. Essa ação nunca termina, e ``update()`` pula ``_execute_orders()`` enquanto um ``AttackAction`` está em execução, então as ordens próprias da unidade ficavam famintas para sempre.
- **Correção**: ``zoom_cell_contains()`` e ``ZoomTarget.contains()`` agora exigem que o ponto consultado **esteja dentro dos limites daquela casa** e rejeitam qualquer ponto exterior; ``formation_stand_ground()`` recebe um argumento ``target``, de modo que uma ordem explícita de atravessar a casa levanta o veto «nunca sair da casa»; a nova ``_slot_can_reach_target()`` e a nova ``_close_in_on_target()`` fazem a unidade se aproximar quando sua casa fica além do alcance da própria arma, em vez de segurá-la; a nova ``_can_reach_attacker()`` impede que um atacante inalcançável crie uma ação sem saída (e limpa ``last_attacker``), de forma que ser atingido de novo a rearma.
- **Escopo**: ``soundrts/worldroom.py``, ``soundrts/world_formation.py``, ``soundrts/worldunit/world_movement.py``, ``soundrts/worldunit/world_ai_decision.py``, ``soundrts/worldorders/movement.py``.

**Corrigido: carregar um salvamento devolvia a câmera ao ponto de nascimento**

- **Problema**: o jogador estava olhando para uma casa (digamos ``d1`` ou ``10,5``) ao salvar; ao carregar aquele salvamento a câmera saltava de volta ao ponto de nascimento (o centro urbano em a1).
- **Causa**: ``_Savable.__getstate__()`` remove a ``interface`` inteira do pickle (ela carrega a superfície do pygame e o estado das threads, então não é serializável), e **a casa em que se está olhando é justamente ``interface.place``**: ela vai junto. Ao carregar, ``set_obs_pos()`` caía no ``_initial_observer_place()``, que devolve a casa da primeira unidade controlável, ou seja o ponto de nascimento.
- **Melhoria**: o novo ``soundrts/clientgame/focus_persistence.py`` captura o foco como **dados puros** (o identificador da casa, mais as coordenadas opcionais de sub-quadrante do zoom) e o guarda no campo ``_saved_focus`` do salvamento; ao carregar a casa é procurada pelo identificador e ``interface.place`` é restaurado, com a câmera livre recentrada nela. Salvamentos antigos não têm esse campo, então a restauração é simplesmente pulada sem erros.
- **Escopo**: ``soundrts/clientgame/focus_persistence.py``, ``soundrts/game.py``.

**Corrigido: a casa restaurada era anunciada como «desconhecida» ao carregar um salvamento**

- **Problema**: com o foco restaurado, carregar um salvamento cujo foco estava em ``10,5`` fazia o cliente anunciar primeiro «10 , 5 , desconhecido».
- **Causa**: o anúncio acontecia antes de chegar o primeiro dado de névoa de guerra do servidor (evento ``voila``), então ``scouted_squares`` ainda estava vazio e a casa era reportada como inexplorada.
- **Melhoria**: ``GameInterface`` ganhou uma flag ``_fog_synced``, acionada quando chega o primeiro ``voila``; o foco restaurado não é mais anunciado de imediato, mas enfileirado no espaço de anúncios pendentes que o laço principal do cliente drena a cada quadro, marcado com «esperar a névoa». ``flush_pending_square_announce()`` só fala quando os dados de névoa já chegaram; se o jogador já tiver se movido para outra casa nesse meio-tempo, o anúncio é descartado.
- **Escopo**: ``soundrts/clientgame/game_interface_base.py``, ``soundrts/clientgame/game_navigation.py``, ``soundrts/clientgame/focus_persistence.py``.

**Corrigido: o acampamento neutro do capítulo 2 de AoE2 DE «Joan of Arc» atacava o jogador**

- **Problema**: o posto de Orleans h7 (milícia + torre de vigia) do capítulo 2 era desenhado como **neutro** na interface e, mesmo assim, atacava o jogador assim que o via; assim que o jogador o golpeava, virava «francês».
- **Causa 1 (os slots do mapa estavam deslocados)**: o acampamento de Blois estava dividido em **três** linhas ``computer_only`` enquanto o mapa declarava apenas nove linhas ``trigger computerN``. ``trigger computerN`` se liga por **ordem no arquivo** à linha ``computer_only`` de número N, então a linha a mais deslocava em uma posição todos os slots seguintes: Orleans h7 recebia a **aliança inimiga** (mantendo ainda a palavra-chave ``neutral``, por isso desenhado como neutro mas agindo como inimigo), o posto da Borgonha f3 recebia a aliança do próprio jogador (e por isso nunca atacava), o mosteiro de Blois recebia a aliança inimiga, e o posto avançado inglês l6 não tinha gatilho nenhum e ficava na aliança ``ai`` padrão.
- **Causa 2 (os aliases eram resolvidos por posição)**: mesmo com um nome no slot, o motor procurava o jogador por **posição** na lista ``world.players``. Um computador derrotado é removido dessa lista, então a lista encurta e cada **alias posterior** passa a apontar silenciosamente para o **slot errado**: o capítulo 2 tem um gatilho de derrota «não resta nenhum inimigo», então bastava derrubar o pequeno posto de f3 para que ``orleans_h7`` se resolvesse no inglês k5, e o ``transfer_units orleans_h7 player1`` do objetivo 2 entregava ao jogador **o castelo e o exército ingleses**.
- **Causa 3 (facção e aliança são coisas diferentes)**: ``note_combat_with`` limpa a marca ``neutral`` assim que o acampamento é golpeado, então o jogador via «francês»: a *facção* francesa e «aliança 1 / aliança 2» são independentes, e duas facções francesas podem ser perfeitamente inimigas.
- **Melhoria (motor)**: a linha ``computer_only`` aceita a nova palavra-chave ``name <alias>``, então um mapa pode escrever ``trigger <alias> ...`` diretamente e o alias sobrevive a inserir ou remover uma linha ``computer_only``; o motor liga cada slot ao Player que criou **por identidade do objeto** (``world.computer_slot_players`` / ``world.human_slot_players``), de modo que os aliases não dependem mais da posição em uma lista que encurta; o carregamento do mapa ganhou dois **diagnósticos**: um aviso quando um ``trigger computerN`` menciona uma casa pertencente a outro slot, e um aviso quando a aliança de um slot contradiz a própria natureza ``neutral`` (um acampamento neutro na aliança inimiga, um acampamento hostil na aliança do jogador).
- **Melhoria (mapa)**: ``mods/aoe2/single/Joan of Arc/2.txt`` funde as duas linhas de Blois em uma, restaurando os nove slots; agora cada slot tem um alias e cada gatilho o referencia pelo alias.
- **Escopo**: ``soundrts/world/world_map.py``, ``soundrts/world/world_core.py``, ``soundrts/world/world_objects.py``, ``soundrts/worldplayerbase/triggers.py``, ``mods/aoe2/single/Joan of Arc/2.txt``.

**Corrigido: o objetivo 3 do capítulo 2 de Joan of Arc, «avançar para a Idade do Castelo», era impossível**

- **Problema**: o jogador relatava «meu objetivo principal 3 — avançar para a Idade do Castelo — não pode ser concluído, porque não há um Centro Urbano».
- **Causa**: o capítulo começava **sem um único edifício**. Só ``town_center`` e ``townhall`` declaram ``can_advance feudal_age castle_age imperial_age``, então sem um Centro Urbano o menu de advances **não tinha nenhuma opção «avançar para a Idade Feudal»**, não havia armazém para onde os camponeses depositassem o que coletavam, e não havia menu de construção para uma casa, um moinho ou uma fazenda. A única forma de ter um Centro Urbano era terminar o objetivo 2 (escoltar os carros de Blois até Orléans, uns quinze quadrados de caminhada) — e nesse momento o jogador ainda precisaria pagar 500 de comida para a Idade Feudal mais 800 de comida e 200 de ouro para o Castelo, num mapa cuja única comida era um pomar **finito** de 200 de comida, sem moinho nem fazenda (o moinho exige um Centro Urbano, a fazenda exige um moinho). O capítulo era **impossível por construção**.
- **Melhoria (motor)**: ``soundrts/world_build_rules.py`` ganhou ``_auto_enable_farm_cultivation()``: um edifício coletor que declara ``auto_cultivate`` (uma fazenda) entra em cultivo automático assim que existe. Antes, o ``current_production_mode`` de uma fazenda era ``None``, um caso que ``world_status_update.py`` não tratava, então depois de colher os 175 de comida a fazenda **nunca era replantada**: o jogador tinha de clicar à mão «iniciar cultivo automático» em cada fazenda, e qualquer fazenda esquecida não produzia mais comida para sempre.
- **Melhoria (mapa)**: Chinon agora começa como uma verdadeira cidade francesa, como os demais capítulos de Joan: um Centro Urbano, 4 camponeses, 4 casas, um moinho, 3 fazendas e 300 de ouro / 300 de madeira / 1000 de comida / 150 de pedra; Orleans h6 recebe um moinho e 2 fazendas, h7 recebe um mercado (a Idade do Castelo exige «dois edifícios diferentes da Idade Feudal», e o mercado completa o par com a torre de vigia); o mapa ganha ainda dois pomares (g6 / h5, 300 de comida cada).
- **Escopo**: ``soundrts/world_build_rules.py``, ``mods/aoe2/single/Joan of Arc/2.txt``.

**Corrigido: o objetivo 4 do capítulo 2 de Joan of Arc, «destruir um castelo inglês», completava sozinho**

- **Problema**: logo após o objetivo 2, o objetivo 4 completava sozinho — o jogador não tinha destruído nenhum castelo inglês; o castelo e o exército ingleses tinham acabado indo parar nas mãos do jogador por causa do deslocamento dos slots descrito acima.
- **Causa**: ``enemy_building_destroyed <casa> <tipo>`` significa «não há mais um edifício **inimigo** desse tipo nessa casa», então também vale quando o edifício apenas **muda de dono** (entrega / captura): o edifício não é mais inimigo, mas também não foi destruído.
- **Melhoria**: a condição do objetivo 4 exige agora também ``(killed_target k5 1 aoe_castle enemy)`` (e o mesmo para l5), de modo que o castelo tem de ter sido realmente **destruído** pelo lado do jogador.
- **Escopo**: ``mods/aoe2/single/Joan of Arc/2.txt``.

**Verificação**

- ``soundrts/tests/test_formation_slot_and_save_focus.py`` -- testes novos: uma casa de formação não pode confundir as coordenadas de outra casa com «estar dentro da casa», uma formação em linha completa chega à casa distante, o foco sobrevive a um ciclo de salvamento, nenhuma casa é anunciada enquanto a névoa é desconhecida, e o anúncio pendente é descartado se o jogador se moveu.
- ``soundrts/tests/test_joan_ch2_computer_slots.py`` e ``soundrts/tests/test_joan_ch2_computer_slots_runtime.py`` -- testes novos: a casa / aliança / marca de neutro dos nove slots do capítulo 2 são conferidas uma a uma, os aliases são resolvidos corretamente em tempo de execução, o acampamento neutro de h7 não considera o jogador inimigo enquanto o posto hostil de f3 considera, e os dois diagnósticos do motor realmente disparam.
- ``soundrts/tests/test_joan_ch2_objective3_reachable.py`` -- teste novo: monta o mundo real do capítulo 2 e afirma passo a passo que o jogador começa com Centro Urbano, com folga de população, com moinho e fazendas, que as fazendas se replantam sozinhas quando acabam, que após a entrega de Orleans o jogador possui dois edifícios diferentes da Idade Feudal e que ambos os advances podem ser pagos.
- ``soundrts/tests/test_joan_ch2_objective4_requires_destruction.py`` e ``soundrts/tests/test_joan_ch2_full_flow.py`` -- testes novos / ampliados: o objetivo 4 **não** deve completar quando o castelo apenas mudou de dono, e deve completar quando é realmente destruído.

1.5.2.3
-------

**Adicionado: conteúdo de cenário que depende da dificuldade**

- **Adicionado**: o motor agora pode ramificar o *conteúdo* de um cenário conforme a dificuldade escolhida pelo jogador, exatamente como no original de Age of Empires II Definitive Edition. A nova condição de gatilho é ``(difficulty <nível>)``: ``(difficulty standard)`` só é verdadeira no nível padrão, ``(difficulty >= hard)`` é verdadeira do nível difícil em diante (e portanto também no extremo) e ``(difficulty != easy)`` é verdadeira em todos menos o fácil. Um gatilho aceita exatamente **uma** condição, então os testes compostos usam os combinadores booleanos ``(and ...)`` e ``(or ...)`` -- por exemplo ``(and (difficulty >= hard) (timer 30))`` significa «do nível difícil em diante **e** depois de 30 marcas de tempo».
- **Adicionado**: o **nível semântico** ``story``. ``(difficulty story)`` é verdadeira em **fácil e padrão** -- os dois níveis que recebem o «presente do nível padrão» do DE. O nível fácil equivale ao Story mode do DE e é ainda mais generoso que o padrão, então os dois níveis recebem o presente. ``story`` não tem ordem, portanto ``(difficulty >= story)`` é sempre falsa; apenas igualdade e desigualdade funcionam. A comparação exata ``(difficulty standard)`` mantém seu sentido antigo: corresponde somente ao nível padrão.
- **Os cinco níveis**: as chaves de dificuldade da campanha de jogador único são ``easy``, ``standard``, ``moderate``, ``hard`` e ``extreme``, nessa ordem (``easy < standard < moderate < hard < extreme``). É isso que um script de mapa escreve, por exemplo ``(difficulty standard)``, ``(difficulty moderate)``, ``(difficulty >= hard)`` ou ``(difficulty extreme)``.
- **Adicionado**: a ação de gatilho ``(remove_unit <quadrant> <tipo> [quantidade])``. Remove as unidades ou construções desse tipo que estejam naquele quadrante, com a mesma correspondência por ``is_a`` do resto do motor (assim ``man_at_arms`` é removido por ``militia``), e as remove de verdade: o objeto sai da lista do seu dono e devolve a população, o que também desbloqueia os caminhos de forma determinística. Até agora o motor só podia remover *objetos* do chão (``remove_ground_item``), então «no Padrão não há Torres de Guarda na cidade Burgundy» não podia ser expresso.
- **Escopo**: ``soundrts/worldplayerbase/triggers.py``, ``soundrts/coop_difficulty.py``.

**Melhorado: a dificuldade da campanha de jogador único volta a ter cinco níveis**

- **Alterado**: a campanha de jogador único oferece de novo **cinco** níveis de dificuldade -- fácil, padrão, médio, difícil e extremo -- e o extremo é mantido. As campanhas do DE só têm três dificuldades, mas isso não deve custar ao jogador esses dois níveis extras.
- **Alterado**: o «presente do nível padrão» do DE passa a ser expresso com o novo nível semântico ``story``, que cobre **fácil + padrão**, então o presente não se perde em silêncio agora que o fácil é selecionável de novo.
- **Escopo**: ``soundrts/coop_difficulty.py``, ``soundrts/campaign.py``.

**Adicionado: as diferenças de dificuldade das campanhas de AoE2, capítulo por capítulo**

As três campanhas de AoE2 -- **19 capítulos** ao todo -- seguem agora os «Differences between difficulty levels» documentados no original de Age of Empires II Definitive Edition. As diferenças são implementadas com as novas condições de gatilho e a nova ação ``remove_unit``; quando um efeito do DE não tem correspondente direto em um capítulo local, a correspondência está documentada no próprio arquivo de mapa.

- **El Cid** (``mods/aoe2/single/El Cid/``), 6 capítulos: capítulo 1 *Brother against Brother* (o jogador começa com Furos de Tiro no nível story), capítulo 2 *The Enemy of my Enemy* (sem diferença), capítulo 3 *The Exile of the Cid* (o jogador recebe um Trebuchet para o acampamento GATA no nível story), capítulo 4 *Black Guards* (a base do rei Alfonso tem um Castelo e o jogador começa com Furos de Tiro no nível story), capítulo 5 *King of Valencia* (sem diferença), capítulo 6 *Reconquista* (a frota inicial muda conforme o nível: 3 galéias de guerra, 3 navios de fogo rápido, 2 aríetes de assédio e 4 picados no nível story; 3 galéias de guerra, 3 navios de fogo, 2 aríetes com testa e 4 picados no médio; 2 galéias de guerra, 2 navios de fogo e 2 aríetes de assédio no difícil e extremo).
- **Joan of Arc** (``mods/aoe2/single/Joan of Arc/``), 6 capítulos: capítulo 1 *An Unlikely Messiah* (sem Torres de Guarda nos postos ingleses no nível story), capítulo 2 *The Maid of Orleans* (Furos de Tiro do nível difícil em diante), capítulo 3 *The Cleansing of the Loire* (sem Escorpião no nível story, um Aríete com testa no médio, um Aríete com testa mais um Aríete de assédio no difícil e extremo), capítulo 4 *The Rising* (sem diferença), capítulo 5 *The Siege of Paris* (sem Trebuchet nem Catapulta de contrapeso na fortaleza central e sem Trebuchet na emboscada no nível story; um Castelo, uma Torre de Bombarda e dois Monges no difícil e extremo), capítulo 6 *A Perfect Martyr* (o jogador recebe 2 trebuchets e 6 canhões de bombarda, cortados pela metade para 1 trebuchet e 3 canhões no difícil e extremo; o cerco inglês recebe 3 canhões de bombarda e uma Torre de Guarda no difícil e extremo; os ingleses constroem um segundo Centro de Ville no difícil e extremo, escrito como ``(and (difficulty >= hard) (timer 30))``).
- **William Wallace** (``mods/aoe2/single/William Wallace/``), 7 capítulos: capítulo 4 *Research and Technology* (acima do Padrão a milícia inglesa que ataca é trocada por Homens de Armas); os outros seis capítulos não têm diferença documentada e ficam inalterados.
- **Escopo**: ``mods/aoe2/single/El Cid/``, ``mods/aoe2/single/Joan of Arc/``, ``mods/aoe2/single/William Wallace/``.

**Corrigido: uma tecnologia concedida por um gatilho realmente chega às unidades do jogador**

- **Corrigido**: ``(add_units <tecnologia>)`` apenas acrescentava o nome da tecnologia a ``player.upgrades``; os prédios e unidades que o jogador já possuía mantinham suas estatísticas inalteradas. Agora a tecnologia é realmente aplicada às unidades existentes -- os Furos de Tiro de fato removem o alcance mínimo das torres de vigia e dos castelos herdados pelo jogador, em vez de ficarem apenas «registrados».
- **Escopo**: ``soundrts/worldplayerbase/triggers.py``.

**Corrigido: os roteiros das campanhas de AoE2 tinham falhas silenciosas e textos desatualizados**

As campanhas Joan of Arc e William Wallace foram auditadas capítulo a capítulo contra o original de Age of Empires II Definitive Edition. Foram encontrados vários defeitos que faziam os capítulos se comportarem de forma diferente do original — ou simplesmente não se comportarem — e todos foram corrigidos.

- **Corrigido**: no capítulo 7 de *William Wallace* (o do castelo) um ``(victory)`` era disparado assim que o jogador terminava de construir um castelo, o que encerrava o capítulo muito antes de o segundo objetivo poder ser alcançado. Agora a vitória vem do gerenciador de objetivos, como em todos os outros capítulos.
- **Corrigido**: no capítulo 4 de *Joan of Arc* a condição de derrota usava ``(campaign_defeat)``, que **não** é uma ação conhecida pelo motor. O gatilho parecia funcionar mas não fazia nada, então o capítulo não podia ser perdido. Agora é ``(defeat)``, de modo que perder o delfim encerra de verdade o capítulo.
- **Corrigido**: no capítulo 2 de *Joan of Arc* o prazo dos carros de comércio era escrito ``(timer 600)``, mas esse temporizador é multiplicado pelo ``timer_coefficient 40`` do mapa — o prazo real eram 24 000 segundos de jogo (400 minutos), ou seja, código morto. Agora é ``(timer 15)``, que são exatamente os 600 segundos pretendidos.
- **Corrigido**: o capítulo 1 de *Joan of Arc* tinha um único objetivo para algo que o original divide em duas tarefas distintas: alcançar a guarnição de Robert em Vaucouleurs e depois entregar a carta sagrada ao delfim em Chinon. Agora o capítulo registra ambos, como objetivo 1 (id de texto ``8820``) e objetivo 2 (id de texto ``8821``).
- **Corrigido**: o texto de introdução do capítulo 2 de *Joan of Arc* ainda descrevia o projeto *antigo* do capítulo (milícia e torres de vigia) em vez do que o capítulo é agora: marchar até Blois para retirar o exército e os seis carros de suprimento, atravessar a ponte sobre o Loire até Orleans e erguer a própria cidade até a Era do Castelo. O texto (id ``8811``) foi reescrito em **todos os 13 idiomas** da campanha. O limite de população do capítulo também passou a ser o limite da Era do Castelo, 125, com ``global_population_limit 125``.
- **Corrigido**: o segundo objetivo do capítulo 4 de *Joan of Arc* usava o texto do objetivo «destrua a emboscada» de outro capítulo, e a cutscene reproduzida na entrega da relíquia era a cutscene do castelo de *Orleans*. Agora ambos têm entradas próprias: o objetivo 2 usa o id ``8904`` («escolte o delfim até a catedral de Reims») e a cutscene usa o id ``8905`` («a consagração do altar de Reims»), escritos em **todos os 13 idiomas**.
- **Corrigido**: nos capítulos 1, 4, 5, 6 e 7 de *William Wallace* os ingleses eram computadores apenas-gatilho: tinham uma força inicial mas **nenhuma IA**, então ficavam parados e nunca atacavam. Agora recebem uma IA de verdade (``(ai intermediate)``) e — nos capítulos em que precisam — um centro urbano, casas, uma fazenda, um quartel, um campo de tiro e recursos iniciais, para que os ingleses possam realmente construir e assaltar.
- **Corrigido**: o capítulo 6 de *William Wallace* não tinha economia de comércio: o jogador não tinha mercado, nem moinho, nem carro de comércio, e o pagamento do aliado escocês pelas relíquias nunca fora escrito no roteiro. O capítulo agora oferece mercado, moinho e carro de comércio, e o aliado paga um tributo ao jogador a cada relíquia entregue.
- **Escopo**: ``mods/aoe2/single/Joan of Arc/``, ``mods/aoe2/single/William Wallace/``.

**Adicionado: palavras-chave desconhecidas de gatilho agora avisam em vez de falhar em silêncio**

- **Adicionado**: uma ação de gatilho cuja palavra-chave o motor não conhece era descartada sem dizer nada. Um erro de digitação como ``(campaign_defeat)`` portanto parecia funcionar enquanto não fazia nada. Agora o motor registra um aviso que nomeia a palavra-chave desconhecida. O aviso é emitido uma vez por palavra-chave e por dono do gatilho, então um gatilho que dispara a cada segundo não inunda o registro.
- **Escopo**: ``soundrts/worldplayerbase/triggers.py``.

**Adicionado: câmera, realces, revelação de neblina e tributo roteirizáveis**

Quatro novas ações de gatilho dão ao roteiro de uma campanha o controle sobre o que o jogador *vê* e sobre o fluxo de recursos entre aliados. São primitivas do motor e funcionam em qualquer mod, não apenas nas campanhas de AoE2.

- **Adicionado**: ``(camera <quadrado>)`` move a visão do jogador para um quadrado e o seleciona. É um efeito **apenas do cliente** — o servidor envia somente o identificador do quadrado — então nunca pode dessincronizar a partida.
- **Adicionado**: ``(flash <quadrado> [r,g,b])`` desenha um anel temporário em expansão sobre um quadrado, para chamar a atenção do jogador para um lugar. A cor é opcional e por omissão é um amarelo quente ``255,220,90``.
- **Adicionado**: ``(reveal_map)`` levanta a neblina de guerra sobre o mapa inteiro, e ``(reveal_area <quadrado> [raio])`` levanta sobre uma vizinhança de *raio* quadrados (por omissão 1, ou seja o próprio quadrado; omita o quadrado para revelar tudo). O terreno revelado passa a ser terreno *explorado*, exatamente como o modo trapaça «mostrar o mapa inteiro»; não altera as condições de vitória ou derrota.
- **Adicionado**: ``(tribute <recurso> <quantia> <destino>)`` move recursos do dono do gatilho para o *destino*. O recurso é nomeado pelo seu nome interno do motor (``resource1`` … ``resourceN``) ou por um dos nomes que o mod declara em ``parameters resource_names`` (``gold``, ``wood``, ``food``, ``stone`` em AoE2). Duas formas adicionais tornam explícita a direção quando o dono do gatilho *não* é quem paga: ``(tribute from <pagador> <recurso> <quantia> <recebedor>)`` e ``(tribute to <pagador> <recurso> <quantia> <recebedor>)``. Nada é transferido quando o pagador não tem o suficiente: a quantia é limitada ao que de fato existe.
- **Escopo**: ``soundrts/worldplayerbase/triggers.py``, ``soundrts/clientgame/game_resources.py``, ``soundrts/clientgame/game_visual_fx.py``, ``soundrts/clientgamegridview.py``.

**Documentação**

- A documentação de criação de mapas agora descreve a condição ``(difficulty ...)`` e a ação ``(remove_unit ...)``, nos cinco idiomas documentados: ``doc_src/src/zh/mod/mapmaking.rst``, ``doc_src/src/en/mod/mapmaking.rst``, ``doc_src/src/es/mod/mapmaking.rst``, ``doc_src/src/it/mod/mapmaking.rst``, ``doc_src/src/pt-BR/mod/mapmaking.rst``.
- A documentação de criação de mapas agora também descreve as novas ações ``(camera ...)``, ``(flash ...)``, ``(reveal_map ...)``, ``(reveal_area ...)`` e ``(tribute ...)``, e o aviso que o motor agora registra para uma palavra-chave de gatilho desconhecida, nesses mesmos cinco idiomas.

**Verificação**

- ``soundrts/tests/test_campaign_difficulty_tiers.py`` -- o novo teste carrega todos os **19 capítulos** nos cinco níveis de dificuldade e verifica capítulo por capítulo que o nível story recebe de fato o presente do nível padrão, que os níveis mais difíceis recebem de fato os inimigos extras e que os capítulos que o DE lista como «sem diferença» não ramificam de forma alguma.
- ``soundrts/tests/test_difficulty_trigger.py`` -- atualizado para os cinco níveis e para o nível semântico ``story``, mais novos testes para a ação ``(remove_unit ...)`` (correspondência de tipos pela cadeia ``is_a``, o argumento de quantidade, o nome do quadrante e a ordem de remoção determinística).
- ``soundrts/tests/test_changelog_1523.py`` -- o teste de auditoria: verifica que as notas de lançamento dos cinco idiomas nomeiam todos os tópicos desta versão e que o motor realmente se comporta como descrito.
- ``soundrts/tests/test_campaign_script_primitives_and_fixes.py`` -- o novo teste para este lote de correções: exercita as ações ``(camera ...)``, ``(flash ...)``, ``(reveal_map ...)``, ``(reveal_area ...)`` e ``(tribute ...)`` (incluindo a forma ``from`` e o recorte em zero), afirma que uma palavra-chave de gatilho desconhecida avisa e avisa apenas uma vez, verifica um a um os oito defeitos de mapa corrigidos, confere que o tributo de Wallace chega de fato à bolsa do jogador, verifica os novos identificadores de texto de Joan em **todos os 13 idiomas** e constrói os 6 capítulos de Joan e os 7 de Wallace.

1.5.2.2
-------

**Adicionado: a campanha narrativa de AoE2 DE "El Cid"**

- **Conteúdo**: uma sexta campanha de AoE2, tirada da campanha "El Cid" de *Age of Empires II: The Conquerors* (Edição Definitiva). Tem seis capítulos, cada um escrito a partir dos fatos reais dos cenários da Wiki da Série Age of Empires: capítulo 1, *Brother against Brother* (1072 — o torneio em que o Cid, a pé, vence seu duelo, e depois sai de novo montado em Babieca); capítulo 2, *The Enemy of my Enemy* (1081 — Toledo se rebelou e o Cid precisa comprar a ajuda do imã com quatro relíquias santas); capítulo 3, *The Exile of the Cid* (1082–1084 — o Cid está exilado e entra sozinho na cidade de Tahar); capítulo 4, *Black Guards* (1086–1089 — escoltar o rei Alfonso para casa enquanto se destroem os seis cais da Guarda Negra); capítulo 5, *King of Valencia* (1087–1094 — Denia não se pode segurar, então o Cid foge para o sul atravessando o Ebro rumo a Valência); capítulo 6, *Reconquista* (1094 — Ximena Díaz segura Valência enquanto o prodígio precisa ficar pronto antes que o cerco termine).
- **Troca de civilização**: esta campanha troca de civilização entre capítulos — espanhóis nos capítulos 1, 2, 5 e 6, sarracenos nos capítulos 3 e 4. Por isso os arquivos de mapa aceitam uma nova palavra-chave ``player_faction <civilização>``: o ``default_faction`` de ``campaign.txt`` vale para a campanha inteira, mas o ``player_faction`` do próprio mapa tem precedência naquele capítulo. O motor só tinha o valor padrão válido para toda a campanha e não conseguia expressar "trocar de civilização no meio do caminho".
- **Operadores de comparação nos gatilhos**: o interpretador de mapas avisava ``>=`` dentro de ``(var x >= 3)`` como se fosse um tipo de unidade desconhecido. Agora os operadores de comparação (``==`` ``!=`` ``<=`` ``>=`` ``<`` ``>``) são reconhecidos como operadores e não são mais reportados errado.
- **Arquivos acompanhantes**: um ``rules.txt`` próprio da campanha (o Cid, o Cid Campeador montado, o corpo do Cid, o castelo de Valência e as demais unidades ``npc_*``), ``campaign.txt``, ``ui/style.txt`` (nomes de lugares e pessoas) e ``ui*/tts.txt`` em **13 idiomas** (inglês, alemão, espanhol, francês, italiano, português do Brasil, polonês, tcheco, eslovaco, russo, ucraniano, bielorrusso, vietnamita e chinês).
- **Escopo**: ``mods/aoe2/single/El Cid/``, ``soundrts/game.py``, ``soundrts/world/world_map.py``, ``soundrts/tests/test_el_cid_campaign.py``.
- **Verificação**: o novo ``soundrts/tests/test_el_cid_campaign.py`` — capítulo por capítulo verifica que os mapas são interpretados, que o tamanho da grade está certo, que nenhum caminho dá a volta, que a contabilidade de objetivos (principais / secundários) é coerente, que a civilização do capítulo confere com o original de DE, que cada unidade ``npc_*`` tem nome em ``ui/style.txt`` (sem nome ela não pode ser nem selecionada nem mirada), que todo identificador de texto citado existe no arquivo inglês e nas 12 pastas localizadas, e que os identificadores do Cid não colidem com os das outras duas campanhas de AoE2.

**Corrigido: tecnologias exclusivas de uma civilização vazavam para as unidades de outras**

- **Problema**: o trebuchet britânico oferecia "Primeira Cruzada", uma tecnologia única siciliana. ``first_crusade`` é pesquisada pelo donjon siciliano, mas o donjon não é uma variante da tabela de raças de nenhuma civilização (os sicilianos o erguem pelo ``can_build`` do ``sicilian_villager``), então ``is_tech_researchable_by_player()`` pulava a verificação de raça e ia direto olhar ``donjon.can_research``. Isso autorizava a tecnologia a todas as 42 civilizações.
- **Correção**: a lógica de reserva agora verifica também que a civilização consegue **alcançar** aquele produtor: ou a tabela de raças mapeia o produtor para essa civilização, ou alguma unidade dela o lista em ``can_build``. Uma civilização que não consegue erguer um prédio nunca pode pesquisar o que esse prédio pesquisa.
- **Medido**: contra uma verdade de referência independente derivada dos dados do mod (tabela de raças + ``can_build`` + ``can_research``) para todas as 42 civilizações x 249 tecnologias: 207 divergências corrigidas, 0 novas. No nível do painel de atributos o filtro agora remove 11460 entradas vazadas e mostra 0 tecnologias que a civilização não pode pesquisar.
- **Escopo**: ``soundrts/attributes/utils.py``, ``soundrts/definitions.py``, ``soundrts/tests/test_can_use_tech_civ_filter.py``.

**Corrigido: o prólogo 0.txt não aparecia no menu de campanhas e a primeira missão não podia ser desbloqueada**

- **Problema**: o menu de campanhas de um jogador tinha três defeitos sobrepostos que tornavam impossível começar uma campanha. Primeiro, o laço do menu usava ``continue`` para pular todos os ``CutSceneChapter``, de modo que o prólogo 0.txt **não aparecia de todo** no menu e o jogador não tinha como tocá-lo. Segundo, o ramo "disponível agora" era código morto: o menu usava ``ch_idx <= bookmark`` para "concluído" e ``ch_idx == bookmark`` para "disponível agora", e ``chapters[0]`` era justamente o prólogo pulado — então "disponível agora" nunca casava com um capítulo de missão e a primeira missão ficava "bloqueada" para sempre. Terceiro, ``unlock_next()`` guardava o índice do capítulo recém-concluído, então o capítulo que você acabou de terminar aparecia como "disponível agora" e o verdadeiro seguinte caía depois do marcador como "bloqueado", e a campanha não podia avançar.
- **Correção**: o marcador passou a significar uma coisa só em todo lugar: "o índice do próximo capítulo jogável dentro de ``chapters``", igual ao caminho de campanhas cooperatives que já existia (``unlock_next_coop`` / ``_available_coop_chapters``): índice < marcador -> concluído, índice == marcador -> disponível agora, índice > marcador -> bloqueado. ``unlock_next()`` avança para o próximo capítulo jogável e pula capítulos de cinemateca (uma cinemateca não ocupa uma posição jogável). O prólogo 0.txt agora aparece e pode ser escolhido (cinematecas não contam para o marcador; são apenas um ponto de entrada).
- **Corrigido de passagem**: cinco vazamentos de descritor de arquivo na leitura/escrita de ``campaigns.ini`` — os objetos devolvidos por ``open()`` não eram fechados nem pelo ``configparser`` nem por nós, o que esgota descritores depressa no Windows e fazia o pytest transformar ``ResourceWarning`` em erro. Usar ``with`` também fica igual ao estilo ``encoding="utf-8"`` já usado em ``campaign_hero.py``.
- **Verificação**: o novo ``soundrts/tests/test_campaign_chapter_unlock.py`` — monta o menu real de campanhas e confere capítulo por capítulo. Num jogo novo 8800 (o prólogo) é escolhível e 1–6 estão todos "bloqueados"; depois de jogar 0.txt, 8800 fica "concluído", o capítulo 1 é escolhível e "continuar" aponta para o capítulo 1; depois de terminar o capítulo 1, o capítulo 1 fica "concluído", o capítulo 2 é escolhível e "continuar" avança para o capítulo 2. As seis campanhas (Joan of Arc, William Wallace, Raynor, nathan tech, crazyMod, sc_campaign) foram conferidas capítulo por capítulo, incluindo cinematecas no meio da campanha (nathan cap. 13) e capítulos de mapa aleatório (Raynor cap. 29).
- **Escopo**: ``soundrts/campaign.py``, ``soundrts/tests/test_campaign_chapter_unlock.py``.

**Corrigido: a tela de atributos anunciava "bônus de dano" para os bônus de precisão**

- **Problema**: o rótulo de uma linha ``*_vs`` na tela de atributos era adivinhado a partir do nome do atributo — "contém ``mdg`` ou ``rdg``?". ``rdg_hit_rate`` (precisão à distância) contém ``rdg`` claro, então seu rótulo era ``RDG_VS`` (``4406`` "bônus de dano à distância"): uma **precisão** era anunciada como **bônus de dano**. Na tela de atributos do trebuchet (``rdg_hit_rate_vs building 65``) o jogador ouvia "bônus de dano à distância contra edifício 65", quando o correto é "bônus de precisão à distância contra edifício 65".
- **Alcance real**: a adivinhação rotulava errado **todos** os atributos ``rdg_`` / ``mdg_`` cujo sentido não é o dano — precisão, esquiva, intervalo de ataque, alcance, acertos críticos, perfuração de armadura, dano de investida. Trinta rótulos eram anunciados todos como "bônus de dano corpo a corpo / à distância".
- **Correção**: o rótulo não é mais adivinhado. ``STAT_TTS_NAMES`` em ``soundrts/attributes/utils.py`` já continha o mapa autoritativo de cada atributo ``*_vs`` (``mdg_hit_rate_vs`` → ``MDG_COVER_VS``, ``rdg_hit_rate_vs`` → ``RDG_COVER_VS``, ...), e ``VsHandler._vs_msg_for_attr()`` agora consulta primeiro essa tabela, só recorrendo à antiga adivinhação para os atributos que a tabela não conhece.
- **Escopo**: ``soundrts/attributes/vs_handler.py``.
- **Verificação**: o novo ``soundrts/tests/test_vs_handler_hit_rate_labels.py`` — afirma que os rótulos ``*_vs`` de precisão e esquiva **não** são os de dano, que os rótulos de dano continuam iguais, que as variantes com ``_bonus`` continuam com a palavra "bônus", e monta o texto falado em chinês com o ``res/ui-zh/tts.txt`` real para confirmar que diz "precisão à distância" e não "dano à distância".

**Melhoria: a suíte de testes não depende mais da ordem de importação**

- **Problema**: ``soundrts/lib/resource.py`` constrói o singleton global ``res`` no momento da **importação**, e essa construção chama ``load_rules_and_ai()`` → ``rules.load(<regras base>)``. O objeto ``rules`` é um singleton de processo, então importar o módulo **substitui** as regras que outro módulo de teste tinha carregado. Quando essa importação era preguiçosa — dentro de uma fixture — ela podia chegar depois de uma fixture de escopo de módulo já ter instalado as regras do mod AoE2, e as tabelas do AoE2 eram silenciosamente substituídas pelas básicas: a classe ``scorpion`` sumia das regras e ``rules.get("scorpion", "can_use_tech")`` não devolvia nada.
- **Melhoria**: a pilha de recursos passa a ser importada no **momento da importação do conftest**, o que faz do carregamento das regras base um evento único que acontece durante a coleta, antes que qualquer fixture possa instalar regras de mod. A suíte agora é independente da ordem quanto a essa importação.
- **Escopo**: ``soundrts/tests/conftest.py``.

1.5.2.1
-------

**Alterado: o código de rede com rollback por instantâneas saiu; a partida volta ao lockstep determinístico**

- **Problema**: rollback é uma arquitetura pensada para os jogos de luta (e mais tarde para uns poucos jogos de estratégia em tempo real), e a medição neste projeto mostrou que ela custava mais do que o problema que resolvia. Medido contra um servidor real, clientes reais e sockets reais: a instantânea custa **48,4 ms por quadro** no mapa grande ``cw1`` -- 16% do orçamento de quadro de 300 ms ocupado de forma permanente --, enquanto em ``jl1`` custa apenas 1,95 ms por quadro; manter um histórico de 64 quadros custa 27 MB em ``jl1`` e **260 MB** em ``cw1``. E o problema que ela deveria resolver ("uma pausa longa ainda pode ser revertida") **não é alcançável** em ``cw1``: uma instantânea ocupa cerca de 4,1 MB, então uma janela de 256 quadros significa cerca de 1 GB de memória, e resimular uma pausa de 58 segundos (193 quadros) se extrapola para **10,9 segundos de travamento**. A profundidade do rollback não é um parâmetro livre: o tamanho do mapa a prende ao mesmo tempo pela memória e pela CPU.
- **Decisão**: voltar ao **lockstep determinístico** -- o servidor espera que todos os jogadores entreguem as ordens do turno e depois as transmite a todos. É assim que os jogos clássicos de estratégia em tempo real sempre jogaram (Age of Empires 1/2/4, StarCraft 1/2; veja as notas da 1.5.1.9). O preço de "esperar pelo jogador mais lento" não é tão grande quanto parece: o servidor escala o ``fpct`` conforme o ping, então um ping de 200 ms corresponde a um turno de 2 quadros (600 ms) e 300 ms ou mais a 3 quadros (900 ms). Com latência baixa o lockstep se disfarça bem.
- **Melhoria**: some todo o pacote ``soundrts/net/`` (``rollback.py``, ``snapshot.py``, ``session.py``, ``input_stream.py``, ``headless.py``), junto com a negociação de protocolo e os números de revisão (``negotiate_protocol``), o comando ``input``, o laço de previsão do cliente e rollback por instantâneas, e a opção ``use_rollback_netcode``. Os dados multijogador voltam para a barreira de ``Orders`` mais a transmissão de ``all_orders``. **Não há instantânea, nem janela de histórico, nem resimulação, então o estado "o mundo bifurcou e não pode ser revertido" não existe mais**: sob lockstep um cliente atrasado apenas desacelera todo mundo, ele nunca bifurca o mundo.
- **Mantido**: as três correções do formato de replay (uma linha por ordem, timestamps monotônicos e um leitor que ordena os registros por tempo e os guarda em um buffer) **são mantidas**: elas são independentes do protocolo e um replay com lockstep se beneficia igualmente. ``replay_read_line()`` distingue uma linha em branco do fim do arquivo, e uma ordem de várias linhas não mata mais o replay no meio. As notas da 1.5.1.9 e da 1.5.2.0 permanecem como o registro histórico do que cada versão lançou.
- **Escopo**: ``soundrts/net/`` (o pacote inteiro), ``soundrts/version.py``, ``soundrts/serverroom.py``, ``soundrts/serverclient.py``, ``soundrts/clientserver.py``, ``soundrts/clientservermenu.py``, ``soundrts/game.py``, ``soundrts/worldclient.py``, ``soundrts/clientgame/game_interface_base.py``, ``soundrts/clientgame/game_input_handler.py``, ``soundrts/config.py``.
- **Verificação de ponta a ponta**: o novo ``soundrts/tests/test_net_lockstep_end_to_end.py`` conduz o **servidor real** e os **clientes reais** por **sockets loopback reais**: os dois clientes entram com a linha ``<version> <login>`` e só, o anfitrião cria a sala, o convidado se registra, o anfitrião inicia a partida, os dois lados reconstroem seu mundo a partir dos bytes que o servidor enviou e depois respondem turno de comunicação após turno de comunicação, recebem ``all_orders`` e avançam a simulação. No fim ele verifica que os dois mundos têm o **mesmo resumo** (o resumo cobre os recursos de cada jogador e o id e a posição de cada unidade) — ou seja, que as duas simulações realmente coincidem. É o único teste que pode provar que esta intervenção não quebrou o formato da linha.

**Adicionado: um teste de regressão do protocolo para o lockstep**

- **Melhoria**: ``soundrts/tests/test_net_protocol.py`` agora cobre o caminho do lockstep puro: a linha de login continua sendo interpretada como ``<version> <login>``, e a barreira de ``Orders`` continua esperando as ordens de **todos** os jogadores antes de deixar o turno passar.
- **Escopo**: ``soundrts/tests/test_net_protocol.py``.

**Corrigido: a tela de atributos anunciava "bônus de dano" para os bônus de precisão**

- **Problema**: o rótulo de uma linha ``*_vs`` na tela de atributos era adivinhado a partir do nome do atributo — "contém ``mdg`` ou ``rdg``?". ``rdg_hit_rate`` (precisão à distância) contém ``rdg`` claro, então seu rótulo era ``RDG_VS`` (``4406`` "bônus de dano à distância"): uma **precisão** era anunciada como **bônus de dano**. Na tela de atributos do trebuchet (``rdg_hit_rate_vs building 65``) o jogador ouvia "bônus de dano à distância contra edifício 65", quando o correto é "bônus de precisão à distância contra edifício 65".
- **Alcance real**: a adivinhação rotulava errado **todos** os atributos ``rdg_`` / ``mdg_`` cujo sentido não é o dano — precisão, esquiva, intervalo de ataque, alcance, acertos críticos, perfuração de armadura, dano de investida. Trinta rótulos eram anunciados todos como "bônus de dano corpo a corpo / à distância".
- **Correção**: o rótulo não é mais adivinhado. ``STAT_TTS_NAMES`` em ``soundrts/attributes/utils.py`` já continha o mapa autoritativo de cada atributo ``*_vs`` (``mdg_hit_rate_vs`` → ``MDG_COVER_VS``, ``rdg_hit_rate_vs`` → ``RDG_COVER_VS``, ...), e ``VsHandler._vs_msg_for_attr()`` agora consulta primeiro essa tabela, só recorrendo à antiga adivinhação para os atributos que a tabela não conhece.
- **Escopo**: ``soundrts/attributes/vs_handler.py``.
- **Verificação**: novo ``soundrts/tests/test_vs_handler_hit_rate_labels.py`` — afirma que os rótulos ``*_vs`` de precisão e esquiva **não** são os de dano, que os rótulos de dano continuam iguais, que as variantes com ``_bonus`` continuam com a palavra "bônus", e monta o texto falado em chinês com o ``res/ui-zh/tts.txt`` real para confirmar que diz "precisão à distância" e não "dano à distância".

1.5.2.0
-------

**Corrigido: a partida travava para sempre quando um rollback voltava ao primeiro quadro**

- **Problema**: o código de rede com rollback tira uma instantânea do mundo a cada quadro e a restaura quando o servidor contradiz uma previsão. A instantânea do quadro 0 era tirada *antes* de a simulação ter rodado alguma vez, então alguns contadores ainda não existiam -- são criados sob demanda por ``World.update()``. A instantânea os capturava como ``None``, porque o recurso que ela usava (ler o atributo de classe) devolve ``None`` para um atributo que não existe nem na instância nem na classe.
- **A falha**: ao restaurar, esse ``None`` era gravado no dicionário da instância do mundo, que *sombreia* o atributo de classe e anula a inicialização sob demanda. O passo de simulação seguinte calculava então ``self.time - None`` e levantava ``TypeError: unsupported operand type(s) for -: 'int' and 'NoneType'``. A thread do mundo captura a exceção e apenas a registra, de modo que o mundo parou de avançar enquanto o cliente continuava rodando: **uma partida travada, sem nenhum erro mostrado ao jogador**. Os contadores afetados eram ``_last_full_terrain_update`` (a varredura periódica do terreno) e ``_last_perception_cleanup`` (a limpeza periódica da percepção).
- **Correção**: um atributo que falta não é mais capturado, de modo que depois da restauração a inicialização sob demanda simplesmente roda de novo, como num mundo novo. O lado da restauração também filtra os valores ``None``, então uma instantânea escrita por uma versão antiga não consegue mais envenenar o mundo. Além disso, os contadores de inicialização sob demanda têm agora padrões a nível de classe (``_last_full_terrain_update = 0``, ``_last_perception_cleanup = 0``, ``previous_previous_state``), de forma que a instantânea e a simulação concordam quanto ao valor deles.
- **Escopo**: ``soundrts/net/snapshot.py``, ``soundrts/world/world_core.py``.

**Corrigido: o cliente divergia dos outros jogadores sem avisar ninguém**

- **Problema**: o código de rede com rollback só pode rebobinar até onde alcança a sua janela de histórico (64 quadros, ou seja 19,2 s de tempo virtual). Um cliente que fica mais atrasado -- por exemplo porque ficou pausado com F10 por um bom tempo -- já não consegue voltar ao quadro sujo. O mundo dele passa a guardar uma previsão que o servidor acabou de contradizer, e esse mundo é *comprovadamente errado* pelo resto da partida.
- **O defeito**: o gerenciador de rollback já sinalizava isso (``unrecoverable_desync``) e fazia a contagem, mas **ninguém lia aquele sinal**. O cliente simplesmente continuava jogando com o mundo errado, divergindo em silêncio de todos os outros jogadores e do servidor. Nenhum erro, nenhum aviso, nada -- a partida simplesmente deixava de fazer sentido.
- **Correção**: o coordenador expõe o sinal, e a interface de jogo verifica-o antes de simular cada quadro. Quando ele dispara, o jogador é avisado do que aconteceu ("você ficou dessincronizado com o adversário: atraso demais para rebobinar, a partida foi encerrada"), as estatísticas são informadas junto (quantos rollbacks houve e qual foi o mais profundo), e a partida é encerrada em vez de continuar com um mundo sem sentido.
- **Escopo**: ``soundrts/worldclient.py``, ``soundrts/clientgame/game_interface_base.py``, ``soundrts/clientgame/game_input_handler.py``.

**Corrigido: a replay de uma partida com rollback não podia ser reproduzida**

- **Problema**: o escritor de replay gravava uma sequência de ordens de várias linhas como *uma única* linha física. Uma sequência de ordens pode conter várias ordens (uma ordem *control* mais a *order* que ela dispara, por exemplo), e gravá-las juntas deixava uma quebra de linha crua dentro do arquivo de replay. O leitor lê *linhas*, então encontrava uma linha de continuação sem tempo e sem índice do jogador, e ao analisá-la levantava ``ValueError: invalid literal for int() with base 10: 'order'``. A replay morria na primeira linha dessas.
- **Correção**: agora cada ordem ocupa sua própria linha física, cada uma com o seu próprio tempo e o seu próprio índice do jogador. Assim, uma replay de uma partida com rollback pode ser reproduzida do começo ao fim.
- **Escopo**: ``soundrts/worldclient.py``.

**Corrigido: a replay de uma partida com rollback travava no primeiro rollback**

- **Problema**: o escritor de replay marcava cada registro com o tempo do mundo. Um rollback rebobina o mundo e re-simula os quadros que rebobinou, então o tempo do mundo *volta* por um instante. Os timestamps da replay não eram, portanto, monotônicos -- um registro acabava escrito *depois* de outro mais tardio --, e o leitor, que esperava um timestamp exatamente igual ao tempo do mundo, travava no primeiro registro que voltava e nunca reproduzia o resto da replay.
- **Correção**: do lado da escrita, o timestamp passa a ser derivado do *número do quadro* (``frame * 300`` ms) em vez de ser lido do mundo. O número do quadro é monotônico por construção, então a replay também é. Do lado da leitura, o leitor aplica agora todos os registros cujo tempo é *anterior ou igual* ao tempo do mundo (em vez de esperar uma correspondência exata), mantém num buffer os que ainda não estão na hora, e aplica o arquivo inteiro em ordem cronológica -- assim um registro que volta é aplicado no momento certo em vez de ser perdido. Um registro cujo timestamp não seja múltiplo de 300 ms também não bloqueia mais os registros que vêm depois.
- **Compatibilidade com versões antigas**: as replays escritas pelo escritor antigo continuam a ser reproduzidas. As linhas de continuação são reconhecidas e transformadas de volta em ordens do mesmo jogador no mesmo instante, e o novo ``replay_read_line()`` distingue uma linha vazia do fim do arquivo.
- **Escopo**: ``soundrts/worldclient.py``, ``soundrts/game.py``.

**Adicionado: testes de regressão para esta versão**

- **Escopo**: ``soundrts/tests/test_rollback_defects_regression.py``.


1.5.1.9
-------

**Adicionado: o código de rede com rollback -- a partida não espera mais pelo jogador mais lento**

- **Problema**: o protocolo lockstep legado faz o servidor esperar por *todos* os jogadores antes de difundir um turno. Com uma conexão lenta a partida inteira trava esperando pelo mais lento, mesmo que esse jogador não esteja fazendo nada de interessante.
- **Melhoria**: um novo protocolo com autoridade do anfitrião. O servidor não simula mais o mundo: ele carimba cada input recebido com um identificador de quadro autoritativo e o difunde imediatamente. O cliente aplica na hora as próprias ordens e *prevê* os inputs dos demais jogadores; quando o servidor confirma um input que contradiz a previsão, o cliente restaura a instantânea do primeiro quadro divergente e re-simula até o presente. A barreira de esperar pelo mais lento desaparece.
- **Padrão**: o protocolo de rollback passou a ser o padrão. Ele pode ser desligado no arquivo de configuração (``use_rollback_netcode = 0``).
- **Os dois protocolos continuam coexistindo**: um cliente que não anuncia o protocolo de rollback joga o lockstep legado, e o servidor volta ao lockstep quando os jogadores de uma partida não falam todos rollback -- assim um cliente antigo ainda pode jogar contra um anfitrião novo.
- **Verificado em sockets reais**: toda a cadeia -- um socket TCP real, o servidor real, o formato de fio real, dois clientes simulando ao mesmo tempo -- é exercitada por ``soundrts/tests/test_net_rollback_live.py``, com quatro cenários: convergência de linha de base (idêntico bit a bit, zero rollbacks), latência alta (o cliente prevê, volta, re-simula e mesmo assim converge), uma desconexão no meio da partida (o sobrevivente continua consistente com uma partida de referência em que ninguém saiu) e um espectador entrando no meio da partida.
- **Escopo**: ``soundrts/net/input_stream.py``, ``soundrts/net/rollback.py``, ``soundrts/net/session.py``, ``soundrts/net/headless.py``, ``soundrts/serverroom.py``, ``soundrts/worldclient.py``, ``soundrts/game.py``, ``soundrts/config.py``, ``soundrts/version.py``.

**Adicionado: onde a arquitetura de rollback está dentro do gênero**

- **Contexto**: os jogos clássicos de estratégia em tempo real (Age of Empires 1/2/4, StarCraft 1/2) sempre usaram o lockstep determinístico: cada cliente executa por conta própria a simulação completa e pela rede viajam apenas as ordens, ao custo de que qualquer engasgo de rede faz a partida inteira esperar pela conexão mais lenta. O rollback vem do gênero de luta (a família GGPO) e só chegou à estratégia em tempo real nos últimos anos: Mushroom Wars 2, lançado em 2016, já usava um híbrido de lockstep e rollback, e Stormgate habilitou o rollback em sua alpha fechada em outubro de 2023, sendo amplamente relatado como o primeiro jogo de estratégia em tempo real a fazê-lo.
- **Este projeto**: a partir da 1.5.1.9, SoundRTS usa uma arquitetura com autoridade do anfitrião, previsão do cliente e rollback por instantâneas, que é a mesma linha técnica desses dois jogos. Os títulos clássicos só podem comparar checksums e expulsar o jogador cuja simulação divergiu; sob uma arquitetura de rollback o servidor tem a autoridade, então pode reparar a divergência automaticamente dentro da janela de histórico, e quando a divergência é antiga demais para ser reparada ele avisa e encerra a partida de forma limpa, em vez de deixar para trás um mundo que bifurca em silêncio.
- **A janela de histórico**: o rollback precisa manter um trecho de instantâneas do mundo ao qual possa voltar -- um conceito que simplesmente não existe no lockstep, porque lá um cliente atrasado nunca se desincroniza, ele apenas desacelera todo mundo. A janela deste projeto é de 64 quadros de 300 milissegundos cada, ou seja, 19,2 segundos de tempo de jogo; um cliente que fica atrás dentro dessa janela é revertido e re-simulado em silêncio, e o jogador nunca percebe.
- **Escopo**: apenas documentação, nenhuma alteração de código.

**Adicionado: as instantâneas em camadas do mundo e o resumo forte**

- **Problema**: o código de rede com rollback precisa rebobinar a simulação até um quadro arbitrário e reproduzi-lo, o que exige capturar e restaurar exatamente todo o estado mutável do mundo -- e uma maneira de *provar* que uma restauração reproduziu o estado de forma exata.
- **Melhoria**: ``soundrts/net/snapshot.py`` captura o mundo em camadas -- L0 os escalares e o estado do RNG, L1 o estado dos jogadores, L2 os ``__dict__`` das entidades quentes mais cópias dos contêineres em que vivem, L3 as mudanças de estrutura, L4 os mapas de colisão e o estado dos fechamentos de eventos agendados. A restauração é o inverso exato, e ``strong_digest()`` faz o hash do resultado (recursos, população, melhorias e o id / posição / ângulo / pontos de vida de cada unidade, além do estado do RNG -- não é um hash raso), de modo que um mundo restaurado pode ser comparado com um recém-simulado. Os testes afirmam igualdade bit a bit após uma ida e volta.
- **Escopo**: ``soundrts/net/snapshot.py``.

**Adicionado: a negociação de protocolo e as revisões de protocolo**

- **Problema**: até agora a única coisa que um cliente anunciava era o *nome* do protocolo, então não havia como distinguir "um cliente que fala o mesmo código de rede" de "um cliente que fala o mesmo código de rede mas uma versão diferente dele". O segundo caso é o perigoso: os dois lados discordariam sobre o que é um quadro, ou sobre a ordem em que os inputs são aplicados, e a partida se corromperia em silêncio -- sem erro, apenas um mundo que vai se separando aos poucos.
- **Melhoria**: foi adicionada uma *revisão* ao lado do nome do protocolo. O cliente anuncia ``<protocolo>/<revisão>`` na linha de login, e o servidor anuncia o protocolo negociado antes de ``start_game`` e antes de ``start_spectating``. ``negotiate_protocol()`` usa o protocolo de rollback somente quando todos os jogadores o falam *e* todos declaram a mesma revisão dele; uma divergência volta ao lockstep, que todo mundo entende, e é registrado. Um nome de protocolo isolado continua sendo aceito e significa revisão 1, então um cliente antigo continua funcionando sem mudanças.
- **Escopo**: ``soundrts/version.py``, ``soundrts/serverroom.py``, ``soundrts/servermain.py``, ``soundrts/clientservermenu.py``, ``soundrts/clientserver.py``.

**Adicionado: o modo espectador ao vivo sob o protocolo de rollback**

- **Problema**: sob lockstep, um espectador reconstruía a partida reproduzindo os turnos de comunicação que o servidor guardara em seu histórico de ordens. Sob o protocolo de rollback não há turnos de comunicação: a partida é uma sequência de quadros, cada um com um conjunto de inputs por jogador, então um espectador não tinha nada para reproduzir.
- **Melhoria**: o servidor envia todo o histórico de inputs a um espectador que entra em uma partida com rollback e continua difundindo os inputs ao vivo para os espectadores -- sem isso, um espectador congelaria no quadro em que havia alcançado. A sessão de espectador (``SpectatorSession``) não prevê e não dá passos especulativos: ela espera pelos inputs autoritativos do quadro que está prestes a reproduzir e então os aplica.
- **Escopo**: ``soundrts/net/session.py``, ``soundrts/serverroom.py``, ``soundrts/worldclient.py``, ``soundrts/game.py``, ``soundrts/tests/test_net_rollback_spectator.py``.

**Corrigido: o cliente divergia do servidor depois que alguém saía**

- **Problema**: três defeitos relacionados faziam o cliente divergir do servidor -- e de todos os espectadores -- depois que um jogador saía ou depois que um espectador entrava na partida. Nenhum erro era levantado: os mundos simplesmente deixavam de coincidir.
- **Melhoria**: quatro mudanças. O servidor não difunde mais um input *vazio* para os quadros que o desistente já havia respondido, porque um input assim contradiz o registro autoritativo daquele quadro. O desistente passa para uma lista de "partiu" e permanece no vetor de inputs dos quadros que respondeu, assim re-simular esses quadros não aplica uma ordem a menos do que o servidor aplicou. Uma retransmissão já não pode sobrescrever o input de um quadro: agora vence a *primeira* confirmação, mesmo que uma cópia posterior seja diferente; uma cópia que difere só pode vir de uma fonte que discorda do registro autoritativo (por exemplo o input vazio sintetizado quando alguém sai), e aceitá-la corromperia o quadro em silêncio. E o servidor agora envia ao espectador também os quadros respondidos pela metade, em vez de descartar os inputs que chegaram antes de o espectador entrar e que nunca mais seriam enviados.
- **Escopo**: ``soundrts/net/input_stream.py``, ``soundrts/net/rollback.py``, ``soundrts/serverroom.py``.

**Corrigido: "erro durante a conexão com o servidor" quando o anfitrião criava uma partida**

- **Problema**: ``soundrts/clientservermenu.py`` fazia ``from ..version import ...``. Esse arquivo está diretamente no pacote ``soundrts``, então ``..`` significa "um nível acima de soundrts" -- que não existe. O import está dentro de uma função, então só era avaliado quando o servidor de fato enviava a linha "protocol", o que acontece quando um anfitrião cria uma partida. O cliente então morria com ``ImportError: attempted relative import beyond top-level package`` e o menu relatava "erro durante a conexão com o servidor".
- **Melhoria**: o mesmo erro existia em outros quatro lugares, todos bombas de execução latentes (``soundrts/worldaction.py``, ``soundrts/attributes/key_bindings.py``, ``soundrts/worldunit/world_status_update.py``). Todos foram reparados, e um novo teste percorre o pacote inteiro com a AST e falha diante de qualquer import relativo que suba acima do pacote em que vive, de modo que essa classe de defeito não pode voltar.
- **Escopo**: ``soundrts/clientservermenu.py``, ``soundrts/worldaction.py``, ``soundrts/attributes/key_bindings.py``, ``soundrts/worldunit/world_status_update.py``, ``soundrts/tests/test_net_protocol.py``.

**Corrigido: o arquivo de texto do mapa nunca era fechado**

- **Problema**: ``_load_from_text_file`` mantinha o objeto de arquivo vivo depois de lê-lo, vazando um ``ResourceWarning`` a cada carregamento de mapa.
- **Melhoria**: passa a usar um gerenciador de contexto, de modo que o identificador é fechado assim que o mapa é analisado. Isso importa mais do que de costume agora: o teste de rede multicliente sem interface carrega o mapa repetidamente e os identificadores vazados se acumulavam.
- **Escopo**: ``soundrts/mapfile.py``.

**Corrigido: o teste de atalhos dependia do teclado da máquina**

- **Problema**: ``key_event_to_binding_string()`` pergunta ao Windows qual tecla *física* de shift está pressionada, para conseguir distinguir LSHIFT de RSHIFT -- os atalhos em camadas precisam dessa distinção. O teste afirmava o "CTRL SHIFT d" genérico, então só passava quando por acaso nenhuma das teclas de shift estava pressionada naquele instante. Em um terminal, onde o texto é selecionado com shift quase sempre, isso era uma moeda de cara ou coroa: o mesmo commit saía verde numa execução e vermelho na seguinte.
- **Melhoria**: o teste agora neutraliza a consulta da tecla física, de modo que verifica a *lógica* e não o estado da máquina em que roda.
- **Escopo**: ``soundrts/tests/test_hotkey_editor.py``.

**Adicionado: a IA mantém vários edifícios de produção ocupados ao mesmo tempo**

- **Problema**: a IA treinava seu exército por uma *única* fábrica: a primeira que pudesse construir a unidade recebia o pedido, e todas as outras ficavam ociosas. Com dois quartéis isso significava desperdiçar metade da capacidade produtiva, e o exército crescia à metade da velocidade que o jogador espera.
- **Melhoria**: ``_maintain_multi_queue_production()`` abre uma segunda, terceira, ... fila, uma por edifício de produção próprio, para as dificuldades às quais isso é permitido. É deliberadamente guiado pelas regras: os edifícios são localizados por ``effective_can_train`` e não por nome de tipo, de modo que um quartel de AoE2, uma fábrica de StarCraft e uma garagem de CrazyMod são tratados igualmente; as unidades são as que o *plano* pede e a cota do plano é respeitada, então a IA nunca constrói mais do que a ordem de construção queria; o custo vem das regras, então a economia do próprio mod é respeitada; e o tipo é comparado por ``equivalent()``, porque um mod pode chamar seu soldado de ``militia`` enquanto o edifício lista a pele da civilização. O edifício menos carregado recebe o próximo pedido, de modo que a produção fica equilibrada em vez de bater sempre na primeira fábrica.
- **Graduação por dificuldade**: ``beginner`` / ``timers`` mantêm uma única fila (comportamento inalterado), ``intermediate`` pode abrir uma fila extra, ``advanced`` duas, ``expert`` três, ``nightmare`` quatro.
- **Escopo**: ``soundrts/worldplayercomputer.py``, ``soundrts/world_ai_economy.py``, ``soundrts/tests/test_ai_economy_scheduling.py``.

**Adicionado: a IA espalha seus trabalhadores pelas fontes de comida**

- **Problema**: todo camponês parado no mesmo quadrado era enviado ao *mesmo* alvo de coleta, de modo que toda a economia rodava sobre um único campo enquanto o pomar ao lado ficava vazio.
- **Melhoria**: duas mudanças. O alvo de coleta passa a ser memorizado por *trabalhador* e não por quadrado (a *varredura* de candidatos continua compartilhada entre os trabalhadores de um turno, então espalhar os trabalhadores custa uma escolha barata cada um em vez de uma varredura completa cada um). E o equilíbrio de carga passa a acontecer no nível da *seleção*: os candidatos são agrupados por sua carga atual, apenas o grupo menos carregado é considerado, e o alvo mais próximo desse grupo é escolhido. O primeiro trabalhador vai para a fonte mais próxima; o segundo vê que já tem alguém lá e vai para a próxima. A carga é contada com o contador genérico de unidades do motor, então funciona para qualquer mod.
- **Graduação por dificuldade**: ``beginner`` / ``timers`` mantêm os trabalhadores amontoados (uma IA fácil deve ser fácil de bater), ``intermediate`` os espalha pelas fontes do recurso que está faltando, ``advanced`` e acima os espalha por todas as fontes, incluindo a segunda melhor.
- **Escopo**: ``soundrts/worldplayercomputer.py``, ``soundrts/world_ai_economy.py``, ``soundrts/tests/test_ai_economy_scheduling.py``, ``soundrts/tests/test_ai_gather_target_determinism.py``.

**Adicionado: a IA gerencia automaticamente o número de bases principais**

- **Problema**: a IA só abria bases principais extras quando o ``ai.txt`` dizia "expand N". A maioria dos mapas nunca diz isso, então a IA ficava com uma base até travar.
- **Melhoria**: ``_maintain_expansions()`` agora tem duas fontes para o número alvo. O "expand N" do ``ai.txt`` ainda ganha quando está presente; caso contrário ``_automatic_base_target()`` decide, a partir do nível de dificuldade (``expansion_headroom()``: uma IA iniciante nunca se expande sozinha, uma especialista pode abrir três bases extras), da pressão populacional (a moradia precisa estar 75 % cheia) e do atributo de regras da própria base ``ai_base_worth_expanding``, de modo que um mod pode proibir a expansão de uma base específica. Duas salvaguardas evitam que a expansão automática estrague a ordem de construção: o custo da base precisa ser paga, e a madeira que o plano está poupando para o próximo edifício não é gasta na base. Tudo é guiado pelas regras: o tipo de base é localizado pelo trabalhador principal, de modo que um mod com um incubador ou um centro de comando funciona do mesmo jeito.
- **Escopo**: ``soundrts/worldplayercomputer.py``, ``soundrts/world_ai_economy.py``, ``soundrts/tests/test_ai_economy_scheduling.py``.

**Adicionado: um módulo de política econômica da IA guiado pelas regras**

- **Mudança**: ``soundrts/world_ai_economy.py`` é uma camada de política agnóstica de mod para o jogador computador. Ela contém os auxiliares de graduação por dificuldade (``balancing_tier``, ``balances_workers``, ``balances_strictly``), a política de expansão de bases (``expansion_headroom()``, ``population_is_pressured()``, ``expansion_is_worthwhile()``), os auxiliares de introspecção de regras (``read_bool_attr`` / ``read_int_attr``, que leem atributos ``ai_*`` customizados de uma classe de regras sem inundar a saída de depuração, mais ``base_supplies()`` e ``base_is_worth_expanding()``) e a política de múltiplas filas (``multi_queue_limit()``, ``production_queue_depth()``, ``can_queue_on_host()``, ``balanced_production_key()``, ``extra_queue_budget()``).
- **Agnóstico de mod**: nada aqui referencia qualquer unidade ou edifício pelo nome; toda capacidade é derivada das regras carregadas, então a mesma política serve para AoE2, StarCraft, CrazyMod, orc, wuxia e prismalab.
- **Escopo**: ``soundrts/world_ai_economy.py``.

**Corrigido: a verificação de pressão populacional nunca disparava**

- **Problema**: a expansão automática de bases comparava a moradia da IA com ``world.population_limit``. Esse limite é o teto *global* compartilhado por todos os jogadores (o mapa cw1 de AoE2 usa 1999), então a moradia própria da IA -- 140 vagas no cw1 -- ficava sempre bem abaixo de 75 % dele e a expansão nunca era disparada.
- **Melhoria**: a moradia do jogador é ``player.population`` (o que seus edifícios fornecem) e ``player.used_population`` (o que suas unidades consomem), então ``population_is_pressured()`` agora recebe esses dois números e relata pressão quando a folga acaba. O limite do mundo deixa de ser usado de propósito: ele não diz nada sobre a moradia da própria IA.
- **Escopo**: ``soundrts/world_ai_economy.py``, ``soundrts/worldplayercomputer.py``.

**Corrigido: o limite de múltiplas filas contava o total em vez das filas extras**

- **Problema**: ``multi_queue_limit()`` está documentado como o número de filas de produção *extras* que uma dificuldade pode abrir, mas ``extra_queue_budget()`` subtraía um do limite como se fosse um *total*. E o chamador em ``_maintain_multi_queue_production()`` subtraía de novo os anfitriões já ocupados, de modo que uma IA intermediária (limite 1) nunca podia abrir uma segunda fila: a fila do caminho normal do plano já consumia o orçamento inteiro.
- **Melhoria**: o limite conta agora diretamente as filas extras, e o orçamento é ``min(limite, anfitriões_livres)``. Uma IA intermediária já pode abrir uma fila extra assim que possui um segundo edifício de produção, que é o que a tabela de política promete.
- **Escopo**: ``soundrts/world_ai_economy.py``, ``soundrts/worldplayercomputer.py``.

**Corrigido: o computador nunca atacava quando nunca tinha visto o inimigo**

- **Problema**: em ``res/multi/jl1.txt`` o computador intermediário atacava aos ~8 min quando seus camponeses exploravam, mas só aos ~13-15 min quando não exploravam. Não era aleatoriedade: ``constant_attacks 1`` faz a IA atacar ``_enemy_presence`` a cada tick, e essa lista só contém os quadrados onde a IA *viu* um inimigo. Sem batedor a lista ficava vazia, ``_eventually_attack([])`` atribuía todo o exército à guarda de casa, e o exército ficava ocioso na base até algo entrar na linha de visão dele.
- **Melhoria**: ``_blind_attack_targets`` agora recorre aos quadrados de partida inimigos, de modo que um exército que não vê o inimigo sai procurá-lo. Os quadrados são resolvidos por *jogador* (``Player._map_start_square``) e não por vaga de partida, porque ``world.players_starts`` e ``world.players`` não batem depois que ``random_starts`` os embaralhou, e apenas jogadores hostis são considerados, então a IA nunca marcha para a cidade de um aliado. ``_ensure_housing`` agora também pede aos trabalhadores os recursos que faltam a uma casa: a IA antes pagava o quartel e depois não conseguia comprar nem o próximo camponês nem a próxima casa, deixando a população travada por minutos sem que nada acontecesse.
- **É isto que produzia a faixa de ~13-15 min**: medido no jl1 desativando esta correção e a seguinte uma de cada vez, desativar esta traz de volta a diferença entre "explorando" e "não explorando" para 3-7 minutos, enquanto com ela a diferença fica abaixo de um minuto.
- **Escopo**: ``soundrts/worldplayercomputer.py``, ``soundrts/worldplayerbase/base.py``, ``soundrts/tests/test_ai_jl1_blind_attack.py``, ``soundrts/tests/test_ai_jl1_attack_attribution.py``.

**Corrigido: o plano de abertura da IA era sorteado de novo conforme ela explorava ou não**

- **Problema**: ``goto_random`` sorteava seu ramo do ``world.random`` -- o fluxo de simulação *compartilhado*. Quantos números esse fluxo já tinha consumido quando o sorteio acontecia dependia do que a IA tinha feito nos segundos anteriores: um camponês enviado para ``auto_explore`` gasta dois números a mais (medido: exatamente dois nas 20 sementes), o que desloca o fluxo compartilhado exatamente duas posições e faz a IA escolher um ramo de abertura *diferente* -- ``very_early_rush`` (3 camponeses + 1 pé de infantaria), ``early_rush`` (4 + 5 pés de infantaria), ``rush`` (9 + 5 pés de infantaria) ou ``phase2`` (9 camponeses + 15 arqueiros). Cada ramo precisa de um exército diferente antes de poder completar sua linha ``attack``, então explorar ou não explorava mudava bastante como a IA abria: uma decisão sem relação não deveria decidir a abertura.
- **Melhoria**: o ramo passa a ser sorteado do fluxo próprio da IA, com semente derivada da semente da partida e da identidade do jogador, de modo que não depende nem da decisão de explorar nem de mais nada que a simulação tenha feito antes. O fluxo é guardado como um inteiro simples (e não como um objeto ``random.Random``) para que a máquina de instantâneas de rollback, que captura os atributos do jogador por valor, possa rebobiná-lo corretamente. Medido no jl1 com 20 sementes, o ramo de abertura agora é idêntico com e sem exploração em 20/20 casos (antes eram 5/20).
- **É um problema distinto do anterior**: o sorteio em si seguia a regra e nunca foi um defeito; o defeito era que o *momento* do sorteio era deslocado por uma decisão sem relação. Medido com o ramo de abertura fixado, explorar ou não desloca o primeiro ataque em menos de um minuto -- então este item sozinho **não** foi o que produziu a faixa de ~13-15 min. Essa faixa vem do recuo às cegas do item anterior.
- **Escopo**: ``soundrts/worldplayercomputer.py``, ``soundrts/tests/test_ai_plan_rng_decoupled.py``, ``soundrts/tests/test_ai_jl1_attack_attribution.py``.

**Adicionado: dois benchmarks sem interface**

- **Mudança**: ``bench_ai_features.py`` executa uma partida real sem interface (driver SDL dummy, sem janela de jogo) e mede o que os três novos recursos da IA realmente fazem: quantos pedidos de fila extra são feitos e como ficam distribuídos pelos edifícios de produção; quantos alvos de coleta os trabalhadores usam e qual é o maior; e o número de bases principais ao longo do tempo. ``--ab`` executa a mesma IA duas vezes, uma com as múltiplas filas desligadas, para medir o que as múltiplas filas valem. ``bench_jl1_sweep.py`` percorre as sementes de ``res/multi/jl1.txt`` e informa em que minuto a IA intermediária leva seu exército para fora da base pela primeira vez, com e sem seus camponeses explorando; ``--old-rng`` restaura o comportamento anterior à correção para poder reproduzir o defeito quando quiser, ``--seed-list`` reproduz uma lista explícita de sementes e ``--force-branch`` fixa o ramo de abertura (``very_early_rush`` / ``early_rush`` / ``rush`` / ``phase2``) para responder à pergunta "o próprio ramo é a causa principal do atraso?".
- **Escopo**: ``bench_ai_features.py``, ``bench_jl1_sweep.py``.

**Adicionado: o documento de arquitetura do código de rede com rollback**

- **Mudança**: ``_NET_ROLLBACK_PLAN.md`` registra os custos de instantânea medidos que justificaram o projeto em camadas, o plano de instantâneas em camadas, a estratégia de compatibilidade, o divisão por fases e a lista de riscos.
- **Escopo**: ``_NET_ROLLBACK_PLAN.md``.

**Adicionado: testes de regressão para esta versão**

- **Escopo**: ``soundrts/tests/test_net_protocol.py``, ``soundrts/tests/test_net_input_stream_server.py``, ``soundrts/tests/test_net_rollback.py``, ``soundrts/tests/test_net_rollback_session.py``, ``soundrts/tests/test_net_rollback_spectator.py``, ``soundrts/tests/test_net_rollback_wiring.py``, ``soundrts/tests/test_net_rollback_live.py``, ``soundrts/tests/test_ai_economy_scheduling.py``, ``soundrts/tests/test_ai_jl1_blind_attack.py``, ``soundrts/tests/test_ai_plan_rng_decoupled.py``, ``soundrts/tests/test_ai_jl1_attack_attribution.py``.

1.5.1.8
-------

**Corrigido: unidades de cerco não mostravam "desdobrando" durante um ataque forçado**

- **Problema**: com um trebuchet, um ataque forçado (``ctrl`` + backspace) primeiro desdobra a unidade e depois atira, mas a interface nunca mencionava o desdobramento: nem "desdobrando" nem qualquer estado na barra de progresso. Só ao clicar em "desdobrar" no menu de comandos essa informação aparecia.
- **Causa**: clicar em "desdobrar" enfileira uma ordem ``unpack``, então a interface sabe que a unidade está se desdobrando ao ler a fila de ordens. O desdobramento automático do ataque forçado acontece dentro de ``soundrts/combat/attack_action.py`` (``ensure_unpacked``); a fila de ordens só contém o ataque, então a interface não tinha como saber.
- **Corrigido**: a interface agora lê diretamente o estado de cerco da unidade (``_siege_mode``), de modo que a unidade mostra e anuncia **desdobrando** (``siege_unpacking``) tanto se a transição foi iniciada por uma ordem manual quanto por um ataque. Três pontos de exibição foram conectados: o resumo falado de ordens (``orders_txt``), a linha de status do painel de seleção no canto inferior esquerdo e a linha de "estados especiais" da tela de atributos.
- **Sem incomodar**: o estado é anunciado **apenas quando o jogador consulta a unidade** (por exemplo, ao controlar um trebuchet com a tecla de atalho se ouve "você controla o trebuchet 1 em a1, desdobrando"). O dobramento e o desdobramento não anunciam mais nada sozinhos ao começar, e sua conclusão não diz mais "dobrado" / "desdobrado".
- **Sem duplicatas**: quando a fila de ordens já contém a ordem pack / unpack correspondente, "dobrando" / "desdobrando" não é mais seguido de um repetido "dobrar" / "desdobrar".
- **Escopo**: ``soundrts/clientgameentity/base.py``, ``soundrts/clientgameentity/properties.py``, ``soundrts/clientgameentity/events.py``, ``soundrts/clientgame/game_hud.py``, ``soundrts/attributes/unit_detail.py``, ``soundrts/tests/test_siege_forced_attack_unpack_status.py``.

**Adicionado: a velocidade de coleta da tela de atributos acompanha as tecnologias**

- **Problema**: as tecnologias do acampamento de mineração e do serraria (Gold Mining, Stone Mining, Double Bit Axe, etc. do mod de AoE2) funcionavam mesmo, mas a tela de atributos do aldeão sempre mostrava o valor estático do arquivo de regras. Pesquisar Gold Mining realmente deixa o aldeão ~15% mais rápido em extrair ouro, mesmo assim a tela continuava anunciando 0,38 por segundo, então o jogador não conseguia saber se a tecnologia surtia efeito.
- **Melhoria**: a tela de atributos agora mostra a velocidade de coleta **efetiva**. Depois de Gold Mining a linha da mina de ouro passa a 0,44 por segundo, depois de Double Bit Axe a linha da madeira passa a 0,47 por segundo; sem tecnologia o valor original continua aparecendo. A simulação ao vivo e a tela de atributos agora compartilham uma única implementação de resolução de bônus (``soundrts/gather_rate.py``), então a tela não pode mais divergir da velocidade real. O anúncio por atalho também informa a velocidade efetiva.
- **Também corrigido**: bônus de coleta escritos com um **nome de recurso** (``gold`` / ``wood`` / ``food`` / ``stone``) nunca surtiam efeito: o motor só procurava o bônus por slot de recurso (``resource1``) e por tipo de depósito (``goldmine``). Por isso os etiopes com "50% mais rápido o ouro a partir da Era dos Castelos", os romanos com "5% mais rápido em tudo" e os sicilianos com "23% mais rápido a comida" não iam parar a lugar nenhum. Agora esses bônus funcionam.
- **Guiado por regras**: o motor não embute mais os nomes dos recursos. Um arquivo de regras declara como se chamam seus recursos com ``parameters resource_names resource1 gold resource2 wood resource3 food resource4 stone``, e o motor resolve a partir dessa declaração. **Ambas** as formas são aceitas: o **slot de recurso** (``gather_time_resource1``) para um recurso inteiro (as tecnologias do acampamento de mineração e da serraria, o bônus romano de tudo) e o **tipo de depósito** (``gather_time_goldmine``) para um depósito específico (o bônus de pastor dos britânicos). As tecnologias de mineração e serraria do mod AoE2 passaram a usar o slot de recurso, de modo que não nomeiam mais um único tipo de depósito.
- **Corrigido: a tela de atributos não concordava com a simulação**: os bônus eram procurados em duas ordens diferentes — a simulação consultava primeiro o slot de recurso e a tela de atributos primeiro o tipo de depósito. Com o "5% mais rápido em tudo" dos romanos (``gather_time_resource1``) e a tecnologia do acampamento de mineração (``gather_time_resource1 -13%``) ativos ao mesmo tempo, cada lado escolhia um bônus **diferente**, então a tela anunciava uma velocidade que o aldeão nunca alcançava. Agora ambos compartilham uma única ordem: **vence a chave mais específica** (tipo de depósito → slot de recurso → nome do recurso → ``all``).
- **Corrigido: um bônus de tecnologia e um bônus de fase de civilização podiam se apagar mutuamente**: ambos eram guardados num único dict plano, então a tecnologia do acampamento de mineração (``gather_time_resource1``) e o "50% mais rápido em ouro a partir da idade do castelo" dos etiopes (``gather_time_resource1``) escreviam a mesma chave, e o aplicado por último apagava silenciosamente o outro: a tecnologia de mineração de ouro de um etiope simplesmente deixava de funcionar na idade do castelo. Agora as duas fontes são guardadas separadamente e **ambas se aplicam**: os percentuais se multiplicam (um -13% da tecnologia mais um -50% da civilização dá -56,5% do tempo). Cada fonte continua escolhendo a sua própria chave mais específica, então uma chave estreita (``goldmine``) já não oculta uma larga (``resource1``) da outra fonte.
- **Escopo**: ``soundrts/gather_rate.py``, ``soundrts/worldunit/worldworker.py``, ``soundrts/attributes/gather_rate_display.py``, ``soundrts/attributes/gather_handler.py``, ``soundrts/worldmarket.py``, ``soundrts/definitions.py``, ``soundrts/worldphase.py``, ``soundrts/worldupgrade/attribute_effects.py``, ``mods/aoe2/rules.txt``, ``res/rules.txt``, ``soundrts/tests/test_gather_rate_dynamic_attributes.py``.

**Adicionado: atacar quebra a furtividade (no estilo AoE3)**

- **Problema**: o motor não tinha nenhuma forma de obrigar uma unidade oculta a se denunciar. Uma unidade invisível ou camuflada podia atacar indefinidamente sem nunca ser detectada, de modo que a furtividade era sempre melhor do que ser uma unidade visível com os mesmos atributos.
- **Melhoria**: dois novos campos de regras e o suporte correspondente no motor. ``reveal_stealth_on_attack 1`` (int, 0 por padrão) faz com que uma unidade oculta se revele ao atacar, e ``stealth_reveal_time N`` (segundos com escala de precisão, 3 por padrão) informa por quanto tempo ela permanece exposta (``0`` = para sempre). A revelação é disparada por ataques corpo a corpo, à distância e de carga, e atacar de novo enquanto exposta renova o temporizador. Enquanto a janela está aberta, os ``is_invisible`` / ``is_cloaked`` / ``is_cloakable`` da unidade são sobrescritos no nível da instância, de modo que ela é visível para todos e um ocultador próximo não pode escondê-la de novo; quando a janela fecha, o estado natural é restaurado. Este é o comportamento do espião / ninja / predador de onça do Age of Empires III.
- **Escopo**: ``soundrts/definitions.py``, ``soundrts/worldentity.py``, ``soundrts/world/world_game.py``, ``soundrts/combat/attack_action.py``, ``soundrts/combat/damage_effects.py``, ``soundrts/tests/test_stealth_reveal_on_attack.py``.

**Adicionado: o Cavaleiro Não-Morto, uma unidade que se expõe ao atacar**

- **Problema**: o jogo base não tinha nenhuma unidade que demonstrasse o novo mecanismo, então o recurso nunca podia ser visto em ação.
- **Melhoria**: um novo ``undead_knight`` em ``res/rules.txt``: um cavaleiro invisível da era imperial treinado pelo necrópole (20 de comida / 20 de ouro, 55 de vida, 8 de dano corpo a corpo). Ele é invisível enquanto descansa e fica exposto por 3 segundos após cada ataque, de modo que pode golpear das sombras mas precisa se retrair antes do próximo. Recebeu a definição de estilo e o título TTS nos 13 idiomas.
- **Escopo**: ``res/rules.txt``, ``res/ui/style.txt``, ``res/ui*/tts.txt``, ``soundrts/tests/test_res_undead_knight.py``.

**Corrigido: apenas o camponês Burgundy pode ser promovido a Milícia Flamengo**

- **Problema**: o mod de AoE2 colocava ``can_upgrade_to flemish_militia`` na classe base compartilhada ``peasant``, de modo que toda civilização cujo camponês herdasse dela -- os vietnamitas incluído -- oferecia uma promoção manual para Milícia Flamengo, embora a Revolução Flamengo seja uma pesquisa Burgundy.
- **Melhoria**: a linha de promoção saiu de ``peasant`` e foi para ``burgundian_villager``. A pesquisa continua transformando os camponeses Burgundy como o DE prescreve, e as outras 41 civilizações não veem mais o botão.
- **Escopo**: ``mods/aoe2/rules.txt``, ``soundrts/tests/test_aoe2_flemish_militia_upgrade.py``.

**Corrigido: o castelo Magyar oferecia uma tecnologia que não existe**

- **Problema**: o Castelo Magyar listava uma tecnologia chamada ``mercenaries`` em sua lista ``can_research``, mas não existe nenhum ``def mercenaries`` nas regras. Selecionar esse item no menu de tecnologias causava um travamento com ``AttributeError: 'NoneType' object has no attribute 'cost'``.
- **Melhoria**: o nome pendurado é removido, e um novo teste exige que toda tecnologia oferecida por um edifício resolva em uma classe de regras real.
- **Escopo**: ``mods/aoe2/rules.txt``, ``soundrts/tests/test_aoe2_castle_research_defs_exist.py``.

**Corrigido: as unidades e tecnologias do DE que não eram anunciadas**

- **Problema**: onze unidades e tecnologias do AoE2 DE estavam definidas nas regras mas não tinham entrada no arquivo de estilo, então não tinham nem título nem atalho, e a voz nunca as anunciava.
- **Melhoria**: foram adicionadas as definições de estilo que faltavam (``ordonnance_companies``, ``cranequins``, ``pirotechnia``, ``mounted_crossbowman``, ``heavy_mounted_crossbowman``, ``flemish_militia``, ``flaming_camel``, ``warrior_priest``, ``dragon_ship``, ``savar``, ``bulgarian_mill``) junto com seus anúncios TTS na faixa de IDs 9122-9131, para os 13 idiomas.
- **Escopo**: ``mods/aoe2/ui/style.txt``, ``mods/aoe2/ui*/tts.txt``, ``soundrts/tests/test_aoe2_de_unit_announcements.py``.

**Corrigido: a IA agora destrói as bases inimigas ocultas**

- **Problema**: no crazyMod o computador eliminava todas as unidades visíveis mas nunca atacava a incubadora camuflada do jogador, e a partida travava.
- **Melhoria**: quatro camadas tornam a base oculta alcançável. Um detector móvel (``is_a_detector`` / ``detection_range``) é recrutado e varre os quadrados suspeitos, e sua ordem sobrevive ao ``cancel_all_orders()`` da rotina de combate habitual. Uma unidade detectada uma vez permanece na memória do dono do detector, de modo que ela pode continuar sendo atacada mesmo depois de o detector ter saído. Ao melhorar um edifício camuflado, os registros de edifício oculto são religados à nova entidade. E o ataque é atrelado ao identificador da unidade, então não se perde quando a percepção camuflada pisca.
- **Escopo**: ``soundrts/worldplayercomputer.py``, ``soundrts/world/world_game.py``, ``soundrts/worldplayerbase/base.py``, ``soundrts/worldplayerbase/perception.py``, ``soundrts/worldplayerbase/perception_fast.pyx``, ``soundrts/combat/targeting.py``, ``soundrts/combat/combat_fast.pyx``, ``soundrts/worldroom.py``.

**Corrigido: a IA de AoE2 jl3 nunca chegava à idade feudal**

- **Problema**: no mapa AoE2 jl3 as três IAs intermediárias nunca atacavam: o clique de 500 de comida para a idade feudal passava dos 24 minutos. Vários defeitos independentes se somavam. O pedido de coleta oscilava entre a passada de comida e a de madeira, de modo que nenhum dos dois recursos chegava a acumular. A fazenda nunca era construída porque o moinho de que ela precisa não é produtor de comida por si só. O custo do replantio era cobrado contra a reserva do próximo edifício de produção, o que prendia cada lenhador nas árvores. E o planejador de ouro só via edifícios como sumidouros de ouro, então ninguém minerava, enquanto 4 milícias + 8 arqueiros exigem 440 de ouro.
- **Melhoria**: a verificação de "já está coletando X" agora conhece o limite de cada recurso, uma equipe cheia é pulada logo de início, um trabalhador que carrega carga nunca é reatribuído, e um trabalhador que já coleta do mesmo alvo mantém a ordem em andamento. O moinho agora é erguido antes da fazenda. O replantio conta como demanda e não como reserva, e qualquer reserva positiva conta. O planejador de ouro também precifica os soldados da linha de coleta.
- **Escopo**: ``soundrts/worldplayercomputer.py``, ``soundrts/tests/test_ai_aoe2_jl3_no_wood_food_pingpong.py``, ``soundrts/tests/test_aoe2_farm_is_not_a_warehouse.py``.

**Corrigido: o batedor de res jl1 oscilava para sempre entre dois quadrados**

- **Problema**: o batedor da IA sondava ``player.strictly_observed_squares`` -- os quadrados vistos *neste quadro* -- em vez do acumulado ``strictly_observed_before_squares``, então voltava a escolher o mesmo quadrado sem parar. A primeira descoberta em jl1 acontecia entre 8m07s e 16m59s em vez de cerca de 3m32s uniformes.
- **Melhoria**: o batedor agora usa o conjunto acumulado monótono. As unidades da idade de castelo também passaram para uma onda própria, de modo que a primeira onda militar não fica mais bloqueada atrás delas.
- **Escopo**: ``soundrts/worldunit/worldcreature.py``, ``res/ai.txt``, ``mods/aoe2/ai.txt``, ``soundrts/tests/test_ai_res_jl1_attack_timing.py``, ``soundrts/tests/test_ai_aoe2_dark_age_eco.py``.

**Corrigido: o relatório de status da unidade não listava as tecnologias de effect_bonus_targets**

- **Problema**: uma tecnologia cujo alcance é definido por ``effect_bonus_targets`` (o Colar de Cavalo / Arado Pesado / Rotação de Culturas do AoE2, cujo alvo é ``farm``) se aplica à unidade alvo mesmo que a unidade não repita a tecnologia em ``can_use_tech``. A leitura de status (tecla ``v``) listava apenas as tecnologias clássicas de ``can_use`` / ``can_use_tech``, então a fazenda nunca mencionava o Colar de Cavalo depois que o moinho o pesquisara.
- **Melhoria**: a leitura de status agora lista também as tecnologias pesquisadas cujas linhas de efeito filtrado nomeiam o tipo desta unidade. O caminho clássico continua sendo o autoritativo, uma tecnologia nunca é listada duas vezes, e a ordem das pesquisas é preservada.
- **Escopo**: ``soundrts/worldunit/world_attributes.py``, ``soundrts/worldupgrade/effect_bonus_parse.py``, ``soundrts/tests/test_effect_bonus_targets_status_report.py``.

**Corrigido: a reconstrução do espectador compartilhava os caches de percepção e de decisão de IA com a partida ao vivo**

- **Problema**: uma partida ao vivo e uma reconstrução de espectador rodam lado a lado no mesmo processo e recebem os *mesmos* identificadores de jogador e de unidade. Os caches de percepção e o cache de decisão de IA eram atributos de classe indexados por esses identificadores, então os dois mundos liam o estado um do outro e suas simulações divergiam: em um mundo uma unidade decidiu atacar, no outro a mesma chave de cache retornava cedo e a unidade nunca escolheu um alvo; e um valor de ameaça em cache fazia um mundo atacar enquanto o outro fugia.
- **Melhoria**: os caches de percepção passam para a instância do mundo, acessados pelo novo ``PerceptionCachesMixin``, e o cache de decisão de IA também vive no mundo (o atributo de classe fica apenas como reserva para os stubs de teste sem mundo). Um espectador puro não luta e não tem unidades, então não lê mais o ``.menace`` de ninguém.
- **Escopo**: ``soundrts/worldplayerbase/perception_caches.py``, ``soundrts/worldplayerbase/perception.py``, ``soundrts/worldplayerbase/perception_fast.pyx``, ``soundrts/worldplayerbase/base.py``, ``soundrts/world/world_core.py``, ``soundrts/worldunit/world_ai_decision.py``.

**Corrigido: o jogo não saía da partida imediatamente ao ser derrotado**

- **Problema**: ser derrotado não encerrava o jogo na hora: a partida esperava até que toda a fila de voz (mais de 30 alertas de combate enfileirados) fosse recitada antes de a tela de estatísticas aparecer.
- **Melhoria**: as mensagens de voz pendentes são descartadas sem serem faladas (``Voice.discard_pending()``), de modo que o atraso passivo de combate não posterga a transição; o aviso de derrota continua sendo falado de forma síncrona. O aviso de "progresso salvo" usa a biblioteca de voz principal, que sobrevive à desmontagem.
- **Escopo**: ``soundrts/lib/voice.py``, ``soundrts/clientgame/game_interface_base.py``, ``soundrts/clientgame/game_resources.py``.

**Desempenho: o hot path, rodadas 4 a 7**

- **Problema**: o perfil cw1 de 40 minutos continuava apontando sempre as mesmas poucas funções.
- **Melhoria**: oito mudanças dirigidas. Os valores padrão dos atributos do hot path são declarados na classe base ``Entity`` em vez de serem procurados com ``getattr``. Os edifícios de aura do mundo passam a ser mantidos em um registro em vez de varrer todas as unidades de todos os jogadores (1,2e8 chamadas em uma partida). O ``Exit`` parceiro passa a ser mantido diretamente, e a verificação de bloqueio faz curto-circuito quando nenhum dos dois lados tem bloqueadores (44M e 56,4M de chamadas na mesma partida). A verificação de bloqueadores e a heurística do A* são embutidas em vez de passarem por um closure e uma lambda (240M + 82M + 55,6M de chamadas). A visualização em grade funde sua memoização do tamanho dos ícones e embute seus auxiliares de uma linha. E as fontes Cython geradas são regeneradas, de modo que o C versionado corresponde ao ``.pyx`` versionado.
- **Escopo**: ``soundrts/worldentity.py``, ``soundrts/world_aura.py``, ``soundrts/worldexit.py``, ``soundrts/worldroom.py``, ``soundrts/clientgamegridview.py``, ``soundrts/clientgame/game_navigation.py``, ``soundrts/worldplayerbase/base.py``, ``soundrts/worldplayerbase/perception.py``, ``soundrts/worldplayerbase/resources.py``, ``soundrts/worldplayercomputer.py``, ``soundrts/worldunit/world_ai_decision.py``, ``soundrts/worldunit/world_attributes.py``, ``soundrts/worldunit/world_status_update.py``, ``soundrts/worldunit/worldcreature.py``, ``soundrts/world/world_ecs.py``, ``soundrts/world_formation.py``, ``soundrts/combat/damage_calculation.py``, ``PERF_ROUND7_SUMMARY.md``.

**Mapa: o exército only-computer de z5 foi reequilibrado**

- **Mudança**: o jogador computador em z5 agora recebe um elenco real de cerco e magia em vez de cinco cavaleiros e quatro dragões, e o jogador humano começa com uma máquina voadora junto com o exército inicial.
- **Escopo**: ``res/multi/z5.txt``.

**Adicionado: o mecanismo de furtividade está documentado no guia de modding**

- **Problema**: o guia de modding nunca mencionava o subsistema de furtividade, então quem cria mods não tinha como saber sobre ``is_invisible``, ``is_cloakable``, ``is_a_cloaker``, ``cloaking_range``, ``is_a_detector`` ou ``detection_range``, leto menos do novo mecanismo de quebra de furtividade ao atacar.
- **Melhoria**: os cinco idiomas (``en``, ``zh``, ``es``, ``it``, ``pt-BR``) de ``doc_src/src/*/mod/modding.rst`` receberam uma nova seção *stealth* que explica todo o subsistema -- ``is_invisible``, ``is_cloakable``, ``is_a_cloaker`` com ``cloaking_range``, ``is_a_detector`` com ``detection_range`` -- e o novo mecanismo de quebra de furtividade ao atacar com ``reveal_stealth_on_attack`` e ``stealth_reveal_time``, com um exemplo de espião.
- **Escopo**: ``doc_src/src/*/mod/modding.rst``.

**Adicionado: os campos de furtividade agora são anunciados na tela de atributos**

- **Problema**: A tela de atributos lia ``mp.CLOAKING_RANGE`` e ``mp.DETECTION_RANGE``, mas nenhuma dessas duas constantes jamais havia sido definida em ``msgparts.py``. O ``AttributeError`` resultante era engolido pelo ``try/except`` que cerca cada etapa dos atributos, então o alcance de camuflagem e o alcance de detecção nunca eram anunciados: nem por um camuflador, nem por um detector.
- **Melhoria**: O subsistema de furtividade agora tem lugar na tela de atributos. ``cloaking_range`` e ``detection_range`` são anunciados apenas para as unidades que realmente os têm, e os novos campos de quebra de furtividade também são anunciados: ``reveal_stealth_on_attack`` (sim / não) e ``stealth_reveal_time`` (os segundos em que a unidade fica exposta; "exposto permanentemente" para ``0``). As linhas só aparecem em unidades que estão ocultas ou que quebram a própria furtividade, de modo que as unidades comuns não são poluídas. Todos os 13 idiomas da interface receberam as cinco novas entradas de TTS (5869-5873).
- **Escopo**: ``soundrts/msgparts.py``, ``soundrts/attributes/basic_attributes.py``, ``soundrts/attributes/display_interface.py``, ``res/ui*/tts.txt``, ``soundrts/tests/test_stealth_attributes_ui.py``.

**Adicionado: testes de regressão para esta versão**

- **Escopo**: ``soundrts/tests/test_changelog_1518.py``, ``soundrts/tests/test_stealth_reveal_on_attack.py``, ``soundrts/tests/test_res_undead_knight.py``, ``soundrts/tests/test_aoe2_flemish_militia_upgrade.py``, ``soundrts/tests/test_aoe2_castle_research_defs_exist.py``, ``soundrts/tests/test_aoe2_de_unit_announcements.py``, ``soundrts/tests/test_ai_hidden_enemy_detector.py``, ``soundrts/tests/test_ai_gather_target_determinism.py``, ``soundrts/tests/test_ai_stalled_plan_fallback.py``, ``soundrts/tests/test_ai_aoe2_jl3_no_wood_food_pingpong.py``, ``soundrts/tests/test_aoe2_farm_is_not_a_warehouse.py``, ``soundrts/tests/test_ai_res_jl1_attack_timing.py``, ``soundrts/tests/test_ai_aoe2_dark_age_eco.py``, ``soundrts/tests/test_effect_bonus_targets_status_report.py``, ``soundrts/tests/test_defeat_immediate_stats_exit.py``, ``soundrts/tests/test_end_game_voice_flush.py``, ``soundrts/tests/test_resume_saved_voice_notice.py``, ``soundrts/tests/test_incremental_buckets.py``.

1.5.1.7
-------

**Mudança: as descrições das 42 civilizações agora usam o texto oficial do AoE2 DE**

- **Problema**: as descrições de civilização em ``mods/aoe2/ui*/tts.txt`` (unidade única, tecnologias únicas, bônus de civilização, bônus de equipe) eram cópias mantidas à mão que se afastaram do DE: algumas civilizações estavam sem suas tecnologias únicas, outras listavam unidades da era AoE1, e os números e a redação não coincidiam com o texto oficial.
- **Melhoria**: um novo pipeline de dados de referência oficiais do DE (``_build_de_civ_data.py`` e ``_build_de_civ_names.py``) extrai as descrições diretamente das tabelas de strings oficiais do DE (``_de_strings/``) e das árvores de tecnologias oficiais de cada civilização (``_de_trees/``), e todas as treze localizações distribuídas (``ui.txt`` mais ``ui-be/cs/de/es/fr/it/pl/pt-BR/ru/sk/vi/zh.txt``) são reescritas com o texto do DE. ``_gen_civ_intros.py`` as regenera e ``_verify_de_civs.py`` as confere uma a uma (0 problemas nos 13 idiomas). As tabelas de strings e as árvores vêm do conjunto de dados SiegeEngineers/aoe2techtree e estão versionados no repositório, de modo que o pipeline é reproduzível a partir de um clone limpo.
- **Escopo**: ``mods/aoe2/ui*/tts.txt``, ``_build_de_civ_data.py``, ``_build_de_civ_names.py``, ``_gen_civ_intros.py``, ``_verify_de_civs.py``, ``_de_strings/``, ``_de_trees/``, ``_de_civ_data.json``, ``_de_civ_names.json``, ``_ut_canonical.json``, ``soundrts/tests/test_aoe2_civ_intro_de_alignment.py``, ``soundrts/tests/test_aoe2_civ_intro_i18n.py``.

**Adicionado: as unidades e tecnologias únicas do DE que as descrições prometiam e que não existiam**

- **Problema**: as descrições de civilização anunciavam um conjunto de unidades e tecnologias que o arquivo de regras não definia de todo: a Houfnice dos boemblies (``houfnice`` -- no DE ela é uma melhoria do canhão de bombardeio no estaleiro de cerco, não uma unidade separada), o Missionário espanhol (``missionary`` -- um monge montado sem versão de elite e sem inventário), os Fereters armênios (``fereters``), as zarpas de marfim dos khmer, as balestras romanas, a thalassocracy e o forced levy malaios, o Guerreiro Karambit malaios e assim por diante. A tabela de referência ainda carregava tecnologias do AoE1 e inventadas (``boiling_oil``, ``mahouts``, ``atikulu``, ``obsidian_arrows``, ``el_dorado``, ``frontier_defense``, ``fogarasi_mercenaries``) enquanto faltavam as reais do DE (``citadels``, ``kamandaran``, ``atheism``, ``hulche_javelineers``, ``holcans``, ``grand_trunk_road``, ``recurve_bow``).
- **Melhoria**: todas as unidades e tecnologias únicas do DE que faltavam são definidas com os dados do DE, e cada uma recebe a definição de estilo correspondente em ``mods/aoe2/ui/style.txt`` (sem definição de estilo não há título nem atalho). As entradas inventadas são removidas e as reais do DE são acrescentadas.
- **Escopo**: ``mods/aoe2/rules.txt``, ``mods/aoe2/ui/style.txt``, ``soundrts/tests/test_aoe2_14_civs_full_uu_ut.py``, ``soundrts/tests/test_aoe2_tech_effect_engine.py``.

**Corrigido: ``can_use_tech`` declarado em várias linhas era sobrescrito pela última**

- **Problema**: ``can_use_tech`` era uma propriedade comum de lista de strings, então várias declarações na mesma unidade se sobrescreviam em vez de se somarem: com as tecnologias da civilização em uma linha e a linha de melhorias genérica em outra, a primeira linha era perdida em silêncio, e o militar perdia ``bagains``, ``forced_levy`` e ``first_crusade``.
- **Melhoria**: ``can_use_tech`` passa a ser uma propriedade aditiva de lista de strings, de modo que várias linhas de declaração são combinadas.
- **Escopo**: ``soundrts/definitions.py``.

**Corrigido: as linhas de efeito de Citadels eram descartadas em silêncio e o tempo de treino da Houfnice nunca era lido**

- **Problema**: ambos eram perda silenciosa de dados: o carregador de regras avisava e depois descartava os dados inválidos. A linha de Citadels ``effect bonus mdg_vs siege_ram capped_ram battering_ram 3`` nomeava três alvos em uma única linha, mas ``effect bonus <stat> <target> <value>`` aceita exatamente um alvo por linha, então o analisador não sabia onde o bônus terminava e descartava a linha inteira; além disso o castelo ataca à distância (``rdg 11``, ``mdg 0``), de modo que uma linha ``mdg`` nunca teria surtido efeito mesmo se tivesse sido analisada. O ``train_time`` da Houfnice nunca foi registrado como propriedade de regras, então também foi descartado e a unidade treinava nos seus 140 s de *pesquisa* em vez dos 56 s do DE.
- **Melhoria**: as linhas de Citadels agora são ``rdg`` / ``rdg_vs`` com um alvo cada (uma única chave ``battering_ram`` cobre toda a linha de aríetes, porque a busca percorre a cadeia ``expanded_is_a``), e o "recebe -25% de dano bônus" do DE é modelado como armadura (mdf + rdf), a mesma convenção que o bônus siciliano já usava. ``train_time`` passa a ser declarado na classe base ``Creature`` e registrado como propriedade de precisão, então a Houfnice treina nos 56 s do DE enquanto todas as outras unidades continuam recorrendo à duração da própria linha.
- **Escopo**: ``mods/aoe2/rules.txt``, ``soundrts/definitions.py``, ``soundrts/worldunit/worldcreature.py``, ``soundrts/world_build_rules.py``, ``soundrts/tests/test_aoe2_rules_load_warnings.py``.

**Adicionado: os bônus de equipe do AoE2 DE agora são realmente aplicados**

- **Problema**: um bônus de equipe do DE se aplica ao jogador *e a todos os seus aliados*, mas no motor esses bônus ou faltavam ou estavam errados.
- **Melhoria**: sete novos campos de regra com o suporte correspondente no motor: os reparos de edifícios custam -25% (georgianos, ``team_repair_cost_pct``), edifícios militares exceto castelos dão +5 de população (eslavos, ``team_military_building_pop``), postos avançados não custam pedra (etíopes, ``team_free_stone_buildings``), começa-se com uma lhama grátis (incas, ``team_start_free_llama``), relíquias também geram comida (burgundianos, ``team_relic_food``), relíquias são visíveis no início (birmaneses, ``team_relic_visible``), arqueiros montados e unidades de pólvora treinam 25% mais rápido (magiares e turcos, ``team_train_speed_pct``). Cada helper pega o valor *mais forte* entre o jogador e seus aliados (um desconto negativo conta como o mais negativo), de modo que nenhum desconto se perde ao ter vários aliados.
- **Escopo**: ``mods/aoe2/rules.txt``, ``soundrts/definitions.py``, ``soundrts/world_civ_bonuses.py``, ``soundrts/worldplayerbase/base.py``, ``soundrts/worlditem.py``, ``soundrts/worldorders/base.py``, ``soundrts/worldorders/production.py``, ``soundrts/worldunit/world_attributes.py``, ``soundrts/tests/test_aoe2_team_bonuses_alignment.py``.

**Corrigido: efeitos de ``can_train`` vazavam seus nomes de alvo como unidades treináveis**

- **Problema**: os alvos de filtro de uma linha ``effect bonus can_train ...`` apareciam no menu de produção como se fossem unidades treináveis; ao mesmo tempo, cada unidade correspondente acrescentava outra cópia da mesma entrada ``research_cost_tech_discount``, e os duplicados se multiplicavam no cálculo do custo de pesquisa (75 de comida viravam cerca de 4x). O armazenamento da substituição de ``can_train`` também tinha um problema com ``None``.
- **Melhoria**: os nomes de alvo não vazam mais para o menu de produção, apenas uma cópia de cada entrada de custo de pesquisa é mantida, e o armazenamento da substituição trata explicitamente o caso ``None``.
- **Escopo**: ``soundrts/worldupgrade/effect_bonus_parse.py``, ``soundrts/worldupgrade/attribute_effects.py``, ``soundrts/world_build_rules.py``.

**Corrigido: unidades liberadas por uma pesquisa não eram incorporadas ao edifício hospedeiro**

- **Problema**: uma unidade liberada por uma pesquisa existia apenas na substituição, e a mesclagem a filtrava contra a lista *base* de treinamento do edifício, de modo que a liberação era descartada em silêncio: o Huskarl da Anarquia dos godos e o Sargento da Primeira Cruzada dos sicilianos simplesmente não podiam ser treinados.
- **Melhoria**: a mesclagem agora inclui também as chaves da própria substituição na lista de treinamento.
- **Escopo**: ``soundrts/world_build_rules.py``.

**Corrigido: a porcentagem de recompensa do comércio era inflada 250x**

- **Problema**: ``trade_reward_bonus_pct`` era uma propriedade de precisão, então era multiplicada por 1000 no carregamento: o valor 25 das regras virava 25000, e a liquidação do mercado (``amount * (1 + bonus / 100)``) pagava 250x a mais.
- **Melhoria**: o campo volta a ser uma porcentagem bruta (25 significa +25%), passa às propriedades inteiras e continua sendo uma estatística válida de ``effect bonus`` / ``on_phase``.
- **Escopo**: ``soundrts/definitions.py``, ``mods/aoe2/rules.txt``.

**Mudança: os nomes das tecnologias em chinês estão alinhados com a tabela de strings do DE**

- **Problema**: os nomes chineses das tecnologias eram copiados à mão e não coincidiam com a tabela de strings oficial do DE, de modo que quem seguisse um guia oficial não encontrava a tecnologia.
- **Melhoria**: os nomes chineses são corrigidos um a um contra a tabela de strings oficial do DE.
- **Escopo**: ``mods/aoe2/ui-zh/tts.txt``.

**Corrigido: os ícones das unidades únicas e a classe de unidade do Monaspa estavam errados**

- **Problema**: várias unidades únicas apontavam para o ícone errado, e o Monaspa estava declarado como a classe de unidade errada.
- **Melhoria**: os ícones e a classe de unidade são corrigidos conforme os dados do DE.
- **Escopo**: ``mods/aoe2/ui/style.txt``, ``mods/aoe2/rules.txt``.

**Corrigido: as tecnologias do moinho só alcançavam fazendas construídas depois**

- **Problema**: Colar de Cavalo, Arado Pesado e Rotação de Cultivos só aumentavam a capacidade de comida das fazendas construídas *depois* da pesquisa, enquanto o AoE2:DE concede às fazendas já existentes uma quantidade de comida proporcionalmente menor.
- **Melhoria**: ao concluir a tecnologia as fazendas que o jogador já possui são atualizadas: uma fazenda cheia recebe o bônus completo, uma parcialmente vazia recebe o bônus reduzido que o DE prescreve, e a capacidade da fazenda (``resource_volume_max``) e a produção do replantio permanecem sincronizadas.
- **Escopo**: ``soundrts/worldupgrade/base.py``, ``soundrts/world_build_rules.py``, ``soundrts/world_extractor.py``, ``soundrts/tests/test_aoe2_farm_food_retroactive.py``.

**Adicionado: o Donjon siciliano**

- **Problema**: a descrição siciliana prometia um Donjon construível na Idade Escura que substituía a linha de torres de vigia, mas o jogo oferecia a linha de torres.
- **Melhoria**: um novo ``donjon`` (2x2, construível desde a Idade Escura, 625 PV, 175 pedra, treina Sargento / Lanceiro / Piqueiro / Alabardeiro, pesquisa Primeira Cruzada / Cota de malha / Sargento de elite / Muralhas); os camponeses sicilianos constroem o Donjon e não constroem mais a linha de torres. O PV e a armadura por idade do Donjon usam deltas *fixos* (625 / 1250 / 1500 / 2250), porque uma linha percentual se multiplica entre as idades. Além disso as bônus por idade agora alcançam também os edifícios (um edifício não tem instâncias de arma nem de armadura, então seu ``update_weapons()`` / ``update_armors()`` retornava cedo e o bônus se perdia).
- **Escopo**: ``mods/aoe2/rules.txt``, ``mods/aoe2/ui/style.txt``, ``mods/aoe2/ui*/tts.txt``, ``soundrts/worldphase.py``, ``soundrts/attributes/utils.py``, ``soundrts/tests/test_aoe2_sicilians_donjon.py``.

**Adicionado: os nove edifícios únicos / regionais do DE que faltavam e uma aura de edifício guiada por dados**

- **Problema**: nove edifícios únicos / regionais do DE faltavam por completo: o ``krepost`` búlgaro, o ``caravanserai`` persa e hindustani, o ``folwark`` polonês, o ``mule_cart`` armênio e georgiano, a ``fortified_church`` armênia e georgiana e o ``settlement`` inca. Sem eles essas civilizações não tinham nem seu próprio edifício econômico nem as relações de substituição do DE.
- **Melhoria**: todos os nove são implementados com os dados do DE: o Krepost é uma fortificação semelhante ao castelo com guarnição de 20 unidades que treina o Konnik e o Petardo; o Folwark herda o Moinho (``is_a mill``), o Carro de Mula herda o Campamento de Madeira e a Mina, a Igreja Fortificada herda o Mosteiro, e o Assentamento herda Moinho, Campamento de Madeira e Mina: a herança múltipla mantém funcionando requisitos como "precisa de moinho" (a Fazenda, o Mercado, as tecnologias agrícolas) ao longo da cadeia ``expanded_is_a``. A aura do Caravansarai é **guiada por dados**: o novo ``soundrts/world_aura.py`` lê os cinco campos de regra ``aura_radius``, ``aura_heal_level``, ``aura_heal_cd``, ``aura_speed_bonus_pct`` e ``aura_target_types``, e é ligado aos caminhos de movimento, de recursos e de atualização de status, de modo que o texto oficial do DE "cura e aumenta a velocidade dos carros de comércio num raio de 8 ladrilhos" é dado de regra e não lógica escrita à mão no motor.
- **Escopo**: ``mods/aoe2/rules.txt``, ``mods/aoe2/ui/style.txt``, ``mods/aoe2/ui*/tts.txt``, ``soundrts/world_aura.py``, ``soundrts/definitions.py``, ``soundrts/worldunit/worldcreature.py``, ``soundrts/worldunit/world_movement.py``, ``soundrts/worldplayerbase/resources.py``, ``soundrts/worldunit/world_status_update.py``, ``soundrts/tests/test_aoe2_unique_buildings_alignment.py``.

**Corrigido: a linha de melhoria do Elefante Blindado não estava ligada**

- **Problema**: o Elefante Blindado hindustani declarava ``can_upgrade_to elite_armored_elephant``, mas a forma de elite não carregava nem ``line_upgrade 1`` nem ``no_auto_upgrade 1``, então pesquisá-la não desbloqueava nenhuma vaga de treinamento, não transformava os elefantes em campo e não remapeava as ordens de produção na fila.
- **Melhoria**: a forma de elite agora carrega ``line_upgrade 1`` e ``no_auto_upgrade 1``; quando a pesquisa termina, ``apply_unit_line_upgrade`` desbloqueia a vaga, transforma as unidades vivas daquela linha e reescreve as ordens de produção na fila. Seguindo a árvore de tecnologias do DE, o Elefante Blindado é uma unidade do estaleiro de cerco e não do castelo: o castelo mantém apenas o Ghulam, o Trebuchet e o Petardo.
- **Escopo**: ``mods/aoe2/rules.txt``, ``soundrts/world_build_rules.py``, ``soundrts/worldorders/production.py``, ``soundrts/worldplayerbase/resources.py``.

**Mudança: a lista de alvos de uma linha de efeito filtrada passa a ser sua única autorização**

- **Problema**: uma linha com ``effect_bonus_targets`` tinha duas noções independentes de "alcance": a unidade listava a tecnologia em ``can_use_tech`` ou correspondia à lista de alvos da linha. As duas tinham de ser mantidas em sincronia à mão, e assim que divergiam o efeito ou não era aplicado ou vazava para outras unidades: a Anarquia dos godos nomeava a classe base ``barracks`` em sua lista de alvos (o ancestral dos 41 quartéis das civilizações), de modo que um bônus destinado ao quartel godo alcançava a todos.
- **Melhoria**: a lista de alvos de uma linha filtrada passa a ser a única definição de seu alcance: uma unidade que corresponde à lista usufrui do efeito sem precisar repetir a tecnologia em ``can_use_tech``. É exatamente o comportamento que as linhas de custo filtradas já tinham. A camada de melhorias, a agregação de custo / população / tempo da camada de ordens, o painel de atributos e a navegação por teclado passam a compartilhar os mesmos auxiliares de autorização, de modo que a lista de tecnologias mostrada no painel e a alcançável pelo teclado continuam alinhadas.
- **Escopo**: ``soundrts/worldupgrade/effect_bonus_parse.py``, ``soundrts/worldupgrade/base.py``, ``soundrts/worldorders/base.py``, ``soundrts/attributes/utils.py``, ``soundrts/attributes/equipment_abilities.py``, ``soundrts/attributes/key_bindings.py``, ``soundrts/worldunit/world_attributes.py``, ``soundrts/tests/test_effect_bonus_self_authorize.py``, ``soundrts/tests/test_effect_bonus_target_redundancy.py``.

**Adicionado: testes de regressão desta versão**

- **Escopo**: ``soundrts/tests/test_aoe2_civ_intro_de_alignment.py``, ``soundrts/tests/test_aoe2_civ_intro_i18n.py``, ``soundrts/tests/test_aoe2_rules_de_alignment.py``, ``soundrts/tests/test_aoe2_rules_load_warnings.py``, ``soundrts/tests/test_aoe2_team_bonuses_alignment.py``, ``soundrts/tests/test_aoe2_sicilians_donjon.py``, ``soundrts/tests/test_aoe2_unique_buildings_alignment.py``, ``soundrts/tests/test_aoe2_unique_unit_marker_alignment.py``, ``soundrts/tests/test_aoe2_conscription_target_alignment.py``, ``soundrts/tests/test_aoe2_mounted_crossbowman.py``, ``soundrts/tests/test_aoe2_goth_anarchy_huskarl.py``, ``soundrts/tests/test_aoe2_farm_food_retroactive.py``, ``soundrts/tests/test_effect_bonus_self_authorize.py``, ``soundrts/tests/test_effect_bonus_target_redundancy.py``.


1.5.1.6
-------

**Corrigido: os edifícios das civs de AoE2 adicionados mais tarde não tinham título nem atalho de teclado**

- **Problema**: o ``rules.txt`` dá a cada civ o seu próprio edifício invólucro (``barracks roman_barracks``) e a sua própria pele de unidade (``knight japanese_knight``), mas o ``mods/aoe2/ui/style.txt`` só tinha definições de estilo para ``britons``..``turks``. Um invólucro sem definição de estilo não herda nada, portanto não tinha título falado (o edifício era mudo) nem slot de teclado (os atalhos W / de soldado nunca chegavam a ele): o bug relatado era que o quartel dos Romanos (骡马) não era anunciado ao apertar W.
- **Melhoria**: acrescentar ``def <invólucro>`` + ``is_a <base semântica>`` para todos os 142 invólucros de civ que faltavam, de modo que o nome genérico do edifício e o slot do atalho sejam herdados da base.
- **Escopo**: ``mods/aoe2/ui/style.txt`` (142 definições de estilo novas), ``soundrts/tests/test_aoe2_civ_building_shell_titles.py`` (8 testes de regressão que auditam cada invólucro de civ da tabela de raças).

**Corrigido: os módulos de teste vazavam entre si o estado de mod / mapa / campanha**

- **Problema**: vários módulos de teste mudavam o gestor global de recursos para outro mod e não o restauravam: ``test_aoe2_age_rewards.py`` e ``test_faction_age_cost_discounts.py`` deixavam ``config.mods = "aoe2"`` colocado, enquanto ``test_build_rules.py`` carregava também o mod de StarCraft com o seu mapa (três testes) e deixava ambos activos. Mais tarde, uma fixture que usava ``config.mods`` como base de restauração deixou as regras de AoE2 carregadas durante o resto da sessão, pelo que todos os módulos seguintes leram as regras erradas: falharam 28 testes em ``test_bridge_terrain.py`` e afins.
- **Melhoria**: cada teste que vazava estado restaura agora o que mudou (``try/finally``), e a fixture ``_isolate_resource_mods`` do ``conftest`` restaura adicionalmente ``config.mods``, a camada de mapa e a de campanha como rede de segurança para os restantes módulos que mudam de mod.
- **Escopo**: ``soundrts/tests/conftest.py``, ``soundrts/tests/test_aoe2_age_rewards.py``, ``soundrts/tests/test_build_rules.py``, ``soundrts/tests/test_faction_age_cost_discounts.py``.

**Corrigido: os efeitos de custo / tempo com filtro de unidade vazavam para todas as unidades**

- **Problema**: um efeito de custo com um filtro ``effect_bonus_targets`` era fundido nos bónus de nível de jogador, pelo que um desconto ou uma redução do tempo de treino用意ado para um único tipo de unidade (por exemplo ``scorpion``) aplicava-se também a todas as unidades do jogador.
- **Melhoria**: os efeitos de custo com filtro são agora guardados à parte com a sua própria lista de alvos, e a camada de ordens compara-os com o tipo de unidade antes de surtirem efeito. Os efeitos sem filtro continuam a funcionar como bónus para todo o jogador.
- **Escopo**: ``soundrts/worldupgrade/base.py``, ``soundrts/worldupgrade/cost_effects.py``, ``soundrts/worldorders/base.py``, ``soundrts/worldorders/production.py``.

**Corrigido: de um efeito de tecnologia com várias linhas só era aplicada a primeira**

- **Problema**: a chave de desduplicação era apenas ``"<tecnologia>:<nível>"``. Uma tecnologia pode declarar várias linhas ``effect`` (por exemplo ``magyar_raid`` tem uma linha ``kill_resource_vs`` *e* uma linha ``time_cost``), pelo que a primeira linha marcava a chave e todas as seguintes eram ignoradas em silêncio: os efeitos de várias linhas perdiam todas menos a primeira.
- **Melhoria**: a chave é agora ``"<tecnologia>:<nível>:<índice da linha>"``, de modo que cada linha é aplicada exactamente uma vez.
- **Escopo**: ``soundrts/worldupgrade/base.py``.

**Adicionado: os aliados de um italiano podem treinar o Condottiero**

- **Problema**: os italianos só tinham ``race_grants_team_free_unit``, que tornava o Condottiero gratuito para qualquer aliado, mas o Quartel de um aliado não oferecia a unidade de todo, pelo que o bónus de equipa não valia nada.
- **Melhoria**: um novo campo de regra ``team_share_train <unidade> <edifício…>`` (uma linha por linha) é lido por ``world_civ_bonuses.team_share_train_entries`` e oferecido por ``world_build_rules.effective_can_train``: um jogador aliado de um italiano pode treinar o Condottiero no seu próprio Quartel (Era Imperial), e de borla ele também é gratuito.
- **Escopo**: ``soundrts/definitions.py``, ``soundrts/world_civ_bonuses.py``, ``soundrts/world_build_rules.py``.

**Corrigido: o bónus de velocidade de construção da raça nunca era aplicado**

- **Problema**: o campo de raça ``build_speed_pct N`` (AoE2 DE: Romanos +5%, Espanhóis +30%) nunca era lido pelo motor. O ``Building.time_cost`` lê ``player.build_speed_pct``, mas ninguém atribuía esse atributo, portanto todo o bónus de raça era um no-op.
- **Melhoria**: o jogador passa agora a ler o ``build_speed_pct`` da sua raça ao ser criado e guarda-o em ``player.build_speed_pct``; as raças sem esse campo mantêm o valor neutro 0.
- **Escopo**: ``soundrts/worldplayerbase/base.py``.

**Alterado: os Romanos ficam alinhados com AoE2 DE (Return of Rome)**

- **Problema**: a árvore tecnológica romana, as estatísticas das unidades e os bónus de civ não coincidiam com DE: o Quartel não tinha a unidade avançada, vários edifícios ofereciam tecnologias que DE não dá aos Romanos, o Campo de Arqueiros não tinha Besteiro, o Castelo não tinha Centurião, e os bónus de civ eram uma variante desactualizada de "todos os edifícios -15% de madeira".
- **Melhoria**: toda a árvore romana é refeita com os dados da DE. Quartel: ``militia -> man_at_arms -> long_swordsman -> legionary`` -- o Legionário é uma unidade de Quartel da Era Imperial que substitui Espadão e Campeão, pelo que os Romanos não têm nenhum dos dois -- mais ``pikeman`` e ``halberdier``. Campo de Arqueiros: ``aoe_archer -> crossbowman``, ``skirmisher -> elite_skirmisher``, ``cavalry_archer -> heavy_cavalry_archer``. Estábulo: ``scout_cavalry -> light_cavalry -> aoe_knight -> cavalier``. Castelo: ``centurion`` (Era do Castelo) e ``elite_centurion`` (Era Imperial, pesquisado), ``trebuchet``, ``conscription``, ``sappers``, ``spies``. Duas tecnologias únicas: ``ballistas`` (Era do Castelo: os Escorpiões atacam 33% mais depressa, linha de galeões +2 de ataque) e ``comitatenses`` (Era Imperial: a linha da Milícia, a da Cavalaria e os Centuriões treinam 50% mais depressa). Foram adicionados ``centurion`` (85 de ouro, 75 de comida, 24s) e ``elite_centurion`` (900 de ouro, 1100 de comida, 60s de pesquisa); ``legionary`` passa a herdar de ``long_swordsman``, para que o custo e o tempo de treino da linha se lhe apliquem. Os bónus de civ também foram reescritos segundo a DE: recolha e construção 5% mais rápidas, dobro efeito das melhorias de armadura do Ferreiro sobre a infantaria, -50% de ouro para os Escorpiões, +1/+1 de armadura para a linha de galeões, e um bónus de equipa que reduz em 1 o alcance mínimo do Escorpião.
- **Escopo**: ``mods/aoe2/rules.txt`` (árvore romana, ``centurion`` / ``elite_centurion`` / ``legionary``, ``ballistas`` / ``comitatenses``, bónus de civ e de equipa), ``mods/aoe2/ui/style.txt``, ``mods/aoe2/ui*/tts.txt`` (13 idiomas).

**Alterado: o Konnik da DE substitui o inexistente "Baluarte"**

- **Problema**: o mod definia uma unidade ``bulwark`` que não existe em AoE2, enquanto o verdadeiro ``konnik`` da DE estava definido como arqueiro montado: nenhum dos dois coincidia com o original.
- **Melhoria**: ``bulwark`` / ``elite_bulwark`` são removidos e substituídos pelo Konnik de cavalaria pesada da DE: 70 de ouro, 60 de comida, 16s, 100 de vida, 12 de ataque, 2 de armadura, velocidade 1.35; o Konnik Superior é pesquisado no Castelo (750 de ouro, 1000 de comida, 70s). O Konnik continua a lutar como infantaria quando cai e não está modelado. O Castelo búlgaro passou a treinar e a pesquisar o Konnik.
- **Escopo**: ``mods/aoe2/rules.txt``, ``mods/aoe2/ai.txt``, ``mods/aoe2/ui/style.txt``, ``mods/aoe2/ui*/tts.txt`` (13 idiomas).

**Adicionado: osÍndostanos recebem o Ghulam**

- **Problema**: os Índostanos não tinham nenhuma unidade única própria.
- **Melhoria**: acrescentados ``ghulam`` (infantaria de lança anti-arqueiro: 45 de ouro, 30 de comida, 12s, treinado no Castelo, +5 contra arqueiros, +2 contra edifícios padrão) e ``elite_ghulam`` (pesquisa no Castelo na Era Imperial: 575 de ouro, 950 de comida, 45s, +6 contra arqueiros). Conforme a DE (Dynasties of India) a linha do Arqueiro de Elefante foi removida dos Índostanos -- é uma unidade regional apenas dos Bengalis, Dravidas e Gurjaras -- e o Estábulo passa a oferecer ``imperial_camel_rider``.
- **Escopo**: ``mods/aoe2/rules.txt``, ``mods/aoe2/ui/style.txt``, ``mods/aoe2/ui*/tts.txt`` (13 idiomas).

**Alterado: o Kamayuk e o Fundilheiro incas ficam alinhados com a DE**

- **Problema**: o Kamayuk e o Fundilheiro tinham estatísticas, custo e localização de desbloqueio errados: o Kamayuk era uma unidade da Era do Castelo no Campo de Arqueiros, e o Fundilheiro era um arqueiro da Era do Castelo no Castelo.
- **Melhoria**: o Kamayuk tem agora os valores da DE (30 de ouro, 70 de comida, 10s, 70 de vida, 7 de ataque, +8 contra cavalaria, +6 contra camelos, +20 contra elefantes de guerra), é treinado no Castelo e pesquisa ``elite_kamayuk`` na Era Imperial (500 de ouro, 900 de comida, 45s). O Fundilheiro (``slinger``) passou a ser a unidade única do Campo de Arqueiros (25 de madeira, 50 de comida, 25s, +4 contra infantaria, +1 contra lanceiros, +4 contra monges, +3 contra cerco) e mantém o seu alcance mínimo de 2, que impede o ataque corpo a corpo.
- **Escopo**: ``mods/aoe2/rules.txt``, ``mods/aoe2/ui/style.txt``, ``mods/aoe2/ui*/tts.txt`` (13 idiomas).

**Corrigido: o Condottiero italiano tinha estatísticas erradas**

- **Problema**: o ataque do Condottiero (``condottiero``) era 12 em vez dos 10 da DE, e só tinha dano extra contra mosqueteiros: nada contra canhões, órgãos nem edifícios.
- **Melhoria**: passam a usar-se os valores da DE: 35 de ouro, 50 de comida, 18s, 80 de vida, 10 de ataque, 1 de armadura corpo a corpo; +10 contra mosqueteiros, canhões de bombardeio, galeões com canhão e órgãos, e +2 contra edifícios padrão. O Condottiero não tem versão superior. O Quartel italiano pode treiná-lo.
- **Escopo**: ``mods/aoe2/rules.txt``.

**Adicionado: o Dromon é oferecido pelos estaleiros de Return of Rome**

- **Problema**: o ``dromon`` estava definido mas nenhuma civ o podia treinar num estaleiro, e as suas estatísticas não batiam certo.
- **Melhoria**: o Dromon foi refeito com os dados da DE (150 de ouro, 175 de madeira, 65s, Era Imperial, 125 de vida, 8 de ataque, 1 de armadura corpo a corpo, 6 perfurante, alcance 12, alcance mínimo 3: um navio de demolição de longo alcance contra edifícios que não pode atacar de perto) e foi preenchido o seu dano extra contra unidades de cerco, muralhas, portões e castelos. Os estaleiros arménio, bizantino, gótico, huno e romano já o treinam.
- **Escopo**: ``mods/aoe2/rules.txt``.

**Corrigido: as ranhuras de edifício dos sarracenos apontavam para classes base inexistentes**

- **Problema**: a raça sarracena definia as suas ranhuras de Quartel, Campo de Arqueiros, Estábulo, Ferreiro, Universidade, Oficina, Estaleiro e Mosteiro como ``aoe_barracks`` / ``aoe_archery`` / ``aoe_stables`` / ``aoe_blacksmith`` / ``aoe_university`` / ``aoe_workshop`` / ``aoe_dock`` / ``aoe_monastery``, mas nenhuma dessas classes existe no ``rules.txt``. A cadeia de herança estava partida, pelo que esses edifícios não herdavam nenhum atributo da classe base.
- **Melhoria**: passam agora a apontar para as verdadeiras classes base (``barracks`` / ``archery_range`` / ``stables`` / ``blacksmith`` / ``university`` / ``workshop`` / ``shipyard`` / ``monastery``), tal como todas as outras civs.
- **Escopo**: ``mods/aoe2/rules.txt``.

**Adicionado: testes de regressão para as novas unidades de civ, a árvore romana e o motor de efeitos de tecnologia**

- **Problema**: as unidades únicas e tecnologias recém-adicionadas (Konnik, Condottiero, Kamayuk, Fundilheiro, Ghulam, Dromon, toda a árvore romana, as duas tecnologias únicas romanas, os efeitos de custo com filtro e os efeitos de tecnologia com várias linhas) não tinham qualquer cobertura de regressão.
- **Melhoria**: quatro novos módulos de teste -- ``test_aoe2_civ_unique_units_alignment.py`` (36 testes), ``test_aoe2_romans_alignment.py`` (47 testes), ``test_aoe2_tech_effect_engine.py`` (15 testes) e ``test_aoe2_civ_building_shell_titles.py`` (8 testes).
- **Escopo**: ``soundrts/tests/test_aoe2_civ_unique_units_alignment.py``, ``soundrts/tests/test_aoe2_romans_alignment.py``, ``soundrts/tests/test_aoe2_tech_effect_engine.py``, ``soundrts/tests/test_aoe2_civ_building_shell_titles.py``.


1.5.1.5
-------

**Adicionado: colocação de itens com quantidade à frente nos mapas (``<quantidade> <item> <células…>``)**

- **Problema**: o analisador de mapas só entendia ``<item> [quantidade] <células…>``: a quantidade tinha de ficar *entre* o tipo de item e as coordenadas. Espalhar o mesmo tipo de item por várias células ficava desconfortável de ler, e a forma com a quantidade à frente que um cartógrafo escreveria de forma natural não era reconhecida de todo: uma linha como ``4 joan_relic a1 b1 d2`` era tomada como um comando chamado ``4``, registava ``unknown command: 4`` e não colocava nada no mapa.
- **Melhoria**: acrescentar ``expand_item_qty_first()`` em ``soundrts/lib/map_tokens.py``, junto do já existente ``expand_deposit_plurals()`` (que faz o mesmo género de reescrita para ``goldmines`` → ``goldmine``). Reescreve qualquer linha da forma ``<número> <tipo_de_item> <resto…>`` para a forma nativa do motor ``<tipo_de_item> <número> <resto…>`` antes da análise, pelo que o ramo de itens existente passa a tratá-la sem alterações. Cada célula indicada recebe essa quantidade, assim ``4 joan_relic a1 b1 d2`` coloca 4 relíquias em a1, 4 em b1 e 4 em d2. Os nomes dos tipos de item são lidos de ``rules`` em tempo de execução (``item_names()``, a mesma abordagem que ``deposit_plural_names()``) em vez de estarem codificados, porque variam consoante o mod e a campanha: a campanha Joan of Arc define ``joan_relic``, ``mods/aoe2/rules.txt`` define ``relic`` e ``res/rules.txt`` define ``treasure_chest`` / ``gold_pile`` / ``gold_coin``. Ambas as ordens continuam válidas e podem ser misturadas no mesmo mapa; a quantidade ainda pode ser omitida por completo (um item por célula). Só são reescritas as linhas que começam por um número imediatamente seguido de um nome de item conhecido, pelo que nenhuma linha de um mapa existente pode ser capturada (uma verificação de ``mods/`` não encontrou colisões deste tipo).
- **Escopo**: ``soundrts/lib/map_tokens.py`` (novos ``item_names()`` + ``expand_item_qty_first()``), ``soundrts/world/world_map.py`` (``_parse_map`` chama a reescrita logo a seguir a ``expand_deposit_plurals``), ``soundrts/tests/test_player_start.py`` (5 testes de regressão: correcção da reescrita, ordem nativa não reescrita duas vezes, quantidade por célula, quantidade-à-frente ≡ ordem nativa, e quantidade omitida continua a dar um por célula).

**Corrigido: limite de capacidade ``space`` das unidades de AoE2 (completa a alteração de 1.5.0.5)**

- **Problema**: a versão 1.5.0.5 anunciou que as linhas ``space`` das unidades seriam comentadas tanto em ``mods/aoe2/rules.txt`` como em ``res/rules.txt``, para que os exércitos grandes pudessem empilhar-se numa só célula. O ``res/rules.txt`` original foi de facto atualizado como prometido, mas ``mods/aoe2/rules.txt`` não foi: aí as 73 linhas ``space`` continuavam ativas. Como o ``space`` de uma unidade é uma capacidade *abstrata* por aliança (o orçamento é o ``square_width``), um grande exército de AoE2 podia ver a entrada recusada numa célula que deveria ocupar, e o limite de treino ``_max_train_count_for_square_space`` podia silenciosamente limitar quantas unidades um edifício podia produzir.
- **Melhoria**: comentar as 73 linhas ``space`` de ``mods/aoe2/rules.txt`` como ``;space``, exatamente como especificado em 1.5.0.5. Um ``space`` omitido continua a valer ``0`` (sem ocupação abstrata), pelo que a restrição fica desactivada para o mod de AoE2 mas continua disponível para qualquer mod que a queira — descomentar uma linha repõe o limite para essa unidade. **A colisão física e as posições de formação não mudam**; isto desactiva apenas a capacidade abstrata por aliança. O teste de auditoria ``test_changelog_15.py::test_aoe2_and_res_rules_comment_out_unit_space`` passa agora para ambos os ficheiros de regras.
- **Escopo**: ``mods/aoe2/rules.txt`` (73 linhas ``space`` → ``;space``), ``soundrts/tests/test_changelog_15.py`` (o teste de auditoria existente passa).

**Corrigido: ``monk`` / ``missionary`` declaravam um ataque à distância inexistente**

- **Problema**: ambas as unidades têm ``rdg 0`` (sem arma à distância), mas as regras definiam na mesma ``rdg_cd 1.6`` / ``rdg_range 9`` (e ``rdg_range 7`` para o missionary). O ecrã de atributos mostrava por isso linhas enganadoras de "cooldown de distância 1.6 / alcance 9" numa unidade que não dispara, e a IA tratava os monges como unidades à distância. Os valores do missionary anulavam ainda os herdados de ``is_a monk``, sem qualquer propósito.
- **Melhoria**: definir ``rdg_cd 0`` / ``rdg_range 0`` em ``monk`` e ``missionary``. As suas operações "à distância" são regidas pelos seus próprios cooldowns e alcances (``a_conversion`` com ``time_cost 6``; ``heal_*`` com ``heal_cd 0.4`` e ``effect_range 9`` / ``heal_range 8``), que não são afectados.
- **Escopo**: ``mods/aoe2/rules.txt`` (``def monk`` e ``def missionary``).

**Corrigido: edifícios não transportadores mostravam atributos de transporte**

- **Problema**: ``passenger_attack_types`` era atribuído à classe base partilhada ``Building`` em vez de a cada classe, pelo que os edifícios que não o definem — ``mining_camp``, ``lumbermill``, ``mill``, ``market``, ``house`` — herdavam-no por MRO do último edifício processado (normalmente ``aoe_castle``). O ecrã de atributos de uma mina mostrava por isso as "unidades atacáveis do contentor: archer_unit, peasant" do centro da cidade.
- **Melhoria**: duas camadas. A causa raiz está em ``CreatureAttributes.interpret``: um ``passenger_attack_types`` definido explicitamente passa agora a ser escrito no dicionário ``d`` da própria classe em vez de em ``cls = Building``, de modo que a cópia por classe via ``type(name, (base,), v)`` passa a ser sua proprietária. Como reforço, a camada de apresentação (``DisplayInterface._add_transport_container_attributes``) retorna já de imediato, a menos que a unidade tenha realmente ``transport_capacity > 0``. Os verdadeiros contentores de transporte (centro da cidade, castelo, torre de vigia) continuam a mostrar os atributos.
- **Escopo**: ``soundrts/worldunit/world_attributes.py`` (causa raiz), ``soundrts/attributes/display_interface.py`` (guarda de apresentação), ``soundrts/tests/test_transport_attributes_screen.py`` (2 testes de regressão: edifícios não transportadores não mostram nada, transportes reais mostram tudo).

**Corrigido: uma ranhura de computador com uma unidade por resolver era tratada como ranhura de fauna**

- **Problema**: ``computer_start_is_wildlife_only()`` recolhia as classes de unidade resolúveis de uma ranhura ``computer_only`` e devolvia ``all(...)``. Quando a classe de unidade da ranhura ainda era um token de texto por resolver (como ``npc_dauphin`` / ``npc_baudricourt`` na campanha), a lista recolhida ficava vazia — e ``all([])`` é ``True`` em Python. A ranhura era por isso classificada como fauna, saltava ``init_alliance``, a sua aliança mantinha-se ``None`` e ``relation_to`` continuava a devolver "neutral" ou "enemy" — a ranhura nunca podia receber ``accept_from ally``.
- **Melhoria**: uma lista ``unit_classes`` vazia é agora tratada explicitamente como "não é uma ranhura de fauna confirmada" e devolve ``False``, pelo que ``populate_map`` segue o caminho normal ``alliance = "ai"``.
- **Escopo**: ``soundrts/worldplayerbase/base.py``.

**Corrigido: o cálculo da ameaça inimiga (menace) podia falhar com um jogador não inicializado**

- **Problema**: o cálculo de menace percorria ``p.units`` de cada jogador inimigo. Em alguns percursos um ``Player`` inimigo ainda não tinha as unidades inicializadas, pelo que o atributo faltava e o ciclo levantava uma excepção.
- **Melhoria**: usar ``getattr(p, "units", None) or ()`` — a mesma forma defensiva já usada em ``worldplayercomputer.py``.
- **Escopo**: ``soundrts/worldplayerbase/perception.py``.

**Alterado: campanhas de AoE2 reequilibradas e retítuladas segundo as missões de DE**

- **Joan of Arc**: os títulos dos capítulos 8802–8807 usam agora os nomes oficiais das missões de AoE2 DE (An Unlikely Messiah, The Maid of Orleans, The Cleansing of the Loire, The Rising, The Siege of Paris, A Perfect Martyr) nos 13 idiomas da interface; o capítulo 4 recuperou o título de missão que lhe faltava, ``8805`` (The Rising), em vez de recorrer ao número do capítulo. As três linhas de colocação de ``joan_relic`` usam agora a ordem nativa do motor ``<item> <quantidade> <células…>``.
- **William Wallace**: recursos iniciais reajustados capítulo a capítulo (3: 100/200/500/0, 4: 250/200/450/200, 5: 500/400/500/400, 6: 500/500/500/500, 7: 200/200/800/200) para que cada lição seja jogável e o capítulo da Idade do Castelo possa mesmo pagar o seu castelo. O capítulo 5 passa agora a ser vencido também quando a torre de vigia inglesa é destruída, e os capítulos 5 e 7 declaram explicitamente a vitória juntamente com o objectivo concluído.
- **Escopo**: ``mods/aoe2/single/Joan of Arc/4.txt``; ``mods/aoe2/single/Joan of Arc/ui*/tts.txt`` (13 idiomas); ``mods/aoe2/single/William Wallace/{3,4,5,6,7}.txt``.

**Corrigido: o objectivo principal 2 do capítulo 5 de Joana d'Arc era uma fala de cut_scene, não uma missão**

- **Problema**: ``mods/aoe2/single/Joan of Arc/5.txt`` declarava ``(add_objective 2 8830)``, mas o identificador de texto ``8830`` é a linha de **cut_scene do capítulo 1** («O Delfim lê a carta e cai de joelhos. A França ressurgirá. A guerra pelo reino verdadeiramente começou, e Joana cavalga à sua frente.»). A lista de objectivos do F9 mostrava por isso um trecho de narração em vez de um objectivo completável. A causa raiz era uma colisão de identificadores: ``8830`` continha originalmente o texto do objectivo do capítulo 5 e mais tarde passou a ser uma linha de cut_scene por via de ``_tools/update_ch1_tts.py``, enquanto ``5.txt`` continuava a referenciá-lo.
- **Melhoria**: as descrições dos objectivos têm agora identificadores próprios e nunca são partilhadas com diálogos de cut_scene. Os três objectivos do capítulo 5 usam ``8856``-``8858`` («Tome Meung-sur-Loire» / «Tome Beaugency» / «Tome Jallains»), correspondendo às três cidades-ponte inglesas que o capítulo pede para tomar; os antigos objectivos 1 e 3 usavam ``8829`` / ``8831``, que descrevem outro conjunto de metas («Destruir o posto avançado inglês no baixo Loire» / «Destruir cada torre e castelo inglês») e não correspondiam ao jogo real. Os identificadores de objectivo do capítulo 2 (``8839`` / ``8853``-``8855``) foram também acrescentados a **todos os 13 idiomas de interface**: antes só existiam em ``ui-zh/tts.txt``, pelo que os jogadores de todos os outros idiomas liam os objectivos do capítulo 2 no texto de reserva em inglês.
- **Escopo**: ``mods/aoe2/single/Joan of Arc/5.txt`` (identificadores de objectivo alterados para 8856-8858), ``mods/aoe2/single/Joan of Arc/ui*/tts.txt`` (texto de objectivo acrescentado para 13 idiomas), ``soundrts/tests/test_joan_objective_tts_ids.py`` (novos testes de regressão).

**Corrigido: um detentor neutro deixa de iniciar a contagem regressiva da vitória**

- **Problema**: depois de entregues as três relíquias à catedral de Reims, o jogador de computador neutro (`Neutro 1`) ficava com todos os itens de vitória, e o motor o tratava como o lado vencedor, anunciando "a contagem regressiva de vitória do Neutro 1 começou, faltam 16 minutos e 40 segundos". Neutros de mapa e computadores de gatilho de campanha não são participantes da partida e não devem vencer por recolher itens de vitória.
- **Melhoria**: `soundrts/world_inventory_victory.py` passa a ter `_holder_can_win` , que o `controlling_team` consulta para cada detentor antes de declarar um vencedor: jogadores neutros (`neutral`), NPCs de campanha (`is_campaign_npc`) e jogadores não humanos em mapas de campanha ficam de fora. Os rivais controlados por computador em mapas normais não são afetados, de modo que a vitória por relíquias do AoE2 continua funcionando lá.
- **Escopo**: `soundrts/world_inventory_victory.py` (nova `_holder_can_win` , `controlling_team` corrigido), `soundrts/tests/test_inventory_victory.py` (novos testes de regressão).

**Adicionado: progresso dinâmico nos objectivos de missão (`0/3` → `1/3` → `3/3`)**

- **Problema**: os objectivos eram uma única descrição estática, sem forma de mostrar que uma parte já estava cumprida. O objectivo 1 do capítulo 4 de Joana d'Arc é "Entregue as três relíquias à catedral de Reims"; ao premir F9 via-se apenas a frase, sem saber quantas relíquias já tinham sido entregues.
- **Melhoria**: o motor procura agora o gatilho de conclusão por trás de um objectivo, reconhece as condições **de contagem** e avalia-as em tempo real, acrescentando o progresso como fragmento de texto literal a seguir à descrição do objectivo. As três condições de contagem reconhecidas são `npc_has_items` , `has_item` e `has_brought_item` ; um objectivo passa a mostrar o progresso assim que a acção de uma condição de contagem contém `objective_complete` . A locução por voz do F9 e o texto narrativo do HUD são actualizados em conjunto, e o progresso não exige alterações em nenhuma tabela de localização estática. `Objective.progress` mantém ainda um ponto de entrada para definir o progresso de forma explícita.
- **Escopo**: `soundrts/worldplayerbase/triggers.py` (novos `objective_progress` e `_counting_progress` ), `soundrts/objective_announce.py` (novo `objective_progress_parts` ), `soundrts/worldplayerbase/base.py` (o campo `Objective.progress` ), `soundrts/tests/test_objective_progress.py` (novos testes de regressão).

**Corrigido: o capítulo 4 de Joana d'Arc registava dois objectivos inexistentes**

- **Problema**: `mods/aoe2/single/Joan of Arc/4.txt` declarava `register_objective 1 2 3 4` , mas o capítulo só tem dois objectivos principais, pelo que o 3 e o 4 sobrantes deixavam entradas vazias na lista de objectivos.
- **Melhoria**: a declaração passa a ser `register_objective 1 2` , de acordo com os dois objectivos que existem de facto no capítulo; no mesmo mapa foi corrigida também uma referência `square_name` que apontava para um identificador de texto inexistente.
- **Escopo**: `mods/aoe2/single/Joan of Arc/4.txt` .

**Alterado: os conjuntos de arquitectura de AoE2 finalmente têm as suas próprias cores**

- **Problema**: a passada de arte em alta resolução da linha 1.4.9 instalou o *mesmo* sprite de teste em cada directório ``mods/aoe2/ui/map/<set>/`` e ``mods/aoe2/ui/icons/<set>/``, pelo que os oito conjuntos de arquitectura DE (europeu ocidental, europeu central, asiático oriental, mediterrânico, asiático central, sudeste asiático, mesoamericano, africano) eram desenhados de forma idêntica e as paletas de ``mods/aoe2/ui/architecture.txt`` não tinham qualquer efeito visível. Todos os jogadores viam um único conjunto de arte azul e cinzento, qualquer que fosse o conjunto pedido pelo mapa.
- **Melhoria**: a arte instalada é agora recalibrada por conjunto. Uma nova ferramenta, ``tools/tint_aoe2_arch_sets.py``, roda o tom dos píxeis opacos para a cor de destaque do conjunto e ajusta ligeiramente a saturação, de modo que cada conjunto de arquitectura se lê como o seu próprio esquema de cores, mantendo a sombra e o detalhe da arte real de AoE2. Os tons alvo dos oito conjuntos estão distribuídos pela roda de cores, e o resultado é reproduzível: voltar a correr a ferramenta sobre a arte anterior à recalibração devolve exactamente a arte versionada.
- **Escopo**: ``tools/tint_aoe2_arch_sets.py`` (ferramenta nova), ``mods/aoe2/ui/icons/<set>/*.png`` e ``mods/aoe2/ui/map/<set>/*.png`` (4496 ficheiros recalibrados nos oito conjuntos), ``soundrts/tests/test_aoe2_arch_set_art.py`` (novos testes de regressão: os oito conjuntos já não são idênticos píxel a píxel, e cada um tem a sua própria cor dominante).


1.5.1.4
-------

**Adicionado: campo de regras ``research_cost_tech_discount`` (desconto de custo de pesquisa por tecnologia e por slot)**

- **Problema**: em 1.5.1.3 o motor só tinha duas granularidades de custo de pesquisa: (1) ``research_cost_discount <phase> <pct>`` — desconto global por idade que afeta **todas** as pesquisas (p. ex. Chineses feudal -5%); (2) ``research_cost_zero_slot <slot> <tech>…`` — zera o slot de recurso indicado para as tecnologias indicadas (p. ex. tecnologias eco dos Vietnamitas). Para exprimir «Búlgaros: tecnologias do moinho -50% de comida» (apenas ``horse_collar / heavy_plow / crop_rotation``, **só** o slot de comida 0, **não** madeira/ouro/pedra) era preciso usar um hack — escrever ``research_cost 0 -50% 0`` e re-embrulhar com ``can_train`` — algo rebuscado e pouco amigável com as idades.
- **Melhoria**: acrescentar um novo campo de regras ``research_cost_tech_discount`` registado como tuplo de 4 ``(slot, pct, flat, [tech_names…])`` e empilhado no fim de ``apply_research_cost_modifiers``: por cada entrada cujo ``tech_name`` (ou qualquer pai ``is_a``) o jogador pesquise, multiplica o custo no ``slot`` indicado por ``1 + pct`` (``-50%`` ⇒ ×0,5) e **depois** subtrai ``flat``; é aditivo com o ``research_cost_zero_slot`` existente. Formato: ``research_cost_tech_discount <slot> <pct> <flat> <tech>…``; pode aparecer em qualquer cadeia ``on_phase``, num ``def`` de ``upgrade``, ou num bloco ``def <race>`` de civilização; ``pct`` aceita a cadeia estilo ``-33%`` (``pct * 100`` analisado por ``effect_bonus_parse``). **Não** colide com ``research_cost_discount`` (global por idade): ambos aplicam-se independentemente, o custo final é ``base × (1 + age_discount_pct) × (1 + tech_discount_pct) − zero_slot_value − tech_flat``.
- **Escopo**: ``soundrts/definitions.py`` (declaração do campo, opcional), ``soundrts/worldupgrade/effect_bonus_parse.py`` (lista ``_EXTRA_EFFECT_STATS`` + caminho de análise ``is_effect_bonus_stat``), ``soundrts/worldupgrade/attribute_effects.py`` (``AttributeEffectsMixin`` analisa e escreve ``player.research_cost_tech_discount_entries``), ``soundrts/world_civ_bonuses.py`` (``apply_research_cost_modifiers`` consome as entradas); ``doc_src/src/zh/mod/modding.rst`` (acrescentada a documentação do campo após a tabela de campos ``on_phase`` + um exemplo de ``def`` dos Búlgaros); ``mods/aoe2/rules.txt`` (aterragem no bloco ``def bulgarians``: ``on_phase dark_age research_cost_tech_discount 0 -50% 0 horse_collar heavy_plow crop_rotation``).

**Adicionado: 14 civilizações adicionais do AoE2 DE (Búlgaros → Romanos), completando o roster DE completo de 42**

- **Problema**: em 1.5.1.3 ``mods/aoe2/rules.txt`` trazia 14 civilizações tardias do DE (Godos, Persas, Eslavos, Cumanos, Hunos, Coreanos, Maias, Indostanos, Espanhóis, Magiares, Poloneses, Italianos, Boêmios, Turcos), que somadas às 13 originais + Saracenos davam 28 civilizações; as restantes 14 civilizações do DE (Búlgaros, Lituânios, Tártaros, Berberes, Etíopes, Khmer, Malaios, Birmaneses, Borgonheses, Sicilianos, Arménios, Georgianos, Incas, Romanos) só tinham campos esparsos em ``res/rules.txt`` — sem blocos ``def`` completos, sem unidades únicas, sem tecnologias únicas, sem planos de IA. O bloco ``def`` dos Saracenos estava presente desde 1.5.1.0, mas ``mods/aoe2/ai.txt`` não tinha nenhum dos 5 ``def`` IA por dificuldade, pelo que escolher Saracenos caía na IA predefinida.
- **Melhoria**: em ``mods/aoe2/rules.txt`` completar as 14 civilizações (Búlgaros / Lituânios / Tártaros / Berberes / Etíopes / Khmer / Malaios / Birmaneses / Borgonheses / Sicilianos / Arménios / Georgianos / Incas / Romanos) com blocos ``def`` completos (edifícios / unidades / tecnologias / voz de facção) conforme o design DE: bónus de ``on_phase`` (escura / feudal / castelo / imperial / equipa), ``can_research``, ``can_train``, relações ``is_a``; o -50% de comida dos Moinhos dos Búlgaros aterra via o novo campo ``research_cost_tech_discount``. Sincronização de ``mods/aoe2/ai.txt``: (1) apagar o duplicado morto de 260 linhas de ``incas + romans`` no fim; (2) acrescentar os 5 ``def`` IA completos ``saracens_beginner / intermediate / advanced / expert / nightmare`` (estilo Britons, ``longbowman`` trocado por ``mameluke``); (3) as 41 civilizações existentes × 5 dificuldades = 205 ``def`` + 5 ``def`` dos Saracenos = 210 ``def`` todos presentes. O conjunto ``_VIL`` de ``soundrts/tests/test_aoe2_ai_get_aliases.py`` passa de 5 nomes de aldeão para 19 (cobrindo os 14 type-names de aldeão dedicado das 21 civilizações com aldeão dedicado); o ``test_aoe2_ai_txt_dark_vil_targets_above_de_start`` que antes falhava agora é 10/10 verde.
- **Escopo**: ``mods/aoe2/rules.txt`` (14 blocos ``def`` completos de civilização + aterragem de ``research_cost_tech_discount`` dos Moinhos dos Búlgaros), ``mods/aoe2/ai.txt`` (remoção do duplicado de 260 linhas + adição das 5 dificuldades dos Saracenos), ``soundrts/tests/test_aoe2_ai_get_aliases.py`` (``_VIL`` 5→19), ``soundrts/world_civ_bonuses.py`` (``apply_research_cost_modifiers`` consome ``research_cost_tech_discount_entries``), ``soundrts/worldupgrade/attribute_effects.py`` (caminho de análise), ``soundrts/worldupgrade/effect_bonus_parse.py`` (declaração de campo ``_EXTRA_EFFECT_STATS``), ``doc_src/src/zh/mod/modding.rst`` (documentação do campo ``research_cost_tech_discount`` + exemplo de ``def`` dos Búlgaros).

1.5.1.3
-------

**Adicionado: 14 civilizações tardias do AoE2 Definitive Edition**

- **Problema**: as 14 civilizações adicionadas mais tarde no AoE2 DE (Godos, Persas, Eslavos, Cumanos, Hunos, Coreanos, Maias, Indostanos, Espanhóis, Magiares, Poloneses, Italianos, Boêmios, Turcos) tinham em 1.5.1.2 apenas campos esparsos em ``res/rules.txt`` — sem blocos ``def`` completos, sem árvore tecnológica, sem unidades únicas, sem tecnologias únicas, sem voz de facção. Quem as escolhesse em campanhas estilo DE ou mapas aleatórios notava imediatamente unidades faltando, tecnologias faltando e voz em silêncio.
- **Melhoria**: em ``mods/aoe2/rules.txt`` implementam-se por completo as 14 civilizações (38 blocos ``def``: 14 identidades de civilização + 9 defs compartilhados de edifícios/tecnologias) com todos os bônus de ``on_phase`` (escura/feudale/castelo/imperial/equipe), ``can_research``, ``can_train``, ``is_a`` conforme o design DE. As unidades únicas (Huskarl, Elefante de Guerra, Boyardo, Kipchak, Tarkhan, Carro de Guerra, Arqueira de Penas, Conquistador, Huszar Magiar, Huszar Alado, Besteiro Genovês, Carro Hussita, Janízaro) vivem em ``mods/aoe2/ui/style.txt`` como ``def <unit>`` + ``title 9014+``, totalmente alinhadas com o design das 13 civilizações originais «unidade + unidade elite compartilhando title 8000+». Os aldeões adotam a abordagem «``def <civ>_villager`` def independente + ``title 8159`` rótulo compartilhado de aldeão»: os ``def`` das 14 civilizações dão às referências ``peasant <civ>_villager`` / ``on_phase`` de ``rules.txt`` seu próprio type_name, mas a leitura vocal usa uniformemente 8159 («aldeão»). ``mods/aoe2/ai.txt`` +2086 linhas cobre os planos de IA das 14 civilizações (alocação de aldeões, esquadrões militares, prioridades de pesquisa). Os 13 ``ui-xx/tts.txt`` refletem as introduções das 14 civilizações (IDs 8700-8713) e os rótulos compartilhados de unidades únicas / elite (IDs 8334-8345).
- **Escopo**: ``mods/aoe2/rules.txt``, ``mods/aoe2/ai.txt``, ``mods/aoe2/ui/style.txt``, ``mods/aoe2/ui/tts.txt``, 13 ficheiros ``mods/aoe2/ui-xx/tts.txt``.

**Adicionado: 5 novos campos dirigidos por regras (de ponta a ponta, do motor à documentação de modding)**

- **Problema**: em 1.5.1.2 o motor não tinha um ponto de entrada dirigido por regras para esses 5 mecanismos DE / tardios: (1) estilo Kipchak / Conquistador de DE «disparar em movimento»; (2) unidades de guarda DE que contra-atacam à vista (sem perseguir através de casas); (3) tecnologia única Cuman Mercenaries «construir um 2º Centro da Cidade na Idade Feudal»; (4) Huns Atheism «as relíquias nunca se perdem ao se destruir o mosteiro»; (5) bônus de recompensa do carro comercial DE (efeitos de civilização percentuais estilo Rota da Seda).
- **Melhoria**: 5 novos campos, todos seguindo a cadeia completa «declaração em ``definitions.py`` + consumidor no motor + aterragem em ``mods/aoe2/rules.txt`` + sincronização em ``modding.rst``»:
    - ``can_fire_on_move`` (``int`` 0/1, padrão 0): quando uma unidade à distância em ``MoveAction`` encontra um inimigo dentro de ``rdg_range``, **não** pára para mirar; continua fechando a distância enquanto mira automaticamente no hostil mais próximo em alcance. Implementado em ``world_movement.py`` (ramo de colisão de movimento) + ``worldaction.py`` (novo ``_fire_on_move_if_applicable``). Usado por Kipchak / Conquistador de DE.
    - ``agro_on_sight`` (``int`` 0/1, padrão 1, num ``def`` de unidade): uma unidade de guarda (``ai_mode == "guard"``) com ``formations 1`` que avista um inimigo toma ``_stand_ground_target()`` e depois ``_attack``, mas **não** persegue por conta própria através de casas; conserva-se o caminho de contra-ataque ``last_attacker``. Usado por Godos / Teutões de DE e outras civilizações de «manter-se firme ao contato». (Já documentado em 1.5.0.x modding.rst; este lançamento apenas o reutiliza.)
    - ``allow_extra_town_center`` (``int`` 0/N, padrão 0, num ``def`` de ``upgrade``): após a pesquisa, ``Upgrade.upgrade_player`` incrementa ``player.town_center_max`` em N (padrão 1). O limite futuro de construção de CC lê ``player.town_center_max``; padrão 1 (inalterado). Usado por Cuman Mercenaries de DE.
    - ``relic_loss_immunity`` (``int`` 0/1, padrão 0, num ``def`` de ``upgrade``): após a pesquisa, ``Upgrade.upgrade_player`` define ``player.relic_loss_immunity = 1``; o caminho de perda por mosteiro em ``world_relic.py`` consulta este sinalizador e mantém as relíquias. Usado por Huns Atheism de DE.
    - ``trade_reward_bonus_pct`` (``float``, percentagem, num ``def`` de ``upgrade`` ou cadeia ``on_phase``): ``attribute_effects.AttributeEffectsMixin`` analisa-o como lista ``player.trade_reward_bonus_pct`` (aditiva) por jogador, consultada na liquidação do mercado / carro comercial. Usado por Italians Silk Road de DE e efeitos similares.
- **Escopo**: ``soundrts/definitions.py`` (declarações), ``soundrts/worldunit/world_movement.py``, ``soundrts/worldunit/world_ai_decision.py``, ``soundrts/worldaction.py``, ``soundrts/worldupgrade/base.py``, ``soundrts/worldupgrade/attribute_effects.py``, ``soundrts/worldupgrade/effect_bonus_parse.py``; ``doc_src/src/zh/mod/modding.rst`` (documentação de 4 novos campos com 4 exemplos ``def``); ``mods/aoe2/rules.txt`` (aterragem dos campos das 14 civilizações).

**Correção: os avisos de abertura do modo tratado «Tratado X minutos / Tratado em vigor, sem atacar» eram cortados**

- **Problema**: em 1.5.1.2, ``srv_quit`` chamava ``voice.silent_flush()`` ao sair, e a semântica de ``silent_flush`` é «esvazia a fila mas **não** espera que a voz restante termine» — o que causava dois bugs visíveis: (1) nas aberturas com modo tratado, «Tratado 5 minutos / Tratado em vigor, sem atacar» era silenciosamente engolido pelo caminho de silent-flush logo após a voz de objetivo/facção, então os jogadores nunca ouviam o aviso do tratado antes de entrar no jogo; (2) quando os jogadores saíam (guardando progresso), o aviso de «progresso guardado» também era engolido, e o ecrã de estatísticas que se segue a ``_record_stats`` chegava ao dispositivo de áudio mesmo enquanto o mundo estava a desmontar, portanto a ordem da voz ficava emaranhada.
- **Melhoria**: (1) ``srv_quit`` agora usa ``voice.flush()`` (drena a fila sincronamente) antes de sair, de modo que o aviso de «progresso guardado» termina nos fluxos de saída-com-guardado; (2) as aberturas com modo tratado em ``srv_start_game`` enfileiram sincronamente o aviso de tratado ``TREATY + minutes + MINUTES + TREATY_ACTIVE`` e chamam ``voice.flush(interruptible=True)`` após a voz de objetivo/facção mas antes de ``world.loop`` arrancar — o jogador pode premir qualquer tecla para saltar mas por defeito ouve o anúncio completo de «Tratado X minutos, sem atacar»; (3) após ``game._record_stats`` e antes de ``game.post_run()`` chama-se ``voice.flush()`` para que o último segmento (voz de saída-guardada ou pós-jogo) termine antes do mundo desmontar.
- **Escopo**: ``soundrts/clientgame/game_interface_base.py`` (caminhos ``srv_quit``, ``srv_start_game``, ``post_run``).

1.5.1.2
-------

**Mudança: Python atualizado para 3.12.8 com um pequeno ganho de desempenho**

- **Problema**: a release era publicada antes com Python 3.11.8. O CPython 3.12 introduziu um interpretador adaptativo com especialização que aquece os call sites inline mais quentes, o que combina bem com os loops apertados por tick do SoundRTS (perception, decisão de IA, targeting). Continuar rodando no interpretador 3.11 deixava na mesa alguns pontos percentuais de desempenho, visíveis principalmente em partidas longas de cw1 com ~1500 unidades, onde o p95 por tick e o TPS com armies grandes eram o gargalo.
- **Mudança**: o runtime Python suportado sobe para 3.12.8. Os builds Windows e a CI já miram 3.12 (``.github/workflows/build-game.yml``); ``README.txt``, ``soundrts.bat`` e os scripts MSVC ficam alinhados com 3.12. O pacote cx_Freeze é reempacotado em 3.12.8, para que o usuário final pegue o novo interpretador sem um passo extra de instalação. Na corrida headless de cw1 de 20 minutos, a mediana por tick cai de ~44 ms (3.11.8) para ~41 ms (3.12.8) — cerca de 7 % de ganho — e o p95 cai de ~135 ms para ~95 ms (~30 % de ganho). O TPS com armies grandes no final da partida sobe cerca de 30 %. Nenhuma mudança de código foi necessária; o ganho vem do próprio interpretador.
- **Escopo**: ``README.txt``, ``soundrts.bat``, ``build_msvc.cmd``, ``.github/workflows/build-game.yml`` e o pacote cx_Freeze da 1.5.1.2.


1.5.1.1
-------

**Mudança: o minimapa Ctrl+F2 não trava mais em mapas enormes**

- **Problema**: em mapas enormes como ``ms1000`` (1000×1000), abrir o minimapa com Ctrl+F2 fazia a média por tick saltar de 9 ms para 635 ms (p95 chegando a 1746 ms). O ``cProfile`` localizou dois pontos quentes: ``clientgamegridview._display()`` iterava ``for xc in range(cols): for yc in range(rows)`` sobre o milhão inteiro de células a cada frame (incluindo ``grid[(xc,yc)]`` e um milhão de chamadas a ``pygame.draw.rect`` por frame); e a chave de cache do terreno em ``_draw_minimap`` continha ``len(obs)/len(before)``, de modo que bastava o conjunto de neblina crescer uma única célula por tick para invalidar a cache e forçar uma reconstrução completa do milhão de células.
- **Mudança**: o minimapa agora é desenhado em duas etapas. A camada base do terreno (que depende apenas de ``square.type_name`` + ``high_ground`` e nunca muda depois que o mapa é carregado) é cacheada de forma independente e só é reconstruída quando ``(cols, rows, cell)`` realmente mudam. A camada de neblina usa ``id(obs)/id(before)`` como chave de snapshot: se a referência do conjunto não muda, a superfície anterior é reutilizada, e só quando ``update_perception`` troca o conjunto (na prática, a cada ~4 ticks) o diff ``prev_obs ^ obs`` repinta apenas as células cujo estado de fato mudou. O ``_display()`` do mapa principal e a passada de linhas de grade agora iteram apenas o intervalo ``xc/yc`` visível na câmera atual, em vez de varrer o mapa inteiro. No ``ms1000`` a média por tick do Ctrl+F2 cai de 635 ms para 3,5 ms (speedup de ~180x); o p95 cai de 1746 ms para 5 ms. Sem regressões em ``ms500`` nem em ``cw1``.
- **Escopo**: ``soundrts/clientgamegridview.py`` (``_display``, ``_draw_minimap``, ``__init__``).


1.5.1.0
-------

**Mudança: Saves agora funcionam em mapas enormes sem esgotar o stack C**

- **Problema**: O salvamento usava ``cloudpickle`` para serializar todo o grafo de objetos ``World``. Em mapas muito grandes (ex. 500x500, 1000x1000), o grafo de caminhos ``World.g``, os caches de vizinhos ``Square.neighbors``, as cadeias de referências de combate ``last_attacker`` e os buckets ECS formavam dezenas de milhares de níveis de recursão de objetos. A travessia depth-first do cloudpickle esgotava o stack de chamadas C, causando falhas no salvamento ou travamento do programa.
- **Mudança**: Adicionado ``soundrts/save_pickle.py``. O módulo remove do ``__getstate__`` os índices reconstruíveis e as referências transitórias (``World.g``, ``Square.neighbors``, ``last_attacker``, buckets ECS, etc.), conservando apenas os dados de estado essenciais do jogo. ``__setstate__`` reconstrói tudo ao carregar. Agora os mapas 500x500 e 1000x1000 salvam e carregam corretamente.
- **Escopo**: ``soundrts/save_pickle.py``; ``soundrts/worldroom.py``; ``soundrts/world/world_core.py``; ``soundrts/worldaction.py``; ``soundrts/worldplayerbase/base.py``; ``soundrts/tests/test_save_resume_pickle.py``.

**Mudança: mapas enormes não conectam mais início e fim como atalho perimetral**

- **Problema**: os mapas gerados `ms200`, `ms500` e `ms1000` incluíam entradas de borda 1-based `(N, linha)` / `(col, N)` em suas linhas `west_east_paths` / `south_north_paths`. Após a reescrita 1-based a 0-based de `_normalize_square_token`, essas entradas viram `(N-1, linha)` e disparam o ramo de portal `cx+1 == nb_columns` em `_create_we_passage`, que as envelopa silenciosamente de volta a `(0, linha)`. O resultado era um anel toroidal oculto na borda: um jogador podia alcançar o canto adversário em 1-2 passos caminhando pela borda, contornando todos os gargalos do centro.
- **Mudança**: removidas todas as entradas de borda `(N, linha)` / `(col, N)` / `(0, linha)` / `(col, 0)` dos três mapas. `tools/gen_ms500.py` agora usa `range(1, n)` para os corredores principais (em vez de `range(1, n+1)`) e descarta ramos secundários cuja âncora aleatória caia na borda 0 / N, de modo que uma nova execução com a mesma seed não reintroduza o wrap. As distâncias mínimas entre cantos iniciais voltam a ser "atravessando o mapa" (cantos adjacentes ~160 / 400 / 800 passos, diagonais ~320 / 800 / 1600), sem atalho perimetral.
- **Escopo**: `res/multi/ms200.txt`; `res/multi/ms500.txt`; `res/multi/ms1000.txt`; `tools/gen_ms500.py`; `soundrts/tests/test_ms_maps_no_wrap.py`.

**Mudança: Desempenho do hot path de percepção**

- **Problema**: ``_update_perception_and_memory`` reconstruía incondicionalmente todo o dicionário ``current_unit_positions`` e sobrescrevia ``_last_unit_positions`` a cada tick, mesmo quando nenhuma unidade havia se movido. Em mapas enormes como ``ms500`` a função é chamada dezenas de milhares de vezes por segundo, e a alocação e cópia do dicionário consumiam o orçamento da thread principal sem necessidade.
- **Mudança**: primeiro é calculado um fold agregado (soma do ``pos_hash`` das posições das unidades); o dicionário ``current_unit_positions`` só é alocado e preenchido quando o agregado muda em relação ao tick anterior. A atribuição ``self._last_unit_positions = current_unit_positions`` é protegida por ``position_changed``; ticks sem alterações pulam a atribuição por completo. O tempo de wall-clock de ``_update_perception_and_memory`` cai de forma perceptível em ms500 e mapas enormes similares.
- **Escopo**: ``soundrts/worldplayerbase/perception.py`` (``_update_perception_and_memory``, ``_last_unit_positions``, ``current_unit_positions``, ``position_changed``).


1.5.0.9
-------

**Mudança: Tab prioriza carcaças de animais na casa**

- **Problema**: Após matar um animal, o ``food_carcass`` / ``food_livestock`` que cai é um depósito de comida de uso único, mas ``_priority`` ordenava por ``resource_id`` (ouro → pedra → comida). Quando a carcaça caía perto de uma mina de ouro ou pedra, Tab pulava a carcaça no primeiro ciclo e ficava difícil de localizar.
- **Mudança**: Adicionado um ramo de carcaça em ``_priority`` entre pickup (0.25) / inimigo (0.5) e os demais depósitos (≥1.0) com prioridade fixa ``p = 0.75``. Tab agora pousa na carcaça de comida independentemente de quais outros depósitos compartilhem a casa.
- **Escopo**: `soundrts/clientgame/game_unit_control.py`; `soundrts/tests/test_tab_target_carcass_priority.py`.

1.5.0.8
-------

**Mudança: nenhum ataque automático da IA durante o tratado em qualquer modo**

- **Problema**: ``AttackOrder.execute`` já tinha um portão de tratado, mas as decisões da IA (``_attack()``) e ``AttackAction.update()`` em andamento ainda podiam emitir/continuar ataques contra unidades inimigas. Após corrigir o modo guarda, mudar camponeses para modo perseguidor/defensivo/ataque os fazia engajar e matar inimigos automaticamente durante o tratado.
- **Mudança**: Adicionada uma verificação de ``treaty_until_time`` no início de ``AttackActionMixin._attack()`` e de ``AttackAction.update()``. Unidades inimigas de jogadores são bloqueadas (com isenção para ``is_wildlife_unit``) e ``AttackAction`` em andamento contra inimigos são concluídos. Todos os modos de IA (guarda/perseguição/defensivo/ataque) não podem mais atacar automaticamente inimigos durante o tratado.
- **Escopo**: ``soundrts/combat/attack_action.py``; ``soundrts/worldaction.py``.

**Mudança: modo defensivo não recua durante o tratado**

- **Problema**: O modo defensivo fugia com uma ordem ``go`` quando o equilíbrio era desfavorável. Durante o tratado, um inimigo se aproximando não deveria fazer nossas unidades recuarem automaticamente; isso não corresponde ao design do modo Treaty de AoE2 DE.
- **Mudança**: Adicionada uma isenção de tratado à condição de recuo em modo defensivo em ``decide()``. Nenhuma unidade de IA pode fugir de uma ameaça enquanto ``treaty_until_time`` estiver em vigor.
- **Escopo**: ``soundrts/worldunit/world_ai_decision.py``.

1.5.0.7
-------

**Mudança: fauna pode ser caçada durante o tratado**

- **Problema**: O modo Treaty de AoE2 DE permite caçar, mas as verificações de ``treaty_until_time`` nos cinco portões bloqueavam ordens de ataque, aplicação de dano, dano AOE, dano a alvo único e seleção de alvo da IA, então não era possível atingir cervos durante o tratado.
- **Mudança**: Adicionada uma isenção de ``is_wildlife_unit`` aos cinco portões do tratado. Em ``AttackOrder.execute``, ``receive_hit``, AOE, dano a alvo único e ``can_attack``, se o atacante ou o alvo for fauna ``is_huntable`` / ``herdable``, a ação é permitida. Ataques reais jogador-contra-jogador continuam bloqueados.
- **Alcance**: ``worldorders/movement.py``; ``combat/damage_effects.py``; ``worldunit/world_status_update.py``; ``worldunit/world_ai_decision.py``; ``test_changelog_1422_treaty_coop.py``.

**Mudança: o painel Ctrl+F2 mostra a ocupação aliada**

- **Problema**: O painel de informações da quadrícula (Ctrl+F2) mostrava o uso de square-space das unidades próprias numa quadrícula, mas não o das aliadas. Os jogadores não conseguiam saber, sem tentar, por que uma quadrícula rejeitava as suas ordens: eram eles ou um aliado que a tinha enchido?
- **Mudança**: Quando a quadrícula consultada tem unidades aliadas a consumir square-space, é acrescentada uma linha extra ``Space (ally): X / Y`` abaixo da linha das unidades próprias. A capacidade (``Y``) é o ``square_space`` da quadrícula; a contagem (``X``) é a parte ocupada por aliados (arredondada por excesso para unidades inteiras). Linhas com ocupação aliada zero são omitidas para manter o painel silencioso no caso comum. A linha é apenas visual: o TTS nunca a lê.
- **Alcance**: ``soundrts/clientgamegridview.py``.

**Mudança: o patrol anuncia "sem espaço" quando as quadrículas de destino e de saída estão cheias**

- **Problema**: ``_on_square_space_blocked`` só disparava quando a unidade chegava à quadrícula de *destino* e a encontrava cheia. Numa rota de patrulha (p. ex. 1 → 2 → 3 → 1), se a unidade já estava na quadrícula de destino e uma quadrícula *vizinha* da rota ficava cheia, a ordem silenciosamente encravava sem qualquer aviso, deixando o jogador sem saber por que a unidade tinha parado.
- **Mudança**: Adicionado um segundo ramo a ``_on_square_space_blocked``: se a unidade já está na quadrícula de destino e qualquer ``new_place`` adjacente da rota não tem square-space suficiente, a ordem também é marcada como impossível com ``not_enough_space`` e a unidade para, com o mesmo limitador de anúncio único (``_notified_square_space``). A ordem continua a falar apenas uma vez por ordem, independentemente de quantas quadrículas estão bloqueadas.
- **Alcance**: ``soundrts/worldunit/world_movement.py``; ``soundrts/tests/test_unit_square_space.py``.

1.5.0.6
-------

**Mudança: o alcance do sino da vila é o edifício clicado**

- **Problema**: Tocar qualquer edifício ``town_bell`` unia o ``town_bell_range`` de todos os sinos. Tocar a1 metia em b3 aldeões que só estavam nas duas casas de b3.
- **Mudança**: ``ring_town_bell`` mede ``town_bell_range`` só a partir do edifício clicado (AoE2 continua com ``24`` metros como equivalente local de cerca de 25 casas). Os trabalhadores nesse raio entram no edifício guarnecível mais próximo com espaço. ``workers_to_garrison`` exige esse edifício.
- **Alcance**: ``world_town_bell.py``; ``worldorders/immediate.py``; ``test_town_bell.py``; ``test_changelog_15.py``.

1.5.0.5
-------

**Mudança: caminho quente sem janela**

- **Problema**: Com muitas IAs, ``known_enemies`` percorria todas as unidades interiores e chamava ``container_visible_from_place`` por casa; o isco do javali, água/anfíbio e ``can_reach`` recalculavam a cada turno; ``update`` reimportava ``VIRTUAL_TIME_INTERVAL``.
- **Mudança**: ``index_inside_units_visible_from_places`` indexa por casa. ``known_enemies`` usa ``_enemy_inside_index``. O isco, transportes de água/ar e ``can_reach`` usam ``_play_memo_get``. Mapas terrestres saltam trabalhadores de água e desembarques anfíbios. ``menace_versus`` usa ``getattr``. ``VIRTUAL_TIME_INTERVAL`` é importado ao nível do módulo.
- **Alcance**: ``open_container.py``; ``worldplayerbase/perception.py``; ``worldplayerbase/base.py``; ``save_pickle.py``; ``combat/targeting.py``; ``worldplayercomputer.py``; ``world/world_game.py``; ``worldunit/world_ai_decision.py``; ``test_attack_inside_chance.py``; ``test_ai_naval_skip.py``; ``test_changelog_15.py``.

**Mudança: AoE2 e as regras base comentam o space das unidades**

- **Problema**: O ``space`` da unidade ocupava capacidade abstrata por aliança, por isso um exército grande não cabia numa casa.
- **Mudança**: As linhas ``space`` em ``mods/aoe2/rules.txt`` e ``res/rules.txt`` ficam comentadas como ``;space``. Se omitido, ``space`` continua ``0`` (sem ocupação abstrata). Colisão física e ranhuras de formação não mudam. Descomente para restaurar os limites de capacidade.
- **Alcance**: ``mods/aoe2/rules.txt``; ``res/rules.txt``; ``test_changelog_15.py``.

**Mudança: invocações que expiram não contam como baixas**

- **Problema**: Ao esgotar ``time_limit``, os efeitos chamavam ``die()`` e somavam ``lost``. Invocações normais usavam ``on_disappear``, mas ``lang_add_units`` ainda as punha em ``produced``, por isso sobrevivência e produção inimiga saíam distorcidas por tropas temporárias.
- **Mudança**: O expirar ``on_disappear`` não soma ``lost``; ``uncount_expired_unit_produced`` reverte ``produced``. O tempo dos efeitos também usa ``on_disappear``. Morte em combate continua a contar ``lost`` / ``killed``.
- **Alcance**: ``worldplayerstats.py``; ``worldunit/world_status_update.py``; ``worldunit/worldeffect.py``; ``worldunit/world_attributes.py``; ``worldunit/worldcreature.py``; ``test_score_breakdown.py``; ``test_changelog_15.py``; ``score-grading-system.rst`` e ``score-and-grades.rst`` nas cinco línguas.

1.5.0.4
-------

**Mudança: os campos de acerto passam a mdg_hit_rate / rdg_hit_rate**

- **Problema**: o acerto nas rules era ``mdg_cover`` / ``rdg_cover`` (0 = 100%), fácil de confundir com o ocultamento de terreno ``cover`` / ``cover_vs``.
- **Mudança**: Passam a ``mdg_hit_rate`` / ``rdg_hit_rate``, mais ``*_hit_rate_vs``, ``*_hit_rate_on_terrain``, ``*_hit_rate_bonus``. Sem aliases ``*_cover``. O ``cover`` / ``cover_vs`` de terreno não muda. Os ids TTS continuam ``MDG_COVER``; o ``msgid`` gettext passa a ``mdg_hit_rate_vs`` / ``*_hit_rate_on_terrain``.
- **Alcance**: ``combat/hit_miss.py``; ``definitions.py``; ``worldunit``; ``mods/aoe2/rules.txt``; ``i18n/tts.pot``; ``tts-*.po``; ``test_unit_vs_params_runtime.py``; ``test_changelog_15.py``; ``modding.rst`` nas cinco línguas.

**Mudança: os campos de esquiva passam a mdg_dodge_rate / rdg_dodge_rate**

- **Problema**: a esquiva nas rules era ``mdg_dodge`` / ``rdg_dodge``, fácil de confundir com os sons de esquiva de style ``mdg_dodge`` / ``rdg_dodge`` e o ``dodge_vs`` de terreno.
- **Mudança**: Passam a ``mdg_dodge_rate`` / ``rdg_dodge_rate``, mais ``*_dodge_rate_vs``, ``*_dodge_rate_on_terrain``, ``*_dodge_rate_bonus``. Sem aliases de atributo. O ``dodge_vs`` de terreno e os sons de esquiva de style não mudam. Os ids TTS continuam ``MDG_DODGE``; o ``msgid`` gettext passa a ``mdg_dodge_rate_vs`` / ``*_dodge_rate_on_terrain``.
- **Alcance**: ``combat/hit_miss.py``; ``definitions.py``; ``worldunit``; ``worldweapon.py``; ``i18n/tts.pot``; ``tts-*.po``; ``test_unit_vs_params_runtime.py``; ``test_changelog_15.py``; ``modding.rst`` nas cinco línguas.

**Mudança: as filas de formação são totalmente definidas nas rules**

- **Problema**: os nomes das filas estavam fixos em ``melee`` / ``ranged`` / ``siege``. A procura ``formation_rank_*``, o recurso por alcance, a frente de combate e as etiquetas de voz não se podiam mudar de nome nem acrescentar uma quarta fila.
- **Mudança**: ``def parameters`` lista as filas em ``formation_ranks`` (se omitido, os nomes inferem-se das chaves ``formation_rank_<nome>``). Cada nome tem uma tabela ``is_a`` ``formation_rank_<nome>``. Opcionais ``formation_default_rank``, ``formation_range_rank`` (quando ``rdg_range`` é maior que ``mdg_range``) e ``formation_front_rank``. A frente de combate usa a primeira fila de ``ranks`` da formação atual. Um ``class formation`` sem ``ranks`` usa ``formation_ranks``. Nomes próprios usam ``title`` de style; ``melee`` / ``ranged`` / ``siege`` mantêm TTS interno. O mod AoE2 escreve explicitamente ``formation_ranks melee ranged siege``.
- **Alcance**: ``world_formation.py``; ``definitions.py``; ``mods/aoe2/rules.txt``; ``test_world_formation.py``; ``test_changelog_15.py``; ``modding.rst`` nas cinco línguas.

1.5.0.3
-------

**Mudança: bónus de formação só após chegar ao lugar**

- **Problema**: mudar de formação ligava ``_formation_combat_spec`` de imediato. Quem ainda andava para os novos lugares já usava o ``mdg`` / ``speed`` e o ``mdg_vs`` de formação novos, logo o bónus mudava sem tempo de reorganizar.
- **Mudança**: ``formation_ranks_formed`` usa o mesmo raio de chegada do combate (``FORMATION_SLOT_ARRIVE_MM``, ou ``radius + 50``, o maior). Flats, velocidade e contrariedades por nome de formação só no lugar; não a caminhar. ``keep_pace`` mantém-se durante o percurso. Partir filas, perseguir e fogo concentrado continuam sem bónus.
- **Alcance**: ``world_formation.py``; ``worldunit/world_attributes.py``; ``worldunit/world_movement.py``; ``test_world_formation.py``; ``test_changelog_15.py``.

**Mudança: aggro do javali ``agro_on_sight`` (AoE2 DE)**

- **Problema**: com ``formations 1``, ``guard`` é manter posição e dispara a inimigos ao alcance. Os javalis mordiam na mesma casa sem serem atingidos, e javalis vizinhos juntavam-se.
- **Mudança**: inteiro de rules ``agro_on_sight`` (omissão ``1``). ``0`` salta ``formation_stand_ground`` / ``unit_agro_on_sight``, luta só contra ``last_attacker``, e ``_notify_units_in_place`` não partilha aggro com essa unidade. Cervo / ovelha / javali põem ``agro_on_sight 0``; predadores ``1`` ou omitem. Depois de um golpe, ``pursue_attacker`` ainda atrai ao centro da cidade.
- **Alcance**: ``definitions.py``; ``world_formation.py``; ``worldunit/world_ai_decision.py``; ``worldunit/worldcreature.py``; ``res/rules.txt``; ``test_hunting.py``; ``test_world_formation.py``; ``test_changelog_15.py``.

**Mudança: mdg_vs–rdf_vs de formação pode contrariar outra formação**

- **Problema**: ``mdg_vs`` / ``rdg_vs`` / ``mdf_vs`` / ``rdf_vs`` em ``class formation`` só procuravam tipos de unidade, portanto uma linha não podia contrariar uma cunha por formação.
- **Mudança**: Enquanto as filas se mantêm, essas chaves vs também coincidem com o nome ``class formation`` atual do outro (ex. ``formation_wedge``) e a forma (``cone`` / ``wedge`` / ``arc``, …). O vs por tipo de unidade e o vs de formação somam-se; se várias chaves de forma coincidirem, vale só a mais específica (nome do tipo, depois alias, depois ``shape`` canónico). Escrevem-se identificadores, não títulos traduzidos. Sem bónus se o outro partiu as filas, persegue ou concentra fogo. Os quatro tipos AoE2 continuam sem contrariedades.
- **Alcance**: ``world_formation.py``; ``damage_calculation.py``; ``formation_detail.py``; ``test_world_formation.py``; ``test_changelog_15.py``.

1.5.0.2
-------

**Mudança: a duração do tratado alinha Age of Empires II DE, com opção personalizada**

- **Problema**: o tratado pré-jogo só oferecia 0/5/10/15/20 minutos; 20 era curto demais para partidas lentas, e valores como 12 ou 75 obrigavam a escolher o degrau mais próximo.
- **Mudança**: as opções coincidem com AoE2 DE: ``TREATY_MINUTE_CHOICES`` são passos de 5 minutos até 60, mais 90. Abaixo das predefinições, «tratado personalizado» aceita um inteiro de 5 a 90 (``parse_custom_treaty_minutes``); fora do intervalo ou não inteiro: bipe e volta ao menu do tratado; Esc cancela da mesma forma. O protocolo ainda converte minutos em milissegundos; valores acima de 90 são limitados a 90.
- **Alcance**: ``treaty.py``; ``clientservermenu.py``; ``clientmain.py``; ``randommap_menu.py``; ``game.py``; ``serverroom.py``; ``msgparts.py`` ``ENTER_TREATY_MINUTES``; ``test_changelog_1422_treaty_coop.py``; ``test_changelog_15.py``.

**Mudança: formações guiadas por regras (class formation genérico)**

- **Problema**: um grupo militar selecionado andava como unidades soltas. Não havia linha / caixa / escalonada / flancos, nem filas de corpo a corpo, à distância e de cerco. Uma geometria nova cravada no motor obrigaria a um patch por cada tipo definido pelo jogador.
- **Mudança**: liga-se com ``formations 1`` em ``def parameters``. O menu lista cada ``class formation`` das regras (``formation_line`` / ``formation_box`` / ``formation_staggered`` / ``formation_flank`` do mod AoE2 são exemplos que um mod pode alterar ou alargar). ``shape`` é cartesiano line / box / staggered / flank, ou polar ``ring`` / ``arc`` (aliases ``circle`` / ``round``, ``wedge`` / ``cone``). Um nome desconhecido com ``radius`` / ``arc_span`` / ``rings`` continua a usar empacotamento polar — sem alterar o motor. Distâncias (``spacing``, ``rank_gap``, ``flank_gap``, ``radius``) em metros; ``arc_span`` em graus. ``ranks`` é a ordem das filas. ``formation_units`` e ``formation_rank_melee`` / ``formation_rank_ranged`` / ``formation_rank_siege`` usam ``is_a``; uma unidade também pode ter ``use_formation 1`` ou ``formation_rank``. O ``go`` do grupo grava um ``ZoomTarget`` por unidade no quadrado de destino, virado para o movimento; ``keep_pace`` segue a mais lenta. O menu lista só os tipos nomeados de ``set_formation`` (escolher o atual reorganiza no sítio). ``cycle_formation`` fica fora do menu falado e pode ser atribuída (predefinição ``CTRL SHIFT f``). O mod AoE2 usa linha por omissão.
- **Alcance**: ``world_formation.py``; ``worldorders/immediate.py``; ``definitions.py``; ``mods/aoe2/rules.txt``; ``hotkey_catalogs.py``; ``test_world_formation.py``.

**Mudança: manter filas ao estilo Age of Empires II em combate**

- **Problema**: as formações só punham slots no ``go``. Unidades ``offensive`` depois cada uma corria um ``AttackAction`` ao alvo, por isso os arqueiros da fila de trás iam ao corpo a corpo e uma linha lutava como um monte. ``keep_pace`` punha ``_formation_speed_cap`` mas o andar usava ``actual_speed`` sem teto, por isso a cavalaria chegava primeiro.
- **Mudança**: um ``attack`` de grupo (ou um movimento sobre um inimigo) enfrenta a ameaça com corpo a corpo à frente e à distância/cerco atrás (``apply_combat_formation``). Quem está ao alcance dispara no sítio; quem não está anda ao próprio slot em vez de amontoar-se num alvo. ``chase`` continua a fechar. ``actual_speed`` / ``current_speed`` aplicam o teto à leitura.
- **Alcance**: ``world_formation.py``; ``worldunit/world_movement.py``; ``worldunit/world_attributes.py``; ``combat/attack_action.py``; ``worldorders/movement.py``; ``test_formation_combat.py``; ``test_world_formation.py``.

**Mudança: formações mais perto do bloqueio, fogo concentrado e manter posição de AoE2**

- **Problema**: as filas não tinham parede de colisão, por isso as unidades atravessavam a linha inimiga até à fila de trás. Clicar um inimigo concreto mantinha slots em vez de concentrar. Com formações, ``guard`` nem disparava ao alcance nem ficava plantado — a formação de combate ainda empurrava.
- **Mudança**: um inimigo em formação no segmento de marcha é a interceção (``formation_blocker``). O ``go`` de grupo para um quadrado mantém filas; ``go`` / ``attack`` numa unidade chama ``break_formation_hold`` e concentra. O ``offensive`` ocioso ao contactar mantém as filas. ``guard`` com ``formations 1`` é manter posição: dispara se ``_near_enough_to_aim``, nunca anda.
- **Alcance**: ``world_formation.py``; ``worldunit/world_movement.py``; ``worldunit/world_ai_decision.py``; ``worldorders/movement.py``; ``test_world_formation.py``; ``test_formation_combat.py``.

**Mudança: mudar de formação com todo o exército selecionado reorganiza em cada quadrado**

- **Problema**: depois de Ctrl+S, escolher linha (ou outro tipo) corria ``apply_idle_rearrange`` em torno do centróide do exército, por isso unidades em quadrados distantes andavam para um só quadrado.
- **Mudança**: ao reorganizar, unidades ociosas agrupam-se pelo quadrado em que estão (``_units_grouped_by_place``). Cada quadrado alinha no sítio; os outros ficam. Unidades já em ``go`` agrupam-se pelo destino, por isso marchas para quadrados diferentes não se fundem.
- **Alcance**: ``world_formation.py``; ``test_world_formation.py``.

**Mudança: class formation pode definir stats de combate e speed (absolutos ou percentagens)**

- **Problema**: as formações eram só disposição, sem troca de dano/armadura corpo a corpo ou à distância nem de velocidade. ``mdg 2`` / ``speed -1.5`` absolutos dão os mesmos pontos a infantaria e cavalaria.
- **Mudança**: ``class formation`` pode definir ``mdg`` / ``rdg`` / ``mdf`` / ``rdf`` e ``mdg_vs`` / ``rdg_vs`` / ``mdf_vs`` / ``rdf_vs``, mais ``speed`` (pode ser negativo). Valores absolutos como ``mdg 2`` e ``speed -1.5``, ou percentagens como ``mdg 20%`` e ``speed -30%`` da stat dessa unidade. Só ao manter slots (``speed`` depois do teto ``keep_pace``, em ``actual_speed``); perdem-se com ``break_formation_hold`` / fogo concentrado. Por omissão 0.
- **Alcance**: ``world_formation.py``; ``combat/damage_calculation.py``; ``worldunit/world_attributes.py``; ``test_world_formation.py``.

**Mudança: Alt+V mostra tipos de formação e efeitos**

- **Problema**: a tela de propriedades não listava a formação atual, os tipos disponíveis nem a forma e os efeitos de combate/velocidade de ``class formation``.
- **Mudança**: unidades que podem formar mostram a formação atual, as formações disponíveis (esquerda/direita, Enter para detalhes) e a fileira da unidade. O detalhe lista forma, espaçamento, manter o passo, e bónus como ``mdg`` / ``speed`` (absolutos ou percentagens).
- **Alcance**: ``formation_detail.py``; ``AVAILABLE_FORMATIONS``; ``class formation``; ``test_formation_attributes_ui.py``.

**Mudança: bónus de HP por idade também sobem a vida atual**

- **Problema**: ``on_phase feudal_age hp_max 20% cavalry`` dos Francos só subia o teto. Um batedor 45/45 ficava 45/54 no Feudal; cavalaria nova nascia igual.
- **Mudança**: bónus de HP de civ usam ``hp 20% cavalry`` (como Bloodlines ``effect bonus hp 20`` e Grande Muralha ``hp 30%``): máximo e atual crescem o mesmo delta. Batedor cheio 45/45 → 54/54. Igual para batedores mongóis, infantaria viking, arqueiros vietnamitas, navios portugueses e barcos de pesca japoneses.
- **Alcance**: ``mods/aoe2/rules.txt``; ``test_hp_max_bonus_current_hp.py``.

1.5.0.1
-------

**Mudança: variáveis de gatilho, if/else, loops e gatilhos repetíveis**

- **Problema**: gatilhos de campanha disparavam só uma vez; ``if`` / ``do`` não bastavam para contadores e ondas com ramos. Sem uma segunda linguagem, o autor tinha de partir muitas linhas ``trigger``.
- **Mudança**: variáveis inteiras ``set_var`` / ``add_var`` / ``var`` (jogador) e ``set_global`` / ``add_global`` / ``global`` (mundo). ``or``, ``true``, ``false``; ``repeat N``, ``while`` (``trigger_loop_limit``, padrão 32). ``trigger … repeat`` dispara na borda de subida; ``repeat 30`` é o arrefecimento em segundos. As palavras-chave ``on_death_add_var`` e a skill ``effect add_var`` escrevem as mesmas variáveis.
- **Alcance**: ``trigger_script.py``; ``worldplayerbase/triggers.py``; ``world/world_map.py``; ``worldskill.py``; ``definitions.py``; ``test_trigger_script.py``.

**Mudança: o esquema de teclas clássico é o padrão**

- **Problema**: Opções → Esquema de teclas ativava por omissão o modo em camadas; muitos jogadores preferem o clássico em arquivo único.
- **Mudança**: ``layered_hotkeys`` passa a ``0`` (clássico) por omissão; mods sem override também. O modo em camadas (``1``) continua em Opções.
- **Alcance**: ``config.py``; ``hotkey_editor.py``; ``user/SoundRTS.ini``.

1.5
---

**Problema: o aviso de animal selvagem não seguia a DE**

- **Problema**: ``attack_warning_wild_animal`` estava no ``alert`` de veado / ovelha / javali. O motor toca o ``alert`` da **vítima** quando a tua unidade é ferida, por isso um javali a morder um aldeão usava ``attack_warning_general``.
- **Mudança**: o style da vítima pode definir ``alert_<tipo atacante>``, percorrendo o ``is_a`` do atacante (do mais específico). AoE2: ``def animal``, javali / veado / ovelha ``is_a animal``, camponês ``alert_animal attack_warning_wild_animal``; ``alert_boar`` / ``alert_wolf`` também servem. Aldeões de civ ``is_a peasant`` herdam. Edifícios continuam com ``alert`` (``attack_warning_base``). O intervalo de 10 s não muda.
- **Alcance**: ``clientgameentity/combat.py``; ``mods/aoe2/ui/style.txt``; ``test_wild_attack_alert.py``.

**Mudança: sinalizador com tecla, fala e nome / som por regras**

- **Problema**: depois do overlay AoE2, ``CTRL+SHIFT+N`` não fazia nada e os esquemas não tinham ``flare``. Só ``parameters.signal_flare`` panorâmico não dizia o quadrado. Nome e som estavam fixos, por isso outros mods não podiam desligar nem mudá-los.
- **Mudança**: ativa-se com ``signal_flare 1`` em ``rules.txt`` ``def parameters``. No style, ``parameters.signal_flare`` é o efeito; ``signal_flare_title`` é o nome (TTS ``SIGNAL_FLARE`` / 5842 por omissão). Aliados ouvem «sinalizador em <quadrado>» (se outro enviar, o nome vem primeiro). AoE2 em camadas / clássico / RPG liga ``CTRL SHIFT n: flare``; no mapa continua ``N``. Os esquemas só o listam se estiver ativo.
- **Alcance**: ``flare_announce.py``; ``hotkey_editor.py``; ``hotkey_catalogs.py``; ``mods/aoe2/rules.txt``; ``mods/aoe2/ui/style.txt``; ``mods/aoe2/ui/*_bindings.txt``; ``test_flare_announce.py``; ``test_changelog_15.py``.

**Problema: unidades sem mochila ouviam «mochila vazia» / «equipamento vazio»**

- **Problema**: sem ``inventory_capacity`` não há mochila nem barra de equipamento. ``F3`` em camadas ou ``Shift+V`` clássico mesmo assim dizia «mochila vazia».
- **Mudança**: se ``inventory_capacity`` for 0 (predefinição se omitido), só um beep; não abre ecrãs nem diz ``EMPTY_BACKPACK`` / equipamento vazio. Com capacidade e saco vazio esses avisos continuam.
- **Alcance**: ``attributes/inventory_screen.py`` ``unit_has_inventory``; ``equipment_screen.py``; ``game_gear_hud.py``; ``test_inventory_backpack.py``.

1.4.9.9
--------

**Problema: ao avançar a idade não tocava age_advance**

- **Problema**: o pacote AoE2 tinha ``age_advance.mp3`` em ``ui/music/``. Avançar a idade usa a cache SFX de ``upgrade_complete``, que antes só indexava ``.ogg`` em ``ui/`` e não tratava ``ui/music/`` como SFX curtos, por isso a fanfarra ficava muda.
- **Mudança**: a cache SFX indexa ``.ogg`` / ``.wav`` (``.ogg`` ganha no mesmo stem) e continua a ignorar ``ui/music/`` (BGM em ciclo, mp3 permitido). SFX curtos ficam em ``ui/sounds/``. ``age_advance`` e ``wolf`` estão em ``.ogg``. ``upgrade_complete age_advance`` do centro da cidade não muda.
- **Alcance**: ``sound_cache.py``; ``mods/aoe2/ui/sounds/age_advance.ogg``; ``test_ui_sfx_stem.py``; ``test_changelog_1499.py``.

1.4.9.8
--------

**Mudança: sino da cidade guiado por regras**

- **Problema**: os centros da cidade AoE2 podem meter aldeões próximos em edifícios e depois devolvê-los ao trabalho. O motor não tinha essa ordem, por isso ``town_bell1`` / ``town_bell2`` não tinham onde tocar.
- **Mudança**: edifícios com ``town_bell 1`` ganham tocar / voltar ao trabalho. O alcance é em metros euclidianos (``town_bell_range``, mm PRECISION; ``0`` = mapa inteiro), não BFS por casas. Por omissão chama trabalhadores de terra (não barcos); ``town_bell_units`` filtra tipos. O primeiro toque mete os próximos no edifício guarnecível mais próximo com espaço e guarda as ordens; aldeões já dentro também são marcados. O segundo tira esses aldeões e restaura colheita/construção (soldados guarnecidos à mão ficam). Depois de meter aldeões no centro da cidade ainda podes tocar; Voltar ao trabalho tira-os. Os centros AoE2 usam ``24`` metros (cerca de duas casas). SFX: ``town_bell1`` / ``town_bell2``.
- **Alcance**: ``world_town_bell.py``; ``worldorders/immediate.py``; ``definitions.py``; ``worldunit/worldcreature.py``; ``mods/aoe2/rules.txt``; ``test_town_bell.py``.

**Mudança: SFX de derrota alheia, diplomacia, objetivos, sinalizador, ponto de reunião e população cheia**

- **Problema**: ``playerdefeated``, ``diplomacy_change``, ``objective_change``, ``signal_flare``, ``gather_point`` e ``population_limit`` não tinham eventos. População cheia ainda usava ``error``.
- **Mudança**: se outro jogador desistir ou for eliminado, toca ``parameters.player_defeated`` (a tua vitória/derrota continua ``victory`` / ``defeat``). Formar ou romper uma aliança toca ``diplomacy_change``. Acrescentar, completar ou abandonar um objetivo toca ``objective_change``. ``CTRL+SHIFT+N`` na casa atual (``N`` ao explorar o mapa) avisa os aliados. Definir o ponto de reunião toca ``rallying_point`` (AoE2: ``gather_point``). População cheia toca ``population_limit``. Cada mod mapeia-os em ``parameters`` do ``style``; não chocam com o pacote res.
- **Alcance**: ``worldplayerbase``; ``clientgame``; ``mods/aoe2/ui/style.txt``; ``test_changelog_1498.py``.

1.4.9.7
--------

**Mudança: camponeses voadores ainda contam como trabalhadores terrestres**

- **Problema**: as ``fee`` elementais do CrazyMod voam. O computador só punha camponeses terrestres em ``_workers``, tratava o primeiro aldeão terrestre das regras (``serf``) como trabalhador principal e o ``get`` recursava por ``keep`` / ``castle``, registando ``AI has trouble getting: 1 ['castle']``.
- **Mudança**: os trabalhadores da economia terrestre incluem camponeses de terra e voadores; barcos continuam excluídos. Sem camponeses vivos, prefere-se o tipo que um centro da cidade próprio pode treinar.
- **Alcance**: ``worldplayercomputer.py`` ``is_land_economy_worker`` / ``_primary_worker_type_name``; ``test_crazymod_pra1_ai.py``.

**Mudança: o computador ainda treina depois do edifício de produção atual estar pronto**

- **Problema**: com a torre de terra pronta, o computador travava ``get elemental_de_terre`` para sempre por um ``tour_du_feu`` numa linha posterior; a torre ficava ociosa e o stock acumulava.
- **Mudança**: a reserva total de ouro/madeira só vale se a linha ``get`` atual ainda precisa de um edifício de produção (cerco AoE2 na mesma linha). Edifícios de linhas posteriores só adiam um treino se essa unidade gastaria o stock.
- **Alcance**: ``worldplayercomputer.py`` ``_current_get_line_has_unpaid_production_building`` / ``_defer_plan_get_token``; ``test_crazymod_pra1_ai.py``.

**Mudança: o teleporte já não rebenta se aliados já estão no destino**

- **Problema**: ``a_passe_muraille`` (``effect teleportation``) chamava ``move_to(destino, None, None)`` nos aliados próximos. Quem já estava nessa casa fazia ``None - int`` no cálculo da carga e a habilidade inteira falhava.
- **Mudança**: mesmo quadrado com coordenadas ``None``: não calcula a carga. O teleporte ignora unidades já no destino.
- **Alcance**: ``worldunit/worldcreature.py`` ``move_to``; ``worldskill.py`` ``_execute_teleportation``; ``test_teleport_skill.py``.

**Mudança: uma derrota em solo já não regista um aviso falso de admin**

- **Problema**: após uma derrota a solo o jogador local sai de ``world.players`` (ou ``client.player`` é limpo). O ``is_admin`` seguinte falhava e registava ``couldn't be sure if this client is the admin of the game``.
- **Mudança**: se o jogador já não está ou a lista está vazia, trata-se como admin e não se avisa.
- **Alcance**: ``clientgame/game_interface_base.py`` ``is_admin``; ``test_is_admin_after_defeat.py``.

**Mudança: conversão de monges AoE2 usa dados por intervalo (regras)**

- **Problema**: no fim do canal a conversão acertava sempre; não havia aquecimento nem falhas por intervalo ao estilo Definitive Edition, nem sucesso garantido no máximo.
- **Mudança**: se a habilidade tem ``conversion_interval``, cada intervalo lança ``conversion_chance`` após ``conversion_min_intervals``. Uma falha continua o canto (``conversion_miss``). Em ``conversion_max_intervals`` o sucesso é garantido salvo ``conversion_fail_at_max 1`` (então ``conversion_fail``). O alvo pode mudar intervalos, probabilidade e resistência; Fé e o bónus de equipa teutão somam intervalos. Sem ``conversion_interval`` ainda acerta no fim do canal.
- **Alcance**: ``world_conversion.py`` ``conversion_roll_params`` / ``conversion_roll_after_interval``; ``worldorders/skills.py``; ``mods/aoe2/rules.txt``; ``test_conversion_interval_roll.py``.

**Mudança: em mods multi-raça o computador já não persegue o centro da cidade de outra raça**

- **Problema**: as operárias inseto do CrazyMod (``ouvriere_marcheuse``) não têm ``can_build`` (os edifícios vêm de habilidades da chocadeira). O computador unia as listas de todos os aldeões, ia atrás de ``elevage`` / ``mairie`` técnicos e registava ``AI has trouble getting: 1 ['point_de_depart', 'townhall', 'travailleur']``.
- **Mudança**: com trabalhadores vivos conta só o ``can_build`` deles (mesmo vazio). Sem trabalhadores, só o ``peasant`` da tabela de facção; não se percorrem todas as raças.
- **Alcance**: ``worldplayercomputer.py`` ``_worker_buildable_type_names`` / ``_faction_peasant_type_name``; ``test_crazymod_pra1_ai.py``.


1.4.9.6
--------

**Mudança: scripts da IA podem usar um cérebro adaptativo**

- **Problema**: o computador só executava linhas ``get`` de cima para baixo; ver cavaleiros não fazia treinar counters primeiro; autores não podiam ramificar o script conforme o reconhecimento.
- **Mudança**: ``brain plan|adaptive``. ``adaptive`` ainda completa todos os tokens da linha ``get`` atual, mas treina primeiro os melhores counters ``mdg_vs`` / ``rdg_vs`` contra inimigos reconhecidos. Novos saltos: ``if_enemy`` / ``if_not_enemy`` / ``if_attacked``. Expert e nightmare vanilla usam ``brain adaptive``. Beginner até advanced continuam em ``plan``.
- **Alcance**: ``soundrts/ai_brain.py``; ``worldplayercomputer.py`` ``_follow_plan``; ``res/ai.txt``; ``mod/aimaking.rst``.

**Mudança: o cérebro adaptativo injeta um contra treinável; expert ligado por padrão**

- **Problema**: ``adaptive`` só reordenava tipos já escritos na linha ``get``. O feudal expert de AoE2 é milícia + arqueiros, ver cavalaria não adicionava lanceiros; a maioria dos mods expert não define ``brain adaptive``.
- **Mudança**: Numa linha ``get`` militar, adiciona no máximo um tipo extra de ``can_train`` dos treinadores próprios que contra-ataca lutadores reconhecidos (não em aberturas só de aldeões). Expert e nightmare passam a ``adaptive`` em ``set_ai``; o script ainda pode ``brain plan``. Expert/nightmare vanilla de ``res/ai.txt`` saltam com ``if_attacked`` / ``if_enemy dragon|flyingmachine|knight`` após a primeira onda.
- **Alcance**: ``soundrts/ai_brain.py`` ``inject_counter_pairs``; ``worldplayercomputer.py`` ``set_ai`` / ``_follow_plan``; ``res/ai.txt``; ``mod/aimaking.rst``.

**Mudança: o cérebro adaptativo escolhe a mão por utilidade**

- **Problema**: Mesmo com ``adaptive``, cada tick ainda seguia o script, empurrava ataques e clicava a era ao mesmo tempo; um raid em casa ainda podia ``constant_attacks`` para fora, e com poucos aldeões treinava exército primeiro.
- **Mudança**: ``adaptive`` / ``utility`` pontua defender, era, eco, produzir e atacar a cada tick e usa só essa mão (a coleta não muda). Raids ou inimigos na casa do centro da cidade defendem; poupar para a era fica em casa e clica a era; poucos aldeões priorizam eco. ``brain plan`` ainda usa todas as mãos.
- **Alcance**: ``soundrts/ai_brain.py`` ``choose_utility_goal``; ``worldplayercomputer.py`` ``_play_body``; ``mod/aimaking.rst``.

**Mudança: o computador só divide ataques se a segunda frente ainda superar o ratio**

- **Problema**: O ataque mandava o grupo ocioso inteiro à primeira casa ordenada e voltava, então uma segunda ameaça ficava descoberta; dividir às cegas deixava as duas frentes abaixo de ``attack_ratio``.
- **Mudança**: ``assign_attack_groups`` abre uma frente só se a ameaça for estritamente maior que a inimiga × ``attack_ratio``. O que não cobre outra frente volta à primeira. No máximo duas frentes. Uma unidade não vai a dois sítios.
- **Alcance**: ``soundrts/ai_brain.py`` ``assign_attack_groups``; ``worldplayercomputer.py`` ``_eventually_attack``; ``test_ai_attack_split.py``.

**Mudança: o computador escolhe a mão do tick com uma árvore seletora**

- **Problema**: as pontuações de utilidade eram cinco números e um máximo, então a prioridade defender/eco inicial era difícil de ler e de estender com passos ordenados.
- **Mudança**: ``tick_behavior_tree`` é um seletor fixo: raid ou inimigo na casa do centro → defender; menos de 6 aldeões → eco; poupar para a era → era; abaixo da meta de aldeões → eco; ``constant_attacks`` com inimigos conhecidos → atacar; senão produzir. ``brain tree`` partilha a árvore com ``adaptive``. A coleta não muda.
- **Alcance**: ``soundrts/ai_brain.py`` ``BEHAVIOR_TREE``; ``worldplayercomputer.py`` ``brain``; ``mod/aimaking.rst``.

**Mudança: ataques deixam primeiro uma guarnição em casa**

- **Problema**: Depois de Atacar, os lutadores ociosos iam primeiro à casa inimiga com maior ameaça. Casa quieta (ameaça 0) ficava por último, o resto ia no raid e a base esvaziava. Defender só disparava depois de um raid já percebido.
- **Mudança**: ``peel_home_guard`` deixa um grupo em casa se houver centros. A guarda deve superar a ameaça inimiga em casa × ``attack_ratio`` (em casa quieta fica 1 unidade com ameaça > 0). Se o exército não cobre casa, todos ficam e não há raid. Com guarda, no máximo uma frente de raid (casa + raid = dois destinos); o resto do raid volta ao raid, não à guarda.
- **Alcance**: ``soundrts/ai_brain.py`` ``peel_home_guard`` / ``assign_attack_groups_with_home``; ``worldplayercomputer.py`` ``_home_base_places`` / ``_eventually_attack``; ``test_ai_attack_split.py``.

**Mudança: a sentinela de casa não é trocada por um recruta no tick seguinte**

- **Problema**: a guarnição voltava a partir os ociosos por id a cada tick. Um recruta novo com id menor virava sentinela e quem já estava no centro saía, deixando casa vazia até o recruta voltar.
- **Mudança**: ``_sticky_guard_order`` mantém primeiro quem já está em casa ou a caminho, depois os ``_home_guard_ids`` do tick anterior, depois os outros. Os extra em casa ainda podem sair quando casa já está coberta.
- **Alcance**: ``soundrts/ai_brain.py`` ``_sticky_guard_order`` / ``peel_home_guard``; ``worldplayercomputer.py`` ``_home_guard_ids``; ``test_ai_attack_split.py``.

**Mudança: o cérebro adaptativo reconhece antes de treinar exército**

- **Problema**: a árvore podia correr ``get`` militar antes de ver um lutador inimigo. Injetar counters e ``if_enemy`` precisam de scout; os exploradores já saíam a cada tick, mas a produção não esperava.
- **Mudança**: Depois de 6 aldeões, se não há inimigo de combate conhecido, o seletor usa ``scout``: continua o eco e envia o explorador, não executa o ``get`` do script e não ataca. Depois de avistar, ou ``SCOUT_THEN_PRODUCE_MS`` (60 s), volta a eco / atacar / produzir. Defender, eco inicial e era continuam primeiro.
- **Alcance**: ``soundrts/ai_brain.py`` ``_tree_scout`` / ``SCOUT_THEN_PRODUCE_MS``; ``worldplayercomputer.py`` ``_scout_sequence_started`` / ``_play_body``; ``mod/aimaking.rst``.

**Mudança: scripts expert/nightmare de AoE2 saltam conforme o reconhecimento**

- **Problema**: o motor já tinha ``if_enemy`` / ``if_attacked`` e o expert/nightmare vanilla de ``res/ai.txt`` usava; ``mods/aoe2/ai.txt`` continuava uma linha por idade, ver cavalaria ou arqueiros não mudava o feudal.
- **Mudança**: Em cada civ, expert e nightmare, após o primeiro ``attack`` feudal: ``if_attacked`` faz torres de vigia e lanceiros; ``if_enemy cavalry`` treina lanceiros; ``if_enemy archer_unit`` treina skirmishers. Depois voltam à linha de Castelo. Beginner até advanced continuam lineares.
- **Alcance**: ``mods/aoe2/ai.txt``; ``mod/aimaking.rst``.

1.4.9.5
--------

**Mudança: a exploração automática deixa de ser uma ordem imperativa**

- **Problema**: marcar a exploração como cabeça de fila imperativa fazia com que um movimento ou ataque normal ficasse na fila e nunca corresse; isso ia contra «retomar quando estiver ocioso».
- **Mudança**: ``AutoExploreOrder`` deixa de ser imperativa; as outras ordens assumem de imediato. O indicador ``auto_explore`` permanece ligado; ``decide()`` volta a emitir exploração quando ocioso. A IA continua a fazer stop antes de requisitar.
- **Alcance**: ``worldorders/computer.py``; comentários da fila.

**Mudança: Enter para exploração automática normal, Ctrl+Enter para imperativa**

- **Problema**: depois de a exploração deixar de ser imperativa, já não havia como manter um batedor a explorar até nova ordem.
- **Mudança**: Enter em ativar auto-exploração inicia exploração normal (substituída de imediato; retoma quando ocioso). Ctrl+Enter inicia exploração imperativa (ordens normais ficam atrás até parar, desativar ou outra ordem imperativa). A reemissão em idle mantém o modo (``auto_explore_imperative``).
- **Alcance**: ``enable_auto_explore`` / ``disable_auto_explore``; reemissão em ``decide()``; fila de ordens.

**Correção: Auto Scout do aoe2 nas linhas de batedor/águia, não no Mangudai**

- **Problema**: a linha da águia não tinha Auto Scout; o Mangudai tinha-o por engano.
- **Mudança**: linha ``eagle_scout`` (incluindo a águia asteca na Idade das Trevas) ``can_auto_explore 1``; ``mangudai`` ``can_auto_explore 0``. A linha de cavalaria de reconhecimento não muda. Este mod não tem Camel Scout; os camelos continuam sem.
- **Alcance**: ``mods/aoe2/rules.txt``.

**Correção: francos/bretões do aoe2 tinham melhorias de arqueiro no estábulo**

- **Problema**: besta, besta pesada, escaramuçador de elite (e um arqueiro a cavalo pesado a mais) apareciam no ``can_research`` do estábulo; a lista do campo de tiro estava vazia.
- **Mudança**: voltaram para o campo de tiro; o estábulo fica com pecuária e a linha de cavalaria. Francos/bretões continuam sem anel de polegar e sem CA pesada (DE). Identificadores: ``crossbowman`` ``arbalester``.
- **Alcance**: ``mods/aoe2/rules.txt`` campo de tiro e estábulo francos e bretões.


1.4.9.4
--------

**Correção: mudar a velocidade em Opções só valia após reiniciar**

- **Problema**: ``Game.run(speed=config.speed)`` congelava o valor na importação. Mudar de personalizado 6 para 1 em Opções gravava ``SoundRTS.ini``, mas solo/campanha ``run()`` ainda usava o 6 do arranque.
- **Mudança**: ler ``current_game_speed()`` ao iniciar a partida.
- **Alcance**: ``game.py`` ``run``; ``game_interface_base.py`` ``GameInterface``.

**Correção: entrar depois do anfitrião começar só emitia um bip**

- **Problema**: abrir o menu de ações de uma sala à espera, esperar o anfitrião começar e depois escolher Entrar ainda enviava ``register`` do instantâneo antigo. O servidor respondia ``register_error``; o cliente só emitia um bip.
- **Mudança**: se a partida já está ``started``, o servidor envia ``game_already_started`` e o cliente anuncia que a partida já começou. Observar não muda.
- **Alcance**: ``serverclient.py`` ``cmd_register``; ``clientservermenu.py`` ``srv_game_already_started``; ``GAME_ALREADY_STARTED`` (5834).

**Correção: a lista de salas avisava maps / invitations**

- **Problema**: na lista de salas (ou no submenu), ao o anfitrião começar ainda chegavam ``maps``, ``invitations`` e ``update_menu`` do átrio. A lista não é ``ServerMenu``, por isso as duas primeiras davam WARNING; ``update_menu`` redesenhava o instantâneo antigo e ainda oferecia Entrar.
- **Mudança**: menus aninhados ignoram ``maps`` / ``invitations``; a lista pede ``list_rooms`` em ``update_menu``.
- **Alcance**: ``clientservermenu.py`` ``_ServerMenu`` ``srv_maps`` / ``srv_invitations``; ``RoomListMenu.srv_update_menu``.

**Mudança: velocidade padrão do jogo em Opções**

- **Problema**: solo e campanha usavam ``speed`` de ``SoundRTS.ini``, mas Opções não mudava e ficava em 1.
- **Mudança**: Opções → **Velocidade padrão do jogo**: 1, 1.5, 2, 2.5, 3, 3.5, 4, e **Personalizado** para escrever 0.1–10. Gravado como ``speed``. O multiplayer ainda escolhe ao criar a sala.
- **Alcance**: ``config.py`` ``game_speed_type``; ``clientmain.py`` ``default_game_speed_menu``; ``DEFAULT_GAME_SPEED`` (5835–5837).

**Mudança: voz de acessibilidade e exibição em Opções**

- **Problema**: a voz de acessibilidade estava só no menu de jogo / F4, e o mapa só com Ctrl+F2.
- **Mudança**: Opções tem **Voz de acessibilidade** e **Exibição**; Enter alterna. Mesma config (``speech_enabled``, ``display_enabled``). Ctrl+F2 e F4 do menu continuam.
- **Alcance**: ``clientmain.py`` ``options_menu``; ``DISPLAY_TOGGLE`` (5838).


1.4.9.3
--------

**Correção: o espectador em multiplayer roubava ids de entidade**

- **Problema**: criar o jogador espectador consumia ``world.get_next_id()``, por isso unidades treinadas ou construídas depois tinham um id a mais do que na partida real. Ordens humanas escolhem por id, então o histórico ``all_orders`` acertava o alvo errado; a ordem de ``active_objects`` por id também podia divergir.
- **Mudança**: depois de criar o espectador restaura-se a sequência numérica de ids e marca-se ``pure_spectator``. Continua sem gastar ``world.random`` e sem ocupar um lugar de jogador.
- **Alcance**: ``game.py`` ``_create_spectator_player``; teste headless ``test_multiplayer_spectate.py``.

**Correção: o espectador repetia «está a observar» e depois ficava mudo**

- **Problema**: o atraso de catch-up oscilava no limiar e voltava a anunciar ``YOU_ARE_SPECTATING``. Restaurar o áudio só com fila 1 deixava o espectador ao vivo mudo (a fila fica muitas vezes em 2–3); setas/Tab/F10 pareciam mortas até voltar ao átrio.
- **Mudança**: anuncia-se uma só vez e restaura-se o áudio dentro do limiar; ``spectate_success`` tardio ignora-se em silêncio. Em jogo, ``spectator_joined`` / ``spectator_left`` passam a ser falados em vez de um WARNING.
- **Alcance**: ``game_interface_base.py``, ``worldclient.py``.

**Correção: ao entrar não havia casa e as setas não faziam nada**

- **Problema**: o espectador puro não tem unidades, por isso ``interface.place`` ficava vazio até PageUp / PageDown.
- **Mudança**: a câmara abre na casa inicial de um jogador real.
- **Alcance**: ``game_navigation._initial_observer_place``.

**Mudança: uma lista de salas no átrio, senha opcional para entrar e observar**

- **Problema**: pública/privada era confuso, e observar vivia noutro menu. «Pública» convidava toda a gente; privadas só por convite.
- **Mudança**: ao criar já não se escolhe pública/privada — depois do mapa/velocidade/trégua define-se senha ou salta-se. O átrio tem uma **lista de salas**: as que esperam podem-se juntar ou observar (o espectador espera o anfitrião começar), as já começadas observam-se. Salas com senha continuam na lista; juntar e observar pedem a senha. Convidados não precisam dela ao entrar. O anfitrião ainda pode convidar.
- **Alcance**: ``serverroom.py``, ``serverclient.py``, ``clientservermenu.py``, ``room_password.py``; teste ``test_open_rooms_lobby.py``.

**Correção: a espera de espectador não tinha sair e Esc não fazia nada**

- **Problema**: o menu de espera não aplicava ``make_menu()``, por isso as opções estavam vazias. Esc só confirma o último item.
- **Mudança**: ao entrar aplica-se «sair / deixar este jogo»; Esc confirma como no menu de convidado.
- **Alcance**: ``clientservermenu.py`` ``WaitingToSpectateMenu``.

**Correção: «está a observar» era cortado pelo anúncio da casa**

- **Problema**: no fim do catch-up, ``voice.info()`` punha ``YOU_ARE_SPECTATING`` na fila e o ``voice.item()`` seguinte interrompia.
- **Mudança**: fala-se com ``voice.alert()`` para terminar antes dos itens; continua a anunciar-se uma só vez.
- **Alcance**: ``game_interface_base.py`` ``_update_catch_up_audio``.


1.4.9.2
--------

**Mudança: ricochete por regras (glaive do Mutalisk)**

- **Problema**: o motor tinha splash circular e penetração em linha, mas não um salto para inimigos próximos com dano decrescente; o Mutalisk era de um alvo só.
- **Mudança**: ``rdg_bounce`` / ``mdg_bounce`` (saltos extra), ``*_bounce_range`` (0 = alcance de ataque), ``*_bounce_decay`` (percentagem conservada; 0 = 33, ex. 9→3→1). Só após o acerto primário; não fere aliados; não se acerta duas vezes na mesma cadeia; filtros ``rdg_targets``.
- **Alcance**: ``combat/bounce.py`` e combate; Mutalisk StarCraft ``rdg_bounce 2``, alcance 3, decay 33.

**Mudança: Lurker e Colossus StarCraft com penetração em linha**

- **Problema**: existia ``rdg_pierce_line`` estilo escorpião AoE2, mas o mod não tinha Lurker nem Colossus.
- **Mudança**: Lurker Den + Lurker / Lurker enterrado (largura 0.5); Robotics Facility / Robotics Bay + Colossus (largura 0.6). O Hydralisk transforma e a larva pode melhorar; a IA expert / nightmare constrói-os.
- **Alcance**: ``mods/starcraft/rules.txt``, UI, IA.

**Mudança: extras do escorpião AoE2 a 50 % após a armadura**

- **Problema**: os golpes extra de penetração usavam dano cheio, não o original (alvo apontado cheio, os outros metade após armadura, como flecha desviada).
- **Mudança**: ``rdg_pierce_decay`` / ``mdg_pierce_decay`` é a percentagem conservada nos extras após a armadura; 0 = 100 %. Escorpião / Escorpião pesado usam 50. Lurker / Colossus omitem e ficam cheios na linha.
- **Alcance**: ``combat/pierce_line.py``, ``hit_scale`` de ``receive_hit``; ``mods/aoe2/rules.txt``.

**Mudança: o ecrã de atributos mostra penetração em linha, ricochete e campos do pasto**

- **Problema**: penetração em linha, ricochete e o pasto AoE2 só existiam nas regras; o ecrã de atributos não os listava.
- **Mudança**: quando as regras estão definidas, lista os campos (omite os vazios):

  - Penetração: ``rdg_pierce_line`` / ``mdg_pierce_line``, ``*_pierce_width``, ``*_pierce_max``, ``*_pierce_decay`` (0 mostra 100 %)
  - Ricochete: ``rdg_bounce`` / ``mdg_bounce``, ``*_bounce_range``, ``*_bounce_decay`` (0 mostra 33 %)
  - Pasto / geração: ``spawns_unit``, ``larva_spawn_time``, ``larva_cap``, ``spawn_player_cap``, ``spawn_immediate``; armazenável ``storable_resource_types``; ovelha ``claimable``; pastor ``can_herd``

- **Alcance**: ecrã de atributos, ``msgparts`` 5800–5821.

**Mudança: upgrades de linha reescrevem a fila de produção (AoE2 DE)**

- **Problema**: pesquisar Onagro só transformava mangonéis no campo; os que ainda estavam na fila da oficina saíam como mangonéis.
- **Mudança**: ao concluir, ordens ``train`` da mesma linha passam à forma nova; ao sair resolve-se o nível mais alto desbloqueado. Custo e tempo restante já pagos não mudam.
- **Alcance**: ``apply_unit_line_upgrade``, ``TrainOrder.complete``.

**Correção: exploradores águia astecas não viravam guerreiros águia**

- **Problema**: a linha da milícia tinha ``can_upgrade_to man_at_arms``; o explorador águia tinha ``can_upgrade_to`` vazio. Pesquisar guerreiro águia não transformava ``aztec_eagle_scout``.
- **Mudança**: ``eagle_scout`` → ``eagle_warrior`` → ``elite_eagle_warrior``; jaguar → elite. A águia asteca da Idade das Trevas ``is_a eagle_scout`` herda a cadeia.
- **Alcance**: ``mods/aoe2/rules.txt``.


1.4.9.1
--------

**Correção: o PC do CrazyMod em pra1 travava no hall**

- **Problema**: ``get chatelet 10 serf`` não terminava: o hall já possuído era tratado como soldado guardado para o quartel, e trabalhadores que o constroem contavam como quartel já possuído; o PC só imprimia ``vermine_nm_loop``.
- **Mudança**: linhas ``get`` de edifícios próprios completam; hall de trabalhador não é quartel. Summons por habilidade (``can_use_skill`` → ``termitiere``) contam como makers.
- **Alcance**: plano do PC e makers; a IA zerg do CrazyMod tira ``get larve`` extra (o hatchery gera larvas).

**Correção: habilidades sem alvo (larva) não faziam nada**

- **Problema**: ``effect_target`` vazio deixava ``UseOrder`` sem alvo (``a_larve`` do CrazyMod).
- **Mudança**: sem alvo / ``self`` aplica-se ao lançador.
- **Alcance**: ``worldorders/skills.py``.

**Mudança: unidades à distância do CrazyMod com velocidade de projétil**

- **Problema**: faltava ``rdg_projectile_speed``; os tiros acertavam na hora.
- **Mudança**: ``rdg_projectile`` / ``rdg_projectile_speed`` conforme o alcance.
- **Alcance**: ``mods/crazyMod9beta10/rules.txt``.

**Mudança: a IA de StarCraft usa os nomes do mod**

- **Problema**: ``ai.txt`` pedia ``peasant`` / ``footman`` / ``townhall`` do pacote base.
- **Mudança**: scripts terran/protoss/zerg com SCV, sonda, drone, fuzileiro, etc. ``addon_grants_train`` conta como maker (``get tank`` constrói a fábrica).
- **Alcance**: ``mods/starcraft/ai.txt`` e busca de makers.

**Mudança: mapas StarCraft com minerais/vespeno; o peasant inicial aparece**

- **Problema**: mapas com ``goldmines`` / ``woods``; ``peasant`` inicial não existe (``couldn't create an initial unit``).
- **Mudança**: mapas multi com ``mineral_field`` / ``geyser``; a tabela de facção mapeia ``peasant`` para SCV / sonda / drone.
- **Alcance**: mapas multi, ``equivalent_type``, parse inicial.

**Mudança: tempos e coleta StarCraft alinhados ao SC2 Faster**

- **Problema**: tempos e coleta ainda perto de SC1.
- **Mudança**: SC2 Faster (5 minerais, 4 gás / 2 esgotado, geyser 2250); projéteis à distância.
- **Alcance**: ``mods/starcraft/rules.txt``.

**Correção: o PC iniciante em jl1 alternava ouro e madeira**

- **Problema**: o feudal pedia ouro e madeira; cada turno roubava os mesmos camponeses, as viagens não acabavam.
- **Mudança**: não se rouba um trabalhador de outro recurso que ainda falta e está no teto ou abaixo.
- **Alcance**: ``_send_workers_toward_resources``.

**Correção: ``time_cost -5`` feudal saltava 2 e 8 na barra**

- **Problema**: o bónus aplicava-se duas vezes (jogador + ``_phase_bonus_pool``); o peão de 12s virava 2s e a barra ``0 1 3 4 5 6 7 9 10``.
- **Mudança**: o poço só guarda stats de combate; preenchem-se os ``completeness`` 0–10 saltados.
- **Alcance**: poço da era e ``ProductionOrder``.

**Correção: o primeiro desbloqueio de conquista anunciava também repetição**

- **Problema**: ``evaluate_new_unlocks`` escrevia ``once_keys`` antes de ``evaluate_repeat_completions``.
- **Mudança**: primeiro as repetições, depois os desbloqueios. O soldado raso continua com 0 slots de cartas (o tenente tem 1).
- **Alcance**: ``process_game_end_achievements``.

**Correção: pintar com a paleta de terreno da consola**

- **Problema**: a floresta sem ``is_dynamic 1`` ficava bloqueada. O pincel de mina largava a madeira. Pintar floresta depois de um lago procurava espaço como água.
- **Mudança**: floresta dinâmica; a paleta muda terra/água antes dos recursos; minas e árvores sem colisão.
- **Alcance**: aplicação da paleta, ``ensure_resources``; ``forest`` em base / AoE2 / StarCraft / CrazyMod.


1.4.9.0
--------

**Mudança: ``*_vs`` de splash aplica-se à unidade atingida**

- **Problema**: ``mdg_splash_vs`` / ``mdg_splash_decay_min_vs`` usavam o alvo apontado para mudar o poço inteiro.
- **Mudança**: ``mdg_splash`` / ``rdg_splash`` continua repartido ao acaso; ``*_splash_vs`` e ``*_splash_decay_min_vs`` aplicam-se a **cada unidade atingida pelo splash**. O splash de carga igual.
- **Alcance**: ``combat/splash.py`` e splash de carga.

**Equilíbrio: restaurar o dano DE da linha mangonel**

- **Problema**: 1.4.8.7 cortou ~25% como se o splash fosse cheio por alvo; o splash é um poço partilhado.
- **Mudança**: Mangonel / Onager / Siege Onager voltam a 40 / 50 / 75; ``mdg_splash`` igual ao corpo a corpo.
- **Alcance**: linha mangonel em ``mods/aoe2/rules.txt``.

**Equilíbrio: splash AoE2 igual ao ataque principal**

- **Problema**: mangonel já usava ``mdg_splash`` = corpo a corpo; canhão de bombardeio, galeões, dromon, navios tartaruga, Warwolf, elefantes/arietes e torres de bombardas tinham splash ``1`` (bandeira).
- **Mudança**: o poço de splash iguala ``mdg`` / ``rdg``; Logistica 9/12; torre de bombardas 120 e raio 0.5. Petardos e navios de demolição já estavam certos.
- **Alcance**: ``mods/aoe2/rules.txt``.

1.4.8.9
-------

**Correção: crash do PC ao requisitar barcos de pesca para andaimes em terra (``KeyError: deep_fish()``)**

- **Problema**: reparo de obras esquecidas requisitava qualquer ``Worker``, inclusive barcos em ``deep_fish``. ``_gathered_deposits`` só conta camponeses; o decremento crashava.
- **Mudança**: trabalhadores de água não vão a andaimes terrestres; a contagem de coleta só cai se a ordem for aceite e o depósito estava registado.
- **Alcance**: ``order()`` de reparo do PC.

**Correção: regras de perfuração do escorpião eram descartadas no load**

- **Problema**: ``rdg_pierce_line`` / ``rdg_pierce_width`` estavam nas regras e tabelas, mas ``Soldier``/``Creature`` não tinham o atributo; aviso e remoção.
- **Mudança**: campos de perfuração em ``Creature`` e nas instâncias; escorpião / escorpião pesado aoe2 mantêm os flags.
- **Alcance**: atributos de unidade e escorpiões aoe2.

**Correção: coletar peixe costeiro da memória de névoa avisava ao mover o objeto real**

- **Problema**: sem visão da água, o gather usava uma cópia de ``shore_fish``; ao esvaziar, ``delete()`` na cópia e o aviso ``Will move the real object instead of its memorized version``.
- **Mudança**: ``extract_resource`` na memória debita o depósito real.
- **Alcance**: coleta de depósitos (peixe costeiro, etc.).

**Correção: o menu de unidades (mago, etc.) crashava se ``player`` fosse None**

- **Problema**: ``EnableAutoExplore.is_allowed`` lia ``unit.player.is_human``; memória de névoa, cadáveres e unidades sem dono têm ``player is None`` e levantavam ``AttributeError``. ``_menu`` abortava o ciclo e perdiam-se ordens seguintes.
- **Mudança**: ``player`` em falta tratado como não humano, devolve False; mesma guarda em desativar auto-exploração e na do PC.
- **Alcance**: menu de ordens da unidade.

**Correção: crash do menu de ordens em EnableAutoExplore quando ``player`` é None (mago)**

- **Problema**: ``EnableAutoExplore.is_allowed`` lia ``unit.player.is_human``; memória de névoa, cadáveres e unidades sem dono têm ``player is None`` e lançavam ``AttributeError``. ``_menu`` capturava o loop inteiro e as ordens seguintes eram perdidas.
- **Mudança**: devolve False se ``player`` é None ou não é humano; mesma guarda ao desativar auto-exploração e na auto-exploração do PC.
- **Alcance**: menu de ordens (interruptor de auto-exploração).


1.4.8.8
-------

**Mudança: reverter «ataque corpo a corpo 0 vs armadura negativa»**

- **Problema**: permitir ``mdg 0`` contra ``mdf`` negativo tornava estranho o «ataque 0».
- **Mudança**: ``mdg == 0`` (sem explode) deixa de iniciar melee; mantém-se ``max(1, ataque−armadura)``. Arqueiros aoe2 sem ``mdg_range`` melee grátis.
- **Alcance**: portas de ataque / cache AI / arqueiros aoe2. Perfuração de escorpião e nerf de mangonel de 1.4.8.7 mantêm-se.

**Melhoria: atributos «tecnologias usáveis» filtradas às pesquisáveis da civ**

- **Problema**: ``can_use_tech`` muitas vezes inclui tecnologias únicas estrangeiras para efeitos, e os atributos as liam.
- **Mudança**: a lista mostra só o que esta civ pode pesquisar (mais ``team_share_research`` aliado e já pesquisado). Aplicação real e partilha aliada não mudam. Techs de arqueiro na serraria partilhada (base / crazyMod) continuam listadas.
- **Alcance**: lista de atributos e índices de navegação.


1.4.8.7
-------

**Melhoria: perfuração em linha de projéteis (escorpião), por regras**

- **Problema**: o escorpião AoE2 deve atravessar unidades na linha de tiro; só havia splash circular.
- **Mudança**: ``rdg_pierce_line`` / ``mdg_pierce_line``, ``*_pierce_width``, ``*_pierce_max``. Golpes extra ao longo do segmento (sem o alvo principal). aoe2 scorpion / heavy scorpion com ``rdg_pierce_line 1``.
- **Alcance**: combate e escorpiões aoe2; splash continua só inimigos.

**Equilíbrio: menos dano de mangonel (sem fogo amigo)**

- **Problema**: o splash já não fere aliados; o dano base DE deixava a linha forte demais.
- **Mudança**: mangonel / onager / siege onager ~−25% (40→30, 50→38, 75→56).
- **Alcance**: ``mods/aoe2/rules.txt``.

**Melhoria: ataque corpo a corpo 0 pode acertar armadura negativa (arietes)**

- **Problema**: ``mdg 0`` era bloqueado antes da armadura; arietes com ``mdf -3`` não recebiam 3.
- **Mudança**: com ``mdg_range`` (ou explode) o melee é permitido se o dano pós-armadura > 0. Monges sem alcance melee não. Arqueiros / skirmishers / arqueiros a cavalo com ``mdg_range 1``. 0 vs 0 armadura continua mínimo 1.
- **Alcance**: portas de ataque / aoe2 arqueiros e arietes.


1.4.8.6
-------

**Correção: aoe2 Hand Cannoneer treinável no Campo de Arqueiros**

- **Problema**: Hand Cannoneers não apareciam na lista de treino; algumas civs os punham em ``can_research`` e só pediam Idade Imperial (sem Química).
- **Mudança**: ``hand_cannoneer`` exige ``imperial_age chemistry``; Campo genérico e shells das civs com a unidade listam em ``can_train`` (bizantinos, japoneses, francos, teutões, portugueses, malineses, …). Bretões, chineses, mongóis, vikings, vietnamitas, astecas e celtas continuam sem (árvore DE).
- **Alcance**: ``mods/aoe2/rules.txt`` Campo de Arqueiros e Hand Cannoneer.

**Correção: detalhe de «pode construir» resolve o shell da civ**

- **Problema**: o menu guarda nomes semânticos (ex. ``aoe_castle``). Abrir o detalhe lia o shell genérico: castelo bretão só Trebuchet até construir (Longbowman).
- **Mudança**: ``_show_unit_detail`` usa ``resolve_buildable_type`` (``aoe_castle`` → ``briton_castle``, etc.) para treino/pesquisa coincidirem com o edifício real.
- **Alcance**: detalhes de tipo a partir de pode construir / pode treinar.

**Correção: detalhe de tipo aplica bónus de idade / civ**

- **Problema**: milícia, arqueiro, etc. a partir de pode treinar mostravam só stats base, sem armadura de perfuração malinesa, alcance bretão e outros ``on_phase``.
- **Mudança**: o proxy reutiliza ``Player._phase_bonus_pool`` com ``Phase.apply_pool_*`` como em ``Player.add``.
- **Alcance**: detalhes de tipo (não tech/habilidade).


1.4.8.5
-------

**Melhoria: a caixa prefere militares; sprites amontoados encolhem**

- **Problema**: arrastar selecionava aldeões, soldados e edifícios juntos, ao contrário de Age of Empires II DE. Os PNG de ``ui/map`` são maiores que o ponto de colisão e tapam-se.
- **Mudança**: se a caixa tiver militares (``class soldier``), só militares; senão trabalhadores (``class worker``); senão edifícios. O clique não muda. Sprites encolhem quando muitos partilham a casa, com um ponto da cor da equipa.
- **Alcance**: caixa do rato Ctrl+F2 / F8 e desenho do mapa. Teclado e TTS iguais.

**Melhoria: animações spritesheet de unidades (Spine opcional)**

- **Problema**: ``ui/anims/`` só tinha documentação; Ctrl+F2 ficava em PNG estáticos ``ui/map``; ``go`` não mudava para ``walk``.
- **Mudança**: ``python tools/gen_unit_anims.py`` gera folhas 4 direções (idle/walk/attack/gather) para tipos móveis base e aoe2. ``go``/``use`` → ``walk``; ``dirs: 4`` no meta; ``backend: spine`` volta ao spritesheet na mesma pasta sem runtime.
- **Alcance**: ``game_unit_anim.py``, ``res/ui/anims/``, ``mods/aoe2/ui/anims/``. TTS / jogo às cegas inalterados.

**Correção: fazenda em auto-cultivo não mostra «iniciar auto-cultivo» a mais**

- **Problema**: com a fazenda já em modo auto-cultivo (inclusive entre replantios), a carta mostrava «iniciar auto-cultivo» e «parar cultivo» ao mesmo tempo.
- **Mudança**: se ``current_production_mode`` já é ``auto``, ocultar o início e manter só parar. Idem para ``auto_produce`` / ``manual_produce``.
- **Alcance**: menus ``AutoCultivateOrder`` / ``StopCultivateOrder`` e produção equivalente.

**Correção: ordem padrão do aldeão sobre fazenda é gather, não go**

- **Problema**: com aldeão selecionado, clique direito na fazenda emitia ``go`` em vez de ``gather``.
- **Mudança**: ``Worker.get_default_order`` verifica depósitos/edifícios coletáveis (fazendas com ``can_gather_building``) antes do ``go`` genérico para unidades vivas.
- **Alcance**: clique direito padrão do aldeão; alvos esgotados ou proibidos continuam com ``go``.

**Correção: aliases gratuitos de fazenda francos aoe2 não satisfaziam o requisito pai**

- **Problema**: após ``frank_horse_collar`` (``is_a horse_collar``, grátis), Arado pesado / Rotação ainda pediam ``horse_collar`` / ``heavy_plow``. Outras civs com o nome pai ok.
- **Mudança**: ``player.has()`` considera ``is_a`` / ``expanded_is_a`` das techs pesquisadas. Techs de fazenda grátis (bónus franco) iguais.
- **Alcance**: requisitos de pesquisa (aliases de civ).


1.4.8.4
-------

**Desempenho: vista de mapa Ctrl+F2 e simulação do mundo**

- **Problema**: com Ctrl+F2 e muitos computadores, pintar o mapa e atualizar o mundo não acompanhavam o tempo real. O caminho quente usava ``__getattr__`` de EntityView, reconstruía o nevoeiro a cada tick e reclassificava cada objeto e sprite. ``decide`` e o espaço das casas corriam demais.
- **Mudança**: a vista lê tipo e coordenadas do modelo (``stamp_map_view_cache``, ``_map_kind``). ``display_objects`` pinta por camadas; recursos saltam animação de unidade e barras de vida. O nevoeiro ignora objetos inalterados e guarda ``is_memory``, sprites e rótulos. ``memory_for_display`` é cacheado por tick. Unidades ociosas atrasam ``decide`` (``_next_decide_time``). Casas guardam ``used_square_space``. Atualizações de estado sem combate usam um caminho barato. O recorte por célula (``visible_cell_range``) foi testado; o ciclo de objetos ficou mais lento e não foi mantido.
- **Alcance**: vista Ctrl+F2, nevoeiro do cliente, atualizações do computador. TTS e regras de jogo inalterados.


1.4.8.3
-------

**aoe2: arte HUD / mapa e conjuntos de arquitetura DE**

- **Problema**: o mod Age of Empires II DE não tinha PNG próprios de carta de comandos nem de mapa; Ctrl+F2 caía na arte base. Civilizações compartilham tipos como ``militia``; um miliciano distinto por civ não bate com DE (conjuntos regionais, não IDs por civ).
- **Mudança**: camadas de recursos posteriores cobrem PNG de mesmo nome. aoe2 traz ``mods/aoe2/ui/icons`` e ``ui/map``. Geometria inicial: ``python tools/gen_aoe2_hud_icons.py``; PNG próprias não precisam do script. ``ui/architecture.txt`` agrupa civs (ex. ``western_european``); a busca é ``ui/map/<conjunto>/<tipo>.png``. Civs do mesmo conjunto compartilham arte. Depósitos e fauna neutros ficam no nível superior. RGB (``rim``, etc.) só afetam o gerador. Mods estilo StarCraft com tipos distintos por raça (``marine`` / ``zergling`` / ``zealot``) não precisam de subpastas de arquitetura.
- **Alcance**: carga de PNG HUD/mapa; arte aoe2 e ``architecture.txt``. TTS / jogo às cegas inalterados.


1.4.8.2
-------

**aoe2: pesca guiada pelas rules (peixe de costa / mar fundo)**

- **Problema**: o mod DE só tinha viveiros do barco de pesca. Não havia depósitos de costa nem de mar fundo; os aldeões não pescavam de terra. Cais e viveiro eram feudais, por isso não havia pesca na Idade das Trevas.
- **Mudança**: um depósito com ``gather_from_shore 1`` é recolhido por trabalhadores de terra numa casa terrestre adjacente. aoe2: ``shore_fish`` (200 comida) e ``deep_fish`` (225, só barcos). Redes de emalhar e o ritmo japonês cobrem as três fontes. Cais e viveiro na Idade das Trevas (transporte / galé / nau mercante ficam feudais).
- **Alcance**: recolha/IA/mapas aleatórios; rules aoe2 e mapas de água.

**Correção: recolher / construir / reparar / depositar soam no alvo**

- **Problema**: os ciclos estavam no aldeão, por isso o estéreo soava no trabalhador. A pesca de costa soava em terra.
- **Mudança**: ``noise_when_exploiting_*`` / ``noise_when_building`` (opcional ``noise_when_repairing``) no trabalhador; coordenadas no depósito ou edifício. ``store_resource1`` … no aldeão/barco **ou** armazém; se ambos existirem, ganha o trabalhador. Estéreo no armazém. ``store_resource_0`` está obsoleto.
- **Alcance**: todos os mods.

**Correção: mapas só com starting_squares usavam sempre um spawn fixo**

- **Problema**: os mapas multiplayer AoE2 DE listam ``starting_squares`` e omitem ``starting_units`` (predefinições da raça). Slots vazios perdiam a casa, por isso o centro da cidade / aldeões da facção usavam sempre ``starting_squares[índice_do_jogador]``. ``random_starts 1`` não baralhava.
- **Mudança**: cada slot de spawn guarda a sua casa. Com inícios aleatórios por omissão essas casas são baralhadas e as predefinições da raça caem na sorteada. ``random_starts 0`` continua a ordem da lista.
- **Alcance**: todos os mapas que usam ``starting_squares`` sem unidades por slot (incluindo aoe2).


1.4.8.1
-------

**Melhoria: alcance ao reivindicar ovelhas alinhado ao AoE2 DE (4 m + raios de colisão)**

- **Problema**: as ovelhas usavam ``claim_range 12000`` (um quadrado inteiro de 12 m), muito além do raio de busca do DE (~4 casas). O quadrado de 12 m é uma célula de navegação para jogo sem visão; as coordenadas continuam contínuas, cerca de 1 m por casa. A reivindicação comparava só os centros, sem raios de colisão.
- **Mudança**: as ovelhas usam ``claim_range 4000`` (~4 m). Reivindicar/roubar é bordo a bordo: distância entre centros ≤ ``claim_range`` + ambos os ``radius`` (175 mm cada se houver colisão).
- **Alcance**: rules de base e ovelhas aoe2; todo o gado ``claimable`` com ``claim_range``.

**Correção: nomes numéricos de gravações/replays eram lidos como IDs do tts.txt**

- **Problema**: ao renomear uma gravação para ``1`` dizia «estás» / «you are» (id 1 do tts.txt) em vez do número 1. O mesmo nos replays.
- **Mudança**: nomes escolhidos pelo jogador (gravações e replays, incluindo a confirmação ao apagar) usam ``literal_text_msg``. Nomes automáticos ``replayN_timestamp`` e ficheiros antigos só com carimbo de data longo continuam a ler a hora e o índice.
- **Alcance**: menus de carregar jogo e de replay.


1.4.8.0
-------

**Correção: a TTS do buff ao apanhar lia milipontos de vida**

- **Problema**: no td2, apanhar uma espada dizia dano corpo a corpo +7000000. As rules ``stat mdg`` / ``v 7000`` guardam 7_000_000 milipontos; o anúncio tratava esse valor interno como o de ecrã.
- **Mudança**: os buffs temporários dividem as stats de precisão (hp, mdg, etc.) por ``PRECISION`` antes da TTS. Os acumuladores de produção ficam em unidades de ecrã.
- **Alcance**: TTS ao ganhar um buff em todos os mods.

**Computador: atrair presas que contra-atacam ao depósito de comida antes de as matar**

- **Problema**: aldeões ociosos atacavam animais ``is_huntable`` no sítio. Javalis com ``pursue_attacker`` lutam no campo. Não havia «bater uma vez e arrastar para casa».
- **Mudança**: um caçável que não é ``herdable`` / ``claimable`` e tem ``pursue_attacker`` (javalis aoe2) leva um golpe; o aldeão corre para um edifício que guarda o recurso 3 (centro da cidade, moinho, etc.) e mata-o lá. Caçáveis que não contra-atacam (veados) continuam a ser mortos no sítio. As ovelhas continuam a ser levadas ao depósito. Sem nomes de tipo fixos. O corredor não se vira a lutar a caminho.
- **Alcance**: jogadores computador; mods com esses flags (incluindo aoe2).

**Mapeamento de teclas: estado do recurso 4**

- **Problema**: o aoe2 já ligava a pedra a Shift+X, mas o catálogo de reatribuição só listava os recursos 1–3.
- **Mudança**: os catálogos global e clássico incluem o estado do recurso 4. No aoe2 o predefinido continua Shift+X.
- **Alcance**: reatribuição de teclas; id TTS 5508.

**Teclas clássicas: Shift direito+C / B copiam a voz secundária**

- **Problema**: as teclas em camadas podiam copiar a voz secundária para a área de transferência; o ``legacy_bindings.txt`` clássico não tinha essas teclas.
- **Mudança**: ``res/ui`` e ``mods/aoe2/ui`` ``legacy_bindings.txt`` acrescentam Shift direito+C copiar e Shift direito+B acrescentar a voz secundária.
- **Alcance**: esquema de teclas clássico.


1.4.7.9
-------

**Melhoria: reivindicar/roubar ovelhas anuncia a civilização e se é inimigo**

- **Problema**: reivindicar ou roubar uma ovelha dizia sempre «ovelha , reivindicado», sem saber que civilização a levava.
- **Mudança**: a reivindicação própria continua curta. Se um inimigo a leva (e vês quem reivindica) diz-se «ovelha reivindicada bizantinos , inimigo»; um aliado nomeia a civ e «aliado». Mods de uma só facção omitem o nome da civ mas ainda dizem inimigo/aliado. No nevoeiro, se não vires quem reivindica, não há anúncio.
- **Alcance**: TTS do cliente; todos os mods com gado ``claimable`` (incluindo ovelhas aoe2).

**Melhoria: capturar edifícios anuncia o nome e a quantidade (igual às mortes)**

- **Problema**: a captura só tocava um som, sem dizer que edifício tinha sido tomado.
- **Mudança**: se perdes o teu: «1 câmara municipal ocupado». Se tomas um inimigo: «1 centro da cidade capturado». Vários do mesmo tipo no mesmo momento: «2 quartéis ocupados / capturados». A quantidade segue as mortes: tipos com número incluem a contagem; ``no_number`` únicos omitem o «1». Ver outros capturar continua a ser só o som.
- **Alcance**: TTS do cliente; todos os edifícios capturáveis (incluindo muros, portões e centros da cidade aoe2).


1.4.7.8
-------

**Correção: o servidor ainda listava a partida em curso depois de terminar**

- **Problema**: no fim de uma partida multijogador, o cliente por vezes não enviava ``quit_game`` (erro na TTS da pontuação, falha ao carregar o mapa, ou o comando só ia depois do resumo). Se alguém ficasse no lobby, a sala permanecia na lista em curso / espetar.
- **Mudança**: a sala é cancelada antes da TTS da pontuação; ao sair da UI da partida envia-se ``quit_game`` outra vez se ainda não tiver sido enviado. Comandos do lobby e uma limpeza do servidor fecham salas sem ninguém a jogar. Um ``quit_game`` duplicado no lobby é ignorado (sem aviso).
- **Alcance**: servidor e cliente multijogador.

**Empacotamento: a instalação Windows já não duplica Tcl/Tk**

- **Problema**: ``tcl8`` / ``tcl8.6`` / ``tk8.6`` existiam na raiz da instalação e também em ``share/``, cópias idênticas, cerca de 5 MB a mais.
- **Mudança**: fica só a cópia do cx_Freeze em ``share/``; a janela de atualização prefere ``share/``.
- **Alcance**: pacote Windows.


1.4.7.7
-------

**Motor: salva de guarnição do edifício (por regras, independente da arma)**

- **Problema**: centros da cidade aoe2 vazios ainda disparavam (dano à distância do edifício), ao contrário da DE. As +5 salvas teutónicas com o centro vazio e Tigui maliano +8 não se exprimiam nas rules. Um campo chamado arrows não serviria a um edifício de canhão.
- **Mudança**: com ``garrison_shots 1``, tiros = ``base_shots`` + unidades de guarnição que disparam, teto ``max_garrison_shots`` (predefinição 10). Um edifício vazio com ``base_shots 0`` não dispara; teutões ``base_shots 5``; Tigui usa o ``effect bonus base_shots 8`` já existente. O tipo de dano continua a ser o ``rdg`` do edifício (flecha, canhão ou outro à distância). A salva é do edifício, não tiros de passageiros. O motor não testa nomes de civilização.
- **Alcance**: todos os mods; os centros da cidade aoe2 ativam-no. Castelos e torres continuam a disparar vazios.

**aoe2: malianos**

- **Problema**: o mod não tinha a civilização maliana.
- **Mudança**: décima terceira civ. Edifícios −15 % de madeira excepto quintas; milícia/lanceiros do quartel +1/+2/+3 de armadura perfurante Feudal/Castelo/Imperial (não Gbeto); aldeões entregam +10 % de ouro; pesquisa universitária de equipa 80 % mais rápida (``team_on_phase`` + ``time_cost -44%``). Unidade única Gbeto; tecnologia de castelo Tigui (200 comida 300 madeira, ``base_shots`` +8 no centro); tecnologia imperial Farimba (corpo a corpo de cavalaria +5). Introdução ``8532``.
- **Alcance**: mod aoe2.

**aoe2: cascas de edifícios de civ sem título de estilo**

- **Problema**: cascas como ``malian_barracks`` não herdavam título, por isso o edifício acabado não tinha nome. Quintas/centros teutónicos e o mosteiro bizantino também não tinham ``is_a`` em ``style.txt``.
- **Mudança**: essas cascas apontam com ``is_a`` para o edifício genérico; um teste exige títulos nas cascas seguintes.
- **Alcance**: estilo UI aoe2.


1.4.7.6
-------

**aoe2: bónus das doze civilizações alinhados com a Definitive Edition atual**

- **Problema**: os bónus civ ainda seguiam um snapshot ~2022 (p.ex. chineses 10/15/20 % nas tecnologias, centros da cidade 10 de população), não a DE atual. O motor também não exprimia pesquisa partilhada de equipa, roubo de rebanho vigiado nem descontos de custo por idade.
- **Mudança**: as doze civs (bretões, francos, chineses, mongóis, bizantinos, japoneses, teutões, vikings, vietnamitas, portugueses, astecas, celtas) usam bónus e bónus de equipa DE atuais. Onde as rules não chegavam, o motor ganhou campos sem nomes de civ: ``team_on_phase``, ``grant_tech_on_phase``, ``team_share_research`` (tecnologia e edifícios anfitrião opcionais, p.ex. escaramuçador imperial vietnamita para aliados), ``team_farm_food_pct``, ``reveal_enemy_town_centers``, ``research_cost_zero_slot`` / ``research_time_percent``, ``gather_byproduct``, resistência de equipa à conversão, etc.
- **Alcance**: mod aoe2; os novos campos de raça servem outros mods.

**Motor: reclamar / roubar rebanhos (por regras)**

- **Problema**: a posse por proximidade ``claimable`` não estava no ciclo da unidade. O «não se rouba rebanho vigiado / rouba-se se não estiver protegido» do AoE2 não tinha flags.
- **Mudança**: animais ``claimable`` neutros passam a um jogador não neutro próximo. O rebanho com dono pode ser roubado: qualquer um se não houver guarda; bloqueado se houver uma unidade viva do dono; raça ``herdable_steal_ignore_guards 1`` ignora essa guarda; ``herdable_steal_protected 1`` (predefinição 0) bloqueia esse bónus nos teus próprios animais. O motor não testa nomes de civilização.
- **Alcance**: todos os mods; os celtas aoe2 ativam ambos os flags.

**aoe2: início na Idade das Trevas como AoE2 (incluindo chineses)**

- **Problema**: o início era 1 aldeão, uma casa e sem batedor. Os chineses tinham 4 aldeões (+3 sobre uma base de 1), não os 6 + batedor da DE.
- **Mudança**: civs padrão: centro da cidade + 3 aldeões + cavalaria de exploração. Chineses: 6 aldeões + batedor (−50 madeira, −200 comida, centro 15 de população). Astecas: 3 aldeões + batedor águia, +50 ouro. Sem casa inicial (população do centro). Os scripts de campanha e aldeões extra da dificuldade da IA não mudam.
- **Alcance**: ``starting_units`` / ``starting_resources`` predefinidos das raças aoe2.

**aoe2: textos do seletor de facção em todos os idiomas do mod**

- **Problema**: as fichas G das civilizações só existiam em inglês e chinês.
- **Mudança**: ids ``8520``–``8531`` em todos os pacotes UI aoe2 (en, zh, de, fr, es, it, ru, be, pl, cs, sk, pt-BR, vi).


1.4.7.5
-------

**Correção: a ordem padrão do trabalhador num edifício danificado não era reparar**

- **Problema**: a alteração da caça fazia ``go`` em qualquer alvo vivo com dono. Edifícios aliados danificados (e estaleiros) caiam nesse ramo, por isso o aldeão andava em vez de reparar.
- **Mudança**: resolver primeiro a reparação padrão em estaleiros e alvos ``is_repairable`` com ``hp < hp_max`` (continua a exigir ``can_repair`` / ``can_build``; inimigos excluídos). Edifícios intactos, fauna e inimigos continuam ``go``.
- **Alcance**: ordem padrão dos trabalhadores em todos os mods.


1.4.7.4
-------

**Desempenho: velocidade F no início (loop do cliente)**

- **Problema**: com muitas unidades locais, o primeiro decode OGG de passos/ambiente podia travar um quadro e perder o tick seguinte, baixando a velocidade relativa de F.
- **Mudança**: esvaziar notifies do servidor com orçamento de ~8 ms (deixar ``voila`` para o quadro seguinte); repartir a animação; decodificar passos/ambiente (prioridade ≤ −10) em segundo plano e não roubar canais do mixer para esses sons.
- **Alcance**: cliente local, todos os mods.

**Limite de SFX: tiro/acerto, confirmação de ordem, passos, noise em loop**

- **Problema**: em combates densos o fio principal ainda processava sons que o mixer não consegue empilhar.
- **Mudança**: tiro/acerto no máximo 16 por tick (8 por quadrado); ``order_ok`` / ``order_impossible`` 2 por tick; passos 8 por onda de animação (4 por quadrado); noise em loop no máximo 3 por tipo de unidade/edifício (sem teto global de tipos). Morte, queda, proporção de PV e alerta de unidade própria atacada não são limitados.
- **Alcance**: cliente local, todos os mods.

**Correção: por vezes não tocavam acerto, proporção de PV nem morte**

- **Problema**: proibir decode OGG de combate no fio principal evitava engasgos, mas silenciava o primeiro acerto se o som ainda não estava em cache.
- **Mudança**: não descodificar no caminho de reprodução; pré-carregar acerto / ``proportion_*`` / morte quando o tipo aparece; fila curta de repetição se o decode ainda corre. O esvaziamento em rajada mantém-se.

**Correção: após o objetivo não se anunciava o quadrado inicial**

- **Problema**: a primeira atualização da câmara saltava a fala para não travar, guardava o anúncio e nunca o reproduzia.
- **Mudança**: anunciá-lo uma vez depois de esvaziar eventos (coordenadas, terreno e resumo de camponeses/casas/centro da cidade/mina).

**Correção: o quartel base treinava arqueiro negro em vez de arqueiro**

- **Problema**: a linha de treino ao estilo AoE2 tratava qualquer ``can_upgrade_to`` como a forma que o prédio devia treinar. Arqueiro→arqueiro negro (morph com torre de magos) não é linha de quartel.
- **Mudança**: só formas ``line_upgrade`` / ``no_auto_upgrade`` alteram o menu de treino (milícia→homem de armas fica nas rules do aoe2). O quartel base continua a treinar arqueiro; o arqueiro negro continua a ser uma melhoria de arqueiros existentes. Um mod não deve reescrever os menus do jogo base nem de outros mods.

**Correção: Opções → biblioteca de voz secundária lia 5762 e 5778**

- **Problema**: ao abrir o editor da voz secundária em Opções, os ids ``5762`` / ``5778`` eram lidos como dígitos, não como «biblioteca de voz secundária» e a dica das teclas.
- **Mudança**: resolver msgparts antes de falar. O editor é uma lista de submenu normal; o feedback usa a voz do menu para um canal secundário mudo não parecer um ecrã vazio.


1.4.7.3
-------

**Desempenho: contagens e memo do turno da IA**

- **Problema**: com muitos computadores, ``Computer.play`` varría ``nb`` / ``future_nb`` e recalculava prédios/reserva de madeira da linha get várias vezes por turno.
- **Mudança**: índice de tipos por turno da IA; ``check_type`` mais barato; memo das consultas do plano (makers pendentes, madeira, etc.), invalidado após treino/construção. Sem mudar o combate/percepção.
- **Alcance**: computadores em todos os mods.

**aoe2: IA por idade — treina e ataca**

- **Problema**: ``mods/aoe2/ai.txt`` misturava eras numa só linha get; a poupança de comida adiava o exército e o watchdog saltava gets incompletos.
- **Mudança**: ondas Dark / Feudal / Castle; watchdog não corta a eco da Idade das Trevas; exército feudal da linha atual não fica preso pelo castelo seguinte; após o castelo, reserva madeira para a oficina de cerco sem congelar fazendas. Scripts e dificuldades atualizados.
- **Nota**: a subida de idade pode partilhar o motor, mas a poupança/ondas do aoe2 seguem as próprias rules — outros mods com eras não precisam do mesmo comportamento.

**Correção: res padrão construía quartel e não treinava**

- **Problema**: a lógica de «maker não pago» do aoe2 tratava makers unidade→unidade (``darkarcher``) e estaleiros em mapa terrestre como prédios a poupar, adiando infantaria/arqueiros.
- **Mudança**: só prédios reais; em mapas sem água, ignora unidades/docas aquáticas. O res padrão treina e ataca com o quartel pronto; a reserva de madeira da oficina no aoe2 mantém-se.

**Correção: computadores presos na get feudal — não chegam a castelo / aríetes**

- **Problema**: o plano mantém de propósito o exército feudal atual sem clicar Idade dos Castelos. Se as tropas morrem na base inimiga, o get nunca completa. Ao mesmo tempo ``_watchdog_should_wait`` tratava a madeira da oficina seguinte e comida/madeira de treino como «ainda a progredir», reiniciando o temporizador, pelo que o watchdog nunca saltava a get feudal e a onda de castelo (ferreiro, Idade dos Castelos, oficina, aríetes) não começava.
- **Mudança**: quando a get atual já não precisa de uma idade mas uma onda posterior ainda precisa de castelo, o temporizador só espera prédios de produção da linha atual por pagar (quartel / campo de tiro, etc.) — não a madeira da oficina nem o treino. Gets de cerco continuam a pausar corretamente com oficina pronta e madeira de aríete em falta.
- **Alcance**: computadores em todos os mods. Qualquer script aoe2 «exército feudal → tropas/cerco de castelo» beneficia.

**Correção: computadores não levam ovelhas próprias ao centro da cidade antes de abater**

- **Problema**: muitos mods (incluindo aoe2) deixam ``can_herd 0`` e usam ``claimable``. A IA não enviava ovelhas próprias como unidades controláveis ao depósito de comida e metia-as em ``auto_explore`` / ondas de ataque, pelo que vagueavam ou morriam no campo em vez de deixar ``food_livestock`` no centro da cidade.
- **Mudança**: gado próprio (``herdable`` / ``claimable``) faz ``go`` sozinho para um prédio que guarda comida; aldeões só abatem lá e depois recolhem. Ovelhas claimable neutras: primeiro ``go`` para reivindicar. Ficam de fora de exploradores e lutadores idle. Não exige ``can_herd``; o caminho de pastoreio mantém-se.
- **Alcance**: computadores em todos os mods; ovelhas aoe2 e pastagens mongóis beneficiam.


1.4.7.2
-------

**aoe2 / motor: empacotar / desempacotar o trabuco (por regras) + progresso proportion**

- **Problema**: unidades de cerco «packable» só atrasavam o primeiro tiro após mover; não havia estado real nem ``proportion_*``.
- **Mudança**: regras ``packable``, ``unpack_time`` / ``pack_time``, opcionais ``packed_mdf`` / ``packed_rdf``, ``spawn_packed``. Empacotado = só mover; desempacotado = só atacar. Progresso ``completeness`` → ``proportion_*``. UI: empacotar / desempacotar.
- **Docs**: ``mod/modding.htm``.

**aoe2: correção de Coleira / Arado pesado / Rotação de culturas duplicados em aldeões**

- **Problema**: o ``can_use_tech`` do camponês listava as techs genéricas do moinho e os aliases francos de custo 0 (``frank_horse_collar`` etc.). Os aliases compartilham o título, então a tela de atributos lia cada nome duas vezes.
- **Mudança**: aldeões não francos ficam só com ``horse_collar`` / ``heavy_plow`` / ``crop_rotation``. Francos usam ``frank_villager``, só com os aliases grátis.

**Correção: ``gather_byproduct`` (ex. Papel-moeda) não aparecia nos atributos**

- **Problema**: o efeito é um terno (depósito, ritmo). A UI lia como par, usava o depósito como valor, perdia o ritmo e escondia a linha.
- **Mudança**: mostram-se depósito, recurso secundário e ritmo por segundo (Papel-moeda: depósito de madeira, ouro, +0.014/s). As rules continuam com o tipo de depósito (ex. ``wood``).

**Novidade: ouvir os bônus de civilização ao escolher a facção**

- As setas leem só o nome. Com ``intro``, pressione **G** para um submenu e use cima/baixo frase a frase (Enter repete; Esc volta). Sem ``intro``, sem mudanças.
- aoe2: as doze civs têm texto em inglês e chinês.

**aoe2: pastores e caçadores usam depósitos de carcaça separados (orientado a rules)**

- **Problema**: ovelhas e cervos/javalis compartilhavam ``food_carcass``, então o bônus de pastores britânicos e o de caçadores mongóis aceleravam os dois trabalhos.
- **Mudança**: ``herdable`` deixam ``food_livestock``; a caça continua com ``food_carcass``. Britânicos: ``gather_time_food_livestock -20%``. Mongóis: ``gather_time_food_carcass -29%``. O motor casa ``gather_time_<depósito>`` e a caça da IA a partir das rules (``food_deposit`` / ``is_huntable``), sem hardcode de civ.
- **Docs**: ``player/hunting.htm``, ``mod/modding.htm``.

**Novidade: ``pursue_attacker`` — javalis perseguem entre casas (estilo AoE2)**

- **Problema**: javalis contra-atacavam em ``guard``, mas ``AttackAction`` só perseguia entre casas no modo ``chase``, então ao sair o aldeão a perseguição parava e não dava para atrair ao centro da cidade.
- **Mudança**: o flag de rules ``pursue_attacker 1`` mantém o ataque seguindo entre casas (sem exigir inimizade diplomática). Javalis nas rules base e aoe2 ativam; cervos/ovelhas continuam com ``flee_on_hit``.
- **Docs**: ``player/hunting.htm``, ``mod/modding.htm``.

**Novidade: ``pursue_leash_range`` — soltar agressão ao abrir distância**

- **Problema**: só com ``pursue_attacker``, ``last_attacker`` mantinha a perseguição mesmo com grande distância (não o deaggro por LOS do AoE2).
- **Mudança**: inteiro de rules ``pursue_leash_range`` (mm; ``0`` = sem limite). Além disso, esquece o atacante, para o ataque e volta para casa. Javalis usam ``48000`` (~4 casas).
- **Docs**: ``player/hunting.htm``, ``mod/modding.htm``.

**Novidade: ``claimable`` + pasto (reivindicação AoE2 / pasto AoE4, por rules)**

- **Problema**: a condução só seguia sem mudar dono; não havia reivindicação por proximidade nem pastos que geram gado.
- **Mudança**: animais ``claimable`` neutros passam a qualquer unidade não neutra próxima (``claim_range``; ``can_herd`` continua separado). Edifícios: ``spawns_unit`` + ``spawn_player_cap`` / ``spawn_immediate`` (aoe2: ovelha ``claimable``; ``pasture`` mongol).
- **Docs**: ``player/hunting.htm``, ``mod/modding.htm``.


1.4.7.1
-------

- **Problema**: o canteiro (``BuildingSite``) expunha o menu de treino/pesquisa do prédio-alvo, então um quartel podia treinar antes de ficar pronto.
- **Mudança**: canteiros inacabados não listam treino/pesquisa e não podem produzir.
- **Alcance**: todos os mods (incluindo aoe2).
- **Código / testes**: ``world_build_rules.py`` (``is_unfinished_building``, ``effective_can_train`` / ``effective_can_research`` / ``building_can_operate``); ``test_can_train_upgrade.py``.

**Correção: ao concluir, o prédio nasce com o HP de bônus, não para ser consertado**

- **Problema**: na conclusão o HP atual usava o ``hp_max`` da classe (ex. quartel 1200), enquanto o ``hp_max`` da instância já incluía bônus (bizantinos Idade das Trevas +10% → 1320). Aldeões consertavam a «falta».
- **Mudança**: na conclusão usa-se o ``hp_max`` da instância (menos dano durante a obra). Como no AoE2: termina com HP cheio com bônus, não se repara depois.
- **Alcance**: todos os mods.
- **Código / testes**: ``worldcreature.py`` (``BuildingSite._complete_construction``); ``test_z5_byzantine_barracks_hp.py``.

**aoe2: civilização Celtas; campanha de William Wallace como celtas**

- Celtas: UU Saqueador woad; UT Fortaleza / Furor Céltica; bônus de infantaria, lenhadores e cerco.
- Campanha Wallace: jogador ``default_faction celts``; PCs ingleses ``faction britons``.
- Mapas: ``computer_only … faction <nome> …`` atribui civilização por PC. Ver ``mod/mapmaking``.


1.4.7.0
-------

**Melhoria: SFX de passagem/bloqueio sobrepõe as coordenadas na navegação do mapa**

- **Problema**: com as setas, o som de passagem (ex. ponte) ou de bloqueio ia na fila de voz e terminava antes das coordenadas / nomes, com atraso perceptível.
- **Mudança**: esses efeitos tocam de imediato no mixer de SFX; coordenadas e nomes continuam na fila de voz, começando juntos.
- **Alcance**: navegação normal, troca de casa no zoom, bloqueio em primeira pessoa.
- **Código**: ``clientgame/game_navigation.py`` (``_play_movement_sfx``), ``clientgamefocus.py``, ``clientgame/game_audio.py``.


**Novidade: recompensa de recurso ao matar ``kill_resource_vs`` (sem ouro fixo)**

- **Uso**: ao matar um tipo correspondente, o matador ganha um **recurso escolhido** (ex. Chefes: ouro em aldeões); o motor **não** fixa «ouro» nem ``resource1``.
- **Sintaxe**: ``effect bonus kill_resource_vs <tipo> <recurso> <quantidade>``, ex. ``kill_resource_vs peasant resource1 5``. Recurso ``resourceN`` ou alias ``gold`` / ``wood`` / ``food`` / ``stone``. Match via ``type_name`` / ``is_a``.
- **Armazenamento**: ``tipo_vítima → { resourceN: quantidade }``; ao matar, ``store`` e evento ``resourceN_reward``.
- **aoe2**: Chefes usa ``kill_resource_vs … resource1 5`` (aldeão / carroça / navio / monge).
- **TTS / UI**: «bônus de recurso ao matar vs» (sem chave crua ``kill_gold``).
- **Docs**: ``mod/modding``. Código / testes como na versão inglesa.


1.4.6.9
-------

**Novidade: previsão de projéteis por regras e velocidade de voo por via**

- **Voo**: ``rdg_projectile_speed`` / ``mdg_projectile_speed`` são **velocidades** (casas/s), não «segundos de voo»; só com o flag ``*_projectile`` correspondente. Tempo até o impacto = distância ÷ velocidade. ``projectile_speed`` compartilhado e ``*_delay`` legado estão obsoletos (migrados no carregamento).
- **Previsão**: ``projectile_lead 0|1`` (só projéteis à distância). Sem ``ballistics`` fixo.
- **Tech / UI**: ``effect bonus projectile_lead 1``; ``effect info``.
- **Docs**: `Previsão de projéteis <mod/projectile-lead.htm>`_; ``mod/modding``.

**Novidade: mercado configurável (compra/venda, tributo, comércio de rota)**


- Parâmetros ``market_currency``, ``market_commodities``, ``trade_hubs``, ``trade_rewards``, etc. — sem recursos fixos no motor.
- Ordens ``market_buy`` / ``market_sell`` / ``tribute`` / ``trade``. Docs: ``mod/market-system``, ``player/market-and-trade``; ``mods/aoe2/SOURCES.md``.

**Melhoria: renomear filtros de bônus para ``phase_bonus_targets`` / ``effect_bonus_targets``**

- Nomes principais emparelhados com ``phase bonus`` / ``effect bonus``.
- Aliases ainda válidos: ``phase_targets``, ``tech_effect_targets``, ``effect_targets``.

**Novidade: modos duais de coleta ``gather_mode trip|continuous``**

- Padrão ``trip``: um pulso ``gather_qty`` depois entrega (comportamento anterior).
- ``continuous``: preenche ``carry_capacity`` a uma taxa por segundo, depois entrega (estilo AoE II/IV).
- Rules: ``gather_mode``, ``carry_capacity``, ``carry_capacity_<type>``, ``gather_rate`` — veja docs de modding.
- ``mods/aoe2`` ativa continuous (carga 10, carcaça de caça 35).



**Melhoria: anunciar a facção após civ aleatória**

- Só se no lobby foi escolhido Aleatório **e** o mod tem mais de uma facção: após o objetivo inicial “você é” + civ; escolha manual ou uma só facção (ex. ``res`` base) fica em silêncio. ``Alt+C`` (``faction_status``) usa a mesma regra.
- Código: ``faction_announce.py``, ``worldplayerbase/base.py`` (``faction_was_random``), ``game_resources.py``, ``game_interface_base.py``; testes ``test_faction_status_announce.py``.

**Melhoria: ouvir a civ inimiga em mods multi-civ**

- Com mais de uma facção, o título de unidades inimigas/aliadas inclui a civ; ``F11`` e a seleção diplomática também dizem a civ após o nome.
- Código: ``faction_announce.py``, ``properties.py``, ``game_audio.py``.

**Novidade: ``on_phase`` e ``research_cost_discount`` / ``advance_cost_discount``**

- Recompensas por civ em ``class race``/``faction`` sem nomes fixos no motor.
- ``on_phase`` / ``research_cost_discount`` / ``advance_cost_discount``; ``phase bonus clear``; ``no_auto_upgrade 1``.
- Código: ``worldphase.py``, ordens, ``definitions.py``; testes ``test_faction_age_cost_discounts.py``.

**Novidade: templates de facção ``abstract`` e herança ``is_a`` no início**

- **Uso**: defaults de ``starting_resources`` / ``starting_units`` num pai abstrato (ex. ``Civilization``); cada civ ``is_a`` esse pai. O que o filho define prevalece; o omitido herda. Mapas sem unidades iniciais ainda usam o default da raça.
- **``abstract 1``**: só template — **oculto no seletor**; ``abstract`` não é herdado.
- **Herança**: ``class race`` = ``class faction``; cadeias ``is_a``. Linha explícita do mapa ainda vence.
- **Código / testes**: ``definitions.py``, ``test_faction_starting_inheritance.py``.

**Melhoria: isolar mapas e campanhas com um mod ativo (sem fallback para ``res``)**

- **Problema**: se um mod não tinha ``multi/`` ou ``single/`` próprios, os menus ainda listavam o conteúdo base de ``res``.
- **Mudança**: com qualquer mod ativo só se listam ``mods/<mod>/multi`` e ``mods/<mod>/single``; se não houver, as listas ficam vazias — **sem** voltar a ``res`` nem downloads. Sem mod, igual.
- **Código / testes**: ``lib/resource.py``, ``game.py``, ``test_mod_map_campaign_isolation.py``.

**Correção: ``starting_resources`` da raça ignorados se o mapa os omitir (início em 0)**

- **Problema**: as raças tinham ``starting_resources`` nas rules, mas mapas sem essa linha começavam em 0.
- **Causa**: ``_parse_map`` preenchia ``[0, 0, …]``; ``populate_map`` só usa o padrão da raça se a lista estiver vazia.
- **Correção**: lista vazia ``[]`` até o mapa definir ``starting_resources``; uma linha explícita do mapa (mesmo ``0``) continua a prevalecer.
- **Código / testes**: ``world_map.py``, ``test_race_starting_resources.py``.

**Correção: comentar ``LSHIFT C`` / ``LSHIFT B`` ainda copiava voz na partida**

- **Problema**: ``global_bindings.txt`` comenta por padrão Left Shift+C/B (copiar / anexar da biblioteca de voz primária), mas na partida ainda funcionavam.
- **Causa**: ``game_input_handler`` chamava ``voice_libs.handle_hotkey`` antes dos bindings, contornando a tabela de teclas.
- **Correção**: na partida Shift+C/B seguem **só os bindings**; um ``;`` no início desativa. Os menus mantêm Left/Right Shift+C/B em código. Right Shift+C/B (biblioteca secundária) continuam ativos por padrão.
- **Código / testes**: ``game_input_handler.py``, ``clientmenu.py``, ``voice_libs.handle_hotkey``, ``test_lshift_rshift_bindings.py``.


1.4.6.8
-------

**Novidade: habilidades automáticas na morte/destruição (``trigger_timing on_death``)**

- **Uso**: unidades ou edifícios podem disparar efeitos ao morrer — p.ex. um depósito de munição que explode com dano em área; também invocações, ``effect deploy``, etc.
- **Configuração**: em ``class skill``, ``auto_trigger 1``, ``manual_use 0``, ``trigger_timing on_death``, e ligar com ``can_use_skill`` (ou o legado ``death_trigger_skills``). Exemplo: ``effect harm_area 40 6`` (dano fixo 40, raio 6); também ``deploy`` / ``summon`` / ``buffs``.
- **Comportamento**: dispara em ``die()`` antes de apagar a entidade; permite HP já em 0; **ignora mana e cooldown**; centra em si (para AoE use ``effect_target self``); mortes em cadeia podem encadear mais ``on_death``. Diferente de ``mdg_explode`` / ``rdg_explode`` (só ao atacar). O mesmo skill pode ser ``manual_use 1`` + ``on_death`` (ex. depósito que se detona): um cast manual bem-sucedido é registado para a autodestruição **não explodir de novo**; destruído pelo inimigo ainda dispara uma vez.
- **Código / testes**: ``world_attributes.py``, ``worldcreature.py``, ``worldskill.py``; ``GENERIC_SKILL_SYSTEM.md``; ``test_death_skills.py``.


1.4.6.7
-------

**Correção: atacar um NPC neutro da história não o tornava hostil**

- Na campanha de Raynor (cap. 25), os guardas revidavam, mas continuavam ``neutral``, então o exército não os atacava sozinho.
- Causa: o duelo só fazia ``set_ai_mode offensive`` sem limpar ``Player.neutral``.
- Novo ``(set_neutral 0|1 [player])``; a neutralidade fica com guard — mudar para ofensivo/defensivo/perseguição (UI ou ``set_ai_mode``) remove; também ao ser atingido por um lado não neutro (não fauna); cap. 25 usa ``set_neutral 0`` no duelo e ``set_neutral 1 computer1`` ao recusar a aliança.
- **Código / testes**: ``worldplayerbase/base.py``, ``triggers.py``, ``25.txt``, ``test_campaign_alliance_transfer_triggers.py``, ``test_neutral_no_auto_attack.py``.

**Correção: a escolta de Marco atacava Raynor no duelo (cap. 27)**

- Deviam sair da arena; ``_notify_guard_units`` puxava o contra-ataque e a ordem só movia 8 de 12.
- Novo ``(set_counterattack 0|1 …)``; no início do duelo desativa o contra-ataque das 12 escoltas e elas saem com ``imperative go``.
- **Código / testes**: ``triggers.py``, ``27.txt``, ``test_campaign_alliance_transfer_triggers.py``.

**Correção: com cheats ativos, uma seta saltava várias casas**

- Em mapas grandes (ex. cap. 28) com cheatmode, Right uma vez ia a1→b1→c1→d1.
- Causa: ``select_square`` lento + key-repeat do pygame; o loop do jogo não limpava KEYDOWNs repetidos (o menu sim).
- Agora mantém só o primeiro KEYDOWN por tecla no lote e faz ``clear([KEYDOWN])`` depois de tratar.
- **Código / testes**: ``game_input_handler.py``, ``test_game_keydown_repeat_collapse.py``.


1.4.6.6
-------

**Correção: a verificação na inicialização às vezes não detectava versão nova**

- Com a verificação ao iniciar ligada, às vezes não havia aviso após abrir o jogo, mas Opções → Verificar agora encontrava a versão.
- Causa: o pedido ao GitHub pode levar ~20 s e a thread principal só esperava ~8 s; o tempo esgotado era tratado como «já atualizado».
- Agora a verificação começa mais cedo, espera terminar (~30 s) e, se ainda estiver pendente, usa a mesma verificação síncrona do menu.
- **Código / testes**: ``auto_update.py``, ``clientversion.py``, ``clientmain.py``, ``test_auto_update.py``.

**Melhoria: avisos de atualização visíveis na tela**

- Não só por voz: texto na janela, botões Yes/No (clicáveis), notas do changelog visíveis, e tentativa de trazer a janela para a frente.
- **Código**: ``pygame_ui.py``, ``clientmenu.py``, ``clientversion.py``.

**Correção: ao escolher ouvir as notas de atualização nada era lido**

- Depois de confirmar uma atualização nova, aceitar ouvir as notas não reproduzia o body do Release no GitHub (ou era cortado na hora pelo aviso de continuar).
- Causa: lista de ``literal_text_msg`` aninhada a mais, e ``voice.item`` não bloqueante interrompido pelo próximo aviso.
- Agora usa ``voice.menu(literal_text_msg(...))`` (bloqueia até terminar ou pular) e só então pede para continuar.
- **Código / testes**: ``clientversion.py``, ``test_auto_update.py``.

**Correção: deslocamento de tradução no TTS (chave ``5750``)**

- Em de / es / fr / it / pt-BR, a chave ``5750`` (idioma) estava errada com texto de «um contra muitos» por deslocamento de linhas.
- Corrigido em ``res/ui-de``, ``ui-es``, ``ui-fr``, ``ui-it``, ``ui-pt-BR`` ``tts.txt`` → Sprache / idioma / langue / lingua / linguagem.

**Correção: auditoria TTS multilíngue (ids faltantes e erros claros)**

- Vários idiomas estavam atrás do ``tts.txt`` inglês (cerca de 27 ids mais novos: solo/ar intransitáveis, ameaça, contagem regressiva de vitória, voz de acessibilidade, idioma padrão do sistema, etc.), com erros ou confusões (ex.: italiano: soldado como peão, furtivo = invisível, reunião = reorganizar; es/pt: furtivo como «roubado»; alemão: reunião como «você comanda»; população vs comida; velocidade da fala = velocidade de unidade; textos longos das bibliotecas de voz ainda em inglês).
- Completados os ids faltantes em ``ui-it``, ``ui-fr``, ``ui-es``, ``ui-de``, ``ui-pt-BR``, ``ui-ru``, ``ui-pl``, ``ui-cs``, ``ui-sk``, ``ui-be``, ``ui-vi`` (o chinês já estava completo); corrigidos erros claros; traduzidos os textos de voz/atualização que ainda estavam em inglês.
- **Alinhamento i18n**: executado ``python tools/i18n/extract_pot.py`` para que ``i18n/tts.pot`` e cada ``i18n/tts-*.po`` coincidam com ``res/ui-*/tts.txt``; rodar ``build_tts.py`` depois não apagará estas atualizações.
- **Arquivos**: ``res/ui-*/tts.txt``, ``i18n/tts.pot``, ``i18n/tts-*.po``.


1.4.6.5
-------

**Correção / novidade: gás do mod StarCraft esgota (extratores genéricos)**

- **Problema**: Assimilator / Extractor / Refinery produziam vespene ilimitado em ``production_qty`` (padrão 8) — diferente de StarCraft.
- **Regras**: o geyser tem reserva (padrão ``deposit_volume 5000``; ``geyser 1`` no mapa é marcador e usa esse valor, ou ``geyser 5000``); cada ciclo debita da reserva; ao zerar, o rendimento cai para ``depleted_production_qty`` (2).
- **Palavras-chave**: ``is_an_extractor``, ``deposit_volume``, ``depleted_production_qty`` (reutilizáveis em outros mods).
- **Código / testes / docs**: ver notas em inglês/chinês; ``mods/starcraft/readme.txt``.

**Melhoria: spawn larva/hatchery genérico com ``spawns_unit``**

- Sem nomes fixos ``hatchery``/``larva``; qualquer edifício pode usar ``spawns_unit`` + ``larva_cap`` + ``larva_spawn_time``.


1.4.6.4
-------

**Novo: Opções → Verificar atualizações agora**

- Se desligar a verificação ao iniciar, ainda pode checar o GitHub manualmente em Opções; se houver versão nova, o fluxo de confirmação é o mesmo.
- Anuncia se você já tem a versão mais recente ou se a verificação falhar.

**Melhoria / correção: pacote Windows com janela de atualização separada (com progresso)**

- Após confirmar, o jogo sai e ``soundrts.exe --soundrts-update`` abre **SoundRTS Update** para baixar/extrair com barra de progresso (evita “Não está respondendo” e travamentos ao carregar o módulo). A instalação usa ``tasklist`` sem ``find`` (conflito com Git), ignora ``user`` e reinicia. Temporários em ``user/tmp/`` (ou ``%APPDATA%\\SoundRTS\\tmp/``).
- **Código**: ``update_window.py``, ``update_core.py``, ``auto_update.py``, ``clientversion.py``, ``clientmain.py``, ``soundrts.py``, ``msgparts.py``, ``tts.txt`` (``5794``–``5798``).
- **Testes**: ``test_auto_update.py``.

**Correção: lentidão ao percorrer o menu de bibliotecas de voz com as setas**

- Em Opções → bibliotecas de voz, subir/descer ficava lento mesmo com uma linha curta selecionada, enquanto o texto longo de ajuda permanecia visível.
- Cada redesenho truncava linhas longas com um loop linear de ``font.size``.
- Agora o ajuste de texto do menu usa busca binária e cache.
- **Código**: ``lib/pygame_ui.py`` (``_fit_menu_text``).
- **Testes**: ``test_voice_libs_menu_arrow_profile.py``.

**Melhoria: textos de bibliotecas de voz / verificar atualizações passam a ids TTS multilíngues**

- Alguns textos existiam só como literais em chinês em ``msgparts.py`` e não seguiam o idioma da interface via ``tts.txt``.
- Agora são ids numéricos (cerca de ``5760``–``5793``) em ``res/ui`` e em cada ``ui-*`` ``tts.txt`` (zh/en completos; outros idiomas traduzem rótulos curtos, com inglês de reserva nos textos longos).
- **Código**: ``msgparts.py``, ``tts.txt`` por idioma.


1.4.6.3
-------

**Novo: verificar atualizações do GitHub ao iniciar e instalar com um clique (pacote Windows)**

- Na abertura, consulta o Release do GitHub ``tuohai/soundrts-ultimate-version``. Se houver versão mais nova: **Enter** para atualizar, **Esc** para cancelar.
- Opcionalmente, ouvir as notas do Release antes do download.
- **Pacote Windows**: baixa e extrai em ``tmp`` da configuração (portátil ``user/tmp/``, instalado ``%APPDATA%\\SoundRTS\\tmp/``); ao sair, um script curto sobrescreve a pasta e reinicia. A pasta ``user`` é **ignorada** (saves/ajustes locais). Após aplicar, esses temporários são apagados.
- **Execução a partir do código-fonte**: só abre a página de download (não sobrescreve o projeto).
- Menu de opções: **Verificar atualizações ao iniciar o jogo** (ligado por padrão; Enter alterna). Opção ``check_updates_on_start`` em ``SoundRTS.ini``.
- **Código**: ``auto_update.py``, ``clientversion.py``, ``clientmain.py``, ``config.py``.
- **Testes**: ``test_auto_update.py``.

**Melhoria: scroll pelas bordas e zoom com a roda em mapas grandes Ctrl+F2 (estilo Age of Empires)**

- Em mapas grandes, passar o mouse pelas casas **não salta mais a câmera**.
- A vista só se move com o ponteiro na **borda do mapa**; roda para cima/baixo aproxima/afasta.
- Clique no minimapa e saltos pelo teclado ainda centralizam a vista.
- **Código**: ``clientgamegridview.py``, ``game_input_handler.py``, ``game_navigation.py``.
- **Testes**: ``test_gridview_viewport.py``, ``test_zoom_mouse.py``.


1.4.6.2
-------

**Novo: trocar o idioma da interface pelo menu de opções**

- Menu principal → **Opções** → **Idioma**: escolha um idioma ou **Padrão do sistema** sem editar arquivos da pasta de instalação.
- A preferência é salva em ``language.txt`` do usuário (``user/language.txt`` ou ``%APPDATA%\\SoundRTS\\language.txt``). ``cfg/language.txt`` continua como fallback somente leitura.
- O arquivo do usuário tem prioridade sobre ``cfg/language.txt``.
- **Código**: ``clientmain.py``, ``lib/resource.py``, ``paths.py``.

**Melhoria: painel de atributos / mochila e equipamento / viewport de mapas grandes**

- Painel de atributos na seleção; mochila/equipamento com mouse; mapas grandes estilo Age of Empires (sem encolher).

**Correção: falha ao salvar retomada automática em mapas grandes**

- Ao sair no meio da partida em mapas grandes (ex.: ``cw1-mm`` 100×100), o autosalvamento de «continuar jogo» falhava e o log dizia incorretamente «mundo grande demais».
- **Causa**: ``local_client.interface`` era serializado (fontes/locks do pygame).
- **Correção**: ``interface`` não é salva (reconstruída ao carregar); só ``RecursionError`` / ``MemoryError`` são reportados como mapa grande demais.
- **Código**: ``worldclient.py``, ``game.py``, ``clientgame/game_resources.py``.


1.4.6.1
-------

**Correção / melhoria: unidades no mapa Ctrl+F2 e camadas de arte**

- **Correção**: unidades/edifícios do mapa principal quase grudados no topo por conversão mundo→tela errada; o eixo Y agora alinha com as casas.
- **Mouse / HUD / F8**: seleção, grade 5×3, fila; ``ui/icons`` (HUD) vs ``ui/map`` (mapa) vs ``ui/anims``.
- **Código**: ``clientgamegridview.py``, ``game_hud.py``, ``game_unit_anim.py``, etc.


1.4.6.0
-------

**Novo / melhoria: qualidade visual Ctrl+F2 (vista de cima)**

Em relação ao mapa de depuração antigo (blocos planos, muros pretos, pontinhos), esta versão melhora legibilidade e densidade de informação:

- **Terreno e atmosfera**: cores padrão legíveis sem ``color`` no style; terreno alto mais claro e levemente quente; névoa escurecida mas com matiz; mapa centralizado com margens.
- **Estrutura**: grade; muros vs saídas/passagens diferenciados.
- **Unidades e recursos**: formas distintas; cores de time; seleção; barras de vida; marcadores aéreos.
- **Rótulos e painel**: coordenadas base 1 (ex. 2,7), nomes e recursos; painel esquerdo ao passar o mouse.
- **Minimapa e botão de objetivos**: como no manual.
- **Código**: ``clientgamegridview.py``, ``game_visual_fx.py``, etc.

**Novo: F4 liga/desliga a voz de acessibilidade nos menus**

- Em **qualquer menu** (incluindo o menu de pausa), **F4** ou o item «alternar voz de acessibilidade» desliga/liga todo o TTS.
- **Desligado**: sem fala; SFX e música continuam; útil com Ctrl+F2.
- **Padrão ligado**; salvo em ``SoundRTS.ini`` (``speech_enabled``).
- **F4 na partida inalterado** (teclas em camadas: ainda Ajuda); só nos menus.
- **Código**: ``config.py``, ``lib/voice.py``, etc.; TTS 5740–5743.
- **Docs**: ``player/voice-libraries.rst``, manuais.

**Novo: menus visuais pygame e mouse (sem wxPython)**

- Menus principal/sub/pausa desenham uma lista na janela SDL (~960×640).
- **Mouse**: destaca ao passar; clique seleciona e anuncia; outro clique ou duplo clique confirma. Teclado inalterado.
- Jogo sem visão: TTS + teclado; o texto na tela é pixel e **em geral não chega a leitores/braille**.
- **Código**: ``lib/pygame_ui.py``, ``clientmenu.py``, ``lib/screen.py``.

**Novo: cut-scenes / sinopse / objetivos na tela**

- ``synopsis`` da campanha, ``sequence``, ``intro`` do mapa, objetivo inicial e F9 na partida mostram texto.
- **Objetivo inicial**: sempre rola; na partida dá para rever.
- **Cut-scenes / sinopse / intro**: local / treino / só vs PCs: Enter / Esc; online (dois ou mais humanos): rola.
- **Código**: ``lib/voice.py`` (play_cutscene_line / play_scrolling_line / play_narrative_line), ``clientmedia.py``, ``campaign.py``, etc.

**Melhoria: Ctrl+F2 persistente**

- Salvo como ``display_enabled`` em ``SoundRTS.ini``; restaurado na próxima abertura.
- **Código**: ``config.py``, ``clientmedia.py``.

**Correção: atraso ao saltar mapas por letra**

- Listas longas ~0,8 s por varredura TTS global; agora rótulos locais + cache.
- **Código**: ``lib/pygame_ui.py``, ``clientmenu.py``.


1.4.5.9
-------

**Melhoria: ``space`` do quadrado contado por aliança**

- **Antes**: Capacidade compartilhada; artilharia inimiga enchendo um quadrado bloqueava melee/cavalaria.
- **Agora**: Cada aliança tem o próprio orçamento até ``square_width``; ocupação inimiga não usa o seu. Ex.: com ``square_width 12``, cada lado pode ter doze ``space 1``. Aliados compartilham um orçamento.
- **Código**: ``worldroom.py``; treino/spawn passam o jogador.
- **Testes**: ``test_unit_square_space.py``, ``test_train_square_space.py``.

**Correção: recursos coletados entravam no estoque sem armazém**

- **Sintoma**: Após coletar, os trabalhadores podiam adicionar recursos ao estoque mesmo sem prefeitura / serraria ou outro prédio de armazenamento.
- **Causa**: Em terra, ``bring_back`` ainda chamava ``_store_cargo()`` quando ``nearest_warehouse`` não achava nada. Em 1.3.8.1 a carga era limpa e a ordem falhava; uma reescrita posterior depositava por engano.
- **Correção**: Sem armazém não deposita; mantém a carga, avisa uma vez ``order_impossible`` e para. A entrega continua depois de um armazém ser construído.
- **Código**: ``worldorders/gathering.py``.
- **Testes**: ``test_gather_requires_warehouse.py``.


1.4.5.8
-------

**Novo: ocupação abstrata do quadrado (``space``)**

- A propriedade ``space`` (precision; decimais permitidos) usa as **mesmas unidades que ``square_width``**. ``square_width 12`` = cada quadrado (ex.: a1) tem tamanho 12; ``space 1`` ocupa 1 desses 12 (no máximo 12); ``space 0.5`` → no máximo 24.
- Padrão ``space 0`` = ilimitado (legado). A capacidade é por aliança (veja 1.4.5.9); se o seu lado estiver cheio, você não pode entrar nem treinar ali. Voz: ``not_enough_space`` (TTS 5338); rótulo TTS 5733.
- Vanilla: peasant/footman ``space 0.25``; catapult ``space 1``.
- **Código**: ``definitions.py``, ``worldentity.py``, ``worldroom.py``, ``worldunit/world_movement.py``, ``worldorders/production.py``, ``worldplayercomputer_water.py``, ``msgparts.py``; ``res/rules.txt``, ``res/ui/style.txt``, ``res/ui*/tts.txt``.
- **Docs**: ``mod/modding.rst``, ``mod/mapmaking.rst``, manuais (todos os idiomas).
- **Testes**: ``test_unit_square_space.py``, ``test_train_square_space.py``.

**Novo: contagem regressiva de vitória de prédio (``victory_time``) e Maravilha**

- Qualquer prédio concluído com ``victory_time N`` (segundos) inicia uma contagem regressiva. Se o temporizador terminar e o prédio ainda existir, o dono (e o campo de vitória aliada) vence. Destruir o prédio cancela a contagem e anuncia.
- ``wonder`` (Maravilha) no vanilla (Idade Imperial): prédio tardio caro; ``victory_time 300`` (5 minutos). Atalho ``o``.
- Vozes 5720–5722 (início / cancelamento / restante); avisos em 120/60/30/10 s e 5…1.
- **Código**: ``building_victory.py``, ``worldunit/worldcreature.py``, ``world/world_core.py``, ``world/world_game.py``, ``definitions.py``, ``msgparts.py``; ``res/rules.txt``, ``res/ui/style.txt``, ``res/ui/tts.txt``, ``res/ui-zh/tts.txt``.
- **Docs**: ``mod/modding.rst`` (``victory_time``), manuais do jogador.
- **Testes**: ``test_building_victory.py``.

**Novo: requisitos ``any_buildings`` por grupo**

- ``requirements`` pode usar ``any_buildings <n> <group>_buildings``: o jogador deve possuir quaisquer ``<n>`` prédios distintos do grupo (AND com outros nomes simples na mesma linha).
- Pertencimento: prédios cujo ``requirements`` simples lista ``<chave>`` (após remover o sufixo ``_buildings``). Exemplo: ``requirements castle_age`` entra em ``castle_age_buildings``.
- Vanilla: ``imperial_age`` e ``castle`` (keep→castle) usam ``any_buildings 2 castle_age_buildings``.
- Voz: style ``parameters.any`` / ``parameters.buildings_of`` (TTS 5730–5731).
- **Código**: ``worldrequirements.py``, ``worldplayerbase/base.py``, ``worldphase.py``, ``worldplayercomputer.py``, ``clientgameorder.py``, ``attributes/display_interface.py``, ``definitions.py``, ``worldunit/worldcreature.py``; ``res/rules.txt``, ``res/ui/style.txt``, ``res/ui/tts.txt``, ``res/ui-zh/tts.txt``.
- **Docs**: ``mod/modding.rst`` (todos os idiomas).
- **Testes**: ``test_any_buildings_requirements.py``.


1.4.5.7
-------

**Correção: unidades presas atacando prédios sem ameaça em vez de combatentes**

- **Sintoma**: enquanto unidades destroem uma fazenda, prefeitura ou prédio semelhante, combatentes inimigos podem se aproximar e matá-las; os atacantes continuam batendo no prédio em vez de trocar de alvo.
- **Causa**: na 1.4, a resseleção de alvo era pulada durante o engajamento (desempenho). Prédios contam como inimigos vivos, então o combate grudava em fazendas. 1.3.8.1 só grudava em alvos com ``menace > 0`` e reescolhia quando o alvo atual não tinha ameaça.
- **Correção**: restaurado o comportamento 1.3.8.1—engajamento sticky e cache de decisão só com ``menace > 0``; prédios com ameaça 0 podem ser reescaneados, preferindo unidades de combate. Contra unidades ameaçadoras ainda retorna cedo (caminho quente intacto).
- **Código**: ``worldunit/world_ai_decision.py``.
- **Testes**: ``test_retarget_zero_menace.py``.

**Melhoria: bindings distinguem Shift esquerdo/direito (``LSHIFT`` / ``RSHIFT``)**

- Além de ``SHIFT``, pode-se usar ``LSHIFT`` e ``RSHIFT`` como modificadores (não misturar com ``SHIFT`` na mesma linha).
- A busca prefere o lado específico e depois cai no ``SHIFT`` genérico.
- Ativos por padrão: ``RSHIFT C`` / ``RSHIFT B`` (copiar/acrescentar **secundária**).
- ``LSHIFT C`` / ``LSHIFT B`` (principal) estão **comentados** em ``res/ui/global_bindings.txt``; remova o ``;`` inicial para ativar.
- **Dica:** use um leitor de tela como voz principal para não gastar ``F9``–``F12`` na principal; os atalhos estão quase saturados. Veja ``player/voice-libraries.rst``.
- **Código**: ``lib/bindings.py``, ``res/ui/global_bindings.txt``, ``hotkey_editor.py``.
- **Testes**: ``test_lshift_rshift_bindings.py``.

**Melhoria: piso de volume para casas distantes no pan de voz**

- Alertas faladas com posição não atenuam sem limite: o volume fica perto do de uma casa adjacente (um pouco mais baixo permitido). Os beeps do minimapa ainda usam atenuação completa por distância.
- **Código**: ``lib/sound.py``, ``clientgame/game_resources.py``, ``clientgame/game_unit_control.py``.
- **Testes**: ``test_spatial_voice_alerts.py``.

**Melhoria: multiplicador ``build_time`` em ``ai.txt``**

- Nova diretiva ``build_time <pct>`` (no início, fora do loop): porcentagem da duração normal de construção (``100`` = normal, ``50`` = o dobro de rápido).
- Exemplos: advanced/expert ``build_time 50``; nightmare ``build_time 40``.
- **Testes**: ``test_ai_start_settings.py``, ``test_ai_train_research_hp.py``.

**Melhoria: multiplicador ``gather_time`` em ``ai.txt``**

- Nova diretiva ``gather_time <pct>``: porcentagem da duração normal de coleta (``100`` = normal, ``50`` = o dobro de rápido). Diferente do campo ``gather_time`` de trabalhadores em ``rules.txt``.
- Exemplos: advanced/expert ``gather_time 50``; nightmare ``gather_time 40``.
- **Testes**: ``test_ai_start_settings.py``, ``test_ai_train_research_hp.py``.


1.4.5.6
-------

**Correção: Alt+Z só podia enfileirar mais um treino**

- **Sintoma**: após confirmar treinar camponês no hall, Alt+Z (``do_again now``) só adicionava mais um à fila; novas pressões não alongavam a fila (substituíam o único follow-up enfileirado).
- **Causa**: na 1.4, só um pedido normal podia ficar atrás de uma cabeça imperativa (para proteger ``auto_explore``). Pedidos de produção (train/research) também são ``is_imperative``, e foram atingidos por engano. 1.3.8.1 não tinha esse limite.
- **Correção**: pedidos de produção com ``never_forget_previous`` podem empilhar; o slot único continua para follow-ups normais atrás de cabeças imperativas de verdade.
- **Código**: ``worldunit/world_order.py``.
- **Testes**: ``test_train_queue_repeat.py``.

**Correção: primeiro Alt+Z (e semelhantes) trava ~0.6–1s**

- **Sintoma**: ao começar, o primeiro Alt+Z congela ~0.5–1s; 1.3.8.1 Alt+G não fazia isso.
- **Causa**: ``LALT`` → ``history_stop_primary`` → ``needs_sapi32`` iniciava a frio o helper SAPI 32-bit (PowerShell) mesmo com Nuance.
- **Correção**: vozes Nuance saltam o probe; cache de ``needs_sapi32``.
- **Código**: ``lib/game_tts.py``.
- **Testes**: ``test_nuance_skip_sapi32_probe.py``.


1.4.5.5
-------

**Melhoria: alertas de casa com pan estéreo (acompanha a vista)**

- Falas passivas ligadas a casa (inimigo, baixas, scout, alertas) panoramizadas em relação à casa de vista atual.
- O pan atualiza se você mudar de casa no meio da fala.
- **Código**: ``lib/voicechannel.py``, ``lib/message.py``, ``lib/game_tts.py``, ``lib/nuance_tts.py``, ``clientgame/game_unit_control.py``, ``clientgame/game_navigation.py``, ``tools/nuance_ve``, ``tools/sapi32``.
- **Documentação**: ``player/voice-libraries.rst``.
- **Testes**: ``test_spatial_voice_alerts.py``.

**Melhoria: a secundária foca no campo de batalha (economia/produção → principal)**

- Conclusão de unidade/prédio, pesquisa, avanço de era, recursos e «menu alterado» passam à biblioteca **principal**.
- **Documentação**: ``player/voice-libraries.rst``.

**Melhoria: Alt esquerdo / Alt direito filtram principal vs secundária**

- **Alt esquerdo** pula/para a principal; **Alt direito** pula/para a secundária.
- **Com secundária desativada**: ambos os Alt pulam a fala atual.
- **Documentação**: ``player/voice-libraries.rst``.

**Melhoria: buffer e frequência do mixer configuráveis (menos engasgos de SFX na partida)**

- Em ``SoundRTS.ini`` ``[audio]``: ``mixer_buffer`` (padrão ``2048``) e ``mixer_frequency`` (padrão ``44100``), aplicados na inicialização via ``pygame.mixer.pre_init``.
- Buffer maior = áudio mais estável, latência um pouco maior (``1024`` / ``2048`` / ``4096``). Valores inválidos vão para o mais próximo de ``512/1024/2048/4096/8192``.
- Canais de SFX: ``[general] num_channels`` (padrão ``16``; tente ``32`` se precisar).
- Depois de alterar, **reinicie o jogo**.
- **Código**: ``config.py``, ``lib/sound.py``, ``clientmedia.py``.
- **Documentação**: ``mod/audio-management.rst``.


1.4.5.4
-------

**Melhoria: bibliotecas de voz principal / secundária e interruptor**

- Na partida: operações do jogador usam a biblioteca **principal**; eventos passivos (baixas, descobertas…) usam a **secundária** (podem sobrepor-se; só Alt interrompe a secundária).
- Opções → Configurações da biblioteca de voz: volume / tom / velocidade / voz / dispositivo por biblioteca; ativar ou desativar a secundária.
- **F3 nos menus** ativa/desativa a secundária (não na partida); desativada, a principal anuncia tudo.
- Instale vozes SAPI ou pacotes ``voice.ini`` em ``user/voices``; um leitor de tela detectado pode assumir a principal.
- **Código**: ``lib/voice.py``, ``lib/voicechannel.py``, ``lib/game_tts.py``, ``lib/voice_libs.py``, ``lib/voice_packs.py``, ``clientmenu.py``, ``clientmain.py``, ``config.py``.
- **Documentação**: ``player/voice-libraries.rst``.
- **Testes**: ``test_secondary_voice_toggle.py``, ``test_secondary_alt_interrupt.py``.

**Melhoria: reforços de cartas e ``starting_units`` da IA consomem população**

- Unidades de cartas ``spawn`` / ``train_bonus`` usam o ``population_cost`` normal (não são mais grátis em população).
- Bônus ``starting_units`` em ``ai.txt`` também consomem população (igual ao início do mapa); aumente o teto com ``starting_population`` se precisar.
- **Código**: ``card_loadout.py``, ``worldplayercomputer.py``.
- **Documentação**: ``player/loadout-cards.rst``, ``mod/aimaking.rst``, ``mod/delayed-card-loadout.rst``, ``mod/achievement-system.rst``.
- **Testes**: ``test_card_loadout.py``, ``test_ai_start_settings.py``.

**Melhoria: multiplicadores ``train_time``, ``research_time`` e ``unit_hp`` em ``ai.txt``**

- Novas diretivas one-shot (no início da partida, fora do loop do script):
  - ``train_time <pct>`` — porcentagem da duração normal de treinamento (``100`` = normal, ``50`` = metade do tempo)
  - ``research_time <pct>`` — porcentagem da duração normal de pesquisa/avanço (``80`` = 20% mais rápido)
  - ``unit_hp <pct>`` — porcentagem do HP normal das unidades deste computador (``120`` = +20% HP)
- Exemplos em ``res/ai.txt``: advanced ``train_time 50`` / ``research_time 80``; expert também ``unit_hp 120``; nightmare ``train_time 40`` / ``research_time 60`` / ``unit_hp 140``.
- **Código**: ``definitions.py``, ``worldplayercomputer.py``, ``worldorders/base.py``, ``worldorders/production.py``, ``worldunit/worldcreature.py``; ``res/ai.txt``.
- **Documentação**: ``mod/aimaking.rst``.
- **Testes**: ``test_ai_start_settings.py``, ``test_ai_train_research_hp.py``.


1.4.5.3
-------

**Correção: soldados do computador intermediário presos em autoexploração (ataques muito atrasados ou instáveis)**

- **Sintoma**: Em mapas pequenos (ex.: ``jl1``), convidar um computador intermediário com humano ocioso gerava momento do primeiro ataque muito instável — às vezes ~6 min, às vezes 16–22 min. No 1.3.8.1 o computador agressivo atacava de forma estável por volta de 7–9 min no mesmo cenário.
- **Causa**: Desde o 1.4, ``take_order`` protege a ordem imperativa no topo (``auto_explore`` é imperativa): um ``go`` comum só entra na fila e não consegue substituir a exploração. ``_send_explorer`` ainda recallava o explorador antigo com ``go``, falhava e ia designando novos exploradores até quase todos os soldados ficarem em ``auto_explore``, de modo que ``constant_attacks`` não tinha combatentes ociosos.
- **Correção**: ``_send_explorer`` emite ``stop`` antes do recall e limpa exploradores extras para que normalmente só uma unidade explore.
- **Código**: ``worldplayercomputer.py`` (``_send_explorer``).
- **Verificação**: Comparação headless com vários seeds vs 1.3.8.1; após o conserto, o primeiro dano do intermediário em jl1 fica cerca de 5–7 min com dispersão ~1,5 min.

**Correção: salto por letra inicial no menu de mapas pulava o primeiro mapa e atrasava ao trocar de letra**

- **Sintoma**: Em Um jogador → Iniciar um jogo em (lista de mapas), uma tecla de letra muitas vezes caía na segunda correspondência (ex.: ``m`` → ``m2`` em vez de ``m1``, ``p`` → ``pm2`` em vez de ``pm1``); ao apertar outra letra havia uma pausa de cerca de 0,7–1 s antes do salto.
- **Causa**: O anúncio do título com ``keep_key`` recolocava na fila todos os ``KEYDOWN`` de auto-repetição, assim um toque era processado duas vezes; lembrar o último mapa inseria um duplicado no início da lista, que ganhava se compartilhasse a letra. ``_first_letter`` chamava ``translate_sound_number`` → ``_global_lookup_text`` nos nomes de mapa, custando ~1 s ao varrer uma lista de centenas de entradas.
- **Correção**: Manter só o primeiro ``KEYDOWN`` ao interromper a fala e limpar repetições após o salto por letra; com seleção nova, achar a primeira correspondência desde o início da lista; lembrar via ``default_choice_index`` em vez de duplicado; pegar o primeiro caractere do nome do mapa e consultar ids TTS numéricos só na camada local.
- **Código**: ``clientmenu.py``, ``lib/voice.py``.
- **Testes**: ``test_menu_first_letter_jump.py``.


1.4.5.2
-------


**Melhoria: menace multidimensional e overrides opcionais em rules**

- O ``menace`` padrão não é mais só dano: combina dano, cover/acerto, cooldown, wind-up (``*_ready``), HP, armadura, esquiva, alcance e velocidade (escolha de alvo e ameaça por casa).
- Campos opcionais: ``menace`` / ``menace_vs`` (absoluto), ``menace_mult`` / ``menace_mult_vs`` (peso sobre a base automática). Parâmetros: ``menace_armor_weight``, ``menace_dodge_weight``, ``menace_range_weight``, ``menace_speed_weight``, ``menace_hp_ref``.
- **Docs**: ``mod/modding.rst``, ``mod/aimaking.rst`` (EN/ZH).

**Melhoria: perseguição contínua entre casas (perseguição de verdade)**

- **Antes**: No modo ``chase``, quando o inimigo saía da casa a IA emitia ``go`` automático para casas vizinhas e atacava de novo — ainda por ordens; a unidade podia ficar “atacando” sem cruzar.
- **Agora**: ``chase`` mantém um único ``AttackAction`` no inimigo travado e segue pelas saídas entre casas, sem spam de ``go``.
- **Hold**: ``position_to_hold`` no spawn ainda impede sair em ofensivo / guarda. Defensivo / perseguição ficam isentos (a perseguição limpa o hold ao cruzar). ``go`` / ``attack`` normais ainda chamam ``stop()`` e limpam o hold.
- **Código**: ``worldaction.py``, ``worldunit/world_ai_decision.py``, ``worldunit/world_movement.py``.
- **Docs**: ``player/unit-default-behavior.rst``.
- **Testes**: ``test_chase_continuous_pursuit.py``.

**Melhoria: tela de atributos mostra stats com terreno em tempo real**

- Alt+V mostra ``mdg_on_terrain`` / ``rdg_on_terrain`` / ``mdg_cd_on_terrain`` / ``rdg_cd_on_terrain`` e modificadores de carga por terreno.
- O terreno da casa atual (``mdg_vs`` / ``rdg_vs`` / etc.) e ``*_on_terrain`` alimentam dano, cooldown e velocidade na UI (``*_vs`` de terreno = percentual decimal; ``speed_on_terrain`` continua velocidade absoluta).
- **Código**: ``attributes/terrain_effective.py``, ``attributes/combat_attributes.py``, ``attributes/basic_attributes.py``, ``attributes/bonus_handler.py``.
- **Testes**: ``test_terrain_attributes_ui.py``, ``test_terrain_effective_attributes.py``.

**Correção: Tab não encontra mais saídas em casas nunca exploradas**

- **Sintoma**: Em casas nunca visitadas, Tab ainda podia anunciar saídas do outro lado.
- **Causa**: A névoa lembrava saídas opostas antes da entrada real.
- **Correção**: Sem ``scouted_squares`` nem ``scouted_before_squares``, resumo / visibilidade em branco; névoa estática após visitar ainda permite Tab.
- **Código**: ``clientgame/game_unit_control.py``.
- **Testes**: ``test_unknown_square_tab_blank.py``.

**Correção: bip ``order_impossible`` após matar animal com Backspace**

- **Sintoma**: Após o ataque padrão a um animal caçável, tocava ``order_impossible``.
- **Causa**: ``AttackOrder`` tratava o alvo desaparecido como falha.
- **Correção**: Completar a ordem se o alvo sumir ou ``hp <= 0``.
- **Código**: ``worldorders/movement.py``.
- **Testes**: ``test_hunting.py``.

**Correção: ordem padrão em neutros e dano de caça**

- ``go`` normal / padrão em neutros (não imperativo) só move — sem AttackAction com dano zero.
- ``attack`` normal em ``is_huntable`` (incluindo caça padrão com Backspace) causa dano; só ataque imperativo faz a IA tratar neutros como alvos automáticos.
- **Código**: ``worldunit/world_ai_decision.py``, ``worldunit/worldcreature.py``.
- **Docs**: ``player/hunting.rst``, ``player/unit-default-behavior.rst``.
- **Testes**: ``test_neutral_no_auto_attack.py``, ``test_neutral_go_and_hunt_attack.py``.

**Correção: crash na atualização de percepção do jogador Computer (``_buckets`` ausente)**

- **Sintoma**: Durante a partida (especialmente com IA ``computer_only`` do mapa, aliados de IA ou após carregar um save) podia travar na etapa de percepção do loop principal com ``AttributeError: 'Computer' object has no attribute '_buckets'``.
- **Causa**: O índice espacial do jogador ``_buckets`` era inicializado apenas no wrapper ``Player.__init__``; salvar/carregar remove esse campo de cache; checagens em lote de visão aliada (``bulk_visibility_check``) chamam ``_potential_neighbors`` dos aliados e falhavam se um ``Computer`` ainda não tivesse ``_buckets``.
- **Correção**: Pré-inicializar ``_buckets`` em ``BasePlayer.__init__`` junto com os outros caches de percepção; ``_potential_neighbors`` usa um dicionário vazio quando estiver ausente; ``update_alliance`` limpa o cache de instância ``allied_vision`` para que mudanças de aliança não mantenham listas de aliados obsoletas.
- **Código**: ``worldplayerbase/base.py``, ``worldplayerbase/perception.py``, ``worldplayerbase/__init__.py``.
- **Testes**: ``test_meteors_computer_only.py``, ``test_phase3_parity.py``, ``test_neutral_passive_creep.py``.


1.4.5.1
-------

**Melhoria: cobertura de terreno, modificadores por unidade e notação percentual**

- ``class terrain`` em ``rules.txt`` agora suporta ``cover <solo> <ar>``, como ``speed``: ``terrain marsh h8`` no mapa herda cobertura padrão; linhas ``cover`` do mapa ainda sobrescrevem casas individuais.
- O terreno pode modificar **tipos de unidade** com ``speed_vs``, ``cover_vs``, ``dodge_vs``, ``mdg_vs``, ``rdg_vs``, ``mdg_cd_vs``, ``rdg_cd_vs`` (ex. ``speed_vs knight .25 archer .5``). Basta usar ``*_vs`` sem ``speed``/``cover`` global.
- Esses ``*_vs`` e ``mdg_on_terrain`` / ``rdg_on_terrain`` / ``mdg_cd_on_terrain`` / ``rdg_cd_on_terrain`` (e ``charge_*_terrain``) usam **percentuais decimais 0–1** (``.5`` = ±50%%, ``.1`` = ±10%%) em relação ao dano ou cooldown base atual da unidade.
- ``speed_on_terrain`` continua sendo **velocidade absoluta** (diferente de ``speed_vs`` em percentual).
- ``speed`` / ``cover`` do mapa afetam **todas** as unidades na casa; diferenças por unidade ficam nas defs de terreno ou unidade em ``rules.txt``.
- **Código**: ``worldterrain.py``, ``lib/square_terrain_rules.py``, ``world/world_map.py``, ``combat/hit_miss.py``, ``combat/damage_calculation.py``, ``combat/attack_action.py``, ``worldunit/world_movement.py``; mapas aleatórios emitem linhas ``cover`` (``rmg_templates.terrain_cover_line``).
- **Documentação**: ``mod/building-land-terrain.rst``; comentários em ``res/ui/editor_palette.txt``.
- **Testes**: ``test_terrain_cover_defaults.py``, ``test_terrain_unit_vs.py``, ``test_unit_on_terrain_percent.py``; ``test_combat_terrain_modifiers.py`` atualizado para casos percentuais.

Correções de bugs e melhorias de UX de voz/áudio:

**Correção: cooldown de ataque corpo a corpo / à distância (``mdg_cd`` / ``rdg_cd``) mais lento que nas rules**

- **Sintoma**: Com 1 s de cooldown nas rules (ex. camponês ``mdg_cd 1``), o intervalo real era visivelmente maior que em 1.3.8.1 (~1,5 s vs ~1,2 s; o segundo é apenas quantização do tick de 300 ms).
- **Causa**: (1) Com ``mdg_ready`` / ``rdg_ready`` em 0, o ramo de preparação ainda consumia um tick extra antes de atacar; (2) acertos instantâneos (``mdg_delay`` / ``rdg_delay`` 0) eram forçados a um mínimo de 100 ms em ``_schedule_ballistic_hit``; (3) ``attack_action.aim()`` e ``damage_effects._schedule_ballistic_hit`` definiam ambos o cooldown, com uma segunda gravação após o atraso que estendia ``next_attack_time``.
- **Correção**: pular preparação quando ``ready=0`` e atacar imediatamente; sem piso de 100 ms para acertos instantâneos; cooldown definido apenas uma vez em ``attack_action.aim()`` ao iniciar o ataque.
- **Nota**: ``charge_mdg_cd`` / ``charge_rdg_cd`` usam caminho separado (``receive_hit`` imediato, sem preparação/agendamento balístico) e não foram afetados; o ritmo misto carga + ataque normal melhora indiretamente com a correção do CD normal.
- **Código**: ``combat/attack_action.py``, ``combat/damage_effects.py``.
- **Testes**: ``test_attack_cooldown_timing.py``.

**Melhoria: rejeição de ordens go e aviso de voz em terreno intransitável**

- Unidades terrestres com ``go`` / ``patrol`` para casas ``is_ground 0``, ou aéreas para ``is_air 0``: ordem rejeitada na fila com ``ground_impassable`` / ``air_impassable``.
- Terreno com ``passable_units``: unidades fora da lista ouvem o título do tipo + ``passable_units_denied`` (5701); tipos na lista (incl. ``is_a``) ainda podem ``go``.
- **Código**: ``worldorders/base.py``, ``lib/square_terrain_rules.py``, ``clientgameentity/events.py``. **Testes**: ``test_water_impassable_order.py``.

**Correção: fantasma de neblina sem nome após suicídio de unidade**

- **Sintoma**: Após uma unidade se suicidar, percorrer alvos com Tab na mesma casa ainda podia selecionar um objeto sem nome legível.
- **Causa**: Após a morte ``place is None``, a memória da neblina de guerra não era limpa a tempo; objetos em memória podiam ter um ``title`` (sufixo de neblina) mas um ``short_title`` vazio, e Tab ainda os tratava como selecionáveis.
- **Correção**: ``perception.py`` esquece a memória quando ``initial_model.place is None``; unidades que saem da percepção não são memorizadas quando ``place is None`` ou quando são as próprias unidades mortas do jogador; ``game_unit_control.py`` ``is_visible`` exige um ``short_title`` não vazio.
- **Testes**: ``test_suicide_fog_ghost.py`` (caminhos de memória de neblina de cadáver e áudio ambiental preservados).

**Correção: HP de parede oscilando para cima e para baixo durante o ataque**

- **Sintoma**: Atacar ``wall`` e outras construções ``is_repairable`` podia fazer os sons de HP ou de mudança de vida subir e descer intermitentemente.
- **Causa**: Paredes herdam ``is_repairable=True`` das construções, então a lógica de ataque / reparo / limiar de captura podia interagir; a sincronização de HP na neblina (``_sync_memory_hp_from_live``) sem carregar o ``previous_hp`` entre trocas de visão de percepção/memória causava feedback falso de mudança de vida.
- **Correção**: ``world_order.py`` / ``worldcreature.py`` / ``worldworker.py`` — construções reparáveis inimigas usam por padrão ``go``, imperativo usa por padrão ``attack``; caminhos de reparo protegidos com ``not is_an_enemy(target)``; ``game_navigation.py`` preserva o rastreamento de HP em atualizações de neblina (``_take_hp_tracking`` / ``_apply_hp_tracking``).
- **Testes**: ``test_imperative_attack.py`` (ataque imperativo em paredes).

**Correção: ordem go normal interrompia incorretamente o ataque imperativo**

- **Sintoma**: Com uma unidade em ataque forçado (ex. prefeitura), um ``go`` normal interrompia o ataque, mas a seleção de grupo (ex. F) ainda anunciava «atacar a prefeitura, ir para \<casa\>» — comportamento e voz inconsistentes.
- **Causa**: ``take_order`` com ``forget_previous=True`` chamava ``cancel_all_orders()``, removendo o ataque imperativo e enfileirando ``go``, enquanto ``AttackAction`` podia permanecer na unidade.
- **Correção**: Com ordem imperativa ativa, comandos normais (exceto ``stop``) são enfileirados automaticamente (``forget_previous=False``) sem substituir a cabeça imperativa; a unidade conclui o ataque forçado antes do comando na fila. Após um imperativo só é permitido **um** comando enfileirado; um novo comando normal **substitui** o já enfileirado (como em 1.3.8.1).
- **Código**: ``worldunit/world_order.py`` ``take_order``.
- **Testes**: ``test_imperative_attack.py`` (``test_normal_go_queues_behind_imperative_attack``, ``test_only_one_queued_order_behind_imperative_attack``, etc.).

**Melhoria: descrições de voz do comportamento das unidades**

- Após selecionar um alvo com Tab, Ctrl+Backspace ou go + Ctrl+Enter confirma "atacar \<alvo\>" em vez de "ir" para unidades/construções inimigas.
- Seleção de grupo por atalho (ex. F para soldados de infantaria): "Você controla N soldados de infantaria atacando a prefeitura"; se movendo enquanto combate, acrescenta "ir para c6".
- **Código**: ``clientgameentity/base.py`` ``_attack_action_title_msg``; ``properties.py`` ``orders_txt``; ``game_orders.py`` ``_say_validate_confirmation`` / ``_say_default_confirmation``; ``game_unit_control.py`` ``say_group``.
- **Testes**: ``test_attack_orders_txt.py``, ``test_imperative_attack.py``.

**Melhoria: gritos de batalha em camadas**

- Três camadas: ``shout_bg`` (fundo do campo de batalha), ``shout_unit`` (voz da unidade), ``shout_event`` (destaques de primeiro choque / carga / crítico); tempos de recarga globais e por casa; ``formation_sound_queue`` espaça as rajadas para que os gritos não se acumulem com os sons de acerto no mesmo quadro.
- **Código**: ``battle_shout_audio.py``, ``combat.py``, ``formation_sound_queue.py``.
- **Documentação**: ``mod/battle-shouts.rst``.
- **Testes**: ``test_battle_shout_audio.py``.

**Melhoria: refatoração do motor de áudio P0–P2**

- **Correção**: rascunhos anteriores descreviam P0–P2 como camadas de *prioridade* ambiental/combate/alerta; na verdade são **três fases de refatoração** do motor de áudio, distintas das urlas em camadas acima e de ``psounds.play(..., priority=…)``. Ver ``mod/audio-management.rst``.
- **P0 estrutura**: ``lib/music_resolver.py``; ``sound_cache.clear_decoded()`` ao trocar mod/mapa; correção de estado mutável em ``SoundSource`` / ``SoundManager``.
- **P1 UX**: ``audio/sfx_volume`` separado de ``main_volume``; espera de voz por event pump; fallback de música de menu unificado.
- **P2 polish**: LFO de ambiente; ``lib/battle_music.py``; limpeza do ``music_resolver``; SFX em ``ui/`` com ``.ogg`` / ``.wav`` / ``.mp3`` (``.ogg`` preferido) e pré-carregamento (``preload_sounds`` / ``tick_preload``).
- **Atalhos**: Home/End para SFX; Alt+Home/Alt+End para música.
- **Testes**: ``test_music_resolver.py``, ``test_audio_settings.py``, ``test_voice_pump.py``, ``test_ambient_stereo_volume.py``, ``test_battle_music.py``, ``test_sfx_formats.py``.

1.4.5.0
-------

Terreno configurável, contêineres de transporte, ``attack_inside_chance`` e mapas aleatórios:

**Terreno de casa configurável**

- O terreno é ``class terrain`` em ``rules.txt`` mais as definições correspondentes em ``style.txt``; sem terreno padrão do motor em todas as células.
- O mapa ``terrain <name>`` aplica passabilidade, água, velocidade e terreno elevado a partir das regras; ``class building_land`` estende prados e locais de construção.
- Editor de mapas e sintaxe de subcélula ``square/x,y``: ``mod/building-land-terrain.rst``.

**Contêineres de transporte**

- ``passenger_attack_types``: tipos de unidade que podem atacar alvos externos enquanto estão dentro do contêiner.
- ``load_bonus``: para cada unidade carregada, adiciona atributos ao contêiner.
- ``passenger_bonus``: atributos adicionados ao passageiro enquanto está dentro; removidos ao descarregar. Mesma sintaxe de ``load_bonus``; pode ser combinado com ``load_bonus``.

**``attack_inside_chance``**

- Propriedade de contêiner aberto: ataques externos atingem passageiros dentro nesta porcentagem (ex. parede ``attack_inside_chance 40``).

**Gerador de mapas aleatórios**

- Os modelos embutidos listam todos os terrenos ``rmg_terrain 1`` das regras; o posicionamento usa propriedades das regras.
- Arquivos ``random_map_template`` personalizados em ``cfg/randommap/`` ou ``mods/.../randommap/``.
- Códigos de compartilhamento: ``RMG1`` (abreviações embutidas) / ``RMG2`` (nomes personalizados completos).

Ver ``mod/building-land-terrain.rst``, ``mod/randommap.rst``, ``mod/modding.rst`` (Transport containers); testes ``test_transport_bonus.py``, ``test_attack_inside_chance.py``, ``test_randommap.py``.

**Construção de pontes sobre a água**

- Trabalhadores podem colocar trechos de ``wooden_bridge`` casa a casa sobre rios, lagos e oceanos (``is_buildable_on_water_only`` + ``bridge_terrain bridge_deck``).
- Fase de andaime: construção caminhável, sem passagem até a conclusão; trechos concluídos se ligam à margem / a outros decks; neutros para todos os jogadores.
- TTS do local corresponde às demais entradas ``buildingsite``; passos usam ``bridge_deck`` / ``big_bridge`` ``ground wood``.
- Documentação: ``mod/water-bridge-building.rst``; testes: ``test_bridge_terrain.py``.

**Modificadores de combate de unidades em terreno**

- ``mdg_on_terrain`` / ``rdg_on_terrain``, ``mdg_cd_on_terrain`` / ``rdg_cd_on_terrain``, ``charge_mdg_terrain`` / ``charge_rdg_terrain``, ``charge_mdg_cd_on_terrain`` / ``charge_rdg_cd_on_terrain``: bônus de ataque, tempo de recarga e carga por terreno para a **casa atual do atacante** (mesma sintaxe de lista ``terrain value …`` de ``speed_on_terrain``).
- Modificadores de dano negativos enfraquecem ataques; ``*_cd_on_terrain`` positivos alongam o tempo de recarga.
- Documentação: ``mod/building-land-terrain.rst``; testes: ``test_combat_terrain_modifiers.py``.

**Passos e sons de queda em terreno**

- ``move_on_<key>`` / ``falling_on_<key>`` agora aceitam **nomes de tipo de terreno** (ex. ``ocean``) e categorias ``ground`` de ``style.txt`` (ex. ``water``, ``grass``); o nome do tipo é tentado primeiro.
- Correção: em terrenos sem ``ground`` (ex. ``ocean``), ``falling_on_ocean`` nunca correspondia antes e apenas o ``falling`` genérico era reproduzido.
- Documentação: ``mod/modding.rst`` (Combat sound system); testes: ``test_falling_terrain_sound.py``.

**Gritos de batalha (reprodução em camadas)**

- Três camadas no combate: fundo do campo de batalha, voz da unidade, destaques de evento; tempos de recarga globais/por casa.
- ``ui/style.txt``: ``shouts`` em ``def walking_unit``; dispara quando qualquer lado tem ≥5 unidades combatendo na casa.
- Código: ``battle_shout_audio.py``, ``combat.py``, ``formation_sound_queue.py``; testes: ``test_battle_shout_audio.py``.
- Documentação: ``mod/battle-shouts.rst``.

1.4.4.9
-------

Corrigido um bug em que a distância mínima efetiva de carga não funcionava.

Documentação atualizada.

1.4.4.8
-------

Terreno de subcélula para autores de mapas e editor de mapas:

Terreno de subcélula dentro de uma casa

- Comandos de terreno podem mirar em uma área dentro de uma casa com a sintaxe ``square/x,y``, por exemplo ``high_grounds a1/1,1 a1/1,2``.
- ``subcell_precision N`` controla a subdivisão. O padrão é ``3`` e aceita valores de ``2`` a ``20``.
- Comandos suportados: ``terrain``, ``high_grounds``, ``speed``, ``cover``, ``water``, ``ground`` e ``no_air``.
- Combate, movimento, velocidade de terreno, cobertura e checagens de terreno elevado podem usar a subcélula real da unidade.

Navegação em zoom e comportamento do editor

- A navegação de mapa no modo zoom anuncia o terreno da subcélula atual, incluindo terreno elevado parcial.
- No editor de mapas experimental, Enter aplica o terreno selecionado à subcélula atual enquanto o modo zoom está ativo.
- Mapas salvos gravam substituições de subcélula com a sintaxe ``square/x,y``.

1.4.4.7
-------

Fórmulas de limiar de XP de herói (``xp_threshold_growth``) e reset de XP após subida de nível (``level_up_reset_xp``):

``Fórmulas de limiar de XP de herói (``xp_threshold_growth``)``

- Definições de herói podem definir ``max_level`` + ``xp_threshold_growth``; o carregamento de ``rules.txt`` preenche automaticamente ``xp_thresholds`` para que os modders não precisem listar dezenas ou centenas de valores de XP cumulativos à mão.
- Tipos de curva: ``linear``, ``quadratic``, ``polynomial``, ``geometric`` (ver Heroes em ``modding.rst``).
- Compatível com ``xp_thresholds`` explícito (a lista explícita vence). Definições filhas podem herdar ``xp_threshold_growth`` via ``is_a`` e substituir apenas ``max_level``.
- Implementação: ``soundrts/xp_threshold_growth.py``, ``soundrts/definitions.py``; testes: ``test_xp_threshold_growth.py``.

``Reset de XP após subida de nível (``level_up_reset_xp``)``

- Opcional ``level_up_reset_xp 1`` em definições de herói: o XP atual se torna 0 após cada subida de nível em combate; o padrão ``0`` mantém o XP cumulativo.
- Quando ``1``, prefira ``xp_thresholds`` por nível, não totais cumulativos.
- Implementação: ``soundrts/worldunit/world_status_update.py``; testes: ``test_level_up_combat_stats.py``.

1.4.4.6
-------

Limpeza de nomenclatura de sons de mod, sistema de habilidades unificado, efeitos de habilidades genéricos, filtros de alvo de habilidade e exclusões -tag, escala de atributos em subida de nível, desbloqueio de habilidades por nível, transferência de herói de campanha, sons de uso de itens da mochila, sons de ready/prep personalizados, alternância de atalho de mochila/equipamento, nível inicial de herói e exibição de XP de nível 0:

Renomeação de chaves de som de ataque

- Os sons de ataque em ``ui/style.txt`` agora preferem as chaves ``mdg`` / ``rdg``:
  ``launch_mdg`` / ``launch_rdg``, ``mdg_hit`` / ``rdg_hit``,
  ``mdg_hit_vs`` / ``rdg_hit_vs``, ``mdg_missed`` / ``rdg_missed``,
  e ``mdg_dodge`` / ``rdg_dodge``.
- Sons de carga usam ``launch_charge_mdg`` / ``launch_charge_rdg`` e
  ``charge_mdg_hit`` / ``charge_rdg_hit``.
- Os arquivos ``style.txt`` empacotados foram migrados; as chaves antigas ``matk`` / ``ratk`` permanecem compatíveis como fallback.

Sons de ready personalizados

- Habilidades com ``ready \<seconds\>`` podem definir ``ready \<sound\>`` no estilo da habilidade; gatilhos manuais e automáticos o reproduzem quando a preparação começa.
- A preparação de ataque normal pode reproduzir sons ``mdg_ready`` / ``rdg_ready`` do estilo da unidade.

Sistema de habilidades unificado

- Uma ``class skill`` pode ser tanto usada manualmente quanto disparada automaticamente; não requer listas gêmeas separadas.
- Campos de habilidade: ``auto_trigger 1``, ``manual_use 1`` (padrão 1), ``trigger_timing``.
- ``trigger_timing``: ``on_hit`` | ``on_attack`` | ``on_attack_replace`` | ``on_damaged``.
- Habilidades aprendidas vivem em ``can_use_skill``; o menu de comandos mostra apenas habilidades ``manual_use 1``.
- Listas legadas ainda funcionam: ``active_trigger_skills``, ``attack_trigger_skills``,
  ``attack_replace_skills``,   ``passive_trigger_skills`` permanecem compatíveis junto aos novos campos.

Efeitos de habilidades genéricos

- Dano fixo ``harm_target N`` / ``harm_area N R``; dano de combate ``harm_target mdg`` / ``harm_area mdg R`` (pipeline completo).
- Combos ``burst mdg N (interval X)`` ou `` (delays …)``; knockback ``push``; ``buffs`` / ``debuffs``; ``deploy``; ``summon``.
- Legados ``teleportation`` / ``recall`` / ``conversion`` / ``raise_dead`` / ``resurrection`` ainda funcionam.
- Taxas de gatilho, condições de HP, listas de buff/debuff no início do ataque permanecem compatíveis; ver ``mod/skills-and-effects.htm``.

``Filtros de tipo de alvo e exclusões (``-tag``)``

- ``class skill`` suporta ``harm_target_type`` em ``burst`` / ``harm_target`` / ``harm_area`` / ``push``; padrão apenas inimigos quando não definido.
- O prefixo ``-`` exclui uma tag (ex. ``-building``). Aplica-se a ``harm_target_type``, ``heal_target_type``, ``mdg_targets`` / ``rdg_targets``, ``target_type`` de buff/debuff.
- Exclusões de diplomacia: ``-enemy``, ``-allied``, ``-neutral``.
- Exemplos: ``harm_target_type enemy unit -building``; ``heal_target_type unit -undead``; ``mdg_targets -building``.

**Bônus de atributos em subida de nível (``*_per_level``)**

- Unidades podem definir ``\<stat\>\_per_level`` em ``rules.txt`` para a maioria dos atributos de combate, vida, mana, heal/harm e regen; cada subida de nível adiciona um passo.
- Exemplos: ``hp_max_per_level``, ``mdg_per_level``, ``charge_mdg_per_level``, ``mdg_crit_rate_per_level``, ``mana_max_per_level``, ``heal_cd_per_level``, etc.
- A restauração de herói de campanha reaplica bônus cumulativos até o nível salvo.

Nível inicial de herói e exibição de status

- ``level`` / ``xp`` em definições de herói em ``rules.txt`` (requer ``xp_thresholds``); ``level \> 1`` aplica ``*_per_level`` cumulativos no spawn.
- ``level 0``: começa abaixo do nível 1; o status de Tab mostra nível 0 e XP em direção a ``xp_thresholds[0]``.
- Heróis com ``xp_thresholds`` sempre anunciam o nível no status de Tab (incluindo 0 e 1).

``Cura completa ao subir de nível (``level_up_heal_full``)``

- Opcional ``level_up_heal_full 1`` em definições de herói: restaura HP e mana completos a cada subida de nível; o padrão ``0`` mantém apenas o ganho incremental de HP/mana.

Desbloqueio de habilidades por nível e livros de habilidades

- Unidade ``level_skills \<level\> \<skill\> …``: adiciona automaticamente a ``can_use_skill`` quando esse nível é atingido (com notificação por voz).
- Unidade ``learn_level_skills``: portão extra de aprendizado por livro (o mais restritivo com ``learn_level`` do item).
- Livros de habilidades: aprendizado permanente via ``use_item`` da mochila; a coleta não concede quando há portão.
- Não duplicar a mesma habilidade em ``level_skills`` e em um livro.

Transferência de herói de campanha

- Definições de herói: ``campaign_carryover 1`` (opcionais ``campaign_carryover_stats``, ``campaign_carryover_inventory``, ``campaign_carryover_id``).
- Na vitória, nível/XP e mochila são salvos em ``user/campaigns.ini``; o próximo capítulo restaura; cooperativo não persiste.
- Opcional ``hero_min_level 13:2 …`` em ``campaign.txt`` para pisos de nível por capítulo.

Sons de uso de itens da mochila (style.txt)

- Mesma busca de três níveis que coleta/drop: item ``use`` / ``on_use`` → unidade ``use_\<item type\>`` → global ``item_used`` (``def thing``).
- Sons tocam apenas após sucesso confirmado pelo servidor; sem voz otimista de "usado" em Enter.
- Livros de habilidades: som de uso + título da habilidade + ``skill_learned``; outros consumíveis: título do item + "usado".
- Consumíveis são removidos do inventário em caso de sucesso; ``unequip`` de livro de habilidades não retira mais habilidades aprendidas permanentemente.

Atalhos de mochila / equipamento

- Shift+V alterna entre mochila e equipamento (clássico e em camadas); Ctrl+V removido; F3 em camadas ainda funciona.

Documentação: ``mod/modding.rst``, ``mod/modding.rst``, ``mod/skills-and-effects.htm``, ``mod/campaign-hero-carryover.htm``
Testes: ``test_level_skills.py``, ``test_level_up_combat_stats.py``, ``test_campaign_hero.py``, ``test_wuxia_skills.py``, ``test_worldskill_deploy.py``, ``test_target_type_exclusions.py``, ``test_hit_vs_buff_sounds.py``, ``test_damage_seq_burst.py``,
``test_changelog_138x.py``, ``test_skill_trigger_sounds.py``, ``test_inventory_backpack.py``


1.4.4.5
-------

Jogabilidade de mapa aleatório estilo HoMM/Civ5, ordem de captura padrão, operações anfíbias da IA, correção de pontuação Ctrl+Shift+F4, editor de mapeamento de atalhos:

Mapa aleatório: inspiração HoMM / Civ5

- menu de modo de vitória: conquest / economic / exploration / survival (TTS 5425–5430)
- POIs do mapa: ruínas antigas, casernas capturáveis, creeps centrais, tesouro opcional
- códigos de compartilhamento: 11º campo de vitória; ``res/rules.txt``: ``ancient_ruin``, ``captured_barracks``
- documentação: ``player/英雄无敌与文明5玩法说明.htm``; ``randommap.rst``
- testes: ``test_randommap.py``

Ordem de captura padrão (can_capture)

- ``capture_hp_threshold 100``: ``can_capture 1`` → ocupação padrão; ``can_capture 0`` → apenas ataque/movimento
- limiares abaixo de 100 ainda exigem combate até o limiar de captura
- documentação: ``mod/modding.rst``; jogadores ``player/unit-default-behavior.htm`` §4
- testes: ``test_capture_default_order.py``

Operações de IA através da água

- reunião anfíbia, assaltos com transporte, manutenção naval em mapas de água
- testes: ``test_worldplayercomputer_water.py``, ``test_ai_naval_m3.py``

Treinar: escalar o lote à população restante

- espaço de população insuficiente ao treinar em lote → treina quantos couberem (ex. 5 solicitados, 3 pop → 3 treinados); zero espaço ainda falha
- ``worldorders/production.py`` (``TrainOrder._max_train_count_for_population``)
- testes: ``test_train_population.py``

Correção: troca de vista Ctrl+Shift+F4 vs pontuação

- fixa o humano de pontuação; sem recompensas de vitória de IA/passivo após a troca; linha de base dos inimigos de pontuação derrotados na primeira troca
- testes: ``test_change_player_scoring.py``

Editor de mapeamento de atalhos

- Opções → Key mapping (irmão do Hotkey scheme); ``hotkey_remapping_menu.py``, ``hotkey_editor.py``, ``hotkey_catalogs.py``
- 8 camadas em camadas + ~179 ligações clássicas; por mod ``user/hotkey_overrides/{mod_key}.json``; eficaz no próximo início de partida
- busca, variantes avançadas, teclas de alias (``binding_id@default_key``), importar/exportar via área de transferência
- catálogo TTS 5500–5684; variantes avançadas clássicas completas; correções de rótulos de grupos de controle
- rótulos: Alt+Space → modo primeira pessoa; Ctrl+F2 → alternar exibição
- documentação: ``mod/hotkey-mapping-editor.htm``, ``player/layered-hotkeys.htm``
- testes: ``test_hotkey_editor*.py``, ``test_hotkey_catalog_tts.py``, ``test_hotkey_editor_mod_isolation.py``

1.4.4.4
-------

Cartas de carregamento atrasadas, pontuação e notas, conquistas por facção, progresso meta, CrazyMod, correções de UX:

Cartas pré-missão atrasadas

- ``cards.txt``: ``delay \<seconds\>``, ``delay_minutes \<n\>`` — agenda efeitos após o tempo do jogo (``world.schedule_after``, respeita ``timer_coefficient``)
- ``tech \<upgrade_id\>`` nas cartas; combinável com ``spawn`` / ``resource`` sob um atraso compartilhado
- voz ao aplicar: efeitos após N minutos/segundos; ao disparar: efeito de carta de carregamento ativado (TTS 5387–5393)
- vanilla: ``card_reinforcements_delayed`` (3 footman após 10 min), ``card_delayed_melee_weapon`` (``melee_weapon`` após 8 min)
- conquistas: ``reinforcement_contract`` → reforços atrasados; ``defeat_expert`` → carta de arma corpo a corpo atrasada
- documentação: ``mod/delayed-card-loadout.htm`` (jogadores: ``player/loadout-cards.htm``)
- testes: ``test_cards.py``, ``test_card_loadout.py`` (``-k delay`` / ``-k delayed``)

Pontuação pós-partida e notas por letra

- documentação: ``mod/score-grading-system.htm`` (jogadores: ``player/score-and-grades.htm``)
- as sete dimensões base limitam-se a 800; o bônus de derrota de IA é extra e excluído do denominador percentual
- nota de derrota limitada a D (``grade_total`` máx 479)
- vitória + utilização < 50%: dimensão de eficiência frugal (TTS 5251)
- mineração em mapas sem capacidade de depósito: proporcional à coleta de referência (1000 = 100 pts); mapas de campanha sem depósito inalterados
- sobrevivência 0 se nenhuma unidade produzida; perda/demolição de construção 5 pts por construção (era 10)
- removidos helpers de pontuação legados não usados de ``worldplayerbase/resources.py``
- testes: ``test_score_breakdown.py``

Dados de conquistas e patentes

- Tenente (``rank_lieutenant``): 200 medalhas, 1 slot de carregamento
- ``defeat_beginner`` medalha de repetição 8; ``perfect_survival`` exige sobrevivência ≥90 e defesa de construções ≥90

Correções

- trabalhador ``can_gather all``: a UI de atributos não duplica mais "all" quando as listas de depósito e de construção são ambas ``all``
- testes: ``conftest`` restaura ``res.mods`` após testes de troca de mod
- UX de carregamento / facção aleatória; transmissão de derrota de NPC controlada por ``broadcasts_defeat_and_quit``

Progresso por facção e meta

- ``achievements_per_faction 1``, ``\_meta.json``, ``scope meta``; campanha excluída

CrazyMod 9

- marcos por facção, tiers meta, ajustes de equilíbrio

Documentação (jogador / desenvolvedor)

- Índice: ``help-index.htm``, ``player/README.htm``, ``mod/README.htm``

Transferência de herói de campanha (guiada por regras)

- ``rules.txt``: ``campaign_carryover 1`` (opcionais ``campaign_carryover_id``, ``campaign_carryover_stats``, ``campaign_carryover_inventory``)
- ``campaign.txt``: ``hero_min_level 13:2 …`` para pisos de nível por capítulo
- salvo na vitória em ``user/campaigns.ini`` (``hero_\<id\>\_xp`` / ``\_level`` / ``\_inventory``); restaurado no próximo capítulo; cooperativo não persiste
- independente de ``campaign_flag`` / ``add_inventory_item``; ver ``modding.rst``, ``mapmaking.rst``, ``mod/campaign-hero-carryover.htm``
- implementação: ``soundrts/campaign_hero.py``; testes: ``test_campaign_hero.py``

Correções e voz

- mapas lanes: ``has_entered`` com coordenadas 1-based (ex. ``8,2``) não colide mais com chaves de grade 0-based; gatilhos de ruínas funcionam
- entradas de texto (código de compartilhamento, seed, etc.): Ctrl+V cola via API de área de transferência do pygame-ce
- TTS de HoMM/Civ5 e missões secundárias de campanha movidos de 5107–5123 para 5425–5441 para evitar conflitos de ID

1.4.4.3
-------

Conquistas e arsenal (fases 2–3: medalhas, patentes, cartas, carregamento pré-missão):

- nova entrada Conquistas no menu principal: lista de conquistas + arsenal (patente, honras, total de medalhas, cargas de cartas)
- após escaramuça / mapa aleatório vs computador, os desbloqueios de ``achievements.txt`` são avaliados; voz para desbloqueios, medalhas, cartas, promoção de patente e slots extras de carregamento
- o progresso é salvo por mod: ``user/achievements/\<mod\>.json``
- carregamento de cartas pré-missão: Single player → Start on map → Start, depois escolha até N cartas por patente (Tenente = 1 slot, Capitão = 2, … em ``titles.txt``); apenas TrainingGame (mapa personalizado ou aleatório vs IA — não campanha ou multijogador)
- efeitos aplicam-se no início da partida: recursos bônus e/ou unidades perto do seu início; uma carga gasta por carta usada
- spawns de cartas não usam população; spawns de facção aleatória usam equivalentes de facção
- correção: cartas de carregamento não eram aplicadas porque o jogador local era detectado apenas após ``GameInterface`` existir; agora aplicadas após o carregamento do mapa, antes de a interface abrir
- arsenal: navegar por uma carta anuncia seu efeito (bônus inicial, spawns, patente exigida se bloqueada)
- conclusão repetida: satisfazer novamente uma conquista já desbloqueada concede apenas medalhas ``repeat_medal \<n\>`` (sem carta, honra ou voz de desbloqueio); medalhas ainda fazem a patente avançar
- opt-out de mod: ``achievements_enabled 0`` em ``rules.txt`` oculta a entrada de menu e pula carregamento / processamento pós-partida
- ``Os bônus ``starting_units`` da IA em ``ai.txt`` não consomem população`` (inícios de mapa ainda consomem); ``starting_population`` é inalterado
- dados: ``res/achievements.txt``, ``res/cards.txt``, ``res/titles.txt``; IDs TTS 5244–5367, etc.
- documentação: ``achievement-system.htm`` (``achievement-system.htm``)
- testes: ``test_achievements.py``, ``test_cards.py``, ``test_titles.py``, ``test_card_loadout.py``

1.4.4.2
-------

Miragem de counter da IA (``counter_skill`` em ``ai.txt``):

- unidades do computador usam ``mdg_vs`` / ``rdg_vs`` (e herança ``is_a``) ao escolher alvos e enviar ataques
- novo comando de script ``counter_skill \<0-100\>``: ``0`` = ignora counters (apenas ``menace``), ``100`` = sempre escolhe o melhor counter; valores intermediários mesclam ambos
- níveis vanilla em ``res/ai.txt``: beginner ``25``, intermediate ``50``, advanced ``75``, expert ``90``, nightmare ``100``; omitido em um script de mod, padrão ``100``
- novos ``starting_resources`` / ``starting_units`` em ``ai.txt``: recursos e unidades bônus adicionados sobre o início do mapa para computadores convidados (mesma sintaxe dos comandos de mapa; aplicados uma vez no início da partida, não no loop do script)
- novo ``starting_population`` em ``ai.txt`` e mapas: teto de população bônus (inteiro simples, não ×1000) adicionado sobre casas/unidades; ainda limitado por ``global_population_limit``
- inícios bônus vanilla: intermediate +50/+50 recursos; advanced +100/+100 e 2 footman 2 archer; expert +200/+200 e exército 5/4/2; nightmare +400/+400 e exército 8/6/4
- documentação: ``doc_src/src/en/aimaking.rst``, ``doc_src/src/zh/aimaking.rst``
- testes: ``test_ai_counter_targeting.py``, ``test_ai_loader_and_menu.py``, ``test_ai_start_settings.py``

1.4.3.9
-------

Atalhos de interface em camadas (base global + camada por modo):

- ``bindings.txt`` único dividido em ``global_bindings.txt`` e sete arquivos de modo (unit/building/command/skill/help/map/diplomacy); ordem de carregamento: global → modo atual → ``cfg/bindings.txt`` → acréscimo de mod
- alternância por tecla F: F1 unit↔building, F2 command↔skill, F3 inventory↔equipment, F4 help & query, F12 diplomacy, ESC entra/sai da navegação de mapa; nome do modo anunciado ao alternar
- camada global mantém recursos (z/x/SHIFT z/c), movimento, saltos de casa, confirmação de comando, F9/F11, etc.; antigos F1/F4 help e F12 diplomacy direto agora entram em modos dedicados de sobreposição
- modo unit: trabalhadores ``s``/``w`` (era ``d``/``e``); soldados 1–7 em ``d/e``…``;``/``p``; modo building slots ``building1``–``building16`` (``d/f/g/h/j/k/l/;`` + ``e/r/t/y/u/i/o/p``)
- modo command atalhos de índice de 30 slots; modo map ``f/g/m/p`` percorre depósitos/prados/passagens na casa atual (sem saltos de casa); ESC para o mapa anuncia o resumo da casa e restaura silenciosamente o último alvo do mapa
- mod ``style.txt``: ``keyboard worker``, ``keyboard soldier1``–``7``, ``keyboard building1``–``16``; o corpo de ``bindings.txt`` agora é um stub de compatibilidade
- subtelas de inventário/equipamento/atributos chamam ``restore_active_bindings`` ao sair; atalhos do editor inalterados
- atalhos clássicos de arquivo único: `````[general] layered_hotkeys = 0``` em ``user/SoundRTS.ini`` (padrão ``1`` = em camadas); ou menu principal Opções → Hotkey scheme — Layered hotkeys / Classic hotkeys (efetivo na próxima partida); clássico carrega ``legacy_bindings.txt``, sem camadas de modo F, ESC não entra na navegação de mapa
- mods podem personalizar cada esquema: em camadas via ``ui/*_bindings.txt`` ou acréscimo em ``ui/bindings.txt``; clássico via ``ui/legacy_bindings.txt`` ou acréscimo em ``ui/bindings.txt``
- documentação: ``../player/layered-hotkeys.htm``, ``../player/layered-hotkeys.htm``
- testes: ``test_layered_bindings.py``, ``test_map_browse_target_persist.py``

Campanhas estilo Age of Empires DE (single-player + cooperativo):

- single-player: navegador de missões (``synopsis``, cinco níveis de dificuldade persistidos, capítulos concluídos/bloqueados, repetir); HP/dano do inimigo escalam por nível (Standard + solo = 100%)
- cooperativo: missão de história multijogador (slots de jogador + aliados de IA, introdução/cutscenes/objetivos compartilhados, sem trégua); dificuldade e contagem de humanos escalam inimigos; TTS de campanha carregado automaticamente para nomes de locais localizados
- ver ``../player/campaign-menu.htm`` (``../player/campaign-menu.htm``)
- testes: ``test_changelog_1429_coop_campaign_difficulty.py``, ``test_changelog_1429b_campaign_browser_difficulty.py``, ``test_changelog_1429c_coop_story_mission.py``, ``test_changelog_1429d_coop_player_slots.py``, ``test_coop_campaign_place_names.py``

1.4.3.8
-------

Campos de construção, objetivos progressivos e tumores de creep Zerg:

- ``build_field_radius`` (BFS em casas) vs ``build_field_radius_m`` (metros a partir de `` (x,y)``); provedores de metro pintam marcas quando ``build_field_persists`` / ``build_field_spreads`` — corrige checagens de construção de creep por metro só no Hatchery
- Gatilho ``register_objective`` registra números primários para vitória sem F9/voz; a vitória usa ``\_required_objective_numbers`` vs ``\_completed_objective_numbers`` (sem vitória prematura quando objetivos são revelados um a um)
- F9 / ``add_objective``: "Primary objective N:" quando há múltiplos objetivos; dois-pontos após o número; objetivo único omite o número
- mod StarCraft: Queen Spawn creep tumor / tumor Extend creep tumor; attrs de habilidade ``summon_requires_build_field``, ``summon_requires_marked_field``
- documentação: ``campaign/progressive-objectives.htm``, ``../player/starcraft-zerg-creep.htm``; ``modding.rst``, ``mapmaking.rst``
- testes: ``test_build_rules.py`` (creep tumor), ``test_campaign_alliance_transfer_triggers.py`` (register_objective), ``test_objective_announce.py``

1.4.3.7
-------

Sistema de caça e rótulos de voz de vida selvagem:

- caça estilo Age of Empires: animais ``is_huntable`` deixam depósitos de ``food_carcass``; trabalhadores os coletam; veados/ovelhas fogem; ovelhas podem ser conduzidas (``can_herd`` / ``herdable``)
- vida selvagem anunciada como "animal" (ex. "veado , animal"), não "neutro , NPC"; resumos de casa usam um balde de animais separado
- slots de vida selvagem apenas ``computer_only`` não entram na aliança ``"ai"`` (não com jogadores, creep hostil ou outros rebanhos; slots mistos inalterados)
- Ctrl+Shift+F4 para um jogador só de vida selvagem diz "you are animal"; jogadores mistos de NPC + vida selvagem ainda dizem "you are neutral NPC"
- mapas aleatórios geram vida selvagem e pomares perto dos inícios; ``hunting_techniques`` melhora a coleta de carcaças
- documentação: ``../player/hunting.htm``; seção de caça em ``modding.rst``
- testes: ``soundrts/tests/test_hunting.py``, ``test_hunting_herd.py``, ``test_wildlife_identification.py``, ``test_wildlife_alliance.py``

1.4.3.6
-------

Ataques em rajada / sequência (``damage_seq``):

- intervalo de rajada fixo: as regras ``(interval …)`` agora são respeitadas (era hardcoded em 0,4 s)
- omitir ``(damage …)`` para dividir automaticamente o ``mdg`` / ``rdg`` base de forma uniforme (suporta dano fracionário)
- cada disparo numa rajada dispara ``launch_mdg`` / ``launch_rdg``; liste múltiplos IDs de som em ``style.txt``
- regras base: novo ``repeating_crossbowman`` (upgrade a partir de archer; estilo Chu Ko Nu de Age of Empires)
- testes: ``soundrts/tests/test_damage_seq_burst.py``
- documentação: ``../player/burst-attacks.htm``; seção Combat system em ``modding.rst``

1.4.3.5
-------

IA de combate vs unidades neutrais:

- unidades do jogador em modo ``offensive``, ``defensive`` ou ``chase`` não atacam
  automaticamente unidades neutrais (``computer_only ... neutral``)
- modo defensivo não foge quando apenas neutrais estão presentes
- ataque forçado (``imperative`` go/attack, ex. Ctrl+clique na unidade) ainda funciona
- creeps neutrais mantêm guarda + contra-ataque do seu lado; ver ``../player/unit-default-behavior.htm``

1.4.3.4
-------

Gerador procedural de mapas aleatórios (RMG):

- Entrada: menu principal Start a game → Random map; ou Random map na lista de mapas de criação de partida online
- Opções: modelo (standard/fast/macro/lanes), tamanho, contagem de jogadores, times 2v2, monstros, recursos, terreno, água, tesouro, seed, trégua
- Após a geração, seed e código de compartilhamento são anunciados; F5/F6 os repetem do histórico de voz (ainda disponíveis no menu de convidar IA)
- Importar código de compartilhamento pula os menus passo a passo; formato ``RMG1:…`` — ver `Guia de mapa aleatório <randommap.htm>`_
- Entradas de texto de menu (código de compartilhamento, seed, login, etc.) suportam Ctrl+A/C/V/X selecionar tudo, copiar, colar, recortar
- Código: ``soundrts/randommap.py``, ``soundrts/randommap_menu.py``; testes ``soundrts/tests/test_randommap.py``

1.4.3.3
-------

Condições indexadas (``killed_target`` / ``npc_has_item`` / ``unit_lost`` / ``building_lost`` / ``key_unit_killed``):

- Índice global de spawn (qualquer casa): ``(killed_target \<index\> \<type\> [enemy|ally])``, `` (npc_has_item \<index\> \<type\> \<item\>)``, `` (unit_lost \<index\> \<type\>)``, `` (building_lost \<index\> \<type\>)``, `` (key_unit_killed \<index\> \<type\>)``
- Índice por casa: ``(killed_target \<square\> \<index\> \<type\>)``, `` (npc_has_item \<square\> \<index\> \<type\> \<item\>)``, etc.
- Mesmas regras de índice de ``killed_target`` / ``npc_has_item``; apenas a N-ésima unidade/construção gerada naquela casa
- Exemplo: ``(building_lost 1 townhall) (defeat)`` falha apenas se a 1ª prefeitura gerada for destruída (qualquer casa); `` (building_lost a1 1 townhall)`` é específica por casa; `` (unit_lost 3 footman) (defeat)`` falha apenas se o footman nº 3 morrer
- Demo: The Legend of Raynor capítulo 1; ver ``campaign/unit-index.htm``
- Testes: ``soundrts/tests/test_map_select_loss_triggers.py``

1.4.3.2
-------

Unidades sem numeração (rules.txt, ``no_number 1``):

- Aplica-se apenas a tipos de unidade com ``no_number 1``; unidades padrão (ex. camponeses) sempre mantêm números de série ("peasant 1 at a1")
- Com ``no_number 1`` e apenas uma unidade viva daquele tipo: sem número de série ("Guan Yu at a1", "knight leader at a1")
- Com ``no_number 1`` e dois ou mais daquele tipo: números de série ("Guan Yu 1", "Guan Yu 2")
- Resumos de grupo, casa e batalha seguem a mesma regra (ex. "you control Guan Yu and 2 escort knights")
- Ver ``modding.rst``; exemplos de campanha ``raynor``, ``npc_knight_leader`` em ``The Legend of Raynor/rules.txt``

1.4.3.1
-------

Inventário e equipamento:

- Shift+V: mochila (todos os itens no inventário); Ctrl+V: equipamento (armas e armaduras)
- mutuamente exclusivo com a tela de propriedades Alt+V; exige exatamente uma unidade aliada selecionada
- teclas na tela: setas navegam, Enter equipar/usar, Shift+Enter desequipar, Delete/Shift+Delete descartar, g lê a introdução
- modelo de item unificado: ``class item`` com ``equippable_as_weapon 1`` / ``equippable_as_armor 1``; atributos aplicam-se ao equipar
- ``weapons`` / ``armor`` iniciais que são itens equipáveis entram automaticamente no inventário; equipados silenciosamente quando não há equipamento embutido daquele tipo e ``spawn_weapons_equipped`` / ``spawn_armor_equipped`` é 1 (padrão; requer ``inventory_capacity`` > 0)
- legado ``class weapon`` / ``class armor`` permanece embutido (somente leitura na tela de equipamento)
- equipamento embutido + item misto: embutido equipado no spawn; com ``spawn_weapons_equipped 1``, itens de arma ficam na mochila e não podem ser equipados; embutido troca apenas com embutido, item apenas com item, sem troca cruzada (o mesmo vale para armadura)

Comportamento padrão de unidade (rules.txt):

- ``ai_mode``: modo de IA inicial — ``offensive``, ``defensive``, ``guard`` ou ``chase`` (não ``patrol``)
- ``auto_gather`` / ``auto_repair``: coleta e reparo automáticos do trabalhador no início da partida (padrão 1)
- ``auto_explore``: unidades móveis começam com auto-exploração ativada (padrão 0)
- ``can_auto_explore 1``: o menu da unidade oferece comandos para ativar/desativar a auto-exploração

Dar itens a NPCs:

- ordem ``give``: botão direito em uma unidade não hostil, menu de comandos ou atalho ``g``
- o alvo precisa de ``receive_items 1``; opcional lista de permissão ``accepted_items`` e filtro de relação ``accept_from``
- condição de gatilho ``npc_has_item``; demo multijogador ``res/multi/give_demo.txt``; campanha cap. 14–16 (``The Legend of Raynor/14.txt``\ –``16.txt``) para entrega a aliado/neutro/inimigo
- sintaxe de índice de unidade em ``npc_has_item`` / ``killed_target`` (``\<square\> \<index\> \<type\>``); demo The Legend of Raynor capítulo 28; ver ``campaign/unit-index.htm``

Vitória de encontrar item:

- condição de gatilho ``has_item`` checa o inventário do jogador por um tipo de item dado (contagem opcional)
- o item deve permanecer no inventário (``consume_on_pickup`` não deve ser 1)
- exemplo: The Legend of Raynor capítulo 17 (``lost_amulet``)

Levar-à-casa e entrega narrativa:

- condição de gatilho ``has_brought_item``: uma unidade do jogador chega a uma casa carregando um item (sem drop)
- ação de gatilho ``remove_item``: remove e destrói itens dos inventários do jogador; use com ``cut_scene`` para entrega narrativa
- ação de gatilho ``do``: executa várias subações em ordem (``if`` não pode substituir isso)
- exemplo: The Legend of Raynor capítulo 18 (``mana_potion`` no santuário c3)

Itens no chão e condições compostas:

- ação de gatilho ``remove_ground_item``: exclui itens no chão numa casa (ex. remover tesouro após abrir)
- condição de gatilho ``and``: verdadeira apenas quando todas as subcondições são verdadeiras
- sintaxe ``find``: casa antes do tipo, inclusive dentro de ``not``; ordem errada torna as condições quase sempre verdadeiras
- exemplo: The Legend of Raynor capítulo 20 (descartar tesouro, depois coletar todas as moedas de ouro)

Diplomacia de campanha e gatilhos de transferência de unidade:

- ação de gatilho ``alliance_request``: um jogador pede aliança; em campanhas o humano aceita com Ctrl+F4 (sem seleção de alvo em F12)
- condições de gatilho ``alliance_with`` / ``alliance_request_pending``
- ação de gatilho ``transfer_units`` (aliases ``convert_units``, ``change_owner``): muda a posse de unidades entre jogadores
- ação de gatilho ``allied_assist``: unidades aliadas lutam por conta própria (guarda→perseguição); seletor de unidade opcional para troca parcial
- ação de gatilho ``allied_control``: concede comando direto sobre o exército de um aliado (aliado inteiro ou unidades selecionadas); unidades não correspondentes mudam para perseguição
- ação de gatilho ``add_inventory_item``: coloca itens no inventário da unidade (carregamento entre capítulos, recompensas de missão)
- ações de gatilho ``set_ai_mode`` / ``set_yield_on_defeat``: modo de IA em tempo de execução e alternâncias de rendição-duelo
- condições ``units_yielded`` / ``units_yielded_by``, ``has_entered``; ações ``stop_all_units`` / ``release_yielded_units``: contagens de rendição (filtrar por atacante), entrada em casa, cessar-fogo, restaurar combate
- The Legend of Raynor capítulos 24–27 (arco da aliança do norte); ver ``../player/campaign-northern-arc.htm``

``Sintaxe de exclusão ``phase_targets``:

- um ``-`` inicial exclui uma correspondência (ex. ``phase_targets -building`` = todas as unidades exceto construções)
- inclusões e exclusões podem ser misturadas (ex. ``phase_targets soldier -footman``)

``Herança de exclusão ``is_a`` com prefixo ``-``:

- ex. ``is_a footman(-hp_max)`` equivale a ``is_a footman(apart hp_max)``
- múltiplas exclusões: ``is_a footman(-hp_max -mdg)``

Bugs corrigidos:

- corrigida a perda de seleção de unidade após um upgrade ``can_upgrade_to`` ou morph ``can_change_to``: por exemplo, um archer selecionado com g permanece selecionado após o upgrade para dark archer, sem precisar reselecionar


1.4.3.0
-------

Bugs corrigidos:

- corrigido um bug sério de vitória em campanha: quando um mapa de campanha tinha dois ou mais computadores inimigos, completar os objetivos não encerrava a partida; a causa raiz era mutar a lista de jogadores durante a iteração no assentamento de vitória
- corrigidas unidades e objetos desaparecendo de uma casa por 4–5 segundos após uma unidade sair
- em campanhas, F12 (aliança dinâmica) não seleciona mais nenhum alvo; computadores de script de gatilho não são jogadores oponentes reais
- computadores de gatilho promovidos por ``(ai easy)`` e gatilhos similares são anunciados como "NPC" em vez do nome interno ``ai_timers``; sua derrota não é mais anunciada em campanhas
- Ctrl+Shift+F4 agora anuncia computadores de gatilho como "NPC"


1.4.2.9
-------

- mapas baixados de um servidor mantêm seu nome original
- mapas com o mesmo conteúdo de um mapa local não são baixados novamente
- replays multijogador são armazenados como ``replay1``, ``replay2``, ``replay3``, etc.


1.4.2.8
-------

- pequeno ganho de desempenho por otimizações Cython
- computadores neutros: adicione a palavra-chave ``neutral`` a uma linha ``computer_only``; IAs neutras não atacam a menos que sejam atacadas primeiro
- ``player_start \<N\> \<square\>`` fixa a casa de spawn do jogador N (ver o guia de criação de mapas)


1.4.2.7
-------

- saves e replays podem ser renomeados (qualquer idioma/caracteres): edite arquivos em ``user/saves`` ou ``user/replays``, ou pressione Shift+Enter num arquivo no menu de restaurar/replay
- Delete pede confirmação; Shift+Delete exclui imediatamente


1.4.2.6
-------

- até 10 slots de save por mod; cada mod tem seus próprios saves, pontos de memória e replays
- cancelar uma partida cria um ponto de memória; "continue unfinished game" aparece no menu principal
- arquivos de replay também são específicos por mod


1.4.2.5
-------

- ``can_advance`` para upgrades de fase (distinto de ``can_research``); mostrado na interface de propriedades
- a fase inicial padrão é exibida no início da partida quando uma construção tem ``can_advance``
- ``hide_locked_commands`` em ``def parameters`` oculta comandos cujos requisitos não foram atendidos


1.4.2.4
-------

- novo ``class phase`` (progressão estilo idades): ``phase_targets``, ``phase bonus``, ``units_auto_upgrade``
- aliança dinâmica: cada pedido de aliança agora tem seu próprio tempo de recarga


1.4.2.3
-------

- aliança dinâmica durante uma partida (F12 / Shift+F12 seleciona alvo; F4 pede; Ctrl+F4 aceita; Shift+F4 cancela/rejeita/sai); alianças pré-partida não podem ser alteradas em partida
- correções de bugs em campanha cooperativa


1.4.2.2
-------

- modo trégua: paz por uma duração escolhida (até 20 minutos), depois guerra
- campanha cooperativa em servidores: qualquer jogador que complete objetivos contribui para a equipe


1.4.2.1
-------

Bugs corrigidos:

- sons de passagem não atrasam mais os anúncios de nome de local e coordenadas
- unidades não ganham mais bônus de velocidade a cada revivescimento
- mudanças de upgrade em cost, time_cost e population_cost agora persistem após a pesquisa
- upgrades de heal e harm não se aplicam mais a todos os tipos de unidade
- altitude de unidade aérea restaurada ao comportamento de 1.3.8.1


1.4.2.0
-------

Bugs corrigidos:

- unidades revividas podem receber ordens novamente
- auto-ataques não disparam mais dano de carga
- upgrades de desconto não afetam mais unidades sem a tecnologia de desconto
- splash de carga no solo não atinge mais unidades aéreas
- transportes com capacidade ≥ 99 não carregam mais a si mesmos


1.4.1.9
-------

- hierarquia ``square_name`` de até 3 níveis (província / cidade / distrito); TTS anuncia nomes ao entrar a partir de outra região
- mais otimizações de desempenho


1.4.1.8
-------

- coordenadas de mapa usam ``x,y`` (ex. ``1,1``) em vez de letra+número; notação legada ainda aceita
- ``square_name`` para nomear casas; traduções em ``tts.txt``
- unidades e recursos iniciais de facção podem ser definidos em ``rules.txt`` (definições de mapa têm prioridade)


1.4.1.7
-------

- sistema de habilidades unificado (``class skill``) com ``effect_target`` e ``effect_range``
- buffs multi-atributo, buffs de aura (``buff_radius``), parâmetros expandidos de harm/heal/regen


1.4.1.6
-------

- debuffs podem ser definidos em armas
- corrigida falha no carregamento de save


1.4.1.5
-------

- palavra-chave ``intro`` em ``style.txt`` para descrições de unidades
- percepção diagonal restaurada
- corrigida a UI de produção em construções não produtoras


1.4.1.4
-------

- gatilhos de 1.3.5.2 migrados; mapas td1–td3 jogáveis


1.4.1.3
-------

- sistema de armas e armaduras; troca manual de arma (A / Shift+A / B+X); ``auto_weapon_switch``
- sistema de itens migrado de 1.3.5.2
- paredes e portões construíveis novamente


1.4.1.2
-------

- ``can_repair`` em trabalhadores; pathfinding de unidades aquáticas e mineração costeira aprimorados
- mais atributos na interface de propriedades


1.4.1.1
-------

- interface de propriedades aprimorada com navegação interativa (can_train, skills, research, can_build)
- ``can_repair_ships`` para trabalhadores e construções; reparo de navios na costa (distância 6) e auto-reparo de construções (distância 8)


1.4.1
-----

- vista RPG em primeira pessoa é 360°; precisão de movimento aprimorada


1.4.0.9
-------

- guia do modo RPG em primeira pessoa; F8 zoom dinâmico 3×3 a 15×15; navegação ciente do caminho


1.4.0.8
-------

- ``minimal_mdg`` / ``minimal_rdg`` renomeados de volta para ``minimal_damage``
- atalhos de habilidade RPG (1–0) no modo primeira pessoa


1.4.0.7
-------

- taxas de acerto crítico corrigidas; Crazy-Mod jogável


1.4.0.6
-------

- modo espectador em servidores; sons de vitória/derrota em multijogador corrigidos


1.4.0.5
-------

- palavras-chave ``food`` substituídas por ``population`` (ex. ``population_cost``)
- economia mais rica: construções de recursos, cultivo e produção automáticos/manuais
- ``rpg_bindings.txt`` reservado para futura personalização de atalhos RPG


1.4.0.4
-------

- ``auto_production`` / ``manual_production``; ``is_gather`` / ``is_create``; ``class resource`` separado de ``class deposit``


1.4.0.3
-------

- música de fundo e de batalha por facção (``\<faction\>\_music``, ``\<faction\>\_battle_music``)


1.4.0.2
-------

- sons de seleção/confirmação/retorno de menu; música de fundo e de batalha por menu


1.4.0.1
-------

- mecânicas de carga e contra-carga; taxas de gatilho de buff expandidas
- novas condições de derrota: ``unit_lost``, ``key_unit_killed``, ``key_units_killed``, ``units_lost``, ``buildings_lost``, ``has_killed``; ``killed_target`` e ``has_killed`` suportam ``enemy`` / ``ally``


1.4
----

- retrabalho de combate: ``mdg`` + ``mdg_vs`` (aditivo), crítico, perfuração, explosão
- sistema de herói e XP de 1.3.5.2 integrado
- ``title`` / parâmetros de campanha / mapa aceitam strings entre aspas; formato de tradução ``tts.txt``
- mapas avançados descompactados em ``multi/`` suportados
- corrigidos sons tocando ao digitar nomes correspondentes em caixas de entrada


1.3.9.8
-------

- sistema de buff/debuff de 1.3.5.2 integrado
- inimigos aparecem imediatamente ao entrar na casa deles


1.3.9.7
-------

- ``can_train`` com quantidades; ``can_change_to``; correção de menu ``can_use_tech`` / ``can_use_skill``


1.3.9.6
-------

- custo/tempo_cost/population_cost percentuais em upgrades; exibição decimal de recursos


1.3.9.5
-------

- filtros de objeto (teclas M / N); seleção de idioma em ``cfg/language.txt``


1.3.9.3
-------

- correções de cobertura/esquiva de terreno; pesquisa aplica-se a unidades futuras; sons de splash hit temporariamente removidos


1.3.9.2
-------

- efeitos de upgrade em custo/tempo/população; sons de splash hit; atributos float na UI de propriedades


1.3.9.1
-------

- propriedades splash ``\_vs``; som ``falling`` atrasado; regra de ataque por altura de projétil


1.3.9.0
-------

- ``extraction_time`` / ``extraction_qty`` restaurados; interface de propriedades Alt+V com ``attributes_bindings.txt``


1.3.8.8
-------

- ``can_gather`` / ``gather_time`` / ``gather_qty`` em trabalhadores; ``is_rewards`` / ``rewards_resource``


1.3.8.7
-------

- recompensas de recursos por matar/destruir; reembolso ao demolir


1.3.8.5
-------

- mapas específicos por mod via ``mods/\<mod\>/multi/``


1.3.8.4
-------

- produção de recursos por construção (``is_production``, ``production_type``, etc.)


1.3.8.3
-------

- herança ``is_a`` flexível (seletiva, com exclusão, multiparent)


1.3.8.2
-------

- captura de posse; ``mdg_projectile`` / cobertura e esquiva de terreno; saída de contêineres aprimorada
- grande retrabalho de combate: sistema ``mdg``/``rdg``/``mdf``/``rdf``; sequências de dano; ``class skill``; modos guarda/perseguição; refatoração do sistema de som


1.3.8.1
-------

Para partidas multijogador, esta versão exige:

- cliente: 1.3.8 ou posterior
- servidor: 1.2-c12 ou posterior

Principais mudanças em relação à 1.3.8:

Bugs corrigidos:

- num jogo restaurado, a tecla R selecionaria qualquer soldado (obrigado a Marco Oros por relatar o bug)
- quando construir um menu leva muito tempo, teclas repetidas se acumulavam
- evita-se, espera-se, qualquer glitch de volume quando uma fonte de som é criada
- mapas personalizados aparecerão após mapas oficiais
- rodar server.py não exige nenhum pacote


1.3.8
-----

Para partidas multijogador, esta versão exige:

- cliente: 1.3.8 ou posterior
- servidor: 1.2-c12 ou posterior

Principais mudanças em relação à 1.3.7:

- adicionado tts_digit_coefficient em cfg/parameters.toml

Bugs corrigidos:

- caminhos entre solo e água serão mantidos se ambas as casas forem solo
- unidades fugirão para a casa anterior com mais frequência
- manipula adequadamente arquivos de replay que não são timestamps (obrigado a dnl-nash)
- envia relatórios de bug apenas se o cliente for um executável

Traduções:

- adicionada tradução para bielorrusso (obrigado a Uladzimir)
- atualizada tradução para eslovaco (obrigado a Marco Oros)


1.3.7
-----

Para partidas multijogador, esta versão exige:

- cliente: 1.3.7 ou posterior
- servidor: 1.2-c12 ou posterior

Mudanças em relação à 1.3.6:

Agora unidades podem atacar de dentro de veículos ou construções:

- unidades de longo alcance podem atacar como de costume
- unidades corpo a corpo só podem atacar do solo e sem alcance adicional
- unidades corpo a corpo não podem atacar de veículos aéreos
- no jogo padrão: unidades podem entrar em paredes, portões e torres

Corrigidos problemas com contra-ataques para uma casa próxima:

- unidades que não podem contra-atacar ficarão em silêncio
- unidades defensivas não contra-atacarão

Outros:

- restaurada a notificação "attack!"
- correção: uma unidade não entraria numa construção se a ordem fosse dada de outra casa
- corrigido: restaurar jogo
- ataques entre casas podem funcionar melhor

Modding:

- adicionado armor_vs
- agora "damage_vs" funciona com "is_a" (incluindo vários níveis de "herança" e "herança" múltipla)

Criação de mapas:

- mapas "multi" oficiais movidos para res/multi
- "mapas de pasta" multijogador devem ser compactados em zip para serem jogados online
- removido o arquivo "maperror.txt" (a informação já está na mensagem de erro no jogo)

Mudanças no formato de campanha:

- mods.txt substituído pela palavra-chave "mods" em campaign.txt
- palavra-chave "title" em campaign.txt
- nova restrição: um mapa de missão complexo deve ser armazenado como arquivo zip


1.3.6
-----

Para partidas multijogador, esta versão exige:

- cliente: 1.3.6 ou posterior
- servidor: 1.2-c12 ou posterior

Mudanças em relação à 1.3.5:

Comportamento de unidades:

- bug corrigido: unidades ofensivas próximas voltarão a contra-atacar automaticamente (moverão para a casa do atacante e depois voltarão às posições iniciais)
- bug corrigido: unidades defensivas voltarão a fugir

Interface:

- a descrição de unidades controladas será menos confusa
- seguimento de grupo aprimorado (tecla espaço): a interface geralmente seguirá a frente do grupo
- bug corrigido: em style.txt, noise_if_very_damaged nunca tocaria
- bug corrigido: SAPI não funcionava

Água:

- a partir de agora, o jogo não criará caminhos anfíbios (resolve o problema: se o caminho mais curto até o destino incluía uma casa de água, unidades terrestres caminhavam para a água e morriam)
- problema corrigido: um mago podia invocar unidades aquáticas para casas não aquáticas (Agora um mago invocará unidades aquáticas para a casa de água adjacente mais próxima.)

Multijogador:

- iniciar um servidor não privado autoconfigurará o roteador (funciona apenas se UPnP estiver ativado no roteador; a configuração é removida automaticamente pelo roteador após 20 minutos de inatividade)
- configuração mais fácil do servidor autônomo
- descoberta automática de servidor local por broadcast UDP (O servidor local aparecerá no menu "choose a server in a list".)
- bug corrigido: em partidas multijogador, um jogador não administrador podia definir uma velocidade mais lenta

Traduções:

- atualizadas traduções para português brasileiro, chinês, tcheco, italiano e eslovaco

Criação de mapas:

- quando possível, emite um aviso em vez de um erro de mapa
- bug corrigido: em alguns casos, um gatilho selecionava mais unidades do que o especificado. Por exemplo, se há 3 dragões e muitos soldados de infantaria em a1, (a1 10 dragon footman) selecionaria 3 dragões e 7 soldados de infantaria.


1.3.5
-----

Para partidas multijogador, esta versão exige:

- cliente: 1.3.5 ou posterior
- servidor: 1.2-c12 ou posterior

Mudanças em relação à 1.3.4:

- bug corrigido: não era possível salvar um jogo com terreno
- corrigido: o som de acerto não era emitido se matasse o alvo
- corrigido: o jogo congelaria se não houvesse espaço suficiente numa casa para criar uma unidade

Internacionalização:

- convertidos todos os arquivos tts.txt para UTF-8 com assinatura BOM. A codificação ainda é definida explicitamente na primeira linha como UTF-8. A assinatura BOM pode ajudar alguns editores de texto a selecionar UTF-8 automaticamente.
- sempre usará UTF-8 (ou ASCII) para arquivos de texto que não sejam tts.txt (rules.txt, style.txt, etc)
- atualizada tradução para espanhol (obrigado a Oscar Corona)


1.3.4
-----

Para partidas multijogador, esta versão exige:

- cliente: 1.3.4 ou posterior
- servidor: 1.2-c12 ou posterior

Mudanças em relação à 1.3.3:

- provavelmente corrigida a fala em mais alguns casos (por favor, relate se ainda não conseguir iniciar o cliente)
- restaurados salvar e restaurar (parece estar funcionando, mas tenha cuidado)
- restaurados recursos e tecnologia infinitos para "aggressive computer 2" (mais interessante)

Multijogador:

- o cliente lembrará da lista de servidores baixada anteriormente e a usará se o metaservidor estiver temporariamente indisponível
- em "enter the IP address of the server", digitar um endereço IP vazio selecionará seu computador (sem precisar digitar: "localhost")
- servidor autônomo: removida dependência do pygame

Interface:

- comando de console: "a u_recall" adicionará o upgrade de recall ao jogador atual
- bug menor corrigido: a interface não seguiria uma unidade dentro de um transporte (se a unidade estivesse em modo de seguir antes de ser transportada)

Internacionalização:

- atualizada tradução para italiano (obrigado a Luigi Russo)

Campanha principal:

- adicionado capítulo 12, um mapa pequeno para mostrar como florestas densas funcionam (a regra é: "qualquer caminho entre duas florestas densas está bloqueado")

Dica: para verificar rapidamente melhorias num capítulo específico de uma campanha que você já jogou:

- pressione a tecla "console" abaixo de Escape e pressione "v" e Enter para uma vitória instantânea
- ou edite user/campaigns.ini: em [single_campaign] "chapter = 12" por exemplo


1.3.3
-----

Para partidas multijogador, esta versão exige:

- cliente: 1.3.3 ou posterior (se compatível)
- servidor: 1.2-c12, 1.3.0, 1.3.1, 1.3.2, 1.3.3 ou posterior (se compatível)

Mudanças em relação à 1.3.2:

- bug corrigido: uma unidade não pararia após usar uma habilidade que exige se aproximar (deadly fog, exorcism...) e se moveria em direção ao inimigo...
- bug corrigido: o jogo exigiria um alvo para uma habilidade centrada no conjurador (por exemplo: raise dead)
- bug corrigido: água não podia ser vista de terreno baixo (por exemplo no mapa jl7)

A interface de mapa deve parecer mais natural:

- mover no mapa não causará colisões se você controlar uma unidade voadora
- mover no mapa não causará colisões se você estiver definindo o alvo de uma ordem de recall (por exemplo)
- removidas colisões entre água e terreno baixo

Florestas densas:

- bug corrigido: florestas densas criariam caminhos quando desmatadas (mesmo se não houvesse nenhum caminho antes)
- agora florestas são densas se tiverem pelo menos 7 madeiras (em vez de 3)
- mapa multijogador 8: atualizado (7 madeiras) e melhorado (economia mais rápida)
- editor: paleta de terreno atualizada (floresta densa se pelo menos 7 madeiras)

Internacionalização:

- bug corrigido: mapas com caracteres não US-ASCII não podiam ser lidos em plataformas que usam GBK ou UTF-8 por padrão (agora mapas são sempre lidos como UTF-8 e erros são substituídos por "?")
- convertidos os seguintes mapas para UTF-8: bs2, can1, qc1, qc2 e qc3
- atualizada tradução para polonês (obrigado a Patryk Mojsiewicz)

Pequenas mudanças na campanha principal:

- capítulo 9: com o bug "deadly fog" corrigido, necromantes devem ser mais fáceis de gerenciar
- capítulos 5 e 10 levemente melhorados

Dica: para verificar rapidamente melhorias num capítulo específico de uma campanha que você já jogou:

- pressione a tecla "console" abaixo de Escape e pressione "v" e Enter para uma vitória instantânea
- ou edite user/campaigns.ini: em [single_campaign] "chapter = 11" por exemplo


1.3.2
-----

Mudanças em relação à 1.3.1:

Mudanças principais:

- o menu "choose a server" incluirá qualquer servidor com uma versão de servidor compatível (não apenas a mesma versão) para que os servidores não precisem ser atualizados com tanta frequência
- clientes compatíveis com versões diferentes poderão jogar juntos
- os servidores "mais próximos" aparecerão primeiro no menu "choose a server" (servidores com o menor atraso de resposta)
- o tempo gasto para verificar se um servidor está disponível será mencionado (expresso em milissegundos) no menu "choose a server" para comparação
- os servidores indisponíveis não aparecerão no menu "choose a server"

Mudanças menores:

- levemente reduzida a verbosidade de server.log
- melhorado o guia do servidor autônomo (ainda não está perfeito, porém)
- adicionadas "notas de lançamento" à documentação

1.3.1
-----

Mudanças em relação à 1.3.0:

- provavelmente corrigido: o jogo não iniciava no Windows 7 (ImportError: DLL load failed while importing _socket)
- corrigido: às vezes o jogo não iniciava até que a pasta "gen_py" em "appdata\local\Temp" fosse excluída (AttributeError: module 'win32com.gen_py...' has no attribute 'CLSIDToClassMap')
- corrigido: vcruntime140.dll podia estar faltando
- corrigido: não era possível obter a lista de servidores
- corrigido: pressionar A se comportará como antes e pressionar Control+A selecionará apenas ordens inativas

1.3.0
-----

Mudanças em relação à 1.2-c12:

Mudanças principais:

- apenas paredes e portões podem ser construídos em saídas (ou qualquer construção "buildable on exits only")
- agora uma torre pode ser construída apenas no centro de uma subcasa, e apenas uma torre por subcasa. A localização de uma torre pode ser selecionada de várias maneiras:

  - no modo zoom: seleciona a subcasa atual (deve estar livre)
  - no modo casa: seleciona qualquer subcasa livre, começando pela central
  - se algum objeto estiver selecionado: seleciona a subcasa envolvente (deve estar livre)

- agora o leitor de tela é o TTS padrão

Mudanças técnicas:

- migrado para Python 3
- substituídos todos os TTS por accessible_output2 (corrigido para suportar Linux)

Bugs corrigidos:

- não era possível controlar uma unidade ressuscitada que estava num grupo
- um trabalhador que adiasse construir ou coletar para eliminar um intruso não voltaria à sua tarefa e a concluiria no lugar
- uma unidade podia ver um planalto de baixo
- uma unidade não podia ver diagonalmente
- não era possível selecionar uma casa como alvo para construir um portão (uma saída livre será selecionada)

Melhorias de interface:

- modo zoom: validar uma ordem de construção de uma parede (ou portão) sem selecionar um alvo específico selecionará automaticamente a saída local (se não estiver bloqueada)
- tab selecionará qualquer inimigo primeiro
- pressionar escape quando um alvo está selecionado selecionará a casa atual
- bug corrigido: agora entrar ou sair do modo zoom selecionará a minicasa ou casa como alvo (em vez de manter o alvo selecionado)
- adicionadas vírgulas em algumas mensagens (para clareza)
- resumo de inimigo mais curto
- bug corrigido: diria "building site" e não o tipo de construção
- bug corrigido: no modo zoom, uma ordem padrão para uma construção não definia o ponto de reunião para a subcasa, mas sim para a casa
- bug corrigido: um jogo pausado não sairia
- bug corrigido: pressionar Space dirá as ordens exatas mesmo quando algumas unidades têm ordens diferentes (Isso é muito útil para checar quantos trabalhadores estão coletando ouro, madeira, etc (pressionando D). Isso pode ser útil para saber quantas unidades num grupo estão se movendo e quantas já chegaram. Pressionar Control + Shift + S dará um resumo completo das ordens de soldados e trabalhadores.)
- no modo construção, tab selecionará prados antes de saídas
- a descrição de uma ordem de patrulha recapitulará todos os pontos de passagem
- bug corrigido: pressionar Tab selecionaria saídas bloqueadas
- bug corrigido: não é mais possível construir outra parede na mesma saída
- modo zoom: se nenhum terreno de construção for encontrado enquanto uma ordem de construção foi validada numa subcasa, um erro será gerado (em vez de procurar um terreno de construção na casa envolvente
