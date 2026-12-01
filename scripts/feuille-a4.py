"""Remettre une feuille photographiée au propre avant de la lire (règle de Gabriel du 01/12/2026) :
repérer la feuille, enlever l'arrière-plan, la redresser au format A4 portrait, égaliser la lumière.
Prérequis : pip3 install opencv-python-headless numpy
Usage : python3 scripts/feuille-a4.py photo.jpg sortie.jpg [x1,y1 x2,y2 x3,y3 x4,y4]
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


if __name__ == '__main__':
    import sys
    src, dst = sys.argv[1], sys.argv[2]
    img = cv2.imread(src)
    pts = [tuple(map(float, p.split(','))) for p in sys.argv[3:7]] if len(sys.argv) >= 7 else corners(img)
    cv2.imwrite(dst, to_a4(img, pts), [cv2.IMWRITE_JPEG_QUALITY, 92])
    print('Feuille A4 enregistrée :', dst)
