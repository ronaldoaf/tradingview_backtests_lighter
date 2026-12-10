"""Variantes do calculo de Hurst como filtro da regra BTC/ETH (mesmo protocolo das variantes de AC)."""
import os,sys,numpy as np,pandas as pd
from numba import njit
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'study_btceth_ac.py')).read().split("print('treino'")[0])
r=pd.Series(c.values).diff()
def agg_var(N,ks,rr=r):
  x=np.log(ks);x=x-x.mean();lv=np.vstack([np.log(rr.rolling(k).sum().rolling(N).var().values) for k in ks])
  return (x[:,None]*(lv-lv.mean(0))).sum(0)/(x**2).sum()/2
def winsor(N):
  sd=r.rolling(N).std();return agg_var(N,np.array([1,2,4,8]),r.clip(-3*sd,3*sd))
def absmom(N,ks=np.array([1,2,4,8])):  # E|soma k| ~ k^H
  x=np.log(ks);x=x-x.mean();lv=np.vstack([np.log(r.rolling(k).sum().abs().rolling(N).mean().values) for k in ks])
  return (x[:,None]*(lv-lv.mean(0))).sum(0)/(x**2).sum()
def ewm_var(N,ks=np.array([1,2,4,8])):
  x=np.log(ks);x=x-x.mean();lv=np.vstack([np.log(r.rolling(k).sum().ewm(span=N).var().values) for k in ks])
  return (x[:,None]*(lv-lv.mean(0))).sum(0)/(x**2).sum()/2
@njit(cache=True)
def rs_roll(rv,N):
  n=len(rv);out=np.full(n,np.nan);ss=np.array([8,16,32]);
  for t in range(N,n):
    w=rv[t-N+1:t+1];lx=np.empty(3);ly=np.empty(3)
    for a in range(3):
      s=ss[a];m=N//s;acc=0.0;cnt=0
      for b in range(m):
        seg=w[b*s:(b+1)*s];z=np.cumsum(seg-seg.mean());R=z.max()-z.min();S=seg.std()
        if S>0: acc+=R/S;cnt+=1
      lx[a]=np.log(s);ly[a]=np.log(acc/max(cnt,1))
    lx-=lx.mean();out[t]=(lx*(ly-ly.mean())).sum()/(lx**2).sum()
  return out
V={'var agregada k1-8 (base)':lambda N:agg_var(N,np.array([1,2,4,8])),
   'var agregada k1-2 (VR2)':lambda N:agg_var(N,np.array([1,2])),
   'var agregada k1-16':lambda N:agg_var(N,np.array([1,2,4,8,16])),
   'winsorizado':winsor,'momento absoluto':absmom,'exponencial':ewm_var,
   'R/S classico':lambda N:rs_roll(np.nan_to_num(r.values),N)}
rows=[]
for nm,f in V.items():
  for N in [100,200,400]:
    x=f(N)
    for qp,qx in [(0.1,0.8),(0.2,0.9),(0.2,0.8)]:
      tp=np.nanquantile(pre[:cut],qp);tx=np.nanquantile(x[:cut],qx)
      sig=np.nan_to_num((pre<tp)&(x>tx)).astype(bool);o={}
      for lab,lo,hi in [('tr',420,cut),('va',cut,n)]:
        idx=trades(sig,lo,hi);rr=-fut[idx]-COST
        ctl=np.array([(-fut[rng.integers(lo,hi-18,len(idx))]-COST).sum() for _ in range(1000)])
        o[lab+'_n']=len(idx);o[lab+'_bp']=1e4*rr.mean();o[lab+'_p']=(ctl>=rr.sum()).mean()
      rows.append(dict(var=nm,N=N,regra=f'ret<q{int(qp*100)} H>q{int(qx*100)}',**o))
  print(nm,'ok',flush=True)
d=pd.DataFrame(rows).round(3);pd.set_option('display.width',200);print(d.to_string(index=False))
g=d.groupby('var')[['tr_bp','va_bp']].mean().round(1);g['tr_p<.05']=d.groupby('var').tr_p.apply(lambda s:(s<.05).mean()).round(2);g['va_p<.05']=d.groupby('var').va_p.apply(lambda s:(s<.05).mean()).round(2)
print(g.sort_values('tr_bp',ascending=False))
d.to_csv(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','results','btceth_hurst_variantes.csv'),index=False)
