# Guia do Creation Kit — Unstarted Quest Markers

Passo a passo para transformar os fontes e o `data/quests_data.json` em um plugin `UQM.esp` funcional. Requer Fallout 4 Next-Gen (1.11.240) e Creation Kit atualizado.

## 1. Preparar os scripts

1. Compile os scripts pela linha de comando (usa o PapyrusCompiler que vem com o Creation Kit):

   ```powershell
   powershell -NoProfile -ExecutionPolicy Bypass -File scripts\compile_papyrus.ps1
   ```

   O resultado fica em `build\Scripts\`: `UQM_QuestTrackerScript.pex` e `UQM_PlayerAliasScript.pex`.
2. Copie os dois `.pex` para `Fallout 4/Data/Scripts/` (ou deixe o Vortex/gerenciador instalar a partir da pasta `build\`).
3. Alternativa: copie os `.psc` de `src/Scripts/Source/User/` para `Fallout 4/Data/Scripts/Source/User/` e compile pelo **Gameplay → Papyrus Script Manager** do Creation Kit.

> Não existe mais script de MCM: o MCM 1.11 usa `MCM/Config/UQM/config.json` (veja a seção 6).

## 2. Criar o Base Object do Map Marker neutro

Objetivo: todos os marcadores com o **mesmo nome genérico** e o **mesmo ícone neutro**.

1. No Object Window, vá em **World Objects → Static** (ou no formulário de Map Marker usado pelo jogo, na categoria de map markers) e duplique o Map Marker base.
2. EditorID: `UQM_NeutralMapMarker`.
3. Full Name: `Ponto de Interesse`. Não use nome de local.
4. Flags: deixe **Visible** (para aparecer no mapa do Pip-Boy). Não marque "Show All" sem testar.
5. Salve o Base Object. Ele será reutilizado por todas as referências.

> Dica de compatibilidade: com *FallUI - Map*, o ícone neutro do seu preset pode ser ajustado no lado do FallUI. O mod só precisa de um Map Marker comum com nome genérico.

## 3. Criar as Quests Controladoras

Crie uma quest para cada arquivo de dados. O limite é de 128 entradas por quest (arrays do Papyrus).

| Quest | Arquivo de dados | Entradas |
| --- | --- | --- |
| `UQM_QuestController` | `data/quests_data.json` (jogo base) | 87 |
| `UQM_QuestControllerDLC` | `data/quests_data_dlc.json` (Far Harbor + Nuka-World) | 27 |

Para cada quest:

1. No Object Window, em **Character → Quest**, crie uma nova quest:
   - EditorID: `UQM_QuestController` (ou `UQM_QuestControllerDLC`).
   - Nome: `Unstarted Quest Markers` (não aparece no Pip-Boy, pois a quest tem prioridade baixa e não é iniciada pelo jogador).
   - Marque **Start Game Enabled**.
   - Priority: `0` (ou deixe o padrão baixo).
   - Quest Type: `None`.
2. Abra a aba **Scripts**, clique em **Add**, escolha `UQM_QuestTrackerScript` e salve.
3. Preencha as propriedades do script (botão **Properties**):
   - `TargetQuests`: array com as quests do arquivo de dados correspondente, **na ordem do arquivo**.
   - `MapMarkers`: array com as referências de Map Marker, **na mesma ordem**.
   - `MCMEnabledGlobal`: aponte para o GlobalValue `UQM_MCM_Enabled` (criado na seção 6). Se não usar o MCM, deixe vazio.
   - `RefreshIntervalSeconds`: `20.0` (padrão).
   - `MinimumIntervalSeconds`: `5.0`.
   - `VerboseLog`: `false` na versão final; `true` para depurar.
   - Não preencha `MarkersEnabled`; o valor inicial é `true` e o MCM controla depois.

> **Ordem importa.** `TargetQuests[i]` controla `MapMarkers[i]`. Confira a contagem dos dois arrays: o script registra erro no log se os tamanhos forem diferentes.
>
> Para o controller de DLC: preencha `TargetQuests` com quests de `DLCCoast.esm`/`DLCNukaWorld.esm`. Se o jogador não tiver os DLCs, essas quests não existem no load order e o preenchimento falha; nesse caso deixe `UQM_QuestControllerDLC` sem Start Game Enabled ou distribua uma variante sem o controller de DLC.

## 4. Criar o Alias do Jogador

O evento `OnPlayerLoadGame` não chega a scripts de Quest; ele é entregue a scripts de `ReferenceAlias` do jogador.

1. Na quest `UQM_QuestController` (e repita na `UQM_QuestControllerDLC`), aba **Quest Aliases**, adicione um alias:
   - Name: `PlayerRef`.
   - Fill Type: **Specific Reference** → `PlayerRef` (FormID `00000014`).
   - Deixe "Optional" desmarcado.
2. No alias, adicione o script `UQM_PlayerAliasScript`.
3. Salve a quest.

## 5. Posicionar os Map Markers neutros

Para cada entrada do arquivo de dados (jogo base e DLC):

1. Vá até o local de início indicado em `start_location` (use `start_cell` e `approx_coords` quando estiverem preenchidos).
2. Coloque uma referência de `UQM_NeutralMapMarker` no mundo, exatamente na ordem da lista `TargetQuests`.
3. Na referência:
   - Marque **Initially Disabled**. Isso é obrigatório: o script só deve ligar o marcador quando a quest ainda não começou.
   - Nome de exibição: deixe o do Base Object (`Ponto de Interesse`). Não dê nome específico.
   - Ao colocar, dê um EditorID previsível, ex.: `UQM_Marker_001_DN015`, para achar cada referência depois.
4. Salve o plugin como `UQM.esp`.

Se a ordem de colocação mudar, atualize os arrays na quest controladora. Uma forma segura de conferência é clicar em cada referência e anotar o FormID (prefira os FormIDs de 6 dígitos do próprio plugin, ex.: `xx000800`).

## 6. MCM 1.11 (opcional)

O MCM 1.11 instalado com o Next-Gen usa menus em JSON (sem `MCMExtended`). O menu do mod esta em `MCM/Config/UQM/config.json`.

1. No plugin `UQM.esp`, crie um GlobalValue:
   - EditorID: `UQM_MCM_Enabled`.
   - Tipo: `short`.
   - Valor inicial: `1`.
2. Preencha `MCMEnabledGlobal` nas duas quests controladoras (`UQM_QuestController` e `UQM_QuestControllerDLC`) com esse GlobalValue. Com isso o toggle do MCM vale para o jogo base e para os DLCs.
3. Descubra os FormIDs reais (no xEdit ou no CK) de:
   - quest `UQM_QuestController` → usado em `form` no `config.json`;
   - GlobalValue `UQM_MCM_Enabled` → usado em `sourceForm` no `config.json`.
4. Abra `MCM/Config/UQM/config.json` e troque os exemplos `UQM.esp|000800` e `UQM.esp|000801` pelos FormIDs reais.
5. Copie `MCM/Config/UQM/` para `Fallout 4/Data/MCM/Config/UQM/`.

O switcher grava no GlobalValue e chama `OnMCMSettingChanged()` na quest controladora; o botao chama `ForceRefresh()`. Os dois controllers leem o GlobalValue a cada refresh.

> O `config.json` foi conferido apenas como JSON valido e comparado com configs de outros mods instalados; ele ainda nao foi carregado dentro do jogo.

## 7. Empacotar e testar

Estrutura de instalação (ou de arquivo para o gerenciador de mods):

```
Data/
├─ UQM.esp
├─ Scripts/
│  ├─ UQM_QuestTrackerScript.pex
│  ├─ UQM_PlayerAliasScript.pex
│  └─ Source/User/*.psc           (opcional no pacote final)
└─ MCM/
   └─ Config/UQM/config.json
```

Testes recomendados:

1. Inicie um jogo novo ou carregue um save antes de `Cambridge Polymer Labs` (`DN015`) e abra o mapa: deve existir um `Ponto de Interesse` na Cambridge Polymer Labs.
2. Entre no prédio e fale com Molly para iniciar a quest: o marcador neutro deve sumir e o marcador nativo deve aparecer.
3. Complete a quest e confirme que o marcador neutro não volta.
4. Salve, volte ao menu principal e carregue o save: o estado deve continuar correto (testa `OnPlayerLoadGame`).
5. No MCM, desligue o toggle e confirme que todos os marcadores somem; religue e confirme que os das quests ainda não iniciadas voltam.
6. Use o botão do MCM para forçar a atualização sem esperar o timer.
7. Ative `VerboseLog = true` e verifique no `papyrus.0.log` as linhas `[UQM] Refresh: visiveis=... ocultos=...`.

## Solução de problemas

| Sintoma | Causa provável |
| --- | --- |
| Nenhum marcador aparece | Contagem/tamanho dos arrays errada; marcador sem flag Visible; marcador não marcado como Initially Disabled e desligado por engano; quest controladora sem Start Game Enabled. |
| Marcador não some ao iniciar a quest | Quest errada no array ou Fora de ordem; a referência pode ser de outro marcador; veja o log `[UQM] Refresh`. |
| Marcador volta depois de concluído | `IsCompleted()` pode não ser verdadeiro em quests com fim alternativo; trate manualmente em `RefreshMarkers()` ou remova a entrada. |
| Scripts não compilam | Rode `scripts\compile_papyrus.ps1` (extrai os fontes base de `Base.zip` e usa o `.flg` do CK). Confira o caminho do jogo com `-GamePath`. |
| MCM não aparece ou não acha o form | Os FormIDs de exemplo `000800`/`000801` no `config.json` ainda não foram trocados pelos reais do `UQM.esp`. |
| Marcador com nome específico | Base Object ou referência foi renomeado. Use só `Ponto de Interesse`. |

## Observações técnicas

- Papyrus não aceita `ObjectReference` nem `Quest` dentro de um struct; por isso o script usa arrays paralelos em vez de `QuestEntry`.
- Arrays de script do Papyrus têm limite de 128 elementos. Por isso existem duas quests controladoras (87 + 27 entradas). Se algum arquivo passar de 128, crie uma terceira quest com o mesmo script.
- `StartTimer` usa tempo real e dispara uma única vez por chamada; o script reagenda no `OnTimer`. Um intervalo de 15–30 s evita custo de CPU e conflitos com mods pesados como Sim Settlements 2.
- O script faz `IsRunning()`/`IsCompleted()` em todas as entradas a cada ciclo; com menos de 128 entradas o custo é irrelevante.
