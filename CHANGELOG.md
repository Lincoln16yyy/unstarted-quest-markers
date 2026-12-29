# Changelog

## 1.0.1 (em preparação, não publicado)

- Removidas da lista curada as missões `InstM01` (`Building a Better Crop`), `InstM02` (`Plugging a Leak`) e `InstM03` (`A House Divided`), que são iniciadas por scripts de outras quests e não por diálogo com os NPCs indicados; antes de começar, esses NPCs só têm falas genéricas.
- Removida `FFGoodneighbor01` (`The Memory Den`), que apontava para o marcador da Livraria Old Corner em vez da Irma e é encerrada permanentemente por `MQ104` (`Unlikely Valentine`) ao resgatar Nick Valentine.
- Lista reduzida de 114 para 110 missões finitas (83 do jogo base + 27 DLCs), sem mudar o formato do plugin nem os FormIDs.
- O script controlador agora limpa objetivos antigos ao carregar um save quando o tamanho da lista de missões muda.
- `dist/UQM-1.0.1.zip` gerado e validado localmente; a release pública `1.0.0` permanece inalterada até a confirmação em jogo.

## 1.0.0

- Primeira versão pública para Fallout 4 runtime 1.11.240.
- Mostra objetivos neutros para uma lista curada de 114 missões finitas do jogo base e dos DLCs Far Harbor e Nuka-World, sem revelar o nome nem os detalhes das missões.
- Inclui a fita com menu de terminal nativo do Pip-Boy e controles opcionais pelo MCM.
- O plugin `UQM.esp` usa a flag ESPFE/ESL e FormIDs locais `0x810`–`0x812`; requer `Fallout4.esm`, `DLCCoast.esm` e `DLCNukaWorld.esm`.
- O pacote `UQM-1.0.0.zip` contém o plugin, os scripts Papyrus compilados, a configuração do MCM, a licença MIT e a licença/atribuição CC BY-SA 4.0 dos dados.
- Os cabeçalhos dos scripts `.pex` são sanitizados no build, sem caminho local do código-fonte, usuário do Windows, nome do computador ou pasta temporária.
