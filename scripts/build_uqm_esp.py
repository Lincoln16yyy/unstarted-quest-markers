#!/usr/bin/env python3
"""Gera o plugin UQM.esp do mod Unstarted Quest Markers.

O plugin gerado contem:
  * QUST 03000830 UQM_QuestController: quest Misc que roda desde o inicio, com
    112 objetivos (QOBJ) neutros (84 base + 28 do segundo arquivo, incluindo InstKickOut), com o nome localizado do
    local de inicio. Cada objetivo aponta (QSTA) para um alias proprio,
    preenchido com o NPC/objeto que inicia a quest (Unique Actor/ALUA ou
    Reference/ALFR). Nao existem MapMarkers no plugin, entao nada dispara
    "local descoberto".

O plugin tambem guarda no VMAD do script da quest os dados de apoio:
  * TargetQuests[]     - quests monitoradas;
  * TargetRefs[]       - alvo (NPC/ref) de cada quest, na mesma ordem;
  * CoordsX/Y/Z[]      - coordenadas aproximadas (para escolher a mais perto);
  * QuestWorldspaces[] - worldspace de cada quest;
  * FactionGate[]      - 0=nada, 1=BoS, 2=Railroad, 3=Institute;

Uso:
  python scripts/build_uqm_esp.py
  python scripts/build_uqm_esp.py --out build/UQM.esp
"""
from __future__ import annotations

import argparse
import json
import struct
import sys
from dataclasses import dataclass
from pathlib import Path

# ---------------------------------------------------------------------------
# Constantes do plugin
# ---------------------------------------------------------------------------

MASTERS = ["Fallout4.esm", "DLCCoast.esm", "DLCNukaWorld.esm"]
SELF_INDEX = len(MASTERS)  # 0x03 no UQM.esp

QUST_FID = 0x03000830
HOLOTAPE_FID = 0x03000811
TERMINAL_FID = 0x03000812
DATAREV_FID = 0x03000813
DATA_REVISION = 13
TES4_FLAG_ESL = 0x00000200

PLAYER_REF = 0x00000014  # PlayerRef (Fallout4.esm)

QUEST_FULL = "Ponto de Interesse"
QUEST_EDID = "UQM_QuestController"
SCRIPT_NAME = "UQM_QuestTrackerScript"
ALIAS_SCRIPT_NAME = "UQM_PlayerAliasScript"
TERMINAL_SCRIPT_NAME = "UQM_HolotapeTerminalScript"
TERMINAL_OPTIONS = (
    "Mostrar o proximo ponto",
    "Mostrar ate cinco pontos",
    "Atualizar pontos ativos",
    "Diagnosticar disponibilidade",
    "Ocultar todos os pontos",
)

# Rotulos localizados por idioma. Usado em build() para evitar mutacao de
# globais entre chamadas.
LABELS = {
    "pt": {
        "quest_full": "Ponto de Interesse",
        "terminal_options": TERMINAL_OPTIONS,
        "objective_prefix": "Inicio: ",
    },
    "en": {
        "quest_full": "Point of Interest",
        "terminal_options": (
            "Show next point",
            "Show up to five points",
            "Refresh active points",
            "Diagnose availability",
            "Hide all points",
        ),
        "objective_prefix": "Start: ",
    },
}
PLAYER_ALIAS_ID = 0
PLAYER_ALIAS_NAME = "UQM_Player"
PLAYER_ALIAS_FLAGS = 0x290  # Allow Dead (0x10) + Allow Disabled (0x80) + Allow Reserved (0x200)
TARGET_ALIAS_FLAGS = 0x29A  # Optional (0x02) + Allow Reuse (0x08) + player alias flags
MAX_ACTIVE = 5
REFRESH_SECONDS = 20.0
MIN_SECONDS = 5.0

# Factions usadas no filtro de disponibilidade.
FACTIONS = {
    "bos": 0x0005DE41,       # BrotherhoodofSteelFaction
    "railroad": 0x000994F6,  # RailroadFaction
    "institute": 0x0005E558, # InstituteFaction
}
GATE_CODE = {None: 0, "bos": 1, "railroad": 2, "institute": 3}

# Quests do jogo usadas como gatilho (pre-requisito) para quests monitoradas.
# Mapeia editor_id -> FormID (Fallout4.esm).
PREREQ_QUESTS = {
    "Inst301": 0x000E2058,  # Retencao de Sinteticos
    "Inst303": 0x0002B4E9,  # Humanidade Redefinida
    "MQ104": 0x0001F25E,    # Nao e bem Sao Valentim
    "MQ202": 0x000229E9,    # Mentes Perigosas
    "MS13PaulDies": 0x0008806F,  # Morte de Paul Pembroke (Diamond City Blues)
    "BoS304": 0x00173ED9,      # Ad Victoriam: estagio 10 inicia Tactical Thinking (BoS302B), que manda o Kells matar a Ferrovia
    "BoS302B": 0x00107A1C,     # Tactical Thinking: ao concluir, libera as missoes do Kells
}

INSTKICKOUT_FID = 0x0016D036
PLAYER_INSTITUTE_KICKEDOUT_FID = 0x000C9B0D

# Mapeamento worldspace (JSON) -> FormIDs no espaco de indices do UQM.esp.
WORLDSPACES = {
    "Commonwealth": {"json_form_id": "0000003C", "ws_fid": 0x0000003C},
    "DiamondCity": {"json_form_id": "00000F94", "ws_fid": 0x00000F94},
    "Goodneighbor": {"json_form_id": "00054BD5", "ws_fid": 0x00054BD5},
    "FarHarbor": {"json_form_id": "03000B0F", "ws_fid": 0x01000B0F},
    "NukaWorld": {"json_form_id": "0600290F", "ws_fid": 0x0200290F},
}

# Tipos de propriedade do VMAD (Fallout 4)
PTYPE_OBJECT = 1
PTYPE_STRING = 2
PTYPE_INT = 3
PTYPE_FLOAT = 4
PTYPE_BOOL = 5
PTYPE_ARRAY_OBJECT = 11
PTYPE_ARRAY_STRING = 12
PTYPE_ARRAY_INT = 13
PTYPE_ARRAY_FLOAT = 14
PTYPE_ARRAY_BOOL = 15


@dataclass
class Subrecord:
    sig: bytes
    data: bytes


# ---------------------------------------------------------------------------
# Escrita de registros/grupos
# ---------------------------------------------------------------------------

def sub(sig: bytes, data: bytes = b"") -> Subrecord:
    assert len(sig) == 4
    return Subrecord(sig, data)


def pack_subrecords(subs: list[Subrecord]) -> bytes:
    out = bytearray()
    for sr in subs:
        if len(sr.data) > 0xFFFF:
            out += b"XXXX" + struct.pack("<HI", 4, len(sr.data))
            out += sr.sig + struct.pack("<H", 0)
        else:
            out += sr.sig + struct.pack("<H", len(sr.data))
        out += sr.data
    return bytes(out)


def record(sig: bytes, form_id: int, flags: int, payload: bytes, version: int = 131) -> bytes:
    header = struct.pack("<4sIIIIHH", sig, len(payload), flags, form_id, 0, version, 0)
    return header + payload


def record_subs(sig: bytes, form_id: int, flags: int, subs: list[Subrecord], version: int = 131) -> bytes:
    return record(sig, form_id, flags, pack_subrecords(subs), version)


def group(group_type: int, label, children: bytes, stamp: int = 0) -> bytes:
    if isinstance(label, int):
        label = struct.pack("<I", label)
    assert len(label) == 4
    size = 24 + len(children)
    header = struct.pack("<4sI4sIIHH", b"GRUP", size, label, group_type, stamp, 0, 0)
    return header + children


def zstr(text: str) -> bytes:
    return text.encode("utf-8") + b"\x00"


# ---------------------------------------------------------------------------
# VMAD
# ---------------------------------------------------------------------------

def _ls(text: str) -> bytes:
    raw = text.encode("utf-8")
    return struct.pack("<H", len(raw)) + raw


def vmad_object(form_id: int, alias: int = -1) -> bytes:
    return struct.pack("<HhI", 0, alias, form_id)


def encode_property(name: str, ptype: int, value, flags: int = 0x01) -> bytes:
    out = bytearray(_ls(name))
    out += struct.pack("<BB", ptype, flags)
    if ptype == PTYPE_OBJECT:
        out += vmad_object(int(value))
    elif ptype == PTYPE_STRING:
        out += _ls(str(value))
    elif ptype == PTYPE_INT:
        out += struct.pack("<i", int(value))
    elif ptype == PTYPE_FLOAT:
        out += struct.pack("<f", float(value))
    elif ptype == PTYPE_BOOL:
        out += struct.pack("<B", 1 if value else 0)
    elif ptype == PTYPE_ARRAY_OBJECT:
        fids = list(value)
        out += struct.pack("<I", len(fids))
        for fid in fids:
            out += vmad_object(int(fid))
    elif ptype == PTYPE_ARRAY_INT:
        vals = list(value)
        out += struct.pack("<I", len(vals))
        for v in vals:
            out += struct.pack("<i", int(v))
    elif ptype == PTYPE_ARRAY_FLOAT:
        vals = list(value)
        out += struct.pack("<I", len(vals))
        for v in vals:
            out += struct.pack("<f", float(v))
    elif ptype == PTYPE_ARRAY_BOOL:
        vals = list(value)
        out += struct.pack("<I", len(vals))
        for v in vals:
            out += struct.pack("<B", 1 if v else 0)
    elif ptype == PTYPE_ARRAY_STRING:
        vals = list(value)
        out += struct.pack("<I", len(vals))
        for v in vals:
            out += _ls(str(v))
    else:
        raise ValueError(f"tipo de propriedade VMAD nao suportado: {ptype}")
    return bytes(out)


def encode_script(name: str, props: list[tuple], flags: int = 0) -> bytes:
    out = bytearray(_ls(name))
    out += struct.pack("<BH", flags, len(props))
    for pname, ptype, value in props:
        out += encode_property(pname, ptype, value)
    return bytes(out)


def build_qust_vmad(quest_fid: int, scripts: list[tuple], alias_scripts: list[tuple]) -> bytes:
    out = bytearray()
    out += struct.pack("<hhH", 6, 2, len(scripts))
    for name, props in scripts:
        out += encode_script(name, props)
    out += struct.pack("<BH", 3, 0)
    out += struct.pack("<H", 0)
    out += struct.pack("<H", len(alias_scripts))
    for alias_id, name, props in alias_scripts:
        out += vmad_object(quest_fid, alias_id)
        out += struct.pack("<hhH", 6, 2, 1)
        out += encode_script(name, props)
    return bytes(out)


def build_terminal_vmad(terminal_options=TERMINAL_OPTIONS) -> bytes:
    props = [("Tracker", PTYPE_OBJECT, QUST_FID)]
    out = bytearray(struct.pack("<hhH", 6, 2, 0))
    out.append(3)
    out += encode_script(TERMINAL_SCRIPT_NAME, props)
    out += struct.pack("<H", len(terminal_options))
    for fragment_id in range(1, len(terminal_options) + 1):
        out += struct.pack("<HhB", fragment_id, 0, 1)
        out += _ls(TERMINAL_SCRIPT_NAME)
        out += _ls(f"Fragment_Terminal_{fragment_id:02d}")
    return bytes(out)


def build_terminal(terminal_options=TERMINAL_OPTIONS) -> bytes:
    subs = [
        sub(b"EDID", zstr("UQM_TerminalMain")),
        sub(b"VMAD", build_terminal_vmad(terminal_options)),
        sub(b"FULL", zstr("Unstarted Quest Markers")),
        sub(b"PNAM", bytes.fromhex("CC4C3300")),
        sub(b"FNAM", b"\x00\x00"),
        sub(b"SNAM", bytes(20) + b"\xFF" * 4),
        sub(b"ISIZ", struct.pack("<I", len(terminal_options))),
    ]
    for fragment_id, label in enumerate(terminal_options, start=1):
        subs.extend(
            [
                sub(b"ITXT", zstr(label)),
                sub(b"ANAM", b"\x06"),
                sub(b"ITID", struct.pack("<H", fragment_id)),
            ]
        )
    return record_subs(b"TERM", TERMINAL_FID, 0, subs)


# ---------------------------------------------------------------------------
# Quests
# ---------------------------------------------------------------------------

def build_qust(quest_fids: list[int], target_aliases: list[tuple[str, int]],
               objective_labels: list[str],
               xs: list[float], ys: list[float], zs: list[float],
               ws_fids: list[int], gates: list[int],
               prereq_fids: list[int], prereq_stages: list[int],
               prereq_not_stages: list[int], prereq_release_fids: list[int],
               quest_full: str = "Ponto de Interesse") -> bytes:
    n = len(quest_fids)
    assert len(target_aliases) == n == len(objective_labels) == n == len(xs) == n == len(ys) == n == len(zs) == n == len(ws_fids) == n == len(gates) == n == len(prereq_fids) == n == len(prereq_stages) == n == len(prereq_not_stages) == n == len(prereq_release_fids)
    if n > 127:
        raise ValueError("a quest suporta no maximo 127 alvos (limite de 128 elementos por array)")

    props = [
        ("TargetQuests", PTYPE_ARRAY_OBJECT, quest_fids),
        ("TargetRefs", PTYPE_ARRAY_OBJECT, [fid for _, fid in target_aliases]),
        ("CoordsX", PTYPE_ARRAY_FLOAT, xs),
        ("CoordsY", PTYPE_ARRAY_FLOAT, ys),
        ("CoordsZ", PTYPE_ARRAY_FLOAT, zs),
        ("QuestWorldspaces", PTYPE_ARRAY_OBJECT, ws_fids),
        ("FactionGate", PTYPE_ARRAY_INT, gates),
        ("PrereqQuests", PTYPE_ARRAY_OBJECT, prereq_fids),
        ("PrereqStage", PTYPE_ARRAY_INT, prereq_stages),
        ("PrereqNotStage", PTYPE_ARRAY_INT, prereq_not_stages),
        ("PrereqRelease", PTYPE_ARRAY_OBJECT, prereq_release_fids),
        ("InstKickOutQuest", PTYPE_OBJECT, INSTKICKOUT_FID),
        ("PlayerInstituteKickedOut", PTYPE_OBJECT, PLAYER_INSTITUTE_KICKEDOUT_FID),
        ("BoSFaction", PTYPE_OBJECT, FACTIONS["bos"]),
        ("RailroadFaction", PTYPE_OBJECT, FACTIONS["railroad"]),
        ("InstituteFaction", PTYPE_OBJECT, FACTIONS["institute"]),
        ("MaxActive", PTYPE_INT, MAX_ACTIVE),
        ("RefreshIntervalSeconds", PTYPE_FLOAT, REFRESH_SECONDS),
        ("MinimumIntervalSeconds", PTYPE_FLOAT, MIN_SECONDS),
        ("VerboseLog", PTYPE_BOOL, False),
        ("TIMER_ID", PTYPE_INT, 1),
        ("QuestHolotape", PTYPE_OBJECT, HOLOTAPE_FID),
        ("DataRevision", PTYPE_INT, DATA_REVISION),
        ("DataRevisionGlobal", PTYPE_OBJECT, DATAREV_FID),
    ]
    vmad = build_qust_vmad(QUST_FID, [(SCRIPT_NAME, props)],
                           [(PLAYER_ALIAS_ID, ALIAS_SCRIPT_NAME, [])])
    # DNAM: Flags=Start Game Enabled(1)|Allow repeated stages(8)|Starts Enabled(0x10),
    # Priority=50, Type=6 (Miscellaneous), Delay=0
    dnam = struct.pack("<HBBfB3s", 0x0019, 50, 0, 0.0, 6, b"\x00\x00\x00")
    subs = [
        sub(b"EDID", zstr(QUEST_EDID)),
        sub(b"VMAD", vmad),
        sub(b"FULL", zstr(quest_full)),
        sub(b"DNAM", dnam),
        sub(b"NEXT"),
    ]
    # Objetivos: indice i aponta para o alias ID (i + 1).
    for i in range(n):
        alias_id = i + 1
        subs += [
            sub(b"QOBJ", struct.pack("<H", i)),
            sub(b"FNAM", struct.pack("<I", 0)),
            sub(b"NNAM", zstr(objective_labels[i])),
            sub(b"QSTA", struct.pack("<iII", alias_id, 0, 0)),
        ]
    subs.append(sub(b"ANAM", struct.pack("<I", n + 1)))
    # Alias do jogador (ID 0), com o script do OnPlayerLoadGame.
    subs += [
        sub(b"ALST", struct.pack("<I", PLAYER_ALIAS_ID)),
        sub(b"ALID", zstr(PLAYER_ALIAS_NAME)),
        sub(b"FNAM", struct.pack("<I", PLAYER_ALIAS_FLAGS)),
        sub(b"ALFR", struct.pack("<I", PLAYER_REF)),
        sub(b"VTCK", struct.pack("<I", 0)),
        sub(b"ALED"),
    ]
    # Um alias por quest (IDs 1..n), preenchido com o alvo de inicio.
    for i, (fill_sig, fid) in enumerate(target_aliases):
        alias_id = i + 1
        subs += [
            sub(b"ALST", struct.pack("<I", alias_id)),
            sub(b"ALID", zstr(f"UQM_Target_{alias_id}")),
            sub(b"FNAM", struct.pack("<I", TARGET_ALIAS_FLAGS)),
            sub(fill_sig.encode(), struct.pack("<I", fid)),
            sub(b"VTCK", struct.pack("<I", 0)),
            sub(b"ALED"),
        ]
    return record_subs(b"QUST", QUST_FID, 0, subs)


def build_glob() -> bytes:
    subs = [
        sub(b"EDID", zstr("UQM_DataRevision")),
        sub(b"FLTV", struct.pack("<f", 0.0)),
    ]
    return record_subs(b"GLOB", DATAREV_FID, 0, subs)


def build_holotape() -> bytes:
    subs = [
        sub(b"EDID", zstr("UQM_Holotape")),
        sub(b"OBND", struct.pack("<hhhhhh", -3, -3, 0, 3, 3, 1)),
        sub(b"PTRN", struct.pack("<I", 0x000995A5)),
        sub(b"FULL", zstr("Unstarted Quest Markers")),
        sub(b"MODL", zstr("Props\\Holotape_Prop.nif")),
        sub(
            b"MODT",
            bytes.fromhex(
                "0400000002000000000000000100000000000000"
                "8685f3b8646473007b24d06c986c2658646473007b24d06c"
            ),
        ),
        sub(b"YNAM", struct.pack("<I", 0x000BBFA8)),
        sub(b"ZNAM", struct.pack("<I", 0x000BBFA9)),
        sub(b"DNAM", b"\x03"),
        sub(b"DATA", b"\x00" * 8),
        sub(b"SNAM", struct.pack("<I", TERMINAL_FID)),
    ]
    return record_subs(b"NOTE", HOLOTAPE_FID, 0, subs)


# ---------------------------------------------------------------------------
# Dados das quests
# ---------------------------------------------------------------------------

def load_entries(repo: Path) -> tuple[list[dict], list[dict]]:
    base = json.loads((repo / "data" / "quests_data.json").read_text(encoding="utf-8"))["quests"]
    dlc = json.loads((repo / "data" / "quests_data_dlc.json").read_text(encoding="utf-8"))["quests"]
    if len(base) + len(dlc) > 127:
        raise ValueError("total de quests acima do limite de 127 objetivos/aliases")
    return base, dlc


def quest_form_id(entry: dict, plugin_index: dict[str, int]) -> int:
    plugin = entry["plugin"]
    raw = int(entry["form_id"], 16)
    if plugin == "Fallout4.esm":
        if raw > 0xFFFFFF:
            raise ValueError(f"form_id base fora do esperado: {entry['form_id']}")
        return raw
    if raw > 0xFFFFFF:
        raise ValueError(f"form_id de DLC deveria ter 6 digitos: {entry['form_id']}")
    return (plugin_index[plugin] << 24) | raw


def build(repo: Path, out_path: Path, lang: str = "pt") -> dict:
    if lang not in LABELS:
        raise ValueError(f"idioma nao suportado: {lang!r}")
    labels = LABELS[lang]
    quest_full = labels["quest_full"]
    terminal_options = labels["terminal_options"]
    objective_prefix = labels["objective_prefix"]
    base, dlc = load_entries(repo)
    entries = base + dlc
    plugin_index = {"DLCCoast.esm": 1, "DLCNukaWorld.esm": 2}

    quest_fids: list[int] = []
    target_aliases: list[tuple[str, int]] = []
    objective_labels: list[str] = []
    xs: list[float] = []
    ys: list[float] = []
    zs: list[float] = []
    ws_fids: list[int] = []
    gates: list[int] = []
    prereq_fids: list[int] = []
    prereq_stages: list[int] = []
    prereq_not_stages: list[int] = []
    prereq_release_fids: list[int] = []

    for entry in entries:
        if entry["plugin"] not in plugin_index and entry["plugin"] != "Fallout4.esm":
            raise ValueError(f"plugin inesperado em {entry['editor_id']}: {entry['plugin']}")
        quest_fids.append(quest_form_id(entry, plugin_index))

        target = entry.get("target") or {}
        ttype = target.get("type")
        if ttype == "npc":
            fill_sig = "ALUA"
        elif ttype == "ref":
            fill_sig = "ALFR"
        else:
            raise ValueError(f"target.type invalido em {entry['editor_id']}: {ttype!r}")
        tfid = int(target["form_id"], 16)
        target_aliases.append((fill_sig, tfid))

        coords = entry.get("approx_coords") or {}
        hint_field = "hint_en" if lang == "en" else "hint"
        hint = entry.get(hint_field)
        if hint is None and lang == "en":
            raise ValueError(
                f"hint_en ausente em {entry['editor_id']}: necessario para build em ingles"
            )
        if hint is None:
            hint = entry.get("hint")
        if hint:
            marker_name = hint
        else:
            marker_name = coords.get("vanilla_marker_name") or entry.get("start_location") or "local"
        objective_labels.append(objective_prefix + marker_name)
        ws_name = coords.get("worldspace")
        if ws_name not in WORLDSPACES:
            raise ValueError(f"worldspace desconhecido em {entry['editor_id']}: {ws_name!r}")
        ws = WORLDSPACES[ws_name]
        if str(coords.get("worldspace_form_id", "")).upper() != ws["json_form_id"]:
            raise ValueError(
                f"worldspace_form_id inesperado em {entry['editor_id']}: "
                f"{coords.get('worldspace_form_id')} (esperado {ws['json_form_id']} para {ws_name})"
            )
        ws_fids.append(ws["ws_fid"])
        xs.append(float(coords["x"]))
        ys.append(float(coords["y"]))
        zs.append(float(coords["z"]))
        gate = entry.get("gate")
        if gate not in GATE_CODE:
            raise ValueError(f"gate invalido em {entry['editor_id']}: {gate!r}")
        gates.append(GATE_CODE[gate])

        req = entry.get("requires")
        if req is None:
            prereq_fids.append(0)
            prereq_stages.append(0)
            prereq_not_stages.append(0)
            prereq_release_fids.append(0)
        else:
            if req not in PREREQ_QUESTS:
                raise ValueError(f"requires desconhecido em {entry['editor_id']}: {req!r}")
            prereq_fids.append(PREREQ_QUESTS[req])
            prereq_stages.append(int(entry.get("requires_stage") or 0))
            prereq_not_stages.append(int(entry.get("requires_not_stage") or 0))
            rel = entry.get("requires_release")
            if rel is None:
                prereq_release_fids.append(0)
            else:
                if rel not in PREREQ_QUESTS:
                    raise ValueError(f"requires_release desconhecido em {entry['editor_id']}: {rel!r}")
                prereq_release_fids.append(PREREQ_QUESTS[rel])

    qust_group = group(0, b"QUST", build_qust(
        quest_fids, target_aliases, objective_labels, xs, ys, zs, ws_fids, gates,
        prereq_fids, prereq_stages, prereq_not_stages, prereq_release_fids,
        quest_full=quest_full,
    ))
    note_group = group(0, b"NOTE", build_holotape())
    terminal_group = group(0, b"TERM", build_terminal(terminal_options))
    glob_group = group(0, b"GLOB", build_glob())
    body = note_group + qust_group + terminal_group + glob_group

    # --- Cabecalho TES4 ------------------------------------------------------
    num_records = 4
    next_object_id = 0x00000831
    hedrs = [
        sub(b"HEDR", struct.pack("<fII", 1.0, num_records, next_object_id)),
        sub(b"CNAM", zstr("UQM")),
    ]
    for name in MASTERS:
        hedrs.append(sub(b"MAST", zstr(name)))
        hedrs.append(sub(b"DATA", b"\x00" * 8))
    header = record_subs(b"TES4", 0, TES4_FLAG_ESL, hedrs)

    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_bytes(header + body)

    return {
        "path": str(out_path),
        "size": len(header + body),
        "quests": len(entries),
        "base_quests": len(base),
        "dlc_quests": len(dlc),
        "targets_npc": sum(1 for s, _ in target_aliases if s == "ALUA"),
        "targets_ref": sum(1 for s, _ in target_aliases if s == "ALFR"),
        "gates": sum(1 for g in gates if g),
    }


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------

def main() -> int:
    repo = Path(__file__).resolve().parent.parent
    ap = argparse.ArgumentParser(description="Gera UQM.esp para o Unstarted Quest Markers.")
    ap.add_argument("--out", default=None, help="caminho do .esp de saida (padrao: build/UQM.esp ou build/UQM_EN.esp)")
    ap.add_argument("--lang", default="pt", choices=["pt", "en"], help="idioma dos rotulos (pt ou en)")
    args = ap.parse_args()

    if args.out is None:
        default_name = "UQM_EN.esp" if args.lang == "en" else "UQM.esp"
        args.out = str(repo / "build" / default_name)
    info = build(repo, Path(args.out), lang=args.lang)
    for key, value in info.items():
        print(f"{key}: {value}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
