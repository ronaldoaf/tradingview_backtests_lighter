import numpy as np,pandas as pd,os
os.chdir('/home/user/ac')
exec(open('ac.py').read().split('TR=R.index')[0].replace("print('moedas'","pass#"))
c=pd.read_csv('/mnt/project-files/estrategias/ls_indice_alts/custo_lighter.csv').set_index('sym').cost_5000
cost=np.array([c.get(s[:-4],c.get('1000'+s[:-4],np.nan)) for s in R.columns]); nmiss=np.isnan(cost).sum()
cost=np.where(np.isnan(cost),1e-3,np.minimum(cost,3e-3))
Rz=R.where(E).fillna(0.0).values; Ev=E.values; n=np.maximum(Ev.sum(1),1)
hr=R.index.hour.values
def run(ph,H=24,cmul=1,rand=None):
    # sinal: candle que ABRE na hora ph (UTC); entra no fechamento dele, segura H horas
    s=-np.sign(np.nan_to_num(R.values))
    if rand is not None: s=s*rand
    keep=(hr==ph)
    pos=pd.DataFrame(np.where(keep[:,None],s,np.nan)).ffill(limit=H-1).fillna(0).values
    pos=np.where(Ev,pos,0); pv=np.vstack([np.zeros(pos.shape[1]),pos[:-1]])
    g=pv*Rz; tc=np.abs(np.diff(np.vstack([np.zeros(pv.shape[1]),pv]),axis=0))*cost*cmul
    return pd.Series((g-tc).sum(1)/n,index=R.index), pd.Series(g.sum(1)/n,index=R.index)
def st(x):
    d=x.resample('D').sum(); eq=np.exp(d.cumsum()); return dict(ret=round(d.mean()*365,3),sh=round(d.mean()/d.std()*np.sqrt(365),2),dd=round((eq/eq.cummax()-1).min(),3))
print('moedas sem custo medido (1e-3):',nmiss)
rows=[]
for H in (6,12,24,48):
  for ph in range(24):
    r,g=run(ph,H); tr=r.index<'2023'
    a,b,gg=st(r[tr]),st(r[~tr]),st(g)
    rows.append(dict(H=H,hora=ph,sh_tr=a['sh'],ret_tr=a['ret'],sh_va=b['sh'],ret_va=b['ret'],dd_va=b['dd'],bruto_sh=gg['sh'],bruto_ret=gg['ret']))
F=pd.DataFrame(rows); F.to_csv('rev2_grade.csv',index=False)
print(F.pivot(index='hora',columns='H',values=['sh_tr','sh_va']).round(2).to_string())
r,g=run(0,24); print('anual liq/bruto'); y=pd.DataFrame({'liq':r,'bruto':g}).resample('YE').sum(); print(y.round(3).to_string())
d=r.resample('D').sum(); eq=np.exp(d.cumsum()); dd=eq/eq.cummax()-1
t=dd.idxmin(); pk=eq[:t].idxmax(); print('pior DD',dd.min().round(3),'pico',pk.date(),'fundo',t.date())
print('mensal 2026'); print(r[r.index>='2026'].resample('ME').sum().round(3).to_string())
r.to_frame('ret').to_csv('rev2_h0_h24_horario.csv')
# contribuicao por moeda em 2026 e no DD
rng=np.random.default_rng(0); pl=[st(run(0,24,rand=rng.choice([-1,1],size=R.shape))[0])['sh'] for _ in range(100)]
print('placebo sinal aleatorio (hora 0): p95',np.percentile(pl,95),'max',max(pl),'real',st(r)['sh'])
print('custo x2',st(run(0,24,cmul=2)[0]))
