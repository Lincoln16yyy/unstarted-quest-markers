#!/usr/bin/env python3
"""Gera o plugin UQM.esp (nao-localizado) do mod Unstarted Quest Markers.

O plugin gerado contem:
  * GLOB 03000800 UQM_MarkersEnabled (toggle do MCM, valor inicial 1.0);
  * QUST 03000801 UQM_QuestController    (87 quests do jogo base);
  * QUST 03000802 UQM_QuestControllerDLC (27 quests de Far Harbor / Nuka-World);
  * 114 REFR de MapMarker persistentes (03000900..03000971) nas celulas
    persistentes de Commonwealth, FarHarbor (DLCCoast) e NukaWorld
    (DLCNukaWorld), todos "Initially Disabled" e com o nome generico
    "Ponto de Interesse".

Os registros WRLD/CELL de cada worldspace sao copias normalizadas dos mestres
(sem RNAM/OFST/CLSZ, FULL como string simples, FormIDs remapeados para a lista
de mestres do UQM.esp). O plugin e non-localized, portanto todos os textos
(FULL, EDID) sao strings simples terminadas em NUL.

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

GLOB_FID = 0x03000800
QUST_BASE_FID = 0x03000801
QUST_DLC_FID = 0x03000802
FIRST_REFR_FID = 0x03000900

MARKER_BASE = 0x00000010  # MapMarker (Fallout4.esm)
PLAYER_REF = 0x00000014  # PlayerRef (Fallout4.esm)
REFR_FLAGS = 0x00000C00  # Persistent (0x400) + Initially Disabled (0x800)
MAP_FNAM = 0x01  # Visible (sem "Can Travel To")
MAP_TNAM = 0x4D  # 77 = POI
MARKER_FULL = "Ponto de Interesse"
MARKER_PREFIX = "UQM_Marker_"
SCRIPT_NAME = "UQM_QuestTrackerScript"
ALIAS_SCRIPT_NAME = "UQM_PlayerAliasScript"
ALIAS_ID = 0
ALIAS_NAME = "UQM_Player"
ALIAS_FLAGS = 0x290  # Allow Dead (0x10) + Allow Disabled (0x80) + Allow Reserved (0x200)

# Mapeamento worldspace (JSON) -> FormIDs no espaco de indices do UQM.esp
# e origem dos registros WRLD/CELL nos arquivos mestres.
WORLDSPACES = {
    "Commonwealth": {
        "json_form_id": "0000003C",
        "ws_fid": 0x0000003C,
        "cell_fid": 0x00018AA2,
        "full": "Commonwealth",
        "source": "Fallout4.esm",
        "source_ws_fid": 0x0000003C,
        "source_cell_fid": 0x00018AA2,
        "remap": {},  # indices de mestre do arquivo de origem -> UQM.esp
    },
    "FarHarbor": {
        "json_form_id": "03000B0F",
        "ws_fid": 0x01000B0F,
        "cell_fid": 0x01001942,
        "full": "The Island",
        "source": "DLCCoast.esm",
        "source_ws_fid": 0x01000B0F,
        "source_cell_fid": 0x01001942,
        "remap": {},  # DLCCoast ja e indice 1 no UQM.esp
    },
    "NukaWorld": {
        "json_form_id": "0600290F",
        "ws_fid": 0x0200290F,
        "cell_fid": 0x02007B9C,
        "full": "Nuka-World",
        "source": "DLCNukaWorld.esm",
        "source_ws_fid": 0x0100290F,
        "source_cell_fid": 0x01007B9C,
        "remap": {1: 2},  # registros proprios do DLCNukaWorld (01) -> 02
    },
}

# Subrecords do WRLD que carregam FormID (ver wbDefinitionsFO4.pas).
WRLD_FORM_SIGS = {b"XEZN", b"XLCN", b"CNAM", b"ZNAM", b"WNAM", b"LTMP", b"NAM2", b"NAM3"}
WRLD_DROP_SIGS = {b"RNAM", b"OFST", b"CLSZ"}
FLAG_COMPRESSED = 0x00040000

# Tipos de propriedade do VMAD (Fallout 4)
PTYPE_OBJECT = 1
PTYPE_STRING = 2
PTYPE_INT = 3
PTYPE_FLOAT = 4
PTYPE_BOOL = 5
PTYPE_ARRAY_OBJECT = 11


# ---------------------------------------------------------------------------
# Leitura dos mestres (lazy, apenas WRLD/CELL)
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

    def top_group(self, label: bytes) -> Group | None:
        for ch in _iter_children(self.blob, self.header_end, len(self.blob)):
            if isinstance(ch, Group) and ch.group_type == 0 and ch.label == label:
                return ch
        return None

    def find(self, top_label: bytes, form_id: int) -> Record | None:
        group = self.top_group(top_label)
        if group is None:
            return None

        def walk(children):
            for ch in children:
                if isinstance(ch, Group):
                    rec = walk(ch.children)
                    if rec is not None:
                        return rec
                elif ch.form_id == form_id:
                    return ch
            return None

        return walk(group.children)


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
    header = struct.pack("<4sI4sIIHH", b"GRUP", size, label, group_type, stamp, 0, 0)
    return header + children


def zstr(text: str) -> bytes:
    return text.encode("utf-8") + b"\x00"


# ---------------------------------------------------------------------------
# VMAD
# ---------------------------------------------------------------------------

def _ls(text: str) -> bytes:
    """Length-prefixed string do VMAD (u16 com o tamanho, sem NUL)."""
    raw = text.encode("utf-8")
    return struct.pack("<H", len(raw)) + raw


def vmad_object(form_id: int, alias: int = -1) -> bytes:
    # Formato de objeto 2: u16 desconhecido (0), s16 alias, u32 FormID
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
    """VMAD de QUST com 0 fragmentos e 1 alias de referencia (script no alias)."""
    out = bytearray()
    out += struct.pack("<hhH", 6, 2, len(scripts))
    for name, props in scripts:
        out += encode_script(name, props)
    # Secao de fragmentos: versao 3, 0 fragmentos, nome de script vazio
    out += struct.pack("<BH", 3, 0)
    out += struct.pack("<H", 0)
    # Alias: 1 alias (ID 0) pertencente a esta quest
    out += struct.pack("<H", 1)
    out += vmad_object(quest_fid, ALIAS_ID)
    out += struct.pack("<hhH", 6, 2, len(alias_scripts))
    for name, props in alias_scripts:
        out += encode_script(name, props)
    return bytes(out)


# ---------------------------------------------------------------------------
# Quests
# ---------------------------------------------------------------------------

def build_glob() -> bytes:
    subs = [
        sub(b"EDID", zstr("UQM_MarkersEnabled")),
        sub(b"FNAM", b"s"),  # short
        sub(b"FLTV", struct.pack("<f", 1.0)),
    ]
    return record_subs(b"GLOB", GLOB_FID, 0, subs)


def build_qust(record_fid: int, edid: str, full: str, quest_fids: list[int],
               marker_fids: list[int], peer_fid: int) -> bytes:
    assert len(quest_fids) == len(marker_fids)
    props = [
        ("TargetQuests", PTYPE_ARRAY_OBJECT, quest_fids),
        ("MapMarkers", PTYPE_ARRAY_OBJECT, marker_fids),
        ("RefreshIntervalSeconds", PTYPE_FLOAT, 20.0),
        ("MinimumIntervalSeconds", PTYPE_FLOAT, 5.0),
        ("MarkersEnabled", PTYPE_BOOL, True),
        ("MCMEnabledGlobal", PTYPE_OBJECT, GLOB_FID),
        ("VerboseLog", PTYPE_BOOL, False),
        ("TIMER_ID", PTYPE_INT, 1),
        ("PeerController", PTYPE_OBJECT, peer_fid),
    ]
    vmad = build_qust_vmad(record_fid, [(SCRIPT_NAME, props)],
                           [(ALIAS_SCRIPT_NAME, [])])
    # DNAM: Flags=Start Game Enabled(1)|Allow repeated stages(8)|Starts Enabled(0x10),
    # Priority=50, Type=6 (Miscellaneous), Delay=0
    dnam = struct.pack("<HBBfB3s", 0x0019, 50, 0, 0.0, 6, b"\x00\x00\x00")
    subs = [
        sub(b"EDID", zstr(edid)),
        sub(b"VMAD", vmad),
        sub(b"FULL", zstr(full)),
        sub(b"DNAM", dnam),
        sub(b"NEXT"),
        sub(b"ANAM", struct.pack("<I", 1)),  # proximo alias ID
        sub(b"ALST", struct.pack("<I", ALIAS_ID)),
        sub(b"ALID", zstr(ALIAS_NAME)),
        sub(b"FNAM", struct.pack("<I", ALIAS_FLAGS)),
        sub(b"ALFR", struct.pack("<I", PLAYER_REF)),
        sub(b"VTCK", struct.pack("<I", 0)),
        sub(b"ALED"),
    ]
    return record_subs(b"QUST", record_fid, 0, subs)


# ---------------------------------------------------------------------------
# Worldspace / celula persistente / marcadores
# ---------------------------------------------------------------------------

def remap_fid(value: int, remap: dict[int, int]) -> int:
    idx = value >> 24
    if idx in remap:
        return (remap[idx] << 24) | (value & 0x00FFFFFF)
    return value


def build_wrld(ws: dict, master: MasterFile) -> bytes:
    rec = master.find(b"WRLD", ws["source_ws_fid"])
    if rec is None:
        raise ValueError(f"WRLD {ws['source_ws_fid']:08X} nao encontrado em {ws['source']}")
    subs: list[Subrecord] = []
    for sr in parse_subrecords(decompress_payload(rec)):
        if sr.sig in WRLD_DROP_SIGS:
            continue
        data = sr.data
        if sr.sig == b"FULL":
            data = zstr(ws["full"])
        elif sr.sig in WRLD_FORM_SIGS and len(data) == 4:
            value = struct.unpack("<I", data)[0]
            data = struct.pack("<I", remap_fid(value, ws["remap"]))
        subs.append(sub(sr.sig, data))
    return record_subs(b"WRLD", ws["ws_fid"], 0, subs)


def build_cell(ws: dict, master: MasterFile) -> bytes:
    rec = master.find(b"WRLD", ws["source_cell_fid"])  # CELL persistente fica dentro do grupo WRLD
    if rec is None or rec.sig != b"CELL":
        raise ValueError(f"CELL {ws['source_cell_fid']:08X} nao encontrado em {ws['source']}")
    payload = decompress_payload(rec)
    flags = rec.flags & ~FLAG_COMPRESSED  # mantem 0x400 (persistente), sem compressao
    return record(b"CELL", ws["cell_fid"], flags, payload)


def build_refr(form_id: int, edid: str, x: float, y: float, z: float) -> bytes:
    subs = [
        sub(b"EDID", zstr(edid)),
        sub(b"NAME", struct.pack("<I", MARKER_BASE)),
        sub(b"XMRK"),
        sub(b"FNAM", bytes([MAP_FNAM])),
        sub(b"FULL", zstr(MARKER_FULL)),
        sub(b"TNAM", struct.pack("<BB", MAP_TNAM, 0)),
        sub(b"DATA", struct.pack("<6f", x, y, z, 0.0, 0.0, 0.0)),
    ]
    return record_subs(b"REFR", form_id, REFR_FLAGS, subs)


# ---------------------------------------------------------------------------
# Dados das quests
# ---------------------------------------------------------------------------

def load_entries(repo: Path) -> tuple[list[dict], list[dict]]:
    base = json.loads((repo / "data" / "quests_data.json").read_text(encoding="utf-8"))["quests"]
    dlc = json.loads((repo / "data" / "quests_data_dlc.json").read_text(encoding="utf-8"))["quests"]
    if len(base) > 128 or len(dlc) > 128:
        raise ValueError("cada controller suporta no maximo 128 entradas")
    return base, dlc


def quest_form_id(entry: dict, plugin_index: dict[str, int]) -> int:
    plugin = entry["plugin"]
    raw = int(entry["form_id"], 16)
    if plugin == "Fallout4.esm":
        # Jogo base: FormID completo no espaco do Fallout4.esm (indice 0)
        if raw > 0xFFFFFF:
            raise ValueError(f"form_id base fora do esperado: {entry['form_id']}")
        return raw
    # DLC: form_id e o ID local do plugin (6 digitos hex)
    if raw > 0xFFFFFF:
        raise ValueError(f"form_id de DLC deveria ter 6 digitos: {entry['form_id']}")
    return (plugin_index[plugin] << 24) | raw


def build(repo: Path, game_data: Path, out_path: Path) -> dict:
    base, dlc = load_entries(repo)
    entries = base + dlc
    plugin_index = {"DLCCoast.esm": 1, "DLCNukaWorld.esm": 2}

    marker_edids: set[str] = set()
    markers_by_ws: dict[str, list[tuple[int, bytes]]] = {name: [] for name in WORLDSPACES}
    base_quest_fids: list[int] = []
    dlc_quest_fids: list[int] = []
    base_marker_fids: list[int] = []
    dlc_marker_fids: list[int] = []

    for i, entry in enumerate(entries):
        is_base = i < len(base)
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
        edid = MARKER_PREFIX + entry["editor_id"]
        if edid in marker_edids:
            raise ValueError(f"EDID de marcador duplicado: {edid}")
        marker_edids.add(edid)
        marker_fid = FIRST_REFR_FID + i
        x, y, z = float(coords["x"]), float(coords["y"]), float(coords["z"])
        markers_by_ws[ws_name].append((marker_fid, build_refr(marker_fid, edid, x, y, z)))

        if is_base:
            if entry["plugin"] != "Fallout4.esm":
                raise ValueError(f"quest base com plugin inesperado: {entry['editor_id']} ({entry['plugin']})")
            base_quest_fids.append(quest_form_id(entry, plugin_index))
            base_marker_fids.append(marker_fid)
        else:
            if entry["plugin"] not in plugin_index:
                raise ValueError(f"quest DLC com plugin inesperado: {entry['editor_id']} ({entry['plugin']})")
            dlc_quest_fids.append(quest_form_id(entry, plugin_index))
            dlc_marker_fids.append(marker_fid)

    # --- Grupos de registros -------------------------------------------------
    glob_group = group(0, b"GLOB", build_glob())

    qust_group = group(0, b"QUST", b"".join([
        build_qust(QUST_BASE_FID, "UQM_QuestController", "UQM Quest Controller (Base)",
                   base_quest_fids, base_marker_fids, QUST_DLC_FID),
        build_qust(QUST_DLC_FID, "UQM_QuestControllerDLC", "UQM Quest Controller (DLC)",
                   dlc_quest_fids, dlc_marker_fids, 0),
    ]))

    masters: dict[str, MasterFile] = {}
    wrld_children = bytearray()
    for ws_name, ws in WORLDSPACES.items():
        src = ws["source"]
        if src not in masters:
            masters[src] = MasterFile(game_data / src)
        master = masters[src]
        ws_children = bytearray()
        ws_children += build_cell(ws, master)
        refr_group = group(8, ws["cell_fid"], b"".join(r for _, r in markers_by_ws[ws_name]))
        cell_children = group(6, ws["cell_fid"], refr_group)
        ws_children += cell_children
        wrld_children += build_wrld(ws, master)
        wrld_children += group(1, ws["ws_fid"], bytes(ws_children))
    wrld_group = group(0, b"WRLD", bytes(wrld_children))

    body = glob_group + qust_group + wrld_group

    # --- Cabecalho TES4 ------------------------------------------------------
    num_records = 1 + 2 + len(WORLDSPACES) * 2 + len(entries)
    next_object_id = FIRST_REFR_FID + len(entries)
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
        "base_quests": len(base),
        "dlc_quests": len(dlc),
        "markers": len(entries),
        "markers_by_worldspace": {k: len(v) for k, v in markers_by_ws.items()},
        "first_marker": f"{FIRST_REFR_FID:08X}",
        "last_marker": f"{FIRST_REFR_FID + len(entries) - 1:08X}",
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
