# Verificação da revisão — 30/12/2026 (branch `review-items`)

## Itens 5 a 10

### 5. Pré-requisitos
- Conferido no dump do FO4Edit (`tools/uqm/dump_quests.tsv`): 84/84 entradas base e 27/27 DLC têm FormID + EditorID correspondentes.
- A lista completa das 111 missões está em `docs/PREREQ_AUDIT.md`.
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
- `README.md`, `docs/DATA_SCHEMA.md` e `CHANGELOG.md` atualizados para 111 missões e para a revisão.
- Auditoria criada em `docs/PREREQ_AUDIT.md`.
- Simplificação adicional: **pendente**.

## O que precisa ser testado em jogo
- Marcador do Instituto não aparece antes do banimento.
- Marcadores do Kells ficam ocultos durante `BoS304` (`Ad Victoriam`, estágio 10), quando `BoS302B` (`Tactical Thinking`) é iniciada.
- Save antigo migra com `DataRevision = 12`; a quest controladora nova (`03000830`) força o preenchimento de todos os aliases, inclusive NPCs.
- Diagnóstico mostra contagens de pré-requisito e NPC desabilitado.
- ZIP em inglês instala e mostra MCM/terminal em inglês.
