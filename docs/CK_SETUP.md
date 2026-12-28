# Gerar e instalar o UQM.esp

O plugin é gerado por `scripts/build_uqm_esp.py`; não é preciso montar registros no Creation Kit.

## 1. Compilar os scripts Papyrus

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File scripts\compile_papyrus.ps1
```

Gera em `build\Scripts`:

- `UQM_QuestTrackerScript.pex` (quest controladora);
- `UQM_PlayerAliasScript.pex` (alias do jogador);
- `UQM_HolotapeScript.pex` (menu HAL7032 da fita).

## 2. Gerar o SWF e o plugin

Gere uma cópia do HAL7032 exclusiva para esta fita. A fonte embutida no original HAL7032 cobre apenas o glifo `M`; o patch usa Consolas e ativa o cursor nativo e a seleção por mouse nesta cópia, sem alterar o SWF compartilhado.

```powershell
python scripts\patch_hal7032_font.py --input "C:\caminho\para\HAL7032.swf" --output build\UQM_HAL7032.swf
```

Em seguida, gere o plugin:

```bash
python scripts/build_uqm_esp.py --out build/UQM.esp
```

O `UQM.esp` contém:

- `QUST 03000810 UQM_QuestController`: quest Misc, Start Game Enabled, com 114 objetivos neutros com o nome localizado do local de início (índices 0..113), 114 aliases de alvo opcionais e reutilizáveis (IDs 1..114) e o alias do jogador (ID 0). Isso permite iniciar mesmo com alvos ausentes e reutilizar referências repetidas. O VMAD do script guarda `TargetQuests`, `CoordsX/Y/Z`, `QuestWorldspaces`, `FactionGate` e as três facções.
- `NOTE 03000811 UQM_Holotape`: fita de programa (`DNAM=2`, `PNAM=UQM_HAL7032.swf`) com menu Pip-Boy; não tem subregistro `SNAM` de áudio.
- `MCM\Config\UQM\config.json`: ações alternativas para revelar o próximo ponto, revelar até cinco, atualizar, diagnosticar e ocultar marcadores.

Masters: `Fallout4.esm`, `DLCCoast.esm`, `DLCNukaWorld.esm`.

## 3. Instalar

1. Copie `build\UQM.esp` para `<Fallout 4>\Data\UQM.esp`.
2. Copie `build\UQM_HAL7032.swf` para `<Fallout 4>\Data\Programs\UQM_HAL7032.swf`.
3. Copie os três `.pex` de `build\Scripts` para `<Fallout 4>\Data\Scripts\`.
4. Copie `MCM\Config\UQM\config.json` para `<Fallout 4>\Data\MCM\Config\UQM\config.json`.
5. Em `Plugins.txt`, deixe `*UQM.esp` depois de `DLCCoast.esm` e `DLCNukaWorld.esm`.
6. Instale HAL7032; o menu da fita depende do framework e funciona no Pip-Boy.

## 4. Ajustar alvos ou gates

Edite `target`/`gate` nas entradas de `data/quests_data.json` e `data/quests_data_dlc.json` (veja `DATA_SCHEMA.md`) e rode o gerador de novo. O plugin não guarda coordenadas de MapMarkers: para quests com alvo `ref`, use o FormID de um REFR do jogo (ex.: o Map Marker do local).
