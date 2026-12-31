# Verificação da revisão — 30/12/2026 (branch `fix-instkickout-0831`)

## Itens 5 a 10

### 5. Pré-requisitos
- Conferido no dump do FO4Edit (`tools/uqm/dump_quests.tsv`): 84/84 entradas do primeiro arquivo e 28/28 do segundo têm FormID + EditorID correspondentes.
- A lista completa das 112 missões está em `docs/PREREQ_AUDIT.md`.
- `InstKickOut` restaurada no índice 111; estágios confirmados no registro `QUST 0016D036`: 0, 10, 20, 100 e 200; global `PlayerInstitute_KickedOut` = `000C9B0D`.
- Status: as regras existentes foram mantidas; a confirmação de cada condição de diálogo/script no FO4Edit ficou marcada como **pendente**.
- Suporte a várias condições simultâneas: **pendente**.

### 6. Alvos
- FormIDs das quests conferidos contra o dump do FO4Edit.
- Alvos de NPC (`Sheng Kawolski`, `Kells`, `Isaac Karlin`, `Justin Ayo`, `Newton Oberly`) e referências internas: confirmação individual no FO4Edit **pendente**.
- Kells continua usando o marcador de local `A Prydwen` (`00090E59`).
- Instituto continua usando as referências colocadas `00061C36`, `00061C37` e `00061C3B`.

### 7. Dicas
- Dicas atuais em pt/en foram mantidas.
- Revisão para citar terminal/item/sala exata em todas as missões: **pendente**.

### 8. Inglês completo
- `MCM/Config/UQM/config_en.json` criado.
- Build `--lang en` já gera `UQM_EN.esp` com rótulos e terminal em inglês.
- `scripts/build_release.ps1` aceita `-Lang en` e gera `UQM-<versão>-EN.zip` com o MCM em inglês.
- Notificações do script Papyrus ainda estão em português: **pendente**.

### 9. FFDiamondCityWanted
- Nenhuma missão foi removida.
- Status “repetível” dos cartazes `FFDiamondCityWanted01/04/07` não foi confirmado no FO4Edit: **pendente**.

### 10. Documentos e simplificação
- `README.md`, `docs/DATA_SCHEMA.md` e `CHANGELOG.md` atualizados para 112 missões e para a revisão.
- Auditoria criada em `docs/PREREQ_AUDIT.md`.
- Simplificação adicional: **pendente**.

## O que precisa ser testado em jogo
- Marcador do Instituto aparece só depois do banimento e some quando a quest é concluída.
- Marcadores do Kells ficam ocultos enquanto `BoS302B` (`Tactical Thinking`) estiver rodando (inclusive antes de falar com Kells) e voltam quando `BoS302B` é concluída. Em save antigo, o script também bloqueia pela quest de liberação (`requires_release = BoS302B`) mesmo que o gatilho gravado seja `BoS304`.
- Save que já usa a quest `03000830` mantém as 111 posições antigas e ganha o alias novo no índice 111; `DataRevision = 13` roda a migração.
- Diagnóstico mostra contagens de pré-requisito e NPC desabilitado.
- `DLC03Acadia_Institute` não aparece mais na lista de recomendações; o marcador do Dr. Moseley não deve mais levar a um lugar vazio. A quest continua no jogo e começa normalmente por script.
- `FFDiamondCity10` também não aparece mais na lista de recomendações; o marcador não deve mais apontar para o Danny Sullivan guarda do portão. A quest continua no jogo e começa normalmente no fim de jogo.
- `FFDiamondCity09` também não aparece mais na lista de recomendações; o marcador não deve mais apontar para a Miss Edna antes da missão. A quest continua no jogo e é iniciada pelo Story Manager quando as condições são cumpridas.
- ZIP em inglês instala e mostra MCM/terminal em inglês.
