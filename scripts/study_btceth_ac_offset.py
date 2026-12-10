"""Regra BTC/ETH (AC lag-1 winsorizada) em 15min com grade deslocada (offset). Horizonte de 4h mantido."""
import os,sys,numpy as np,pandas as pd
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));import tvlib as T
mb,me=T.load_m1v('btc'),T.load_m1v('eth')
COST=2*(T.CUSTO['btc']+T.CUSTO['eth']);rows=[]
tf=15
for off in [0,2,5,7,10,12]:
  rs=lambda m:m.close.resample('15min',offset=f'{off}min',label='left',closed='left').last().dropna()
  b=rs(mb);e=rs(me)
  c=np.log((b/e).dropna());n=len(c);cut=int(n*.6);h=240//tf
  pre=(c-c.shift(h)).values;fut=(c.shift(-(h+1))-c.shift(-1)).values
  r=pd.Series(c.values).diff();rng=np.random.default_rng(3)
  def trades(sig,lo,hi):
    out=[];i=lo
    while i<hi-h-2:
      if sig[i]: out.append(i);i+=h+1
      else:i+=1
    return np.array(out,int)
  for N in [100,200,400]:
    sd=r.rolling(N).std();w=r.clip(-3*sd,3*sd);x=w.rolling(N).corr(w.shift(1)).values
    for qp,qx in [(0.1,0.8),(0.2,0.9),(0.2,0.8)]:
      tp=np.nanquantile(pre[:cut],qp);tx=np.nanquantile(x[:cut],qx)
      sig=np.nan_to_num((pre<tp)&(x>tx)).astype(bool);o={}
      for lab,lo,hi in [('tr',N+h+5,cut),('va',cut,n)]:
        idx=trades(sig,lo,hi);rr=-fut[idx]-COST
        ctl=np.array([(-fut[rng.integers(lo,hi-h-2,len(idx))]-COST).sum() for _ in range(1000)])
        yrs=(c.index[hi-1]-c.index[lo]).days/365.25;eq=np.cumsum(rr)
        o[lab+'_n']=len(idx);o[lab+'_bp']=1e4*rr.mean();o[lab+'_anual']=100*rr.sum()/yrs
        o[lab+'_dd']=100*(eq-np.maximum.accumulate(eq)).min();o[lab+'_p']=(ctl>=rr.sum()).mean()
      rows.append(dict(off=off,N=N,horas_janela=N*tf/60,regra=f'ret<q{int(qp*100)} AC>q{int(qx*100)}',**o))
d=pd.DataFrame(rows).round(3);pd.set_option('display.width',250);print(d.to_string(index=False))
g=d.groupby('off')[['tr_bp','va_bp','tr_anual','va_anual']].mean().round(1);g['va_p<.05']=d.groupby('off').va_p.apply(lambda s:(s<.05).mean()).round(2);print(g)
d.to_csv(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','results','btceth_ac_offset.csv'),index=False)
