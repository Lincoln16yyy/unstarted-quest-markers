#!/usr/bin/env python3
"""Confere data/quests_data*.json contra um dump de quests gerado pelo FO4Edit.

Uso:
    python scripts/xedit/verify_against_dump.py caminho/para/dump_quests.tsv

O dump e gerado pelo script `scripts/xedit/DumpQuests.pas` (modo script do xEdit).
Para cada entrada do JSON, verifica se existe um registro QUST com o mesmo
FormID local + plugin e se o EditorID coincide. Tambem acusa quest marcada como
radiant no JSON. Codigo de saida 0 = tudo confere, 1 = ha divergencias.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
ARQUIVOS = ("quests_data.json", "quests_data_dlc.json")


def carregar_dump(caminho: Path) -> dict[tuple[str, str], tuple[str, str, str]]:
    rows: dict[tuple[str, str], tuple[str, str, str]] = {}
    with caminho.open("r", encoding="utf-8", errors="replace") as fh:
        fh.readline()  # cabecalho
        for line in fh:
            parts = line.rstrip("\n").split("\t")
            if len(parts) < 5:
                parts += [""] * (5 - len(parts))
            form_id, editor_id, name, flags, plugin = parts[:5]
            # O dump traz o indice de load (ex.: 01036763); o FormID local sao os 6 ultimos digitos.
            local_id = form_id.upper()[-6:].zfill(6)
            if form_id:
                rows[(local_id, plugin.lower())] = (editor_id, name, flags)
    return rows


def main(argv: list[str]) -> int:
    if len(argv) != 2:
        print(__doc__)
        return 2
    dump_path = Path(argv[1])
    if not dump_path.is_file():
        print(f"[ERRO] dump nao encontrado: {dump_path}", file=sys.stderr)
        return 2

    rows = carregar_dump(dump_path)
    print(f"dump: {len(rows)} quests")

    total_problemas = 0
    for fname in ARQUIVOS:
        data = json.loads((REPO / "data" / fname).read_text(encoding="utf-8"))
        ok = 0
        problemas: list[str] = []
        for q in data["quests"]:
            key = (str(q["form_id"]).upper()[-6:].zfill(6), q["plugin"].lower())
            if key not in rows:
                problemas.append(f"NAO ENCONTRADA: {q['editor_id']} {q['form_id']} {q['plugin']} ({q.get('name', '')})")
                continue
            edid, _name, flags = rows[key]
            if edid != q["editor_id"]:
                problemas.append(
                    f"EDITORID DIFERENTE: {q.get('name', '')}: json={q['editor_id']} xedit={edid} ({q['form_id']} {q['plugin']})"
                )
            if q.get("is_radiant") is True:
                problemas.append(f"RADIANT NO JSON: {q['editor_id']} {q.get('name', '')}")
            ok += 1
        total_problemas += len(problemas)
        print(f"\n{fname}: {ok}/{len(data['quests'])} conferem")
        for p in problemas:
            print("  " + p)

    return 0 if total_problemas == 0 else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
