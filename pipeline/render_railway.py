"""16:9 long-form explainer, dark paper-cutout style: Railway 27,300 viral notice, Sach ya Jhooth.
Usage: python3 render_elections.py workdir out.mp4
  workdir: proc/ch{i}.wav (cleaned voice per chapter), proc/al{i}/timings.json, beats.json, people/, fx/
  PREVIEW=t1,t2,... renders a contact sheet; PART=k/n renders only frames k of n (parallel), AUDIO_ONLY=1 builds the mix.
"""
import json, math, os, random, subprocess, sys
import numpy as np
import soundfile as sf
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
WD, OUT = sys.argv[1], sys.argv[2]
src = open(os.path.join(HERE, "demo_cutout.py")).read()
src = src[:src.rindex('if os.environ.get("PREVIEW")')].replace("W, H, FPS, DUR = 1080, 1920, 30, 5.0", "W, H, FPS, DUR = 1920, 1080, 25, 5.0")
ns = {"__file__": os.path.join(HERE, "demo_cutout.py")}
_argv = sys.argv; sys.argv = ["x", OUT]
exec(src, ns); g = globals()
for k, v in ns.items():
    if not k.startswith("__"): g[k] = v
sys.argv = _argv
import sfx

WHITE = (255, 255, 255)
d2 = open(os.path.join(HERE, "render_delim2.py")).read()
exec(d2[d2.index("def art_text_card"):d2.index("def s0(")], g)
PPL = os.path.join(WD, "people")
WHITE = (255, 255, 255); GRN, RD = (60, 200, 120), (229, 57, 53); LGRN, LRD = (105, 240, 140), (255, 82, 82)
SAFF, LSAFF, BLUE, GREY, GOLD = (255, 140, 40), (255, 196, 120), (70, 130, 255), (120, 126, 145), (255, 205, 60)
DIM = (44, 48, 64)

# ---------------------------------------------------------------- timeline
BEATS = json.load(open(os.path.join(WD, "beats.json")))
SR = 48000
CARD = 2.0      # chapter card before chapters 1..6
TAIL = 3.0      # end card
timeline, chapters, voice_parts, t0 = [], [], [], 0.0
for ci, (cname, beats) in enumerate(BEATS):
    if ci > 0:
        timeline.append(dict(key="card", ci=ci, name=cname, start=t0, end=t0 + CARD, text=""))
        t0 += CARD
    chapters.append((t0 - CARD if ci else 0.0, cname))
    x, _ = sf.read(os.path.join(WD, "proc", f"ch{ci}.wav"))
    tm = json.load(open(os.path.join(WD, "proc", f"al{ci}", "timings.json")))["scenes"]
    voice_parts.append((t0, x))
    for bi, ((key, text), tt) in enumerate(zip(beats, tm)):
        st = t0 + (0 if bi == 0 else tt["start"])
        timeline.append(dict(key=key, ci=ci, start=st, sp0=t0 + tt["start"], sp1=t0 + tt["end"], text=text))
    dur = len(x) / SR
    t0 += dur + 0.35
timeline.append(dict(key="endcard", ci=6, start=t0, end=t0 + TAIL, text=""))
TOTAL = t0 + TAIL
for k in range(len(timeline) - 1): timeline[k]["end"] = timeline[k + 1]["start"]
timeline[-1]["end"] = TOTAL


def KW(beat, word, occ=1):
    """local time (s from beat start) when `word` is spoken (char-proportional within the speech span)."""
    txt = beat["text"].lower(); i = -1
    for _ in range(occ): i = txt.find(word.lower(), i + 1)
    if i < 0: return 0.0
    return (beat["sp0"] - beat["start"]) + (beat["sp1"] - beat["sp0"]) * i / max(1, len(txt))


# ---------------------------------------------------------------- art (16:9 helpers)
def pol(name, w, border=6):
    return C(f"pol{name}{w}", lambda: polaroid(name, w), border=border)


def T(key, text, col=YEL, fg=INK, size=56):
    return C(f"tag{key}", lambda: art_tag(text, col=col, fg=fg, size=size), border=6)


def card(key, lines, w=700, fill=WHITE, size=60, fg=INK):
    return C(f"card{key}", lambda: art_text_card(lines, w=w, fill=fill, fg=fg, size=size, font=FH(size)), border=8)


def big(key, text, col, size=200):
    return S(f"big{key}{size}", lambda: art_big(text, col=col, size=size))


def pop(base, im, x, y, t, at, rot=0, s=1.0, dur=0.4):
    if t < at: return
    place(base, im, x, y, s * spring((t - at) / dur), rot + jit(t, hash(id(im)) % 97, 0.8))


def slide_in(base, im, x, y, t, at, rot=0, frm="b", s=1.0):
    if t < at: return
    k = spring((t - at) / 0.5)
    dx, dy = {"b": (0, 900), "l": (-1300, 0), "r": (1300, 0), "t": (0, -900)}[frm]
    place(base, im, x + dx * (1 - k), y + dy * (1 - k), s, rot + jit(t, 7, 0.8))


def counter(base, t, at, dur, target, x, y, size=220, col=YEL, prefix="", suffix="", dec=0):
    if t < at: return
    p = clamp((t - at) / dur); v = target * eo(p)
    txt = f"{prefix}{v:.{dec}f}{suffix}" if dec else f"{prefix}{int(round(v)):,}{suffix}"
    place(base, art_big(txt, col=col, size=size), x, y, 1.0 + (0.04 * math.sin(t * 14) if p >= 1 else 0), jit(t, 9, 1.2))


def arrow(base, x0, y0, x1, y1, k, col=YEL, w=14):
    if k <= 0: return
    d = ImageDraw.Draw(base); xe, ye = x0 + (x1 - x0) * k, y0 + (y1 - y0) * k
    d.line([(x0, y0), (xe, ye)], fill=col, width=w)
    a = math.atan2(ye - y0, xe - x0); L = 34
    d.polygon([(xe + 8 * math.cos(a), ye + 8 * math.sin(a)), (xe - L * math.cos(a - 0.5), ye - L * math.sin(a - 0.5)),
               (xe - L * math.cos(a + 0.5), ye - L * math.sin(a + 0.5))], fill=col)


def hbar(base, x, y, w, h, frac, col, label=None, val=None, k=1.0):
    d = ImageDraw.Draw(base)
    d.rounded_rectangle([x, y, x + w, y + h], h // 2, fill=DIM)
    fw = max(h, w * frac * eo(k))
    d.rounded_rectangle([x, y, x + fw, y + h], h // 2, fill=col)
    if label: d.text((x, y - 62), label, font=FH(48), fill=WHITE)
    if val: d.text((x + fw + 20, y + h / 2 - 38), val, font=FH(60), fill=col)


# hemicycle seats -----------------------------------------------------------
_HEMI = {}
def hemi_pos(n, cx, cy, r0, r1):
    key = (n, cx, cy, r0, r1)
    if key in _HEMI: return _HEMI[key]
    rows = max(5, int(round(math.sqrt(n / 9))))
    radii = [r0 + (r1 - r0) * i / (rows - 1) for i in range(rows)]
    tot = sum(radii); cnt = [int(round(n * r / tot)) for r in radii]; cnt[-1] += n - sum(cnt)
    pts = []
    for r, c in zip(radii, cnt):
        for j in range(c):
            a = math.pi * (1 - (j + 0.5) / c)
            pts.append((a, cx + r * math.cos(a), cy - r * math.sin(a)))
    pts.sort(key=lambda p: -p[0])
    out = [(x, y) for _, x, y in pts]
    _HEMI[key] = (out, (r1 - r0) / (rows - 1) * 0.36)
    return _HEMI[key]


def hemicycle(base, n, cx, cy, r0, r1, colors, reveal=1.0):
    """colors: list of (count, col) from LEFT to right; remaining seats DIM."""
    pts, rad = hemi_pos(n, cx, cy, r0, r1)
    d = ImageDraw.Draw(base); seq = []
    for c, col in colors: seq += [col] * c
    seq += [DIM] * (n - len(seq))
    show = int(n * clamp(reveal))
    for i, (x, y) in enumerate(pts):
        if i >= show: break
        d.ellipse([x - rad, y - rad, x + rad, y + rad], fill=seq[i])


def art_evm():
    im = Image.new("RGBA", (700, 520), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 60, 330, 520], 26, fill=(205, 210, 220)); d.rounded_rectangle([20, 80, 310, 500], 18, fill=(235, 238, 244))
    cols = [(255, 120, 60), (70, 130, 255), (60, 200, 120), (200, 90, 200)]
    for i in range(4):
        y = 110 + i * 95; d.rounded_rectangle([40, y, 200, y + 70], 10, fill=WHITE, outline=(170, 175, 190), width=3)
        d.ellipse([60, y + 15, 100, y + 55], fill=cols[i]); d.text((112, y + 10), "ABCD"[i], font=FH(48), fill=INK)
        d.ellipse([235, y + 12, 285, y + 62], fill=(30, 80, 200))
    d.text((90, 8), "EVM", font=FH(50), fill=INK)
    d.rounded_rectangle([390, 60, 700, 520], 26, fill=(70, 76, 92)); d.rounded_rectangle([420, 110, 670, 330], 14, fill=(20, 22, 30))
    d.text((450, 8), "VVPAT", font=FH(50), fill=INK)
    return im


def art_slip():
    im = Image.new("RGBA", (220, 180), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rectangle([0, 0, 220, 180], fill=WHITE); d.ellipse([20, 30, 90, 100], fill=(255, 120, 60))
    d.text((105, 30), "A", font=FH(80), fill=INK); d.line([(20, 135), (200, 135)], fill=(150, 150, 150), width=4)
    return im


def art_doc(title, lines=5, tick=False):
    im = Image.new("RGBA", (420, 540), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, 420, 540], 18, fill=(248, 246, 238))
    d.text((30, 24), title, font=FH(56), fill=INK)
    for i in range(lines):
        y = 130 + i * 70; d.rounded_rectangle([30, y, 390 - (i % 2) * 80, y + 22], 10, fill=(200, 200, 205))
    if tick: d.line([(250, 470), (290, 510), (380, 400)], fill=GRN, width=22)
    return im


def art_ballot():
    im = Image.new("RGBA", (560, 600), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, 560, 600], 16, fill=(248, 246, 238)); d.rectangle([0, 0, 560, 90], fill=(120, 60, 160))
    d.text((30, 10), "RAJYA SABHA BALLOT", font=FH(48), fill=WHITE)
    for i, (n, p) in enumerate([("Candidate A", "1"), ("Candidate B", "2"), ("Candidate C", "3"), ("Candidate D", "")]):
        y = 120 + i * 115; d.line([(20, y + 100), (540, y + 100)], fill=(200, 200, 205), width=3)
        d.text((40, y + 20), n, font=FB(50), fill=INK); d.rounded_rectangle([420, y + 12, 510, y + 92], 10, outline=INK, width=4)
        if p: d.text((448, y + 8), p, font=FH(66), fill=(30, 80, 200))
    return im


def art_icon(kind, s=200, col=WHITE):
    im = Image.new("RGBA", (s, s), (0, 0, 0, 0)); d = ImageDraw.Draw(im); u = s / 200
    if kind == "person":
        d.ellipse([70 * u, 20 * u, 130 * u, 80 * u], fill=col); d.rounded_rectangle([40 * u, 90 * u, 160 * u, 190 * u], 50 * u, fill=col)
    elif kind == "bell":
        d.pieslice([30 * u, 25 * u, 170 * u, 175 * u], 180, 360, fill=col); d.rectangle([30 * u, 100 * u, 170 * u, 145 * u], fill=col)
        d.rectangle([15 * u, 140 * u, 185 * u, 158 * u], fill=col); d.ellipse([82 * u, 155 * u, 118 * u, 190 * u], fill=col)
    elif kind == "thumb":
        d.rounded_rectangle([20 * u, 90 * u, 70 * u, 185 * u], 10 * u, fill=col)
        d.polygon([(80 * u, 90 * u), (110 * u, 20 * u), (135 * u, 30 * u), (125 * u, 85 * u), (180 * u, 85 * u), (180 * u, 185 * u), (80 * u, 185 * u)], fill=col)
    elif kind == "lock":
        d.arc([50 * u, 15 * u, 150 * u, 125 * u], 180, 360, fill=col, width=int(20 * u)); d.rectangle([50 * u, 65 * u, 60 * u, 95 * u], fill=col)
        d.rectangle([140 * u, 65 * u, 150 * u, 95 * u], fill=col); d.rounded_rectangle([30 * u, 90 * u, 170 * u, 190 * u], 16 * u, fill=col)
    elif kind == "cam":
        d.rounded_rectangle([20 * u, 60 * u, 150 * u, 130 * u], 14 * u, fill=col); d.polygon([(150 * u, 75 * u), (190 * u, 55 * u), (190 * u, 135 * u), (150 * u, 115 * u)], fill=col)
        d.ellipse([110 * u, 80 * u, 135 * u, 105 * u], fill=RD); d.rectangle([60 * u, 130 * u, 80 * u, 185 * u], fill=col)
    elif kind == "crown":
        d.polygon([(20 * u, 160 * u), (20 * u, 60 * u), (65 * u, 110 * u), (100 * u, 40 * u), (135 * u, 110 * u), (180 * u, 60 * u), (180 * u, 160 * u)], fill=col)
    elif kind == "eye":
        d.ellipse([10 * u, 55 * u, 190 * u, 145 * u], fill=col); d.ellipse([70 * u, 70 * u, 130 * u, 130 * u], fill=INK)
    elif kind == "cal":
        d.rounded_rectangle([20 * u, 35 * u, 180 * u, 185 * u], 16 * u, fill=col); d.rectangle([20 * u, 35 * u, 180 * u, 75 * u], fill=RD)
        for i in range(3):
            for j in range(3): d.rectangle([40 * u + j * 48 * u, 90 * u + i * 30 * u, 70 * u + j * 48 * u, 110 * u + i * 30 * u], fill=(180, 180, 190))
    elif kind == "gov":
        d.rectangle([30 * u, 70 * u, 170 * u, 85 * u], fill=col); d.polygon([(20 * u, 70 * u), (100 * u, 20 * u), (180 * u, 70 * u)], fill=col)
        for i in range(4): d.rectangle([42 * u + i * 36 * u, 90 * u, 62 * u + i * 36 * u, 165 * u], fill=col)
        d.rectangle([20 * u, 165 * u, 180 * u, 185 * u], fill=col)
    return im


def icon(kind, s=200, col=WHITE):
    return C(f"ic{kind}{s}{col}", lambda: art_icon(kind, s, col), border=8)


# ---------------------------------------------------------------- beats
NOTICE_W = 665
def notice(base, cx, cy, w, t, at=0.0, rot=-2, frm="b", boxes=(), label=True):
    w = int(w * 0.84); cy = cy - 20
    card = pol("notice.jpg", w)
    if t < at: return None
    k = spring((t - at) / 0.5)
    dx, dy = {"b": (0, 900), "l": (-1300, 0), "r": (1300, 0)}[frm]
    x0, y0 = cx + dx * (1 - k), cy + dy * (1 - k)
    place(base, card, x0, y0, 1.0, rot)
    kk = w / NOTICE_W; dd = ImageDraw.Draw(base)
    for (x1, y1, x2, y2, bt) in boxes:
        if t < bt: continue
        p = clamp((t - bt) / 0.3); pad = 8
        X1 = x0 - card.width / 2 + 66 + x1 * kk - pad; Y1 = y0 - card.height / 2 + 66 + y1 * kk - pad
        X2 = x0 - card.width / 2 + 66 + x2 * kk + pad; Y2 = y0 - card.height / 2 + 66 + y2 * kk + pad
        cxm, cym = (X1 + X2) / 2, (Y1 + Y2) / 2
        dd.rounded_rectangle([cxm - (cxm - X1) * p, cym - (cym - Y1) * p, cxm + (X2 - cxm) * p, cym + (Y2 - cym) * p], 10, outline=YEL, width=7)
    if label: place(base, T("vn", "VIRAL NOTICE • OFFICIAL NAHI?", col=LRD, fg=WHITE, size=40), x0, y0 + card.height / 2 - 30, 1.0, 2)
    return (x0, y0)


def flag_icon(s=200):
    def mk():
        im = Image.new("RGBA", (s, s), (0, 0, 0, 0)); d = ImageDraw.Draw(im); u = s / 200
        d.rectangle([40 * u, 20 * u, 54 * u, 190 * u], fill=WHITE)
        d.polygon([(54 * u, 25 * u), (180 * u, 60 * u), (54 * u, 100 * u)], fill=LRD)
        return im
    return C(f"flag{s}", mk, border=8)


def stopwatch(base, x, y, r, t, at, total=30):
    if t < at: return
    dd = ImageDraw.Draw(base); u = t - at; k = spring(u / 0.4); rr = r * k
    dd.ellipse([x - rr, y - rr, x + rr, y + rr], fill=(36, 40, 54), outline=WHITE, width=10)
    dd.rectangle([x - 22, y - rr - 34, x + 22, y - rr - 8], fill=WHITE)
    a = -math.pi / 2 + 2 * math.pi * ((u * 2) % total) / total
    dd.pieslice([x - rr * 0.85, y - rr * 0.85, x + rr * 0.85, y + rr * 0.85], -90, math.degrees(a), fill=YEL)
    dd.line([(x, y), (x + rr * 0.8 * math.cos(a), y + rr * 0.8 * math.sin(a))], fill=INK, width=10)
    txt = "30s"; f = FH(int(r * 0.5)); dd.text((x - f.getlength(txt) / 2, y + rr * 0.15), txt, font=f, fill=WHITE)


def chips(base, items, x0, y, t, ats, size=50, gap=30, cols=None, rot=True):
    x = x0
    for i, (txt, col) in enumerate(items):
        im = T("ch" + txt, txt, col=col, fg=WHITE if col in (LRD, RD, BLUE) else INK, size=size)
        w = im.width
        if cols and i % cols == 0 and i: x = x0; y += im.height + 20
        if t > ats[i]: pop(base, im, x + w / 2, y, t, ats[i], [-3, 2, -2, 3][i % 4] if rot else 0)
        x += w + gap


def browser_bar(key, url, w=1100):
    def mk():
        im = Image.new("RGBA", (w, 150), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        d.rounded_rectangle([0, 0, w, 150], 26, fill=(225, 228, 236))
        for i, c in enumerate([(255, 95, 87), (255, 189, 46), (40, 200, 64)]): d.ellipse([26 + i * 40, 58, 54 + i * 40, 86], fill=c)
        d.rounded_rectangle([170, 30, w - 30, 120], 40, fill=WHITE)
        d.text((210, 38), url, font=FH(56), fill=(30, 80, 200))
        return im
    return C("bb" + key, mk, border=8)


def tl_node(base, x, y, yr, txt, verdict, t, at, col=LRD):
    if t < at: return
    dd = ImageDraw.Draw(base); k = spring((t - at) / 0.4)
    dd.ellipse([x - 22 * k, y - 22 * k, x + 22 * k, y + 22 * k], fill=YEL)
    place(base, big("yr" + yr + txt[:3], yr, YEL, 90), x, y - 110, k, 0)
    place(base, card("tn" + txt, [txt], w=470, fill=WHITE, size=46), x, y + 140, k, [-2, 2, -1][hash(txt) % 3])
    if t > at + 0.8: pop(base, T("tv" + verdict + txt[:4], verdict, col=col, fg=WHITE, size=42), x, y + 290, t, at + 0.8, -3)


def fake_timeline(base, t, upto, ats):
    dd = ImageDraw.Draw(base); dd.line([(160, 470), (1760, 470)], fill=WHITE, width=6)
    nodes = [("2023", "29,000 ALP/TECH", "PIB: FAKE"), ("2023", "19,800 RPF", "MINISTRY: FAKE"), ("2025", "30,307 NTPC", "RRB: BHRAMAK")]
    for i in range(upto):
        tl_node(base, 400 + i * 560, 470, nodes[i][0], nodes[i][1], nodes[i][2], t, ats[i])


# CH0 ----------------------------------------------------------------------
def b_h_claim(b, t, d, base):
    slide_in(base, pol("train.jpg", 860), 560, 500, t, 0.0, -3, "l")
    counter(base, t, 0.3, 1.2, 27300, 1440, 300, size=200, col=YEL)
    pop(base, T("nk", "RAILWAY NAUKRIYAN", col=WHITE, size=52), 1440, 450, t, 0.8, 2)
    for i, (w, txt, col) in enumerate([("10th", "SIRF 10TH PASS", LGRN), ("18,000", "SALARY ₹18,000+", YEL), ("1 january", "FORM: 1 JANUARY", LSAFF)]):
        at = KW(b, w) - 0.2
        if t > at: pop(base, T("hc" + txt, txt, col=col, size=56), 1440, 600 + i * 140, t, at, [-3, 2, -2][i])
    return base


def b_h_viral(b, t, d, base):
    slide_in(base, pol("phone.jpg", 820), 600, 480, t, 0.0, 3, "l")
    for i, (w, txt, col) in enumerate([("whatsapp", "WHATSAPP", (60, 200, 120)), ("facebook", "FACEBOOK", BLUE), ("youtube", "YOUTUBE", RD)]):
        at = KW(b, w) - 0.2
        if t > at: pop(base, T("pl" + txt, txt, col=col, fg=WHITE, size=60), 1450, 260 + i * 150, t, at, [-4, 3, -2][i])
    rng = random.Random(3)
    for i in range(8):
        tt = t - 0.8 - i * 0.4
        if tt > 0: place(base, T("fw", "Forwarded", col=(220, 248, 198), size=40), rng.uniform(150, 1100), 900 - 120 * tt, spring(tt / 0.3), rng.uniform(-8, 8), alpha=clamp(2.2 - tt))
    if t > KW(b, "lakhon"): pop(base, card("lakhon", ["LAKHON YUVA", "FORM KI TAIYAARI MEIN"], w=640, fill=YEL, size=56), 1450, 780, t, KW(b, "lakhon"), 2)
    return base


def b_h_gadbad(b, t, d, base):
    notice(base, 620, 560, 560, t, 0.0, -4, "l", label=False)
    pop(base, big("q?", "?", LRD, 380), 1450, 420, t, 0.6, 10)
    sh = stamp_in(base, "gad", "GADBAD!", LRD, 1450, 780, t, KW(b, "gadbad"), -6, 1.0)
    return shake_im(base, sh)


def b_h_plan(b, t, d, base):
    p = notice(base, 620, 560, 560, t, 0.0, -2, "b", label=False)
    if p and t > 0.6:
        u = (t - 0.6) % 3.0 / 3.0; mx, my = p[0] - 180 + 360 * u, p[1] - 300 + 600 * u
        dd = ImageDraw.Draw(base); dd.ellipse([mx - 80, my - 80, mx + 80, my + 80], outline=YEL, width=12)
        dd.line([(mx + 58, my + 58), (mx + 130, my + 130)], fill=YEL, width=22)
    pop(base, S("syj", lambda: art_strip("SACH YA JHOOTH?", bg=YEL, size=100, seed=3)), 1400, 300, t, KW(b, "sach") - 0.3, -3)
    pop(base, T("ekek", "EK-EK LINE KI JAANCH", col=WHITE, size=56), 1400, 520, t, KW(b, "ek-ek"), 2)
    return base


def b_h_30s(b, t, d, base):
    stopwatch(base, 560, 540, 260, t, 0.2)
    pop(base, card("30c", ["KISI BHI SARKARI", "NOTICE KA", "30 SECOND CHECK"], w=760, fill=WHITE, size=64), 1350, 470, t, KW(b, "30 second") - 0.5, 2)
    pop(base, T("endv", "VIDEO KE END MEIN", col=YEL, size=52), 1350, 800, t, 0.4, -3)
    return base


def b_h_sub(b, t, d, base):
    at = KW(b, "subscribe") - 0.3
    pop(base, card("hisab2", ["Har khabar ka", "ASLI HISAB"], w=820, fill=WHITE, size=80), 560, 470, t, 0.2, -3)
    pulse_btn(base, "subL", "SUBSCRIBE", RD, 1360, 470, t, at)
    if t > at + 0.4:
        sw = math.sin((t - at) * 14) * 18 * max(0, 1 - (t - at - 0.4) / 1.5)
        place(base, icon("bell", 150, YEL), 1690, 470, spring((t - at - 0.4) / 0.4), sw)
    if t > KW(b, "chalo"): pop(base, S("shuru", lambda: art_strip("CHALO SHURU KARTE HAIN!", bg=YEL, size=80, seed=2)), 960, 860, t, KW(b, "chalo"), 2)
    return base


# CH1 ----------------------------------------------------------------------
def b_c_intro(b, t, d, base):
    notice(base, 960, 560, 600, t, 0.0, -1, "b")
    pop(base, T("likha", "LIKHA KYA HAI?", col=YEL, size=60), 1560, 300, t, 0.6, 4)
    return base


def b_c_posts(b, t, d, base):
    notice(base, 560, 560, 620, t, 0.0, -2, "l", boxes=[(575, 625, 662, 662, KW(b, "27,300") - 0.3)])
    counter(base, t, KW(b, "27,300") - 0.3, 1.2, 27300, 1420, 380, size=210, col=YEL)
    pop(base, T("gd", "GROUP D • LEVEL 1", col=WHITE, size=56), 1420, 560, t, KW(b, "group d"), -2)
    pop(base, T("nkm", "NOTICE KE MUTABIK", col=LRD, fg=WHITE, size=44), 1420, 700, t, 0.3, 3)
    return base


def b_c_roles(b, t, d, base):
    slide_in(base, pol("worker.jpg", 760), 500, 480, t, 0.0, -3, "l")
    roles = [("TRACK MAINTAINER", "track"), ("POINTSMAN", "pointsman"), ("ASSISTANT", "assistant")]
    for i, (txt, w) in enumerate(roles):
        if t > KW(b, w) - 0.2: pop(base, T("rl" + txt, txt, col=YEL, size=58), 1380, 250 + i * 130, t, KW(b, w) - 0.2, [-3, 2, -2][i])
    deps = [("ENGINEERING", "engineering"), ("MECHANICAL", "mechanical"), ("ELECTRICAL", "electrical"), ("S&T", "signal")]
    for i, (txt, w) in enumerate(deps):
        at = KW(b, w) - 0.2
        if t > at: pop(base, T("dp" + txt, txt, col=WHITE, size=46), 1180 + (i % 2) * 400, 700 + (i // 2) * 120, t, at, [2, -3, 3, -2][i])
    return base


def b_c_dates(b, t, d, base):
    notice(base, 480, 560, 560, t, 0.0, -2, "l", boxes=[(30, 180, 662, 220, KW(b, "1 january") - 0.2)])
    for i, (w, txt, sub, col) in enumerate([("1 january", "1 JAN 2027", "FORM SHURU", LGRN), ("1 february", "1 FEB 2027", "AAKHRI TAREEKH", LRD)]):
        at = KW(b, w) - 0.2; x = 1180 + i * 470
        if t > at:
            pop(base, icon("cal", 200, WHITE), x, 360, t, at, [-4, 4][i])
            pop(base, card("dt" + txt, [txt], w=420, fill=col, size=62, fg=WHITE if col == LRD else INK), x, 580, t, at + 0.2, [2, -2][i])
            pop(base, T("ds" + sub, sub, col=WHITE, size=42), x, 720, t, at + 0.4, 0)
    if t > KW(b, "1 february"): arrow(base, 1300, 580, 1530, 580, clamp((t - KW(b, "1 february")) / 0.4), YEL)
    return base


def b_c_salary(b, t, d, base):
    counter(base, t, KW(b, "18,000") - 0.4, 1.0, 18000, 960, 400, size=260, col=LGRN, prefix="₹")
    pop(base, T("lv1", "7th PAY COMMISSION • LEVEL 1", col=WHITE, size=54), 960, 600, t, KW(b, "7th") - 0.3, -2)
    pop(base, T("bp", "BASIC PAY / MAHINA", col=YEL, size=52), 760, 760, t, KW(b, "basic") - 0.2, 3)
    pop(base, T("allow", "+ ALLOWANCES", col=LGRN, size=52), 1220, 760, t, KW(b, "allowances") - 0.2, -3)
    pop(base, T("nkm2", "NOTICE KE MUTABIK", col=LRD, fg=WHITE, size=40), 960, 900, t, 0.5, 0)
    return base


def b_c_cen(b, t, d, base):
    notice(base, 500, 560, 600, t, 0.0, -2, "l", boxes=[(100, 80, 600, 110, KW(b, "cen") - 0.2)])
    pop(base, card("cen1", ["CEN NO.", "09/2026"], w=560, fill=YEL, size=96), 1400, 420, t, KW(b, "cen") - 0.1, 3)
    if t > KW(b, "yaad"): return shake_im(base, stamp_in(base, "yaad", "YAAD RAKHNA!", LRD, 1400, 760, t, KW(b, "yaad"), -5, 0.8))
    return base


def b_c_dream(b, t, d, base):
    items = [("10th", "10TH PASS", LGRN), ("18,000", "₹18,000+ SALARY", YEL), ("27 hazaar", "27,300 SEATEIN", LSAFF)]
    for i, (w, txt, col) in enumerate(items):
        at = KW(b, w) - 0.2
        if t > at: pop(base, card("dr" + txt, [txt], w=680, fill=col, size=74), 960 + [-300, 280, -120][i], 230 + i * 200, t, at, [-3, 3, -2][i])
    if t > KW(b, "kaun"): pop(base, S("kaun", lambda: art_strip("KAUN NAHI CHAHEGA?", bg=WHITE, size=96, seed=5)), 960, 880, t, KW(b, "kaun"), -2)
    return base


def b_c_share(b, t, d, base):
    slide_in(base, pol("phone.jpg", 760), 520, 480, t, 0.0, -3, "l")
    for i in range(6):
        tt = t - 0.3 - i * 0.25
        if tt > 0: arrow(base, 900, 480, 900 + 380 * math.cos(-0.9 + i * 0.36), 480 + 380 * math.sin(-0.9 + i * 0.36), clamp(tt / 0.4), YEL, 10)
    pop(base, T("tezi", "TEZI SE SHARE", col=YEL, size=60), 1450, 250, t, 0.4, 3)
    if t > KW(b, "news"): pop(base, card("newsc", ["KUCH NEWS SITES:", '"NOTICE JAARI HO GAYA"'], w=760, fill=WHITE, size=56), 1450, 760, t, KW(b, "news"), -2)
    return base


def b_c_twist(b, t, d, base):
    notice(base, 960, 520, 520, t, 0.0, 3, "b", label=False)
    return shake_im(base, stamp_in(base, "twist", "TWIST!", YEL, 960, 560, t, max(0.3, KW(b, "twist")), -8, 1.4))


# CH2 ----------------------------------------------------------------------
def b_n_recall(b, t, d, base):
    pop(base, card("cen2", ["CEN NO.", "09/2026"], w=760, fill=YEL, size=130), 960, 500, t, 0.1, -3)
    pop(base, T("yh", "YAAD HAI?", col=WHITE, size=64), 960, 160, t, 0.0, 2)
    return base


def b_n_what(b, t, d, base):
    words = [("C", "CENTRALISED", "centralised"), ("E", "EMPLOYMENT", "employment"), ("N", "NOTIFICATION", "notification")]
    for i, (l, wd, kw) in enumerate(words):
        at = KW(b, kw) - 0.3
        if t > at:
            pop(base, big("L" + l, l, YEL, 160), 260, 230 + i * 180, t, at, 0)
            pop(base, T("w" + wd, wd, col=WHITE, size=64), 620, 240 + i * 180, t, at + 0.15, [-2, 2, -1][i])
    tt = KW(b, "train")
    if t > tt - 0.5:
        slide_in(base, pol("train.jpg", 620), 1450, 430, t, tt - 0.5, 3, "r")
        pop(base, T("tn", "HAR TRAIN = ALAG NUMBER", col=YEL, size=46), 1450, 720, t, tt, -2)
        pop(base, T("tc", "HAR BHARTI = ALAG CEN", col=LGRN, size=46), 1450, 840, t, tt + 0.4, 2)
    return base


def b_n_clash(b, t, d, base):
    to, ti = KW(b, "official pdf"), KW(b, "isolated")
    if t > to - 0.3:
        slide_in(base, C("docO", lambda: art_doc("CEN 09/2026", 5, tick=True), border=8), 480, 460, t, to - 0.3, -4, "l")
        pop(base, T("ofp", "RRB OFFICIAL PDF", col=LGRN, size=50), 480, 790, t, to, 2)
    if t > ti - 0.3: pop(base, card("iso", ["= ISOLATED", "CATEGORIES"], w=520, fill=LGRN, size=60), 480, 930, t, ti - 0.3, -2)
    tg = KW(b, "group d")
    if t > tg - 0.2:
        slide_in(base, pol("notice.jpg", 380), 1440, 430, t, tg - 0.2, 4, "r")
        pop(base, T("vgd", "VIRAL: GROUP D?", col=LRD, fg=WHITE, size=50), 1440, 790, t, tg, -2)
    if t > max(ti, tg) + 0.3:
        dd = ImageDraw.Draw(base); fl = int(t * 8) % 2
        pts = [(900, 300), (1010, 430), (930, 450), (1040, 620)]
        dd.line(pts, fill=YEL if fl else WHITE, width=16)
        pop(base, big("clash", "SAME NUMBER!", LRD, 90), 960, 160, t, max(ti, tg) + 0.3, 0)
    return base


def b_n_two(b, t, d, base):
    pop(base, card("1n1b", ["1 CEN NUMBER", "=", "1 BHARTI"], w=700, fill=WHITE, size=80), 560, 500, t, 0.2, -3)
    tn = KW(b, "aisa hota nahi")
    if t > KW(b, "do alag"): pop(base, card("2b", ["1 NUMBER", "2 BHARTIYAN?"], w=620, fill=LRD, size=74, fg=WHITE), 1400, 470, t, KW(b, "do alag"), 3)
    if t > tn: return shake_im(base, stamp_in(base, "nahi", "AISA HOTA NAHI", YEL, 1400, 820, t, tn, -5, 0.8))
    return base


def b_n_ten(b, t, d, base):
    pop(base, card("c09", ["CEN 09/2026"], w=600, fill=YEL, size=84), 520, 400, t, 0.2, -3)
    t10 = KW(b, "10 slash")
    if t > t10 - 0.3: pop(base, card("c10", ["CEN 10/2026"], w=600, fill=LSAFF, size=84), 1400, 400, t, t10 - 0.3, 3)
    if t > t10: pop(base, big("vs3", "VS", WHITE, 120), 960, 400, t, t10, 0)
    if t > KW(b, "ek hi notice"): pop(base, S("ekdo", lambda: art_strip("EK NOTICE, DO NUMBER?!", bg=LRD, fg=WHITE, size=90, seed=4)), 960, 760, t, KW(b, "ek hi notice"), -2)
    return base


def b_n_flag(b, t, d, base):
    place(base, flag_icon(320), 700, 520, spring(t / 0.4), -6 + 4 * math.sin(t * 5))
    pop(base, card("rf1", ["RED FLAG", "#1"], w=600, fill=LRD, size=110, fg=WHITE), 1300, 520, t, 0.3, 3)
    return base


# CH3 ----------------------------------------------------------------------
def b_m_q(b, t, d, base):
    pop(base, card("nwg", ["KYA NEWS WAALE", "BHI GALAT HAIN?"], w=900, fill=WHITE, size=90), 960, 500, t, 0.0, -2)
    return base


def b_m_news(b, t, d, base):
    pop(base, card("bnw", ["BADI NEWS WEBSITE:", '"27,300 KA NOTICE JAARI"'], w=1000, fill=WHITE, size=64), 960, 300, t, 0.2, -2)
    ta, tl = KW(b, "detailed"), KW(b, "link")
    if t > ta: pop(base, T("dna", "DETAILED NOTIFICATION: ABHI NAHI", col=LRD, fg=WHITE, size=54), 960, 600, t, ta, 2)
    if t > tl: pop(base, T("nol", "OFFICIAL LINK: NAHI DIYA", col=LRD, fg=WHITE, size=54), 960, 760, t, tl, -2)
    return base


def b_m_prep(b, t, d, base):
    pop(base, card("prep", ["EXAM PREP WEBSITES:", '"OFFICIALLY JAARI NAHI"'], w=1000, fill=YEL, size=64), 960, 330, t, 0.2, 2)
    tr = KW(b, "reportedly")
    if t > tr: return shake_im(base, stamp_in(base, "rfake", '"REPORTEDLY FAKE"', LRD, 960, 720, t, tr, -4, 0.8))
    return base


def b_m_split(b, t, d, base):
    dd = ImageDraw.Draw(base); k = eo(clamp(t / 0.5)); dd.line([(960, 150), (960, 150 + 600 * k)], fill=WHITE, width=6)
    pop(base, card("ja", ["MEDIA 1:", "JAARI HO GAYA"], w=600, fill=LGRN, size=64), 500, 400, t, 0.2, -3)
    pop(base, card("jn", ["MEDIA 2:", "JAARI NAHI HUA"], w=600, fill=LRD, size=64, fg=WHITE), 1420, 400, t, 0.6, 3)
    tp = KW(b, "pib")
    if t > tp - 0.5: pop(base, card("nob", ["RAILWAY / PIB:", "KOI OFFICIAL BAYAAN NAHI"], w=1100, fill=WHITE, size=64), 960, 820, t, tp - 0.5, -1)
    return base


def b_m_real(b, t, d, base):
    slide_in(base, pol("worker.jpg", 720), 480, 480, t, 0.0, -3, "l")
    pop(base, T("tyr", "ASLI TAIYAARI JAARI", col=LGRN, size=56), 1400, 250, t, 0.3, 2)
    t3 = KW(b, "30,000")
    if t > t3 - 0.3:
        counter(base, t, t3 - 0.3, 1.0, 30000, 1400, 470, size=190, col=YEL, prefix="~")
        pop(base, T("pds", "PAD • DECEMBER MEIN?", col=WHITE, size=52), 1400, 640, t, t3, -2)
        pop(base, T("rep", "REPORTS KE MUTABIK", col=GREY, fg=WHITE, size=40), 1400, 760, t, t3 + 0.5, 2)
    return base


def b_m_proof(b, t, d, base):
    pop(base, card("ab", ["ASLI BHARTI:", "AA SAKTI HAI"], w=700, fill=LGRN, size=74), 520, 450, t, 0.2, -3)
    tv = KW(b, "viral notice")
    if t > tv: pop(base, card("vn2", ["YE VIRAL NOTICE:", "KOI SABOOT NAHI"], w=760, fill=LRD, size=74, fg=WHITE), 1400, 450, t, tv, 3)
    return base


def b_m_like(b, t, d, base):
    pop(base, card("jaanch", ["Ab tak ki jaanch", "achhi lagi?"], w=760, fill=WHITE, size=80), 600, 470, t, 0.1, -3)
    at = KW(b, "like") - 0.3
    if t > at:
        place(base, icon("thumb", 240, (70, 140, 255)), 1400, 330, spring((t - at) / 0.4) * (1 + 0.08 * math.sin((t - at) * 10)), -8 + 6 * math.sin((t - at) * 6))
    pulse_btn(base, "likeL", "LIKE KARO!", (40, 120, 255), 1400, 620, t, at + 0.2)
    if t > KW(b, "form bharne"): pop(base, T("fbw", "FORM BHARNE WALON TAK PAHUNCHAO", col=YEL, size=46), 960, 900, t, KW(b, "form bharne"), 2)
    return base


# CH4 ----------------------------------------------------------------------
def b_p_intro(b, t, d, base):
    dd = ImageDraw.Draw(base); k = eo(clamp(t / 1.2)); dd.line([(160, 470), (160 + 1600 * k, 470)], fill=WHITE, width=6)
    pop(base, S("pat", lambda: art_strip("PEHLI BAAR NAHI!", bg=YEL, size=100, seed=6)), 960, 220, t, 0.2, -2)
    pop(base, T("ptn", "FAKE RAILWAY NOTICES KA PATTERN", col=WHITE, size=54), 960, 720, t, KW(b, "pattern"), 2)
    return base


def b_p_29(b, t, d, base):
    fake_timeline(base, t, 1, [0.2]); return base


def b_p_rpf(b, t, d, base):
    fake_timeline(base, t, 2, [-9, 0.2]); return base


def b_p_ntpc(b, t, d, base):
    fake_timeline(base, t, 3, [-9, -9, 0.2]); return base


def b_p_pattern(b, t, d, base):
    pop(base, S("pd", lambda: art_strip("PATTERN DEKHO...", bg=WHITE, size=90, seed=2)), 960, 180, t, 0.0, -2)
    items = [("bada number", "BADA NUMBER: 20-30 HAZAAR", YEL), ("10th", "HAMESHA 10TH / 12TH PASS", LGRN), ("whatsapp", "HAMESHA WHATSAPP PE VIRAL", LRD)]
    for i, (w, txt, col) in enumerate(items):
        at = KW(b, w) - 0.2
        if t > at: pop(base, card("pt" + txt, [txt], w=1000, fill=col, size=64, fg=WHITE if col == LRD else INK), 960, 400 + i * 190, t, at, [-2, 2, -1][i])
    return base


def b_p_why(b, t, d, base):
    pop(base, card("sapna", ["JITNA BADA SAPNA", "UTNA ZYADA SHARE"], w=1000, fill=YEL, size=96), 960, 420, t, 0.2, -2)
    if t > KW(b, "bina check"): pop(base, T("bc", "BINA CHECK KIYE!", col=LRD, fg=WHITE, size=64), 960, 780, t, KW(b, "bina check"), 3)
    return base


# CH5 ----------------------------------------------------------------------
def b_s_why(b, t, d, base):
    pop(base, card("kyun", ["FAKE NOTICE", "BANATA KYUN?"], w=760, fill=WHITE, size=80), 960, 260, t, 0.1, -2)
    tp = KW(b, "paisa")
    if t > tp - 0.2:
        pop(base, big("rs", "₹", LGRN, 300), 620, 680, t, tp - 0.2, -6)
        pop(base, T("pai", "PAISA", col=LGRN, size=70), 620, 900, t, tp, 2)
        pop(base, icon("lock", 240, YEL), 1300, 680, t, tp + 0.4, 6)
        pop(base, T("dat", "DATA", col=YEL, size=70), 1300, 900, t, tp + 0.6, -2)
    return base


def b_s_link(b, t, d, base):
    slide_in(base, pol("phone.jpg", 720), 480, 480, t, 0.0, -3, "l")
    pop(base, T("lnk", "FAKE LINK", col=LRD, fg=WHITE, size=56), 480, 830, t, KW(b, "link"), 2)
    fields = [("naam", "NAAM ______"), ("phone", "PHONE ______"), ("aadhaar", "AADHAAR ______"), ("fee", "APPLICATION FEE ₹___")]
    for i, (w, txt) in enumerate(fields):
        at = KW(b, w) - 0.2
        if t > at: pop(base, card("ff" + w, [txt], w=640, fill=WHITE if i < 3 else LRD, size=54, fg=INK if i < 3 else WHITE), 1400, 260 + i * 170, t, at, [-1, 1, -1, 2][i])
    return base


def b_s_wr(b, t, d, base):
    pop(base, T("wrv", "WESTERN RAILWAY VIGILANCE", col=WHITE, size=54), 960, 170, t, KW(b, "western") - 0.2, -2)
    t300, t21 = KW(b, "300"), KW(b, "21 crore")
    if t > t300 - 0.2:
        pop(base, icon("person", 200, WHITE), 520, 470, t, t300 - 0.2, 0)
        counter(base, t, t300 - 0.2, 0.8, 300, 520, 700, size=160, col=WHITE, suffix=" LOG")
    if t > t21 - 0.3:
        counter(base, t, t21 - 0.3, 1.0, 21, 1350, 470, size=260, col=LRD, prefix="₹", suffix=" CR")
        return shake_im(base, stamp_in(base, "thag", "THAG LIYE!", LRD, 1350, 760, t, t21 + 0.4, -5, 0.8))
    return base


def b_s_lakh(b, t, d, base):
    pop(base, card("lk910", ["₹9-10 LAKH", "HAR CANDIDATE SE"], w=900, fill=YEL, size=96), 960, 380, t, 0.2, -2)
    if t > KW(b, "fake documents"): return shake_im(base, stamp_in(base, "fdoc", "FAKE DOCUMENTS", LRD, 960, 760, t, KW(b, "fake documents"), -5, 0.8))
    return base


def b_s_pib(b, t, d, base):
    pop(base, card("pibq", ["PIB:", "Railway mein naukri SIRF", "RRB pariksha paas karke"], w=1100, fill=WHITE, size=64), 960, 360, t, KW(b, "pib") - 0.3, -1)
    for i, (w, txt) in enumerate([("shortcut", "NO SHORTCUT"), ("setting", "NO SETTING")]):
        at = KW(b, w) - 0.2
        if t > at: pop(base, T("ns" + txt, txt, col=LRD, fg=WHITE, size=66), 640 + i * 640, 780, t, at, [-3, 3][i])
    return base


# CH6 ----------------------------------------------------------------------
def b_r_how(b, t, d, base):
    pop(base, card("ank", ["ASLI NOTICE", "KAISE PEHCHANEIN?"], w=1000, fill=YEL, size=100), 960, 460, t, 0.1, -2)
    return base


def b_r_en(b, t, d, base):
    slide_in(base, pol("empnews.jpg", 420), 380, 500, t, 0.0, -4, "l")
    pop(base, T("sn", "1. SHORT NOTICE", col=YEL, size=50), 380, 900, t, KW(b, "short notice"), 2)
    td = KW(b, "detailed")
    arrow(base, 680, 500, 900, 500, clamp((t - td + 0.4) / 0.4), YEL)
    if t > td - 0.2:
        pop(base, C("docC", lambda: art_doc("DETAILED CEN", 5), border=8), 1200, 480, t, td - 0.2, 3)
        pop(base, T("on", "2. OFFICIAL WEBSITE", col=LGRN, size=50), 1200, 900, t, td + 0.3, -2)
    return base


def b_r_site(b, t, d, base):
    pop(base, browser_bar("rrb", "rrb.indianrailways.gov.in"), 960, 330, t, 0.2, -1)
    t21 = KW(b, "21")
    if t > t21 - 0.2:
        counter(base, t, t21 - 0.2, 0.8, 21, 700, 680, size=220, col=YEL)
        pop(base, T("rrbw", "RRB WEBSITES", col=WHITE, size=56), 1150, 640, t, t21, 2)
    if t > KW(b, "dot gov dot in pe"): pop(base, card("gov", ["SAB .gov.in PE"], w=600, fill=LGRN, size=70), 1150, 820, t, KW(b, "dot gov dot in pe"), -2)
    return base


def b_r_steps(b, t, d, base):
    steps = [("CBT", "computer"), ("PHYSICAL TEST", "physical"), ("DOCUMENTS", "document"), ("MEDICAL", "medical")]
    for i, (txt, w) in enumerate(steps):
        at = KW(b, w) - 0.3; x = 260 + i * 470
        if t > at:
            pop(base, card("st" + txt, [txt], w=380, fill=[YEL, LSAFF, WHITE, LGRN][i], size=54), x, 500, t, at, [-2, 2, -1, 2][i])
            if i: arrow(base, x - 470 + 200, 500, x - 200, 500, clamp((t - at) / 0.3), WHITE, 10)
    pop(base, T("sel", "SELECTION PROCESS", col=WHITE, size=60), 960, 230, t, 0.1, -2)
    return base


def b_r_last(b, t, d, base):
    pop(base, card("c925", ["CEN 09/2025 • 22,195 PAD"], w=1000, fill=YEL, size=70), 960, 200, t, KW(b, "09 slash"), -1)
    dd = ImageDraw.Draw(base); dd.line([(260, 560), (1660, 560)], fill=WHITE, width=6)
    nodes = [("DEC 2025", "SHORT NOTICE", "december"), ("JAN-MAR 2026", "FORM", "january"), ("AUG 2026", "EXAM", "august")]
    for i, (d1, d2, w) in enumerate(nodes):
        at = KW(b, w) - 0.3; x = 360 + i * 600
        if t > at:
            dd.ellipse([x - 22, 538, x + 22, 582], fill=LGRN)
            pop(base, big("ld" + d1, d1, LGRN, 70), x, 450, t, at, 0)
            pop(base, T("lt" + d2, d2, col=WHITE, size=52), x, 680, t, at + 0.2, [-2, 2, -2][i])
    return base


def b_r_end(b, t, d, base):
    slide_in(base, pol("railbhavan.jpg", 760), 500, 460, t, 0.0, -2, "l")
    pop(base, card("owok", ["OFFICIAL WEBSITE"], w=620, fill=LGRN, size=64), 1400, 380, t, KW(b, "official"), 2)
    if t > KW(b, "whatsapp"):
        pop(base, card("wano", ["WHATSAPP FORWARD"], w=620, fill=LRD, size=64, fg=WHITE), 1400, 640, t, KW(b, "whatsapp"), -2)
        dd = ImageDraw.Draw(base); k = clamp((t - KW(b, "whatsapp") - 0.3) / 0.3)
        dd.line([(1100, 580), (1100 + 600 * k, 700)], fill=WHITE, width=14)
    return base


# CH7 ----------------------------------------------------------------------
def b_v_q(b, t, d, base):
    pop(base, S("ajh", lambda: art_strip("AAJ KA HISAB", bg=YEL, size=130, seed=1)), 960, 480, t, 0.0, -2)
    return base


def b_v_verdict(b, t, d, base):
    notice(base, 500, 560, 560, t, 0.0, -3, "l", label=False)
    sh = stamp_in(base, "onahi", "ABHI TAK OFFICIAL NAHI", LRD, 560, 560, t, KW(b, "official nahi"), -10, 0.5)
    rs = [("cen number", "CEN NUMBER KI GADBAD"), ("link", "KOI OFFICIAL LINK NAHI"), ("pushti", "RAILWAY KI PUSHTI NAHI")]
    for i, (w, txt) in enumerate(rs):
        at = KW(b, w) - 0.3
        if t > at: pop(base, T("vr" + txt, "X  " + txt, col=WHITE, size=50), 1380, 380 + i * 160, t, at, [-2, 2, -1][i])
    return shake_im(base, sh)


def b_v_3q(b, t, d, base):
    stopwatch(base, 600, 540, 250, t, 0.2)
    pop(base, card("3sw", ["TEEN SAWAAL", "PUCHO"], w=700, fill=YEL, size=96), 1350, 520, t, KW(b, "teen") - 0.3, 2)
    return base


def b_v_list(b, t, d, base):
    qs = [("ek", "1. Official .gov.in website pe hai?"), ("do...", "2. CEN number kisi aur se takra raha?"), ("teen", "3. WhatsApp link pe fees maang raha?")]
    for i, (w, txt) in enumerate(qs):
        at = KW(b, w) - 0.2 if i else 0.2
        if t > at: pop(base, card("q" + str(i), [txt], w=1300, fill=WHITE, size=60), 960, 230 + i * 200, t, at, [-1, 1, -1][i])
    tr = KW(b, "ruko")
    if t > tr - 0.3: return shake_im(base, stamp_in(base, "ruko", "RUKO!", LRD, 960, 880, t, tr - 0.3, -6, 1.0))
    return base


def b_v_update(b, t, d, base):
    pop(base, card("upd", ["ASLI NOTICE AAYA?", "UPDATE VIDEO AAYEGA"], w=900, fill=WHITE, size=72), 600, 460, t, 0.2, -2)
    at = KW(b, "subscribe") - 0.3
    pulse_btn(base, "subU", "SUBSCRIBE", RD, 1400, 420, t, at)
    if t > KW(b, "bell") - 0.3:
        tb = KW(b, "bell") - 0.3; sw = math.sin((t - tb) * 14) * 18 * max(0, 1 - (t - tb) / 1.5)
        place(base, icon("bell", 170, YEL), 1400, 700, spring((t - tb) / 0.4), sw)
    return base


def b_v_end(b, t, d, base):
    pop(base, card("aaya", ["Aapke paas bhi", "ye notice aaya tha?"], w=900, fill=WHITE, size=72), 960, 230, t, 0.2, -2)
    ts = KW(b, "sach ya")
    if t > ts - 0.3:
        pop(base, C("bs", lambda: art_btn("SACH?", GRN), border=8), 640, 520, t, ts - 0.3, -3)
        pop(base, big("ya3", "YA", YEL, 110), 960, 520, t, ts, 0)
        pop(base, C("bj", lambda: art_btn("JHOOTH?", RD), border=8), 1280, 520, t, ts + 0.2, 3)
    pulse_btn(base, "cmL", "COMMENT KARO!", (255, 140, 40), 960, 800, t, KW(b, "comment") - 0.3)
    return base


def b_card(b, t, d, base):
    ci = b["ci"]; k = spring(t / 0.5)
    place(base, big(f"chn{ci}", f"CHAPTER {ci}", YEL, 110), 960, 380 - 200 * (1 - k), 1.0, -2)
    place(base, S(f"chs{ci}", lambda: art_strip(b["name"].upper(), bg=WHITE, size=96, seed=ci)), 960 + 1400 * (1 - spring((t - 0.25) / 0.5)), 600, 1.0, -2)
    return base


def b_endcard(b, t, d, base):
    pop(base, S("brand", lambda: art_strip("KHABAR KA HISAB", bg=YEL, size=120, seed=3)), 960, 330, t, 0.1, -2)
    pulse_btn(base, "subE", "SUBSCRIBE", RD, 960, 600, t, 0.5)
    pop(base, T("next", "AGLA HISAB JALDI...", col=WHITE, size=56), 960, 840, t, 0.9, 2)
    return base


FN = {k[2:]: v for k, v in globals().items() if k.startswith("b_")}


# ---------------------------------------------------------------- frame chrome
def chrome(base, T_, beat):
    dd = ImageDraw.Draw(base)
    # progress bar across top, one segment per chapter
    x0, x1, y = 40, W - 40, 26; n = len(chapters)
    starts = [c[0] for c in chapters] + [TOTAL]
    seg = (x1 - x0 - (n - 1) * 8) / n
    for i in range(n):
        sx = x0 + i * (seg + 8); dd.rounded_rectangle([sx, y, sx + seg, y + 10], 5, fill=DIM)
        p = clamp((T_ - starts[i]) / max(0.1, starts[i + 1] - starts[i]))
        if p > 0: dd.rounded_rectangle([sx, y, sx + max(10, seg * p), y + 10], 5, fill=YEL)
    ci = beat["ci"]
    if beat["key"] not in ("card", "endcard") and ci > 0:
        lab = f"{ci} • {chapters[ci][1].upper()}"; f = FB(34)
        dd.rounded_rectangle([40, 52, 40 + f.getlength(lab) + 36, 104], 26, fill=(36, 40, 54)); dd.text((58, 54), lab, font=f, fill=WHITE)


def caption(base, beat, T_):
    if not beat["text"]: return
    sp0, sp1 = beat["sp0"], beat["sp1"]
    if T_ < sp0 - 0.05 or T_ > sp1 + 0.3: return
    words = beat["text"].replace("...", "… ").split(); chunks = [words[i:i + 7] for i in range(0, len(words), 7)]
    lens = np.cumsum([sum(len(w) for w in c) for c in chunks]); tot = lens[-1]
    p = clamp((T_ - sp0) / max(0.1, sp1 - sp0)) * tot
    idx = int(np.searchsorted(lens, p, side="right")); idx = min(idx, len(chunks) - 1)
    txt = " ".join(chunks[idx]); f = FB(44); w = f.getlength(txt)
    dd = ImageDraw.Draw(base)
    dd.rounded_rectangle([W / 2 - w / 2 - 26, 1012, W / 2 + w / 2 + 26, 1068], 16, fill=(250, 250, 250))
    dd.text((W / 2 - w / 2, 1012), txt, font=f, fill=INK)


def beat_at(T_):
    for i, b in enumerate(timeline):
        if b["start"] <= T_ < b["end"]: return i
    return len(timeline) - 1


def render_beat(i, T_):
    b = timeline[i]; t = T_ - b["start"]; d = b["end"] - b["start"]
    base = BG.copy().convert("RGBA")
    base = FN[b["key"]](b, t, d, base) or base
    return base


def frame(T_):
    i = beat_at(T_); b = timeline[i]; t = T_ - b["start"]
    cur = render_beat(i, T_)
    if t < 0.22 and i > 0:
        prev = render_beat(i - 1, b["start"] - 0.001)
        u = eo(t / 0.22); out = Image.new("RGBA", (W, H))
        out.alpha_composite(prev, (int(-W * u), 0)); out.alpha_composite(cur, (int(W * (1 - u)), 0))
        cur = out
    chrome(cur, T_, b); caption(cur, b, T_)
    return cur.convert("RGB")


# ---------------------------------------------------------------- preview / audio / video
if os.environ.get("PREVIEW"):
    ts = [float(v) for v in os.environ["PREVIEW"].split(",")]
    ims = [frame(t).resize((640, 360)) for t in ts]
    cols = 4; rows = (len(ims) + cols - 1) // cols
    sheet = Image.new("RGB", (640 * cols, 360 * rows))
    for k, im in enumerate(ims): sheet.paste(im, ((k % cols) * 640, (k // cols) * 360))
    sheet.save(os.path.join(WD, "preview.png")); print("TOTAL", round(TOTAL, 2)); sys.exit()

if os.environ.get("TIMELINE"):
    for b in timeline: print(f'{b["start"]:7.2f} {b["key"]}')
    sys.exit()


def build_audio():
    n = int(SR * (TOTAL + 0.5)); voice = np.zeros(n); fxt = np.zeros(n)
    for st, x in voice_parts:
        s = int(st * SR); voice[s:s + len(x)] += x
    def add(clip, at, lvl):
        s = max(0, int(SR * at)); e = min(n, s + len(clip))
        if s < n: fxt[s:e] += clip[:e - s] * lvl
    def E(name):
        x, sr = sf.read(os.path.join(WD, "fx", name + ".wav"))
        if x.ndim > 1: x = x.mean(1)
        if sr != SR:
            import soxr; x = soxr.resample(x, sr, SR)
        return x
    FXC = {}
    def get(nm):
        if nm not in FXC: FXC[nm] = sfx.FX[nm]() if nm in sfx.FX and not os.path.exists(os.path.join(WD, "fx", nm + ".wav")) else E(nm)
        if sfx.SR != SR and nm in sfx.FX and not os.path.exists(os.path.join(WD, "fx", nm + ".wav")):
            import soxr; FXC[nm] = soxr.resample(FXC[nm], sfx.SR, SR)
        return FXC[nm]
    for b in timeline:
        add(get("whoosh"), b["start"] - 0.05, 0.35)
        if b["key"] == "card": add(get("boom"), b["start"] + 0.05, 0.35); add(get("sting"), b["start"] + 0.3, 0.3)
    plan = {
        "h_claim": [("coins", 0.3, 0.35), ("pop", "10th", 0.4), ("pop", "18,000", 0.4), ("pop", "1 january", 0.4)],
        "h_viral": [("pop", "whatsapp", 0.4), ("pop", "facebook", 0.4), ("pop", "youtube", 0.4), ("bubbles", 0.8, 0.25)],
        "h_gadbad": [("buzz", 0.6, 0.3), ("stamp", "gadbad", 0.8)], "h_plan": [("swoosh", 0.6, 0.3), ("ding", "sach", 0.4)],
        "h_30s": [("tick", 0.2, 0.3), ("pop", "30 second", 0.4)], "h_sub": [("ding", "subscribe", 0.5)],
        "c_intro": [("swoosh", 0.0, 0.3)], "c_posts": [("coins", "27,300", 0.3), ("pop", "group d", 0.4)],
        "c_roles": [("pop", "track", 0.3), ("pop", "pointsman", 0.3), ("pop", "assistant", 0.3), ("pop", "engineering", 0.3), ("pop", "electrical", 0.3)],
        "c_dates": [("pop", "1 january", 0.4), ("pop", "1 february", 0.4)], "c_salary": [("coins", "18,000", 0.4), ("pop", "allowances", 0.4)],
        "c_cen": [("pop", "cen", 0.4), ("stamp", "yaad", 0.7)], "c_dream": [("pop", "10th", 0.4), ("pop", "18,000", 0.4), ("pop", "27 hazaar", 0.4), ("ding", "kaun", 0.4)],
        "c_share": [("swoosh", 0.3, 0.3), ("pop", "news", 0.4)], "c_twist": [("boom", "twist", 0.5), ("stamp", "twist", 0.9)],
        "n_recall": [("pop", 0.1, 0.4)], "n_what": [("pop", "centralised", 0.3), ("pop", "employment", 0.3), ("pop", "notification", 0.3), ("swoosh", "train", 0.3)],
        "n_clash": [("pop", "official pdf", 0.4), ("pop", "isolated", 0.4), ("zap", "group d", 0.5), ("buzz", "isolated", 0.3)],
        "n_two": [("buzz", "do alag", 0.4), ("stamp", "aisa hota nahi", 0.8)], "n_ten": [("pop", 0.2, 0.4), ("pop", "10 slash", 0.4), ("buzz", "ek hi notice", 0.4)],
        "n_flag": [("stamp", 0.3, 0.6)], "m_q": [("pop", 0.0, 0.4)], "m_news": [("pop", 0.2, 0.4), ("buzz", "detailed", 0.3), ("buzz", "link", 0.3)],
        "m_prep": [("pop", 0.2, 0.4), ("stamp", "reportedly", 0.7)], "m_split": [("pop", 0.2, 0.4), ("pop", 0.6, 0.4), ("ding", "pib", 0.4)],
        "m_real": [("ding", 0.3, 0.3), ("coins", "30,000", 0.3)], "m_proof": [("ding", 0.2, 0.4), ("buzz", "viral notice", 0.4)],
        "m_like": [("pop", "like", 0.5), ("ding", "like", 0.4)], "p_intro": [("swoosh", 0.2, 0.3)], "p_29": [("stamp", 0.2, 0.5)], "p_rpf": [("stamp", 0.2, 0.5)],
        "p_ntpc": [("stamp", 0.2, 0.5)], "p_pattern": [("pop", "bada number", 0.4), ("pop", "10th", 0.4), ("pop", "whatsapp", 0.4)], "p_why": [("ding", 0.2, 0.4), ("buzz", "bina check", 0.4)],
        "s_why": [("coins", "paisa", 0.4), ("pop", "data", 0.4)], "s_link": [("pop", "naam", 0.3), ("pop", "phone", 0.3), ("pop", "aadhaar", 0.3), ("buzz", "fee", 0.4)],
        "s_wr": [("pop", "western", 0.3), ("tick", "300", 0.3), ("coins", "21 crore", 0.5), ("stamp", "21 crore", 0.7)], "s_lakh": [("coins", 0.2, 0.4), ("stamp", "fake documents", 0.7)],
        "s_pib": [("pop", "pib", 0.4), ("buzz", "shortcut", 0.3), ("buzz", "setting", 0.3)], "r_how": [("pop", 0.1, 0.4)],
        "r_en": [("pop", "short notice", 0.4), ("swoosh", "detailed", 0.4)], "r_site": [("digital", 0.2, 0.3), ("tick", "21", 0.3), ("ding", "dot gov dot in pe", 0.4)],
        "r_steps": [("pop", "computer", 0.4), ("pop", "physical", 0.4), ("pop", "document", 0.4), ("pop", "medical", 0.4)],
        "r_last": [("pop", "09 slash", 0.4), ("pop", "december", 0.4), ("pop", "january", 0.4), ("pop", "august", 0.4)], "r_end": [("ding", "official", 0.4), ("buzz", "whatsapp", 0.4)],
        "v_q": [("roll", 0.0, 0.3)], "v_verdict": [("stamp", "official nahi", 1.0), ("boom", "official nahi", 0.4), ("pop", "link", 0.3), ("pop", "pushti", 0.3)],
        "v_3q": [("tick", 0.2, 0.3), ("pop", "teen", 0.4)], "v_list": [("pop", 0.2, 0.4), ("pop", "do...", 0.4), ("pop", "teen", 0.4), ("stamp", "ruko", 0.8)],
        "v_update": [("ding", "subscribe", 0.5)], "v_end": [("pop", "sach ya", 0.4), ("pop", "sach ya", 0.4), ("ding", "comment", 0.5)], "endcard": [("sting", 0.1, 0.4)],
    }
    for b in timeline:
        for nm, at, lv in plan.get(b["key"], []):
            if isinstance(at, str):
                tt = (b["end"] - b["start"]) + float(at[1:]) if at.startswith("@") else KW(b, at)
            else: tt = at
            if nm == "cheer": continue
            add(get(nm), b["start"] + tt, lv)
    # music bed: soft minor pad + pulse, ducked under voice
    tt = np.arange(n) / SR; bed = np.zeros(n)
    chords = [(220.0, 261.63, 329.63), (174.61, 220.0, 261.63), (196.0, 246.94, 293.66), (164.81, 207.65, 246.94)]
    for k in range(int(TOTAL / 4) + 2):
        s, e = int(k * 4 * SR), min(n, int((k + 1) * 4 * SR))
        if s >= n: break
        seg = tt[s:e] - k * 4; env = np.minimum(1, seg / 0.8) * np.minimum(1, (4 - seg) / 0.8)
        for f0 in chords[k % 4]: bed[s:e] += 0.05 * env * (np.sin(2 * np.pi * f0 * tt[s:e]) + 0.3 * np.sin(2 * np.pi * f0 * 2.003 * tt[s:e]))
        for q in range(8):
            ps = s + int(q * 0.5 * SR)
            if ps >= e: break
            L = min(int(0.12 * SR), n - ps); dec = np.exp(-np.arange(L) / (0.03 * SR))
            bed[ps:ps + L] += 0.06 * dec * np.sin(2 * np.pi * 110 * np.arange(L) / SR)
    env = np.abs(voice); win = int(0.25 * SR)
    env = np.convolve(env, np.ones(win) / win, mode="same"); duck = 1 - 0.6 * np.clip(env / 0.05, 0, 1)
    bed *= duck * 0.55
    mix = voice + fxt * 0.45 + bed
    raw = os.path.join(WD, "mix_raw.wav"); sf.write(raw, np.clip(mix, -1, 1).astype(np.float32), SR)
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", raw, "-af", "loudnorm=I=-14:TP=-1.0:LRA=11", "-ar", str(SR), "-ac", "2", os.path.join(WD, "mix.wav")], check=True)
    with open(os.path.join(WD, "chapters.txt"), "w") as f:
        for st, nm in chapters:
            f.write(f"{int(st // 60)}:{int(st % 60):02d} {nm}\n")


if os.environ.get("AUDIO_ONLY"):
    build_audio(); print("audio ok", round(TOTAL, 2)); sys.exit()

part = os.environ.get("PART")
nfr = int(TOTAL * FPS)
if part:
    k, m = map(int, part.split("/")); a, z = nfr * k // m, nfr * (k + 1) // m
    seg = os.path.join(WD, f"seg{k}.mp4")
    p = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p", seg], stdin=subprocess.PIPE)
    for fi in range(a, z):
        p.stdin.write(frame(fi / FPS).tobytes())
        if (fi - a) % 500 == 0: print(f"part {k}: {fi - a}/{z - a}", flush=True)
    p.stdin.close(); p.wait(); print("seg done", k); sys.exit()
