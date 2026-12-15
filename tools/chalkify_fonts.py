#!/usr/bin/env python3
"""Build ChalkEulerMath by roughening the outlines of Euler Math (SIL OFL 1.1).

Only needed if you want to change how rough the math font looks. Requires a TeX
installation with the euler-math package. Run from anywhere:

    uv run --with fonttools python3 tools/chalkify_fonts.py
"""

from __future__ import annotations

import hashlib
import math
import subprocess
from pathlib import Path
from typing import Iterable

from fontTools.fontBuilder import FontBuilder
from fontTools.pens.boundsPen import BoundsPen
from fontTools.pens.recordingPen import RecordingPen
from fontTools.pens.t2CharStringPen import T2CharStringPen
from fontTools.ttLib import TTFont

ROOT = Path(__file__).resolve().parent.parent
FONTS_DIR = ROOT / "chalky" / "fonts"


def kpsewhich(name: str) -> Path:
    found = subprocess.run(["kpsewhich", name], capture_output=True, text=True).stdout.strip()
    if not found:
        raise SystemExit(f"{name} not found: install the euler-math TeX package")
    return Path(found)


JOBS = [
    {
        "src": kpsewhich("Euler-Math.otf"),
        "dst": FONTS_DIR / "ChalkEulerMath-Regular.otf",
        "family": "ChalkEulerMath",
        "subfamily": "Regular",
        "ps_name": "ChalkEulerMath-Regular",
        "full_name": "ChalkEulerMath Regular",
        "amp": 5.5,
        "pinned_amp": 3.0,
        "step_len": 40.0,
    },
]


def det_noise(gname: str, contour_idx: int, seg_idx: int, step_idx: int) -> float:
    """Deterministic smooth-ish value in [-1, 1] seeded by glyph/segment indices."""
    key = f"{gname}:{contour_idx}:{seg_idx}:{step_idx}".encode("utf-8")
    digest = hashlib.blake2b(key, digest_size=8).digest()
    val = int.from_bytes(digest, "little") / float(2**64 - 1)
    # Blend two adjacent hashes slightly for organic variation without jagged spikes
    key2 = f"{gname}:{contour_idx}:{seg_idx}:{step_idx - 1}".encode("utf-8")
    digest2 = hashlib.blake2b(key2, digest_size=8).digest()
    val2 = int.from_bytes(digest2, "little") / float(2**64 - 1)
    blended = 0.72 * val + 0.28 * val2
    return 2.0 * blended - 1.0


def eval_cubic(p0, p1, p2, p3, t: float):
    mt = 1.0 - t
    x = mt**3 * p0[0] + 3 * mt**2 * t * p1[0] + 3 * mt * t**2 * p2[0] + t**3 * p3[0]
    y = mt**3 * p0[1] + 3 * mt**2 * t * p1[1] + 3 * mt * t**2 * p2[1] + t**3 * p3[1]
    return (x, y)


def eval_cubic_tangent(p0, p1, p2, p3, t: float):
    mt = 1.0 - t
    dx = 3 * mt**2 * (p1[0] - p0[0]) + 6 * mt * t * (p2[0] - p1[0]) + 3 * t**2 * (p3[0] - p2[0])
    dy = 3 * mt**2 * (p1[1] - p0[1]) + 6 * mt * t * (p2[1] - p1[1]) + 3 * t**2 * (p3[1] - p2[1])
    return (dx, dy)


def eval_quad(p0, p1, p2, t: float):
    mt = 1.0 - t
    x = mt**2 * p0[0] + 2 * mt * t * p1[0] + t**2 * p2[0]
    y = mt**2 * p0[1] + 2 * mt * t * p1[1] + t**2 * p2[1]
    return (x, y)


def eval_quad_tangent(p0, p1, p2, t: float):
    mt = 1.0 - t
    dx = 2 * mt * (p1[0] - p0[0]) + 2 * t * (p2[0] - p1[0])
    dy = 2 * mt * (p1[1] - p0[1]) + 2 * t * (p2[1] - p1[1])
    return (dx, dy)


def dist(a, b) -> float:
    return math.hypot(b[0] - a[0], b[1] - a[1])


def collect_pinned_math_glyphs(font: TTFont) -> set[str]:
    pinned: set[str] = set()
    if "MATH" not in font:
        return pinned
    math_table = font["MATH"].table
    mv = getattr(math_table, "MathVariants", None)
    if mv is None:
        return pinned
    for attr in ("VertGlyphConstruction", "HorizGlyphConstruction"):
        constructions = getattr(mv, attr, None) or []
        for cons in constructions:
            ga = getattr(cons, "GlyphAssembly", None)
            if ga is not None:
                for part in getattr(ga, "PartRecords", None) or []:
                    if getattr(part, "glyph", None):
                        pinned.add(part.glyph)
            for rec in getattr(cons, "MathGlyphVariantRecord", None) or []:
                if getattr(rec, "VariantGlyph", None):
                    pinned.add(rec.VariantGlyph)
    return pinned


def split_contours(ops: list[tuple]) -> list[list[tuple]]:
    contours: list[list[tuple]] = []
    cur: list[tuple] = []
    for op, args in ops:
        if op == "moveTo":
            if cur:
                contours.append(cur)
            cur = [(op, args)]
        else:
            cur.append((op, args))
            if op in ("closePath", "endPath"):
                contours.append(cur)
                cur = []
    if cur:
        contours.append(cur)
    return contours


def chalkify_contour(
    contour: list[tuple],
    gname: str,
    contour_idx: int,
    amp: float,
    step_len: float,
) -> list[tuple[int, int]] | None:
    if not contour or contour[0][0] != "moveTo":
        return None
    start_pt = contour[0][1][0]
    curr = start_pt
    pts: list[tuple[float, float]] = [start_pt]

    for seg_idx, (op, args) in enumerate(contour[1:]):
        if op == "lineTo":
            p1 = args[0]
            seg_len = dist(curr, p1)
            n_steps = max(2, int(math.ceil(seg_len / step_len)))
            dx = p1[0] - curr[0]
            dy = p1[1] - curr[1]
            norm = math.hypot(dx, dy)
            nx, ny = (-dy / norm, dx / norm) if norm > 1e-6 else (0.0, 0.0)
            for k in range(1, n_steps):
                t = k / n_steps
                bx = curr[0] + t * dx
                by = curr[1] + t * dy
                disp = amp * math.sin(math.pi * t) * det_noise(gname, contour_idx, seg_idx, k)
                pts.append((bx + disp * nx, by + disp * ny))
            pts.append(p1)
            curr = p1
        elif op == "curveTo":
            p1, p2, p3 = args
            # Approximate arc length using control polygon
            approx_len = dist(curr, p1) + dist(p1, p2) + dist(p2, p3)
            n_steps = max(3, int(math.ceil(approx_len / step_len)))
            for k in range(1, n_steps):
                t = k / n_steps
                bx, by = eval_cubic(curr, p1, p2, p3, t)
                tx, ty = eval_cubic_tangent(curr, p1, p2, p3, t)
                norm = math.hypot(tx, ty)
                nx, ny = (-ty / norm, tx / norm) if norm > 1e-6 else (0.0, 0.0)
                disp = amp * math.sin(math.pi * t) * det_noise(gname, contour_idx, seg_idx, k)
                pts.append((bx + disp * nx, by + disp * ny))
            pts.append(p3)
            curr = p3
        elif op == "qCurveTo":
            # RecordingPen on CFF shouldn't emit qCurveTo, but handle safely
            p1, p2 = args[0], args[-1]
            approx_len = dist(curr, p1) + dist(p1, p2)
            n_steps = max(3, int(math.ceil(approx_len / step_len)))
            for k in range(1, n_steps):
                t = k / n_steps
                bx, by = eval_quad(curr, p1, p2, t)
                tx, ty = eval_quad_tangent(curr, p1, p2, t)
                norm = math.hypot(tx, ty)
                nx, ny = (-ty / norm, tx / norm) if norm > 1e-6 else (0.0, 0.0)
                disp = amp * math.sin(math.pi * t) * det_noise(gname, contour_idx, seg_idx, k)
                pts.append((bx + disp * nx, by + disp * ny))
            pts.append(p2)
            curr = p2
        elif op in ("closePath", "endPath"):
            # Also subdivide implicit closing segment if long
            seg_len = dist(curr, start_pt)
            if seg_len > step_len * 0.75:
                n_steps = max(2, int(math.ceil(seg_len / step_len)))
                dx = start_pt[0] - curr[0]
                dy = start_pt[1] - curr[1]
                norm = math.hypot(dx, dy)
                nx, ny = (-dy / norm, dx / norm) if norm > 1e-6 else (0.0, 0.0)
                for k in range(1, n_steps):
                    t = k / n_steps
                    bx = curr[0] + t * dx
                    by = curr[1] + t * dy
                    disp = amp * math.sin(math.pi * t) * det_noise(gname, contour_idx, seg_idx, k)
                    pts.append((bx + disp * nx, by + disp * ny))
            break

    # Round to integer coordinates and drop consecutive duplicates
    rounded: list[tuple[int, int]] = []
    for x, y in pts:
        ix, iy = int(round(x)), int(round(y))
        if not rounded or (ix, iy) != rounded[-1]:
            rounded.append((ix, iy))
    if len(rounded) > 1 and rounded[-1] == rounded[0]:
        rounded.pop()
    if len(rounded) < 3:
        return None
    return rounded


def update_names(font: TTFont, job: dict) -> None:
    family = job["family"]
    subfamily = job["subfamily"]
    ps_name = job["ps_name"]
    full_name = job["full_name"]
    unique_id = f"1.000;CHLK;{ps_name}"

    name_table = font["name"]
    # Remove existing records for target nameIDs across platforms and rewrite clean Unicode/Win/Mac entries
    target_ids = {1, 2, 3, 4, 6, 16, 17}
    name_table.names = [r for r in name_table.names if r.nameID not in target_ids]

    entries = {
        1: family,
        2: subfamily,
        3: unique_id,
        4: full_name,
        6: ps_name,
        16: family,
        17: subfamily,
    }
    for nid, text in entries.items():
        # Windows Unicode BMP
        name_table.setName(text, nid, 3, 1, 0x0409)
        # Mac Roman
        name_table.setName(text, nid, 1, 0, 0)

    cff_table = font["CFF "].cff
    cff_table.fontNames = [ps_name]
    top_dict = cff_table.topDictIndex[0]
    top_dict.FullName = full_name
    top_dict.FamilyName = family
    top_dict.Weight = "Bold" if "Bold" in subfamily else "Regular"


def process_font(job: dict) -> None:
    src: Path = job["src"]
    dst: Path = job["dst"]
    dst.parent.mkdir(parents=True, exist_ok=True)

    font = TTFont(src)
    upm = float(font["head"].unitsPerEm)
    scale = upm / 1000.0
    amp = job["amp"] * scale
    pinned_amp = job["pinned_amp"] * scale
    step_len = job["step_len"] * scale

    pinned_glyphs = collect_pinned_math_glyphs(font)
    glyph_set = font.getGlyphSet()
    hmtx = font["hmtx"]
    cff = font["CFF "].cff
    top_dict = cff.topDictIndex[0]
    char_strings = top_dict.CharStrings

    modified_count = 0
    skipped_count = 0

    for gname in font.getGlyphOrder():
        if gname == ".notdef":
            skipped_count += 1
            continue

        bpen = BoundsPen(glyph_set)
        glyph_set[gname].draw(bpen)
        if bpen.bounds is None:
            skipped_count += 1
            continue

        xmin, ymin, xmax, ymax = bpen.bounds
        if (xmax - xmin) < 40 * scale or (ymax - ymin) < 40 * scale:
            skipped_count += 1
            continue

        rpen = RecordingPen()
        glyph_set[gname].draw(rpen)
        contours = split_contours(rpen.value)
        if not contours:
            skipped_count += 1
            continue

        g_amp = pinned_amp if gname in pinned_glyphs else amp
        adv_width = hmtx[gname][0]
        t2_pen = T2CharStringPen(adv_width, None)

        drew_any = False
        for c_idx, contour in enumerate(contours):
            poly = chalkify_contour(contour, gname, c_idx, g_amp, step_len)
            if poly is None:
                continue
            t2_pen.moveTo(poly[0])
            for pt in poly[1:]:
                t2_pen.lineTo(pt)
            t2_pen.closePath()
            drew_any = True

        if not drew_any:
            skipped_count += 1
            continue

        char_strings[gname] = t2_pen.getCharString(
            private=top_dict.Private,
            globalSubrs=cff.GlobalSubrs,
        )
        modified_count += 1

    update_names(font, job)
    font.save(dst)

    # Sanity-check reload
    check = TTFont(dst)
    has_math = "MATH" in check
    if "Euler" in dst.name and not has_math:
        raise RuntimeError(f"MATH table missing in {dst}")
    print(
        f"Wrote {dst.name} ({dst.stat().st_size / 1024:.1f} KB) | "
        f"modified={modified_count}, skipped={skipped_count}, MATH={has_math}"
    )


if __name__ == "__main__":
    for job in JOBS:
        process_font(job)
