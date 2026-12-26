# Unstarted Quest Markers

Mod para **Fallout 4 Next-Gen (runtime 1.11.240, F4SE 0.7.9)** que coloca marcadores neutros no mapa do Pip-Boy onde existe uma missão ainda não descoberta, no estilo de *The Witcher 3* e *Cyberpunk 2077*. O marcador não revela nome, tipo nem detalhes da missão (**zero spoiler**).

Quando a missão começa ou termina, o marcador neutro some sozinho e o marcador nativo do jogo assume.

## Como funciona

- O motor do Fallout 4 não lista quests não iniciadas em tempo de execução. Por isso o mod usa uma **lista curada** (`data/quests_data.json`) com todas as quests finitas que devem receber um ponto de interesse.
- No plugin `.esp`, uma **Quest Controladora** guarda dois arrays paralelos no script `UQM_QuestTrackerScript`:
  - `TargetQuests[i]`: a quest monitorada.
  - `MapMarkers[i]`: o Map Marker neutro correspondente, posicionado no local de início da quest.
- O script avalia cada par com uma regra única:

  ```
  mostrar  = MarkersEnabled E (não TargetQuests[i].IsRunning()) E (não TargetQuests[i].IsCompleted())
  esconder = caso contrário
  ```

- O refresh roda em `OnInit`, em `OnPlayerLoadGame` (via alias do jogador) e por um timer leve de 20 s (ajustável). Também há `ForceRefresh()` para atualização manual.
- Todos os marcadores usam o **mesmo nome genérico** (`Ponto de Interesse`) e o **mesmo ícone neutro**.

## Escopo das missões

Incluído:

- Side Quests (secundárias, de facção, de companheiro).
- Miscellaneous Quests únicas.
- Missões curtas, desde que tenham fim.
- Quests escondidas/não marcadas que sejam quests de verdade (ex.: `Quality Assurance`, `A Pillar of the Community`).

Excluído estritamente:

- Quests radiant/infinitas/repetíveis: Minutemen radiant (`MinRadiant*`, `MinRecruit*` radiant), `Quartermastery` (`BosR02`), `Cleansing the Commonwealth` (`BoSR01`), `Feeding the Troops` (`BoSR05`), `Leading by Example` (`BoSR03`), `Learning Curve` (`BoSR04`), `Randolph Safehouse` (`RRR06`), `To the Mattresses` (`RRR08`), `Jackpot` (`RRR09`), `A Clean Equation` (`RRR10`), `High Ground` (`RRR11`), `InstR01` a `InstR04`, `RETreasureHuntSC*`, `Rogue Robot` e as quests radiant de Nuka-World (`DLC04_RQ_*`, `DLC04Raid*`).
- Quests radiant/repetíveis dos DLCs: `Amoral Combat` (`DLC04SettlementFF01`, repetível), `Shipbreaker` (`DLC03WorkshopRadiantOwned05`, EditorID radiant), `Condensers Down`, `Deadliest Catch`, `Super Mutants in the Fog`, `Trapper Attack`, `Rogue Robot` (`DLC01MQPostQuestRadiant*`), `DLC04_RQ_*`, `DLC04Raid*` e `DLC04ParkPopulationHandler`.
- Quests de ponteiro dos DLCs: `Acadian Ideals` (`DLC03AcadiaQuestPointers`) e `What Atom Requires` (`DLC03CoA_QuestPointers`). São só atalhos para outras quests e não têm objetivo próprio.
- Main quests dos DLCs (`DLC03MQ*`, `DLC04MQ*`, `DLC01MQ*`, parques do Nuka-World) e as quests do Vault-Tec Workshop: ficam fora pelo mesmo critério das main quests do jogo base. Automatron não tem side quests finitas.
- Quests `Dialogue*` que são apenas hubs de diálogo (`DialogueVault81`, `DialogueGraygarden`, `DialogueTheSlog`, `DialogueGoodneighbor`, `DialogueAbernathyFarm`, `DialogueWarwickHomestead`). Elas não têm fim real e vários registros compartilham o mesmo FormID.
- `Burning Cover` (`RRAct3Lost`): só existe como caminho alternativo de falha de `Underground Undercover`, não é iniciável de forma independente.
- Quests principais (main quests): o foco do mod é conteúdo opcional ainda não descoberto. Para incluir, use `"type": "main"` no JSON e adicione manualmente.

> **Importante:** `is_radiant` deve ser sempre `false` na build final. O validador transforma qualquer `true` em erro.

## Requisitos

| Requisito | Versão / observação |
| --- | --- |
| Fallout 4 | Next-Gen, runtime **1.11.240** |
| F4SE | **0.7.9** (necessário para o MCM) |
| Mod Configuration Menu (MCM) | Opcional, mas recomendado; depende do F4SE. O `config.json` segue o formato do MCM 1.11 (JSON) |
| Creation Kit para Fallout 4 | Para compilar Papyrus e gerar o `.esp` |
| FallUI - Map | Opcional; o ícone neutro é compatível |
| Python 3.10+ | Só para rodar o validador de dados |

## Estrutura do repositório

```
unstarted-quest-markers/
├─ .github/workflows/
│  └─ validate-data.yml             # CI: roda o validador a cada push/PR
├─ data/
│  ├─ quests_data.json              # jogo base (controller UQM_QuestController)
│  └─ quests_data_dlc.json          # Far Harbor + Nuka-World (controller UQM_QuestControllerDLC)
├─ docs/
│  ├─ CK_SETUP.md                   # passo a passo no Creation Kit
│  └─ DATA_SCHEMA.md                # campos do JSON/CSV e fluxo de expansão
├─ MCM/
│  └─ Config/UQM/config.json        # menu do MCM 1.11 (formato JSON, sem script extra)
├─ scripts/
│  ├─ compile_papyrus.ps1           # compila os .psc com o PapyrusCompiler do CK
│  ├─ validate_quests.py            # validador do arquivo de dados
│  └─ xedit/
│     ├─ DumpQuests.pas             # script FO4Edit: exporta todas as quests (QUST)
│     └─ verify_against_dump.py     # confere o JSON contra o dump do FO4Edit
├─ src/
│  └─ Scripts/Source/User/
│     ├─ UQM_QuestTrackerScript.psc # lógica principal (quest controladora)
│     └─ UQM_PlayerAliasScript.psc  # alias do jogador (OnPlayerLoadGame)
├─ .gitignore
└─ README.md
```

## Dados das quests

Cada arquivo de dados corresponde a **uma** quest controladora, porque cada array do Papyrus aceita no máximo 128 elementos.

| Arquivo | Controller | Conteúdo |
| --- | --- | --- |
| `data/quests_data.json` | `UQM_QuestController` | **87 quests do jogo base** (`Fallout4.esm`): 35 secundárias, 20 de facção (Minutemen 4, Irmandade 3, Ferrovia 6, Instituto 3), 4 de companheiro, 28 miscellaneous e 4 não marcadas. |
| `data/quests_data_dlc.json` | `UQM_QuestControllerDLC` | **27 quests de side quest dos DLCs**: 23 de Far Harbor (`DLCCoast.esm`) e 4 de Nuka-World (`DLCNukaWorld.esm`). |

Total: 114 entradas, todas `is_radiant: false`.

- Nomes, FormIDs e EditorIDs foram levantados na [lista de quests do Fallout Wiki](https://fallout.wiki/wiki/Fallout_4_Quests) (CC BY-SA 4.0) e nas páginas de cada quest.
- **Conferido com FO4Edit 4.1.5f (26/12/2026):** 87/87 entradas do jogo base e 27/27 dos DLCs conferem com o dump de registros `QUST` do `Fallout4.esm`, `DLCCoast.esm` e `DLCNukaWorld.esm` (FormID local + EditorID + plugin).
- A conferência corrigiu `Message in a Bottle`: a wiki listava 6 FormIDs de notas de garrafa; a quest real é uma só, `DNMessageInABottleQuest` (`001DA041`).
- O dump foi feito com o load order ativo do usuário (inclui Unofficial Fallout 4 Patch) e só foi usado para conferir; os dados continuam apontando para os plugins de origem.
- Nos DLCs, `form_id` é o **FormID local do plugin** (6 dígitos hex, ex.: `036763`); o Creation Kit/xEdit adiciona o índice de load (ex.: `xx036763`).
- `start_cell` e `approx_coords` estão `null`: as posições finais dos marcadores são definidas no Creation Kit (veja `docs/CK_SETUP.md`). O campo `start_location` traz o local de início para orientar o posicionamento.
- Para reconferir depois de qualquer alteração: rode `DumpQuests.pas` no FO4Edit e depois `python scripts/xedit/verify_against_dump.py <dump_quests.tsv>`.
- O segundo controller (`UQM_QuestControllerDLC`) usa o mesmo `UQM_QuestTrackerScript` e só deve ser ativado por quem tem os DLCs; deixe-o com Start Game Enabled apenas se `DLCCoast.esm`/`DLCNukaWorld.esm` estiverem carregados.

### Expandir com FO4Edit/xEdit

1. Abra `Fallout4.esm` (e os DLCs desejados) no FO4Edit.
2. Localize as quests em `Quest` e copie `EditorID` e o FormID local (6 últimos dígitos hexadecimais; para o jogo base use os 8 dígitos). Anote o plugin de origem.
3. Adicione a entrada no arquivo do controller correspondente (`quests_data.json` para o jogo base, `quests_data_dlc.json` para DLCs), seguindo `docs/DATA_SCHEMA.md`.
4. Rode o validador no arquivo alterado.

## Validar os dados

```bash
python scripts/validate_quests.py data/quests_data.json
python scripts/validate_quests.py data/quests_data_dlc.json
```

O GitHub Actions roda os dois comandos a cada push ou pull request que altere `data/` ou o validador (`.github/workflows/validate-data.yml`).

O validador aceita `.json` e `.csv` e verifica:

- campos obrigatórios (`editor_id`, `form_id`, `plugin`, `is_radiant`);
- `form_id` hexadecimal e `plugin` permitido (`Fallout4.esm`, `DLCRobot.esm`, `DLCCoast.esm`, `DLCNukaWorld.esm`);
- **duplicatas** de `form_id` + `plugin` (erro);
- mesmo `editor_id` + `plugin` com FormIDs diferentes (aviso; variantes legítimas, como as 6 `Message in a Bottle`);
- qualquer quest marcada como **radiant** (erro);
- `approx_coords` no formato `{"x": número, "y": número, "z": número}` ou `null`;
- limite de 128 entradas por arquivo/quest controladora.
- `category` permitida (inclui `dlc_farharbor` e `dlc_nukaworld`).

Código de saída `0` = sem erros, `1` = há erros, `2` = falha de leitura.

## Compilar e testar

O repositório guarda os fontes `.psc`; os `.pex` e o `.esp` são gerados no seu ambiente e ignorados pelo Git.

1. Compile os dois scripts com o compilador que vem com o Creation Kit:

   ```powershell
   powershell -NoProfile -ExecutionPolicy Bypass -File scripts\compile_papyrus.ps1
   ```

   O script extrai os fontes base do jogo (`Data\Scripts\Source\Base\Base.zip`), usa o `Institute_Papyrus_Flags.flg` e gera `build\Scripts\UQM_QuestTrackerScript.pex` e `build\Scripts\UQM_PlayerAliasScript.pex`. Use `-GamePath` se o jogo estiver em outro disco.
2. **Compilação conferida em 26/12/2026** com o PapyrusCompiler 2.8.0.4 do Creation Kit (Steam): os dois scripts compilam sem erros.
3. Siga `docs/CK_SETUP.md` para criar o plugin `UQM.esp` com as quests controladoras (`UQM_QuestController` e `UQM_QuestControllerDLC`), o alias do jogador e os Map Markers neutros.
4. Ative `UQM.esp` (e o MCM, se usado) e carregue um save.
5. Checklist de teste no jogo:
   - [ ] Com uma quest nova e não iniciada, existe **um** `Ponto de Interesse` no local correto do mapa.
   - [ ] Ao iniciar a quest, o `Ponto de Interesse` some e só o marcador nativo fica.
   - [ ] Ao concluir a quest, o `Ponto de Interesse` não volta.
   - [ ] O toggle do MCM esconde/mostra todos os marcadores.
   - [ ] O botão `Atualizar Marcadores Agora` funciona sem esperar o timer.
   - [ ] Depois de salvar e carregar o save, os marcadores continuam corretos.
   - [ ] Com `VerboseLog = true`, o `papyrus.0.log` mostra `[UQM] Refresh: ...` a cada 20 s sem erros.

## MCM (opcional)

O MCM 1.11 (o que vem sendo distribuído para o Next-Gen) usa menus em **JSON**, não o antigo `MCMExtended`. Por isso o MCM do mod é só `MCM/Config/UQM/config.json`, sem script Papyrus extra:

- Página `Geral` com:
  - Switcher **Mostrar Pontos de Interesse**, ligado ao GlobalValue `UQM_MCM_Enabled` do `UQM.esp`. A ação chama `OnMCMSettingChanged()` na quest controladora, que relê o GlobalValue e atualiza os marcadores na hora.
  - Botão **Atualizar Marcadores Agora**, que chama `ForceRefresh()` na quest controladora.
- Os dois controllers leem `MCMEnabledGlobal` (propriedade do script) a cada refresh. Assim o toggle vale para o jogo base e para os DLCs.
- **Antes de usar:** troque os FormIDs de exemplo `000800` (quest `UQM_QuestController`) e `000801` (GlobalValue `UQM_MCM_Enabled`) pelos FormIDs reais do seu `UQM.esp` (veja o FormID no xEdit ou no CK).
- Instale copiando `MCM/Config/UQM/` para `Data/MCM/Config/UQM/`. O `config.json` não foi testado dentro do jogo: a validação foi só de formato JSON e de comparação com configs de outros mods instalados.

## Roadmap

- Preencher `start_cell` e `approx_coords` de cada entrada a partir do Creation Kit/xEdit.
- Conferir FormIDs e EditorIDs no `Fallout4.esm`, DLCs e Unofficial Fallout 4 Patch (os IDs do UP podem mudar).
- Decidir se main quests e quests do Vault-Tec Workshop entram como `"type": "main"`.
- Opcional: holotape para `ForceRefresh()` sem MCM.
- Opcional: exportador FO4Edit → `quests_data.json`.
- Opcional: tradução de `docs/` e dos nomes de exibição para outros idiomas.

## Créditos e licença

- Metadados de quests (nomes, FormIDs e EditorIDs) conferidos na [Fallout Wiki](https://fallout.wiki/wiki/Fallout_4_Quests), licença CC BY-SA 4.0.
- Fallout 4 é marca da Bethesda Softworks. Este projeto não é afiliado à Bethesda.
- Licença do código do mod: defina antes de publicar (sugestão: MIT para os scripts e CC BY-SA 4.0 para os dados derivados do wiki).
