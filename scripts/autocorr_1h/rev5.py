import sys,numpy as np,pandas as pd
sys.path.insert(0,'/home/user/tradingview_backtests_lighter/scripts')
from tvlib import load_m1v,resample
from study_engulf_psar import CUSTO
rows=[]
for a in ('xau','us100','wti','btc','eth'):
    h=resample(load_m1v(a),'1h'); h=h[h.index>='2019-02-01']
    r=np.log(h.close).diff().fillna(0); r[r.abs()>0.2]=0
    for ph in range(24):
        s=-np.sign(r.where(r.index.hour==ph))
        # segura 24h corridas: ffill por tempo
        pos=s.ffill(limit=None); age=pd.Series(np.where(r.index.hour==ph,r.index.values,np.datetime64('NaT')),index=r.index).ffill()
        pos=pos.where((r.index.values-age.values)<np.timedelta64(24,'h'),0).fillna(0)
        pv=pos.shift(1).fillna(0); net=pv*r-pv.diff().abs().fillna(0)*CUSTO[a]
        d=net.resample('D').sum(); d=d[h.close.resample('D').count()>0]
        f=lambda x:x.mean()/x.std()*np.sqrt(365 if a in('btc','eth') else 252)
        rows.append(dict(ativo=a,hora=ph,sh_tr=f(d[d.index<'2023']),sh_va=f(d[d.index>='2023']),ret_ano=d.mean()*(365 if a in('btc','eth') else 252)))
D=pd.DataFrame(rows); D.to_csv('rev2_5ativos.csv',index=False)
print(D.pivot(index='hora',columns='ativo',values=['sh_tr','sh_va']).round(2).to_string())
