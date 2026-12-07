"""Synthetic exam-photo generator with exact corner ground truth.
Flat pages (clean A4 copies, scans, printed pages) are warped with random
perspective onto real backgrounds cut from photos, plus shadows, fingers,
spiral holes, blur, noise and JPEG."""
import cv2, numpy as np, glob, json, os, random, sys
SEED = int(os.environ.get('SEED', 7)); rng = random.Random(SEED); nr = np.random.default_rng(SEED)
OUT = os.environ.get('OUT', 'bench/syn'); os.makedirs(OUT, exist_ok=True)
pages = []
# FLAT: globs (separated by ';') of clean flat pages, e.g. A4 outputs of feuille-a4.py and scanned pages
for pat in os.environ.get('FLAT', 'bench/flat/*.jpg').split(';'):
    pages += glob.glob(pat)
flat = [p for p in pages if 'origin' not in p]
print(len(flat), 'flat pages')

# backgrounds: corner/edge patches of real photos where the paper is absent
bgs = []
for f in sorted(glob.glob(os.environ.get('PHOTOS', 'bench/raw/*.jpg'))):
    if os.path.basename(f).startswith(('scan', 'pub04', 'pub089', 'pub09')): continue
    im = cv2.imread(f); h, w = im.shape[:2]; k = 600 / max(h, w); im = cv2.resize(im, None, fx=k, fy=k); h, w = im.shape[:2]
    hsv = cv2.cvtColor(im, cv2.COLOR_BGR2HSV)
    paper = (hsv[..., 1] < 55) & (hsv[..., 2] > 120)
    s = int(min(h, w) * .22)
    for (y, x) in [(0, 0), (0, w - s), (h - s, 0), (h - s, w - s)]:
        if paper[y:y + s, x:x + s].mean() < .04: bgs.append(im[y:y + s, x:x + s].copy())
def proc_bg(W, H):
    t = rng.choice(['white', 'gray', 'wood', 'check', 'dark'])
    if t == 'white': b = np.full((H, W, 3), rng.randint(185, 235), np.uint8)
    elif t == 'gray': b = np.full((H, W, 3), rng.randint(90, 160), np.uint8)
    elif t == 'dark': b = np.full((H, W, 3), rng.randint(20, 60), np.uint8)
    elif t == 'wood':
        y = np.arange(H)[:, None]; b = np.zeros((H, W, 3), np.float32)
        v = 120 + 25 * np.sin(y / rng.uniform(4, 12) + np.sin(np.arange(W)[None] / 40) * 3)
        b[..., 0] = v * .45; b[..., 1] = v * .7; b[..., 2] = v; b = b.astype(np.uint8)
    else:
        c1 = np.array([rng.randint(0, 255) for _ in range(3)]); c2 = np.array([235, 235, 235]); s = rng.randint(20, 60)
        yy, xx = np.mgrid[0:H, 0:W]; m = ((yy // s + xx // s) % 2)[..., None]; b = (m * c1 + (1 - m) * c2).astype(np.uint8)
    b = b.astype(np.int16) + nr.normal(0, 6, b.shape).astype(np.int16)
    return np.clip(b, 0, 255).astype(np.uint8)
print(len(bgs), 'real background patches')

def make(i):
    W, H = rng.choice([(900, 1200), (1200, 900), (1000, 1333), (1080, 1440)])
    bg = cv2.resize(rng.choice(bgs), (W, H), interpolation=cv2.INTER_CUBIC) if (bgs and rng.random() < .7) else proc_bg(W, H)
    if rng.random() < .5: bg = cv2.flip(bg, rng.choice([0, 1]))
    pg = cv2.imread(rng.choice(flat)); ph, pw = pg.shape[:2]
    if rng.random() < .3:  # spiral holes / torn notebook edge
        side = rng.choice(['l', 'r', 't'])
        for t in np.linspace(.04, .96, 18):
            c = (int(pw * .025), int(ph * t)) if side == 'l' else (int(pw * .975), int(ph * t)) if side == 'r' else (int(pw * t), int(ph * .02))
            cv2.circle(pg, c, int(pw * .011), (0, 0, 0), -1)
    case = rng.choices(['normal', 'big', 'small', 'offframe'], [.5, .2, .15, .15])[0]
    fill = {'normal': rng.uniform(.35, .7), 'big': rng.uniform(.7, .9), 'small': rng.uniform(.15, .35), 'offframe': rng.uniform(.5, .85)}[case]
    asp = ph / pw; area = fill * W * H; dw = (area / asp) ** .5; dh = dw * asp
    ang = np.deg2rad(rng.uniform(-25, 25) if rng.random() < .8 else rng.uniform(-90, 90))
    cx = W / 2 + rng.uniform(-.15, .15) * W; cy = H / 2 + rng.uniform(-.15, .15) * H
    if case == 'offframe': cx += rng.choice([-1, 1]) * W * .3
    base = np.array([[-dw / 2, -dh / 2], [dw / 2, -dh / 2], [dw / 2, dh / 2], [-dw / 2, dh / 2]])
    R = np.array([[np.cos(ang), -np.sin(ang)], [np.sin(ang), np.cos(ang)]])
    q = base @ R.T + [cx, cy]
    q += nr.normal(0, .045 * min(dw, dh), q.shape)  # perspective
    M = cv2.getPerspectiveTransform(np.float32([[0, 0], [pw, 0], [pw, ph], [0, ph]]), np.float32(q))
    warped = cv2.warpPerspective(pg, M, (W, H)); mask = cv2.warpPerspective(np.full((ph, pw), 255, np.uint8), M, (W, H))
    m3 = (cv2.GaussianBlur(mask, (3, 3), 0) / 255.)[..., None]
    img = (warped * m3 + bg * (1 - m3))
    # light gradient + cast shadow
    yy, xx = np.mgrid[0:H, 0:W]; g = 1 - rng.uniform(0, .35) * ((xx * np.cos(ang * 3) + yy * np.sin(ang * 3)) / max(W, H) + .5)
    img = img * g[..., None]
    if rng.random() < .35:
        p0 = (rng.randint(0, W), rng.randint(0, H)); sh = np.zeros((H, W), np.float32)
        cv2.ellipse(sh, p0, (rng.randint(150, 500), rng.randint(150, 500)), rng.randint(0, 180), 0, 360, 1, -1)
        img = img * (1 - .35 * cv2.GaussianBlur(sh, (151, 151), 0))[..., None]
    if rng.random() < .3:  # finger on an edge
        e = rng.randint(0, 3); a, b = q[e], q[(e + 1) % 4]; t = rng.uniform(.2, .8); p = a + (b - a) * t
        skin = (rng.randint(90, 150), rng.randint(130, 180), rng.randint(180, 230))
        cv2.ellipse(img, (int(p[0]), int(p[1])), (rng.randint(30, 55), rng.randint(70, 120)), rng.randint(0, 180), 0, 360, skin, -1)
    img = np.clip(img, 0, 255).astype(np.uint8)
    if rng.random() < .4: img = cv2.GaussianBlur(img, (0, 0), rng.uniform(.6, 1.8))
    img = np.clip(img.astype(np.int16) + nr.normal(0, rng.uniform(1, 6), img.shape).astype(np.int16), 0, 255).astype(np.uint8)
    name = 'syn%03d.jpg' % i
    cv2.imwrite(os.path.join(OUT, name), img, [cv2.IMWRITE_JPEG_QUALITY, rng.randint(60, 92)])
    return name, q.tolist(), case

gt = {}
N = int(sys.argv[1]) if len(sys.argv) > 1 else 300
for i in range(N):
    n, q, c = make(i); gt[n] = {'quad': q, 'case': c}
json.dump(gt, open(os.path.join(OUT, 'gt.json'), 'w'))
print('ok', N)
