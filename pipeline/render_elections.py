"""16:9 long-form explainer in the dark paper-cutout style: How votes become seats (Lok Sabha, Rajya Sabha, Vidhan Sabha).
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
    txt = f"{prefix}{v:.{dec}f}{suffix}" if dec else f"{prefix}{int(round(v))}{suffix}"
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
def b_h_vote(b, t, d, base):
    hbar(base, 260, 420, 1100, 90, 0.3656, SAFF, "VOTE SHARE", "36.6%", clamp((t - 0.3) / 1.0))
    if t > KW(b, "seatein"): hbar(base, 260, 700, 1100, 90, 0.442, LGRN, "SEAT SHARE", "44.2%", clamp((t - KW(b, "seatein")) / 1.0))
    pop(base, T("bjp24", "BJP • LOK SABHA 2024", col=WHITE, size=46), 520, 230, t, 0.1, -2)
    if t > d - 1.4: return shake_im(base, stamp_in(base, "kaise", "KAISE?", LRD, 1620, 600, t, d - 1.4, -8, 1.0))
    return base


def b_h_one(b, t, d, base):
    slide_in(base, pol("tn_assembly.jpg", 860), 620, 520, t, 0.0, -3, "l")
    pop(base, T("tn1", "TAMIL NADU 2026", size=52), 620, 210, t, 0.3, 2)
    sh = stamp_in(base, "1vote", "1 VOTE!", LRD, 1450, 560, t, KW(b, "ek vote"), 8, 1.3)
    if t > KW(b, "jeeti"): pop(base, T("jeet", "SE JEET!", col=LGRN, size=60), 1450, 790, t, KW(b, "jeeti"), -4)
    return shake_im(base, sh)


def b_h_qs(b, t, d, base):
    qs = [("q1", "VOTE SE SEAT KAISE?", "badalta"), ("q2", "RAJYA SABHA MP KAUN CHUNTA?", "rajya"), ("q3", "HUNG ASSEMBLY = SARKAR?", "hung")]
    for i, (k, txt, w) in enumerate(qs):
        at = KW(b, w) - 0.4 if i else 0.2
        pop(base, card(k, [txt], w=1100, fill=[YEL, WHITE, LSAFF][i], size=66), 960 + [-180, 120, -60][i], 300 + i * 230, t, at, [-2, 2, -1][i])
    pop(base, big("qq", "?", LRD, 360), 1680, 540, t, 0.6, 10)
    return base


def b_h_three(b, t, d, base):
    for i, (img, lab, w) in enumerate([("ls_chamber.jpg", "LOK SABHA", "lok"), ("rs.jpg", "RAJYA SABHA", "rajya"), ("tn_assembly.jpg", "VIDHAN SABHA", "vidhan")]):
        at = max(0.1, KW(b, w) - 0.3); x = 370 + i * 590
        slide_in(base, pol(img, 520), x, 470, t, at, [-4, 2, -2][i], "b")
        pop(base, T("th" + lab, lab, col=[SAFF, LGRN, YEL][i], size=50), x, 760, t, at + 0.3, [2, -2, 3][i])
    if t > KW(b, "poora"): pop(base, S("hisab", lambda: art_strip("POORA HISAB, AASAAN BHASHA MEIN", bg=WHITE, size=64, seed=4)), 960, 930, t, KW(b, "poora"), -1)
    return base


def b_h_upsc(b, t, d, base):
    for i, (txt, col) in enumerate([("UPSC", YEL), ("SSC", LGRN), ("STATE PSC", LSAFF), ("KHABAR", WHITE)]):
        pop(base, T("ex" + txt, txt, col=col, size=72), 330 + i * 430, 360 + (i % 2) * 120, t, 0.2 + i * 0.35, [-4, 3, -2, 4][i])
    if t > KW(b, "end tak"): pop(base, S("endtak", lambda: art_strip("END TAK DEKHNA!", bg=LRD, fg=WHITE, size=110, seed=9)), 960, 760, t, KW(b, "end tak"), -2)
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


def b_l_sadan(b, t, d, base):
    slide_in(base, pol("ls_chamber.jpg", 900), 620, 500, t, 0.0, -2, "l")
    pop(base, T("lsjs", "JANTA KA SADAN", size=62), 620, 860, t, KW(b, "janta"), -3)
    if t > KW(b, "seedha"):
        slide_in(base, pol("finger.jpg", 420), 1460, 470, t, KW(b, "seedha") - 0.2, 6, "r")
        pop(base, T("dir", "SEEDHA VOTE", col=LGRN, size=56), 1460, 800, t, KW(b, "seedha") + 0.3, 4)
    return base


def b_l_543(b, t, d, base):
    place(base, S("mapbig", lambda: Image.open(os.path.join(PPL, "map_lt.png")).convert("RGBA")), 480, 560, 1.45 * spring(t / 0.6), 0, alpha=0.65)
    rng = random.Random(4); n = int(70 * clamp((t - 0.6) / 3.0)); dd = ImageDraw.Draw(base)
    for i in range(n):
        x, y = 480 + rng.uniform(-200, 200), 560 + rng.uniform(-260, 260)
        dd.ellipse([x - 7, y - 7, x + 7, y + 7], fill=YEL)
    counter(base, t, 0.3, 1.6, 543, 1340, 400, size=260, col=YEL)
    pop(base, T("const", "CONSTITUENCIES", col=WHITE, size=58), 1340, 600, t, KW(b, "constituency") - 0.2, -2)
    if t > KW(b, "ek mp"): pop(base, card("1mp", ["1 SEAT = 1 MP"], w=640, fill=LGRN, size=72), 1340, 800, t, KW(b, "ek mp"), 2)
    return base


def b_l_272(b, t, d, base):
    hemicycle(base, 543, 960, 760, 260, 560, [(543, GREY)], reveal=clamp(t / 1.2))
    dd = ImageDraw.Draw(base)
    if t > KW(b, "aadhe"):
        k = clamp((t - KW(b, "aadhe")) / 0.5); dd.line([(960, 760 - 600 * k), (960, 780)], fill=YEL, width=8)
    if t > KW(b, "271"): pop(base, T("2715", "543 ÷ 2 = 271.5", col=WHITE, size=56), 960, 140, t, KW(b, "271"), -2)
    if t > KW(b, "jaadui"):
        counter(base, t, KW(b, "jaadui"), 0.6, 272, 960, 640, size=250, col=YEL)
        return shake_im(base, stamp_in(base, "magic", "JAADUI NUMBER", LGRN, 960, 900, t, KW(b, "jaadui") + 0.5, -4, 0.85))
    return base


def b_l_2024(b, t, d, base):
    t_all, t_nda, t_ind = KW(b, "isliye"), KW(b, "nda"), KW(b, "doosri")
    cols = [(232 if t > t_ind else 0, BLUE), (18 if t > t_ind else 0, GREY)]
    left = sum(c for c, _ in cols)
    bjp = int(240 * clamp(t / 1.5)); allies = 53 if t > t_nda else 0
    seq = cols + [(543 - left - bjp - allies, DIM), (allies, LSAFF), (bjp, SAFF)]
    hemicycle(base, 543, 960, 800, 250, 560, seq)
    dd = ImageDraw.Draw(base); a = math.pi * (1 - 272 / 543)
    dd.line([(960 + 230 * math.cos(a), 800 - 230 * math.sin(a)), (960 + 600 * math.cos(a), 800 - 600 * math.sin(a))], fill=YEL, width=6)
    pop(base, T("m272", "272", col=YEL, size=48), 960 + 650 * math.cos(a), 800 - 650 * math.sin(a), t, 0.2, 0)
    pop(base, card("bjp240", ["BJP: 240"], w=380, fill=SAFF, size=64), 1640, 300, t, 0.3, 3)
    if t > KW(b, "32"): pop(base, T("m32", "272 SE 32 KAM", col=LRD, fg=WHITE, size=50), 1640, 470, t, KW(b, "32"), -3)
    if t > t_nda: pop(base, card("nda", ["NDA: 293", "SARKAR BANI"], w=440, fill=LGRN, size=60), 1640, 680, t, t_nda + 0.6, 2)
    if t > t_ind: pop(base, card("ind", ["INDIA: 232"], w=440, fill=BLUE, size=64, fg=WHITE), 280, 300, t, t_ind + 0.3, -3)
    return base


def b_l_flow(b, t, d, base):
    nodes = [("AAP", "person", 330, YEL), ("MP", "person", 960, LGRN), ("PM", "crown", 1590, GOLD)]
    ats = [0.2, KW(b, "mp chunte") - 0.2, KW(b, "pm chunte") - 0.4]
    for i, ((lab, ic, x, col), at) in enumerate(zip(nodes, ats)):
        pop(base, icon(ic, 240, col), x, 430, t, at, 0)
        pop(base, T("fl" + lab, lab, col=col, size=72), x, 650, t, at + 0.2, [-3, 2, -2][i])
        if i: arrow(base, nodes[i - 1][2] + 170, 430, x - 170, 430, clamp((t - at + 0.3) / 0.4))
    if KW(b, "nahi") < t < ats[1] + 0.1:
        dd = ImageDraw.Draw(base); dd.line([(500, 330), (1420, 530)], fill=LRD, width=16)
        place(base, T("notpm", "SEEDHA PM? NAHI!", col=LRD, fg=WHITE, size=56), 960, 850, 1.0, -3)
    return base


def b_f_q(b, t, d, base):
    counter(base, t, 0.2, 0.8, 36, 520, 480, size=300, col=SAFF, suffix="%")
    pop(base, T("vv", "VOTE", col=SAFF, size=60), 520, 700, t, 0.4, -3)
    arrow(base, 800, 480, 1080, 480, clamp((t - 1.2) / 0.4))
    if t > 1.4:
        counter(base, t, 1.4, 0.8, 44, 1380, 480, size=300, col=LGRN, suffix="%")
        pop(base, T("ss", "SEAT", col=LGRN, size=60), 1380, 700, t, 1.6, 3)
    if t > KW(b, "kaise"): return shake_im(base, stamp_in(base, "kaise2", "KAISE??", LRD, 960, 880, t, KW(b, "kaise"), -5, 0.9))
    return base


def runner(base, x, y, col, lab, s=1.0):
    dd = ImageDraw.Draw(base); r = 46 * s
    dd.ellipse([x - r, y - r, x + r, y + r], fill=col); dd.text((x - 18 * s, y - 40 * s), lab, font=FH(int(64 * s)), fill=INK)


def b_f_race(b, t, d, base):
    pop(base, S("fptp", lambda: art_strip("FIRST PAST THE POST", bg=YEL, size=100, seed=6)), 960, 190, t, KW(b, "first") - 0.2, -2)
    dd = ImageDraw.Draw(base)
    for i in range(4): dd.line([(160, 420 + i * 150), (1700, 420 + i * 150)], fill=(70, 76, 96), width=4)
    dd.rectangle([1640, 400, 1660, 880], fill=WHITE)
    for i in range(10): dd.rectangle([1640, 400 + i * 48, 1660, 424 + i * 48], fill=INK)
    p = clamp((t - KW(b, "race") + 0.5) / 3.2)
    for i, (col, lab, sp) in enumerate([(SAFF, "A", 1.0), (BLUE, "B", 0.9), (LGRN, "C", 0.75)]):
        x = 220 + 1460 * eo(p) * sp + 10 * math.sin(t * 20 + i)
        runner(base, x, 495 + i * 150, col, lab)
    if p > 0.98:
        place(base, icon("crown", 120, GOLD), 1680, 390, spring((t - KW(b, "race") - 2.7) / 0.4), 10)
        pop(base, T("winner", "SABSE AAGE = JEETA", col=LGRN, size=56), 960, 960, t, KW(b, "race") + 2.8, -2)
    if t > KW(b, "50 percent"): pop(base, card("no50", ["50% ZAROORI NAHI!"], w=760, fill=LRD, size=64, fg=WHITE), 1400, 960, t, KW(b, "50 percent"), 3)
    return base


def b_f_abc(b, t, d, base):
    vals = [(SAFF, "A", 40, "40"), (BLUE, "B", 35, "35"), (LGRN, "C", 25, "25")]
    for i, (col, lab, v, w) in enumerate(vals):
        at = KW(b, w) - 0.2 if i else KW(b, "a ko")
        if t > at:
            hbar(base, 300, 330 + i * 190, 900, 90, v / 50, col, None, f"{v}%", clamp((t - at) / 0.6))
            runner(base, 220, 375 + i * 190, col, lab, 0.9)
    tj = KW(b, "jeet")
    if t > tj:
        place(base, icon("crown", 110, GOLD), 220, 250, spring((t - tj) / 0.4), -8)
        pop(base, T("ajeet", "A JEETA!", col=LGRN, size=62), 1500, 380, t, tj, 3)
    t60 = KW(b, "60")
    if t > t60:
        pop(base, card("60", ["60% NE A KO", "VOTE NAHI DIYA!"], w=720, fill=LRD, size=64, fg=WHITE), 1450, 720, t, t60, -2)
    return base


def b_f_grid(b, t, d, base):
    dd = ImageDraw.Draw(base); rng = random.Random(11)
    n = 40; p = clamp((t - 0.4) / 4.5)
    for i in range(n):
        r, c = divmod(i, 10); x, y = 170 + c * 90, 300 + r * 110
        win = rng.random() < 0.62
        col = (SAFF if win else BLUE) if i < n * p else DIM
        dd.rounded_rectangle([x, y, x + 70, y + 80], 12, fill=col)
    pop(base, T("100s", "SAU-SAU SEATON PE...", col=WHITE, size=50), 600, 190, t, 0.1, -2)
    tv = KW(b, "seatein")
    if t > tv:
        hbar(base, 1150, 420, 600, 70, 0.38, SAFF, "VOTE %", "38%", clamp((t - tv) / 0.8))
        hbar(base, 1150, 640, 600, 70, 0.62, LGRN, "SEAT %", "62%", clamp((t - tv - 0.6) / 0.8))
        pop(base, T("illus", "UDAHARAN", col=GREY, fg=WHITE, size=38), 1450, 820, t, tv + 1, 0)
    return base


def b_f_tvk(b, t, d, base):
    slide_in(base, pol("vijay.jpg", 640), 470, 470, t, 0.0, -4, "l")
    pop(base, T("tvk", "TVK • VIJAY", col=YEL, size=56), 470, 760, t, KW(b, "vijay"), 3)
    tv, ts = KW(b, "34.9"), KW(b, "108")
    if t > tv: hbar(base, 950, 380, 760, 90, 0.349, SAFF, "VOTE SHARE", "34.9%", clamp((t - tv) / 0.8))
    if t > ts:
        hbar(base, 950, 640, 760, 90, 0.46, LGRN, "SEATS: 108 / 234", "~46%", clamp((t - ts) / 0.8))
    return base


def b_f_one(b, t, d, base):
    slide_in(base, pol("finger.jpg", 520), 480, 480, t, 0.0, -5, "l")
    pop(base, T("tiru", "TIRUPPATTUR SEAT", col=WHITE, size=56), 1300, 300, t, 0.2, -2)
    sh = stamp_in(base, "m1", "MARGIN: 1 VOTE", LRD, 1300, 520, t, KW(b, "ek vote"), -6, 1.0)
    if t > KW(b, "agli"): pop(base, card("kyahoga", ['"Mere ek vote', 'se kya hoga?"'], w=700, fill=WHITE, size=64), 1300, 800, t, KW(b, "agli"), 2)
    if t > KW(b, "dikhana"): pop(base, T("show", "YE VIDEO DIKHAO!", col=LGRN, size=56), 1300, 990, t, KW(b, "dikhana"), -3)
    return shake_im(base, sh)


def b_v_seats(b, t, d, base):
    slide_in(base, pol("tn_assembly.jpg", 900), 620, 470, t, 0.0, -2, "l")
    pop(base, T("vs", "VIDHAN SABHA • FPTP", col=YEL, size=54), 620, 780, t, 0.4, 2)
    tu, tt = KW(b, "uttar"), KW(b, "tamil nadu mein")
    if t > tu: pop(base, card("up", ["UTTAR PRADESH", "403 SEATS"], w=560, fill=LSAFF, size=62), 1480, 330, t, tu, 3)
    if t > tt: pop(base, card("tn", ["TAMIL NADU", "234 SEATS"], w=560, fill=LGRN, size=62), 1480, 640, t, tt, -2)
    return base


def b_v_hung(b, t, d, base):
    dd = ImageDraw.Draw(base); x0, x1, y = 200, 1720, 470
    dd.rounded_rectangle([x0, y, x1, y + 110], 55, fill=DIM)
    m = x0 + (x1 - x0) * 118 / 234; dd.line([(m, y - 60), (m, y + 170)], fill=YEL, width=8)
    pop(base, T("118", "MAJORITY: 118", col=YEL, size=50), m, y - 110, t, 0.2, 0)
    t108 = KW(b, "108")
    if t > t108:
        k = eo(clamp((t - t108) / 0.9)); dd.rounded_rectangle([x0, y, x0 + (x1 - x0) * 108 / 234 * k, y + 110], 55, fill=SAFF)
        dd.text((x0 + 40, y + 18), f"TVK {int(108 * k)}", font=FH(64), fill=INK)
    if t > KW(b, "10 kam"): pop(base, T("10k", "10 KAM!", col=LRD, fg=WHITE, size=56), m - 120, y + 230, t, KW(b, "10 kam"), -4)
    if t > KW(b, "hung"):
        return shake_im(base, stamp_in(base, "hung", "HUNG ASSEMBLY", LRD, 960, 880, t, KW(b, "hung"), -4, 1.0))
    return base


def b_v_gov(b, t, d, base):
    tg, ts, t120, tcm, tf = KW(b, "governor"), KW(b, "support dikhao"), KW(b, "120"), KW(b, "vijay cm"), KW(b, "floor test")
    if t < t120 - 0.2:
        pop(base, icon("gov", 260, WHITE), 420, 420, t, max(0.1, tg - 0.3), 0)
        pop(base, T("govt", "GOVERNOR", col=YEL, size=60), 420, 650, t, max(0.2, tg), -3)
        if t > ts:
            for i in range(5):
                at = ts + i * 0.25
                if t > at: place(base, C("ltr", lambda: art_doc("SUPPORT", 3), border=6), 1250 + i * 40, 470 - i * 25, 0.55 * spring((t - at) / 0.3), -10 + i * 5)
            pop(base, T("mla", "MLAs KA SUPPORT DIKHAO", col=WHITE, size=50), 1300, 880, t, ts, 2)
    else:
        dd = ImageDraw.Draw(base); x0, x1, y = 200, 1720, 300; k = eo(clamp((t - t120 + 0.2) / 0.8))
        dd.rounded_rectangle([x0, y, x1, y + 100], 50, fill=DIM)
        dd.rounded_rectangle([x0, y, x0 + (x1 - x0) * 108 / 234, y + 100], 50, fill=SAFF)
        dd.rectangle([x0 + (x1 - x0) * 108 / 234 - 40, y, x0 + (x1 - x0) * (108 + 12 * k) / 234, y + 100], fill=LSAFF)
        m = x0 + (x1 - x0) * 118 / 234; dd.line([(m, y - 50), (m, y + 150)], fill=YEL, width=8)
        dd.text((x0 + 40, y + 12), f"TVK 108 + SAATHI = {108 + int(12 * k)}", font=FH(58), fill=INK)
        if t > tcm:
            slide_in(base, pol("vijay.jpg", 560), 560, 680, t, tcm - 0.2, -3, "l")
            pop(base, T("cm", "VIJAY = CM", col=LGRN, size=60), 560, 920, t, tcm, 3)
        if t > tf: return shake_im(base, stamp_in(base, "floor", "FLOOR TEST BAAKI!", LRD, 1350, 700, t, tf, -5, 0.8))
    return base


def b_v_floor(b, t, d, base):
    slide_in(base, pol("tn_assembly.jpg", 860), 620, 460, t, 0.0, 2, "b")
    pop(base, S("ftx", lambda: art_strip("FLOOR TEST", bg=YEL, size=96, seed=3)), 620, 160, t, 0.1, -3)
    tk = KW(b, "khule")
    if t > tk:
        counter(base, t, tk, 1.0, 120, 1380, 380, size=200, col=LGRN)
        pop(base, T("haan2", "HAAN", col=LGRN, size=54), 1380, 540, t, tk + 0.2, -3)
        pop(base, card("maj", ["MAJORITY SAABIT ✓".replace("✓", "")], w=640, fill=WHITE, size=60), 1380, 700, t, tk + 0.8, 2)
    if t > KW(b, "imtehaan"): pop(base, T("imt", "LOKTANTRA KA IMTEHAAN", col=YEL, size=50), 960, 960, t, KW(b, "imtehaan"), -2)
    return base


def b_v_like(b, t, d, base):
    pop(base, card("samjh", ["Ab tak samajh", "aa raha hai?"], w=760, fill=WHITE, size=80), 600, 470, t, 0.1, -3)
    at = KW(b, "like") - 0.3
    if t > at:
        place(base, icon("thumb", 240, (70, 140, 255)), 1400, 330, spring((t - at) / 0.4) * (1 + 0.08 * math.sin((t - at) * 10)), -8 + 6 * math.sin((t - at) * 6))
    pulse_btn(base, "likeL", "LIKE KARO!", (40, 120, 255), 1400, 620, t, at + 0.2)
    if t > KW(b, "exam"): pop(base, T("examp", "EXAM WALON TAK PAHUNCHAO", col=YEL, size=48), 960, 900, t, KW(b, "exam"), 2)
    return base


def b_r_intro(b, t, d, base):
    slide_in(base, pol("rs_members.jpg", 860), 560, 500, t, 0.0, -2, "l")
    pop(base, S("rsx", lambda: art_strip("RAJYA SABHA", bg=WHITE, size=96, seed=5)), 1450, 330, t, 0.2, -2)
    sh = stamp_in(base, "novote", "AAP VOTE NAHI DETE!", LRD, 1460, 680, t, KW(b, "yahan"), 6, 0.55)
    return shake_im(base, sh)


def b_r_245(b, t, d, base):
    t233, t12 = KW(b, "233"), KW(b, "12 ko")
    seq = [(233 if t > t233 else 0, LGRN), (12 if t > t12 else 0, GOLD)]
    hemicycle(base, 245, 760, 820, 220, 520, seq, reveal=clamp(t / 1.0))
    counter(base, t, 0.2, 1.0, 245, 760, 720, size=150, col=WHITE)
    if t > t233: pop(base, card("233", ["233: MLAs CHUNTE HAIN"], w=640, fill=LGRN, size=54), 1560, 340, t, t233, 2)
    if t > t12: pop(base, card("12", ["12: PRESIDENT", "NOMINATE KARTE"], w=640, fill=GOLD, size=54), 1560, 590, t, t12, -2)
    tk = KW(b, "kala")
    for i, w in enumerate(["KALA", "KHEL", "VIGYAAN"]):
        if t > tk + i * 0.35: pop(base, T("kk" + w, w, col=WHITE, size=46), 1380 + i * 200, 850 + (i % 2) * 70, t, tk + i * 0.35, [-4, 3, -2][i])
    return base


def b_r_perm(b, t, d, base):
    pop(base, card("perm", ["KABHI BHANG", "NAHI HOTA"], w=640, fill=YEL, size=72), 450, 300, t, 0.1, -3)
    pop(base, icon("lock", 170, WHITE), 860, 300, t, 0.4, 6)
    t6, t2 = KW(b, "6 saal"), KW(b, "2 saal")
    dd = ImageDraw.Draw(base)
    if t > t6:
        k = eo(clamp((t - t6) / 1.0)); x0, x1 = 200, 1720
        dd.line([(x0, 640), (x0 + (x1 - x0) * k, 640)], fill=WHITE, width=6)
        for yr in range(0, 7, 2):
            x = x0 + (x1 - x0) * yr / 6
            if x <= x0 + (x1 - x0) * k + 1:
                dd.ellipse([x - 16, 624, x + 16, 656], fill=YEL); dd.text((x - 70, 670), f"SAAL {yr}", font=FH(46), fill=WHITE)
        pop(base, T("6yr", "HAR MP: 6 SAAL", col=WHITE, size=54), 1500, 300, t, t6, 2)
    if t > t2:
        cyc = int((t - t2) / 0.9) % 3
        for g_ in range(3):
            for j in range(12):
                x, y = 380 + g_ * 470 + (j % 6) * 52, 800 + (j // 6) * 60
                col = LRD if g_ == cyc else LGRN
                dd.ellipse([x - 20, y - 20, x + 20, y + 20], fill=col)
        pop(base, T("13", "HAR 2 SAAL: 1/3 RETIRE", col=LRD, fg=WHITE, size=50), 960, 990, t, t2, -2)
    return base


def b_r_formula(b, t, d, base):
    pop(base, T("mla100", "1 MLA = 100", col=YEL, size=70), 960, 230, t, KW(b, "value") - 0.3, -2)
    parts = [("(MLA × 100)", "guna"), (" ÷ ", "bhaag"), ("(SEATS + 1)", "plus ek"), (" + 1", "phir plus")]
    x = 260; f = FH(96); dd = ImageDraw.Draw(base)
    for txt, w in parts:
        at = KW(b, w) - 0.3
        if t > at:
            k = spring((t - at) / 0.35)
            col = [YEL, WHITE, LGRN, LRD][parts.index((txt, w))]
            dd.text((x, 520 - 40 * (1 - k)), txt, font=f, fill=col)
        x += f.getlength(txt)
    if t > KW(b, "phir plus") + 0.6: pop(base, T("quota", "= JEET KA QUOTA", col=WHITE, size=60), 960, 800, t, KW(b, "phir plus") + 0.6, 2)
    return base


def b_r_example(b, t, d, base):
    steps = [("234 MLA × 100 = 23,400", "234", WHITE), ("6 SEATS + 1 = 7", "6 seaton", WHITE), ("23,400 ÷ 7 ≈ 3,342", "23,400", YEL),
             ("3,342 + 1 = 3,343", "plus ek", LGRN)]
    pop(base, T("ex1", "UDAHARAN: TAMIL NADU", col=YEL, size=54), 960, 160, t, 0.1, -2)
    dd = ImageDraw.Draw(base)
    for i, (txt, w, col) in enumerate(steps):
        at = KW(b, w) - 0.2
        if t > at:
            k = spring((t - at) / 0.35); dd.text((330 + 60 * (1 - k), 280 + i * 130), txt.replace("≈", "~"), font=FH(84), fill=col)
    t34 = KW(b, "34 mla")
    if t > t34: return shake_im(base, stamp_in(base, "34", "1 SEAT = ~34 MLA", LGRN, 1480, 860, t, t34, -5, 0.75))
    return base


def b_r_108(b, t, d, base):
    t3 = KW(b, "3 seat"); dd = ImageDraw.Draw(base)
    for i in range(108):
        grp = i // 34
        r, c = divmod(i, 12)
        x, y = 200 + c * 62, 260 + r * 62
        if t > t3 and grp < 3:
            gx, gy = 1150 + grp * 230, 360 + (i % 34) // 6 * 50
            k = eo(clamp((t - t3 - grp * 0.3) / 0.6)); x = x + (gx + (i % 34) % 6 * 34 - x) * k; y = y + (gy - y) * k
        col = [SAFF, LSAFF, YEL, GREY][grp] if t > t3 else SAFF
        if i < 108 * clamp(t / 1.2): dd.ellipse([x - 22, y - 22, x + 22, y + 22], fill=col)
    pop(base, T("108m", "108 MLAs", col=SAFF, size=56), 560, 170, t, 0.1, -2)
    if t > t3 + 1:
        for g_ in range(3): pop(base, T(f"s{g_}", f"SEAT {g_ + 1}", col=LGRN, size=46), 1240 + g_ * 230, 760, t, t3 + 1 + g_ * 0.25, [-3, 2, -2][g_])
    if t > KW(b, "isliye"): pop(base, S("taaqat", lambda: art_strip("VIDHAN SABHA = RAJYA SABHA KI TAAQAT", bg=YEL, size=58, seed=8)), 960, 950, t, KW(b, "isliye"), -1)
    return base


def b_r_open(b, t, d, base):
    slide_in(base, C("ballot", lambda: art_ballot(), border=8), 560, 520, t, 0.0, -4, "l")
    pop(base, S("open", lambda: art_strip("OPEN BALLOT", bg=YEL, size=90, seed=2)), 1350, 240, t, KW(b, "open") - 0.2, 3)
    ta = KW(b, "agent")
    if t > ta:
        pop(base, icon("eye", 220, WHITE), 1350, 500, t, ta, 0)
        pop(base, T("agent", "PARTY AGENT DEKHTA HAI", col=WHITE, size=50), 1350, 680, t, ta + 0.3, -2)
    if t > KW(b, "cross"): pop(base, T("cross", "CROSS VOTING CHHUPEGI NAHI", col=LRD, fg=WHITE, size=48), 1350, 860, t, KW(b, "cross"), 2)
    return base


def b_e_eci(b, t, d, base):
    slide_in(base, pol("eci.jpg", 900), 960, 500, t, 0.0, -2, "b")
    pop(base, S("ecik", lambda: art_strip("ELECTION COMMISSION OF INDIA", bg=YEL, size=72, seed=4)), 960, 930, t, KW(b, "election"), -1)
    return base


def b_e_mcc(b, t, d, base):
    pop(base, icon("cal", 260, WHITE), 380, 420, t, 0.2, -5)
    pop(base, T("elaan", "TAREEKH KA ELAAN", col=YEL, size=52), 380, 650, t, 0.5, 3)
    sh = stamp_in(base, "mcc", "MODEL CODE OF CONDUCT", LGRN, 1250, 300, t, KW(b, "model"), -4, 0.62)
    if t > KW(b, "yojanayein"): pop(base, card("noyoj", ["X  Nayi yojanayein nahi"], w=820, fill=WHITE, size=56), 1250, 560, t, KW(b, "yojanayein") - 0.3, -1)
    if t > KW(b, "niyam"): pop(base, card("niyam", ["!  Parties ke liye niyam"], w=820, fill=LSAFF, size=56), 1250, 740, t, KW(b, "niyam"), 1)
    return shake_im(base, sh)


def b_e_evm(b, t, d, base):
    tb, tv = KW(b, "evm pe"), KW(b, "vvpat")
    if t < tb - 0.1:
        slide_in(base, pol("voters.jpg", 900), 960, 470, t, 0.0, -2, "b")
        pop(base, T("vday", "VOTING KA DIN", col=YEL, size=60), 960, 880, t, 0.3, 2)
        return base
    evm = C("evm", lambda: art_evm(), border=8)
    place(base, evm, 760, 560, 1.15 * spring((t - tb + 0.1) / 0.45), -2)
    dd = ImageDraw.Draw(base)
    if t > tb + 0.6:
        pr = (t - tb - 0.6) % 1.2 < 0.4; x, y = 760 - evm.width * 1.15 / 2 + (48 + 260) * 1.15, 560 - evm.height * 1.15 / 2 + (48 + 147) * 1.15
        dd.ellipse([x - 40, y - 40, x + 40, y + 40], outline=YEL, width=8 if pr else 3)
    if t > tv:
        k = spring((t - tv) / 0.4)
        place(base, S("slip", art_slip), 760 + 190 * 1.15 * 0.55 + 120, 560 - 40, k * 0.9, 0)
        left = max(0, 7 - (t - tv) / max(0.5, (d - (tv)) / 7.5))
        dd.ellipse([1430, 280, 1690, 540], outline=YEL, width=14)
        txt = f"{int(math.ceil(left))}"; f = FH(150); dd.text((1560 - f.getlength(txt) / 2, 300), txt, font=f, fill=YEL)
        pop(base, T("7s", "7 SECOND PARCHI", col=WHITE, size=52), 1560, 640, t, tv + 0.3, -2)
    if t > KW(b, "sahi"): pop(base, T("sahi", "VOTE SAHI GAYA? CHECK!", col=LGRN, size=50), 1560, 820, t, KW(b, "sahi"), 2)
    return base


def b_e_strong(b, t, d, base):
    slide_in(base, pol("evm_room.jpg", 1000), 640, 470, t, 0.0, -2, "l")
    sh = stamp_in(base, "seal", "SEALED", LRD, 640, 470, t, KW(b, "seal"), -10, 0.9)
    if t > KW(b, "cctv"): pop(base, icon("cam", 200, WHITE), 1500, 250, t, KW(b, "cctv"), 8)
    tc = KW(b, "counting")
    if t > tc:
        rnd = min(15, 1 + int((t - tc) / 0.45))
        pop(base, T("cday", "COUNTING DAY", col=YEL, size=54), 1500, 470, t, tc, -2)
        place(base, art_big(f"ROUND {rnd}", col=WHITE, size=110), 1500, 640, 1.0, jit(t, 3, 1))
        pop(base, T("agnt", "AGENTS KE SAAMNE", col=LGRN, size=48), 1500, 820, t, KW(b, "agent"), 2)
    return shake_im(base, sh)


def b_e_form20(b, t, d, base):
    tm, tf = KW(b, "milaan"), KW(b, "form 20")
    place(base, S("slipL", art_slip), 420, 420, spring(t / 0.4), -6)
    place(base, art_big("=", col=YEL, size=160), 700, 420, spring((t - 0.4) / 0.4), 0)
    place(base, C("evmS", lambda: art_evm(), border=8), 1000, 420, 0.6 * spring((t - 0.6) / 0.4), 2)
    if t > tm: pop(base, T("match", "VVPAT MILAAN ✓".replace(" ✓", ""), col=LGRN, size=54), 700, 720, t, tm, -2)
    if t > tf:
        slide_in(base, C("f20", lambda: art_doc("FORM 20", 5, tick=True), border=8), 1500, 470, t, tf - 0.2, 4, "r")
        pop(base, T("pub", "PUBLIC: KOI BHI DEKHE", col=YEL, size=50), 1500, 860, t, KW(b, "koi bhi"), -3)
    return base


def b_d_q(b, t, d, base):
    place(base, S("mapbig", lambda: Image.open(os.path.join(PPL, "map_lt.png")).convert("RGBA")), 560, 560, 1.4 * spring(t / 0.6), 0, alpha=0.7)
    pop(base, card("kitni", ["Kis state ko", "kitni seat?"], w=640, fill=WHITE, size=72), 1380, 380, t, 0.3, 3)
    if t > KW(b, "delimitation"): return shake_im(base, stamp_in(base, "delim", "DELIMITATION", YEL, 1380, 700, t, KW(b, "delimitation"), -5, 0.8))
    return base


def b_d_freeze(b, t, d, base):
    dd = ImageDraw.Draw(base); x0, x1, y = 260, 1660, 560
    k = eo(clamp(t / 1.2)); dd.line([(x0, y), (x0 + (x1 - x0) * k, y)], fill=WHITE, width=8)
    for i, (yr, lab, w, col) in enumerate([("1971", "CENSUS", "1971", WHITE), ("1976", "FREEZE", "1976", LRD), ("2026", "AAJ BHI 543", "543", YEL)]):
        at = KW(b, w) - 0.2; x = x0 + (x1 - x0) * i / 2
        if t > at:
            dd.ellipse([x - 26, y - 26, x + 26, y + 26], fill=col)
            pop(base, big("yr" + yr, yr, col, 120), x, y - 170, t, at, 0)
            pop(base, T("tl" + yr, lab, col=col, fg=INK if col != LRD else WHITE, size=52), x, y + 150, t, at + 0.2, [-3, 2, -2][i])
    if t > KW(b, "freeze"): pop(base, icon("lock", 140, LRD), x0 + (x1 - x0) / 2, y + 310, t, KW(b, "freeze"), 8)
    return base


def b_d_bill(b, t, d, base):
    tb, t50, t800, t33 = KW(b, "naya"), KW(b, "50 percent"), KW(b, "800"), KW(b, "33")
    n = 543 if t < t800 else 816
    hemicycle(base, n, 760, 800, 220, 520, [(n, SAFF)], reveal=clamp(t / 1.0) if n == 543 else clamp((t - t800 + 1.0) / 1.0))
    pop(base, S("paas", lambda: art_strip("BILL PAAS!", bg=LGRN, size=80, seed=5)), 760, 160, t, tb, -2)
    if t > t50: pop(base, T("p50b", "HAR STATE: +50%", col=YEL, size=56), 1560, 260, t, t50, 3)
    if t > t800: counter(base, t, t800, 0.8, 816, 760, 720, size=150, col=LGRN, suffix="+")
    else: place(base, art_big("543", col=WHITE, size=150), 760, 720, spring(t / 0.4), 0)
    if t > t33:
        slide_in(base, pol("women.jpg", 520), 1530, 600, t, t33 - 0.3, 4, "r")
        pop(base, T("w33", "33% MAHILA RESERVATION", col=YEL, size=46), 1530, 880, t, t33, -2)
    return base


def b_d_sides(b, t, d, base):
    slide_in(base, pol("shah_c.jpg", 640), 480, 450, t, 0.0, -3, "l")
    pop(base, T("sar", "SARKAR: MAHILA SHAKTI", col=LGRN, size=50), 480, 760, t, 0.4, 2)
    tv = KW(b, "vipaksh")
    if t > tv:
        slide_in(base, pol("rahul_c.jpg", 640), 1440, 450, t, tv - 0.2, 3, "r")
        pop(base, T("vip", "VIPAKSH: CHUNAVI NAKSHA?", col=LRD, fg=WHITE, size=50), 1440, 760, t, tv + 0.2, -2)
    pop(base, big("vs2", "VS", YEL, 150), 960, 450, t, tv, 0)
    return base


def b_d_sum(b, t, d, base):
    rows = [("LOK SABHA", ["VOTE", "MP", "PM"], "lok", SAFF), ("VIDHAN SABHA", ["VOTE", "MLA", "CM"], "vidhan", LGRN), ("RAJYA SABHA", ["MLA", "MP"], "rajya", GOLD)]
    pop(base, S("aajk", lambda: art_strip("AAJ KA HISAB", bg=YEL, size=80, seed=1)), 960, 130, t, 0.1, -2)
    dd = ImageDraw.Draw(base)
    for i, (h, chain, w, col) in enumerate(rows):
        at = KW(b, w) - 0.3; y = 330 + i * 230
        if t < at: continue
        pop(base, T("sm" + h, h, col=col, size=50), 330, y, t, at, -2)
        for j, nd in enumerate(chain):
            x = 760 + j * 380; aj = at + 0.3 + j * 0.35
            if t > aj:
                pop(base, card(f"sn{i}{j}", [nd], w=260, fill=WHITE, size=60), x, y, t, aj, 0)
                if j: arrow(base, x - 260, y, x - 150, y, clamp((t - aj) / 0.3), col, 10)
    return base


def b_d_end(b, t, d, base):
    tf, tp, tc = KW(b, "first past"), KW(b, "proportional"), KW(b, "comment")
    if t > tf: pop(base, C("bf", lambda: art_btn("FPTP?", SAFF), border=8), 560, 330, t, tf, -3)
    if t > tp - 0.6: pop(base, big("ya2", "YA", YEL, 120), 960, 330, t, tp - 0.6, 0)
    if t > tp: pop(base, C("bp", lambda: art_btn("PROPORTIONAL?", BLUE), border=8), 1400, 330, t, tp, 3)
    if t > KW(b, "jitne"): pop(base, T("jit", "JITNE VOTE, UTNI SEAT", col=WHITE, size=50), 1400, 520, t, KW(b, "jitne"), -2)
    pulse_btn(base, "cmL", "COMMENT KARO!", (255, 140, 40), 960, 760, t, tc - 0.3)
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
        "h_vote": [("roll", 0.3, 0.25), ("stamp", "@-1.4", 0.6)], "h_one": [("stamp", "ek vote", 0.7), ("boom", "ek vote", 0.4)],
        "h_qs": [("pop", 0.2, 0.5), ("pop", "rajya", 0.5), ("pop", "hung", 0.5)], "h_three": [("pop", "lok", 0.4), ("pop", "rajya", 0.4), ("pop", "vidhan", 0.4)],
        "h_upsc": [("pop", 0.2, 0.4), ("pop", 0.55, 0.4), ("pop", 0.9, 0.4), ("pop", 1.25, 0.4), ("stamp", "end tak", 0.5)],
        "h_sub": [("ding", "subscribe", 0.5)], "l_sadan": [("pop", "janta", 0.4)], "l_543": [("tick", 0.3, 0.3), ("ding", "ek mp", 0.4)],
        "l_272": [("ding", "271", 0.3), ("stamp", "jaadui", 0.7)], "l_2024": [("coins", 0.2, 0.3), ("buzz", "32", 0.4), ("ding", "nda", 0.4), ("pop", "doosri", 0.4)],
        "l_flow": [("pop", 0.2, 0.4), ("buzz", "nahi", 0.4), ("pop", "mp chunte", 0.4), ("ding", "pm chunte", 0.5)],
        "f_q": [("pop", 0.2, 0.4), ("pop", 1.4, 0.4), ("stamp", "kaise", 0.6)], "f_race": [("rev", "race", 0.2), ("cheer", "race", 0.0), ("ding", "50 percent", 0.4)],
        "f_abc": [("pop", "a ko", 0.4), ("pop", "35", 0.4), ("pop", "25", 0.4), ("ding", "jeet", 0.5), ("buzz", "60", 0.4)],
        "f_grid": [("tick", 0.4, 0.3), ("ding", "seatein", 0.4)], "f_tvk": [("pop", "34.9", 0.4), ("ding", "108", 0.5)],
        "f_one": [("stamp", "ek vote", 0.8), ("boom", "ek vote", 0.4), ("pop", "agli", 0.4)],
        "v_seats": [("pop", "uttar", 0.4), ("pop", "tamil nadu mein", 0.4)], "v_hung": [("buzz", "10 kam", 0.4), ("stamp", "hung", 0.8)],
        "v_gov": [("gavel", "governor", 0.4), ("pop", "support dikhao", 0.4), ("ding", "120", 0.5), ("stamp", "floor test", 0.7)],
        "v_floor": [("gavel", 0.1, 0.5), ("ding", "khule", 0.4)], "v_like": [("pop", "like", 0.5), ("ding", "like", 0.4)],
        "r_intro": [("stamp", "yahan", 0.7)], "r_245": [("pop", "233", 0.4), ("pop", "12 ko", 0.4), ("pop", "kala", 0.3)],
        "r_perm": [("pop", 0.1, 0.4), ("tick", "2 saal", 0.3)], "r_formula": [("pop", "value", 0.4), ("pop", "guna", 0.3), ("pop", "bhaag", 0.3), ("pop", "plus ek", 0.3), ("ding", "phir plus", 0.4)],
        "r_example": [("pop", "234", 0.3), ("pop", "6 seaton", 0.3), ("pop", "23,400", 0.3), ("pop", "plus ek", 0.3), ("stamp", "34 mla", 0.7)],
        "r_108": [("bubbles", 0.2, 0.3), ("swoosh", "3 seat", 0.4), ("ding", "isliye", 0.4)], "r_open": [("pop", "open", 0.4), ("buzz", "cross", 0.3)],
        "e_eci": [("pop", "election", 0.4)], "e_mcc": [("stamp", "model", 0.7), ("pop", "yojanayein", 0.3), ("pop", "niyam", 0.3)],
        "e_evm": [("pop", "evm pe", 0.4), ("digital", "vvpat", 0.4), ("ding", "sahi", 0.4)], "e_strong": [("stamp", "seal", 0.7), ("digital", "counting", 0.3)],
        "e_form20": [("ding", "milaan", 0.4), ("swoosh", "form 20", 0.4)], "d_q": [("stamp", "delimitation", 0.7)],
        "d_freeze": [("pop", "1971", 0.4), ("stamp", "1976", 0.5), ("pop", "543", 0.4)], "d_bill": [("ding", "naya", 0.4), ("pop", "50 percent", 0.4), ("coins", "800", 0.3), ("pop", "33", 0.4)],
        "d_sides": [("pop", 0.4, 0.4), ("boom", "vipaksh", 0.3)], "d_sum": [("pop", "lok", 0.4), ("pop", "vidhan", 0.4), ("pop", "rajya", 0.4)],
        "d_end": [("pop", "first past", 0.4), ("pop", "proportional", 0.4), ("ding", "comment", 0.5)], "endcard": [("sting", 0.1, 0.4)],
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
