#!/usr/bin/env python3
"""Verify coverage, names and shaping-critical tables of both fonts."""
import os
import sys
from fontTools.ttLib import TTFont

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
REQUIRED = (
    list(range(0x0621, 0x064B))          # Arabic letters
    + list(range(0x064B, 0x0660))        # tashkeel incl. shadda/sukun
    + [0x0670, 0x0671, 0x0640]           # superscript alef, wasla, tatweel
    + list(range(0x06D6, 0x06EE))        # Quranic marks
    + list(range(0x0660, 0x066A))        # Arabic-Indic digits
    + list(range(0x06F0, 0x06FA))        # Extended Arabic-Indic digits
    + [0xFDFA, 0xFDF2, 0xFDFD]           # sallallahu / Allah / bismillah
)
ok = True
for ps in ("ThuluthHur-Regular", "ThuluthJaliHur-Bold"):
    for ext in ("ttf", "woff2"):
        path = os.path.join(ROOT, "fonts", f"{ps}.{ext}")
        f = TTFont(path)
        cmap = f.getBestCmap()
        missing = [c for c in REQUIRED if c not in cmap]
        feats = [r.FeatureTag for r in f["GSUB"].table.FeatureList.FeatureRecord]
        print(f"{ps}.{ext}: family={f['name'].getDebugName(1)!r} "
              f"glyphs={f['maxp'].numGlyphs} cmap={len(cmap)} "
              f"missing_required={[hex(c) for c in missing]} "
              f"init/medi/fina={'init' in feats}/{'medi' in feats}/{'fina' in feats} "
              f"hhea={f['hhea'].ascent}/{f['hhea'].descent} "
              f"size={os.path.getsize(path)}")
        if missing or "init" not in feats:
            ok = False
print("OK" if ok else "FAILED")
sys.exit(0 if ok else 1)
