import json, os, sys, subprocess, numpy as np, soundfile as sf
sys.path.insert(0, '/home/claude/shorts-assets/pipeline'); import sfx
FXD = '/home/claude/shorts-assets/pipeline/work/elections-long/fx'
L = json.load(open('remotion/src/timing.json'))['lines']
SEQ = [0, 2, 4, 28, 30, 25, 35, 36, 43]
v, SR = sf.read('voice.wav'); v = v if v.ndim == 1 else v.mean(1)
parts, starts, t = [], {}, 0.0
for i in SEQ:
    a, b = int(round(L[i]['start'] * SR)), int(round(L[i]['end'] * SR))
    seg = v[a:b].copy(); fl = int(0.012 * SR)
    seg[:fl] *= np.linspace(0, 1, fl); seg[-fl:] *= np.linspace(1, 0, fl)   # 12 ms de-click at cut points only
    parts.append(seg); starts[i] = t; t += (b - a) / SR
vo = np.concatenate(parts); n = len(vo) + SR // 2; fx = np.zeros(n)
cache = {}
def get(nm):
    if nm not in cache:
        p = os.path.join(FXD, nm + '.wav')
        if os.path.exists(p): x, sr = sf.read(p); x = x if x.ndim == 1 else x.mean(1)
        else: x, sr = sfx.FX[nm](), sfx.SR
        if sr != SR: import soxr; x = soxr.resample(x, sr, SR)
        cache[nm] = x
    return cache[nm]
def add(nm, at, lv):
    x = get(nm); s = max(0, int(at * SR)); e = min(n, s + len(x)); fx[s:e] += x[:e - s] * lv
def kw(i, w):
    l = L[i]; low = l['say'].lower(); idx = low.find(w.lower()); lead = min(0.35, max(0, (l['end'] - l['start'] - l['speech']) / 2))
    return starts[i] + lead + (max(idx, 0) / len(low)) * l['speech']
for k, i in enumerate(SEQ):
    if k: add('swoosh', starts[i] - 0.05, 0.3)
for i, nm, w, lv in [(0, 'buzz', 'aur app', 0.3), (2, 'stamp', 'bada', 0.5), (4, 'ding', 'subscribe', 0.45), (28, 'stamp', 'hata', 0.5), (30, 'ding', 'chalaate', 0.35),
                     (25, 'ding', 'like', 0.45), (35, 'ding', 'ghabraane', 0.35), (36, 'pop', 'sim binding', 0.35), (43, 'pop', 'sahi', 0.35), (43, 'pop', 'pareshaani', 0.35), (43, 'ding', 'comment', 0.45)]:
    add(nm, kw(i, w), lv)
tt = np.arange(n) / SR; bed = np.zeros(n)
chords = [(220.0, 261.63, 329.63), (174.61, 220.0, 261.63), (196.0, 246.94, 293.66), (164.81, 207.65, 246.94)]
for k in range(int(n / SR / 4) + 1):
    s, e = int(k * 4 * SR), min(n, int((k + 1) * 4 * SR))
    if s >= n: break
    seg = tt[s:e] - k * 4; env = np.minimum(1, seg / 0.8) * np.minimum(1, (4 - seg) / 0.8)
    for f0 in chords[k % 4]: bed[s:e] += 0.05 * env * (np.sin(2 * np.pi * f0 * tt[s:e]) + 0.3 * np.sin(2 * np.pi * f0 * 2.003 * tt[s:e]))
vv = np.zeros(n); vv[:len(vo)] = vo
env = np.convolve(np.abs(vv), np.ones(int(0.25 * SR)) / int(0.25 * SR), mode='same'); bed *= (1 - 0.6 * np.clip(env / 0.05, 0, 1)) * 0.5
mix = (vv + fx * 0.5 + bed)[:len(vo) + int(0.2 * SR)]
sf.write('build/short_mix_raw.wav', np.clip(mix, -1, 1).astype(np.float32), SR)
subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', 'build/short_mix_raw.wav', '-af', 'loudnorm=I=-14:TP=-1.0:LRA=11,volume=1.0dB', '-ar', '48000', '-ac', '2', 'build/short_mix.wav'], check=True)
print(len(vo) / SR)
