# Unstarted Quest Markers 1.0.0 — notas de versão

Publicado em 28 de dezembro de 2026. O arquivo `UQM-1.0.0.zip` da release foi substituído em 28/12/2026 pela build com os cabeçalhos `.pex` sanitizados.

## Destaques

- Primeira versão pública para Fallout 4 Next-Gen (runtime 1.11.240).
- Objetivos neutros para uma lista curada de 114 missões finitas do jogo base, Far Harbor e Nuka-World, sem revelar o nome nem os detalhes das missões.
- Fita **Unstarted Quest Markers** com menu nativo de terminal no Pip-Boy: revelar o próximo ponto, revelar até cinco pontos, atualizar pontos ativos, diagnosticar disponibilidade e ocultar todos os pontos.
- Controles opcionais pelo Mod Configuration Menu.
- Textos do mod em português.

## Requisitos

- Fallout 4 runtime **1.11.240**.
- DLCs **Far Harbor** e **Nuka-World** ativos.
- Mod Configuration Menu (opcional).

## Instalação

1. Baixe `UQM-1.0.0.zip`.
2. Instale o ZIP pelo Vortex ou MO2.
3. Ative `UQM.esp` e confirme que `Fallout4.esm`, `DLCCoast.esm` e `DLCNukaWorld.esm` estão ativos.

O pacote já contém o plugin, os scripts Papyrus compilados, a configuração do MCM e as licenças. Python e Creation Kit não são necessários para jogar.

## Mudanças técnicas

- `UQM.esp` agora é marcado como ESPFE/ESL (`TES4` flag `0x200`); os FormIDs locais `0x810`–`0x812` estão na faixa permitida para plugins leves.
- O registro `TERM 03000812 UQM_TerminalMain` grava `ISIZ` com valor 5 antes do primeiro `ITXT` e não contém o subregistro `OBND` nos bytes do plugin.
- Os cabeçalhos dos scripts `.pex` são sanitizados no build: o caminho do código-fonte fica apenas com o nome do arquivo `.psc`, e o usuário do Windows, o nome do computador e a pasta temporária não são gravados no pacote.
- O pacote `UQM-1.0.0.zip` contém exatamente sete arquivos: `UQM.esp`, `Scripts/UQM_QuestTrackerScript.pex`, `Scripts/UQM_PlayerAliasScript.pex`, `Scripts/UQM_HolotapeTerminalScript.pex`, `MCM/Config/UQM/config.json`, `LICENSE` e `LICENSE-DATA`.

## Verificação

- A build final com PEX sanitizado passou nas validações automatizadas de dados, estrutura do plugin, conteúdo do ZIP e ausência de dados do PC nos `.pex`.
- Os testes em jogo da build 1.0.0 com ESPFE/ESL e `ISIZ` ainda não foram confirmados nesta versão; todos os itens de `docs/TEST_CHECKLIST.md` estão desmarcados e devem ser confirmados individualmente após o reteste.

## Licenças

- Código e documentação: MIT (`LICENSE`), que não cobre `data/`.
- Dados de missões em `data/`: CC BY-SA 4.0 (`LICENSE-DATA`), com atribuição aos autores e artigos da Fallout Wiki.
