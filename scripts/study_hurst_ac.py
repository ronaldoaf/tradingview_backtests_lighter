"""Hurst + Autocorrelacao + ATR (IQ Capital, video "This Guy QUIT His Job for PROP TRADING").

Os indicadores originais ("Trader MATH Hurst/Autocorrelation Adapted [IQ Capital]") sao
PROTECTED no TradingView: o codigo nao e visivel. Usamos implementacoes padrao:
  - Hurst: metodo da variancia agregada nos log-retornos da janela N (escalas k=1,2,4,8):
    var(soma de k retornos) ~ k^(2H)  -> H = inclinacao/2 da regressao log-log.
  - Autocorrelacao: correlacao lag-1 dos log-retornos na janela N.
  - ATR(14) Wilder.
Regras:
  tendencia: H > 0.55 e AC > 0 -> entra no sentido do retorno das ultimas M barras
  reversao : H < 0.45 e AC < 0 -> entra CONTRA o retorno das ultimas M barras
  Sinal no fechamento, entrada na abertura da barra seguinte. SL = a*ATR, TP = b*ATR,
  saida por tempo apos HOLD barras. Stop/alvo resolvidos no M1, stop primeiro no empate.
Custo: CUSTO (spread Lighter) por perna + funding pro-rata (long paga, short recebe).
Controle: mesmas quantidades, entradas em barras sorteadas com MESMO lado, MESMO SL/TP (em %)
e MESMO limite de tempo. Treino = 60% inicial, validacao = 40% final.
uso: python study_hurst_ac.py [xau us100 wti btc eth]
"""
import os, sys, itertools
import numpy as np, pandas as pd
from numba import njit
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tvlib as T

TFS = ['15min', '1h', '4h']
NS = [50, 100, 200]
MODES = ['trend', 'rev']
SLTP = [(1.0, 2.0), (1.5, 3.0), (1.0, 1.0), (2.0, 2.0)]
M = 10
HOLD = 48
NSIM = 200
TRAIN = 0.6


def hurst_ac(c, N):
    r = pd.Series(np.log(c)).diff()
    ks = np.array([1, 2, 4, 8])
    lv = []
    for k in ks:
        rk = r.rolling(k).sum()
        # variancia de somas sobrepostas de k retornos na janela N
        lv.append(np.log(rk.rolling(N).var().to_numpy()))
    lv = np.vstack(lv); x = np.log(ks); x = x - x.mean()
    slope = (x[:, None] * (lv - lv.mean(0))).sum(0) / (x ** 2).sum()
    H = slope / 2
    ac = r.rolling(N).corr(r.shift(1)).to_numpy()
    return H, ac


@njit(cache=True)
def touch(mo, mh, ml, a, b, side, slp, tpp):
    for m in range(a, b):
        if side > 0:
            if mo[m] <= slp: return m, mo[m]
            if mo[m] >= tpp: return m, mo[m]
            if ml[m] <= slp: return m, slp
            if mh[m] >= tpp: return m, tpp
        else:
            if mo[m] >= slp: return m, mo[m]
            if mo[m] <= tpp: return m, mo[m]
            if mh[m] >= slp: return m, slp
            if ml[m] <= tpp: return m, tpp
    return -1, 0.0


@njit(cache=True)
def run(bo, b2m, mo, mh, ml, mmin, sig, slpct, tppct, hold):
    n = len(bo); out = np.zeros((n, 6)); k = 0; i = 0
    while i < n - hold - 2:
        if sig[i] == 0:
            i += 1; continue
        j0 = i + 1; side = sig[i]; ent = bo[j0]
        slp = ent * (1 - side * slpct[i]); tpp = ent * (1 + side * tppct[i])
        jx = j0 + hold
        m, px = touch(mo, mh, ml, b2m[j0], b2m[jx], side, slp, tpp)
        if m < 0:
            m = b2m[jx]; px = bo[jx]
        out[k, 0] = j0; out[k, 1] = side; out[k, 2] = px / ent - 1
        out[k, 3] = (mmin[m] - mmin[b2m[j0]]) / (365.0 * 1440.0)
        out[k, 4] = slpct[i]; out[k, 5] = tppct[i]; k += 1
        jb = j0
        while jb < n - 1 and b2m[jb + 1] <= m: jb += 1
        i = jb + 1
    return out[:k]


@njit(cache=True)
def ctl(bo, b2m, mo, mh, ml, mmin, starts, sides, sls, tps, hold, cst, fund):
    nsim, ntr = starts.shape; res = np.zeros(nsim)
    for s in range(nsim):
        acc = 0.0
        for k in range(ntr):
            j0 = starts[s, k]; side = sides[k]; ent = bo[j0]
            slp = ent * (1 - side * sls[k]); tpp = ent * (1 + side * tps[k])
            m, px = touch(mo, mh, ml, b2m[j0], b2m[j0 + hold], side, slp, tpp)
            if m < 0:
                m = b2m[j0 + hold]; px = bo[j0 + hold]
            yrs = (mmin[m] - mmin[b2m[j0]]) / (365.0 * 1440.0)
            acc += side * (px / ent - 1) - 2 * cst - fund * yrs * side
        res[s] = acc
    return res


def evaluate(tr, name, ctx, lo, hi, rng):
    bo, b2m, mo, mh, ml, mmin = ctx
    t = tr[(tr[:, 0] >= lo) & (tr[:, 0] < hi)]
    if len(t) < 20: return None
    cst = T.CUSTO[name]; fund = T.FUND[name] / 100
    ret = t[:, 1] * t[:, 2] - 2 * cst - fund * t[:, 3] * t[:, 1]
    starts = rng.integers(lo, hi - HOLD - 2, size=(NSIM, len(t)))
    c = ctl(bo, b2m, mo, mh, ml, mmin, starts, t[:, 1], t[:, 4], t[:, 5], HOLD, cst, fund)
    eq = np.cumsum(ret)
    return dict(n=len(t), bp=1e4 * ret.mean(), tot=100 * ret.sum(), win=(ret > 0).mean(),
                dd=100 * (eq - np.maximum.accumulate(eq)).min(),
                ctl_tot=100 * c.mean(), p_ctl=float((c >= ret.sum()).mean()),
                longs=float((t[:, 1] > 0).mean()))


def study(name):
    m1 = T.load_m1v(name)
    mo, mh, ml = (m1[c].to_numpy(float) for c in ('open', 'high', 'low'))
    mmin = (m1.index.as_unit('s').asi8 // 60).astype(np.float64)
    rows = []
    for tf in TFS:
        df = T.resample(m1, tf)
        bo = df.open.to_numpy(float); c = df.close.to_numpy(float)
        b2m = m1.index.searchsorted(df.index).astype(np.int64)
        b2m = np.append(b2m, len(m1) - 1)[:len(df)]
        atr = T.atr_rma(df.high.to_numpy(float), df.low.to_numpy(float), c, 14) / c
        mom = np.sign(c - np.roll(c, M)); mom[:M] = 0
        ctx = (bo, b2m, mo, mh, ml, mmin)
        n = len(df); cut = int(n * TRAIN)
        for N in NS:
            H, ac = hurst_ac(c, N)
            for mode, (a, b) in itertools.product(MODES, SLTP):
                if mode == 'trend':
                    sig = np.where((H > 0.55) & (ac > 0), mom, 0)
                else:
                    sig = np.where((H < 0.45) & (ac < 0), -mom, 0)
                sig = np.nan_to_num(sig).astype(np.int64)
                tr = run(bo, b2m, mo, mh, ml, mmin, sig, a * atr, b * atr, HOLD)
                for per, lo, hi in [('treino', 0, cut), ('valid', cut, n)]:
                    rng = np.random.default_rng(7)
                    e = evaluate(tr, name, ctx, lo, hi, rng)
                    if e: rows.append(dict(ativo=name, tf=tf, N=N, modo=mode, sl=a, tp=b, per=per, **e))
        print(name, tf, 'ok', flush=True)
    return rows


if __name__ == '__main__':
    out = os.path.join(T.D, 'results')
    allr = []
    for a in (sys.argv[1:] or ['xau', 'us100', 'wti', 'btc', 'eth']):
        allr += study(a)
        pd.DataFrame(allr).round(3).to_csv(os.path.join(out, 'hurst_ac_grid.csv'), index=False)
