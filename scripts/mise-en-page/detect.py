"""Sheet-corner detectors. v2 = current production method; v3 = multi-candidate
with scoring. Written with simple array operations so it ports to plain JS."""
import cv2, numpy as np

def small(img, S=420):
    h, w = img.shape[:2]; k = min(1., S / max(h, w))
    return cv2.resize(img, (max(8, round(w * k)), max(8, round(h * k))), interpolation=cv2.INTER_AREA), k

def largest_filled(m):
    n, lab, st, _ = cv2.connectedComponentsWithStats(m.astype(np.uint8), connectivity=4)
    if n < 2: return None
    i = 1 + np.argmax(st[1:, cv2.CC_STAT_AREA]); comp = (lab == i)
    # fill holes: what the border cannot reach without crossing comp is the sheet
    inv = (~comp).astype(np.uint8); n2, lab2 = cv2.connectedComponents(inv, connectivity=4)
    border = set(np.unique(np.r_[lab2[0], lab2[-1], lab2[:, 0], lab2[:, -1]]))
    outside = np.isin(lab2, list(border - {0})) if border else np.zeros_like(comp)
    return ~outside & (inv.astype(bool) | comp) | comp

def morph(m, r, dil):
    k = cv2.getStructuringElement(cv2.MORPH_RECT, (2 * r + 1, 2 * r + 1))
    return (cv2.dilate if dil else cv2.erode)(m.astype(np.uint8), k).astype(bool)

def ext_quad(mask):
    ys, xs = np.nonzero(mask)
    if len(xs) == 0: return None
    s1, s2 = xs + ys, xs - ys
    return np.array([[xs[s1.argmin()], ys[s1.argmin()]], [xs[s2.argmax()], ys[s2.argmax()]],
                     [xs[s1.argmax()], ys[s1.argmax()]], [xs[s2.argmin()], ys[s2.argmin()]]], float) + .5

# ---------- v2 (production) ----------
def detect_v2(img):
    sm, k = small(img); sm = cv2.GaussianBlur(sm, (0, 0), 1.5)
    hsv = cv2.cvtColor(sm, cv2.COLOR_BGR2HSV); m = (hsv[..., 1] < 58) & (hsv[..., 2] > 95)
    m = morph(morph(m, 5, 1), 5, 0); m = morph(morph(m, 4, 0), 4, 1)
    h, w = m.shape
    full = np.array([[0, 0], [img.shape[1], 0], [img.shape[1], img.shape[0]], [0, img.shape[0]]], float)
    n, lab, st, _ = cv2.connectedComponentsWithStats(m.astype(np.uint8), connectivity=4)
    if n < 2 or st[1:, 4].max() < w * h * .12: return full
    mask = largest_filled(m); return ext_quad(mask) / k

# ---------- v3 ----------
def poly_mask(q, shape):
    m = np.zeros(shape, np.uint8); cv2.fillPoly(m, [np.round(q).astype(np.int32)], 1); return m.astype(bool)

def order(q):
    c = q.mean(0); a = np.arctan2(q[:, 1] - c[1], q[:, 0] - c[0]); q = q[np.argsort(a)]
    i = np.argmin(q.sum(1)); return np.roll(q, -i, 0)

def line_fit(pts):
    c = pts.mean(0); u, s, vt = np.linalg.svd(pts - c); d = vt[0]; return c, d

def intersect(l1, l2):
    (c1, d1), (c2, d2) = l1, l2; A = np.array([d1, -d2]).T
    if abs(np.linalg.det(A)) < 1e-6: return None
    t = np.linalg.solve(A, c2 - c1); return c1 + t[0] * d1

def hull_quad(mask):
    """4-gon from the mask outline: convex hull reduced to 4 vertices, then each
    side refitted as a straight line on the outline points near it."""
    cs, _ = cv2.findContours(mask.astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    if not cs: return None
    c = max(cs, key=cv2.contourArea).reshape(-1, 2).astype(float)
    hull = cv2.convexHull(c.astype(np.float32)).reshape(-1, 2).astype(float)
    if len(hull) < 4: return None
    # greedy: drop the hull vertex whose removal loses the least area, until 4 remain
    H = list(map(tuple, hull))
    while len(H) > 4:
        best, bi = 1e18, 0
        for i in range(len(H)):
            a, b, cc = np.array(H[i - 1]), np.array(H[i]), np.array(H[(i + 1) % len(H)])
            ar = abs((b[0] - a[0]) * (cc[1] - a[1]) - (cc[0] - a[0]) * (b[1] - a[1]))
            if ar < best: best, bi = ar, i
        H.pop(bi)
    q = np.array(H)
    # refine sides
    lines = []
    for i in range(4):
        a, b = q[i], q[(i + 1) % 4]; d = b - a; L = np.linalg.norm(d)
        if L < 4: return order(q)
        n = np.array([-d[1], d[0]]) / L; t = (c - a) @ (d / L); dist = np.abs((c - a) @ n)
        sel = c[(dist < max(2.5, L * .02)) & (t > L * .1) & (t < L * .9)]
        if len(sel) < 8: lines.append((a, d / L)); continue
        for _ in range(2):
            cc, dd = line_fit(sel); nn = np.array([-dd[1], dd[0]]); r = np.abs((sel - cc) @ nn)
            sel = sel[r <= max(1., np.percentile(r, 80))]
            if len(sel) < 8: break
        lines.append(line_fit(sel) if len(sel) >= 8 else (a, d / L))
    out = []
    for i in range(4):
        p = intersect(lines[i - 1], lines[i])
        if p is None or np.linalg.norm(p - q[i]) > 40: p = q[i]
        out.append(p)
    return order(np.array(out))

def masks(sm):
    bl = cv2.GaussianBlur(sm, (0, 0), 1.5); hsv = cv2.cvtColor(bl, cv2.COLOR_BGR2HSV)
    lab = cv2.cvtColor(bl, cv2.COLOR_BGR2LAB).astype(np.float32)
    h, w = hsv.shape[:2]; out = {}
    m = (hsv[..., 1] < 58) & (hsv[..., 2] > 95); out['paper'] = morph(morph(morph(morph(m, 3, 1), 3, 0), 3, 0), 3, 1)
    # background model from the border ring
    ring = np.r_[lab[:3].reshape(-1, 3), lab[-3:].reshape(-1, 3), lab[:, :3].reshape(-1, 3), lab[:, -3:].reshape(-1, 3)]
    K = 5; cen = ring[np.linspace(0, len(ring) - 1, K).astype(int)].copy()
    for _ in range(6):
        d = ((ring[:, None] - cen[None]) ** 2).sum(-1); a = d.argmin(1)
        for j in range(K):
            if (a == j).any(): cen[j] = ring[a == j].mean(0)
    dist = np.sqrt(((lab[..., None, :] - cen[None, None]) ** 2).sum(-1)).min(-1)
    for T in (14, 24):
        bg = dist < T; n2, l2 = cv2.connectedComponents(bg.astype(np.uint8), connectivity=4)
        bd = set(np.unique(np.r_[l2[0], l2[-1], l2[:, 0], l2[:, -1]])) - {0}
        outside = np.isin(l2, list(bd)) & bg
        fg = morph(morph(~outside, 2, 0), 2, 1); out['bgdiff%d' % T] = fg
    v = hsv[..., 2]; t, _ = cv2.threshold(v, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
    out['otsu'] = morph(morph(v > t, 3, 0), 3, 1)
    out['_dist']=dist
    return out, lab, hsv

def score(q, sm, gx, gy, gmag, lab, mask, gthr, dist=None):
    h, w = gmag.shape
    if q is None or not np.isfinite(q).all(): return -1, {}
    q = order(q); area = cv2.contourArea(q.astype(np.float32)); frac = area / (w * h)
    if frac < .06 or frac > .995: return -1, {}
    if not cv2.isContourConvex(q.astype(np.float32)): return -1, {}
    sides = [np.linalg.norm(q[(i + 1) % 4] - q[i]) for i in range(4)]
    if min(sides) < .12 * max(sides): return -1, {}
    for i in range(4):
        a, b, c = q[i - 1], q[i], q[(i + 1) % 4]; v1, v2 = a - b, c - b
        ang = np.degrees(np.arccos(np.clip(v1 @ v2 / np.linalg.norm(v1) / np.linalg.norm(v2), -1, 1)))
        if ang < 45 or ang > 135: return -1, {}
    sup = []; cons = []; obg = []
    for i in range(4):
        a, b = q[i], q[(i + 1) % 4]; d = (b - a) / np.linalg.norm(b - a); n = np.array([-d[1], d[0]])
        ts = np.linspace(.06, .94, 40); P = a + (b - a) * ts[:, None]
        onb = ((P[:, 0] < 2.5) | (P[:, 0] > w - 3.5) | (P[:, 1] < 2.5) | (P[:, 1] > h - 3.5)).mean() > .6
        if onb: sup.append(.35); continue
        best = np.zeros(len(P))
        for o in (-2, -1, 0, 1, 2):
            Q = np.round(P + n * o).astype(int); Q[:, 0] = Q[:, 0].clip(0, w - 1); Q[:, 1] = Q[:, 1].clip(0, h - 1)
            g = np.abs(gx[Q[:, 1], Q[:, 0]] * n[0] + gy[Q[:, 1], Q[:, 0]] * n[1]); best = np.maximum(best, g)
        sup.append((best > gthr).mean())
        # inside/outside colour difference along the side
        Pi = np.round(P - n * 4).astype(int); Po = np.round(P + n * 4).astype(int)
        ok = (Pi[:, 0] >= 0) & (Pi[:, 0] < w) & (Pi[:, 1] >= 0) & (Pi[:, 1] < h) & (Po[:, 0] >= 0) & (Po[:, 0] < w) & (Po[:, 1] >= 0) & (Po[:, 1] < h)
        if ok.sum() > 5:
            de = np.linalg.norm(lab[Pi[ok, 1], Pi[ok, 0]] - lab[Po[ok, 1], Po[ok, 0]], axis=1); cons.append(np.median(de))
            if dist is not None:
                Po2 = np.round(P + n * 7).astype(int); Po2[:, 0] = Po2[:, 0].clip(0, w - 1); Po2[:, 1] = Po2[:, 1].clip(0, h - 1)
                Pi2 = np.round(P - n * 7).astype(int); Pi2[:, 0] = Pi2[:, 0].clip(0, w - 1); Pi2[:, 1] = Pi2[:, 1].clip(0, h - 1)
                obg.append((dist[Po2[:, 1], Po2[:, 0]] < 20).mean() * (1 - (dist[Pi2[:, 1], Pi2[:, 0]] < 20).mean()))
    edge = float(np.mean(sup)); contrast = min(1., (np.mean(cons) if cons else 0) / 30)
    pm = poly_mask(q, (h, w)); fit = (pm & mask).sum() / max(1, (pm | mask).sum())
    bgl = float(np.clip(np.mean(obg), 0, 1)) if obg else .5
    inner = float((dist[pm] >= 20).mean()) if dist is not None else .5
    s = .3 * edge + .15 * contrast + .2 * fit + .2 * bgl + .15 * inner
    return s, dict(edge=edge, contrast=contrast, fit=fit, frac=frac, bg=bgl, inner=inner)

REL = .05
REFINE = True
USE_MODEL = True
import json as _j, os as _o
MODEL = _j.load(open(_o.path.join(_o.path.dirname(_o.path.abspath(__file__)), 'model.json'))) if _o.path.exists(_o.path.join(_o.path.dirname(_o.path.abspath(__file__)), 'model.json')) else None
_METH = ['hough', 'paper', 'bgdiff14', 'bgdiff24', 'otsu']
def learned(name, info):
    m = name.split('/')[0]; f = [info['edge'], info['contrast'], info['fit'], info['bg'], info['inner'], info['frac'], np.sqrt(info['frac']), 1. if name.endswith('hull') else 0.] + [1. if m == x else 0. for x in _METH]
    return 1 / (1 + np.exp(-(np.dot(MODEL['w'], f) + MODEL['b'])))
def detect_v3(img, debug=False):
    sm, k = small(img); H, W = img.shape[:2]
    full = np.array([[0, 0], [W, 0], [W, H], [0, H]], float)
    g = cv2.cvtColor(cv2.GaussianBlur(sm, (0, 0), 1.2), cv2.COLOR_BGR2GRAY).astype(np.float32)
    gx = cv2.Sobel(g, cv2.CV_32F, 1, 0, ksize=3) / 4; gy = cv2.Sobel(g, cv2.CV_32F, 0, 1, ksize=3) / 4
    gmag = np.hypot(gx, gy); gthr = max(6., 2.2 * float(np.median(gmag)))
    ms, lab, hsv = masks(sm); cands = []; dist = ms.pop('_dist'); filled = []
    # already a scan / screenshot: the photo border itself is white paper on most sides -> keep the whole page
    hh, ww = hsv.shape[:2]; b = max(2, int(min(hh, ww) * .015))
    sides = [hsv[:b], hsv[-b:], hsv[:, :b], hsv[:, -b:]]
    paper_sides = sum(((sd[..., 1] < 40) & (sd[..., 2] > 170)).mean() > .8 for sd in sides)
    if paper_sides >= 3:
        res = (full, 'scan', 1.); return (res, []) if debug else res
    for name, m in ms.items():
        mf = largest_filled(m)
        if mf is not None and mf.sum() >= .06 * mf.size: filled.append(mf)
        if mf is None or mf.sum() < .06 * mf.size: continue
        for qn, q in (('ext', ext_quad(mf)), ('hull', hull_quad(mf))):
            if q is None: continue
            if REFINE: q = refine(q, gx, gy, sm.shape[1], sm.shape[0])
            s, info = score(q, sm, gx, gy, gmag, lab, mf, gthr, dist)
            if s > 0: cands.append((s, name + '/' + qn, order(q), info))
    for q in hough_cands(gx, gy, gmag, gthr, sm.shape[1], sm.shape[0]):
        if REFINE: q = refine(q, gx, gy, sm.shape[1], sm.shape[0], R=3, iters=1)
        pm = poly_mask(q, gmag.shape)
        best = max(filled, key=lambda m: (pm & m).sum() / max(1, (pm | m).sum())) if filled else pm
        s, info = score(q, sm, gx, gy, gmag, lab, best, gthr, dist)
        if s > 0: cands.append((s, 'hough', q, info))
    if MODEL is not None and USE_MODEL:
        cands = [(learned(n, inf), n, q, inf) for (s0, n, q, inf) in cands]
        cands.sort(key=lambda c: -c[0])
        if not cands or cands[0][0] < MODEL['thr']: res = (full, 'full', 0.)
        else: res = (cands[0][2] / k, cands[0][1], cands[0][0])
        return (res, cands) if debug else res
    cands.sort(key=lambda c: -c[0])
    if cands:  # among near-best candidates the sheet is the largest one (inner frames/tables are smaller)
        top = cands[0][0]; near = [c for c in cands if c[0] >= top - REL]
        bi = max((i for i in range(len(cands)) if cands[i][0] >= top - REL), key=lambda i: cands[i][3]['frac']); cands.insert(0, cands.pop(bi))
    paper_frac = ms['paper'].mean()
    if not cands or cands[0][0] < .42:
        res = (full, 'full', 0.)
    else:
        s, n, q, info = cands[0]; res = (q / k, n, s)
    if debug: return res, cands
    return res

def iou(q1, q2, W, H):
    s = 1000 / max(W, H); a = poly_mask(np.array(q1) * s, (int(H * s) + 1, int(W * s) + 1)); b = poly_mask(np.array(q2) * s, a.shape)
    return (a & b).sum() / max(1, (a | b).sum())

# ---------- straight-line (Hough) candidates ----------
def hough_lines(gx, gy, gmag, gthr, nlines=30):
    h, w = gmag.shape
    thr = max(gthr * 1.5, np.percentile(gmag, 88))
    ys, xs = np.nonzero(gmag > thr)
    if len(xs) < 50: return []
    wt = gmag[ys, xs]; ang = np.arctan2(gy[ys, xs], gx[ys, xs])  # gradient direction = line normal
    NA = 180; diag = int(np.hypot(w, h)) + 1
    acc = np.zeros((NA, 2 * diag + 1), np.float32)
    th = (np.round(np.degrees(ang) % 180).astype(int)) % NA
    for dth in (-2, -1, 0, 1, 2):  # vote only near the gradient's own direction (fast, like JS port)
        t = (th + dth) % NA; tr = np.radians(t)
        r = np.round(xs * np.cos(tr) + ys * np.sin(tr)).astype(int) + diag
        np.add.at(acc, (t, r), wt)
    acc = cv2.GaussianBlur(acc, (5, 5), 0)
    lines = []
    A = acc.copy()
    for _ in range(nlines):
        i = np.unravel_index(A.argmax(), A.shape)
        if A[i] <= 0: break
        t, r = i; lines.append((np.radians(t), r - diag, float(A[i])))
        for dt in range(-8, 9):
            A[(t + dt) % NA, max(0, r - 10):r + 11] = 0
            if (t + dt) < 0 or (t + dt) >= NA:  # wrap: theta+180 means -rho
                rr = 2 * diag - r; A[(t + dt) % NA, max(0, rr - 10):rr + 11] = 0
    if not lines: return lines
    t0 = lines[0][0]; diff = lambda a, b: abs((np.degrees(a - b) + 90) % 180 - 90)
    A_ = [l for l in lines if diff(l[0], t0) <= 25][:10]; B_ = [l for l in lines if diff(l[0], t0) > 45][:10]
    return A_ + B_

def line_pt_dir(th, r):
    n = np.array([np.cos(th), np.sin(th)]); return n * r, np.array([-n[1], n[0]])

def quick_edge(q, gx, gy, gthr, w, h):
    tot = 0.
    for a in range(4):
        p0, p1 = q[a], q[(a + 1) % 4]; L = np.linalg.norm(p1 - p0)
        if L < 5: return 0
        d = (p1 - p0) / L; n = np.array([-d[1], d[0]]); P = p0 + (p1 - p0) * np.linspace(.08, .92, 16)[:, None]
        inside = (P[:, 0] >= 0) & (P[:, 0] < w) & (P[:, 1] >= 0) & (P[:, 1] < h)
        if inside.mean() < .5: tot += .3; continue
        Q = np.round(P[inside]).astype(int); Q[:, 0] = Q[:, 0].clip(0, w - 1); Q[:, 1] = Q[:, 1].clip(0, h - 1)
        onb = ((Q[:, 0] <= 1) | (Q[:, 0] >= w - 2) | (Q[:, 1] <= 1) | (Q[:, 1] >= h - 2)).mean() > .6
        if onb: tot += .3; continue
        g = np.abs(gx[Q[:, 1], Q[:, 0]] * n[0] + gy[Q[:, 1], Q[:, 0]] * n[1]); tot += (g > gthr).mean()
    return tot / 4

def hough_cands(gx, gy, gmag, gthr, w, h, keep=30):
    L = hough_lines(gx, gy, gmag, gthr)
    if not L: return []
    t0 = L[0][0]; diff = lambda a, b: abs((np.degrees(a - b) + 90) % 180 - 90)
    A_ = [l for l in L if diff(l[0], t0) <= 25]; B_ = [l for l in L if diff(l[0], t0) > 45]
    vb = [(0., 0., 0.), (0., w - 1., 0.)]; hb = [(np.pi / 2, 0., 0.), (np.pi / 2, h - 1., 0.)]
    if diff(t0, 0) < 45: A_ += vb; B_ += hb
    else: A_ += hb; B_ += vb
    pairs = lambda G: [(G[i], G[j]) for i in range(len(G)) for j in range(i + 1, len(G)) if diff(G[i][0], G[j][0]) <= 25]
    out = []
    for a1, a2 in pairs(A_):
        for b1, b2 in pairs(B_):
            ls = [line_pt_dir(*x[:2]) for x in (a1, b1, a2, b2)]
            P = [intersect(ls[k], ls[(k + 1) % 4]) for k in range(4)]
            if any(p is None for p in P): continue
            P = np.array(P)
            if (P[:, 0] < -.25 * w).any() or (P[:, 0] > 1.25 * w).any() or (P[:, 1] < -.25 * h).any() or (P[:, 1] > 1.25 * h).any(): continue
            P = order(P); ar = cv2.contourArea(P.astype(np.float32)) / (w * h)
            if ar < .06: continue
            out.append((quick_edge(P, gx, gy, gthr, w, h) + .15 * min(ar, .9), P))
    out.sort(key=lambda x: -x[0])
    return [p for _, p in out[:keep]]

def refine(q, gx, gy, w, h, R=6, iters=2):
    """Snap each side to the strongest gradient (same polarity) within +-R px, robust line fit, re-intersect."""
    q = order(q.copy())
    for _ in range(iters):
        c = q.mean(0); lines = []
        for i in range(4):
            a, b = q[i], q[(i + 1) % 4]; L = np.linalg.norm(b - a); d = (b - a) / L; n = np.array([-d[1], d[0]])
            if (c - a) @ n > 0: n = -n  # n points outward
            ts = np.linspace(.08, .92, 48); P = a + (b - a) * ts[:, None]; pts = []
            for p in P:
                best, bo = 0, None
                for o in range(-R, R + 1):
                    x, y = int(round(p[0] + n[0] * o)), int(round(p[1] + n[1] * o))
                    if x < 1 or y < 1 or x >= w - 1 or y >= h - 1: continue
                    g = -(gx[y, x] * n[0] + gy[y, x] * n[1])  # paper (bright) inside -> brightness drops outward
                    g = abs(g)
                    if g > best: best, bo = g, o
                if bo is not None and best > 4: pts.append(p + n * bo)
            if len(pts) < 10: lines.append((a, d)); continue
            pts = np.array(pts)
            for _ in range(3):
                cc, dd = line_fit(pts); nn = np.array([-dd[1], dd[0]]); r = np.abs((pts - cc) @ nn)
                keep = r <= max(1.0, np.percentile(r, 70))
                if keep.sum() < 8: break
                pts = pts[keep]
            lines.append(line_fit(pts))
        nq = []
        for i in range(4):
            p = intersect(lines[i - 1], lines[i])
            nq.append(p if p is not None and np.linalg.norm(p - q[i]) < 3 * R else q[i])
        q = order(np.array(nq))
    return q
