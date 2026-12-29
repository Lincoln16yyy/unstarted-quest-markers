# Changelog

## 1.0.1 (em preparação, não publicado)

- Reancoradas todas as entradas de Diamond City e Goodneighbor para os marcadores e worldspaces corretos: `0001CAD5` (`Diamond City`, worldspace `00000F94`) e `00022628` (`Goodneighbor`, worldspace `00054BD5`). Antes elas usavam marcadores da Commonwealth (`0014536B` Apartamentos Parkview e `001A5B66` Livraria Old Corner), o que exibia o nome do local errado e quebrava a escolha do alvo mais próximo dentro dessas cidades.
- Corrigidos os alvos/âncoras de `FFDiamondCity02` (alvo passou a ser a NPC Geneva), `MS07c` (âncora em Diamond City), `COMMacCreadyQuest` (âncora em Goodneighbor) e `BoSM01` (âncora em A Prydwen).
- Restauradas as 13 entradas removidas nas builds de teste, agora com alvo e âncora corrigidos:
  - `InstM01` (`Building a Better Crop`), `InstM02` (`Plugging a Leak`) e `InstM03` (`A House Divided`): o jogo inicia as missões por script (quests Inst301/Inst303/InstM03Starter), não por diálogo; os alvos são Isaac Karlin, Justin Ayo e Newton Oberly, no Instituto, com gate `institute`.
  - `FFGoodneighbor01` (`The Memory Den`): alvo Irma, em Goodneighbor. A missão é encerrada por `MQ104` (`Unlikely Valentine`) no estágio 50 e pode continuar aparecendo como disponível depois disso.
  - `InstKickOut` (`Banished from the Institute`): alvo o marcador d'O Instituto (`0002B7CC`), na Commonwealth.
  - `FFDiamondCity10` (`In Sheep's Clothing`): alvo Danny Sullivan, âncora Diamond City. Fica indisponível se o jogo terminar pelo Instituto.
  - `FFDiamondCity12` (`Brother Against Brother`), `MS07a` (`The Disappearing Act`), `MS07b` (`The Gilded Grasshopper`) e os cartazes repetíveis `FFDiamondCityWanted01`/`04`/`07`: âncora Diamond City; `MS07b` usa Faneuil Hall.
  - `DLC03Acadia_Institute` (`Forbidden Knowledge`): alvo o marcador `MoseleyInstituteMarker` (`000B26A0`), no Instituto (Sistemas Avançados), com gate `institute`. Antes o alvo era o NPC William Moseley, cuja única referência fica desabilitada em Far Harbor; por isso o marcador apontava para o Instituto sem apontar para ninguém lá dentro.
- `UQM_QuestTrackerScript` agora reconhece os worldspaces `DiamondCity` e `Goodneighbor` além de `Commonwealth`, `FarHarbor` e `NukaWorld`.
- O script controlador agora limpa objetivos antigos ao carregar um save quando o tamanho da lista de missões muda.
- Corrigida a limpeza de saves antigos: o save guarda os alvos (aliases) da versão do plugin que estava instalada. Quando a lista mudou de ordem, o rótulo novo aparecia em cima do alvo antigo (por exemplo, "Início: Refúgio 81" na Daisy em Goodneighbor e "Início: Restos do FMS Northern Star" nos Apartamentos Parkview). Agora o script compara uma revisão de dados guardada no global `UQM_DataRevision` (`03000813`, valor inicial `0`) com `DataRevision = 3` e, se forem diferentes, corrige cada alias na hora (`Clear()` + `ForceRefTo`) usando a lista `TargetRefs` gravada no VMAD do plugin. Os pontos ativos continuam mostrados e passam a apontar para o alvo certo; não é preciso mostrar de novo.
- Corrigido o alvo de `MS14` (`Confidence Man`): era o NPC base de Vadim Bobrov (`NPC_ 00002EFC`), que não é uma referência e não pode ser apontado pelo marcador. Agora usa a referência de Vadim no Dugout Inn (`ACHR 00002EFD`). A lista `TargetRefs` do script passou a usar o tipo `Form` para aceitar qualquer alvo.
- A quest controladora passou a usar o FormID `03000820` (antes `03000810`); o `form` do MCM foi atualizado para `UQM.esp|000820`. O save guarda os aliases preenchidos por quest, e o jogo ignorou a propriedade `TargetRefs` alterada no save antigo (aviso de tipo no log Papyrus). Com a quest nova, os aliases não têm preenchimento antigo e o jogo os preenche com os alvos atuais; o marcador preso em Desdemona sob o rótulo "Início: Goodneighbor" deixa de existir. A fita, o terminal e o global mantêm os FormIDs.
- `UQM_QuestTrackerScript` passou a ter um gatilho (pre-requisito) por quest: campos `requires`, `requires_stage` e `requires_not_stage` no JSON geram os arrays `PrereqQuests`, `PrereqStage` e `PrereqNotStage`. Uma quest so e sugerida quando o gatilho e atingido: `-1` exige a quest de gatilho concluida, `> 0` exige o estagio concluido, e `requires_not_stage > 0` bloqueia a partir desse estagio. Aplicado a `InstM01`/`InstM02`/`InstM03` (Inst301/Inst303 concluidos), `MS07`/`MS07a` (MQ104 concluido), `MS07c` (MQ202 concluido) e `FFGoodneighbor01` (bloqueada a partir do estagio 50 de MQ104). O script tambem passou a ignorar alvos NPC desabilitados (`IsDisabled()`), evitando pontos para NPCs que ainda nao foram liberados (ex.: Dr. Moseley em Far Harbor).
- Lista final com 114 missões (87 do jogo base + 27 DLCs: 23 de Far Harbor e 4 de Nuka-World), sem mudar o formato do plugin nem os FormIDs da quest, da fita e do terminal.
- `dist/UQM-1.0.1.zip` regerado e validado localmente (SHA-256 `cf03da04f3ddc01dbba63f2064063f0888f5dc88d4d06317cd3de5126e85bfe9`; `UQM.esp` 23.205 bytes, SHA-256 `685c67a43c16a4e539a2bbe80ed9a5a5f7b801dc0f6a916acdcbc25af5c041d9`); a release pública `1.0.0` permanece inalterada até a confirmação em jogo.

## 1.0.0

- Primeira versão pública para Fallout 4 runtime 1.11.240.
- Mostra objetivos neutros para uma lista curada de 114 missões finitas do jogo base e dos DLCs Far Harbor e Nuka-World, sem revelar o nome nem os detalhes das missões.
- Inclui a fita com menu de terminal nativo do Pip-Boy e controles opcionais pelo MCM.
- O plugin `UQM.esp` usa a flag ESPFE/ESL e FormIDs locais `0x810`–`0x812` (a 1.0.1 acrescenta o global `0x813`); requer `Fallout4.esm`, `DLCCoast.esm` e `DLCNukaWorld.esm`.
- O pacote `UQM-1.0.0.zip` contém o plugin, os scripts Papyrus compilados, a configuração do MCM, a licença MIT e a licença/atribuição CC BY-SA 4.0 dos dados.
- Os cabeçalhos dos scripts `.pex` são sanitizados no build, sem caminho local do código-fonte, usuário do Windows, nome do computador ou pasta temporária.
