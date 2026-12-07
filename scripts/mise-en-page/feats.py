import json, cv2, numpy as np, sys, os
from multiprocessing import Pool
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import detect as D
d = sys.argv[1]; gt = json.load(open(d + '/gt.json'))
def run(n):
    img = cv2.imread(d + '/' + n); H, W = img.shape[:2]
    (q, nm, s), c = D.detect_v3(img, True); k = min(1., 420 / max(H, W))
    rows = []
    for (sc, name, qq, info) in c:
        rows.append(dict(name=name, s=float(sc), iou=float(D.iou(qq / k, gt[n]['quad'], W, H)), **{a: float(b) for a, b in info.items()}, quad=(qq / k).tolist()))
    fullq = [[0, 0], [W, 0], [W, H], [0, H]]
    return n, rows, float(D.iou(fullq, gt[n]['quad'], W, H))
if __name__ == '__main__':
    with Pool(2) as p: R = p.map(run, sorted(gt))
    json.dump(R, open(d + '/feats.json', 'w'))
    orc = np.array([max([r['iou'] for r in rows] + [fi]) for n, rows, fi in R])
    print('oracle >0.95 %.1f%%  >0.9 %.1f%%  mean ncands %.1f' % ((orc > .95).mean() * 100, (orc > .9).mean() * 100, np.mean([len(r) for _, r, _ in R])))
