# Gerar e instalar o UQM.esp

O plugin é gerado por `scripts/build_uqm_esp.py`; não é preciso montar registros no Creation Kit.

## 1. Compilar os scripts Papyrus

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File scripts\compile_papyrus.ps1
```

Gera em `build\Scripts`:

- `UQM_QuestTrackerScript.pex` (quest controladora);
- `UQM_PlayerAliasScript.pex` (alias do jogador);
- `UQM_HolotapeTerminalScript.pex` (ações do menu de terminal nativo).

## 2. Gerar o plugin

```bash
python scripts/build_uqm_esp.py --out build/UQM.esp
```

O `UQM.esp` contém:

- `QUST 03000810 UQM_QuestController`: quest Misc, Start Game Enabled, com 114 objetivos neutros com o nome localizado do local de início (índices 0..113), 114 aliases de alvo opcionais e reutilizáveis (IDs 1..114) e o alias do jogador (ID 0). Isso permite iniciar mesmo com alvos ausentes e reutilizar referências repetidas. O VMAD do script guarda `TargetQuests`, `CoordsX/Y/Z`, `QuestWorldspaces`, `FactionGate` e as três facções.
- `NOTE 03000811 UQM_Holotape`: holotape silencioso (`DNAM=3`) ligado pelo subregistro `SNAM` ao terminal `TERM 03000812 UQM_TerminalMain`. As opções nativas usam fragmentos Papyrus e a seleção padrão do jogo.
- `MCM\Config\UQM\config.json`: ações alternativas para revelar o próximo ponto, revelar até cinco, atualizar, diagnosticar e ocultar marcadores.

Masters: `Fallout4.esm`, `DLCCoast.esm`, `DLCNukaWorld.esm`.

## 3. Instalar

1. Copie `build\UQM.esp` para `<Fallout 4>\Data\UQM.esp`.
2. Copie os três `.pex` de `build\Scripts` para `<Fallout 4>\Data\Scripts\`.
3. Copie `MCM\Config\UQM\config.json` para `<Fallout 4>\Data\MCM\Config\UQM\config.json`.
4. Em `Plugins.txt`, deixe `*UQM.esp` depois de `DLCCoast.esm` e `DLCNukaWorld.esm`.

## 4. Ajustar alvos ou gates

Edite `target`/`gate` nas entradas de `data/quests_data.json` e `data/quests_data_dlc.json` (veja `DATA_SCHEMA.md`) e rode o gerador de novo. O plugin guarda as coordenadas aproximadas para escolher o alvo mais próximo; para `target.type=ref`, use o FormID de um REFR existente no jogo (por exemplo, o Map Marker vanilla do local). O mod não cria registros MapMarker.
