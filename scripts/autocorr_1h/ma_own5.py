import sys,numpy as np,pandas as pd
sys.path.insert(0,'/home/user/tradingview_backtests_lighter/scripts')
from tvlib import load_m1v,resample
from study_engulf_psar import CUSTO
rows=[]
for a in ('xau','us100','wti','btc','eth'):
    h=resample(load_m1v(a),'1h'); h=h[h.index>='2019-02-01']
    r=np.log(h.close).diff().fillna(0); r[r.abs()>0.2]=0
    s=-np.sign(r.where(r.index.hour==0))
    age=pd.Series(np.where(r.index.hour==0,r.index.values,np.datetime64('NaT')),index=r.index).ffill()
    pos=s.ffill().where((r.index.values-age.values)<np.timedelta64(24,'h'),0).fillna(0)
    dc=np.log(h.close).resample('D').last().dropna().shift(1)
    for N in (0,10,20,50):
        f=pd.Series(True,index=r.index) if N==0 else (dc>dc.rolling(N).mean()).reindex(r.index.floor('D')).fillna(False).set_axis(r.index)
        p=pos*f; pv=p.shift(1).fillna(0); net=pv*r-pv.diff().abs().fillna(0)*CUSTO[a]
        d=net.resample('D').sum(); d=d[h.close.resample('D').count()>0]
        k=np.sqrt(365 if a in('btc','eth') else 252); g=lambda x:round(x.mean()/x.std()*k,2) if x.std()>0 else 0
        rows.append(dict(ativo=a,MA=N,sh_tr=g(d[d.index<'2023']),sh_va=g(d[d.index>='2023']),sh_2026=g(d[d.index>='2026'])))
D=pd.DataFrame(rows); D.to_csv('ma_own_5ativos.csv',index=False); print(D.to_string())
