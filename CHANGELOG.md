# Changelog

## 1.0.1 (em preparação, não publicado)

- Removidas da lista curada as missões `InstM01` (`Building a Better Crop`), `InstM02` (`Plugging a Leak`) e `InstM03` (`A House Divided`), que são iniciadas por scripts de outras quests e não por diálogo com os NPCs indicados; antes de começar, esses NPCs só têm falas genéricas.
- Removida `FFGoodneighbor01` (`The Memory Den`), que apontava para o marcador da Livraria Old Corner em vez da Irma e é encerrada permanentemente por `MQ104` (`Unlikely Valentine`) ao resgatar Nick Valentine.
- Removida `InstKickOut`, cujo alvo era apenas o Map Marker do Instituto (sem NPC ou item dentro) e que é iniciada automaticamente pela hostilidade ao Instituto.
- Removida `FFDiamondCity12` (`Brother Against Brother`), iniciada automaticamente por gatilho de proximidade no mercado de Diamond City, sem NPC ou item iniciador.
- Removidas `MS07a` (`The Disappearing Act`) e `MS07b` (`The Gilded Grasshopper`), iniciadas pela leitura de anotações/holotape na agência de detetives, e não por diálogo com um NPC.
- Removidas `FFDiamondCityWanted01`, `FFDiamondCityWanted04` e `FFDiamondCityWanted07`, quests repetíveis de cartazes de procurado.
- Removida `FFDiamondCity10` (`In Sheep's Clothing`), cujo alvo Danny Sullivan só oferece a missão em estágios muito tardios do jogo e cujo marcador apontava para Apartamentos Parkview.
- Removida `DLC03Acadia_Institute` (`Forbidden Knowledge`), cujo alvo Moseley fica desabilitado em Far Harbor e cujo marcador estava ancorado por engano no Instituto, na Commonwealth.
- Reancoradas todas as entradas de Diamond City e Goodneighbor para os marcadores e worldspaces corretos: `0001CAD5` (`Diamond City`, worldspace `00000F94`) e `00022628` (`Goodneighbor`, worldspace `00054BD5`). Antes elas usavam marcadores da Commonwealth (`0014536B` Apartamentos Parkview e `001A5B66` Livraria Old Corner), o que exibia o nome do local errado e quebrava a escolha do alvo mais próximo dentro dessas cidades.
- Corrigidos os alvos/âncoras de `FFDiamondCity02` (alvo passou a ser a NPC Geneva), `MS07c` (âncora em Diamond City), `COMMacCreadyQuest` (âncora em Goodneighbor) e `BoSM01` (âncora em A Prydwen).
- `UQM_QuestTrackerScript` agora reconhece os worldspaces `DiamondCity` e `Goodneighbor` além de `Commonwealth`, `FarHarbor` e `NukaWorld`.
- Lista final com 101 missões finitas (75 do jogo base + 26 DLCs: 22 de Far Harbor e 4 de Nuka-World), sem mudar o formato do plugin nem os FormIDs.
- O script controlador agora limpa objetivos antigos ao carregar um save quando o tamanho da lista de missões muda.
- `dist/UQM-1.0.1.zip` gerado e validado localmente; a release pública `1.0.0` permanece inalterada até a confirmação em jogo.

## 1.0.0

- Primeira versão pública para Fallout 4 runtime 1.11.240.
- Mostra objetivos neutros para uma lista curada de 114 missões finitas do jogo base e dos DLCs Far Harbor e Nuka-World, sem revelar o nome nem os detalhes das missões.
- Inclui a fita com menu de terminal nativo do Pip-Boy e controles opcionais pelo MCM.
- O plugin `UQM.esp` usa a flag ESPFE/ESL e FormIDs locais `0x810`–`0x812`; requer `Fallout4.esm`, `DLCCoast.esm` e `DLCNukaWorld.esm`.
- O pacote `UQM-1.0.0.zip` contém o plugin, os scripts Papyrus compilados, a configuração do MCM, a licença MIT e a licença/atribuição CC BY-SA 4.0 dos dados.
- Os cabeçalhos dos scripts `.pex` são sanitizados no build, sem caminho local do código-fonte, usuário do Windows, nome do computador ou pasta temporária.
