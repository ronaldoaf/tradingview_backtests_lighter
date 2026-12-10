import os,sys;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import sys,numpy as np,pandas as pd
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'study_btceth_ac.py')).read().split("print('treino'")[0])
r=pd.Series(c.values).diff()
def ac_lag(k,N): return r.rolling(N).corr(r.shift(k)).values
def ac_multi(N): return sum(r.rolling(N).corr(r.shift(k)) for k in range(1,5)).values
def ac_h1(N):  # retornos de 1h (4 barras) vs 1h anterior, janela N barras
  r4=r.rolling(4).sum(); return r4.rolling(N).corr(r4.shift(4)).values
def ac_sign(N): s=np.sign(r); return s.rolling(N).corr(s.shift(1)).values
def ac_clip(N):  # retornos winsorizados em 3 desvios
  sd=r.rolling(N).std(); w=r.clip(-3*sd,3*sd); return w.rolling(N).corr(w.shift(1)).values
def ac_ewm(N): # correlacao com peso exponencial
  return r.ewm(span=N).corr(r.shift(1)).values
V={'lag1 (base)':lambda N:ac_lag(1,N),'lag2':lambda N:ac_lag(2,N),'lag4':lambda N:ac_lag(4,N),
   'soma lags1-4':ac_multi,'retornos 1h':ac_h1,'sinal':ac_sign,'winsorizado':ac_clip,'exponencial':ac_ewm}
rows=[]
for nm,f in V.items():
  for N in [100,200,400]:
    x=f(N)
    for qp,qx in [(0.1,0.8),(0.2,0.9),(0.2,0.8)]:
      tp=np.nanquantile(pre[:cut],qp);tx=np.nanquantile(x[:cut],qx)
      sig=np.nan_to_num((pre<tp)&(x>tx)).astype(bool)
      o={}
      for lab,lo,hi in [('tr',420,cut),('va',cut,n)]:
        idx=trades(sig,lo,hi);rr=-fut[idx]-COST
        ctl=np.array([(-fut[rng.integers(lo,hi-18,len(idx))]-COST).sum() for _ in range(1000)])
        o[lab+'_n']=len(idx);o[lab+'_bp']=1e4*rr.mean();o[lab+'_p']=(ctl>=rr.sum()).mean()
      rows.append(dict(var=nm,N=N,regra=f'ret<q{int(qp*100)} AC>q{int(qx*100)}',**o))
d=pd.DataFrame(rows).round(3);pd.set_option('display.width',200)
print(d.to_string(index=False))
g=d.groupby('var')[['tr_bp','va_bp']].mean().round(1);g['va_p<.05']=d.groupby('var').va_p.apply(lambda s:(s<.05).mean()).round(2);g['tr_p<.05']=d.groupby('var').tr_p.apply(lambda s:(s<.05).mean()).round(2)
print(g.sort_values('tr_bp',ascending=False))
d.to_csv('/home/user/tradingview_backtests_lighter/results/btceth_ac_variantes.csv',index=False)
