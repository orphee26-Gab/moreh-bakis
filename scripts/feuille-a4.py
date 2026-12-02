"""Remettre une feuille photographiée au propre avant de la lire (règle de Gabriel du 01/12/2026) :
repérer la feuille, enlever l'arrière-plan, la redresser au format A4 portrait, égaliser la lumière.
Prérequis : pip3 install opencv-python-headless numpy
Usage : python3 scripts/feuille-a4.py photo.jpg sortie.jpg [rot=-90] [x1,y1 x2,y2 x3,y3 x4,y4]
(rot pour une photo prise de côté ; depuis le 02/12/2026, le fond, la nappe, une main ou les trous de spirale deviennent du papier blanc)
(les quatre coins, si la détection automatique se trompe : haut-gauche, haut-droit, bas-droit, bas-gauche)."""
import cv2, numpy as np

A4_W, A4_H = 1240, 1754  # 150 dpi


def order(pts):
    pts = np.array(pts, dtype=np.float32)
    s, d = pts.sum(1), np.diff(pts, axis=1).ravel()
    return np.array([pts[np.argmin(s)], pts[np.argmin(d)], pts[np.argmax(s)], pts[np.argmax(d)]], dtype=np.float32)


def corners(img):
    """Largest bright, low-texture quadrilateral = the sheet."""
    h, w = img.shape[:2]
    k = 800 / max(h, w)
    small = cv2.resize(img, (int(w * k), int(h * k)))
    hsv = cv2.cvtColor(small, cv2.COLOR_BGR2HSV)
    v = hsv[..., 2].astype(np.float32); sat = hsv[..., 1].astype(np.float32)
    score = v - 0.9 * sat                                  # paper: bright and not very coloured
    score = cv2.GaussianBlur(score, (0, 0), 3)
    thr = np.percentile(score, 45)
    mask = (score > thr).astype(np.uint8) * 255
    mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, np.ones((25, 25), np.uint8))   # fill handwriting
    mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, np.ones((9, 9), np.uint8))
    cnts, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    c = max(cnts, key=cv2.contourArea)
    hull = cv2.convexHull(c)
    peri = cv2.arcLength(hull, True)
    quad = None
    for eps in np.linspace(0.01, 0.08, 15):
        ap = cv2.approxPolyDP(hull, eps * peri, True)
        if len(ap) == 4:
            quad = ap.reshape(4, 2); break
    if quad is None:
        quad = cv2.boxPoints(cv2.minAreaRect(hull))
    return order(quad / k)


def to_a4(img, pts, enhance=True, margin=0):
    pts = order(pts)
    dst = np.array([[0, 0], [A4_W - 1, 0], [A4_W - 1, A4_H - 1], [0, A4_H - 1]], dtype=np.float32)
    M = cv2.getPerspectiveTransform(pts, dst)
    out = cv2.warpPerspective(img, M, (A4_W, A4_H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
    if enhance:
        out = clean_light(out)
    return out


def clean_light(img):
    """Even the lighting (shadows, dark corners), white paper, keep ink colours, sharpen a little."""
    f = img.astype(np.float32)
    bg = cv2.dilate(f, np.ones((15, 15), np.uint8))           # remove ink before estimating the paper
    bg = cv2.GaussianBlur(bg, (0, 0), 25)
    norm = np.clip(f / np.maximum(bg, 1) * 245, 0, 255)
    # contrast: darken ink a bit, keep paper white
    norm = 255 * np.power(norm / 255, 1.35)
    out = np.clip(norm, 0, 255).astype(np.uint8)
    blur = cv2.GaussianBlur(out, (0, 0), 1.2)
    return cv2.addWeighted(out, 1.5, blur, -0.5, 0)


def corners_v2(img, sat_max=55, v_min=95):
    """Version du 02/12/2026 : le papier est peu coloré ; la nappe, la table, la main sont colorées ou sombres.
    Renvoie les 4 coins et le masque de la feuille (plus grande tache claire et peu colorée, trous bouchés)."""
    h, w = img.shape[:2]
    k = 900 / max(h, w)
    sm = cv2.resize(img, (int(w * k), int(h * k)))
    hsv = cv2.cvtColor(cv2.GaussianBlur(sm, (0, 0), 2), cv2.COLOR_BGR2HSV)
    m = ((hsv[..., 1] < sat_max) & (hsv[..., 2] > v_min)).astype(np.uint8) * 255
    m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((21, 21), np.uint8))
    m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((15, 15), np.uint8))
    n, lab, st, _ = cv2.connectedComponentsWithStats(m)
    if n < 2:
        return order([(0, 0), (w, 0), (w, h), (0, h)]), np.full((h, w), 255, np.uint8)
    i = 1 + np.argmax(st[1:, cv2.CC_STAT_AREA])
    cnts, _ = cv2.findContours((lab == i).astype(np.uint8) * 255, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    c = max(cnts, key=cv2.contourArea)
    blob = np.zeros(m.shape, np.uint8)
    cv2.drawContours(blob, [c], -1, 255, -1)
    hull = cv2.convexHull(c)
    peri = cv2.arcLength(hull, True)
    quad = None
    for eps in np.linspace(0.005, 0.1, 40):
        ap = cv2.approxPolyDP(hull, eps * peri, True)
        if len(ap) == 4:
            quad = ap.reshape(4, 2).astype(np.float32)
            break
    if quad is None:
        quad = cv2.boxPoints(cv2.minAreaRect(hull))
    return order(quad / k), cv2.resize(blob, (w, h), interpolation=cv2.INTER_NEAREST)


def feuille_propre(img, rot=0, pts=None, effacer=()):
    """Photo -> feuille A4 imprimable : seulement la feuille, le reste devient du papier blanc,
    lumière égalisée, trous de spirale nettoyés. rot = -90 / 90 / 180 pour une photo prise de côté ;
    effacer = polygones (coordonnées A4) à blanchir, par exemple une feuille voisine."""
    if rot:
        img = np.ascontiguousarray(np.rot90(img, rot // 90))
    q, blob = corners_v2(img)
    if pts is not None:
        q = order(pts)
    dst = np.array([[0, 0], [A4_W - 1, 0], [A4_W - 1, A4_H - 1], [0, A4_H - 1]], np.float32)
    M = cv2.getPerspectiveTransform(q.astype(np.float32), dst)
    out = cv2.warpPerspective(img, M, (A4_W, A4_H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
    mk = cv2.warpPerspective(blob, M, (A4_W, A4_H), flags=cv2.INTER_NEAREST, borderValue=0)
    out = clean_light(out)
    a = cv2.GaussianBlur(cv2.erode(mk, np.ones((5, 5), np.uint8)).astype(np.float32) / 255, (0, 0), 2)[..., None]
    out = (out * a + 255 * (1 - a)).astype(np.uint8)
    for poly in effacer:
        cv2.fillPoly(out, [np.array(poly, np.int32)], (255, 255, 255))
    hsv = cv2.cvtColor(out, cv2.COLOR_BGR2HSV)
    fond = ((hsv[..., 0] < 15) | (hsv[..., 0] > 165)) & (hsv[..., 1] > 90) & (hsv[..., 2] < 170)  # table vue par les trous
    fond = cv2.morphologyEx(cv2.dilate(fond.astype(np.uint8), np.ones((5, 5), np.uint8)), cv2.MORPH_OPEN, np.ones((9, 9), np.uint8))
    out[cv2.dilate(fond, np.ones((7, 7), np.uint8)) > 0] = 255
    return out


if __name__ == '__main__':
    import sys
    src, dst = sys.argv[1], sys.argv[2]
    img = cv2.imread(src)
    rot = 0
    args = sys.argv[3:]
    if args and args[0].startswith('rot='):
        rot = int(args.pop(0)[4:])
    pts = [tuple(map(float, p.split(','))) for p in args[:4]] if len(args) >= 4 else None
    cv2.imwrite(dst, feuille_propre(img, rot, pts), [cv2.IMWRITE_JPEG_QUALITY, 92])
    print('Feuille A4 enregistrée :', dst)
