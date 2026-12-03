"""Extend the existing construction film with new site videos, without its original sources.
The old film is cut at its fades (measured from the frames), new dated clips are slotted in where they
belong in time, a new chapter is added before the end card, the generated music is rebuilt for the new
length, and video/film-chapters.json is rewritten with the real chapter times.
usage: python -I -X utf8 extend_film.py <ffmpeg.exe> <new video folder> <work dir> <site dir>

Cut points in the 2026-11-24 film (319.7 s), found from the frame brightness (every clip fades to black):
  chapter 3 card 174.033 · chapter 4 card 262.0 · first clip of chapter 4 265.533 ·
  first "Façade Today" clip 306.133 · end card 316.5"""
import sys, os, json, subprocess, wave, random
import numpy as np
from PIL import Image, ImageDraw, ImageFont

FF, SRC, WORK, SITE = sys.argv[1:5]
FP = FF.replace("ffmpeg.exe", "ffprobe.exe")
os.makedirs(WORK, exist_ok=True)
OLD = os.path.join(SITE, "video", "construction-film.mp4")
W, H, FPS, SEG, CH = 1280, 720, 30, 6.0, 3.5

CUTS = [0.0, 174.033, 262.0, 265.533, 306.133, 316.5, None]   # None = end of the old film
# new clips: (file, caption, month)
G_NOV25 = [("IMG_9243.MP4", "Column Formwork", "November 2025"), ("IMG_9256.MP4", "Upper Floor Columns", "November 2025"),
           ("IMG_9257.MP4", "Slab at Sunset", "November 2025"), ("IMG_9272.MP4", "Slab Reinforcement", "November 2025")]
G_DEC25 = [("IMG_9624.MP4", "Roof Slab Reinforcement", "December 2025"), ("IMG_9982.MP4", "Column Bars", "February 2026"),
           ("IMG_0113.MP4", "Brick Walls", "February 2026"), ("IMG_0219.MP4", "Masonry Rises", "March 2026")]
G_APR26 = [("IMG_0439.MP4", "Walls & Frame", "April 2026")]
G_JUN26 = [("IMG_1227.MP4", "Mechanical Pipes", "June 2026")]
G_DEC26 = [("IMG_3077.MOV", "The Site Today", "December 2026"), ("IMG_3089.MOV", "Front Façade", "December 2026"),
           ("IMG_3067.MOV", "Façade Works", "December 2026"), ("IMG_3080.MOV", "Façade & Windows", "December 2026"),
           ("IMG_3061.MOV", "Ground Floor Hall", "December 2026"), ("IMG_3070.MOV", "Interior Spaces", "December 2026"),
           ("IMG_3062.MOV", "Air-Conditioning Ducts", "December 2026"), ("IMG_3064.MOV", "Ceiling Framing", "December 2026"),
           ("IMG_3072.MOV", "Corridor Ceilings", "December 2026"), ("IMG_3084.MOV", "Main Hall Ceiling", "December 2026"),
           ("IMG_3066.MOV", "Gypsum Ceilings", "December 2026")]
NEW_CHAPTER = ("Finishes & Building Services", "December 2026")
CHAPTERS = [("Site Preparation & Foundations", "July – September 2025"), ("Basement & Ground Floor", "September – November 2025"),
            ("The Frame Rises", "December 2025 – March 2026"), ("Walls, Services & Façade", "April – November 2026"), NEW_CHAPTER]

def run(args):
    r = subprocess.run([FF, "-y", "-hide_banner", "-loglevel", "error"] + args, capture_output=True, text=True)
    if r.returncode: raise SystemExit(r.stderr[-1500:])

def probe(p):
    j = json.loads(subprocess.run([FP, "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height:format=duration",
                                   "-of", "json", p], capture_output=True, text=True).stdout)
    return float(j["format"]["duration"]), j["streams"][0]["width"], j["streams"][0]["height"]

def font(sz, bold=False):
    for f in (["C:/Windows/Fonts/georgiab.ttf", "C:/Windows/Fonts/arialbd.ttf"] if bold else ["C:/Windows/Fonts/georgia.ttf", "C:/Windows/Fonts/arial.ttf"]):
        if os.path.exists(f): return ImageFont.truetype(f, sz)
    return ImageFont.load_default()

def caption_png(text, month, path):          # same look as make_film.py
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    g = Image.new("L", (W, 170)); gd = ImageDraw.Draw(g)
    for y in range(170): gd.line([(0, y), (W, y)], fill=int(170 * (y / 170) ** 1.6))
    im.paste((20, 8, 12, 255), (0, H - 170), g)
    d.rectangle([48, H - 92, 52, H - 40], fill=(190, 161, 69, 255))
    d.text((66, H - 96), text.upper(), font=font(30, True), fill=(255, 255, 255, 255))
    d.text((68, H - 56), month, font=font(20), fill=(227, 207, 138, 255))
    im.save(path)

def chapter_card(n, title, dates, path):
    bg = Image.new("RGB", (W, H), (110, 26, 49)); d = ImageDraw.Draw(bg)
    for r in range(0, 900, 6):
        a = max(0, 60 - r // 15); d.ellipse([W / 2 - r, H / 2 - r - 40, W / 2 + r, H / 2 + r - 40], outline=(110 + a, 26 + a // 3, 49 + a // 3))
    y = 120
    for txt, sz, bold, col in [(f"CHAPTER {n}", 24, False, (227, 207, 138)), (title.upper(), 50, True, (255, 255, 255)), (dates, 24, False, (240, 225, 230))]:
        f = font(sz, bold); tw = d.textlength(txt, font=f); d.text(((W - tw) / 2, y), txt, font=f, fill=col); y += sz + 18
    bg.save(path)

ENC = ["-r", str(FPS), "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-pix_fmt", "yuv420p", "-an"]

def clip(name, text, month, out):
    src = os.path.join(SRC, name); dur, w, h = probe(src)
    cap = out[:-4] + ".png"; caption_png(text, month, cap)
    ln = round(min(SEG, dur - 0.3) * FPS) / FPS
    start = max(0.0, min(dur * 0.3, dur - ln - 0.15))
    if h > w:   # blurred fill behind a vertical phone clip
        fc = (f"[0:v]split[a][b];[a]scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},boxblur=20:2,eq=brightness=-0.08[bg];"
              f"[b]scale=-2:{H}[fg];[bg][fg]overlay=(W-w)/2:0[v0];")
    else:
        fc = f"[0:v]scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H}[v0];"
    fc += f"[v0]fps={FPS},setsar=1[v1];[v1][1:v]overlay=0:0,fade=t=in:st=0:d=0.4,fade=t=out:st={ln-0.4:.3f}:d=0.4,format=yuv420p[v]"
    run(["-ss", f"{start:.2f}", "-t", f"{ln:.3f}", "-i", src, "-loop", "1", "-t", f"{ln:.3f}", "-i", cap,
         "-filter_complex", fc, "-map", "[v]"] + ENC + [out])
    return ln

old_len = probe(OLD)[0]
cuts = [c if c is not None else old_len for c in CUTS]
segs = []
for k in range(len(cuts) - 1):           # the old film in 6 pieces, re-encoded with one setting so they join cleanly
    out = os.path.join(WORK, f"old{k}.mp4")
    run(["-ss", f"{cuts[k]:.3f}", "-to", f"{cuts[k+1]:.3f}", "-i", OLD, "-vf", f"fps={FPS},format=yuv420p"] + ENC + [out])
    segs.append((out, cuts[k + 1] - cuts[k]))
    print("old piece", k, round(cuts[k + 1] - cuts[k], 2), flush=True)

def group(items, tag):
    res = []
    for i, (n, t, m) in enumerate(items):
        out = os.path.join(WORK, f"{tag}{i:02d}.mp4"); res.append((out, clip(n, t, m, out))); print(tag, i, t, flush=True)
    return res

def card_clip(n):          # chapter 4 is remade too: its old card said "April 2026 – Today"
    png, mp4 = os.path.join(WORK, f"ch{n}.png"), os.path.join(WORK, f"ch{n}.mp4"); chapter_card(n, *CHAPTERS[n - 1], png)
    run(["-i", png, "-t", str(CH), "-vf", f"scale={W}:{H},zoompan=z='min(zoom+0.0006,1.06)':d={int(CH*FPS)}:s={W}x{H}:fps={FPS},"
         f"fade=t=in:st=0:d=0.8,fade=t=out:st={CH-0.8}:d=0.8,format=yuv420p"] + ENC + [mp4])
    return mp4
card4v, card5v = card_clip(4), card_clip(5)

order = [segs[0]] + group(G_NOV25, "nov") + [segs[1]] + group(G_DEC25, "dec") + [(card4v, CH)] + group(G_APR26, "apr") + \
        [segs[3]] + group(G_JUN26, "jun") + [segs[4], (card5v, CH)] + group(G_DEC26, "now") + [segs[5]]

# real chapter start times in the new film
t, starts = 0.0, {}
for p, d in order:
    if p == segs[1][0]: starts[3] = t
    if p == card4v: starts[4] = t
    if p == card5v: starts[5] = t
    t += d
total = t
chap = [{"n": 1, "t": 4.0}, {"n": 2, "t": 74.0}, {"n": 3, "t": starts[3]}, {"n": 4, "t": starts[4]}, {"n": 5, "t": starts[5]}]
for c in chap:
    c["title"], c["dates"] = CHAPTERS[c["n"] - 1]; c["t"] = round(c["t"], 2)

lst = os.path.join(WORK, "list.txt")
open(lst, "w").write("".join(f"file '{p.replace(os.sep, '/')}'\n" for p, _ in order))
silent = os.path.join(WORK, "silent.mp4")
run(["-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", silent])

# ---- music: the same generated A-major pad + bells as make_film.py, for the new length
sr = 44100; n = int(total * sr); tt_all = np.arange(n) / sr
f = lambda s: 440.0 * 2 ** (s / 12)
chords = [[-24, -17, -12, -8, -5], [-19, -15, -10, -7, -3], [-22, -15, -10, -6, -3], [-24, -17, -12, -8, -1]]
bar, mix = 6.0, np.zeros(n)
for ci in range(int(total // bar) + 1):
    chd = chords[ci % len(chords)]; s0 = int(ci * bar * sr); s1 = min(n, int((ci + 1) * bar * sr + sr))
    if s0 >= n: break
    tt = tt_all[s0:s1] - ci * bar
    env = np.minimum(1, tt / 1.5) * np.minimum(1, np.maximum(0, (bar + 1 - tt) / 1.5))
    for j, s in enumerate(chd):
        fr = f(s); amp = .10 if j == 0 else .05
        mix[s0:s1] += amp * env * (np.sin(2 * np.pi * fr * tt) + .3 * np.sin(2 * np.pi * fr * 1.003 * tt))
random.seed(7); scale = [0, 2, 4, 7, 9, 12, 14, 16]
for k in range(int(total / 1.7)):
    st = 2.0 + k * 1.7 + random.choice([0, .0, .85]); s = scale[(k * 3 + random.randint(0, 2)) % len(scale)]
    i0 = int(st * sr)
    if i0 >= n: break
    dur = min(n - i0, int(2.5 * sr)); tt = np.arange(dur) / sr; fr = f(s)
    mix[i0:i0 + dur] += .06 * np.exp(-tt * 2.2) * (np.sin(2 * np.pi * fr * tt) + .3 * np.sin(4 * np.pi * fr * tt))
d1 = int(.32 * sr); mix[d1:] += .35 * mix[:-d1]
mix *= np.minimum(1, tt_all / 2.5) * np.minimum(1, (total - tt_all) / 3.5); mix /= max(1e-6, np.abs(mix).max()) / .8
wav = os.path.join(WORK, "music.wav")
with wave.open(wav, "w") as wv:
    wv.setnchannels(1); wv.setsampwidth(2); wv.setframerate(sr); wv.writeframes((mix * 32767).astype("<i2").tobytes())

# ---- web encode (GitHub refuses files over 100 MB)
out = os.path.join(WORK, "construction-film.mp4")
run(["-i", silent, "-i", wav, "-c:v", "libx264", "-preset", "slow", "-crf", "28", "-maxrate", "2M", "-bufsize", "4M", "-pix_fmt", "yuv420p",
     "-c:a", "aac", "-b:a", "112k", "-shortest", "-movflags", "+faststart", out])
json.dump(chap, open(os.path.join(WORK, "film-chapters.json"), "w"), indent=1, ensure_ascii=False)
print("done", round(total, 1), "s", round(os.path.getsize(out) / 1e6, 1), "MB", chap)
