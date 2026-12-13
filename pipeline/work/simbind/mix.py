import json, os, sys, subprocess, numpy as np, soundfile as sf
sys.path.insert(0, '/home/claude/shorts-assets/pipeline'); import sfx
FXD = '/home/claude/shorts-assets/pipeline/work/elections-long/fx'
T = json.load(open('remotion/src/timing.json')); L = T['lines']
v, SR = sf.read('voice.wav'); v = v if v.ndim == 1 else v.mean(1)
n = len(v) + SR; fx = np.zeros(n)
cache = {}
def get(nm):
    if nm not in cache:
        p = os.path.join(FXD, nm + '.wav')
        if os.path.exists(p):
            x, sr = sf.read(p); x = x if x.ndim == 1 else x.mean(1)
        else:
            x, sr = sfx.FX[nm](), sfx.SR
        if sr != SR:
            import soxr; x = soxr.resample(x, sr, SR)
        cache[nm] = x
    return cache[nm]
def add(nm, at, lv):
    x = get(nm); s = max(0, int(at * SR)); e = min(n, s + len(x)); fx[s:e] += x[:e - s] * lv
def kw(i, w):
    l = L[i]; low = l['say'].lower(); idx = low.find(w.lower()); lead = min(0.35, max(0, (l['end'] - l['start'] - l['speech']) / 2))
    return l['start'] + lead + (max(idx, 0) / len(low)) * l['speech']
CH = {5, 11, 17, 26, 34}
for i, l in enumerate(L):
    if i: add('swoosh', l['start'] - 0.05, 0.3)
    if i in CH: add('boom', l['start'] + 0.05, 0.35); add('sting', l['start'] + 0.25, 0.25)
plan = [(0, 'buzz', 'aur app', 0.3), (2, 'stamp', 'bada', 0.5), (3, 'pop', 'sim binding', 0.35), (3, 'pop', 'aaya kyun', 0.35), (3, 'pop', 'kya badla', 0.35), (3, 'pop', 'aapko kya', 0.35),
        (4, 'ding', 'subscribe', 0.45), (6, 'pop', 'account chalta', 0.35), (7, 'swoosh', 'alag', 0.3), (8, 'pop', 'taala', 0.3), (9, 'ding', 'khulega', 0.35), (9, 'buzz', 'chaabi nahi', 0.3),
        (12, 'zap', 'online', 0.35), (13, 'swoosh', 'videsh', 0.3), (14, 'pop', 'main bank', 0.35), (14, 'pop', 'parcel', 0.35), (14, 'siren', 'digital', 0.2), (16, 'buzz', 'sim band hote', 0.3),
        (19, 'buzz', 'kaam nahi', 0.35), (20, 'pop', 'chhe', 0.35), (21, 'stamp', 'badhakar', 0.45), (22, 'pop', 'dual', 0.3), (22, 'pop', 'videsh', 0.3), (22, 'pop', 'tablet', 0.3),
        (23, 'coins', '50', 0.3), (24, 'stamp', 'thukra', 0.55), (25, 'ding', 'like', 0.45), (27, 'swoosh', 'chitthi', 0.3), (28, 'stamp', 'hata', 0.5), (30, 'ding', 'chalaate', 0.35),
        (31, 'zap', 'apne-aap', 0.3), (32, 'buzz', 'alert', 0.25), (33, 'pop', 'pehle check', 0.3), (33, 'pop', 'guidance', 0.3), (33, 'pop', 'madad', 0.3), (33, 'buzz', 'restriction', 0.25),
        (35, 'ding', 'ghabraane', 0.35), (37, 'boom', 'teen', 0.3), (38, 'ding', 'recharge', 0.3), (39, 'swoosh', 'change', 0.3), (40, 'buzz', 'mat bhejo', 0.3),
        (42, 'ding', 'naram', 0.35), (43, 'pop', 'sahi', 0.35), (43, 'pop', 'pareshaani', 0.35), (43, 'ding', 'comment', 0.45), (44, 'sting', 'milte', 0.35)]
for i, nm, w, lv in plan: add(nm, kw(i, w), lv)
# soft music bed, ducked under voice
tt = np.arange(n) / SR; bed = np.zeros(n); TOT = n / SR
chords = [(220.0, 261.63, 329.63), (174.61, 220.0, 261.63), (196.0, 246.94, 293.66), (164.81, 207.65, 246.94)]
for k in range(int(TOT / 4) + 1):
    s, e = int(k * 4 * SR), min(n, int((k + 1) * 4 * SR))
    if s >= n: break
    seg = tt[s:e] - k * 4; env = np.minimum(1, seg / 0.8) * np.minimum(1, (4 - seg) / 0.8)
    for f0 in chords[k % 4]: bed[s:e] += 0.05 * env * (np.sin(2 * np.pi * f0 * tt[s:e]) + 0.3 * np.sin(2 * np.pi * f0 * 2.003 * tt[s:e]))
    for q in range(8):
        ps = s + int(q * 0.5 * SR)
        if ps >= e: break
        Lq = min(int(0.12 * SR), n - ps); dec = np.exp(-np.arange(Lq) / (0.03 * SR)); bed[ps:ps + Lq] += 0.06 * dec * np.sin(2 * np.pi * 110 * np.arange(Lq) / SR)
vv = np.zeros(n); vv[:len(v)] = v
env = np.convolve(np.abs(vv), np.ones(int(0.25 * SR)) / int(0.25 * SR), mode='same'); bed *= (1 - 0.6 * np.clip(env / 0.05, 0, 1)) * 0.5
mix = vv + fx * 0.5 + bed
mix = mix[:int((T['total'] + 0.3) * SR)]
sf.write('build/mix_raw.wav', np.clip(mix, -1, 1).astype(np.float32), SR)
subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', 'build/mix_raw.wav', '-af', 'loudnorm=I=-14:TP=-1.0:LRA=11,volume=1.3dB', '-ar', '48000', '-ac', '2', 'build/mix.wav'], check=True)
ch = [(0, 'Intro'), (L[5]['start'], 'SIM binding kya hai?'), (L[11]['start'], 'Sarkar ye rule kyun laayi?'), (L[17]['start'], 'Original rule kitna sakht tha?'), (L[26]['start'], '10 December ka U-turn'), (L[34]['start'], 'Aap pe kya asar, aur kya karein?'), (L[42]['start'], 'Outro')]
open('build/chapters.txt', 'w').write('\n'.join(f"{int(s // 60)}:{int(s % 60):02d} {t}" for s, t in ch) + '\n')
print(open('build/chapters.txt').read())
