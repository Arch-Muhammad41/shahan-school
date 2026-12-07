"""2026-12-07: add the 'New Picture' batch to the construction stages and drop duplicates across all stages.
usage: python -I -X utf8 rebuild_dec7.py <Desktop/SHAHAN 27/New Picture> <site dir>   (run once; it renumbers the folders)

The new photos are older site photos re-sent over WhatsApp (their file date is only the send date), so they are
placed by what they show. Index numbers below are positions in the folder sorted by file name (see NEW).
Left out as duplicates of photos already on the site: 30 (=s2/02), 54 (=s3/05), 58 (~s3/05), 16 (=s3/08),
68 (=ext/06), 71 (=s3/10); and near-repeats of another new photo: 10 (~70), 12 (~13), 19 (~18), 27 (~24/26), 67 (~14),
22, 34, 37, 39, 40, 44, 46, 48, 50, 60, 65 (same view as a photo kept).
Removed from the site as duplicates: s2/17 (= wp/01) and ext/02 (= ext/01).
Each stage folder is rewritten as 01.jpg, 02.jpg … in the order given; existing files are copied as they are."""
import sys, os, shutil
from PIL import Image, ImageOps

NEW, SITE = sys.argv[1], sys.argv[2]
names = sorted(f for f in os.listdir(NEW) if f.lower().endswith((".jpg", ".jpeg", ".png")))
C = os.path.join(SITE, "img", "construction")
old = lambda st, a, b=None: [("old", st, k) for k in range(a, (b or a) + 1)]
new = lambda *ix: [("new", None, i) for i in ix]
count = lambda st: len([f for f in os.listdir(os.path.join(C, st)) if f.endswith(".jpg")])

PLAN = {
    "s1": old("s1", 1, count("s1")) + new(29, 2, 28),
    "s2": old("s2", 1) + new(32, 31) + old("s2", 2, 16) + old("s2", 18, count("s2")) + new(8, 70, 61, 3, 24, 26, 42, 47),
    "s3": old("s3", 1, 10) + new(1, 0, 4, 5, 51, 6, 17, 23, 18, 43, 45, 63, 57, 21, 25, 35, 38, 64, 72, 73,
                                 11, 13, 15, 20, 36, 53, 14, 33, 56) + old("s3", 11, count("s3")),
    "wp": old("wp", 1, count("wp")) + new(55),
    "ext": old("ext", 1) + old("ext", 3, count("ext")) + new(66, 49, 7, 9, 52, 69, 41, 59, 62),
}

for st, items in PLAN.items():
    src_dir = os.path.join(C, st); tmp = src_dir + "_new"
    shutil.rmtree(tmp, ignore_errors=True); os.makedirs(os.path.join(tmp, "thumb"))
    for k, (kind, s, i) in enumerate(items, 1):
        fn = f"{k:02d}.jpg"
        if kind == "old":
            o = f"{i:02d}.jpg"
            shutil.copy2(os.path.join(C, s, o), os.path.join(tmp, fn)); shutil.copy2(os.path.join(C, s, "thumb", o), os.path.join(tmp, "thumb", fn))
        else:
            im = ImageOps.exif_transpose(Image.open(os.path.join(NEW, names[i]))).convert("RGB")
            b = im.copy(); b.thumbnail((1800, 1800), Image.LANCZOS)
            b.save(os.path.join(tmp, fn), "JPEG", quality=80, optimize=True, progressive=True)
            t = im.copy(); t.thumbnail((520, 520), Image.LANCZOS)
            t.save(os.path.join(tmp, "thumb", fn), "JPEG", quality=76, optimize=True, progressive=True)
    print(st, count(st), "->", len(items))
for st in PLAN:                       # swap in only after every folder was written
    d = os.path.join(C, st); shutil.rmtree(d); os.rename(d + "_new", d)
