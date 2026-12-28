#!/usr/bin/env python3
"""Render comparison specimens: Thuluth Hur vs Thuluth Jali Hur."""
import os
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
REG = os.path.join(ROOT, "fonts/ThuluthHur-Regular.ttf")
JALI = os.path.join(ROOT, "fonts/ThuluthJaliHur-Bold.ttf")
OUT = os.path.join(ROOT, "specimen")
os.makedirs(OUT, exist_ok=True)
BG, FG, GOLD, TEAL = (250, 247, 238), (24, 32, 30), (160, 120, 30), (8, 71, 66)

LINES = [
    "بِسْمِ اللَّهِ الرَّحْمَٰنِ الرَّحِيمِ",
    "ٱلْحَمْدُ لِلَّهِ رَبِّ ٱلْعَٰلَمِينَ",
    "الثلثُ الجليُّ خطٌّ عظيمٌ",
    "مُحَمَّدٌ رَسُولُ اللَّهِ ﷺ",
    "اب ت ث ج ح خ د ذ ر ز س ش ص ض",
    "ط ظ ع غ ف ق ك ل م ن ه و ي ة ى",
    "الخطُّ الثلثيُّ الحرُّ ٠١٢٣٤٥٦٧٨٩",
]


def draw_block(d, font_path, label, x_center, y, size=84, step=205):
    d.text((x_center, y), label, font=ImageFont.truetype(font_path, 54),
           fill=GOLD, anchor="ma", direction="rtl", language="ar")
    y += 120
    for t in LINES:
        d.text((x_center, y), t, font=ImageFont.truetype(font_path, size),
               fill=FG, anchor="ma", direction="rtl", language="ar")
        y += step
    return y


# Side-by-side comparison (same text, same size)
img = Image.new("RGB", (2200, 1750), BG)
d = ImageDraw.Draw(img)
d.text((1100, 30), "الثلث الحرّ — مقارنة النسختين",
       font=ImageFont.truetype(JALI, 72), fill=TEAL, anchor="ma",
       direction="rtl", language="ar")
draw_block(d, REG, "الثلث الحرّ (عادي)", 1620, 170, size=76, step=195)
draw_block(d, JALI, "الثلث الجليّ الحرّ (عرض كبير)", 560, 170, size=76, step=195)
d.line([(1100, 170), (1100, 1680)], fill=(200, 190, 160), width=3)
img.save(os.path.join(OUT, "comparison.png"))

# Single-font specimen (regular) + hero (jali)
img = Image.new("RGB", (1800, 1650), BG)
d = ImageDraw.Draw(img)
d.text((900, 40), "الثلث الحرّ", font=ImageFont.truetype(REG, 120),
       fill=TEAL, anchor="ma", direction="rtl", language="ar")
y = 260
for t in LINES:
    d.text((900, y), t, font=ImageFont.truetype(REG, 92), fill=FG,
           anchor="ma", direction="rtl", language="ar")
    y += 195
img.save(os.path.join(OUT, "specimen.png"))

img = Image.new("RGB", (1800, 900), TEAL)
d = ImageDraw.Draw(img)
d.text((900, 120), "الثلث الجليّ الحرّ", font=ImageFont.truetype(JALI, 150),
       fill=(245, 239, 220), anchor="ma", direction="rtl", language="ar")
d.text((900, 470), "بِسْمِ اللَّهِ الرَّحْمَٰنِ الرَّحِيمِ",
       font=ImageFont.truetype(JALI, 110), fill=(220, 190, 110), anchor="ma",
       direction="rtl", language="ar")
img.save(os.path.join(OUT, "jali.png"))
print("specimens written")
