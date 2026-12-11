import json,pandas as pd,numpy as np
P=[('XAU','XAU'),('US100','NAS100'),('WTI','CL'),('BTC','BTC'),('ETH','ETH')]
def load(n,a):
    L=pd.DataFrame(json.load(open(f'L_{a}_candles.json')));L['t']=pd.to_datetime(L.t,unit='ms');L=L.set_index('t').c
    A=pd.read_csv(f'{a}_1h.csv',parse_dates=['t']).set_index('t')
    df=pd.DataFrame({'L':L,'A':A.c,'Av':A.v}).dropna()
    import os;df=df[df.index>=os.environ.get('INI','2026-07-19')]
    # funding: Lighter hourly, % with direction
    f=pd.DataFrame(json.load(open(f'L_{a}_fundings.json')));f['t']=pd.to_datetime(f.timestamp,unit='s')
    f['r']=f.rate.astype(float)/100*np.where(f.direction=='long',1,-1)
    fa=pd.read_csv(f'{a}_funding.csv',parse_dates=['t'])
    fl=f.set_index('t').r.resample('1h').sum(); fa=fa.set_index('t').rate.resample('1h').sum()
    df['fL']=fl.reindex(df.index).fillna(0); df['fA']=fa.reindex(df.index).fillna(0)
    return df
res=[];out=[]
for n,a in P:
    d=load(n,a); b=np.log(d.L/d.A)*1e4  # bps
    # bar is "stale" if price unchanged (closed market)
    stale=(d.L.diff()==0)|(d.A.diff()==0)
    m=b.rolling(72,min_periods=24).median()
    dev=b-m
    out.append(f"\n## {n}: {len(d)}h  basis L/A (bps) mean {b.mean():.1f} sd {b.std():.1f} | dev sd {dev.std():.1f} p95|dev| {dev.abs().quantile(.95):.1f} p99 {dev.abs().quantile(.99):.1f} | AC1 dev {dev.autocorr(1):.2f} AC24 {dev.autocorr(24):.2f}")
    # funding: per year, long A / short L earns fL - fA (pay/recv)
    yr=24*365/len(d)
    out.append(f"funding a.a.: Lighter {d.fL.sum()*yr*100:.1f}%  AlphaX {d.fA.sum()*yr*100:.1f}%  carry(longA/shortL) {(d.fL-d.fA).sum()*yr*100:.1f}%")
    for lag in (0,1):
     for k in (5,10,20,40):
      for cost in (4,8):
        pos=0;ent=0;ts=[];h=0
        bb=b.values;mm=m.values;dd=dev.values;st=stale.values;fd=(d.fL-d.fA).values
        pend=None;acc=0
        for i in range(len(bb)):
            if np.isnan(mm[i]):continue
            if pos!=0:
                acc+= pos*(-1)*0  # placeholder
                h+=1
                # pos=+1 means long basis (long L short A): earns funding fA - fL
                acc+= pos*(fd[i]*-1)*1e4
                if (pos*(bb[i]-mm[i])>=0) or h>=48:
                    ts.append(pos*(bb[i]-ent)+acc-cost);pos=0
                continue
            if pend is not None:
                pos=pend;ent=bb[i];h=0;acc=0;pend=None;continue
            if abs(dd[i])>k and not st[i]:
                s=-np.sign(dd[i])
                if lag==0: pos=s;ent=bb[i];h=0;acc=0
                else: pend=s
        ts=np.array(ts)
        res.append(dict(ativo=n,lag=lag,k=k,custo=cost,trades=len(ts),med_bps=ts.mean() if len(ts) else 0,total_bps=ts.sum(),win=(ts>0).mean() if len(ts) else 0))
    d.assign(b=b).to_csv(f'basis_{n}.csv')
r=pd.DataFrame(res);r.to_csv('basis_grid.csv',index=False)
print('\n'.join(out));print(r.round(2).to_string())
