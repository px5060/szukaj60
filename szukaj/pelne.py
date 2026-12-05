"""Odświeżenie puli SZUKAJ pełnym przeszukaniem (wszystkie kombinacje) z nowymi limitami; stałe numery P (stara pula na początku, nowe na końcu).
Użycie (w katalogu szukaj/): python3 pelne.py . t50|t60 x1x|xx1  → zapisuje pool_<t>_<cel>.json (z 'przed'); potem przytnij.py --zapisz"""
import sys, json, time, numpy as np
R, name, target = sys.argv[1:4]; sys.path.insert(0, R); sys.argv = ['search.py']   # R = katalog szukaj/
import search as SR
from engine import *
RULES, MIN_CYC = SR.RULES, SR.MIN_CYC
codes = SR.seed_codes(); al, step, trig = SR.specs(name)
X = np.array([al.index(c) for c in codes], np.int64); y = np.array([c[TARGET_POS[target]] == '1' for c in al], np.uint8)
STAB, SL = SR.tabs([s for _, s in step], al); TTAB, TL = SR.tabs(trig, al)
ser = np.array([t == 'SERIA' for t, _ in step])
A = np.array([(a, x) for a in range(len(step)) for x in (range(1, 6) if ser[a] else (1,))], np.int64); nb = len(trig)
t0 = time.time(); keep = []
for i in range(0, len(A), 400):
    a = A[i:i + 400]
    g = np.stack(np.meshgrid(np.arange(len(a)), np.arange(nb), np.arange(1, 8), indexing='ij'), -1).reshape(-1, 3)
    cfg = np.stack([a[g[:, 0], 0], g[:, 1], a[g[:, 0], 1], g[:, 2]], 1).astype(np.int64)
    OUT = np.zeros((len(cfg), 11), np.int64); run_cfg(STAB, SL, TTAB, TL, cfg, X, y, len(X), OUT)
    cyc = OUT[:, 1] + OUT[:, 2]; bu = OUT[:, 2]; lim = np.full(len(cfg), -1)
    for mc, mb in reversed(RULES):
        lim[cyc <= mc if mc is not None else cyc >= 0] = mb
    ok = (cyc >= MIN_CYC) & (bu <= lim)
    keep.append(np.concatenate([cfg[ok], cyc[ok, None], bu[ok, None]], 1))
K = np.concatenate(keep); cyc, bu = K[:, 4], K[:, 5]
o = np.lexsort((-cyc, bu / cyc)); K = K[o]          # najlepsze wg LOST/cykl, potem więcej cykli
print(f'{name} {target}: kody {len(codes)}, kombinacji {len(A) * nb * 7:,} w {time.time()-t0:.0f}s · spełnia {RULES}: {len(K):,}')
for lo, hi in [(100, 200), (201, 300), (301, 400), (401, 10**9)]:
    print(f'   cykle {lo}-{hi if hi < 10**8 else "…"}: {((K[:, 4] >= lo) & (K[:, 4] <= hi)).sum():,}')
models = [[step[r[0]][0][0], step[r[0]][1], int(r[2]), trig[r[1]], int(r[3])] for r in K]
pf = f'{R}/pool_{name}_{target}.json'; od = json.load(open(pf)); old = od['pool']; nr0 = od.get('nr') or list(range(1, len(old) + 1))
ks = {json.dumps(m, ensure_ascii=False) for m in old}; nowe = [m for m in models if json.dumps(m, ensure_ascii=False) not in ks]
top = max(nr0)
P = {'name': name, 'target': target, 'seedN': len(codes), 'rules': [list(r) for r in RULES], 'minCyc': MIN_CYC,
     'nr': nr0 + list(range(top + 1, top + 1 + len(nowe))), 'przed': {'n': len(old), 'max': top, 'seedN': od.get('seedN')}, 'pool': old + nowe}
json.dump(P, open(pf, 'w'), ensure_ascii=False, separators=(',', ':'))
print(f'   stara pula {len(old)} (do P{top}) — z nich spełnia nowe limity {len(models) - len(nowe)} · nowe P{top + 1}–P{top + len(nowe)} ({len(nowe)})')
