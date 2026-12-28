#!/usr/bin/env python3
"""Build Thuluth Hur (regular) + Thuluth Jali Hur (display bold).

Original OFL derivation — no proprietary font is copied:
  * Thuluth Hur      : Katibeh (OFL) letterforms re-proportioned with a
                       non-linear warp (tall ascenders, deep descender
                       bowls, slight ascender lean, mild condensing),
                       completed with glyphs grafted from Amiri (OFL):
                       missing tashkeel/Quranic marks (with GPOS mark
                       anchors copied from the nearest Katibeh mark) and
                       the Allah / sallallahu / bismillah ligatures.
  * Thuluth Jali Hur : Amiri Bold (OFL) with a stronger warp — bolder,
                       taller, deeper — for large display (jali) use.
Anchors in GPOS/GDEF are warped with the same function as outlines, and
composite glyphs are expanded first, so mark attachment and joining are
preserved exactly. Old hinting is removed (invalid after outline changes).
Sources are downloaded from google/fonts and verified by SHA-256.
"""
import copy
import hashlib
import os
import urllib.request

from fontTools.ttLib import TTFont
from fontTools.ttLib.tables._g_l_y_f import Glyph, GlyphCoordinates
from fontTools.ttLib.tables.ttProgram import Program

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
CACHE = os.path.join(ROOT, "src", ".cache")
OUT = os.path.join(ROOT, "fonts")
os.makedirs(CACHE, exist_ok=True)
os.makedirs(OUT, exist_ok=True)

SOURCES = {
    "Katibeh-Regular.ttf": (
        "https://raw.githubusercontent.com/google/fonts/main/ofl/katibeh/Katibeh-Regular.ttf",
        "334eeadb58eb442734fe7dea87412cbbd8c3fd00294252723aadf19a850cf11f"),
    "Amiri-Regular.ttf": (
        "https://raw.githubusercontent.com/google/fonts/main/ofl/amiri/Amiri-Regular.ttf",
        "ab391c4147d054c48976e98322ad0eefe1427aa0e0502a12a4c75d80a70cfcd7"),
    "Amiri-Bold.ttf": (
        "https://raw.githubusercontent.com/google/fonts/main/ofl/amiri/Amiri-Bold.ttf",
        "cfccb794268e7d573d857e6d6a67f89cf8a053e8ffd85dfa0c8ec1bb36fc4827"),
}


def source(name):
    path = os.path.join(CACHE, name)
    url, want = SOURCES[name]
    if not os.path.exists(path):
        urllib.request.urlretrieve(url, path)
    got = hashlib.sha256(open(path, "rb").read()).hexdigest()
    if got != want:
        raise SystemExit(f"SHA-256 mismatch for {name}: {got} != {want}")
    return path


class Warp:
    """Piecewise vertical warp + condensing + ascender lean."""

    def __init__(self, asc, desc, cond, lean, pivot=280, body=1.05):
        self.asc, self.desc, self.cond, self.lean = asc, desc, cond, lean
        self.pivot, self.body = pivot, body

    def y(self, y):
        if y < 0:
            return y * self.desc
        if y <= self.pivot:
            return y * self.body
        return self.pivot * self.body + (y - self.pivot) * self.asc

    def x(self, x, y):
        return x * self.cond + max(0, y - self.pivot) * self.lean

    def pt(self, x, y):
        return (round(self.x(x, y)), round(self.y(y)))


def expand_and_warp(font, warp):
    glyf, hmtx = font["glyf"], font["hmtx"]
    data = {}
    for name in font.getGlyphOrder():
        gl = glyf[name]
        if gl.numberOfContours != 0:
            coords, end, flags = gl.getCoordinates(glyf)  # expands composites
            data[name] = (list(coords), list(end), list(flags))
    for name, (coords, end, flags) in data.items():
        gl = Glyph()
        gl.coordinates = GlyphCoordinates([warp.pt(x, y) for x, y in coords])
        gl.endPtsOfContours = end
        gl.flags = bytearray(flags)
        gl.numberOfContours = len(end)
        gl.program = Program()
        gl.program.fromBytecode(b"")
        glyf[name] = gl
        gl.recalcBounds(glyf)
    for name in font.getGlyphOrder():
        aw, lsb = hmtx[name]
        hmtx[name] = (round(aw * warp.cond), round(lsb * warp.cond))
    # Warp every anchor / placement in GPOS + GDEF with the same function.
    seen = set()

    def walk(o):
        if id(o) in seen:
            return
        seen.add(id(o))
        tn = type(o).__name__
        if tn == "Anchor" and o.XCoordinate is not None:
            o.XCoordinate, o.YCoordinate = warp.pt(o.XCoordinate, o.YCoordinate)
        elif tn == "ValueRecord":
            for attr, factor in (("XPlacement", warp.cond), ("XAdvance", warp.cond),
                                 ("YPlacement", warp.asc), ("YAdvance", warp.asc)):
                v = getattr(o, attr, 0)
                if v:
                    setattr(o, attr, round(v * factor))
        elif tn == "CaretValue" and getattr(o, "Coordinate", None) is not None:
            o.Coordinate = round(o.Coordinate * warp.cond)
        if hasattr(o, "__dict__"):
            for v in list(vars(o).values()):
                walk(v)
        elif isinstance(o, (list, tuple)):
            for v in o:
                walk(v)

    for tag in ("GPOS", "GDEF"):
        if tag in font:
            walk(font[tag].table)
    for tag in ("fpgm", "prep", "cvt "):
        if tag in font:
            del font[tag]
    font["maxp"].maxZones = 1
    if "DSIG" in font:
        del font["DSIG"]


# --- grafting missing glyphs from Amiri into the Katibeh-based regular ---
MARK_GRAFTS = {0x0618: 0x064E, 0x0619: 0x064F, 0x061A: 0x0650, 0x0657: 0x064F}
LETTER_GRAFTS = [0x061D, 0x061E, 0x0674, 0x06BF, 0x06C0, 0x06E5,
                 0xFDFA, 0xFDF2, 0xFDFD]
EMPTY_GRAFTS = [0x061C, 0xFEFF]


def add_glyph(font, name, coords, end, flags, advance):
    glyf = font["glyf"]
    gl = Glyph()
    if coords:
        gl.coordinates = GlyphCoordinates(coords)
        gl.endPtsOfContours = end
        gl.flags = bytearray(flags)
        gl.numberOfContours = len(end)
    else:
        gl.numberOfContours = 0
    gl.program = Program()
    gl.program.fromBytecode(b"")
    glyf[name] = gl
    gl.recalcBounds(glyf)
    font["hmtx"][name] = (advance, coords and min(c[0] for c in coords) or 0)
    # glyf.__setitem__ already appends to glyphOrder; keep TTFont in sync
    font.setGlyphOrder(list(glyf.glyphOrder))


def graft(font, amiri, warp):
    cmap = font.getBestCmap()
    acmap = amiri.getBestCmap()
    aglyf = amiri["glyf"]

    def amiri_coords(cp):
        name = acmap[cp]
        coords, end, flags = aglyf[name].getCoordinates(aglyf)
        return list(coords), list(end), list(flags), amiri["hmtx"][name][0]

    # reference mark anchors (already warped) from GPOS
    def mark_anchor(ref_name):
        found = []
        seen = set()

        def walk(o):
            if id(o) in seen or found:
                return
            seen.add(id(o))
            if type(o).__name__ in ("MarkBasePos", "MarkLigPos"):
                if ref_name in o.MarkCoverage.glyphs:
                    r = o.MarkArray.MarkRecord[o.MarkCoverage.glyphs.index(ref_name)]
                    found.append((r.MarkAnchor.XCoordinate, r.MarkAnchor.YCoordinate))
                    return
            if hasattr(o, "__dict__"):
                for v in vars(o).values():
                    walk(v)
            elif isinstance(o, (list, tuple)):
                for v in o:
                    walk(v)

        walk(font["GPOS"].table)
        return found[0]

    new_marks = {}  # glyph name -> reference glyph name
    for cp, ref_cp in MARK_GRAFTS.items():
        if cp in cmap:
            continue
        coords, end, flags, _ = amiri_coords(cp)
        ref_name = cmap[ref_cp]
        ax, ay = mark_anchor(ref_name)
        # shrink Amiri's high-floating mark to Katibeh proportions, then
        # place it against the copied anchor (above: bottom at anchor+15,
        # below: top at anchor-15).
        scaled = [(x * 0.66, y * 0.58) for x, y in coords]
        xs = [p[0] for p in scaled]
        ys = [p[1] for p in scaled]
        dx = ax - (min(xs) + max(xs)) / 2
        dy = (ay + 15 - min(ys)) if ay >= 0 else (ay - 15 - max(ys))
        placed = [(round(x + dx), round(y + dy)) for x, y in scaled]
        name = f"uni{cp:04X}"
        add_glyph(font, name, placed, end, flags, 0)
        new_marks[name] = ref_name

    for cp in LETTER_GRAFTS:
        if cp in cmap:
            continue
        coords, end, flags, adv = amiri_coords(cp)
        scale = 0.8 if cp == 0xFDFD else 0.92
        warped = [warp.pt(x * scale, y * scale) for x, y in coords]
        add_glyph(font, f"uni{cp:04X}", warped, end, flags,
                  round(adv * scale * warp.cond))

    for cp in EMPTY_GRAFTS:
        if cp not in cmap:
            add_glyph(font, f"uni{cp:04X}", [], [], [], 0)

    # cmap entries (unicode subtables only)
    for cp in list(MARK_GRAFTS) + LETTER_GRAFTS + EMPTY_GRAFTS:
        for st in font["cmap"].tables:
            if st.platformID in (0, 3) and st.format in (4, 12):
                st.cmap[cp] = f"uni{cp:04X}"

    # GPOS: copy the reference mark's record into every mark subtable
    seen = set()

    def walk(o):
        if id(o) in seen:
            return
        seen.add(id(o))
        tn = type(o).__name__
        cov = arr = None
        if tn in ("MarkBasePos", "MarkLigPos"):
            cov, arr = o.MarkCoverage, o.MarkArray
        elif tn == "MarkMarkPos":
            cov, arr = o.Mark1Coverage, o.Mark1Array
        if cov is not None:
            for new_name, ref_name in new_marks.items():
                if ref_name in cov.glyphs and new_name not in cov.glyphs:
                    rec = copy.deepcopy(
                        arr.MarkRecord[cov.glyphs.index(ref_name)])
                    cov.glyphs.append(new_name)
                    arr.MarkRecord.append(rec)
                    arr.MarkCount = len(arr.MarkRecord)
        if hasattr(o, "__dict__"):
            for v in list(vars(o).values()):
                walk(v)
        elif isinstance(o, (list, tuple)):
            for v in o:
                walk(v)

    walk(font["GPOS"].table)

    # GDEF glyph classes: marks = 3, grafted letters/ligatures = 1
    gdef = font["GDEF"].table
    if gdef.GlyphClassDef is not None:
        for name in new_marks:
            gdef.GlyphClassDef.classDefs[name] = 3
        for cp in LETTER_GRAFTS:
            gdef.GlyphClassDef.classDefs[f"uni{cp:04X}"] = 1
    if gdef.MarkAttachClassDef is not None:
        for name, ref in new_marks.items():
            if ref in gdef.MarkAttachClassDef.classDefs:
                gdef.MarkAttachClassDef.classDefs[name] = \
                    gdef.MarkAttachClassDef.classDefs[ref]


COPYRIGHT = (
    "Copyright 2015, 2016 KB-Studio (www.k-b-studio.com|tarobish@gmail.com). "
    "Copyright 2015, 2016 Lasse Fister (lasse@graphicore.de). "
    "Copyright 2015, 2016 Eduardo Tunni (edu@tipo.net.ar). "
    "Copyright 2010-2022 The Amiri Project Authors (https://github.com/aliftype/amiri). "
    "Copyright 2026 Hamza (owlsfiles-ai) for the Thuluth Hur modifications.")


def finish(font, warp, family, family_ar, style, ps, ascent, descent, desc):
    glyf = font["glyf"]
    bounds = [glyf[n] for n in font.getGlyphOrder() if glyf[n].numberOfContours]
    ymax = max(g.yMax for g in bounds)
    ymin = min(g.yMin for g in bounds)
    hhea = font["hhea"]
    hhea.ascent, hhea.descent, hhea.lineGap = ascent, descent, 120
    os2 = font["OS/2"]
    os2.sTypoAscender, os2.sTypoDescender, os2.sTypoLineGap = ascent, descent, 120
    os2.usWinAscent, os2.usWinDescent = max(ascent, ymax), max(-descent, -ymin)
    if os2.version < 4:
        os2.version = 4
    os2.fsSelection |= 1 << 7  # USE_TYPO_METRICS
    if os2.sCapHeight:
        os2.sCapHeight = round(warp.y(os2.sCapHeight))
    if getattr(os2, "sxHeight", 0):
        os2.sxHeight = round(warp.y(os2.sxHeight))
    font["head"].fontRevision = 0.1
    full = f"{family} {style}"
    names = {
        0: COPYRIGHT, 1: family, 2: style,
        3: f"0.1.0;OWLS;{ps}", 4: full, 5: "Version 0.1.0", 6: ps,
        7: f"{family} is a trademark of its authors.",
        8: "Hamza (owlsfiles-ai)", 9: "Hamza (owlsfiles-ai)",
        10: desc,
        11: "https://github.com/owlsfiles-ai/thuluth-font",
        12: "https://github.com/owlsfiles-ai/thuluth-font",
        13: ("This Font Software is licensed under the SIL Open Font License, "
             "Version 1.1. This Font Software is distributed on an \"AS IS\" "
             "BASIS, WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either "
             "express or implied. See the SIL Open Font License for the "
             "specific language, permissions and limitations governing your "
             "use of this Font Software."),
        14: "https://openfontlicense.org",
        16: family, 17: style, 19: "بِسْمِ اللَّهِ الرَّحْمَٰنِ الرَّحِيمِ",
    }
    # drop stale name records from the source font, then write ours
    font["name"].names = [n for n in font["name"].names if n.nameID not in names]
    for nid, val in names.items():
        font["name"].setName(val, nid, 3, 1, 0x409)
        if all(ord(c) < 128 for c in val):
            font["name"].setName(val, nid, 1, 0, 0)
    font["name"].setName(family_ar, 1, 3, 1, 0x401)
    font["name"].setName(f"{family_ar} {style}", 4, 3, 1, 0x401)
    ttf = os.path.join(OUT, ps + ".ttf")
    font.save(ttf)
    font.flavor = "woff2"
    font.save(os.path.join(OUT, ps + ".woff2"))
    print(ps, os.path.getsize(ttf), "bytes; glyphs", font["maxp"].numGlyphs,
          "cmap", len(font.getBestCmap()), "ymax", ymax, "ymin", ymin)


def main():
    amiri = TTFont(source("Amiri-Regular.ttf"))

    # 1) Thuluth Hur — regular: Katibeh re-proportioned + Amiri grafts
    warp = Warp(asc=1.32, desc=1.20, cond=0.95, lean=0.04)
    f = TTFont(source("Katibeh-Regular.ttf"))
    expand_and_warp(f, warp)
    graft(f, amiri, warp)
    finish(f, warp, "Thuluth Hur", "الثلث الحر", "Regular", "ThuluthHur-Regular",
           ascent=1120, descent=-640,
           desc=("Free Thuluth-style Arabic font: Katibeh (OFL) re-proportioned "
                 "with tall ascenders and deep bowls, completed with Amiri "
                 "(OFL) tashkeel and ligature glyphs. Built by an AI agent "
                 "(owlsfiles-ai) with human review; not a facsimile of "
                 "classical Thuluth and not copied from any proprietary font."))

    # 2) Thuluth Jali Hur — display: Amiri Bold, stronger warp
    warp = Warp(asc=1.38, desc=1.22, cond=0.93, lean=0.05)
    f = TTFont(source("Amiri-Bold.ttf"))
    expand_and_warp(f, warp)
    finish(f, warp, "Thuluth Jali Hur", "الثلث الجلي الحر", "Bold",
           "ThuluthJaliHur-Bold", ascent=1280, descent=-760,
           desc=("Free Jali (large display) Thuluth-style Arabic font: Amiri "
                 "Bold (OFL) re-proportioned with very tall ascenders, deep "
                 "descender bowls and stacked vocalisation. Built by an AI "
                 "agent (owlsfiles-ai) with human review; not a facsimile of "
                 "classical Thuluth and not copied from any proprietary font."))


if __name__ == "__main__":
    main()
