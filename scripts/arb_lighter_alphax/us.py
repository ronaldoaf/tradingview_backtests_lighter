import pandas as pd,numpy as np,sys
n=sys.argv[1];k=float(sys.argv[2])
d=pd.read_csv(f'basis_{n}.csv',parse_dates=['t']).set_index('t');b=d.b
m=b.rolling(72,min_periods=24).median();dev=b-m
tr=[];pos=0;pend=None
idx=b.index;bb=b.values;mm=m.values;dd=dev.values;fd=(d.fL-d.fA).values
for i in range(len(bb)):
    if np.isnan(mm[i]):continue
    if pos:
        h+=1;acc+=-pos*fd[i]*1e4
        if pos*(bb[i]-mm[i])>=0 or h>=48: tr.append((t0,idx[i],pos,pos*(bb[i]-ent)+acc));pos=0
        continue
    if pend is not None: pos=pend;ent=bb[i];t0=idx[i];h=0;acc=0;pend=None;continue
    if abs(dd[i])>k: pend=-np.sign(dd[i])
t=pd.DataFrame(tr,columns=['ent','sai','pos','bps']);t['dow']=t.ent.dt.dayofweek;t['hr']=t.ent.dt.hour;t['mes']=t.ent.dt.month
t['dur']=(t.sai-t.ent).dt.total_seconds()/3600
print(t.groupby('dow').bps.agg(['count','mean']).round(1).T);print(t.groupby('hr').bps.agg(['count','mean']).round(1).T);print(t.groupby('mes').bps.agg(['count','mean','sum']).round(1).T);print(t.groupby('pos').bps.agg(['count','mean']).round(1).T);print('dur med',t.dur.median())
t.to_csv(f'trades_{n}_k{int(k)}.csv',index=False)
