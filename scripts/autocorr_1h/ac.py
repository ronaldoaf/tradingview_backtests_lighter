import json,glob,os,sys,numpy as np,pandas as pd
os.chdir('/home/user/ac')
EXC={'USDSB','RWUSD','U','XAUT','PAXG','USDE','USD1'}
def isstock(b): return b.endswith('B') and b not in ('BNB','DGB','TRB','CKB','SHIB','MOB','PHB','VIB','AMB','ARB')
top=pd.read_pickle('top20m.pkl')
def load():
    if os.path.exists('R.pkl'): return pd.read_pickle('R.pkl')
    c={}
    for f in glob.glob('d1h/*.json'):
        s=os.path.basename(f)[:-5]; b=s[:-4]
        if b in EXC or isstock(b): continue
        j=json.load(open(f))
        if j: c[s]=pd.Series({r[0]:float(r[4]) for r in j})
    C=pd.DataFrame(c).sort_index(); C.index=pd.to_datetime(C.index,unit='ms')
    C=C.reindex(pd.date_range(C.index[0],C.index[-1],freq='h'))
    R=np.log(C).diff()
    R[R.abs()>0.4]=np.nan   # relistagens / buracos
    R.to_pickle('R.pkl'); return R
R=load()
# elegibilidade: top20 do mes (definido com volume ate 1 semana antes do inicio do mes)
E=pd.DataFrame(False,index=R.index,columns=R.columns)
for m,l in top.items():
    l=[s for s in l if s in E.columns]; idx=(R.index>=m)&(R.index<m+pd.offsets.MonthBegin(1))
    E.loc[idx,l]=True
E&=R.notna()
R=R[R.index>='2019-02-01']; E=E.loc[R.index]
print('moedas',R.shape[1],'horas',len(R),'media elegiveis',E.sum(1).mean().round(1))
TR=R.index<'2023-01-01'
out=[]
# ---------- A: nivel e persistencia da autocorrelacao
for lag in (1,2,3,6,12,24):
    x=R.where(E); y=R.shift(lag).where(E.shift(lag,fill_value=False))
    m=x.notna()&y.notna()
    def ac(sel):
        mm=(m.values&sel[:,None]); a=x.values[mm]; b=y.values[mm]; return np.corrcoef(a,b)[0,1],len(a)
    a1,n1=ac(TR); a2,n2=ac(~TR)
    out.append(dict(teste='A_ac_pooled',lag=lag,treino=a1,valid=a2,n=n1+n2))
if 'A' in sys.argv: pd.DataFrame(out).to_csv('res_A.csv',index=False); print(pd.DataFrame(out).round(4)); sys.exit()
for W in (24,72,168,336):
    blk=(np.arange(len(R))//W)
    rows=[]
    for s in R.columns:
        r=R[s].where(E[s]); g=pd.DataFrame({'r':r,'r1':r.shift(1),'b':blk}).dropna()
        cnt=g.groupby('b').size(); a=g.groupby('b').apply(lambda d:np.corrcoef(d.r,d.r1)[0,1] if len(d)>W*0.8 else np.nan)
        a=a.reindex(range(blk.max()+1))
        rows.append(pd.DataFrame({'a':a.values,'an':a.shift(-1).values,'t':R.index[::W][:len(a)]}))
    d=pd.concat(rows).dropna()
    for nm,sel in (('treino',d.t<'2023-01-01'),('valid',d.t>='2023-01-01')):
        dd=d[sel]; out.append(dict(teste='B_persistencia',W=W,periodo=nm,corr_ac_k_kmais1=np.corrcoef(dd.a,dd.an)[0,1],ac_media=dd.a.mean(),n=len(dd)))
pd.DataFrame(out).to_csv('res_AB.csv',index=False); print(pd.DataFrame(out).round(4).to_string())
