#!/usr/bin/env python3
"""Remove dados locais do cabecalho dos scripts .pex antes do empacotamento.

O PapyrusCompiler grava no cabecalho de cada .pex o caminho completo do
codigo-fonte, o usuario do Windows e o nome do computador. Este utilitario
substitui o caminho pelo nome do arquivo .psc e esvazia usuario e computador,
sem alterar a tabela de strings nem o restante do bytecode.

Uso:
  python scripts/sanitize_pex.py sanitize <pasta-com-pex>
  python scripts/sanitize_pex.py verify-zip <zip> [tokens-sensiveis...]
"""

from __future__ import annotations

import argparse
import struct
import sys
import zipfile
from pathlib import Path

MAGIC = b"\xde\xc0\x57\xfa"
HEADER_FIXED_SIZE = 16
EXPECTED_PEX = (
    "UQM_QuestTrackerScript.pex",
    "UQM_PlayerAliasScript.pex",
    "UQM_HolotapeTerminalScript.pex",
)
GENERIC_SENSITIVE_PEX_TOKENS = ("\\users\\", "\\appdata\\", "uqm-build-")


class PexError(ValueError):
    pass


def _read_string(blob: bytes, pos: int) -> tuple[bytes, int]:
    if pos + 2 > len(blob):
        raise PexError("string truncada no cabecalho PEX")
    size = struct.unpack_from("<H", blob, pos)[0]
    end = pos + 2 + size
    if end > len(blob):
        raise PexError("string maior que o arquivo PEX")
    return blob[pos + 2 : end], end


def _pack_string(value: bytes) -> bytes:
    if len(value) > 0xFFFF:
        raise PexError("string longa demais para o cabecalho PEX")
    return struct.pack("<H", len(value)) + value


def parse_header(blob: bytes) -> tuple[bytes, bytes, bytes, int]:
    if len(blob) < HEADER_FIXED_SIZE or blob[:4] != MAGIC:
        raise PexError("cabecalho PEX invalido")
    source, pos = _read_string(blob, HEADER_FIXED_SIZE)
    user, pos = _read_string(blob, pos)
    machine, pos = _read_string(blob, pos)
    return source, user, machine, pos


def parse_string_table(blob: bytes, pos: int) -> tuple[list[bytes], int]:
    if pos + 2 > len(blob):
        raise PexError("tabela de strings PEX truncada")
    count = struct.unpack_from("<H", blob, pos)[0]
    pos += 2
    strings: list[bytes] = []
    for _ in range(count):
        value, pos = _read_string(blob, pos)
        strings.append(value)
    return strings, pos


def source_basename(source: bytes) -> bytes:
    return source.replace(b"\\", b"/").rsplit(b"/", 1)[-1]


def sanitize_blob(blob: bytes) -> tuple[bytes, bytes, int]:
    source, user, machine, table_pos = parse_header(blob)
    old_strings, old_tail_pos = parse_string_table(blob, table_pos)
    if not old_strings:
        raise PexError("tabela de strings PEX vazia")
    clean_source = source_basename(source)
    if not clean_source or b":" in clean_source:
        raise PexError("nome de arquivo PEX invalido")
    new_blob = (
        blob[:HEADER_FIXED_SIZE]
        + _pack_string(clean_source)
        + _pack_string(b"")
        + _pack_string(b"")
        + blob[table_pos:]
    )
    new_source, new_user, new_machine, new_table_pos = parse_header(new_blob)
    new_strings, new_tail_pos = parse_string_table(new_blob, new_table_pos)
    if new_source != clean_source or new_user or new_machine:
        raise PexError("falha ao limpar o cabecalho PEX")
    if new_strings != old_strings:
        raise PexError("tabela de strings alterada durante a limpeza")
    if new_blob[new_tail_pos:] != blob[old_tail_pos:]:
        raise PexError("bytecode alterado durante a limpeza")
    sensitive_tokens = [source] if source != clean_source else []
    sensitive_tokens.extend(token for token in (user, machine) if token)
    for token in sensitive_tokens:
        token = token.strip().lower()
        if len(token) >= 3 and token in new_blob.lower():
            raise PexError("dado local ainda presente no PEX apos a limpeza")
    return new_blob, clean_source, len(new_strings)


def verify_pex(name: str, blob: bytes, forbidden: list[str]) -> tuple[bytes, int]:
    source, user, machine, table_pos = parse_header(blob)
    strings, _ = parse_string_table(blob, table_pos)
    problems: list[str] = []
    if user or machine:
        problems.append("usuario ou computador ainda preenchidos")
    if not source or source != source_basename(source) or b":" in source:
        problems.append("caminho do codigo-fonte ainda presente")
    if not strings:
        problems.append("tabela de strings vazia")
    lowered = blob.lower()
    for token in [*forbidden, *GENERIC_SENSITIVE_PEX_TOKENS]:
        needle = token.strip().lower().encode("utf-8", "replace")
        if needle and needle in lowered:
            problems.append(f"token sensivel encontrado: {token!r}")
    if problems:
        raise PexError(f"{name}: " + "; ".join(problems))
    return source, len(strings)


def cmd_sanitize(directory: Path) -> int:
    if not directory.is_dir():
        raise PexError(f"pasta nao encontrada: {directory}")
    pex_files = sorted(directory.glob("*.pex"))
    if not pex_files:
        raise PexError(f"nenhum .pex encontrado em {directory}")
    missing = [name for name in EXPECTED_PEX if not (directory / name).is_file()]
    if missing:
        raise PexError("PEX obrigatorios ausentes: " + ", ".join(missing))
    for path in pex_files:
        blob = path.read_bytes()
        clean_blob, clean_source, string_count = sanitize_blob(blob)
        if clean_blob != blob:
            path.write_bytes(clean_blob)
        print(
            f"[OK] cabecalho PEX sanitizado: {path.name} "
            f"(source={clean_source.decode('ascii', 'replace')}, "
            f"strings={string_count})"
        )
    return 0


def cmd_verify_zip(zip_path: Path, tokens: list[str]) -> int:
    forbidden = [token for token in tokens if token and token.strip()]
    with zipfile.ZipFile(zip_path) as archive:
        names = archive.namelist()
        pex_entries = [name for name in names if name.lower().endswith(".pex")]
        missing = [
            name
            for name in EXPECTED_PEX
            if not any(entry.replace("\\", "/").endswith("/" + name) for entry in pex_entries)
        ]
        if missing:
            raise PexError("PEX obrigatorios ausentes no ZIP: " + ", ".join(missing))
        for name in names:
            data = archive.read(name)
            lowered = data.lower()
            for token in forbidden:
                needle = token.strip().lower().encode("utf-8", "replace")
                if needle and needle in lowered:
                    raise PexError(f"{name}: token sensivel encontrado no ZIP: {token!r}")
        for name in pex_entries:
            source, string_count = verify_pex(name, archive.read(name), forbidden)
            print(
                f"[OK] PEX sem dados locais: {name} "
                f"(source={source.decode('ascii', 'replace')}, strings={string_count})"
            )
        print(f"[OK] ZIP verificado: {len(names)} entradas, {len(pex_entries)} PEX sem dados do PC")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    sanitize_parser = sub.add_parser("sanitize", help="limpa cabecalhos .pex em uma pasta")
    sanitize_parser.add_argument("directory", type=Path)
    verify_parser = sub.add_parser("verify-zip", help="verifica cabecalhos .pex dentro de um ZIP")
    verify_parser.add_argument("zip_path", type=Path)
    verify_parser.add_argument("tokens", nargs="*")
    args = parser.parse_args()
    try:
        if args.command == "sanitize":
            return cmd_sanitize(args.directory)
        return cmd_verify_zip(args.zip_path, args.tokens)
    except (OSError, PexError, zipfile.BadZipFile) as exc:
        print(f"[ERRO] {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
