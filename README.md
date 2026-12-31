# Unstarted Quest Markers

**Download:** [UQM-1.0.0.zip](https://github.com/Lincoln16yyy/unstarted-quest-markers/releases/download/v1.0.0/UQM-1.0.0.zip) · [página da release 1.0.0](https://github.com/Lincoln16yyy/unstarted-quest-markers/releases/tag/v1.0.0)

**Versão 1.0.0** · Mod para Fallout 4 Next-Gen que mostra objetivos neutros para uma seleção curada de missões ainda não iniciadas. Os pontos não revelam o nome nem os detalhes das missões.

## O que faz

O mod adiciona a fita **Unstarted Quest Markers** ao Pip-Boy. Com ela, você pode revelar pontos de início de missões ainda não iniciadas (até cinco ativos), atualizar os pontos existentes, diagnosticar por que nenhum alvo está disponível ou ocultar todos os pontos. O objetivo aparece como **Ponto de Interesse** e some quando a missão real começa ou termina. Missões de Far Harbor e Nuka-World só são recomendadas quando você está no mapa do DLC correspondente.

O texto dentro do mod está em português. Há um pacote separado em inglês (`UQM-1.0.1-EN.zip`) com rótulos, terminal e MCM em inglês; as notificações do script ainda estão em português (pendente).

## Requisitos

- Fallout 4 runtime **1.11.240**.
- DLCs **Far Harbor** e **Nuka-World** ativos.
- Mod Configuration Menu (MCM) é opcional.

O arquivo `UQM.esp` é ESPFE/ESL; os FormIDs locais `0x810`–`0x812` estão na faixa de plugin leve.

## Instalação

Baixe [`UQM-1.0.0.zip`](https://github.com/Lincoln16yyy/unstarted-quest-markers/releases/download/v1.0.0/UQM-1.0.0.zip) e instale-o como mod pelo Vortex ou MO2. O ZIP já contém o plugin, scripts Papyrus compilados, configuração do MCM e licenças; não é necessário instalar Python ou Creation Kit. Ative `UQM.esp` e os dois DLCs no gerenciador de mods.

## Uso

Abra a fita **Unstarted Quest Markers** no Pip-Boy. Use mouse ou setas para escolher uma opção, clique ou Enter para ativá-la e o comando nativo de voltar para fechar.

- **Mostrar o próximo ponto**: revela uma missão elegível.
- **Mostrar até cinco pontos**: preenche as vagas disponíveis, até o limite de cinco.
- **Atualizar pontos ativos**: reavalia os pontos atuais.
- **Diagnosticar disponibilidade**: informa por que não há alvos elegíveis.
- **Ocultar todos os pontos**: remove os objetivos do mapa.

As buscas mostram avisos enquanto processam e quando terminam; aguarde o resultado antes de iniciar outra ação. O MCM opcional oferece os mesmos controles.

## Atualização

Feche o jogo, atualize o mesmo mod no Vortex/MO2 e confirme que há apenas uma cópia ativa de `UQM.esp`. Faça backup dos saves antes de atualizar.

## Desinstalação

Desative e remova o mod pelo Vortex/MO2. Para evitar dados de quest restantes no save, carregue um save criado antes da instalação do mod.

## Limitações conhecidas

- A lista é curada e contém 112 missões finitas; não inclui missões radiant, repetíveis, principais ou certas quests de ponteiro.
- O alvo pode ser um NPC ou uma referência vanilla. Em interiores, o jogo pode mostrar o marcador na entrada até você entrar.
- As coordenadas e o nome do local são aproximados; o mod não garante que todo alvo esteja exatamente no ponto onde a missão começa.
- Far Harbor e Nuka-World são obrigatórios porque são masters do plugin.

## Reportar erros

Abra uma issue em [Lincoln16yyy/unstarted-quest-markers](https://github.com/Lincoln16yyy/unstarted-quest-markers/issues) e inclua o runtime do jogo, o load order, os passos para reproduzir e, se disponível, o arquivo `Papyrus.0.log` de `Documentos\My Games\Fallout4\Logs\Script\`. Remova informações pessoais antes de anexar logs.

## Licenças

O código e a documentação estão sob MIT (`LICENSE`). A MIT **não cobre `data/`**; os dados são licenciados separadamente sob CC BY-SA 4.0 (`LICENSE-DATA`), com atribuição aos autores e artigos da Fallout Wiki indicados nesse arquivo.

## Para contribuidores

Instruções de compilação e geração do pacote estão em [`docs/CK_SETUP.md`](docs/CK_SETUP.md). O esquema e a curadoria dos dados estão em [`docs/DATA_SCHEMA.md`](docs/DATA_SCHEMA.md). O checklist de testes e as notas da versão estão em [`docs/TEST_CHECKLIST.md`](docs/TEST_CHECKLIST.md) e [`docs/RELEASE_NOTES_1.0.0.md`](docs/RELEASE_NOTES_1.0.0.md).
