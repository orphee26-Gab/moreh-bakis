import json, cv2, numpy as np, sys, os, collections
from multiprocessing import Pool
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import detect as D
gt = json.load(open(os.path.join(os.environ.get('SYN', 'bench/syn'), 'gt.json')))
def run(n):
    img = cv2.imread(os.path.join(os.environ.get('SYN', 'bench/syn'), n)); H, W = img.shape[:2]; g = gt[n]
    q2 = D.detect_v2(img); (q3, nm, s) = D.detect_v3(img)
    return n, g['case'], D.iou(q2, g['quad'], W, H), D.iou(q3, g['quad'], W, H), nm, s
if __name__ == '__main__':
    with Pool(8) as p: R = p.map(run, sorted(gt))
    for k, v in ((2, 'v2'), (3, 'v3')):
        a = np.array([r[k] for r in R]); print(v, 'IoU %.3f  >0.95 %.1f%%  >0.90 %.1f%%  <0.8 %d' % (a.mean(), (a > .95).mean() * 100, (a > .9).mean() * 100, (a < .8).sum()))
        bc = collections.defaultdict(list); [bc[r[1]].append(r[k]) for r in R]
        print('   ', {c: '%d%%' % ((np.array(x) > .95).mean() * 100) for c, x in bc.items()})
    print('methode gagnante', collections.Counter(r[4].split('/')[0] for r in R))
    f = sorted([(round(r[3], 2), r[0], r[4], round(r[5], 2)) for r in R if r[3] < .9]); print(len(f), f[:36])
    json.dump(R, open('bench/last.json', 'w'))
