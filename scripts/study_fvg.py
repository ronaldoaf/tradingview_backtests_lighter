"""Fair Value Gap (FVG): reteste do primeiro toque, SL alem da borda oposta, TP em R fixo.

Regras (configuracao "vencedora" do material recebido):
  - FVG de alta no candle i: low[i] > high[i-2]; zona [high[i-2], low[i]]. Baixa: high[i] < low[i-2].
  - Tamanho minimo do gap: gap >= kgap * ATR(14) do timeframe.
  - Filtro Fibonacci (desconto/premio): na janela das ultimas FIBN barras (a "pernada"), o meio do
    FVG de alta tem de estar abaixo de 50% do range; o de baixa, acima.
  - Filtro de tendencia (opcional): alta so com close > EMA200, baixa so com close < EMA200.
  - So o primeiro toque: primeira barra depois do FVG que encosta na zona. Se fecha dentro/a favor,
    entra; se fecha alem da borda oposta, o FVG e descartado. Zona expira depois de MAXAGE barras.
  - Entrada na abertura da barra seguinte ao fechamento do toque (convencao do repo).
  - SL 0,1 ATR alem da borda oposta do FVG (sem folga o risco chega a ~0 e o R explode), TP = entrada + RR * risco. Resolvidos no M1, stop primeiro.
  - Uma posicao por vez por ativo.
Custos: spread/perna CUSTO e funding FUND da Lighter (study_engulf_psar.py).
Medida principal em R liquido por trade (custo convertido em R). Equity com 1% de risco por trade.
Controle: para cada trade, 20 entradas aleatorias com o mesmo lado, mesmo risco % e mesmo RR.
"""
import os
import sys
import itertools
import numpy as np
import pandas as pd
from numba import njit

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tvlib as tv
from study_engulf_psar import CUSTO, FUND

ATIVOS = ['xau', 'us100', 'wti', 'btc', 'eth']
TFS = {'15m': '15min', '1h': '1h', '4h': '4h'}
FIBN = 50
MAXAGE = 200
SLBUF = 0.1  # SL 'logo alem' da borda: 0,1 ATR
NSIM = 20
OUT = os.path.join(tv.D, 'results')


@njit(cache=True)
def candidatos(o, h, l, c, atr, ema, kgap, fib, trend, fibn, maxage, SLBUF):
    n = len(c)
    J = []; S = []; SL = []
    for i in range(max(2, fibn), n - 2):
        for side in (1, -1):
            if side == 1:
                if not (l[i] > h[i - 2]): continue
                bot = h[i - 2]; top = l[i]
            else:
                if not (h[i] < l[i - 2]): continue
                bot = h[i]; top = l[i - 2]
            if top - bot < kgap * atr[i]: continue
            if fib:
                hi = h[i - fibn + 1]; lo = l[i - fibn + 1]
                for k in range(i - fibn + 1, i + 1):
                    hi = max(hi, h[k]); lo = min(lo, l[k])
                mid = 0.5 * (top + bot); eq = lo + 0.5 * (hi - lo)
                if side == 1 and not (mid < eq): continue
                if side == -1 and not (mid > eq): continue
            if trend:
                if side == 1 and not (c[i] > ema[i]): continue
                if side == -1 and not (c[i] < ema[i]): continue
            for j in range(i + 1, min(i + 1 + maxage, n - 1)):
                if side == 1 and l[j] <= top:
                    if c[j] >= bot:
                        J.append(j + 1); S.append(1); SL.append(bot - SLBUF * atr[i])
                    break
                if side == -1 and h[j] >= bot:
                    if c[j] <= top:
                        J.append(j + 1); S.append(-1); SL.append(top + SLBUF * atr[i])
                    break
    return J, S, SL


@njit(cache=True)
def resolve(mo, mh, ml, a, side, ent, slp, tpp, mmax):
    """primeiro minuto a partir de a que toca stop/alvo; abertura testada antes. stop primeiro."""
    end = min(a + mmax, len(mo))
    for m in range(a, end):
        if side == 1:
            if mo[m] <= slp: return m, mo[m]
            if mo[m] >= tpp: return m, mo[m]
            if ml[m] <= slp: return m, slp
            if mh[m] >= tpp: return m, tpp
        else:
            if mo[m] >= slp: return m, mo[m]
            if mo[m] <= tpp: return m, mo[m]
            if mh[m] >= slp: return m, slp
            if ml[m] <= tpp: return m, tpp
    m = end - 1
    return m, mo[m]


@njit(cache=True)
def executa(o, b2m, mo, mh, ml, J, S, SLv, rr, mmax):
    n = len(J)
    out = np.full((n, 6), np.nan)  # j, side, ent, sl, m_out, px
    last_m = -1; k = 0
    order = np.argsort(J, kind='mergesort')
    for q in order:
        j = J[q]; side = S[q]
        a = b2m[j]
        if a <= last_m: continue
        ent = o[j]; slp = SLv[q]
        risk = side * (ent - slp)
        if risk <= 0 or ent <= 1.0 or slp <= 0: continue
        tpp = ent + side * rr * risk
        m, px = resolve(mo, mh, ml, a, side, ent, slp, tpp, mmax)
        out[k, 0] = j; out[k, 1] = side; out[k, 2] = ent; out[k, 3] = slp; out[k, 4] = m; out[k, 5] = px
        last_m = m; k += 1
    return out[:k]


@njit(cache=True)
def controle(o, b2m, mo, mh, ml, mmin, sides, riskp, rr, nsim, seed, mmax, cst, fund):
    np.random.seed(seed)
    n = len(o); res = np.zeros(nsim)
    for s in range(nsim):
        acc = 0.0
        for k in range(len(sides)):
            j = np.random.randint(1, n - 10)
            while o[j] <= 1.0:
                j = np.random.randint(1, n - 10)
            side = sides[k]; ent = o[j]; slp = ent * (1 - side * riskp[k])
            tpp = ent + side * rr * ent * riskp[k]
            a = b2m[j]
            m, px = resolve(mo, mh, ml, a, side, ent, slp, tpp, mmax)
            yrs = (mmin[m] - mmin[a]) / (365.0 * 1440.0)
            acc += (side * (px / ent - 1) - 2 * cst - fund * yrs * side) / riskp[k]
        res[s] = acc / len(sides)
    return res


def metricas(t, yrs_tot):
    r = t.R.to_numpy()
    if len(r) == 0:
        return dict(trades=0)
    gp = r[r > 0].sum(); gl = -r[r < 0].sum()
    eq = np.cumprod(1 + 0.01 * r)
    return dict(trades=len(r), por_ano=len(r) / yrs_tot, win=(r > 0).mean(), R_bruto=t.Rb.mean(),
                R=r.mean(), PF=gp / gl if gl > 0 else np.inf, risco_bp=1e4 * t.riskp.median(),
                custo_R=(t.Rb - t.R).mean(), cagr1=eq[-1] ** (1 / yrs_tot) - 1,
                dd1=(eq / np.maximum.accumulate(eq) - 1).min())


def roda(name, m1, df, kgap, fib, trend, rr, mult=1.0, seed=7, ctl=True):
    o = df.open.to_numpy(float); h = df.high.to_numpy(float); l = df.low.to_numpy(float)
    c = df.close.to_numpy(float)
    atr = tv.atr_rma(h, l, c, 14)
    ema = df.close.ewm(span=200, adjust=False).mean().to_numpy()
    J, S, SL = candidatos(o, h, l, c, atr, ema, kgap, fib, trend, FIBN, MAXAGE, SLBUF)
    if len(J) == 0:
        return None, None
    b2m = m1.index.searchsorted(df.index).astype(np.int64)
    mo = m1.open.to_numpy(float); mh = m1.high.to_numpy(float); ml = m1.low.to_numpy(float)
    bar_min = int((df.index[1] - df.index[0]).total_seconds() // 60)
    mmax = MAXAGE * bar_min * 3
    tr = executa(o, b2m, mo, mh, ml, np.array(J, np.int64), np.array(S, np.int64),
                 np.array(SL, float), float(rr), mmax)
    if len(tr) == 0:
        return None, None
    mi = m1.index
    t = pd.DataFrame(tr, columns=['j', 'side', 'ent', 'sl', 'm', 'px'])
    t['t_in'] = df.index[t.j.astype(int)]; t['t_out'] = mi[t.m.astype(int)]
    t['riskp'] = t.side * (t.ent - t.sl) / t.ent
    yrs = (t.t_out - t.t_in).dt.total_seconds() / (365 * 86400)
    cst = CUSTO[name] * mult; fund = FUND[name] / 100
    t['bruto'] = t.side * (t.px / t.ent - 1)
    t['ret'] = t.bruto - 2 * cst - fund * yrs * t.side
    t['Rb'] = t.bruto / t.riskp; t['R'] = t.ret / t.riskp
    yt = (df.index[-1] - df.index[0]).total_seconds() / (365 * 86400)
    res = metricas(t, yt)
    if ctl and len(t) >= 10:
        mmin = (mi.as_unit('s').asi8 // 60).astype(np.float64)
        cr = controle(o, b2m, mo, mh, ml, mmin, t.side.to_numpy(np.int64), t.riskp.to_numpy(float),
                      float(rr), NSIM, seed, mmax, cst, fund)
        res['ctl_R'] = cr.mean()
        se = t.R.std(ddof=1) / np.sqrt(len(t))
        res['t'] = (t.R.mean() - cr.mean()) / np.sqrt(se ** 2 + cr.var(ddof=1))
    # tercos
    ed = np.array_split(np.arange(len(t)), 3)
    cuts = [df.index[0] + (df.index[-1] - df.index[0]) * k / 3 for k in range(4)]
    for k in range(3):
        s = t[(t.t_in >= cuts[k]) & (t.t_in < cuts[k + 1])]
        res[f'R_t{k + 1}'] = s.R.mean() if len(s) else np.nan
    return res, t


def main():
    grid = []
    for name in ATIVOS:
        m1 = tv.load_m1v(name)
        print(f'== {name}: {m1.index[0]:%Y-%m-%d} -> {m1.index[-1]:%Y-%m-%d}', flush=True)
        for tfk, tf in TFS.items():
            df = tv.resample(m1, tf)
            for kgap, fib, trend, rr in itertools.product([0.0, 0.5], [0, 1], [0, 1], [2.0, 3.0]):
                r, t = roda(name, m1, df, kgap, fib, trend, rr)
                if r is None: continue
                r.update(ativo=name, tf=tfk, kgap=kgap, fib=fib, trend=trend, rr=rr)
                if kgap == 0.5 and fib == 1 and trend == 0:
                    r2, _ = roda(name, m1, df, kgap, fib, trend, rr, mult=2.0, ctl=False)
                    r['R_spread2x'] = r2['R']
                    if tfk == '1h' and rr == 3.0:
                        t.to_csv(os.path.join(OUT, f'study_fvg_{name}_trades.csv'), index=False)
                grid.append(r)
                print(f"  {tfk:>3} gap{kgap} fib{fib} tend{trend} rr{rr:.0f}: {r['trades']:5d} tr "
                      f"win {r['win']:.0%} Rbr {r['R_bruto']:+.3f} R {r['R']:+.3f} PF {r['PF']:.2f} "
                      f"risco {r['risco_bp']:.0f}bp ctl {r.get('ctl_R', np.nan):+.3f} t {r.get('t', np.nan):+.2f} "
                      f"tercos {r['R_t1']:+.2f}/{r['R_t2']:+.2f}/{r['R_t3']:+.2f}", flush=True)
    g = pd.DataFrame(grid)
    g.to_csv(os.path.join(OUT, 'study_fvg_grid.csv'), index=False)


if __name__ == '__main__':
    main()
