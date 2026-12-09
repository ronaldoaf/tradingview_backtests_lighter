"""EMA 9/15 + SMI (K7 D2 EMA2) -- video 'The Best 9 & 15 EMA Trading Strategy' (Trading Data).
Entrada: EMA9 cruza EMA15 (janela de W barras), SMI > sinal e subindo (espelhado p/ short),
pula se |SMI|>60 e perdendo inclinacao; gatilho = fechamento acima (abaixo) das duas EMAs.
Ordem na abertura seguinte. Stop = minima (maxima) do candle anterior ao candle-gatilho.
Saidas testadas: X=cruzamento contrario, E15=fechamento do lado errado da EMA15,
TR=trailing na minima/maxima do candle anterior, RR1/RR2=alvo fixo 1R/2R.
Stop/alvo resolvidos no high/low da propria barra (stop primeiro se ambos). Gap alem do stop -> fill na abertura.
Uso: python study_ema915smi.py xau us100 wti btc eth
"""
import sys, os, numpy as np, pandas as pd
from numba import njit
from tvlib import load_m1v, resample, D
from study_engulf_psar import CUSTO, FUND

def ema(x, n):
    return pd.Series(x).ewm(span=n, adjust=False).mean().to_numpy()

def smi(h, l, c, k=7, d=2, e=2):
    hh = pd.Series(h).rolling(k).max().to_numpy(); ll = pd.Series(l).rolling(k).min().to_numpy()
    rel = c - (hh + ll) / 2; dif = hh - ll
    a = ema(np.nan_to_num(ema(np.nan_to_num(rel), d)), d); b = ema(np.nan_to_num(ema(np.nan_to_num(dif), d)), d)
    s = np.where(b > 0, 200 * a / np.where(b > 0, b, 1), 0.0)
    return s, ema(s, e)

@njit(cache=True)
def run(o, h, l, c, e9, e15, s, sg, W, usesmi, mode, rr):
    n = len(c); out = []; pos = 0; stop = 0.0; tgt = 0.0; ent = 0.0; i0 = 0; lastx = -10**9; xd = 0
    for t in range(20, n - 1):
        # gestao da posicao aberta na barra t (entrou na abertura de alguma barra <= t)
        if pos != 0:
            ex = -1.0
            if pos == 1:
                if o[t] <= stop: ex = o[t]
                elif l[t] <= stop: ex = stop
                elif rr > 0 and h[t] >= tgt: ex = max(o[t], tgt)
            else:
                if o[t] >= stop: ex = o[t]
                elif h[t] >= stop: ex = stop
                elif rr > 0 and l[t] <= tgt: ex = min(o[t], tgt)
            if ex < 0:
                sx = False
                if mode == 0: sx = (e9[t] - e15[t]) * pos < 0
                elif mode == 1: sx = (c[t] - e15[t]) * pos < 0
                if sx: ex = o[t + 1]; 
                elif mode == 2:
                    if pos == 1: stop = max(stop, l[t])
                    else: stop = min(stop, h[t])
                if sx:
                    out.append((i0, t + 1, pos, ent, ex)); pos = 0
                    continue
            else:
                out.append((i0, t, pos, ent, ex)); pos = 0
        # sinal
        if (e9[t] - e15[t]) * (e9[t-1] - e15[t-1]) < 0 or (e9[t-1] == e15[t-1]):
            lastx = t; xd = 1 if e9[t] > e15[t] else -1
        if pos == 0 and t - lastx <= W and (e9[t] - e15[t]) * xd > 0:
            dd = xd
            if dd == 1: trig = c[t] > e9[t] and c[t] > e15[t] and e9[t] > e9[t-1] and e15[t] > e15[t-1]
            else: trig = c[t] < e9[t] and c[t] < e15[t] and e9[t] < e9[t-1] and e15[t] < e15[t-1]
            if trig and usesmi:
                sl1 = (s[t] - s[t-1]) * dd; sl2 = (s[t-1] - s[t-2]) * dd
                trig = (s[t] - sg[t]) * dd > 0 and sl1 > 0 and not (s[t] * dd > 60 and sl1 < sl2)
            if trig:
                st = l[t-1] if dd == 1 else h[t-1]
                e = o[t + 1]
                if (e - st) * dd > 0:
                    pos = dd; ent = e; stop = st; i0 = t + 1; lastx = -10**9
                    tgt = e + dd * rr * abs(e - st)
    return out

MODES = [('X', 0, 0.0), ('E15', 1, 0.0), ('TR', 2, 0.0), ('RR1', 3, 1.0), ('RR2', 3, 2.0)]

def main(names):
    rows = []
    for nm in names:
        m1 = load_m1v(nm)
        for tf in ['1min', '5min', '15min']:
            df = m1 if tf == '1min' else resample(m1, tf)
            o, h, l, c = [df[k].to_numpy(float) for k in ('open', 'high', 'low', 'close')]
            e9, e15 = ema(c, 9), ema(c, 15); s, sg = smi(h, l, c)
            idx = df.index; half = idx[len(idx) // 2]
            for W in (0, 3):
                for us in (1, 0):
                    for mn, md, rr in MODES:
                        tr = np.array(run(o, h, l, c, e9, e15, s, sg, W, us, md, rr))
                        if len(tr) == 0: continue
                        i0, i1, d, en, ex = tr.T
                        yrs = (idx[i1.astype(int)] - idx[i0.astype(int)]).total_seconds().to_numpy() / (365 * 86400)
                        g = d * (ex / en - 1); net = g - 2 * CUSTO[nm] - FUND[nm] / 100 * yrs * d
                        h1 = idx[i0.astype(int)] < half
                        pf = net[net > 0].sum() / max(-net[net < 0].sum(), 1e-12)
                        rows.append(dict(ativo=nm, tf=tf, W=W, smi=us, saida=mn, n=len(net),
                                         bruto_bp=g.mean() * 1e4, liq_bp=net.mean() * 1e4, pf=pf,
                                         win=(net > 0).mean(), tot_pct=net.sum() * 100,
                                         h1_bp=net[h1].mean() * 1e4, h2_bp=net[~h1].mean() * 1e4))
                        print(rows[-1], flush=True)
    r = pd.DataFrame(rows)
    r.to_csv(os.path.join(D, 'results', 'study_ema915smi_grid.csv'), index=False, float_format='%.4g')
    return r

if __name__ == '__main__':
    main(sys.argv[1:] or ['xau'])
