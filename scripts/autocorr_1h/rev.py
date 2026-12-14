import numpy as np,pandas as pd,os
os.chdir('/home/user/ac')
exec(open('ac.py').read().split('TR=R.index')[0].replace("print('moedas'","pass#"))
Rz=R.where(E).fillna(0.0).values; Ev=E.values; n=np.maximum(Ev.sum(1),1)
def run(L,H,ph,cost=5e-4,rand=None):
    s=-np.sign(R.rolling(L).sum()).values
    if rand is not None: s=s*rand
    keep=((np.arange(len(R))-ph)%H==0)
    pos=pd.DataFrame(np.where(keep[:,None],s,np.nan)).ffill().fillna(0).values
    pos=np.where(Ev,pos,0); pv=np.vstack([np.zeros(pos.shape[1]),pos[:-1]])
    g=pv*Rz; tc=np.abs(np.diff(np.vstack([np.zeros(pv.shape[1]),pv]),axis=0))*cost
    return pd.Series((g-tc).sum(1)/n,index=R.index)
def st(x):
    d=x.resample('D').sum(); eq=d.cumsum(); return round(d.mean()*365,3),round(d.mean()/d.std()*np.sqrt(365),2),round((eq-eq.cummax()).min(),3)
rows=[]
for L in (1,3,24):
  for H in (24,):
    for ph in range(24):
        r=run(L,H,ph); rows.append((L,H,ph)+st(r[r.index<'2023'])+st(r[r.index>='2023']))
d=pd.DataFrame(rows,columns=['L','H','fase_utc','ret_tr','sh_tr','dd_tr','ret_va','sh_va','dd_va']); d.to_csv('rev_fases.csv',index=False)
print(d.groupby('L')[['sh_tr','sh_va']].describe().round(2).T)
r=run(1,24,0); print(r.resample('YE').sum().round(3).to_string())
rng=np.random.default_rng(0); pl=[]
for i in range(50):
    pl.append(st(run(1,24,0,rand=rng.choice([-1,1],size=R.shape)))[1])
print('placebo sinal aleatorio sharpe total: p95',np.percentile(pl,95).round(2),'max',max(pl))
print('real total',st(r))
