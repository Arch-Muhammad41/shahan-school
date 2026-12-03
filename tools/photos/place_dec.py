"""Add the 3 December 2026 site photos to the end of their stage folders (newest last).
usage: python -I -X utf8 place_dec.py <photo folder> <site dir>
Review 2026-12-03: left out the two cluttered store rooms (IMG_3049, IMG_3051), a near-duplicate (IMG_3053)
and the four photos that show a person posing (IMG_3092-3095)."""
import sys, os
from PIL import Image, ImageOps
import pillow_heif
pillow_heif.register_heif_opener()

SRC, SITE = sys.argv[1], sys.argv[2]
STAGES = {
    "s4":  ["IMG_3078.HEIC", "IMG_3079.HEIC", "IMG_3086.HEIC", "IMG_3087.HEIC", "IMG_3088.HEIC"],            # exterior finishing
    "s5":  ["IMG_3059.HEIC", "IMG_3063.JPG", "IMG_3071.JPG", "IMG_3074.JPG", "IMG_3085.HEIC"],               # interior: ceiling grids
    "s6":  ["IMG_3048.HEIC", "IMG_3050.HEIC", "IMG_3052.HEIC", "IMG_3054.HEIC", "IMG_3056.HEIC",
            "IMG_3057.HEIC", "IMG_3058.HEIC"],                                                               # M&E: ducts, tanks, switchgear
    "ext": ["IMG_3090.HEIC", "IMG_3091.HEIC"],                                                               # external works
}
for st, names in STAGES.items():
    out = os.path.join(SITE, "img", "construction", st)
    start = len([f for f in os.listdir(out) if f.endswith(".jpg")])
    for k, n in enumerate(names, start + 1):
        im = ImageOps.exif_transpose(Image.open(os.path.join(SRC, n))).convert("RGB")
        fn = f"{k:02d}.jpg"
        b = im.copy(); b.thumbnail((1800, 1800), Image.LANCZOS)
        b.save(os.path.join(out, fn), "JPEG", quality=80, optimize=True, progressive=True)
        t = im.copy(); t.thumbnail((520, 520), Image.LANCZOS)
        t.save(os.path.join(out, "thumb", fn), "JPEG", quality=76, optimize=True, progressive=True)
    print(st, start, "->", start + len(names))
