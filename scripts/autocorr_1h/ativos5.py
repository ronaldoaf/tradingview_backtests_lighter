import sys,os,itertools,numpy as np,pandas as pd
sys.path.insert(0,'/home/user/tradingview_backtests_lighter/scripts')
from tvlib import load_m1v,resample
from study_engulf_psar import CUSTO
os.chdir('/home/user/ac'); rows=[]
for a in ('xau','us100','wti','btc','eth'):
    h=resample(load_m1v(a),'1h'); r=np.log(h.close).diff().dropna(); r=r[r.abs()<0.2]
    r=r[r.index>='2019-02-01']; tr=r.index<'2023-01-01'
    for lag in (1,2,3,6,24):
        x=pd.concat([r,r.shift(lag)],axis=1).dropna()
        rows.append(dict(ativo=a,teste='ac',lag=lag,treino=x[tr[-len(x):]].corr().iloc[0,1] if False else x[x.index<'2023'].corr().iloc[0,1],valid=x[x.index>='2023'].corr().iloc[0,1]))
    for W,L,k,H in itertools.product((24,72,168,336),(1,3,6),(0,0.05,0.1),(1,4,24)):
        p=r.rolling(W,min_periods=W).corr(r.shift(1)); s=np.sign(r.rolling(L).sum())
        for mode,d in (('ac',np.sign(p)),('mom',1.0),('rev',-1.0)):
            pos=(d*s).where(p.abs()>k,0.0)
            pos=pos.where(np.arange(len(r))%H==0).ffill().fillna(0)
            pv=pos.shift(1).fillna(0); net=pv*r-pv.diff().abs().fillna(0)*CUSTO[a]
            def st(x):
                dd=x.resample('D').sum(); dd=dd[dd!=0] if a in('xau','us100','wti') else dd
                return dd.mean()/dd.std()*np.sqrt(252 if a in('xau','us100','wti') else 365) if dd.std()>0 else 0, x.sum()/((x.index[-1]-x.index[0]).days/365)
            s1,r1=st(net[net.index<'2023']); s2,r2=st(net[net.index>='2023'])
            rows.append(dict(ativo=a,teste='grid',W=W,L=L,k=k,H=H,modo=mode,sh_tr=s1,ret_tr=r1,sh_va=s2,ret_va=r2))
    print(a,flush=True)
pd.DataFrame(rows).to_csv('grid_5ativos.csv',index=False)
