"""Casos de paridade do Vortex Breakout (XAU 1h) para o modo sombra do paper (test/vortex.test.js).

Regra congelada: tf 1h, zona zk=0.5 (close > SMA20 + 0.5*sd pop 20) e VI+ > VI- (Vortex 14),
fractal k=2, pullback P=2 candles contrarios desde o swing, ordem stop no swing, SL no swing
oposto, trailing de 1/3 da distancia do SL com step de 1/5, sem alvo. Ver docs/VORTEX_BREAKOUT.md.

Exporta, de fatias reais do ouro, as barras de 1h, os minutos e os trades que study_vortex.run_cfg
produz, mais os niveis de ordem por barra (setups), para o JS reproduzir bit a bit.
uso: python export_vortex_cases.py [saida.json]
"""
import json, os, sys
import numpy as np, pandas as pd
D = os.environ.get('EDGE_ROOT') or os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(D, 'scripts'))
import tvlib as T
import study_vortex as V

KEY = ('1h', 0.5, 2, 2, 'trail')
FATIAS = [('2018-04-01', '2018-05-15'), ('2020-02-20', '2020-04-05'),
          ('2023-01-15', '2023-03-01'), ('2026-08-20', '2026-10-04')]


def nan2none(a):
    return [None if (x != x) else float(x) for x in a]


def main(out):
    m1 = T.load_m1v('xau')
    tf, zk, k, P, _ = KEY
    casos = []
    for a, b in FATIAS:
        m = m1[(m1.index >= a) & (m1.index < b)]
        df = T.resample(m, tf)
        o, h, l, c = (df[x].to_numpy(float) for x in ('open', 'high', 'low', 'close'))
        bas = T.sma(c, 20); sg = T.stdev_pop(c, 20); vp, vm = V.vortex(h, l, c)
        bull = (c > bas + zk * sg) & (vp > vm); bear = (c < bas - zk * sg) & (vp < vm)
        bl, bs, bid, sl_, ss, sid = V.setups(o, h, l, c, bull, bear, k, P)
        tr = V.run_cfg(m, 'xau', KEY)
        b2m = np.append(m.index.searchsorted(df.index), len(m)).astype(np.int64)
        casos.append(dict(
            de=a, ate=b,
            bars=dict(t=[int(x.value // 10**6) for x in df.index], o=o.tolist(), h=h.tolist(), l=l.tolist(), c=c.tolist()),
            setups=dict(buy=nan2none(bl), buy_sl=nan2none(bs), buy_id=bid.tolist(),
                        sell=nan2none(sl_), sell_sl=nan2none(ss), sell_id=sid.tolist()),
            b2m=[int(x) for x in b2m],
            m1=dict(t=[int(x.value // 10**6) for x in m.index], o=m.open.tolist(), h=m.high.tolist(), l=m.low.tolist()),
            trades=[dict(side=int(r.side), entry=float(r.entry), exit=float(r['exit']),
                         t_in=int(r.t_in.value // 10**6), t_out=int(r.t_out.value // 10**6)) for _, r in tr.iterrows()]))
        print(f'{a} -> {b}: {len(df)} barras, {len(m)} minutos, {len(tr)} trades', flush=True)
    with open(out, 'w', encoding='utf-8') as f:
        json.dump(dict(regra=dict(tf=tf, zk=zk, k=k, P=P, vortex=14, bb=20, trail=1/3, step=1/5, sym='xau'), casos=casos), f)
    print('ok ->', out, round(os.path.getsize(out) / 1e6, 1), 'MB')


if __name__ == '__main__':
    main(sys.argv[1] if len(sys.argv) > 1 else os.path.join(D, 'results', 'vortex_cases.json'))
