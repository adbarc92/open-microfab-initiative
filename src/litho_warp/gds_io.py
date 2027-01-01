"""Pure-Python IEEE/Calma binary GDSII stream (.gds) writer and reader.

Supports standard GDSII library/structure/boundary records using 8-byte
IBM-floating-point real64 encoding for UNITS and 32-bit signed big-endian
integer coordinates in database units (default 1 nm).
"""

from __future__ import annotations

import math
import struct
from collections.abc import Mapping, Sequence
from pathlib import Path
from typing import Any

# GDSII 2-byte record headers (record_type << 8 | data_type)
_HEADER = 0x0002
_BGNLIB = 0x0102
_LIBNAME = 0x0206
_UNITS = 0x0305
_ENDLIB = 0x0400
_BGNSTR = 0x0502
_STRNAME = 0x0606
_ENDSTR = 0x0700
_BOUNDARY = 0x0800
_ENDEL = 0x1100
_LAYER = 0x0D02
_DATATYPE = 0x0E02
_XY = 0x1003


def _pack_gds_real64(value: float) -> bytes:
    """Encode an IEEE float into 8-byte GDSII excess-64 base-16 floating point."""
    if value == 0.0:
        return b"\x00" * 8
    sign = 0x80 if value < 0 else 0x00
    v = abs(float(value))
    exp = 0
    while v >= 1.0:
        v /= 16.0
        exp += 1
    while v < 1.0 / 16.0:
        v *= 16.0
        exp -= 1
    exp_byte = sign | ((exp + 64) & 0x7F)
    mantissa = round(v * (1 << 56))
    if mantissa >= (1 << 56):
        mantissa >>= 4
        exp_byte = sign | ((exp + 65) & 0x7F)
    return bytes([exp_byte]) + mantissa.to_bytes(7, "big")


def _unpack_gds_real64(raw: bytes) -> float:
    """Decode 8-byte GDSII excess-64 base-16 floating point."""
    if raw == b"\x00" * 8:
        return 0.0
    sign = -1.0 if (raw[0] & 0x80) else 1.0
    exp = (raw[0] & 0x7F) - 64
    mantissa = int.from_bytes(raw[1:8], "big") / float(1 << 56)
    return sign * mantissa * (16.0**exp)


def _record(code: int, payload: bytes = b"") -> bytes:
    if len(payload) % 2:
        payload += b"\x00"
    return struct.pack(">HH", 4 + len(payload), code) + payload


def _ascii_record(code: int, text: str) -> bytes:
    raw = text.encode("ascii")
    if len(raw) % 2:
        raw += b"\x00"
    return _record(code, raw)


def write_gds(
    path: str | Path,
    cells: Mapping[str, Sequence[Mapping[str, Any]]],
    lib_name: str = "OPEN_MICROFAB",
    user_unit_m: float = 1e-6,
    db_unit_m: float = 1e-9,
) -> Path:
    """Write ``cells`` (micron coordinates) to a valid binary GDSII stream file."""
    if not (math.isfinite(user_unit_m) and user_unit_m > 0 and math.isfinite(db_unit_m) and db_unit_m > 0):
        raise ValueError("user_unit_m and db_unit_m must be positive and finite")
    scale_to_db = user_unit_m / db_unit_m
    user_units_per_db = db_unit_m / user_unit_m
    ts = struct.pack(">12h", 2027, 1, 1, 0, 0, 0, 2027, 1, 1, 0, 0, 0)

    chunks = [
        _record(_HEADER, struct.pack(">h", 600)),
        _record(_BGNLIB, ts),
        _ascii_record(_LIBNAME, lib_name),
        _record(_UNITS, _pack_gds_real64(user_units_per_db) + _pack_gds_real64(db_unit_m)),
    ]

    for cell_name, polygons in cells.items():
        chunks.append(_record(_BGNSTR, ts))
        chunks.append(_ascii_record(_STRNAME, cell_name))
        for poly in polygons:
            layer = int(poly["layer"])
            datatype = int(poly.get("datatype", 0))
            pts = [(float(x), float(y)) for x, y in poly["points"]]
            if len(pts) < 3:
                raise ValueError(f"polygon in cell {cell_name!r} needs at least 3 vertices")
            if pts[0] != pts[-1]:
                pts.append(pts[0])
            coords = []
            for x, y in pts:
                coords.append(int(round(x * scale_to_db)))
                coords.append(int(round(y * scale_to_db)))
            chunks.append(_record(_BOUNDARY))
            chunks.append(_record(_LAYER, struct.pack(">h", layer)))
            chunks.append(_record(_DATATYPE, struct.pack(">h", datatype)))
            chunks.append(_record(_XY, struct.pack(f">{len(coords)}i", *coords)))
            chunks.append(_record(_ENDEL))
        chunks.append(_record(_ENDSTR))

    chunks.append(_record(_ENDLIB))
    out = Path(path)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_bytes(b"".join(chunks))
    return out


def read_gds(path: str | Path) -> dict[str, Any]:
    """Read a binary GDSII stream file back into micron-coordinate polygon dicts."""
    data = Path(path).read_bytes()
    pos = 0
    lib_name = ""
    user_units_per_db = 1e-3
    db_unit_m = 1e-9
    cells: dict[str, list[dict[str, Any]]] = {}
    cur_cell: str | None = None
    in_boundary = False
    cur_layer = 0
    cur_datatype = 0
    cur_pts: list[tuple[float, float]] = []

    while pos < len(data):
        if pos + 4 > len(data):
            raise ValueError("truncated GDSII record header")
        rec_len, code = struct.unpack_from(">HH", data, pos)
        if rec_len < 4 or pos + rec_len > len(data):
            raise ValueError(f"invalid GDSII record length {rec_len} at offset {pos}")
        payload = data[pos + 4 : pos + rec_len]
        pos += rec_len

        if code == _LIBNAME:
            lib_name = payload.rstrip(b"\x00").decode("ascii")
        elif code == _UNITS:
            user_units_per_db = _unpack_gds_real64(payload[0:8])
            db_unit_m = _unpack_gds_real64(payload[8:16])
        elif code == _STRNAME:
            cur_cell = payload.rstrip(b"\x00").decode("ascii")
            cells.setdefault(cur_cell, [])
        elif code == _ENDSTR:
            cur_cell = None
        elif code == _BOUNDARY:
            in_boundary = True
            cur_layer = 0
            cur_datatype = 0
            cur_pts = []
        elif code == _LAYER and in_boundary:
            (cur_layer,) = struct.unpack(">h", payload)
        elif code == _DATATYPE and in_boundary:
            (cur_datatype,) = struct.unpack(">h", payload)
        elif code == _XY and in_boundary:
            n_ints = len(payload) // 4
            vals = struct.unpack(f">{n_ints}i", payload)
            cur_pts = [
                (vals[i] * user_units_per_db, vals[i + 1] * user_units_per_db)
                for i in range(0, n_ints, 2)
            ]
        elif code == _ENDEL and in_boundary:
            if cur_cell is not None:
                cells[cur_cell].append(
                    {"layer": cur_layer, "datatype": cur_datatype, "points": cur_pts}
                )
            in_boundary = False
        elif code == _ENDLIB:
            break

    user_unit_m = db_unit_m / user_units_per_db if user_units_per_db else 1e-6
    return {
        "lib_name": lib_name,
        "user_unit_m": user_unit_m,
        "db_unit_m": db_unit_m,
        "cells": cells,
    }
