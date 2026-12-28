# Unstarted Quest Markers

Mod para **Fallout 4 Next-Gen (runtime 1.11.240)** que coloca marcadores de objetivo neutros (**"Ponto de Interesse"**) para missões ainda não iniciadas. O marcador não revela nome, tipo nem detalhes da missão (**zero spoiler**).

Quando a missão real começa ou termina, o ponto neutro some sozinho e o marcador nativo do jogo assume.

## Como funciona

- O motor do Fallout 4 não lista quests não iniciadas em tempo de execução. Por isso o mod usa uma **lista curada** (`data/quests_data.json` e `data/quests_data_dlc.json`) com as quests finitas que podem receber um ponto.
- O plugin `UQM.esp` tem **uma quest Misc controladora** (`UQM_QuestController`), que roda desde o início, com 114 objetivos neutros. Cada objetivo aponta para um alias preenchido com o **NPC/objeto que inicia a quest** (90 NPCs por *Unique Actor* e 24 locais por referência específica) e mostra o nome localizado do local de início.
- Não existem mais MapMarkers no plugin. Por isso não aparece a mensagem "Local descoberto" e o marcador é o diamante flutuante de objetivo de quest.
- Se o alvo estiver dentro de um interior, o jogo pode mostrar o ícone na entrada até o jogador entrar; depois o marcador passa para o alvo (comportamento nativo de objetivos).
- Uma fita silenciosa **Unstarted Quest Markers** é adicionada ao inventário e abre um menu no Pip-Boy. O SWF dedicado da fita usa Consolas porque a fonte embutida no HAL7032 original contém apenas o glifo `M`; o `HAL7032.swf` compartilhado não é alterado. A seleção usa o cursor nativo do terminal: passe o mouse ou use qualquer seta para movê-lo; clique ou Enter seleciona. As teclas `1` a `6` são atalhos. Pressione Tab para sair. O menu permite revelar um ponto, preencher até cinco, atualizar, diagnosticar a disponibilidade e ocultar todos. As ações de busca avisam quando estão verificando as quests; aguarde a notificação de conclusão.
- O texto do objetivo mostra `Inicio: <nome do local>` para orientar o jogador sem revelar o nome da missão. Se não houver um alvo elegível no worldspace atual, a busca pode selecionar um em outra região; a notificação avisa e o texto do objetivo informa onde fica.
- As buscas verificam até 114 quests. Aguarde a notificação de resultado antes de selecionar outra ação; o script reutiliza o resultado da verificação ao preencher até cinco pontos para evitar varreduras repetidas.
- O MCM continua oferecendo as mesmas ações como alternativa.
- Quando a quest real começa ou termina, o ponto some e libera uma vaga. Use a fita no Pip-Boy ou o MCM para revelar outros pontos.
- A cada atualização (início, carregamento de save e timer de 20 s), o script verifica:
  - a quest não tem estágio de progresso nem está concluída (quests inicializadas em segundo plano no estágio 0 ainda podem ser elegíveis);
  - o alias do alvo foi preenchido;
  - o NPC iniciador está vivo (quando o alvo é um Ator);
  - a facção é compatível: quests da Irmandade exigem ser membro da Irmandade; da Ferrovia, membro da Ferrovia; do Instituto, membro do Instituto.

## Escopo das missões

Incluído:

- Side Quests (secundárias, de facção, de companheiro).
- Miscellaneous Quests únicas.
- Missões curtas, desde que tenham fim.
- Quests escondidas/não marcadas que sejam quests de verdade (ex.: `Quality Assurance`, `A Pillar of the Community`).

Excluído estritamente:

- Quests radiant/infinitas/repetíveis: Minutemen radiant (`MinRadiant*`, `MinRecruit*` radiant), `Quartermastery`, `Cleansing the Commonwealth`, `Feeding the Troops`, `Leading by Example`, `Learning Curve`, `Randolph Safehouse`, `To the Mattresses`, `Jackpot`, `A Clean Equation`, `High Ground`, `InstR01` a `InstR04`, `RETreasureHuntSC*`, `Rogue Robot`, `DLC04_RQ_*`, `DLC04Raid*` e equivalentes dos DLCs.
- Quests de ponteiro dos DLCs (`Acadian Ideals`, `What Atom Requires`).
- Main quests do jogo base e dos DLCs.
- Hubs de diálogo `Dialogue*` sem objetivo próprio e caminhos alternativos de falha (`Burning Cover`).

> **Importante:** `is_radiant` deve ser sempre `false` na build final. O validador transforma qualquer `true` em erro.

## Requisitos

| Requisito | Versão / observação |
| --- | --- |
| Fallout 4 | Next-Gen, runtime **1.11.240** |
| Far Harbor e Nuka-World | **Obrigatórios**; o `UQM.esp` usa ambos como masters |
| Creation Kit para Fallout 4 | Para compilar Papyrus |
| HAL7032 (Papyrus Terminal) | Necessário para o menu interativo no Pip-Boy; o mod usa uma cópia dedicada `UQM_HAL7032.swf` |
| Mod Configuration Menu (MCM) | Opcional; oferece os mesmos controles |
| Python 3.10+ | Para gerar o `UQM.esp` e validar os dados |
| JPEXS FFDec CLI | Para gerar o SWF dedicado da fita |

## Estrutura do repositório

```
unstarted-quest-markers/
├─ data/
│  ├─ quests_data.json              # jogo base (87 quests)
│  └─ quests_data_dlc.json          # Far Harbor + Nuka-World (27 quests)
├─ docs/
│  ├─ CK_SETUP.md                   # gerar/instalar o plugin e os scripts
│  └─ DATA_SCHEMA.md                # campos do JSON e fluxo de expansão
├─ LICENSE                          # código e documentação: MIT
├─ LICENSE-DATA                     # datasets de quests: CC BY-SA 4.0
├─ scripts/
│  ├─ build_uqm_esp.py              # gera UQM.esp (quest controladora)
│  ├─ compile_papyrus.ps1           # compila os .psc com o PapyrusCompiler do CK
│  ├─ patch_hal7032_font.py         # cria SWF UQM isolado com fonte legível
│  ├─ validate_quests.py            # validador do arquivo de dados
│  └─ xedit/                        # dump e conferência de QUST/FO4Edit
├─ src/Scripts/Source/User/
│  ├─ UQM_QuestTrackerScript.psc    # quest controladora (objetivos, limite, filtros)
│  ├─ UQM_PlayerAliasScript.psc     # alias do jogador (OnPlayerLoadGame)
│  ├─ UQM_HolotapeScript.psc        # menu de controle HAL7032 no Pip-Boy
│  └─ HAL7032/HAL7032.psc           # assinatura de compilacao; nao instalar
├─ MCM/Config/UQM/config.json       # ações do menu MCM
└─ README.md
```

## Compilar e testar

1. Compile os scripts com o compilador do Creation Kit:

   ```powershell
   powershell -NoProfile -ExecutionPolicy Bypass -File scripts\compile_papyrus.ps1
   ```

   Saída: `build\Scripts\UQM_QuestTrackerScript.pex`, `UQM_PlayerAliasScript.pex` e `UQM_HolotapeScript.pex`.
2. Crie o SWF dedicado da fita usando o HAL original:

   ```powershell
   python scripts\patch_hal7032_font.py --input "C:\caminho\para\HAL7032.swf" --output build\UQM_HAL7032.swf
   ```

3. Gere o plugin:

   ```bash
   python scripts/build_uqm_esp.py --out build/UQM.esp
   ```

   Saída esperada: 114 quests, 90 alvos NPC, 24 alvos de referência/local, 12 gates de facção.
4. Com o Fallout 4 fechado, faça backup da instalação anterior e instale `build\UQM.esp` em `Data\`, `build\UQM_HAL7032.swf` em `Data\Programs\`, os três `.pex` em `Data\Scripts\` e `MCM\Config\UQM\config.json` em `Data\MCM\Config\UQM\`. Mantenha o `HAL7032.swf` original; se usar Vortex, atualize a pasta do mod e faça o Deploy. Não instale os arquivos `.psc` de shim em `Data\Scripts\Source`.
5. Ative `*UQM.esp` no `Plugins.txt` (depois de `DLCCoast.esm` e `DLCNukaWorld.esm`).
6. Carregue um save (de preferência um save sem a versão anterior do UQM) e teste:
   - [ ] A fita silenciosa Unstarted Quest Markers aparece no inventário do Pip-Boy.
   - [ ] Abrir a fita mostra o menu HAL7032 sem reproduzir áudio narrativo.
   - [ ] O menu mostra texto legível; o cursor do terminal responde ao mouse e às quatro setas, clique e Enter selecionam, e as teclas `1` a `6` são atalhos.
   - [ ] Outras fitas HAL7032 mantêm o SWF compartilhado original.
   - [ ] `Mostrar o proximo ponto` revela um objetivo com o nome localizado do local de início.
   - [ ] `Mostrar ate cinco pontos` preenche as vagas disponiveis, ate 5 ativos; sem novos pontos, a fita informa que nao ha missoes elegiveis.
   - [ ] As opções de busca mostram uma notificação enquanto verificam as quests e outra com o resultado; aguardar o resultado evita repetir a busca.
   - [ ] `Ocultar todos os pontos` remove os marcadores do mapa.
   - [ ] O texto do objetivo informa o local de início; o marcador aponta para o NPC/objeto, referência de local ou entrada de interior correspondente.
   - [ ] Não aparece mensagem de "local descoberto".
   - [ ] Ao iniciar a quest real, o `Ponto de Interesse` some e fica só o marcador nativo.
   - [ ] Quests de facção incompatível (Irmandade/Ferrovia/Instituto) e NPC iniciador morto não aparecem.
   - [ ] Depois de salvar e carregar o save, os pontos revelados continuam corretos.
   - [ ] Com `VerboseLog = true`, o `Papyrus.0.log` mostra linhas `[UQM]` sem erros.

## Dados das quests

- `data/quests_data.json`: 87 quests de `Fallout4.esm`.
- `data/quests_data_dlc.json`: 27 quests (23 de `DLCCoast.esm` e 4 de `DLCNukaWorld.esm`).
- Cada entrada tem `target` (`type`: `npc` ou `ref`, `form_id` no espaço de índices do `UQM.esp`, `plugin`, `name`) e `gate` (`null`, `bos`, `railroad` ou `institute`).
- FormIDs e nomes dos iniciadores foram levantados nas páginas de cada quest do [Fallout Wiki](https://fallout.wiki) (CC BY-SA 4.0) e conferidos contra os registros `NPC_`/`QUST` do jogo.
- Onde a quest começa por evento, local ou item sem NPC iniciador, o alvo é o Map Marker vanilla do local (`approx_coords.vanilla_marker_form_id`).

## Validar os dados

```bash
python scripts/validate_quests.py data/quests_data.json
python scripts/validate_quests.py data/quests_data_dlc.json
```

Veja `docs/DATA_SCHEMA.md` para todos os campos e para o fluxo de expansão.

## Créditos e licença

- O código original e a documentação, exceto `data/`, estão sob a licença [MIT](LICENSE).
- Os arquivos em `data/` estão sob [CC BY-SA 4.0](LICENSE-DATA). Atribuição: contribuidores da [Fallout Wiki](https://fallout.wiki/wiki/Fallout_4_Quests) e artigos de quests vinculados; os dados foram selecionados e adaptados com referências-alvo e coordenadas.
- Fallout 4 é marca da Bethesda Softworks. Este projeto não é afiliado à Bethesda.
