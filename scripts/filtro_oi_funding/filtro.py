"""Filtros de funding e OI nas 34 aprovadas, contra exclusoes aleatorias com a mesma taxa.
Na entrada de cada trade (t_in) olha so dados anteriores:
  fund_p  = percentil do ultimo funding liquidado na janela movel de 365 dias (min 30 dias), virado para o lado
            do trade (long: alto = paga muito; short: baixo = paga muito). 1 = o mais contra o trade.
  oi_p    = percentil da variacao de OI em 24h (Binance, 5m) na janela de 90 dias. 1 = maior salto.
  oi_dir  = percentil de (variacao OI 24h) x sinal(variacao preco 24h) x lado: alto = OI subindo a favor da
            multidao que esta do mesmo lado do trade (entrada tardia).
Filtros: pular quando o percentil > 0,8 ou > 0,9; combinado fund_p>0,8 e oi_p>0,8. 'Reduzir' = meia posicao.
Placebo: 2000 exclusoes aleatorias do mesmo numero de trades no mesmo periodo com dados.
uso: python filtro.py -> results/filtro_oi_funding/filtro.csv e filtro.txt"""
import os, pickle
import numpy as np, pandas as pd
D = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
O = os.path.join(D, 'results', 'filtro_oi_funding')
SYM = {'btc': 'BTCUSDT', 'eth': 'ETHUSDT', 'xau': 'XAUUSDT', 'wti': 'CLUSDT'}
rng = np.random.default_rng(7)


def roll_pct(s, win, minp):
    """percentil de cada ponto na janela movel anterior (inclui o proprio)."""
    return s.rolling(win, min_periods=minp).apply(lambda x: (x <= x[-1]).mean(), raw=True)


def feats(a):
    f = pd.read_parquet(os.path.join(O, f'fund_{SYM[a]}.parquet')).rate
    f.index = f.index.floor('min')
    fp = roll_pct(f, '365D', 30 * (3 if a in ('btc', 'eth') else 3))
    oi = pd.read_parquet(os.path.join(O, f'oi_{SYM[a]}.parquet')).oi.resample('1h').last().dropna()
    doi = oi.pct_change(24)
    return f, fp, oi, doi


def asof(s, t):
    """valor mais recente estritamente antes de cada t."""
    s = s.dropna()
    idx = s.index.searchsorted(t, side='left') - 1
    v = np.where(idx >= 0, s.values[np.clip(idx, 0, None)], np.nan)
    ok = (idx >= 0) & ((t - s.index[np.clip(idx, 0, None)]) < pd.Timedelta('2D'))
    return np.where(ok, v, np.nan)


def score(r):
    return np.log1p(r).sum()


rows = []
for a in ['xau', 'wti', 'btc', 'eth']:
    T = pickle.load(open(os.path.join(O, f'trades_{a}.pkl'), 'rb'))
    f, fp, oi, doi = feats(a)
    dpct = roll_pct(doi.dropna(), '90D', 24 * 20)
    for nm, x in T.items():
        tr = x['trades'].copy(); c = x['close']
        t = pd.DatetimeIndex(tr.t_in)
        d = np.sign(tr.d.values)
        fpv = asof(fp, t); tr['fund_p'] = np.where(d > 0, fpv, 1 - fpv)
        tr['oi_p'] = asof(dpct, t)
        px24 = asof(np.log(c).diff(int(pd.Timedelta('24h') / (c.index[1] - c.index[0])) or 1), t)
        dir_raw = asof(doi, t) * np.sign(px24) * d
        tr['oi_dir_raw'] = dir_raw
        for col, lim in [('fund_p', .8), ('fund_p', .9), ('oi_p', .8), ('oi_p', .9), ('oi_dir', .8), ('comb', .8)]:
            if col == 'oi_dir':
                v = tr.oi_dir_raw; ok = v.notna() & tr.oi_p.notna()
                thr = v[ok].quantile(lim) if ok.sum() else np.nan   # limiar no periodo (in-sample, so diagnostico)
                skip = (v > thr) & ok
            elif col == 'comb':
                ok = tr.fund_p.notna() & tr.oi_p.notna(); skip = ok & (tr.fund_p > lim) & (tr.oi_p > lim)
            else:
                ok = tr[col].notna(); skip = ok & (tr[col] > lim)
            sub = tr[ok]; k = int(skip.sum()); n = len(sub)
            if n < 10 or k == 0:
                rows.append(dict(ativo=a, nome=nm, filtro=f'{col}>{lim}', n=n, pulados=k)); continue
            r = sub.ret.values; sk = skip[ok].values
            base = score(r); filt = score(r[~sk]); half = score(np.where(sk, r / 2, r))
            pl = np.array([score(np.delete(r, rng.choice(n, k, replace=False))) for _ in range(2000)])
            rows.append(dict(ativo=a, nome=nm, filtro=f'{col}>{lim}', ini=sub.t_in.min().date(), n=n, pulados=k,
                             ret_med_pulados=r[sk].mean(), ret_med_mantidos=r[~sk].mean(),
                             log_base=base, log_filtro=filt, log_meia=half, ganho=filt - base,
                             placebo_med=np.median(pl) - base, p=(pl >= filt).mean()))
R = pd.DataFrame(rows)
R.to_csv(os.path.join(O, 'filtro.csv'), index=False, float_format='%.5f')
out = []
for flt, g in R.dropna(subset=['p']).groupby('filtro', sort=False):
    out.append(f"\n== {flt}: {len(g)} estrategias com dados ==")
    out.append(f"melhora vs sem filtro: {(g.ganho > 0).sum()}/{len(g)}; p<0,05 vs placebo: {(g.p < .05).sum()}; "
               f"p>0,95 (piora): {(g.p > .95).sum()}; p medio {g.p.mean():.2f}; "
               f"soma ganho log {g.ganho.sum():+.2f} (placebo {g.placebo_med.sum():+.2f})")
    for ativo, h in g.groupby('ativo'):
        out.append(f"  {ativo}: {len(h)} est, melhora {(h.ganho > 0).sum()}, p medio {h.p.mean():.2f}, "
                   f"trades {h.n.sum()} pulados {h.pulados.sum()}, ganho log {h.ganho.sum():+.2f} "
                   f"(placebo {h.placebo_med.sum():+.2f}), ret medio pulados {np.average(h.ret_med_pulados, weights=h.pulados):+.4f}"
                   f" vs mantidos {np.average(h.ret_med_mantidos, weights=h.n - h.pulados):+.4f}")
txt = '\n'.join(out); print(txt); open(os.path.join(O, 'filtro.txt'), 'w').write(txt + '\n')
