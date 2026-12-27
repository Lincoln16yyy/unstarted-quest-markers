#!/usr/bin/env python3
"""Gera o plugin UQM.esp (nao-localizado) do mod Unstarted Quest Markers.

O plugin gerado contem:
  * QUST 03000810 UQM_QuestController: quest Misc que roda desde o inicio, com
    114 objetivos (QOBJ) "Ponto de Interesse" (87 base + 27 DLC). Cada objetivo
    aponta (QSTA) para um alias proprio, preenchido com o NPC/objeto que inicia
    a quest (Unique Actor/ALUA ou Reference/ALFR). Nao existem mais MapMarkers
    no plugin, entao nada dispara "local descoberto".
  * NOTE 03000811 UQM_Holotape: holotape "Unstarted Quest Markers" (copia
    normalizada do CommonHolotape do jogo base), com o script
    UQM_HolotapeScript. O script da quest entrega o holotape ao jogador.

O plugin tambem guarda no VMAD do script da quest os dados de apoio:
  * TargetQuests[]     - quests monitoradas;
  * CoordsX/Y/Z[]      - coordenadas aproximadas (para escolher a mais perto);
  * QuestWorldspaces[] - worldspace de cada quest;
  * FactionGate[]      - 0=nada, 1=BoS, 2=Railroad, 3=Institute;
  * HolotapeForm       - o holotape entregue ao jogador.

Uso:
  python scripts/build_uqm_esp.py
  python scripts/build_uqm_esp.py --out build/UQM.esp --game-data "C:/.../Fallout 4/Data"
"""
from __future__ import annotations

import argparse
import json
import struct
import sys
import zlib
from dataclasses import dataclass, field
from pathlib import Path

# ---------------------------------------------------------------------------
# Constantes do plugin
# ---------------------------------------------------------------------------

MASTERS = ["Fallout4.esm", "DLCCoast.esm", "DLCNukaWorld.esm"]
SELF_INDEX = len(MASTERS)  # 0x03 no UQM.esp

QUST_FID = 0x03000810
NOTE_FID = 0x03000811

PLAYER_REF = 0x00000014  # PlayerRef (Fallout4.esm)
COMMON_HOLOTAPE_FID = 0x0021C986  # CommonHolotape (Fallout4.esm)
HOLOTAPE_EDID = "UQM_Holotape"
HOLOTAPE_FULL = "Unstarted Quest Markers"
HOLOTAPE_SCRIPT = "UQM_HolotapeScript"

OBJ_TEXT = "Ponto de Interesse"
QUEST_FULL = "Ponto de Interesse"
QUEST_EDID = "UQM_QuestController"
SCRIPT_NAME = "UQM_QuestTrackerScript"
ALIAS_SCRIPT_NAME = "UQM_PlayerAliasScript"
PLAYER_ALIAS_ID = 0
PLAYER_ALIAS_NAME = "UQM_Player"
ALIAS_FLAGS = 0x290  # Allow Dead (0x10) + Allow Disabled (0x80) + Allow Reserved (0x200)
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

# Mapeamento worldspace (JSON) -> FormIDs no espaco de indices do UQM.esp.
WORLDSPACES = {
    "Commonwealth": {"json_form_id": "0000003C", "ws_fid": 0x0000003C},
    "FarHarbor": {"json_form_id": "03000B0F", "ws_fid": 0x01000B0F},
    "NukaWorld": {"json_form_id": "0600290F", "ws_fid": 0x0200290F},
}

FLAG_COMPRESSED = 0x00040000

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


# ---------------------------------------------------------------------------
# Leitura dos mestres
# ---------------------------------------------------------------------------

@dataclass
class Subrecord:
    sig: bytes
    data: bytes


@dataclass
class Record:
    sig: bytes
    flags: int
    form_id: int
    vcs1: int
    form_version: int
    vcs2: int
    data: bytes


@dataclass
class Group:
    label: bytes
    group_type: int
    stamp: int
    offset: int
    blob: bytes
    end: int
    _children: list | None = field(default=None, repr=False)

    @property
    def children(self) -> list:
        if self._children is None:
            self._children = list(_iter_children(self.blob, self.offset + 24, self.end))
        return self._children


def _parse_record_header(blob: bytes, pos: int) -> tuple[Record, int]:
    sig, size, flags, form_id, vcs1, form_version, vcs2 = struct.unpack_from("<4sIIIIHH", blob, pos)
    data = blob[pos + 24:pos + 24 + size]
    return Record(sig, flags, form_id, vcs1, form_version, vcs2, data), pos + 24 + size


def _iter_children(blob: bytes, start: int, end: int):
    pos = start
    while pos < end:
        if blob[pos:pos + 4] == b"GRUP":
            size, label, group_type, stamp, _unknown = struct.unpack_from("<I4sIIH", blob, pos + 4)
            if size < 24:
                raise ValueError(f"GRUP invalido em {pos}: tamanho {size}")
            yield Group(label, group_type, stamp, pos, blob, pos + size)
            pos += size
        else:
            rec, pos = _parse_record_header(blob, pos)
            yield rec


class MasterFile:
    def __init__(self, path: Path):
        self.blob = path.read_bytes()
        header, self.header_end = _parse_record_header(self.blob, 0)
        if header.sig != b"TES4":
            raise ValueError(f"{path.name} nao e um TES4/ESM")
        self.header = header
        self.masters: list[str] = []
        for sr in parse_subrecords(header.data):
            if sr.sig == b"MAST":
                self.masters.append(sr.data.rstrip(b"\x00").decode("utf-8", "replace"))

    def top_groups(self, label: bytes):
        pos = self.header_end
        blob = self.blob
        while pos < len(blob):
            if blob[pos:pos + 4] == b"GRUP":
                size, lab, gtype, stamp, _unk = struct.unpack_from("<I4sIIH", blob, pos + 4)
                if lab == label:
                    yield Group(lab, gtype, stamp, pos, blob, pos + size)
                pos += size
            else:
                _rec, pos = _parse_record_header(blob, pos)

    def find(self, top_label: bytes, form_id: int) -> Record | None:
        def walk(children):
            for ch in children:
                if isinstance(ch, Group):
                    rec = walk(ch.children)
                    if rec is not None:
                        return rec
                elif ch.form_id == form_id:
                    return ch
            return None

        for group in self.top_groups(top_label):
            rec = walk(group.children)
            if rec is not None:
                return rec
        return None


def parse_subrecords(data: bytes) -> list[Subrecord]:
    out: list[Subrecord] = []
    pos = 0
    n = len(data)
    pending: int | None = None
    while pos + 6 <= n:
        sig = data[pos:pos + 4]
        size = struct.unpack_from("<H", data, pos + 4)[0]
        pos += 6
        if sig == b"XXXX":
            pending = struct.unpack_from("<I", data, pos)[0]
            pos += 4
            continue
        if size == 0 and pending is not None:
            size = pending
            pending = None
        if pos + size > n:
            raise ValueError(f"subrecord {sig!r} estoura o buffer")
        out.append(Subrecord(sig, data[pos:pos + size]))
        pos += size
    if pos != n or pending is not None:
        raise ValueError("sobra de bytes ou XXXX pendente no registro")
    return out


def decompress_payload(rec: Record) -> bytes:
    if not (rec.flags & FLAG_COMPRESSED):
        return rec.data
    expected = struct.unpack_from("<I", rec.data, 0)[0]
    raw = zlib.decompress(rec.data[4:])
    if len(raw) != expected:
        raise ValueError(f"tamanho descomprimido divergente: {len(raw)} != {expected}")
    return raw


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
    header = struct.pack("<<4sI4sIIHH".replace("<<", "<"), b"GRUP", size, label, group_type, stamp, 0, 0).replace(b"GRUP", b"GRUP")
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


# ---------------------------------------------------------------------------
# Quests
# ---------------------------------------------------------------------------

def build_qust(quest_fids: list[int], target_aliases: list[tuple[str, int]],
               xs: list[float], ys: list[float], zs: list[float],
               ws_fids: list[int], gates: list[int]) -> bytes:
    n = len(quest_fids)
    assert len(target_aliases) == n == len(xs) == len(ys) == len(zs) == len(ws_fids) == len(gates)
    if n > 127:
        raise ValueError("a quest suporta no maximo 127 alvos (limite de 128 elementos por array)")

    props = [
        ("TargetQuests", PTYPE_ARRAY_OBJECT, quest_fids),
        ("CoordsX", PTYPE_ARRAY_FLOAT, xs),
        ("CoordsY", PTYPE_ARRAY_FLOAT, ys),
        ("CoordsZ", PTYPE_ARRAY_FLOAT, zs),
        ("QuestWorldspaces", PTYPE_ARRAY_OBJECT, ws_fids),
        ("FactionGate", PTYPE_ARRAY_INT, gates),
        ("BoSFaction", PTYPE_OBJECT, FACTIONS["bos"]),
        ("RailroadFaction", PTYPE_OBJECT, FACTIONS["railroad"]),
        ("InstituteFaction", PTYPE_OBJECT, FACTIONS["institute"]),
        ("MaxActive", PTYPE_INT, MAX_ACTIVE),
        ("RefreshIntervalSeconds", PTYPE_FLOAT, REFRESH_SECONDS),
        ("MinimumIntervalSeconds", PTYPE_FLOAT, MIN_SECONDS),
        ("VerboseLog", PTYPE_BOOL, False),
        ("TIMER_ID", PTYPE_INT, 1),
        ("HolotapeForm", PTYPE_OBJECT, NOTE_FID),
    ]
    vmad = build_qust_vmad(QUST_FID, [(SCRIPT_NAME, props)],
                           [(PLAYER_ALIAS_ID, ALIAS_SCRIPT_NAME, [])])
    # DNAM: Flags=Start Game Enabled(1)|Allow repeated stages(8)|Starts Enabled(0x10),
    # Priority=50, Type=6 (Miscellaneous), Delay=0
    dnam = struct.pack("<HBBfB3s", 0x0019, 50, 0, 0.0, 6, b"\x00\x00\x00")
    subs = [
        sub(b"EDID", zstr(QUEST_EDID)),
        sub(b"VMAD", vmad),
        sub(b"FULL", zstr(QUEST_FULL)),
        sub(b"DNAM", dnam),
        sub(b"NEXT"),
    ]
    # Objetivos: indice i aponta para o alias ID (i + 1).
    for i in range(n):
        alias_id = i + 1
        subs += [
            sub(b"QOBJ", struct.pack("<H", i)),
            sub(b"FNAM", struct.pack("<I", 0)),
            sub(b"NNAM", zstr(OBJ_TEXT)),
            sub(b"QSTA", struct.pack("<iII", alias_id, 0, 0)),
        ]
    subs.append(sub(b"ANAM", struct.pack("<I", n + 1)))
    # Alias do jogador (ID 0), com o script do OnPlayerLoadGame.
    subs += [
        sub(b"ALST", struct.pack("<I", PLAYER_ALIAS_ID)),
        sub(b"ALID", zstr(PLAYER_ALIAS_NAME)),
        sub(b"FNAM", struct.pack("<I", ALIAS_FLAGS)),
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
            sub(b"FNAM", struct.pack("<I", ALIAS_FLAGS)),
            sub(fill_sig.encode(), struct.pack("<I", fid)),
            sub(b"VTCK", struct.pack("<I", 0)),
            sub(b"ALED"),
        ]
    return record_subs(b"QUST", QUST_FID, 0, subs)


def build_holotape(master: MasterFile) -> bytes:
    rec = master.find(b"NOTE", COMMON_HOLOTAPE_FID)
    if rec is None:
        raise ValueError(f"NOTE CommonHolotape {COMMON_HOLOTAPE_FID:08X} nao encontrado em Fallout4.esm")
    src = parse_subrecords(decompress_payload(rec))
    vmad = bytearray()
    vmad += struct.pack("<hhH", 6, 2, 1)
    vmad += encode_script(HOLOTAPE_SCRIPT, [("Tracker", PTYPE_OBJECT, QUST_FID)])

    subs: list[Subrecord] = []
    for sr in src:
        if sr.sig == b"EDID":
            subs.append(sub(b"EDID", zstr(HOLOTAPE_EDID)))
            subs.append(sub(b"VMAD", bytes(vmad)))
        elif sr.sig == b"FULL":
            subs.append(sub(b"FULL", zstr(HOLOTAPE_FULL)))
        elif sr.sig == b"VMAD":
            continue
        elif sr.sig in (b"YNAM", b"ZNAM", b"SNAM", b"PTRN"):
            # FormIDs do jogo base (indice 0): mantem.
            subs.append(sub(sr.sig, sr.data))
        else:
            subs.append(sub(sr.sig, sr.data))
    return record_subs(b"NOTE", NOTE_FID, 0, subs)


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


def build(repo: Path, game_data: Path, out_path: Path) -> dict:
    base, dlc = load_entries(repo)
    entries = base + dlc
    plugin_index = {"DLCCoast.esm": 1, "DLCNukaWorld.esm": 2}

    quest_fids: list[int] = []
    target_aliases: list[tuple[str, int]] = []
    xs: list[float] = []
    ys: list[float] = []
    zs: list[float] = []
    ws_fids: list[int] = []
    gates: list[int] = []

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

    masters: dict[str, MasterFile] = {}

    def get_master(name: str) -> MasterFile:
        if name not in masters:
            masters[name] = MasterFile(game_data / name)
        return masters[name]

    qust_group = group(0, b"QUST", build_qust(quest_fids, target_aliases, xs, ys, zs, ws_fids, gates))
    note_group = group(0, b"NOTE", build_holotape(get_master("Fallout4.esm")))

    body = qust_group + note_group

    # --- Cabecalho TES4 ------------------------------------------------------
    num_records = 2
    next_object_id = NOTE_FID + 1
    hedrs = [
        sub(b"HEDR", struct.pack("<fII", 1.0, num_records, next_object_id)),
        sub(b"CNAM", zstr("UQM")),
    ]
    for name in MASTERS:
        hedrs.append(sub(b"MAST", zstr(name)))
        hedrs.append(sub(b"DATA", b"\x00" * 8))
    header = record_subs(b"TES4", 0, 0, hedrs)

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

DEFAULT_GAME_DATA = Path(r"C:\Program Files (x86)\Steam\steamapps\common\Fallout 4\Data")


def main() -> int:
    repo = Path(__file__).resolve().parent.parent
    ap = argparse.ArgumentParser(description="Gera UQM.esp para o Unstarted Quest Markers.")
    ap.add_argument("--out", default=str(repo / "build" / "UQM.esp"), help="caminho do .esp de saida")
    ap.add_argument("--game-data", default=str(DEFAULT_GAME_DATA), help="pasta Data do Fallout 4 (para ler os mestres)")
    args = ap.parse_args()

    info = build(repo, Path(args.game_data), Path(args.out))
    for key, value in info.items():
        print(f"{key}: {value}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
