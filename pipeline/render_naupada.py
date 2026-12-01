"""Dark paper-cutout Short: Naupada train wind turbines (continuous story, 7 beats).
Usage: python3 render_mercury.py workdir out.mp4   (workdir: voice.wav, bounds.json, fx/*.wav from earshot)
"""
import json, math, os, random, subprocess, sys, wave
import numpy as np
import soundfile as sf
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
WD, OUT = sys.argv[1], sys.argv[2]
src = open(os.path.join(HERE, "demo_cutout.py")).read()
src = src[:src.rindex('if os.environ.get("PREVIEW")')]
ns = {"__file__": os.path.join(HERE, "demo_cutout.py")}
sys.argv = ["x", OUT]
exec(src, ns); g = globals()
for k, v in ns.items():
    if not k.startswith("__"): g[k] = v
import sfx

B = json.load(open(os.path.join(WD, "bounds.json")))
TOTAL = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", os.path.join(WD, "voice.wav")]))
B[-1] = TOTAL
WHITE = (255, 255, 255); PINK = (255, 120, 170); KID = (214, 60, 70); KID_D = (150, 30, 40); GREEN_W = (37, 211, 102)

LINES = ["Hamare samvidhan ki original copy... haath se likhi gayi thi!",
         "Aaj 26 November hai... Tariff: phone dawa kapda mehenga! 1949 mein aaj hi ke din, humne apna samvidhan apnaya tha.",
         "Ise banane mein lage... 2 saal, 11 mahine aur 18 din!",
         "Prem Behari Narain Raizada ne ise apne haath se, sundar calligraphy mein likha... koi typing nahi!",
         "Ye duniya ka sabse lamba likhit samvidhan hai...",
         "Aur iski Drafting Committee ke chairman the... Dr. B.R. Ambedkar.",
         "Comment mein likho... Jai Samvidhan!"]
SAFF, IGREEN, NAVY, PARCH, PARCH_D, INKB = (255, 153, 51), (19, 136, 8), (0, 0, 128), (243, 228, 190), (196, 170, 120), (60, 40, 25)
FT = lambda s: ImageFont.truetype(os.path.join(HERE, "fonts", "TiroHindi-italic.ttf"), s)
from PIL import ImageFont


# ---------------------------------------------------------------- art
def art_text_card(lines, w=640, fill=WHITE, fg=INK, size=50, pad=34, radius=30, font=None):
    font = font or FB(size); lh = int(size * 1.25); h = pad * 2 + lh * len(lines)
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, w - 1, h - 1], radius, fill=fill)
    for i, l in enumerate(lines): d.text((pad, pad + i * lh - size * 0.12), l, font=font, fill=fg)
    return im


def art_tag(text, col=YEL, fg=INK, size=70):
    f = FH(size); w = int(f.getlength(text)) + 110; h = int(size * 1.5)
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.polygon([(0, h / 2), (50, 0), (w, 0), (w, h), (50, h)], fill=col)
    d.ellipse([28, h / 2 - 12, 52, h / 2 + 12], fill=(24, 27, 38)); d.text((70, h * 0.04), text, font=f, fill=fg)
    return im


A = {}
def C(key, fn, **kw):
    if key not in A: A[key] = cutout(fn(), seed=sum(map(ord, key)) % 97, **kw)
    return A[key]
def S(key, fn):
    if key not in A: A[key] = fn()
    return A[key]


def shake_im(base, amt):
    if amt <= 0: return base
    return base.transform(base.size, Image.AFFINE, (1, 0, random.uniform(-amt, amt), 0, 1, random.uniform(-amt, amt)), fillcolor=PAPER + (255,))


def stamp_in(base, key, text, col, x, y, t, at, rot=-8, scale=1.0):
    if t < at: return 0
    k = clamp((t - at) / 0.12)
    place(base, S(key, lambda: art_stamp(text, col=col)), x, y, (1.8 - 0.8 * eo(k)) * scale, rot, alpha=k)
    return 20 * (1 - (t - at) / 0.3) if t - at < 0.3 else 0




LINES = ["Amrika ne India pe... 25% tariff thok diya!",
         "America ka kehna hai... India ke trade tareeke, US business ko nuksaan pahuncha rahe hain.",
         "Asar padega... textiles, gems aur engineering saamaan pe. Yaani lakhon kaarigaron ki roji-roti pe.",
         "Aur dekho... Japan, Korea aur Europe pe sirf 15%... lekin India pe 25%!",
         "India ne saaf kaha... humne koi galat kaam nahi kiya, aur hum trade deal ke liye taiyaar hain.",
         "Agar deal ho gayi... to ye tariff ghat kar 17% ho sakta hai.",
         "Tumhe kya lagta hai... deal hogi ya nahi? Comment karo!"]
USRED, USBLUE = (178, 34, 52), (60, 59, 110)


def art_flag_us(w=520, h=320):
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for i in range(13): d.rectangle([0, i * h / 13, w, (i + 1) * h / 13], fill=USRED if i % 2 == 0 else WHITE)
    d.rectangle([0, 0, w * 0.42, h * 7 / 13], fill=USBLUE)
    for r in range(5):
        for c in range(6):
            x = 18 + c * (w * 0.42 - 30) / 5; y = 16 + r * (h * 7 / 13 - 30) / 4
            d.ellipse([x - 6, y - 6, x + 6, y + 6], fill=WHITE)
    return im


def art_flag_in(w=520, h=340):
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for i, c in enumerate((SAFF, WHITE, IGREEN)): d.rectangle([0, i * h / 3, w, (i + 1) * h / 3], fill=c)
    cx, cy, r = w / 2, h / 2, h / 6 - 8
    d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=NAVY, width=5)
    for k in range(24):
        a = k * math.pi / 12; d.line([(cx, cy), (cx + r * math.cos(a), cy + r * math.sin(a))], fill=NAVY, width=2)
    return im


def art_big(text, col=(255, 82, 82), size=300):
    f = FH(size); bb = f.getbbox(text)
    im = Image.new("RGBA", (bb[2] - bb[0] + 60, bb[3] - bb[1] + 60), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for k in range(14, 0, -2): d.text((30 - bb[0] + k, 30 - bb[1] + k), text, font=f, fill=tuple(int(c * 0.55) for c in col))
    d.text((30 - bb[0], 30 - bb[1]), text, font=f, fill=col)
    return im


def art_ship():
    im = Image.new("RGBA", (700, 380), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.polygon([(0, 220), (700, 220), (620, 380), (60, 380)], fill=(40, 60, 100))
    d.rectangle([0, 210, 700, 230], fill=(200, 60, 60))
    cols = [(255, 140, 0), (0, 150, 136), (230, 60, 60), (255, 200, 0), (90, 120, 200)]
    for r in range(2):
        for c in range(6):
            d.rectangle([60 + c * 90, 130 - r * 75, 140 + c * 90, 200 - r * 75], fill=cols[(r * 3 + c) % 5], outline=(30, 30, 40), width=4)
    d.rectangle([580, 40, 660, 210], fill=WHITE, outline=(120, 120, 130), width=4)
    for y in (70, 120, 170): d.rectangle([595, y, 645, y + 25], fill=(150, 200, 235))
    return im


def art_barrier():
    im = Image.new("RGBA", (820, 230), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rectangle([40, 40, 780, 150], fill=WHITE)
    for i in range(9): d.polygon([(40 + i * 90, 40), (90 + i * 90, 40), (40 + i * 90 + 30, 150), (40 + i * 90 - 20, 150)], fill=(230, 40, 45))
    for x in (90, 730): d.rectangle([x - 18, 150, x + 18, 230], fill=(90, 90, 100))
    f = FH(84); t = "TARIFF"; w = f.getlength(t) + 60
    d.rounded_rectangle([410 - w / 2, 48, 410 + w / 2, 142], 20, fill=INK); d.text((410 - w / 2 + 30, 50), t, font=f, fill=YEL)
    return im


def art_fabric():
    im = Image.new("RGBA", (300, 300), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([10, 40, 290, 260], 30, fill=(200, 30, 90))
    for i in range(6): d.line([(10, 70 + i * 34), (290, 70 + i * 34)], fill=(255, 190, 60), width=8)
    d.ellipse([0, 20, 70, 280], fill=(170, 20, 70))
    return im


def art_gem():
    im = Image.new("RGBA", (300, 260), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.polygon([(60, 20), (240, 20), (290, 90), (150, 250), (10, 90)], fill=(80, 200, 255))
    d.polygon([(60, 20), (110, 90), (10, 90)], fill=(150, 230, 255)); d.polygon([(240, 20), (190, 90), (290, 90)], fill=(40, 150, 220))
    d.line([(10, 90), (290, 90)], fill=WHITE, width=5); d.polygon([(110, 90), (190, 90), (150, 250)], fill=(120, 220, 255))
    return im


def art_gear():
    im = Image.new("RGBA", (300, 300), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    cx = cy = 150
    for k in range(10):
        a = k * math.pi / 5
        d.polygon([(cx + 95 * math.cos(a - 0.17), cy + 95 * math.sin(a - 0.17)), (cx + 140 * math.cos(a - 0.12), cy + 140 * math.sin(a - 0.12)),
                   (cx + 140 * math.cos(a + 0.12), cy + 140 * math.sin(a + 0.12)), (cx + 95 * math.cos(a + 0.17), cy + 95 * math.sin(a + 0.17))], fill=(190, 195, 205))
    d.ellipse([45, 45, 255, 255], fill=(190, 195, 205)); d.ellipse([110, 110, 190, 190], fill=(24, 27, 38))
    return im


def art_doc():
    im = Image.new("RGBA", (560, 640), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rectangle([0, 0, 560, 640], fill=(250, 248, 240)); d.rectangle([0, 0, 560, 110], fill=NAVY)
    f = FB(40); t = "COMMERCE MINISTRY"; d.text((280 - f.getlength(t) / 2, 28), t, font=f, fill=WHITE)
    for i, l in enumerate(["No structural", "excess capacity", "in any sector."]):
        f = FH(58); d.text((280 - f.getlength(l) / 2, 170 + i * 85), l, font=f, fill=INK)
    for y in (470, 520, 570): d.line([(60, y), (500, y)], fill=(200, 196, 185), width=6)
    return im


def bars(base, t, at, vals, labels, hi, x0=150, x1=930, base_y=1480, top=860):
    n = len(vals); bw = (x1 - x0) / n; d = ImageDraw.Draw(base); vmax = max(vals)
    d.line([(x0 - 20, base_y), (x1 + 20, base_y)], fill=WHITE, width=5)
    for i, (v, l) in enumerate(zip(vals, labels)):
        k = eo((t - at - 0.12 * i) / 0.6)
        if k <= 0: continue
        h = (base_y - top) * v / vmax * k; bx = x0 + i * bw
        col = (255, 82, 82) if i == hi else (200, 205, 215)
        d.rounded_rectangle([bx + 18, base_y - h, bx + bw - 18, base_y], 16, fill=col)
        f = FH(64); tv = f"{int(round(v * k))}%"; d.text((bx + bw / 2 - f.getlength(tv) / 2, base_y - h - 85), tv, font=f, fill=col)
        f = FB(44); d.text((bx + bw / 2 - f.getlength(l) / 2, base_y + 14), l, font=f, fill=WHITE)


def art_btn(text, col):
    return art_text_card([text], w=int(FH(80).getlength(text)) + 90, fill=col, fg=WHITE, size=80, font=FH(80), radius=50)


LINES = ["Train guzregi... aur bijli banegi!",
         "Andhra Pradesh ke Naupada station pe... Indian Railways ne patriyon ke beech 4 wind turbine laga diye hain!",
         "Train ke guzarne se jo hawa uthti hai... aur natural hawa... dono se ye turbine ghoomte hain, aur bijli battery mein jama hoti hai... 6 se 8 ghante ka backup!",
         "Lekin ruko... chaaron turbine milake capacity sirf 2 kilowatt hai! Itne mein bas kuch bulb aur sensor chalenge.",
         "Aur kuch experts ka sawaal... kya isse train pe zyada zor padega? Yaani free bijli... ya chhupa kharcha?",
         "Tum kya kehte ho... desi jugaad genius hai, ya bas dikhawa? Comment karo!"]
GRN, ORG = (60, 200, 120), (255, 140, 40)
PPL = os.path.join(WD, "people")
def photo(name, h):
    im = Image.open(os.path.join(PPL, name)).convert("RGBA")
    if name.startswith("portrait"):
        im = im.crop((0, 0, im.width, int(im.height * 0.58)))
        a = np.array(im.getchannel("A"), float); hh = a.shape[0]
        fade = np.clip((hh - np.arange(hh)) / (hh * 0.12), 0, 1)[:, None]
        im.putalpha(Image.fromarray((a * fade).astype(np.uint8)))
    im = im.crop(im.getbbox()); s = h / im.height
    return im.resize((int(im.width * s), h), Image.LANCZOS)


def polaroid(name, w=860):
    im = Image.open(os.path.join(PPL, name)).convert("RGBA"); s = w / im.width
    im = im.resize((w, int(im.height * s)), Image.LANCZOS)
    out = Image.new("RGBA", (w + 40, im.height + 40), (255, 255, 255, 255)); out.alpha_composite(im, (20, 20))
    return out


def art_ball(r=110):
    n = 2 * r + 20
    yy, xx = np.mgrid[0:n, 0:n].astype(float); cx = cy = n / 2
    dist = np.hypot(xx - cx, yy - cy); m = dist <= r
    lx, ly = cx - r * 0.35, cy - r * 0.4
    sh = 1 - np.clip(np.hypot(xx - lx, yy - ly) / (r * 1.9), 0, 1)
    rgb = np.zeros((n, n, 4))
    rgb[..., 0] = 120 + 120 * sh; rgb[..., 1] = 10 + 40 * sh; rgb[..., 2] = 20 + 40 * sh; rgb[..., 3] = m * 255
    im = Image.fromarray(rgb.clip(0, 255).astype(np.uint8)); d = ImageDraw.Draw(im)
    for off in (-14, 14):
        d.arc([cx - r * 1.6 + off, cy - r * 1.2, cx + r * 0.4 + off, cy + r * 1.2], -60, 60, fill=(245, 235, 225), width=5)
    for k in range(-5, 6):
        a = math.radians(k * 10); x = cx - r * 0.6 + r * math.cos(a); y = cy + r * math.sin(a)
        d.line([(x - 22, y - 4), (x + 22, y + 4)], fill=(245, 235, 225), width=3)
    d.ellipse([lx - r * 0.25, ly - r * 0.18, lx + r * 0.1, ly + r * 0.1], fill=(255, 170, 170, 160))
    return im


def art_flame():
    im = Image.new("RGBA", (220, 300), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.polygon([(110, 0), (170, 90), (210, 180), (180, 270), (110, 300), (40, 270), (10, 180), (60, 120), (80, 160)], fill=(255, 120, 0))
    d.polygon([(115, 110), (160, 190), (150, 260), (110, 285), (70, 260), (65, 200), (95, 170)], fill=(255, 210, 0))
    return im


BALL = None
def flying_balls(base, t, at, n=6, seed=1):
    global BALL
    if BALL is None: BALL = art_ball()
    for i in range(n):
        tt = t - at - i * 0.18
        if tt <= 0 or tt > 1.2: continue
        r = random.Random(seed * 31 + i); a = r.uniform(-2.4, -0.7)
        x = W / 2 + r.uniform(-150, 150) + math.cos(a) * 1300 * tt; y = 900 + math.sin(a) * 1500 * tt + 700 * tt * tt
        place(base, BALL, x, y, 0.45 * (1 - 0.4 * tt), tt * 720)


def counter_big(base, t, at, dur, target, x, y, size=300, col=YEL, suffix=""):
    p = clamp((t - at) / dur); v = int(round(target * eo(p)))
    if t >= at: place(base, art_big(f"{v}{suffix}", col=col, size=size), x, y, 1.0 + (0.05 * math.sin(t * 18) if p >= 1 else 0), jit(t, 9, 1.5))




def item(key, name, h, border=10):
    return C(key, lambda: photo(name, h), border=border)






def header(base, key, text, col, t, y=300):
    k = spring(t / 0.4)
    place(base, S(key, lambda: art_strip(text, bg=col, fg=WHITE, size=88, seed=len(text))), W / 2 - 800 * (1 - k), y, 1.0, -3)




def flash(base, t, at, dur=0.18, col=(255, 255, 200)):
    if at <= t < at + dur:
        base.alpha_composite(Image.new("RGBA", (W, H), col + (int(200 * (1 - (t - at) / dur)),)))


_VA = {}
def vawt(base, x, y, h, t, speed=6.0, s=1.0):
    """Spinning vertical-axis turbine: horizontal squash oscillation fakes rotation."""
    if "src" not in _VA: _VA["src"] = cutout(photo("vawt_cut.png", 520), border=8, seed=3)
    im = _VA["src"]; sc = h / im.height * s
    sx = 0.35 + 0.65 * abs(math.cos(t * speed))
    w2 = max(4, int(im.width * sc * sx)); h2 = int(im.height * sc)
    r = im.resize((w2, h2), Image.BICUBIC)
    if math.cos(t * speed) < 0: r = r.transpose(Image.FLIP_LEFT_RIGHT)
    base.alpha_composite(r, (int(x - w2 / 2), int(y - h2 / 2)))


def wind_lines(base, t, y0, y1, n=10, seed=1, speed=1800, col=(200, 230, 255)):
    dd = ImageDraw.Draw(base); r = random.Random(seed)
    for i in range(n):
        y = r.uniform(y0, y1); L = r.uniform(120, 300); x = (r.uniform(0, W + 600) + t * speed) % (W + 600) - 300
        dd.line([(x - L, y), (x, y)], fill=col, width=r.choice([4, 6, 8]))


def battery(base, x, y, k):
    dd = ImageDraw.Draw(base); w, h = 220, 380
    dd.rounded_rectangle([x - w / 2, y - h / 2, x + w / 2, y + h / 2], 28, outline=WHITE, width=12)
    dd.rounded_rectangle([x - 45, y - h / 2 - 34, x + 45, y - h / 2], 10, fill=WHITE)
    fh = (h - 40) * k
    dd.rounded_rectangle([x - w / 2 + 20, y + h / 2 - 20 - fh, x + w / 2 - 20, y + h / 2 - 20], 14, fill=GRN)


def bulb(base, x, y, on):
    dd = ImageDraw.Draw(base)
    if on:
        g = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(g).ellipse([x - 90, y - 100, x + 90, y + 80], fill=(255, 230, 120, 120))
        base.alpha_composite(g.filter(ImageFilter.GaussianBlur(30)))
    dd.ellipse([x - 50, y - 70, x + 50, y + 30], fill=(255, 230, 120) if on else (90, 92, 100))
    dd.rectangle([x - 26, y + 22, x + 26, y + 70], fill=(190, 195, 205))


def s0(t, d):
    base = BG.copy().convert("RGBA")
    xs = -600 + 2200 * eo(t / 2.0)
    wind_lines(base, t, 1000, 1500, 12)
    place(base, item("train", "train_cut.png", 300), xs, 1260, 1.0, 0)
    vawt(base, W / 2, 760, 560, t, speed=4 + 6 * clamp(t / 1.5))
    sh = 0
    flash(base, t, 1.6)
    if 1.6 < t < 1.9: sh = 18
    sh = max(sh, stamp_in(base, "bb", "BIJLI BANEGI!", (255, 221, 0), W / 2, 330, t, 1.6, -5, 1.0))
    return shake_im(base, sh)


def s1(t, d):
    base = BG.copy().convert("RGBA")
    place(base, C("np", lambda: art_tag("NAUPADA • ANDHRA PRADESH", col=WHITE, size=52), border=6), W / 2, 300, spring(t / 0.4), -3)
    k = spring((t - 0.4) / 0.5)
    place(base, C("real", lambda: polaroid("naupada.jpg", 840), border=6), W / 2, 700 + 700 * (1 - k), 1.0, -2 + jit(t, 1))
    place(base, C("cred", lambda: art_tag("Video: @RAILMARKETCOM on X", col=(40, 44, 60), fg=WHITE, size=34), border=4), W / 2 + 160, 960, max(0.01, k), 0)
    if t > 2.2:
        place(base, C("ir", lambda: art_tag("INDIAN RAILWAYS", col=ORG, fg=WHITE, size=56), border=6), W / 2, 1130, spring((t - 2.2) / 0.4), 3)
    if t > 3.4:
        place(base, art_big("4 WIND TURBINE", col=YEL, size=120), W / 2, 1320, spring((t - 3.4) / 0.4), -2)
        place(base, C("pb", lambda: art_tag("PATRIYON KE BEECH", col=WHITE, size=52), border=6), W / 2, 1490, spring((t - 3.8) / 0.4), 2)
    return base


def s2(t, d):
    base = BG.copy().convert("RGBA")
    wind_lines(base, t, 380, 1200, 14, seed=4)
    xs = -500 + 2100 * ((t / 2.6) % 1.0)
    place(base, item("train2", "train_cut.png", 220), xs, 1120, 1.0, 0)
    vawt(base, W / 2 - 220, 680, 480, t, speed=9)
    if t > 1.8:
        place(base, C("nh", lambda: art_tag("TRAIN KI HAWA + NATURAL HAWA", col=WHITE, size=44), border=5), W / 2, 330, spring((t - 1.8) / 0.4), -2)
    if t > 3.6:
        battery(base, W / 2 + 260, 700, eo((t - 3.6) / 2.5))
        dd = ImageDraw.Draw(base); a = eo((t - 3.6) / 0.5)
        dd.line([(W / 2 - 60, 700), (W / 2 - 60 + 150 * a, 700)], fill=YEL, width=14)
    if t > 5.6:
        place(base, art_big("6-8 GHANTE", col=(105, 240, 140), size=140), W / 2, 1380, spring((t - 5.6) / 0.4), -2)
        place(base, C("bk", lambda: art_tag("BACKUP", col=WHITE, size=56), border=6), W / 2, 1530, spring((t - 5.9) / 0.4), 2)
    return base


def s3(t, d):
    base = BG.copy().convert("RGBA")
    place(base, S("lr", lambda: art_strip("LEKIN RUKO...", bg=(255, 82, 82), fg=WHITE, size=96, seed=9)), W / 2, 300, spring(t / 0.4), -3)
    if t > 1.4:
        place(base, art_big("SIRF 2 kW", col=YEL, size=170), W / 2, 640, spring((t - 1.4) / 0.4), -2)
        place(base, C("4m", lambda: art_tag("CHAARON TURBINE MILAKE", col=WHITE, size=48), border=6), W / 2, 820, spring((t - 1.7) / 0.4), 2)
    if t > 3.8:
        for i in range(4):
            bulb(base, W / 2 - 330 + i * 220, 1110, t > 3.8 + 0.25 * i)
        place(base, C("bs", lambda: art_tag("BAS KUCH BULB + SENSOR", col=YEL, size=52), border=6), W / 2, 1320, spring((t - 4.6) / 0.4), -2)
    return base


def s4(t, d):
    base = BG.copy().convert("RGBA")
    place(base, S("es", lambda: art_strip("EXPERTS KA SAWAAL", bg=WHITE, size=90, seed=10)), W / 2, 300, spring(t / 0.4), -3)
    k = spring((t - 0.6) / 0.5)
    place(base, item("train3", "train_cut.png", 240), W / 2 - 120 - 600 * (1 - k), 720, 1.0, jit(t, 1, 1))
    if t > 1.6:
        dd = ImageDraw.Draw(base)
        for i in range(3):
            y = 640 + i * 80; x0 = W / 2 + 300; a = eo((t - 1.6 - 0.1 * i) / 0.4)
            dd.line([(x0 + 160 * a, y), (x0, y)], fill=(255, 82, 82), width=14)
            dd.polygon([(x0 - 20, y), (x0 + 10, y - 20), (x0 + 10, y + 20)], fill=(255, 82, 82))
        place(base, C("zor", lambda: art_tag("TRAIN PE ZYADA ZOR?", col=(255, 82, 82), fg=WHITE, size=52), border=6), W / 2, 980, spring((t - 1.8) / 0.4), -2)
    if t > 3.6:
        place(base, C("fb", lambda: art_text_card(["FREE", "BIJLI?"], w=360, fill=GRN, fg=WHITE, size=68, font=FH(68)), border=8), W / 2 - 220, 1300, spring((t - 3.6) / 0.4), -4)
    if t > 4.5:
        place(base, C("ck", lambda: art_text_card(["CHHUPA", "KHARCHA?"], w=360, fill=(255, 82, 82), fg=WHITE, size=64, font=FH(64)), border=8), W / 2 + 220, 1300, spring((t - 4.5) / 0.4), 4)
    return base


def s5(t, d):
    base = BG.copy().convert("RGBA")
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); od = ImageDraw.Draw(ov)
    od.rectangle([0, 0, W / 2, H], fill=GRN + (40,)); od.rectangle([W / 2, 0, W, H], fill=(255, 82, 82, 40)); base.alpha_composite(ov)
    place(base, art_big("TUM KYA KEHTE HO?", col=YEL, size=110), W / 2, 330, spring(t / 0.4), -2)
    vawt(base, W / 2, 720, 440, t, speed=6)
    if t > 0.8:
        place(base, C("b1", lambda: art_text_card(["JUGAAD", "GENIUS"], w=400, fill=GRN, fg=WHITE, size=70, font=FH(70)), border=8), W / 4 + 10, 1100, spring((t - 0.8) / 0.4), -3)
        place(base, C("b2", lambda: art_text_card(["BAS", "DIKHAWA"], w=400, fill=(229, 57, 53), fg=WHITE, size=70, font=FH(70)), border=8), 3 * W / 4 - 10, 1100, spring((t - 0.95) / 0.4), 3)
    if t > 1.4:
        kv = clamp((t - 1.4) / 0.12)
        place(base, S("vs", lambda: art_stamp("VS", col=YEL)), W / 2, 1100, (1.6 - 0.9 * eo(kv)) * 0.55, -8, alpha=kv)
    if t > 1.9: place(base, C("fol", lambda: art_tag("COMMENT KARO • FOLLOW", col=WHITE, size=54), border=6), W / 2, 1420, spring((t - 1.9) / 0.4), -2)
    return base


SCENES = [s0, s1, s2, s3, s4, s5]

def caption(base, i, t, dur):
    words = LINES[i].split(); n = max(1, math.ceil(len(words) / 5)); per = math.ceil(len(words) / n)
    j = min(n - 1, int(t / max(0.01, dur) * n)); txt = " ".join(words[j * per:(j + 1) * per])
    f = FB(56); w = f.getlength(txt) + 60; dd = ImageDraw.Draw(base); y = 1700
    dd.rounded_rectangle([W / 2 - w / 2, y, W / 2 + w / 2, y + 100], 24, fill=WHITE)
    dd.text((W / 2 - w / 2 + 30, y + 8), txt, font=f, fill=INK)


def render_scene(i, t):
    dur = B[i + 1] - B[i]; im = SCENES[i](t, dur); caption(im, i, t, dur); return im


def frame(T):
    i = max(j for j in range(len(SCENES)) if B[j] <= T); t = T - B[i]
    im = render_scene(i, t)
    if i > 0 and t < 0.18:
        im = whip(im, render_scene(i - 1, B[i] - B[i - 1] - 0.001), t / 0.18)
    return im.convert("RGB")


if os.environ.get("PREVIEW"):
    ts = [float(x) for x in os.environ["PREVIEW"].split(",")]
    ims = [frame(t).resize((360, 640)) for t in ts]
    sheet = Image.new("RGB", (360 * len(ims), 640)); [sheet.paste(im, (360 * i, 0)) for i, im in enumerate(ims)]
    sheet.save(os.path.join(WD, "preview.png")); sys.exit()

# ---------------------------------------------------------------- audio (voice untouched: no trim, no speed, no loudness change)
SR = sfx.SR; tr = np.zeros(int(SR * (TOTAL + 5)))
def add(clip, at, lvl):
    s = int(SR * at); e = min(len(tr), s + len(clip)); tr[s:e] += clip[:e - s] * lvl
def E(name):
    x, sr = sf.read(os.path.join(WD, "fx", name + ".wav"))
    if x.ndim > 1: x = x.mean(1)
    if sr != SR:
        import soxr; x = soxr.resample(x, sr, SR)
    return x
wh = sfx.FX["whoosh"]()
for i in range(1, 6): add(wh, B[i] - 0.05, 0.45)

plan = [(0.0, "train", 0.7), (1.6, "zap", 0.8), (1.6, "stamp", 0.8),
        (B[1] + 0.4, "ding", 0.3), (B[1] + 3.4, "boom", 0.4),
        (B[2] + 0.0, "wind", 0.5), (B[2] + 0.2, "train", 0.5), (B[2] + 3.6, "zap", 0.6), (B[2] + 5.6, "ding", 0.4),
        (B[3] + 0.0, "gate", 0.5), (B[3] + 1.4, "boom", 0.4), (B[3] + 3.8, "ding", 0.25), (B[3] + 4.05, "ding", 0.25), (B[3] + 4.3, "ding", 0.25), (B[3] + 4.55, "ding", 0.25),
        (B[4] + 0.6, "train", 0.4), (B[4] + 3.6, "ding", 0.3), (B[4] + 4.5, "ding", 0.3),
        (B[5] + 1.4, "stamp", 0.9), (B[5] + 1.6, "crowd", 0.3)]
for at, nm, lv in plan: add(E(nm), at, lv)
tr = np.clip(tr[:int(SR * (TOTAL + 0.5))], -0.98, 0.98) * 0.5
fxp = os.path.join(WD, "fxmix.wav")
with wave.open(fxp, "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((tr * 32767).astype(np.int16).tobytes())
p = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                      "-i", os.path.join(WD, "voice.wav"), "-i", fxp, "-filter_complex",
                      "[1:a]aresample=48000,aformat=channel_layouts=stereo[v];[2:a]aresample=48000,aformat=channel_layouts=stereo[f];[v][f]amix=inputs=2:normalize=0[a]",
                      "-map", "0:v", "-map", "[a]", "-t", f"{TOTAL:.2f}",
                      "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "19", "-preset", "veryfast", "-c:a", "aac", "-b:a", "192k", OUT], stdin=subprocess.PIPE)
for k in range(int(TOTAL * FPS)): p.stdin.write(frame(k / FPS).tobytes())
p.stdin.close(); p.wait(); print("wrote", OUT, TOTAL)
