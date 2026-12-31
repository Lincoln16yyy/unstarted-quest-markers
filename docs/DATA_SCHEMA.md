# Esquema dos dados — `quests_data.json` / `quests_data.csv`

Os dois arquivos são combinados pelo gerador em **uma** quest controladora (`UQM_QuestController`). Juntos, podem conter até 127 quests, respeitando o limite do Papyrus:

- `data/quests_data.json` → quests do jogo base (`Fallout4.esm`).
- `data/quests_data_dlc.json` → quests de Far Harbor (`DLCCoast.esm`) e Nuka-World (`DLCNukaWorld.esm`).

O CSV é aceito pelo validador para exportações intermediárias do FO4Edit/xEdit.

## Estrutura do JSON

```json
{
  "schema_version": 1,
  "game": { "name": "Fallout 4", "runtime": "1.11.240", "f4se": "0.7.9" },
  "description": "texto livre",
  "source": "texto livre",
  "quests": [ { ...entrada... } ]
}
```

`quests` deve ser uma lista de objetos. O validador também aceita uma lista no topo do arquivo.

## Campos de cada entrada

| Campo | Tipo | Obrigatório | Descrição |
| --- | --- | --- | --- |
| `editor_id` | string | sim | EditorID da quest no plugin de origem (ex.: `DN015`). Letras, números, `_` e `-`. |
| `form_id` | string hex | sim | FormID **local do plugin** em hexadecimal, até 8 dígitos. Jogo base: `000284BC`. DLC: 6 dígitos, ex.: `036763` (o CK/xEdit prefixa o índice de load, `xx036763`). |
| `plugin` | string | sim | Plugin de origem: `Fallout4.esm`, `DLCRobot.esm`, `DLCCoast.esm` ou `DLCNukaWorld.esm`. |
| `is_radiant` | boolean | sim | **Sempre `false` na build final.** `true` é erro de validação. |
| `type` | string | não | `side`, `misc` ou `main`. |
| `category` | string | não | `secondary`, `faction_minutemen`, `faction_bos`, `faction_railroad`, `faction_institute`, `companion`, `miscellaneous`, `unmarked`, `dlc`, `dlc_farharbor`, `dlc_nukaworld` ou `dlc_automatron`. |
| `name` | string | não | Nome da quest (uso interno de desenvolvimento; nunca aparece no jogo). |
| `start_location` | string | não | Local de início, em texto, para orientar o posicionamento do marcador. |
| `start_cell` | string ou null | não | EditorID da célula/local onde o marcador fica. Preencher via CK/xEdit. |
| `approx_coords` | objeto ou null | não | Coordenadas aproximadas do mundo (`x`, `y`, `z`, `worldspace`, `worldspace_form_id`) usadas para escolher a quest mais perto do jogador. `worldspace` deve ser um dos valores aceitos pelo gerador: `Commonwealth` (`0000003C`), `DiamondCity` (`00000F94`), `Goodneighbor` (`00054BD5`), `FarHarbor` (`03000B0F`) ou `NukaWorld` (`0600290F`). `vanilla_marker_form_id` e `vanilla_marker_name` identificam a referência vanilla do local (no mesmo worldspace) e o nome localizado exibido no objetivo, sem revelar o nome da quest. |
| `target` | objeto | sim (v2) | Alvo do objetivo: `{"type": "npc"|"ref", "form_id": "00002EFC", "plugin": "Fallout4.esm", "name": "Vadim Bobrov"}`. `npc` vira alias *Unique Actor* (`ALUA`); `ref` vira *Specific Reference* (`ALFR`). `form_id` usa o índice de masters do `UQM.esp` (00=jogo base, 01=`DLCCoast.esm`, 02=`DLCNukaWorld.esm`). |
| `gate` | string ou null | não | Filtro de facção: `null`, `bos`, `railroad` ou `institute`. Quests com gate só aparecem se o jogador for membro da facção (rank >= 0). |
| `hint` | string | não | Texto opcional mostrado no marcador (rótulo do objetivo) para missões que não começam por fala com NPC. Ex.: "explorar o Laboratório Cambridge Polymer", "falar com Kells na Prydwen". Se ausente, usa o nome do marcador vanilla do local. |
| `hint_en` | string | não | Versão em inglês de `hint`, usada pelo build com `--lang en` (gera `UQM_EN.esp`). Deve estar presente ou ausente junto com `hint`. |
| `requires` | string ou null | não | EditorID da quest de gatilho (pre-requisito). A quest monitorada so e sugerida quando o gatilho e atingido (ver `requires_stage`/`requires_not_stage`). Quests de gatilho que nao estao monitoradas (ex.: `MQ104`, `MQ202`, `Inst301`, `Inst303`) sao resolvidas para FormID em `PREREQ_QUESTS` no gerador. |
| `requires_stage` | inteiro | não | `0` = sem exigencia positiva; `-1` = exige a quest de gatilho concluida (`IsCompleted()`); `> 0` = exige o estagio informado concluido (`GetStageDone`). |
| `requires_not_stage` | inteiro | não | `0` = sem bloqueio; `> 0` = bloqueia a partir desse estagio da quest de gatilho (ex.: `FFGoodneighbor01` bloqueada a partir do estagio 50 de `MQ104`). |
| `requires_release` | string ou null | não | EditorID da quest de liberação. Se ela estiver rodando, a quest monitorada fica bloqueada; se o bloqueio por `requires_not_stage` for atingido, a quest monitorada só volta depois que a quest de liberação for concluída. Ex.: `BoS302B` nas missões do Kells. |
| `enabled_by_default` | boolean | não | `true` por padrão. `false` deixa a entrada fora da lista inicial (o validador não exige que o script use esse campo). |
| `notes` | string | não | Observações de auditoria (ex.: início alternativo, variantes). |

### Unicidade

- A chave única é `(form_id normalizado em 8 dígitos maiúsculos, plugin)`. Repetição é **erro**.
- O mesmo `editor_id` + `plugin` com FormIDs diferentes é permitido e gera **aviso**. Exemplo real: as 6 variantes `Message in a Bottle`, todas com EditorID `DNMessageInABottleQuest` e FormIDs `001DA03B` a `001DA063`.

### Regras de curadoria

1. A quest precisa ter fim (`IsCompleted()` possível). Quests radiant e repetíveis ficam fora, com exceção dos três cartazes de procurado de Diamond City (`FFDiamondCityWanted01`, `FFDiamondCityWanted04` e `FFDiamondCityWanted07`), mantidos com âncora em Diamond City; eles podem voltar a aparecer como disponíveis depois de concluídos. Excluídos por serem radiant/repetíveis: `Amoral Combat` e `Shipbreaker` (EditorID `DLC03WorkshopRadiantOwned05`, radiant).
2. A quest precisa ser iniciável de forma independente; caminhos alternativos de falha (ex.: `Burning Cover`) ficam fora. Quando o início é um evento, uma anotação ou um script em vez de diálogo, a entrada aponta para o local ou para o marcador correto:
   - `InstM01` (`Building a Better Crop`), `InstM02` (`Plugging a Leak`) e `InstM03` (`A House Divided`) são iniciadas pelos scripts de `Inst301`/`Inst303`/`InstM03Starter`, não por diálogo; os alvos são as referências colocadas de Isaac Karlin, Justin Ayo e Newton Oberly no Instituto (`IsaacKarlinRef` `00061C36`, `JustinAyoRef` `00061C37`, `NewtonOberlyRef` `00061C3B`), com gate `institute`.
   - `InstKickOut` foi removida da lista: a quest inicia automaticamente quando o jogador é banido do Instituto, então não há pré-requisito confiável antes do início.
   - `FFDiamondCity12` (`Brother Against Brother`) começa por gatilho de proximidade no mercado de Diamond City; âncora `0001CAD5`.
   - `MS07a` (`The Disappearing Act`) e `MS07b` (`The Gilded Grasshopper`) começam pela leitura de anotações/holotape; âncoras `0001CAD5` (Diamond City) e `0002BBA3` (Faneuil Hall).
   - `FFGoodneighbor01` (`The Memory Den`) é iniciada por Irma, mas `MQ104` (`Unlikely Valentine`) chama `FFGoodneighbor01.Stop()` no estágio 50; depois disso ela pode continuar aparecendo como disponível para o UQM.
   - `FFDiamondCity10` (`In Sheep's Clothing`) não é mais recomendada: a quest começa sozinha no fim de jogo e, antes disso, o marcador aponta para o Danny Sullivan guarda do portão, que só fala frases genéricas; quando a quest começa, ele fica ferido e é movido para perto da prefeitura. A entrada continua na lista, no mesmo índice, mas o script a oculta (`IsHiddenQuest`).
   - `FFDiamondCity09` (`Wedding Day`) não é mais recomendada: a quest é iniciada pelo Story Manager (`FFDiamondCity09QuestNode`), não por diálogo; antes disso a Miss Edna só tem falas da escola. Quando a quest começa, ela é movida para a capela e a cena do casamento roda. A entrada continua na lista, no mesmo índice, mas o script a oculta (`IsHiddenQuest`).
   - `DLC03Acadia_Institute` (`Forbidden Knowledge`) não é mais recomendada: a quest é iniciada por script (`DLC03MQ01` estágio 400, ou `DLC03MQ03`/`DLC03MQ05` em alguns casos) e o Dr. Moseley só é movido e habilitado no Instituto quando ela começa; antes disso o marcador aponta para um lugar vazio e o NPC não tem diálogo. A entrada continua na lista, no mesmo índice, mas o script a oculta (`IsHiddenQuest`).
3. Não use hubs de diálogo (`Dialogue*` sem objetivo real), quests de ponteiro (`*QuestPointers`, ex.: `Acadian Ideals`, `What Atom Requires`) nem quests que compartilham FormID com outros usos.
4. Confirme sempre o par FormID + EditorID no FO4Edit: a wiki às vezes lista FormIDs de objetos relacionados em vez do registro `QUST`. Foi o caso de `Message in a Bottle` (6 notas de garrafa na wiki; a quest real é `DNMessageInABottleQuest`, FormID `001DA041`). Use `scripts/xedit/DumpQuests.pas` + `scripts/xedit/verify_against_dump.py` para reconferir.
5. Cada entrada recebe um objetivo neutro ligado ao alias indicado por `target`: um NPC (`ALUA`) ou uma referência específica (`ALFR`), frequentemente um Map Marker vanilla quando a quest começa por evento ou local. `approx_coords` orienta a busca pelo alvo mais próximo e fornece o nome do local; o mod não cria registros MapMarker. O par `approx_coords.worldspace` + `vanilla_marker_form_id` precisa pertencer ao mesmo worldspace do local de início: entradas de Diamond City usam `DiamondCity`/`0001CAD5` e entradas de Goodneighbor usam `Goodneighbor`/`00022628`, nunca marcadores da Commonwealth como Apartamentos Parkview (`0014536B`) ou Livraria Old Corner (`001A5B66`).
6. `name` e `start_location` existem só no repositório. O objetivo permanece neutro e mostra `Inicio: <vanilla_marker_name>` para orientar o jogador sem revelar o nome da quest.
7. Quests de outro mapa (Far Harbor e Nuka-World): entradas cujo `approx_coords.worldspace` é `FarHarbor` ou `NukaWorld` só são recomendadas com o jogador no respectivo mapa. A regra é aplicada pelo script a partir de `QuestWorldspaces` (worldspace de cada entrada), sem campo novo no JSON: a worldspace precisa pertencer ao plugin do DLC (índice de load order maior que zero). O jogador é aceito na mesma worldspace, em outra worldspace do mesmo DLC ou em uma Location do mesmo DLC (cobre interiores como Acadia, Núcleo, Vault 118 e Nuka-Town). As entradas de `DLCCoast.esm` com worldspace `Commonwealth` (`DLC03Acadia_BoS` e `DLC03Acadia_Institute`) não são restringidas por mapa.
8. Save antigo guarda os alvos (aliases) da versão do plugin que estava instalada. Se a ordem das entradas mudar entre builds, o rótulo novo cai sobre o alvo antigo no save. Para evitar isso, reordene só se necessário e, ao mudar alvos de lugar, aumente `DATA_REVISION` em `scripts/build_uqm_esp.py` e `DataRevision` em `UQM_QuestTrackerScript.psc`: na primeira carga o script compara a revisão e tenta forçar cada alias para o alvo certo (`TargetRefs`, gravado no VMAD na mesma ordem de `TargetQuests`), gravando a revisão no global `UQM_DataRevision`. Como o jogo pode ignorar a propriedade alterada no save (aviso `doesn't match the type loaded in the actual object`), a correção garantida é dar um FormID novo à quest controladora (`QUST_FID` no gerador e `form` no `MCM/Config/UQM/config.json`): os aliases da quest nova não têm preenchimento no save antigo e o jogo os preenche com os alvos atuais. A fita (`03000811`), o terminal (`03000812`) e o global (`03000813`) podem manter os FormIDs.

## CSV

Cabecalho mínimo:

```csv
editor_id,form_id,plugin,type,category,name,start_location,start_cell,approx_coords,is_radiant,enabled_by_default,notes
DN015,000284BC,Fallout4.esm,side,secondary,Cambridge Polymer Labs,Cambridge Polymer Labs,,,false,true,
```

- `is_radiant` e `enabled_by_default`: texto `true`/`false`.
- `approx_coords` em CSV não é validado como objeto; use JSON quando precisar de coordenadas.
- Campos vazios são tratados como `null`/padrão.

## Fluxo de expansão (FO4Edit/xEdit)

1. Abra `Fallout4.esm` e os DLCs no FO4Edit.
2. Em **Quest**, localize a quest pelo EditorID e copie o FormID.
3. Confira se ela é finita: verifique se não há `+ADDN` repetível nem scripts radiant, e se o nome não tem `(número)`/local variável.
4. Adicione a entrada no JSON na posição desejada (a ordem será espelhada nos arrays do CK).
5. Rode:

   ```bash
   python scripts/validate_quests.py data/quests_data.json
   ```

6. Regere o plugin com `scripts/build_uqm_esp.py`; os arrays `TargetQuests`, coordenadas, worldspaces e gates sao escritos automaticamente.

## Estado atual dos lotes

- `quests_data.json`: 84 entradas, todas `Fallout4.esm`, todas `is_radiant: false`.
- `quests_data_dlc.json`: 28 entradas (23 `DLCCoast.esm`, 4 `DLCNukaWorld.esm` e 1 `Fallout4.esm` — `InstKickOut`), todas `is_radiant: false`. Automatron não tem side quests finitas e ficou fora.
- `start_cell` ainda é `null` em todas as entradas; `approx_coords` está preenchido nas 112 entradas e descreve o local de início no worldspace correto.
- FormIDs e EditorIDs vieram do Fallout Wiki (CC BY-SA 4.0) e de gamerguides.com.
- **Conferido com FO4Edit 4.1.5f em 26/12/2026:** as entradas então presentes (87 base + 27 DLC) conferem com o dump de `QUST` (`scripts/xedit/DumpQuests.pas` + `scripts/xedit/verify_against_dump.py`). O dump foi feito com o load order ativo do usuário, que inclui o Unofficial Fallout 4 Patch; os dados continuam apontando para os plugins de origem.
- **Auditoria de alvos e âncoras em 29/12/2026:** todas as entradas de Diamond City e Goodneighbor foram reancoradas para `0001CAD5`/`DiamondCity` e `00022628`/`Goodneighbor`; corrigidos os alvos/âncoras de `FFDiamondCity02`, `MS07c`, `COMMacCreadyQuest` e `BoSM01`. As 13 entradas removidas nas builds de teste (`InstM01`, `InstM02`, `InstM03`, `InstKickOut`, `FFGoodneighbor01`, `FFDiamondCity10`, `FFDiamondCity12`, `MS07a`, `MS07b`, `FFDiamondCityWanted01/04/07` e `DLC03Acadia_Institute`) foram restauradas com alvo e âncora corrigidos. A lista final ficou com 84 entradas no primeiro arquivo + 27 DLC + `InstKickOut` = 112 quests. A `InstKickOut` foi anexada no fim da lista (índice 111) para não mover as 111 entradas anteriores. A auditoria de pré-requisitos está em `docs/PREREQ_AUDIT.md`.

## Migração de saves que já usam a quest 03000830

A quest controladora continua com o FormID `03000830`. A `InstKickOut` foi anexada no índice 111, então as 111 entradas anteriores mantêm a mesma posição. Saves que já usam a quest `03000830` continuam com os aliases certos para essas entradas; o alias novo (índice 111) não existe no save e o motor do jogo o preenche na carga. `DataRevision` subiu para 13: na primeira carga, `MigrateLegacySave()` chama `RepairAliases()`, que corrige os alvos do tipo `ObjectReference`; os alvos de NPC (`ActorBase`) não mudaram de posição e não precisam ser forcados. Se alguma entrada existente mudar de posição no futuro, os aliases de NPC só ficam garantidos com um FormID novo para a quest controladora (`QUST_FID` e os dois MCMs).
