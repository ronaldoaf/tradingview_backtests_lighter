import numpy as np,pandas as pd,os
os.chdir('/home/user/ac')
exec(open('rev2.py').read().split("print('moedas sem")[0])
# posicao base hora 0, hold 24h
s=-np.sign(np.nan_to_num(R.values)); keep=(hr==0)
pos=pd.DataFrame(np.where(keep[:,None],s,np.nan)).ffill(limit=23).fillna(0).values
pos=np.where(Ev,pos,0); pv0=np.vstack([np.zeros(pos.shape[1]),pos[:-1]])
blk=np.cumsum(np.r_[0,(hr[1:]==1)]) # bloco comeca na barra 01h (primeira barra exposta)
def apply_coin_stop(pv,st):
    if st is None: return pv
    g=pv*Rz; df=pd.DataFrame(g); c=df.groupby(blk).cumsum().values
    hit=(c<=-st); hitc=pd.DataFrame(hit).groupby(blk).cummax().values
    prev=pd.DataFrame(hitc).groupby(blk).shift(1).fillna(False).values.astype(bool)
    return np.where(prev,0,pv)  # sai no fechamento da barra que tocou
def apply_port_stop(pv,st):
    if st is None: return pv
    p=(pv*Rz).sum(1)/n; c=pd.Series(p).groupby(blk).cumsum()
    hit=(c<=-st).groupby(blk).cummax(); prev=hit.groupby(blk).shift(1).fillna(False).values.astype(bool)
    return np.where(prev[:,None],0,pv)
def ret(pv):
    tc=np.abs(np.diff(np.vstack([np.zeros(pv.shape[1]),pv]),axis=0))*cost
    return pd.Series(((pv*Rz)-tc).sum(1)/n,index=R.index)
def st(x):
    d=x.resample('D').sum(); eq=np.exp(d.cumsum()); return dict(ret=round(d.mean()*365,3),sh=round(d.mean()/d.std()*np.sqrt(365),2),dd=round((eq/eq.cummax()-1).min(),3))
def breaker(r,X,mode):
    d=r.resample('D').sum(); eq=np.exp(d.cumsum()); 
    if mode=='dd': on=(eq/eq.cummax()-1>-X).shift(1).fillna(True)
    else: on=(eq>eq.rolling(X).mean()).shift(1).fillna(True)   # filtro de media da curva sombra
    return (d*on.astype(float)).astype(float)
rows=[]
def rec(nome,par,r=None,d=None):
    if d is None: d=r.resample('D').sum()
    for per,sel in (('treino',d.index<'2023'),('valid',d.index>='2023'),('2026',d.index>='2026')):
        x=d[sel]; eq=np.exp(x.cumsum()); rows.append(dict(stop=nome,param=par,periodo=per,ret_ano=round(x.mean()*365,3),sharpe=round(x.mean()/x.std()*np.sqrt(365),2),dd=round((eq/eq.cummax()-1).min(),3)))
base=ret(pv0); rec('sem stop',0,base)
for s_ in (0.03,0.05,0.08,0.12,0.2): rec('stop por moeda',s_,ret(apply_coin_stop(pv0,s_)))
for s_ in (0.01,0.02,0.03,0.05): rec('stop diario carteira',s_,ret(apply_port_stop(pv0,s_)))
for X in (0.1,0.2,0.3): rec('disjuntor DD (sombra)',X,d=breaker(base,X,'dd'))
for X in (10,20,50): rec('curva acima da media N dias',X,d=breaker(base,X,'ma'))
T=pd.DataFrame(rows); T.to_csv('stop_grade.csv',index=False)
print(T.pivot_table(index=['stop','param'],columns='periodo',values=['sharpe','dd','ret_ano'],sort=False).round(2).to_string())
rows=[]
for X in (30,40,60,80,100,150): rec('curva acima da media N dias',X,d=breaker(base,X,'ma'))
print(pd.DataFrame(rows).pivot_table(index='param',columns='periodo',values=['sharpe','dd','ret_ano']).round(2).to_string())
T=pd.concat([T,pd.DataFrame(rows)]); T.to_csv('stop_grade.csv',index=False)
