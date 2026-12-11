import numpy as np,pandas as pd,itertools,os
os.chdir('/home/user/ac')
exec(open('ac.py').read().split('TR=R.index')[0].replace("print('moedas'","pass#"))
RNG=np.random.default_rng(1)
Rz=R.where(E).fillna(0.0); Ev=E.values
cache={}
def rho(W):
    if W not in cache:
        cache[W]=R.rolling(W,min_periods=int(W*.8)).corr(R.shift(1))
    return cache[W]
def run(W,L,k,H,mode,cost,perm=None):
    p=rho(W); sig=R.rolling(L,min_periods=L).sum()
    if mode=='ac': d=np.sign(p)
    elif mode=='mom': d=pd.DataFrame(1.0,index=R.index,columns=R.columns)
    elif mode=='rev': d=pd.DataFrame(-1.0,index=R.index,columns=R.columns)
    pos=(d*np.sign(sig)).where(p.abs()>k,0.0)
    if perm is not None: pos=pos*perm
    pos=pos.where(np.repeat((np.arange(len(R))%H==0)[:,None],R.shape[1],1)).ffill().fillna(0.0)
    pos=pos.where(E,0.0)          # so negocia moedas do top20 do mes
    pv=pos.shift(1).fillna(0).values   # posicao decidida no fechamento de t, vale para t+1
    g=(pv*Rz.values); tc=np.abs(np.diff(np.vstack([np.zeros(pv.shape[1]),pv]),axis=0))*cost
    n=np.maximum(Ev.sum(1),1)
    ret=pd.Series((g-tc).sum(1)/n,index=R.index); gross=pd.Series(g.sum(1)/n,index=R.index)
    return ret,gross,pv
def st(x):
    d=x.resample('D').sum(); s=d.mean()/d.std()*np.sqrt(365) if d.std()>0 else 0
    eq=d.cumsum(); return dict(ret_ano=d.mean()*365,sharpe=s,dd=(eq-eq.cummax()).min())
rows=[]
for W,L,k,H in itertools.product((24,72,168,336),(1,3,6),(0,0.05,0.1),(1,4,24)):
    for mode in ('ac','mom','rev'):
        r,g,pv=run(W,L,k,H,mode,5e-4)
        tr=R.index<'2023-01-01'
        a=st(r[tr]); b=st(r[~tr]); ga=st(g[tr]); gb=st(g[~tr])
        rows.append(dict(W=W,L=L,k=k,H=H,modo=mode,sh_tr=a['sharpe'],ret_tr=a['ret_ano'],sh_va=b['sharpe'],ret_va=b['ret_ano'],dd_va=b['dd'],
            bruto_sh_tr=ga['sharpe'],bruto_ret_tr=ga['ret_ano'],bruto_sh_va=gb['sharpe'],bruto_ret_va=gb['ret_ano'],expo=(pv!=0).sum()/max(Ev.sum(),1)))
    print(W,L,k,H,flush=True)
G=pd.DataFrame(rows); G.to_csv('grid_cripto.csv',index=False)
