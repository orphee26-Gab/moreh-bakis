import json, numpy as np
from sklearn.linear_model import LogisticRegression
METH = ['hough', 'paper', 'bgdiff14', 'bgdiff24', 'otsu']
def fv(r):
    m = r['name'].split('/')[0]; hull = 1. if r['name'].endswith('hull') else 0.
    return [r['edge'], r['contrast'], r['fit'], r['bg'], r['inner'], r['frac'], np.sqrt(r['frac']), hull] + [1. if m == x else 0. for x in METH]
def load(d):
    R = json.load(open(d + '/feats.json')); return R
def evalsel(R, w, b, thr):
    out = []
    for n, rows, fi in R:
        if not rows: out.append(fi); continue
        p = 1 / (1 + np.exp(-(np.array([fv(r) for r in rows]) @ w + b)))
        i = p.argmax(); out.append(rows[i]['iou'] if p[i] >= thr else fi)
    a = np.array(out); return (a > .95).mean(), (a > .9).mean(), a.mean(), (a < .8).sum()
tr, te = load(os.environ.get('TRAIN', 'bench/syn')), load(os.environ.get('TEST', 'bench/syn2'))
X = np.array([fv(r) for _, rows, _ in tr for r in rows]); y = np.array([r['iou'] > .93 for _, rows, _ in tr for r in rows])
best = None
for C in (.1, 1, 10):
    clf = LogisticRegression(C=C, max_iter=3000).fit(X, y); w, b = clf.coef_[0], clf.intercept_[0]
    for thr in (.05, .15, .3):
        r = evalsel(tr, w, b, thr)
        if best is None or r[0] > best[0][0]: best = (r, C, thr, w, b)
r, C, thr, w, b = best
print('train', r, 'C', C, 'thr', thr); print('TEST (jamais vu)', evalsel(te, w, b, thr))
# baseline hand score on test
def hand(R):
    a = np.array([rows[0]['iou'] if rows else fi for n, rows, fi in R]); return (a > .95).mean(), (a > .9).mean(), a.mean()
print('poids a la main sur TEST', hand(te))
json.dump({'w': list(map(float, w)), 'b': float(b), 'thr': thr, 'feat': ['edge', 'contrast', 'fit', 'bg', 'inner', 'frac', 'sqrtfrac', 'hull'] + METH}, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'model.json'), 'w'), indent=1)
print(dict(zip(['edge', 'contrast', 'fit', 'bg', 'inner', 'frac', 'sqrtfrac', 'hull'] + METH, np.round(w, 2))), round(b, 2))
