"""Roda as 34 aprovadas (results/study_veredito.csv, carteira=True) no periodo todo e salva os trades.
uso: python trades.py ativo  -> results/filtro_oi_funding/trades_<ativo>.pkl"""
import os, sys, pickle
import pandas as pd
D = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(D, 'scripts'))
import study_veredito as V, tvlib as T
from study_tvlote6 import M1

a = sys.argv[1]
R = pd.read_csv(os.path.join(D, 'results', 'study_veredito.csv'))
R = R[R.carteira & (R.ativo == a)]
want = {(r.lote, r.est, r.tf, r.cfg): r.nome for r in R.itertuples()}
cs = [c for c in V.ensure_aprov(V.cells()) if c[2] == a and (c[0], c[1], c[3], str(c[4])) in want]
m1 = T.load_m1v(a); mm = M1(m1); cache = {}; out = {}
for lote, est, _, tf, kw, fn in cs:
    nm = want[(lote, est, tf, str(kw))]
    if nm in out: continue
    full = cache.setdefault(tf, T.resample(m1, tf))
    o, tr = V.quiet(fn, a, full, mm, m1)
    out[nm] = dict(tf=tf, trades=tr, close=full.close)
    print(nm, len(tr), list(tr.columns), flush=True)
os.makedirs(os.path.join(D, 'results', 'filtro_oi_funding'), exist_ok=True)
pickle.dump(out, open(os.path.join(D, 'results', 'filtro_oi_funding', f'trades_{a}.pkl'), 'wb'))
