"""Build a new chapter of the construction film as its OWN small file (video/construction-film-part2.mp4),
so the big film does not have to be rebuilt and uploaded again. The page plays it straight after the main film.
Handles iPhone HDR (HLG) clips. Same captions, chapter card and generated music as make_film.py.
usage: python -I -X utf8 make_part.py <ffmpeg> <ffprobe> <new video folder> <work dir> <site dir>"""
import sys, os, subprocess, wave, random
import numpy as np
from PIL import Image, ImageDraw, ImageFont
FF, FP, SRC, WORK, SITE = sys.argv[1:6]
os.makedirs(WORK, exist_ok=True)
W, H, FPS, CARD = 1280, 720, 30, 3.5
MAIN, END_AT = os.path.join(SITE, "video", "construction-film.mp4"), 428.0333     # end card of the main film
CH_N, CH_TITLE, CH_DATES = 6, "Façade Cladding & Floor Screed", "23 – 28 December 2026"
MONTH = "December 2026"
# (file, caption, start in source, seconds on screen, speed)
SHOTS = [("IMG_3264.MOV", "Floor Screed", 5.6, 6, 1.0), ("IMG_3316.MOV", "Façade Overview", 13, 8, 1.5),
         ("IMG_3313.MOV", "Aluminium Façade Works", 12, 8, 1.5), ("IMG_3315.MOV", "Windows & Walls", 9, 8, 1.5),
         ("IMG_3318.MOV", "Façade Cladding", 0.5, 8, 1.5), ("IMG_3314.MOV", "Cladding & Scaffolding", 24, 8, 1.5)]
HDR = "zscale=t=linear:npl=203,tonemap=hable,zscale=p=bt709:t=bt709:m=bt709:r=tv,"

def run(a): subprocess.run([FF, "-y", "-v", "error"] + a, check=True)
def font(sz, bold=False):
    for f in (["C:/Windows/Fonts/georgiab.ttf"] if bold else ["C:/Windows/Fonts/georgia.ttf"]):
        if os.path.exists(f): return ImageFont.truetype(f, sz)
    f = ImageFont.truetype("/usr/share/fonts/truetype/google-fonts/ofl/gelasio/Gelasio[wght].ttf", sz)
    f.set_variation_by_axes([700 if bold else 400]); return f
def caption(text, path):
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im); g = Image.new("L", (W, 170)); gd = ImageDraw.Draw(g)
    for y in range(170): gd.line([(0, y), (W, y)], fill=int(170 * (y / 170) ** 1.6))
    im.paste((20, 8, 12, 255), (0, H - 170), g); d.rectangle([48, H - 92, 52, H - 40], fill=(190, 161, 69, 255))
    d.text((66, H - 96), text.upper(), font=font(30, True), fill="white"); d.text((68, H - 56), MONTH, font=font(20), fill=(227, 207, 138, 255)); im.save(path)
def card(path):
    bg = Image.new("RGB", (W, H), (110, 26, 49)); d = ImageDraw.Draw(bg)
    for r in range(0, 900, 6):
        a = max(0, 60 - r // 15); d.ellipse([W/2-r, H/2-r-40, W/2+r, H/2+r-40], outline=(110+a, 26+a//3, 49+a//3))
    y = 120
    for t, s, b, c in [(f"CHAPTER {CH_N}", 24, False, (227, 207, 138)), (CH_TITLE.upper(), 50, True, "white"), (CH_DATES, 24, False, (240, 225, 230))]:
        f = font(s, b); d.text(((W - d.textlength(t, font=f)) / 2, y), t, font=f, fill=c); y += s + 18
    bg.save(path)
ENC = ["-r", str(FPS), "-c:v", "libx264", "-preset", "medium", "-crf", "14", "-pix_fmt", "yuv420p", "-an"]
p = lambda n: os.path.join(WORK, n)
files = [p("00.mp4")]; card(p("card.png"))
run(["-i", p("card.png"), "-t", str(CARD), "-vf", f"zoompan=z='min(zoom+0.0006,1.06)':d={int(CARD*FPS)}:s={W}x{H}:fps={FPS},fade=t=in:st=0:d=0.8,fade=t=out:st={CARD-0.8}:d=0.8,format=yuv420p"] + ENC + [files[0]])
for i, (n, text, st, ln, sp) in enumerate(SHOTS, 1):
    src = os.path.join(SRC, n); caption(text, p(f"{i:02d}.png")); out = p(f"{i:02d}.mp4")
    trc = subprocess.run([FP, "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=color_transfer", "-of", "csv=p=0", src], capture_output=True, text=True).stdout
    tone = HDR if "arib" in trc or "2084" in trc else ""
    run(["-ss", str(st), "-t", str(ln * sp + .2), "-i", src, "-loop", "1", "-t", str(ln), "-i", p(f"{i:02d}.png"), "-filter_complex",
         f"[0:v]setpts=PTS/{sp},fps={FPS},scale={W}:{H}:force_original_aspect_ratio=increase:flags=lanczos,crop={W}:{H},{tone}format=yuv420p,setsar=1[a];"
         f"[a][1:v]overlay=0:0,fade=t=in:st=0:d=0.4,fade=t=out:st={ln-.4}:d=0.4,format=yuv420p[v]", "-map", "[v]", "-t", str(ln)] + ENC + [out])
    files.append(out); print(text, flush=True)
run(["-ss", str(END_AT), "-i", MAIN, "-vf", "fps=30,format=yuv420p,tpad=stop_mode=clone:stop_duration=0.1"] + ENC + [p("99.mp4")]); files.append(p("99.mp4"))
open(p("list.txt"), "w").write("".join(f"file '{os.path.abspath(f)}'\n" for f in files))
run(["-f", "concat", "-safe", "0", "-i", p("list.txt"), "-c", "copy", p("silent.mp4")])
total = float(subprocess.run([FP, "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p("silent.mp4")], capture_output=True, text=True).stdout)
sr = 44100; n = int(total * sr); T = np.arange(n) / sr; f = lambda s: 440 * 2 ** (s / 12)
chords = [[-24,-17,-12,-8,-5],[-19,-15,-10,-7,-3],[-22,-15,-10,-6,-3],[-24,-17,-12,-8,-1]]; bar = 6.0; mix = np.zeros(n)
for c in range(int(total // bar) + 1):
    a = int(c*bar*sr); b = min(n, int(((c+1)*bar+1)*sr)); t = T[a:b] - c*bar
    env = np.minimum(1, t/1.5) * np.minimum(1, np.maximum(0, (bar+1-t)/1.5))
    for j, s in enumerate(chords[c % 4]): mix[a:b] += (.10 if j == 0 else .05) * env * (np.sin(2*np.pi*f(s)*t) + .3*np.sin(2*np.pi*f(s)*1.003*t))
random.seed(7); sc = [0,2,4,7,9,12,14,16]
for k in range(int(total / 1.7)):
    st = 2 + k*1.7 + random.choice([0, 0, .85]); s = sc[(k*3 + random.randint(0, 2)) % 8]; a = int(st*sr)
    if a >= n: break
    t = np.arange(min(n-a, int(2.5*sr))) / sr; mix[a:a+len(t)] += .06*np.exp(-t*2.2)*(np.sin(2*np.pi*f(s)*t) + .3*np.sin(4*np.pi*f(s)*t))
d = int(.32*sr); mix[d:] += .35*mix[:-d]; mix *= np.minimum(1, T/2.5) * np.minimum(1, (total-T)/3.5); mix *= .8/np.abs(mix).max()
with wave.open(p("m.wav"), "w") as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes((mix*32767).astype("<i2").tobytes())
def web(out, kbps, ab, vf):
    for ps in ("1", "2"):
        run(["-i", p("silent.mp4"), "-i", p("m.wav")] + vf + ["-c:v", "libx264", "-preset", "slower", "-b:v", f"{kbps}k", "-maxrate", f"{kbps*2}k", "-bufsize", f"{kbps*4}k",
             "-pix_fmt", "yuv420p", "-pass", ps, "-passlogfile", p("pl")] + (["-an", "-f", "null", os.devnull] if ps == "1" else ["-c:a", "aac", "-b:a", ab, "-movflags", "+faststart", out]))
web(p("construction-film-part2.mp4"), 1290, "112k", []); web(p("construction-film-part2-mobile.mp4"), 560, "96k", ["-vf", "scale=854:480"])
print("seconds", total)
