import sys,numpy as np,pandas as pd;import os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));import tvlib as T
from study_hurst_ac import hurst_ac
b=T.resample(T.load_m1v('btc'),'15min').close;e=T.resample(T.load_m1v('eth'),'15min').close
c=np.log((b/e).dropna());n=len(c);cut=int(n*.6)
pre=(c-c.shift(16)).values
fut=(c.shift(-17)-c.shift(-1)).values  # entra 1 barra depois do sinal, segura 16 barras (4h)
COST=2*(T.CUSTO['btc']+T.CUSTO['eth'])
rng=np.random.default_rng(3)
def trades(sig,lo,hi):
  out=[];i=lo
  while i<hi-18:
    if sig[i]: out.append(i);i+=17
    else:i+=1
  return np.array(out,int)
def ev(idx,lo,hi):
  r=-fut[idx]-COST
  ctl=np.array([(-fut[rng.integers(lo,hi-18,len(idx))]-COST).sum() for _ in range(2000)])
  yrs=(c.index[hi-1]-c.index[lo]).days/365.25
  eq=np.cumsum(r)
  return f'n={len(r):4d} bp={1e4*r.mean():+6.1f} tot={100*r.sum():+6.1f}% anual={100*r.sum()/yrs:+5.1f}% win={(r>0).mean():.0%} dd={100*(eq-np.maximum.accumulate(eq)).min():+5.1f}% p_ctl={(ctl>=r.sum()).mean():.3f}'
print('treino',c.index[0].date(),'-',c.index[cut].date(),'| valid ate',c.index[-1].date())
for N in [50,100,200]:
  H,ac=hurst_ac(np.exp(c.values),N)
  for fil,x in [('AC',ac),('H',H)]:
    for qp,qx in [(0.2,0.8),(0.1,0.8),(0.2,0.9),(0.3,0.7)]:
      tp=np.nanquantile(pre[:cut],qp);tx=np.nanquantile(x[:cut],qx)  # limiares so do treino
      sig=np.nan_to_num((pre<tp)&(x>tx)).astype(bool)
      s=[ev(trades(sig,lo,hi),lo,hi) for lo,hi in [(N+20,cut),(cut,n)]]
      tag=f'N={N:3d} {fil} ret<q{int(qp*100)} {fil}>q{int(qx*100)}'
      print(f'{tag:28s} TREINO {s[0]}\n{"":28s} VALID  {s[1]}')
print('--- sem filtro (so queda forte da razao)')
for qp in [0.1,0.2]:
  tp=np.nanquantile(pre[:cut],qp);sig=np.nan_to_num(pre<tp).astype(bool)
  for lo,hi,l in [(220,cut,'TREINO'),(cut,n,'VALID ')]: print(f'ret<q{int(qp*100)}',l,ev(trades(sig,lo,hi),lo,hi))
