"""Packs a sculpted car into js/models/<car>.js for js/carmodel.js. Needs numpy only, not bpy.

    write(path, title, header, parts)
    header: {L, W, foot, wsX, hubs: {f: [x,y,z], r: [x,y,z]}, glow: [[x,y,z,rz,ry], ...], mats: {slot: {c: "#rrggbb", r, m, paint, carbon, flake}}}
    parts:  [{lod: "hi"|"lo", at: "body"|"wf"|"wr", slot, sym: 0|1, pos: (N,3) metres, nor: (N,3), ao: (N,) 1 = open, tri: (M,3)}]

Axes: x forward, y up from the road, z to the car's right. sym 1: only the z >= 0 half is given, the game mirrors it.
Wheel parts (wf, wr) are about the hub centre and made for the right wheel; the game mirrors them for the left.
Each part, at byte offset o of the unzipped data: int16 xyz (1/10000 m), padded to 4; int8 normal and occlusion (127);
uint16 or uint32 indices (w bytes each), padded to 4. The same input always writes the same bytes.
"""
import base64, gzip, json
from pathlib import Path
import numpy as np


def _pad(b):
    return b + b"\0" * (-len(b) % 4)


def _spread(v):                                       # bits of a 10-bit number, two apart, for Morton order
    v = (v | v << 16) & 0x030000FF
    v = (v | v << 8) & 0x0300F00F
    v = (v | v << 4) & 0x030C30C3
    return (v | v << 2) & 0x09249249


def _clean(part):
    """quantise, weld equal corners, drop degenerate triangles, order for gzip"""
    pos = np.asarray(part["pos"], np.float64).reshape(-1, 3)
    nor = np.asarray(part["nor"], np.float64).reshape(-1, 3)
    ao = np.asarray(part["ao"], np.float64).reshape(-1)
    tri = np.asarray(part["tri"], np.int64).reshape(-1, 3)
    name = f'{part["lod"]}/{part["at"]}/{part["slot"]}'
    assert len(pos) == len(nor) == len(ao), f"{name}: pos, nor and ao differ in length"
    assert np.isfinite(pos).all() and np.isfinite(nor).all() and np.isfinite(ao).all(), f"{name}: not finite"
    assert not len(tri) or (tri.min() >= 0 and tri.max() < len(pos)), f"{name}: index out of range"
    q = np.rint(pos * 10000)
    assert not len(q) or np.abs(q).max() <= 32767, f"{name}: a corner is more than 3.27 m out"
    length = np.linalg.norm(nor, axis=1, keepdims=True)
    unit = np.where(length > 1e-9, nor / np.maximum(length, 1e-9), [0.0, 1.0, 0.0])
    row = np.column_stack([q, np.rint(unit * 127), np.rint(np.clip(ao, 0, 1) * 127)]).astype(np.int64)
    row, back = np.unique(row, axis=0, return_inverse=True)
    tri = back.reshape(-1)[tri]
    p = row[:, :3]
    area = np.cross(p[tri[:, 1]] - p[tri[:, 0]], p[tri[:, 2]] - p[tri[:, 0]])
    tri = tri[(area != 0).any(axis=1)]
    if len(tri):
        mid = p[tri].mean(axis=1)
        cell = ((mid - mid.min(axis=0)) / max(float(np.ptp(mid, axis=0).max()), 1.0) * 1023).astype(np.int64)
        tri = tri[np.argsort(_spread(cell[:, 0]) | _spread(cell[:, 1]) << 1 | _spread(cell[:, 2]) << 2, kind="stable")]
    used, first = np.unique(tri.reshape(-1), return_index=True)
    order = used[np.argsort(first)]                    # corners numbered as they are first used
    number = np.zeros(len(row), np.int64)
    number[order] = np.arange(len(order))
    return row[order], number[tri]


def _round(v):
    if isinstance(v, dict):
        return {k: _round(x) for k, x in v.items()}
    if isinstance(v, (list, tuple, np.ndarray)):
        return [_round(x) for x in v]
    if isinstance(v, (float, np.floating)):
        return round(float(v), 5)
    if isinstance(v, np.integer):
        return int(v)
    return v


def write(path, title, header, parts):
    data, table, count = bytearray(), [], {"hi": 0, "lo": 0}
    for part in parts:
        row, tri = _clean(part)
        if not len(tri):
            continue
        assert part["slot"] in header["mats"], f'no material for slot {part["slot"]}'
        assert part["at"] in ("body", "wf", "wr") and part["lod"] in count, f"bad part {part['at']} {part['lod']}"
        sym = 1 if part.get("sym") and part["at"] == "body" else 0
        assert part["at"] == "body" or not part.get("sym"), "wheel parts can't be sym"
        v, w = len(row), 2 if len(row) <= 65535 else 4
        table.append({"lod": part["lod"], "at": part["at"], "n": part["slot"], "sym": sym, "v": v, "i": tri.size, "w": w, "o": len(data)})
        data += _pad(row[:, :3].astype("<i2").tobytes())
        data += row[:, 3:].astype(np.int8).tobytes()
        data += _pad(tri.astype("<u2" if w == 2 else "<u4").tobytes())
        count[part["lod"]] += len(tri) * (2 if sym or part["at"] != "body" else 1)
    car = dict(_round(header), parts=table)
    text = (f"// GENERATED {title}: never edit by hand, made by tools/blender/one1.py with carpack.py.\n"
            f"export const CAR = {json.dumps(car, separators=(',', ':'))};\n"
            f'export const DATA = "{base64.b64encode(gzip.compress(bytes(data), 9, mtime=0)).decode()}";\n')
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(text.encode())
    print(f"{path.name}: {count['hi']} triangles hi, {count['lo']} lo, {len(text.encode()) / 1024:.1f} KB")
