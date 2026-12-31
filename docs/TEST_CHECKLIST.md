# Checklist de testes no jogo

Nenhum item foi confirmado na build 1.0.0 com ESL/ESPFE (`UQM.esp` com flag `0x200` e `ISIZ`). A última sessão registrada no jogo (`Papyrus.0.log` e saves) foi anterior à instalação do plugin com ESL, então os testes precisam ser refeitos nesta build e marcados individualmente pelo mantenedor.

- [ ] O plugin `UQM.esp` aparece carregado como leve/ESL no Vortex/MO2 e o jogo inicia com ele ativo.
- [ ] A fita Unstarted Quest Markers aparece no inventário do Pip-Boy.
- [ ] Abrir a fita mostra imediatamente o menu nativo do terminal, sem áudio narrativo.
- [ ] Mouse e setas movem a seleção; clique e Enter ativam a opção; voltar fecha a fita.
- [ ] `Mostrar o próximo ponto` revela um objetivo com o nome localizado do local de início.
- [ ] `Mostrar até cinco pontos` preenche as vagas disponíveis, até cinco; sem alvos elegíveis, a fita informa isso.
- [ ] As buscas mostram aviso de início e de resultado; aguardar o resultado evita repetir uma busca em andamento.
- [ ] `Ocultar todos os pontos` remove os objetivos do mapa.
- [ ] O texto mostra o local de início e o marcador aponta para o NPC/referência ou entrada do interior correspondente.
- [ ] Não aparece a mensagem de "Local descoberto".
- [ ] Ao iniciar a missão real, o `Ponto de Interesse` some e fica o marcador nativo.
- [ ] Quests de facção incompatível e NPC iniciador morto não aparecem.
- [ ] No Commonwealth, missões de Far Harbor e Nuka-World não são recomendadas; dentro do mapa de cada DLC, elas voltam a ser elegíveis.
- [ ] Depois de salvar e carregar o save, os pontos revelados continuam corretos.
- [ ] Com `VerboseLog = true`, `Papyrus.0.log` tem linhas `[UQM]` e nenhum erro relacionado ao mod.
- [ ] Com o MCM instalado, os mesmos controles funcionam pelo MCM.
