"""Vortex Breakout (Trader DNA, video cd1C9TuK99c): 5 Bollinger (20; 0.1..0.5) + Vortex,
pullback e ordem stop no ultimo swing.

Formalizacao (as escolhas que o video deixa abertas):
  - Zona de Bollinger: base = SMA20, sigma = desvio populacional 20. Tendencia de alta valida
    no fechamento da barra b: close > base + zk*sigma  E  VI+ > VI- (Vortex 14).
    zk = 0.1 (acima da banda interna) ou 0.5 (acima da zona inteira). Baixa e o espelho.
  - Swing: fractal (pivo) com k barras de cada lado, confirmado k barras depois.
  - Pullback ("recuo claro, nao um candle so"): desde o ultimo swing high confirmado ha pelo menos
    P candles de baixa (close < open), e o close atual esta abaixo do swing high.
  - Ordem: buy stop no swing high, valida durante a barra b+1 se a tendencia segue valida e o
    pullback existe no fechamento de b. Cada swing so gera uma entrada. Preenchimento no M1 a
    max(nivel, abertura do minuto) (gap = slippage).
  - SL estrutural: ultimo swing low confirmado (abaixo da entrada). Saidas testadas:
      trail : SL estrutural + trailing de 1/3 da distancia do SL, step 1/5 do trailing (alt. 1)
      rr3   : SL estrutural + alvo 3R, sem trailing (alt. 2, 1:3)
      rr3t  : SL + alvo 3R + trailing 1/3 e step 1/5 (exemplo do ouro M5 do video)
  - Stop/alvo/trailing resolvidos no M1; no mesmo minuto o stop vem primeiro e o trailing so se
    move depois da checagem (conservador). Uma posicao por vez, long e short.
  - Custo: CUSTO[ativo] por perna + funding FUND[ativo] pro-rata (study_engulf_psar).

Uso: python study_vortex.py xau us100 wti btc eth
"""
import os, sys, time
import numpy as np, pandas as pd
from numba import njit
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from tvlib import load_m1v, resample, sma, stdev_pop, D
from study_engulf_psar import CUSTO, FUND

OOS = pd.Timestamp('2024-01-01', tz='UTC')
TFS = ['5min', '15min', '1h']
EXITS = {'trail': (0.0, 1 / 3), 'rr3': (3.0, 0.0), 'rr3t': (3.0, 1 / 3)}


def vortex(h, l, c, n=14):
    pc = np.r_[np.nan, c[:-1]]; ph = np.r_[np.nan, h[:-1]]; pl = np.r_[np.nan, l[:-1]]
    tr = np.maximum(h - l, np.maximum(np.abs(h - pc), np.abs(l - pc)))
    s = lambda x: pd.Series(x).rolling(n).sum().to_numpy()
    st = s(tr)
    return s(np.abs(h - pl)) / st, s(np.abs(l - ph)) / st


@njit(cache=True)
def setups(o, h, l, c, bull, bear, k, P):
    """Para cada barra b, a ordem (nivel, sl, id do swing) valida durante b+1."""
    n = len(c)
    bl = np.full(n, np.nan); bs = np.full(n, np.nan); bid = np.full(n, -1)
    sl_ = np.full(n, np.nan); ss = np.full(n, np.nan); sid = np.full(n, -1)
    sh = np.nan; shi = -1; swl = np.nan; swli = -1
    for b in range(2 * k, n):
        p = b - k
        isH = True; isL = True
        for j in range(p - k, p + k + 1):
            if j != p:
                if h[j] >= h[p]: isH = False
                if l[j] <= l[p]: isL = False
        if isH: sh = h[p]; shi = p
        if isL: swl = l[p]; swli = p
        if bull[b] and shi >= 0 and swli >= 0 and c[b] < sh and swl < c[b]:
            nb = 0
            for j in range(shi + 1, b + 1):
                if c[j] < o[j]: nb += 1
            if nb >= P:
                bl[b] = sh; bs[b] = swl; bid[b] = shi
        if bear[b] and shi >= 0 and swli >= 0 and c[b] > swl and sh > c[b]:
            nb = 0
            for j in range(swli + 1, b + 1):
                if c[j] > o[j]: nb += 1
            if nb >= P:
                sl_[b] = swl; ss[b] = sh; sid[b] = swli
    return bl, bs, bid, sl_, ss, sid


@njit(cache=True)
def run(mt, mo, mh, ml, mb, bl, bs, bid, sl_, ss, sid, rr, trf, force_side, force_at):
    """mb[i] = indice da barra TF do minuto i. Ordem da barra b-1 vale no minuto da barra b.
    force_* (controle aleatorio): se force_side != 0, ignora os setups e entra a mercado
    nos minutos force_at com a mesma distancia de SL relativa."""
    n = len(mo)
    out = np.zeros((n // 50 + 1000, 6))
    nt = 0
    pos = 0; ent = 0.0; sl = 0.0; tp = 0.0; ts = 0.0; t0 = 0
    usedL = -1; usedS = -1
    for i in range(n):
        b = mb[i]
        if pos == 0:
            if b < 1: continue
            q = b - 1
            if not np.isnan(bl[q]) and bid[q] != usedL and mh[i] >= bl[q]:
                ent = max(bl[q], mo[i]); sl = bs[q]
                if sl < ent:
                    pos = 1; usedL = bid[q]; t0 = i
            if pos == 0 and not np.isnan(sl_[q]) and sid[q] != usedS and ml[i] <= sl_[q]:
                ent = min(sl_[q], mo[i]); sl = ss[q]
                if sl > ent:
                    pos = -1; usedS = sid[q]; t0 = i
            if pos != 0:
                d = abs(ent - sl)
                tp = ent + pos * rr * d if rr > 0 else np.nan
                ts = trf * d
                # o proprio minuto de entrada: checa stop com o low/high restante (conservador)
        if pos == 1:
            ex = np.nan
            if ml[i] <= sl: ex = min(sl, mo[i]) if i > t0 else sl
            elif not np.isnan(tp) and mh[i] >= tp: ex = max(tp, mo[i]) if i > t0 else tp
            if not np.isnan(ex):
                out[nt, 0] = mt[t0]; out[nt, 1] = mt[i]; out[nt, 2] = 1; out[nt, 3] = ent; out[nt, 4] = ex
                out[nt, 5] = abs(ent - sl) / ent; nt += 1; pos = 0
            elif ts > 0 and mh[i] - ent > ts and mh[i] - ts > sl + ts / 5:
                sl = mh[i] - ts
        elif pos == -1:
            ex = np.nan
            if mh[i] >= sl: ex = max(sl, mo[i]) if i > t0 else sl
            elif not np.isnan(tp) and ml[i] <= tp: ex = min(tp, mo[i]) if i > t0 else tp
            if not np.isnan(ex):
                out[nt, 0] = mt[t0]; out[nt, 1] = mt[i]; out[nt, 2] = -1; out[nt, 3] = ent; out[nt, 4] = ex
                out[nt, 5] = abs(ent - sl) / ent; nt += 1; pos = 0
            elif ts > 0 and ent - ml[i] > ts and ml[i] + ts < sl - ts / 5:
                sl = ml[i] + ts
    return out[:nt]


def book(arr, name):
    t = pd.DataFrame(arr, columns=['t_in', 't_out', 'side', 'entry', 'exit', 'x'])
    t['t_in'] = pd.to_datetime(t.t_in.astype('int64'), unit='s', utc=True)
    t['t_out'] = pd.to_datetime(t.t_out.astype('int64'), unit='s', utc=True)
    yrs = (t.t_out - t.t_in).dt.total_seconds() / (365 * 86400)
    t['bruto'] = t.side * (t.exit / t.entry - 1)
    t['ret'] = t.bruto - 2 * CUSTO[name] - FUND[name] / 100 * yrs * t.side
    return t


def summ(t, t0, t1):
    yrs = (t1 - t0).total_seconds() / (365 * 86400)
    if len(t) < 5:
        return dict(n=len(t), por_ano=len(t) / yrs, bp=np.nan, bp_bruto=np.nan, win=np.nan, pf=np.nan,
                    ano=np.nan, sharpe=np.nan, dd=np.nan)
    r = t.ret
    d = r.groupby(t.t_out.dt.floor('D')).sum()
    idx = pd.date_range(t0.floor('D'), t1.floor('D'), freq='D', tz='UTC')
    d = d.reindex(idx, fill_value=0.0)
    eq = d.cumsum()
    return dict(n=len(t), por_ano=len(t) / yrs, bp=r.mean() * 1e4, bp_bruto=t.bruto.mean() * 1e4,
                win=(r > 0).mean(), pf=r[r > 0].sum() / max(-r[r < 0].sum(), 1e-12),
                ano=r.sum() / yrs, sharpe=d.mean() / d.std() * np.sqrt(365) if d.std() > 0 else np.nan,
                dd=(eq - eq.cummax()).min())


def prep(name):
    m1 = load_m1v(name)
    mt = (m1.index.as_unit('s').asi8).astype(np.int64)
    return m1, mt, m1.open.to_numpy(float), m1.high.to_numpy(float), m1.low.to_numpy(float)


def grid(name):
    m1, mt, mo, mh, ml = prep(name)
    t0, t1 = m1.index[0], m1.index[-1]
    bh_is = m1.close[m1.index < OOS]; bh_oos = m1.close[m1.index >= OOS]
    rows = []; keep = {}
    for tf in TFS:
        df = resample(m1, tf)
        o, h, l, c = (df[x].to_numpy(float) for x in ('open', 'high', 'low', 'close'))
        bas = sma(c, 20); sg = stdev_pop(c, 20)
        vp, vm = vortex(h, l, c)
        bstart = df.index.as_unit('s').asi8
        mb = (np.searchsorted(bstart, mt, side='right') - 1).astype(np.int64)
        for zk in (0.1, 0.5):
            bull = (c > bas + zk * sg) & (vp > vm)
            bear = (c < bas - zk * sg) & (vp < vm)
            for k in (2, 3):
                for P in (2, 3):
                    S = setups(o, h, l, c, bull, bear, k, P)
                    for ex, (rr, trf) in EXITS.items():
                        arr = run(mt, mo, mh, ml, mb, *S, rr, trf, 0, np.zeros(0, np.int64))
                        t = book(arr, name)
                        key = (tf, zk, k, P, ex)
                        keep[key] = t
                        a = summ(t[t.t_in < OOS], t0, OOS); b = summ(t[t.t_in >= OOS], OOS, t1)
                        rows.append(dict(ativo=name, tf=tf, zk=zk, k=k, P=P, saida=ex,
                                         **{f'is_{x}': v for x, v in a.items()},
                                         **{f'oos_{x}': v for x, v in b.items()},
                                         sl_med_bp=np.median(t.x) * 1e4 if len(t) else np.nan))
    g = pd.DataFrame(rows)
    return g, keep, (m1, mt, mo, mh, ml)


if __name__ == '__main__':
    names = sys.argv[1:] or ['xau']
    os.makedirs(os.path.join(D, 'results'), exist_ok=True)
    allg = []
    for nm in names:
        t = time.time()
        g, keep, _ = grid(nm)
        g.to_csv(os.path.join(D, 'results', f'vortex_{nm}_grid.csv'), index=False)
        allg.append(g)
        pd.set_option('display.width', 250)
        cols = ['tf', 'zk', 'k', 'P', 'saida', 'is_n', 'is_bp', 'is_win', 'is_pf', 'is_sharpe',
                'oos_n', 'oos_bp', 'oos_sharpe', 'sl_med_bp']
        print(f'== {nm} ({time.time() - t:.0f}s) positivas IS: {(g.is_bp > 0).sum()}/{len(g)}, '
              f'IS e OOS: {((g.is_bp > 0) & (g.oos_bp > 0)).sum()}', flush=True)
        print(g.sort_values('is_sharpe', ascending=False)[cols].head(8).round(3).to_string(index=False), flush=True)
    pd.concat(allg).to_csv(os.path.join(D, 'results', 'vortex_grid_todos.csv'), index=False)


# ------------------------------------------------------------------ robustez dos candidatos
@njit(cache=True)
def run_forced(mt, mo, mh, ml, idx, side, slp, rr, trf):
    """Controle: entra a mercado (abertura do minuto idx[j]) com o lado e a distancia de SL
    relativa de um trade real, mesma gestao de saida. Pula entradas sobrepostas."""
    n = len(mo); out = np.zeros((len(idx), 6)); nt = 0; i = 0
    for j in range(len(idx)):
        i0 = idx[j]
        if i0 < i: continue
        p = side[j]; ent = mo[i0]; d = slp[j] * ent
        sl = ent - p * d; tp = ent + p * rr * d if rr > 0 else np.nan; ts = trf * d
        i = i0
        while i < n:
            ex = np.nan
            if p == 1:
                if ml[i] <= sl: ex = min(sl, mo[i]) if i > i0 else sl
                elif not np.isnan(tp) and mh[i] >= tp: ex = max(tp, mo[i]) if i > i0 else tp
                elif ts > 0 and mh[i] - ent > ts and mh[i] - ts > sl + ts / 5: sl = mh[i] - ts
            else:
                if mh[i] >= sl: ex = max(sl, mo[i]) if i > i0 else sl
                elif not np.isnan(tp) and ml[i] <= tp: ex = min(tp, mo[i]) if i > i0 else tp
                elif ts > 0 and ent - ml[i] > ts and ml[i] + ts < sl - ts / 5: sl = ml[i] + ts
            if not np.isnan(ex):
                out[nt, 0] = mt[i0]; out[nt, 1] = mt[i]; out[nt, 2] = p; out[nt, 3] = ent; out[nt, 4] = ex
                out[nt, 5] = slp[j]; nt += 1; i += 1; break
            i += 1
    return out[:nt]


def robust(name, keep, data, key, nsim=20):
    m1, mt, mo, mh, ml = data
    t = keep[key]; rr, trf = EXITS[key[4]]
    t0, t1 = m1.index[0], m1.index[-1]
    res = {}
    for lab, sub, a, b in (('IS', t[t.t_in < OOS], t0, OOS), ('OOS', t[t.t_in >= OOS], OOS, t1)):
        s = summ(sub, a, b)
        res[f'{lab}_bp'] = s['bp']; res[f'{lab}_sharpe'] = s['sharpe']; res[f'{lab}_ano%'] = s['ano'] * 100
        res[f'{lab}_n'] = s['n']
    res['long_bp'] = t[t.side > 0].ret.mean() * 1e4; res['short_bp'] = t[t.side < 0].ret.mean() * 1e4
    for m in (2, 3):
        res[f'bp_custo{m}x'] = (t.ret - (m - 1) * 2 * CUSTO[name]).mean() * 1e4
    # terços
    q = np.array_split(np.arange(len(t)), 3)
    for z, qq in enumerate(q):
        res[f'terco{z + 1}_bp'] = t.ret.iloc[qq].mean() * 1e4
    # controle: mesmos lados e SLs, minutos aleatorios
    rng = np.random.default_rng(7)
    ent_i = np.searchsorted(mt, t.t_in.astype('int64').to_numpy() // 10**9 if t.t_in.dtype.unit == 'ns'
                            else t.t_in.astype('int64').to_numpy())
    sims = []
    for _ in range(nsim):
        idx = np.sort(rng.integers(0, len(mt) - 1, len(t)))
        perm = rng.permutation(len(t))
        c = book(run_forced(mt, mo, mh, ml, idx.astype(np.int64), t.side.to_numpy()[perm].astype(np.int64),
                            t.x.to_numpy()[perm], rr, trf), name)
        sims.append(c.ret.mean() * 1e4)
    sims = np.array(sims)
    res['ctl_bp_med'] = np.median(sims); res['ctl_bp_p95'] = np.percentile(sims, 95)
    res['bate_ctl'] = res['IS_bp'] > res['ctl_bp_p95'] if len(t) else False
    return res


def run_cfg(m1, name, key):
    """Roda uma configuracao num M1 qualquer (ex.: candles da propria Lighter)."""
    tf, zk, k, P, ex = key; rr, trf = EXITS[ex]
    mt = m1.index.as_unit('s').asi8.astype(np.int64)
    mo, mh, ml = (m1[x].to_numpy(float) for x in ('open', 'high', 'low'))
    df = resample(m1, tf)
    o, h, l, c = (df[x].to_numpy(float) for x in ('open', 'high', 'low', 'close'))
    bas = sma(c, 20); sg = stdev_pop(c, 20); vp, vm = vortex(h, l, c)
    bull = (c > bas + zk * sg) & (vp > vm); bear = (c < bas - zk * sg) & (vp < vm)
    mb = (np.searchsorted(df.index.as_unit('s').asi8, mt, side='right') - 1).astype(np.int64)
    S = setups(o, h, l, c, bull, bear, k, P)
    return book(run(mt, mo, mh, ml, mb, *S, rr, trf, 0, np.zeros(0, np.int64)), name)
