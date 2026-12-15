import sys, numpy as np, cv2
from PIL import Image
F = float(sys.argv[1]) if len(sys.argv) > 1 else 0.85
CX, CY = 530, 452
ref = cv2.imread('anchor_src.png'); H, W = ref.shape[:2]
cut = np.array(Image.open('anchor_cut.png').convert('RGBA'))
# mouthless base: inpaint the original mouth
hole = np.zeros((H, W), np.uint8); cv2.ellipse(hole, (CX, CY), (66, 40), 0, 0, 360, 255, -1)
base_rgb = cv2.inpaint(cv2.cvtColor(cut[..., :3], cv2.COLOR_RGB2BGR), hole, 9, cv2.INPAINT_TELEA)
base_rgb = cv2.GaussianBlur(base_rgb, (0, 0), 2) * (hole[..., None] > 0) + base_rgb * (hole[..., None] == 0)
sheet = cv2.imread('shapes/sheet.png')
cols = [8, 281, 544, 799, 1050, 1306]; rows = [8, 213, 411, 607, 812]; letters = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ'
lab = lambda im: cv2.cvtColor(im, cv2.COLOR_BGR2LAB).astype(np.float32)
R = lab(ref); reg = R[400:500, 450:610].reshape(-1, 3); a = reg[:, 1]
skinT = reg[(reg[:, 0] > 170) & (reg[:, 2] > 145) & (a < 150)].mean(0); lipT = reg[a > np.percentile(a, 85)].mean(0)
SCM = None
def sheet_full(letter):
    global SCM
    k = letters.index(letter); cx0, cy0 = cols[k % 6], rows[k // 6]
    cell = sheet[cy0 + 52: cy0 + 190, cx0 + 6: cx0 + 258]; L = lab(cell); A = L[..., 1]; Bc = L[..., 2]
    core = np.zeros(A.shape, bool); core[10:130, 50:200] = True
    skinS = L[core & (Bc > 138) & (A < np.percentile(A[core], 45))].mean(0)
    lipm = (A > skinS[1] + 14).astype(np.uint8)
    lipm = cv2.morphologyEx(cv2.morphologyEx(lipm, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8)), cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8))
    n, lbl, st, _ = cv2.connectedComponentsWithStats(lipm); i = 1 + np.argmax(st[1:, cv2.CC_STAT_AREA]); x, y, w, h, _ = st[i]
    lipS = L[lbl == i].mean(0); mcx, mcy = x + w / 2, y + h / 2
    sc = SCM if SCM else 108.0 / w
    if letter == 'M': SCM = sc
    wl = np.clip((A - skinS[1]) / max(lipS[1] - skinS[1], 1), 0, 1)[..., None]
    T = L + (1 - wl) * (skinT - skinS) + wl * (lipT - lipS)
    out = cv2.bilateralFilter(cv2.cvtColor(np.clip(T, 0, 255).astype(np.uint8), cv2.COLOR_LAB2BGR), 7, 40, 7)
    big = cv2.morphologyEx((lbl == i).astype(np.uint8), cv2.MORPH_CLOSE, np.ones((7, 7), np.uint8))
    edge = cv2.morphologyEx(big, cv2.MORPH_GRADIENT, np.ones((3, 3), np.uint8)); out[edge > 0] = (out[edge > 0] * 0.35).astype(np.uint8)
    M = np.float32([[sc, 0, CX - mcx * sc], [0, sc, CY - mcy * sc + 2]])
    return cv2.warpAffine(out, M, (W, H), borderMode=cv2.BORDER_REPLICATE)
def own_full(path):
    img = cv2.imread(path)
    if path.endswith('O.png'):
        g1 = cv2.cvtColor(ref, cv2.COLOR_BGR2GRAY).astype(np.float32); g2 = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY).astype(np.float32)
        m = np.zeros_like(g1, np.uint8); cv2.rectangle(m, (380, 220), (690, 560), 255, -1); cv2.rectangle(m, (455, 400), (610, 520), 0, -1)
        _, wp = cv2.findTransformECC(g1, g2, np.eye(2, 3, dtype=np.float32), cv2.MOTION_AFFINE, (3, 200, 1e-6), m, 5)
        img = cv2.warpAffine(img, wp, (W, H), flags=cv2.INTER_LINEAR + cv2.WARP_INVERSE_MAP)
    return img
def compose(full, name):
    S = np.float32([[F, 0, CX * (1 - F)], [0, F, CY * (1 - F)]])
    small = cv2.warpAffine(full, S, (W, H), borderMode=cv2.BORDER_REPLICATE)
    m = np.zeros((H, W), np.float32); cv2.ellipse(m, (CX, CY), (int(76 * F), int(44 * F)), 0, 0, 360, 1, -1); m = cv2.GaussianBlur(m, (0, 0), 5)[..., None]
    rgb = base_rgb * (1 - m) + small * m
    out = cut.copy(); out[..., :3] = cv2.cvtColor(np.clip(rgb, 0, 255).astype(np.uint8), cv2.COLOR_BGR2RGB)
    Image.fromarray(out, 'RGBA').save(f'remotion/public/mouth/{name}.png')
    return Image.fromarray(out).convert('RGB').crop((420, 360, 640, 560)).resize((300, 273))
shapes = [('s_closed', sheet_full('M')), ('s_slight', sheet_full('I')), ('s_mid', own_full('anchor_src.png')), ('s_wide', sheet_full('Y')), ('s_e', sheet_full('S')), ('s_o', own_full('shapes/O.png'))]
tiles = [compose(f, n) for n, f in shapes]
sh = Image.new('RGB', (300 * len(tiles), 273)); [sh.paste(t, (i * 300, 0)) for i, t in enumerate(tiles)]; sh.save('/tmp/sheetfit.png')
