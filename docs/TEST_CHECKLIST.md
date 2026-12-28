# Checklist de testes no jogo

Itens confirmados pelo mantenedor em 28/12/2026 na build 1.0.0 (ESPFE/ESL, FormIDs locais `0x810`–`0x812`) para o runtime 1.11.240.

- [x] O plugin `UQM.esp` aparece carregado como leve/ESL no Vortex/MO2 e o jogo inicia com ele ativo.
- [x] A fita Unstarted Quest Markers aparece no inventário do Pip-Boy.
- [x] Abrir a fita mostra imediatamente o menu nativo do terminal, sem áudio narrativo.
- [x] Mouse e setas movem a seleção; clique e Enter ativam a opção; voltar fecha a fita.
- [x] `Mostrar o próximo ponto` revela um objetivo com o nome localizado do local de início.
- [x] `Mostrar até cinco pontos` preenche as vagas disponíveis, até cinco; sem alvos elegíveis, a fita informa isso.
- [x] As buscas mostram aviso de início e de resultado; aguardar o resultado evita repetir uma busca em andamento.
- [x] `Ocultar todos os pontos` remove os objetivos do mapa.
- [x] O texto mostra o local de início e o marcador aponta para o NPC/referência ou entrada do interior correspondente.
- [x] Não aparece a mensagem de "Local descoberto".
- [x] Ao iniciar a missão real, o `Ponto de Interesse` some e fica o marcador nativo.
- [x] Quests de facção incompatível e NPC iniciador morto não aparecem.
- [x] Depois de salvar e carregar o save, os pontos revelados continuam corretos.
- [x] Com `VerboseLog = true`, `Papyrus.0.log` tem linhas `[UQM]` e nenhum erro relacionado ao mod.
- [x] Com o MCM instalado, os mesmos controles funcionam pelo MCM.
