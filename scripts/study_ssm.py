"""Short Session Method (SSM) na abertura de NY.
Range = barra 5m 09:30-09:35 ET. Sinal: barra 5m FECHA acima da maxima e acima do Session VWAP (reinicia 09:30) -> long;
abaixo da minima e abaixo do VWAP -> short. Entrada no fechamento; stop no extremo oposto da barra de confirmacao;
alvo 0.5R; ambos fixos. Max 1 long + 1 short/dia; o 2o so depois do 1o fechar, em barra 5m posterior.
Execucao checada em 1m (se stop e alvo na mesma barra de 1m -> conta stop). Sem saida ate 16:00 ET -> sai no fechamento.
Mesma janela de NY nos 5 ativos. Custo Lighter 2 pernas (CUSTO, k = multiplicador de estresse)."""
import sys, numpy as np, pandas as pd
from tvlib import load_m1v, CUSTO

RR = 0.5

def sessions(name):
    m = load_m1v(name)
    m.index = m.index.tz_convert('America/New_York')
    hm = m.index.hour * 60 + m.index.minute
    m = m[(hm >= 570) & (hm < 960) & (m.index.dayofweek < 5)]
    for d, s in m.groupby(m.index.normalize()):
        if len(s) < 300: continue
        yield d, s

def day_trades(s):
    v = s.volume.values.astype(float); v = np.where(v > 0, v, 1.0)
    tp = (s.high.values + s.low.values + s.close.values) / 3
    vwap1 = np.cumsum(tp * v) / np.cumsum(v)
    b = s.resample('5min', label='left', closed='left').agg(
        {'open': 'first', 'high': 'max', 'low': 'min', 'close': 'last'}).dropna()
    b['vwap'] = pd.Series(vwap1, index=s.index).resample('5min', label='left', closed='left').last()
    if b.index[0].hour * 60 + b.index[0].minute != 570: return []
    H, L = b.high.iloc[0], b.low.iloc[0]
    hi1, lo1, cl1, t1 = s.high.values, s.low.values, s.close.values, s.index
    out, done, free_at = [], set(), None
    for i in range(1, len(b)):
        bt = b.index[i]; end = bt + pd.Timedelta('5min')
        if free_at is not None and bt < free_at: continue
        c, vw = b.close.iloc[i], b.vwap.iloc[i]
        side = 1 if (c > H and c > vw) else (-1 if (c < L and c < vw) else 0)
        if side == 0 or side in done: continue
        stop = b.low.iloc[i] if side == 1 else b.high.iloc[i]
        risk = (c - stop) * side
        if risk <= 0: continue
        tgt = c + side * RR * risk
        j0 = np.searchsorted(t1, end)
        px, ex_t, res = cl1[-1], t1[-1], 'eod'
        for j in range(j0, len(cl1)):
            hs = lo1[j] <= stop if side == 1 else hi1[j] >= stop
            ht = hi1[j] >= tgt if side == 1 else lo1[j] <= tgt
            if hs: px, ex_t, res = stop, t1[j], 'stop'; break
            if ht: px, ex_t, res = tgt, t1[j], 'alvo'; break
        out.append(dict(t=end, side=side, entry=c, stop=stop, tgt=tgt, exit=px, res=res,
                        risk_bp=risk / c * 1e4, raw=side * (px / c - 1), mins=(ex_t - end).total_seconds() / 60 + 1))
        done.add(side); free_at = ex_t + pd.Timedelta('1min')
        if len(done) == 2: break
    return out

def stats(t, name, lab, k):
    c = 2 * CUSTO[name] * k
    r = t.raw - c; rR = r / (t.risk_bp / 1e4)
    yrs = max((t.t.iloc[-1] - t.t.iloc[0]).days / 365.25, 0.1)
    eq = rR.cumsum()
    return dict(ativo=name, per=lab, custo_x=k, n=len(t), hit=round((t.res == 'alvo').mean(), 3),
                hit_liq=round((r > 0).mean(), 3), risco_bp=round(t.risk_bp.median(), 1),
                R_bruto=round((t.raw / (t.risk_bp / 1e4)).mean(), 3), R_liq=round(rR.mean(), 3),
                R_ano=round(rR.sum() / yrs, 1), ddR=round((eq - eq.cummax()).min(), 1),
                ret1x_ano_pct=round(r.sum() * 100 / yrs, 1), min_med=round(t.mins.median(), 0))

if __name__ == '__main__':
    rows = []
    for name in (sys.argv[1:] or ['xau', 'us100', 'wti', 'btc', 'eth']):
        t = pd.DataFrame(sum((day_trades(s) for _, s in sessions(name)), []))
        t.to_csv(f'../results/ssm_{name}_trades.csv', index=False)
        n = len(t); parts = [('ALL', t), ('T1', t.iloc[:n // 3]), ('T2', t.iloc[n // 3:2 * n // 3]), ('T3', t.iloc[2 * n // 3:]),
                             ('ult12m', t[t.t >= t.t.iloc[-1] - pd.Timedelta('365D')])]
        for lab, p in parts:
            for k in ([0, 1, 2] if lab == 'ALL' else [1]):
                rows.append(stats(p, name, lab, k))
        print(pd.DataFrame(rows[-7:]).to_string(index=False), flush=True)
    pd.DataFrame(rows).to_csv('../results/ssm_resumo.csv', index=False)
