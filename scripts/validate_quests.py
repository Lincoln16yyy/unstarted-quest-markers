#!/usr/bin/env python3
"""Valida o arquivo de dados do Unstarted Quest Markers.

Uso:
    python scripts/validate_quests.py data/quests_data.json
    python scripts/validate_quests.py data/quests_data.csv

Regras verificadas:
  * JSON (objeto com chave "quests" ou lista no topo) ou CSV com cabecalho.
  * Campos obrigatorios: editor_id, form_id, plugin, is_radiant.
  * form_id em hexadecimal (ate 8 digitos), normalizado para 8 maiusculos.
  * plugin em PLUGINS_PERMITIDOS.
  * is_radiant deve ser false. Qualquer quest marcada como radiant e ERRO
    (a build final nao pode conter quests radiant/repetiveis).
  * Duplicata = mesmo (form_id normalizado + plugin). Sempre ERRO.
  * Mesmo editor_id + plugin com FormIDs diferentes = AVISO (variantes
    legitimas, como as 6 "Message in a Bottle").
  * approx_coords, quando presente, deve ser null ou {x, y, z} numericos.
  * Mais de MAX_ENTRIES entradas = ERRO (limite de array do Papyrus).
    Os dois arquivos de dados alimentam a mesma quest controladora.

Codigos de saida: 0 = sem erros, 1 = erros de validacao, 2 = falha de leitura.
"""

from __future__ import annotations

import argparse
import csv
import json
import re
import sys
from pathlib import Path
from typing import Any

PLUGINS_PERMITIDOS = {
    "Fallout4.esm",
    "DLCRobot.esm",
    "DLCCoast.esm",
    "DLCNukaWorld.esm",
}

EDITOR_ID_RE = re.compile(r"^[A-Za-z0-9_\-]+$")
FORM_ID_RE = re.compile(r"^[0-9A-Fa-f]{1,8}$")

TIPOS_PERMITIDOS = {"side", "misc", "main"}
CATEGORIAS_PERMITIDAS = {
    "secondary",
    "faction_minutemen",
    "faction_bos",
    "faction_railroad",
    "faction_institute",
    "companion",
    "miscellaneous",
    "unmarked",
    "dlc",
    "dlc_farharbor",
    "dlc_nukaworld",
    "dlc_automatron",
}

# Arrays de script do Papyrus suportam no maximo 128 elementos; o build limita a
# 127 porque o alias do jogador ocupa uma vaga a mais (player + n alvos).
MAX_ENTRIES = 127

CAMPOS_OBRIGATORIOS = ("editor_id", "form_id", "plugin", "is_radiant")


class Resultado:
    def __init__(self) -> None:
        self.erros: list[str] = []
        self.avisos: list[str] = []
        self.total = 0
        self.por_plugin: dict[str, int] = {}

    def erro(self, msg: str) -> None:
        self.erros.append(msg)

    def aviso(self, msg: str) -> None:
        self.avisos.append(msg)


def carregar_json(caminho: Path, res: Resultado) -> list[dict[str, Any]]:
    try:
        bruto = json.loads(caminho.read_text(encoding="utf-8-sig"))
    except (OSError, json.JSONDecodeError) as exc:
        res.erro(f"nao foi possivel ler o JSON: {exc}")
        return []

    if isinstance(bruto, dict):
        if "quests" not in bruto:
            res.erro('JSON sem a chave "quests".')
            return []
        bruto = bruto["quests"]

    if not isinstance(bruto, list):
        res.erro('A chave "quests" deve conter uma lista.')
        return []

    entradas: list[dict[str, Any]] = []
    for i, item in enumerate(bruto):
        if not isinstance(item, dict):
            res.erro(f"entrada #{i + 1}: deve ser um objeto JSON.")
            continue
        entradas.append(item)
    return entradas


def _csv_bool(valor: str) -> Any:
    """Converte texto de CSV em bool para o campo is_radiant."""
    normal = valor.strip().lower()
    if normal == "true":
        return True
    if normal == "false":
        return False
    return valor  # deixa o valor invalido para a validacao acusar


def carregar_csv(caminho: Path, res: Resultado) -> list[dict[str, Any]]:
    try:
        with caminho.open("r", encoding="utf-8-sig", newline="") as fh:
            leitor = csv.DictReader(fh)
            if leitor.fieldnames is None:
                res.erro("CSV vazio ou sem cabecalho.")
                return []
            entradas: list[dict[str, Any]] = []
            for linha in leitor:
                item: dict[str, Any] = {}
                for chave, valor in linha.items():
                    if chave is None:
                        continue
                    chave = chave.strip()
                    if isinstance(valor, str):
                        valor = valor.strip()
                    if chave == "is_radiant" and isinstance(valor, str):
                        item[chave] = _csv_bool(valor)
                    elif chave == "enabled_by_default" and isinstance(valor, str):
                        item[chave] = _csv_bool(valor) if valor else True
                    elif valor == "":
                        item[chave] = None
                    else:
                        item[chave] = valor
                entradas.append(item)
            return entradas
    except OSError as exc:
        res.erro(f"nao foi possivel ler o CSV: {exc}")
        return []


def validar_entrada(i: int, item: dict[str, Any], res: Resultado) -> tuple[str, str, str] | None:
    """Valida uma entrada. Devolve (form_id_norm, plugin, editor_id) ou None."""
    prefixo = f"entrada #{i + 1}"

    for campo in CAMPOS_OBRIGATORIOS:
        if campo not in item or item[campo] is None or item[campo] == "":
            res.erro(f"{prefixo}: campo obrigatorio ausente ou vazio: {campo}")
            return None

    editor_id = str(item["editor_id"]).strip()
    form_id = str(item["form_id"]).strip()
    plugin = str(item["plugin"]).strip()
    is_radiant = item["is_radiant"]

    prefixo = f"entrada #{i + 1} ({editor_id} {form_id})"

    if not EDITOR_ID_RE.match(editor_id):
        res.erro(f"{prefixo}: editor_id invalido: {editor_id!r}")
    if not isinstance(is_radiant, bool):
        res.erro(f"{prefixo}: is_radiant deve ser true/false (booleano), recebido {is_radiant!r}")
    elif is_radiant:
        res.erro(f"{prefixo}: quest marcada como radiant/repetivel; remova da build final")
    if plugin not in PLUGINS_PERMITIDOS:
        res.erro(f"{prefixo}: plugin nao permitido: {plugin!r}")
    if not FORM_ID_RE.match(form_id):
        res.erro(f"{prefixo}: form_id deve ser hexadecimal com ate 8 digitos: {form_id!r}")
        return None

    form_norm = form_id.upper().zfill(8)

    if "type" in item and item["type"] is not None and str(item["type"]) not in TIPOS_PERMITIDOS:
        res.erro(f"{prefixo}: type invalido: {item['type']!r}")
    if "category" in item and item["category"] is not None and str(item["category"]) not in CATEGORIAS_PERMITIDAS:
        res.erro(f"{prefixo}: category invalida: {item['category']!r}")
    if "enabled_by_default" in item and item["enabled_by_default"] is not None:
        if not isinstance(item["enabled_by_default"], bool):
            res.erro(f"{prefixo}: enabled_by_default deve ser booleano")
    if "approx_coords" in item and item["approx_coords"] is not None:
        coords = item["approx_coords"]
        ok = isinstance(coords, dict) and all(
            isinstance(coords.get(eixo), (int, float)) and not isinstance(coords.get(eixo), bool)
            for eixo in ("x", "y", "z")
        )
        if not ok:
            res.erro(f"{prefixo}: approx_coords deve ser null ou {{'x': num, 'y': num, 'z': num}}")

    # Consistencia de localizacao: hint e hint_en devem aparecer juntos.
    tem_hint = bool(item.get("hint"))
    tem_hint_en = bool(item.get("hint_en"))
    if tem_hint != tem_hint_en:
        res.aviso(
            f"{prefixo}: hint e hint_en devem ser ambos presentes ou ausentes "
            f"(hint={tem_hint}, hint_en={tem_hint_en})"
        )

    return form_norm, plugin, editor_id


def validar(entradas: list[dict[str, Any]], res: Resultado) -> None:
    res.total = len(entradas)

    if res.total > MAX_ENTRIES:
        res.erro(
            f"{res.total} entradas excedem o limite de {MAX_ENTRIES} arrays do Papyrus; "
            "divida a lista em mais de uma quest controladora."
        )

    vistos_form: dict[tuple[str, str], int] = {}
    vistos_editor: dict[tuple[str, str], tuple[str, int]] = {}

    for i, item in enumerate(entradas):
        chave = validar_entrada(i, item, res)
        if chave is None:
            continue
        form_norm, plugin, editor_id = chave

        res.por_plugin[plugin] = res.por_plugin.get(plugin, 0) + 1

        chave_form = (plugin, form_norm)
        if chave_form in vistos_form:
            res.erro(
                f"entrada #{i + 1}: duplicata de form_id {form_norm} em {plugin} "
                f"(ja usada na entrada #{vistos_form[chave_form]})"
            )
        else:
            vistos_form[chave_form] = i + 1

        chave_editor = (plugin, editor_id.lower())
        if chave_editor in vistos_editor:
            outro_form, outra_linha = vistos_editor[chave_editor]
            if outro_form != form_norm:
                res.aviso(
                    f"entrada #{i + 1}: editor_id {editor_id} repetido em {plugin} com "
                    f"FormID diferente ({outro_form} na entrada #{outra_linha}); variantes sao permitidas"
                )
        else:
            vistos_editor[chave_editor] = (form_norm, i + 1)


def imprimir_relatorio(caminho: Path, res: Resultado) -> None:
    print(f"Arquivo: {caminho}")
    print(f"Entradas analisadas: {res.total}")
    if res.por_plugin:
        detalhe = ", ".join(f"{k}={v}" for k, v in sorted(res.por_plugin.items()))
        print(f"Por plugin: {detalhe}")
    print(f"Erros: {len(res.erros)} | Avisos: {len(res.avisos)}")

    for aviso in res.avisos:
        print(f"  [AVISO] {aviso}")
    for erro in res.erros:
        print(f"  [ERRO]  {erro}")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Valida quests_data.json ou quests_data.csv do Unstarted Quest Markers.")
    parser.add_argument("arquivo", help="Caminho para quests_data.json ou quests_data.csv")
    parser.add_argument("--silent-warnings", action="store_true", help="Nao imprime avisos.")
    args = parser.parse_args(argv)

    caminho = Path(args.arquivo)
    if not caminho.is_file():
        print(f"[ERRO] arquivo nao encontrado: {caminho}", file=sys.stderr)
        return 2

    res = Resultado()
    extensao = caminho.suffix.lower()
    if extensao == ".json":
        entradas = carregar_json(caminho, res)
    elif extensao == ".csv":
        entradas = carregar_csv(caminho, res)
    else:
        print(f"[ERRO] extensao nao suportada (use .json ou .csv): {caminho}", file=sys.stderr)
        return 2

    validar(entradas, res)
    if args.silent_warnings:
        res.avisos.clear()
    imprimir_relatorio(caminho, res)

    return 0 if not res.erros else 1


if __name__ == "__main__":
    sys.exit(main())
