# Gerar o UQM.esp e o pacote de jogador

Este documento é para quem mantém o projeto. Jogadores instalam o ZIP pronto e não precisam de Python, Creation Kit ou compilação.

## Gerar a versão de distribuição

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File scripts\build_release.ps1
```

O script valida os dois arquivos de dados, gera o plugin, compila os scripts com o Papyrus Compiler do Creation Kit e cria `dist\UQM-1.0.0.zip`. Se uma validação, compilação ou verificação de arquivos falhar, ele encerra com erro e não substitui o ZIP anterior. A compilação sempre ocorre em uma pasta de trabalho nova; nenhum `.pex` antigo é reaproveitado.

Depois de compilar, `scripts\sanitize_pex.py` limpa o cabeçalho de cada `.pex`: o caminho do código-fonte fica só com o nome do arquivo `.psc`, e o usuário do Windows, o nome do computador e a pasta temporária são removidos. Antes de mover o ZIP para `dist`, o script verifica que esses dados não aparecem no pacote final.

O ZIP contém exatamente estes arquivos, sem arquivos de terceiros ou do jogo:

- `UQM.esp`
- `Scripts/UQM_QuestTrackerScript.pex`
- `Scripts/UQM_PlayerAliasScript.pex`
- `Scripts/UQM_HolotapeTerminalScript.pex`
- `MCM/Config/UQM/config.json`
- `LICENSE`
- `LICENSE-DATA`

Para outro local do jogo ou da saída:

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File scripts\build_release.ps1 `
  -GamePath "D:\Steam\steamapps\common\Fallout 4" `
  -OutputDirectory "D:\Releases"
```

O compilador também pode ser executado isoladamente:

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File scripts\compile_papyrus.ps1
```

Isso gera em `build\Scripts`:

- `UQM_QuestTrackerScript.pex` (quest controladora);
- `UQM_PlayerAliasScript.pex` (alias do jogador);
- `UQM_HolotapeTerminalScript.pex` (ações do menu de terminal nativo).

## Conteúdo do plugin

```bash
python scripts/build_uqm_esp.py --out build/UQM.esp
```

O `UQM.esp` contém:

- `QUST 03000830 UQM_QuestController`: quest Misc, Start Game Enabled, com 112 objetivos neutros com o nome localizado do local de início (índices 0..111), 112 aliases de alvo opcionais e reutilizáveis (IDs 1..112) e o alias do jogador (ID 0). Isso permite iniciar mesmo com alvos ausentes e reutilizar referências repetidas. O VMAD do script guarda `TargetQuests`, `TargetRefs` (alvo de cada quest; tipo `Form`, pois pode ser referência ou ator base), `CoordsX/Y/Z`, `QuestWorldspaces`, `FactionGate`, `PrereqQuests`, `PrereqStage`, `PrereqNotStage`, `PrereqRelease`, `InstKickOutQuest`, `PlayerInstituteKickedOut`, as três facções, `DataRevision` e o global `DataRevisionGlobal` (`GLOB 03000813 UQM_DataRevision`, valor inicial `0`). O cabeçalho `TES4` usa `next_object_id = 0x831`.
- `NOTE 03000811 UQM_Holotape`: holotape silencioso (`DNAM=3`) ligado pelo subregistro `SNAM` ao terminal `TERM 03000812 UQM_TerminalMain`. As opções nativas usam fragmentos Papyrus e a seleção padrão do jogo.

O arquivo `MCM\Config\UQM\config.json` (fora do plugin, dentro do ZIP) oferece ações alternativas para revelar o próximo ponto, revelar até cinco, atualizar, diagnosticar e ocultar marcadores.

Masters: `Fallout4.esm`, `DLCCoast.esm`, `DLCNukaWorld.esm`. O plugin usa a flag ESPFE/ESL; os FormIDs locais `0x811`–`0x813` e `0x820` estão na faixa compatível. A quest controladora usa `0x820` desde a build de teste da 1.0.1: o save guarda os aliases preenchidos por quest/FormID, então um FormID novo descarta os alvos antigos e o jogo preenche os aliases com os alvos atuais. Se a flag ou os FormIDs mudarem, valide o plugin e reteste no jogo antes da publicação.

## Verificação no FO4Edit antes de publicar

1. Abra `UQM.esp` com Fallout4.esm, DLCCoast.esm e DLCNukaWorld.esm carregados.
2. Confira `TERM 03000812 UQM_TerminalMain`: `ISIZ` deve ser 5, vir antes do primeiro `ITXT`, e o registro não deve conter `OBND`. O FO4Edit pode exibir um `OBND` zerado como placeholder de interface mesmo quando o subregistro não está gravado; confira no registro bruto (por exemplo, com um parser binário do `.esp`) se `OBND` realmente existe no arquivo.
3. Execute **Check for Errors** no `UQM.esp` e resolva qualquer erro antes de publicar.
4. Confirme que o cabeçalho está marcado como ESL/ESPFE e reteste a fita no jogo, incluindo mouse, setas, confirmar e voltar.

## Ajustar alvos ou gates

Edite `target`/`gate` nas entradas de `data/quests_data.json` e `data/quests_data_dlc.json` (veja `DATA_SCHEMA.md`) e rode o gerador de novo. O plugin guarda as coordenadas aproximadas para escolher o alvo mais próximo; para `target.type=ref`, use o FormID de um REFR existente no jogo (por exemplo, o Map Marker vanilla do local). O mod não cria registros MapMarker.
