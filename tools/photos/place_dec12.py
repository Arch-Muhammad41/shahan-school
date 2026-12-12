"""2026-12-12: add the '12-12' batch (older structure-stage photos re-sent over WhatsApp) to the end of their stages.
usage: python -I -X utf8 place_dec12.py <Desktop/12-12> <site dir>   (run once)
Index numbers are positions in the folder sorted by file name.
Left out: 22 (= s2/43), 32 (= s2/30), 17 (~3), 25 (~27); 11, 14, 28, 35 (people posing); 12 (unclear close-up)."""
import sys, os
from PIL import Image, ImageOps

SRC, SITE = sys.argv[1], sys.argv[2]
names = sorted(f for f in os.listdir(SRC) if f.lower().endswith((".jpg", ".jpeg", ".png")))
PLAN = {
    "s2": [23, 10, 13, 37, 36, 1, 4, 19, 7, 18, 2, 0, 16, 26, 33, 30, 8, 29, 6, 34, 24, 38, 3, 5, 15, 27],  # columns, slabs, pumps, site views
    "wp": [9, 20, 21],                                                                                  # membrane, backfilling by the basement
}
for st, ix in PLAN.items():
    out = os.path.join(SITE, "img", "construction", st)
    start = len([f for f in os.listdir(out) if f.endswith(".jpg")])
    for k, i in enumerate(ix, start + 1):
        im = ImageOps.exif_transpose(Image.open(os.path.join(SRC, names[i]))).convert("RGB")
        fn = f"{k:02d}.jpg"
        b = im.copy(); b.thumbnail((1800, 1800), Image.LANCZOS)
        b.save(os.path.join(out, fn), "JPEG", quality=80, optimize=True, progressive=True)
        t = im.copy(); t.thumbnail((520, 520), Image.LANCZOS)
        t.save(os.path.join(out, "thumb", fn), "JPEG", quality=76, optimize=True, progressive=True)
    print(st, start, "->", start + len(ix))
