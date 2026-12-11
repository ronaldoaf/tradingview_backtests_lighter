import numpy as np,pandas as pd,os
os.chdir('/home/user/ac')
exec(open('stop.py').read().split("rows=[]")[0])
rows=[]
def rec(nome,par,r):
    d=r.resample('D').sum()
    for per,sel in (('treino',d.index<'2023'),('valid',d.index>='2023'),('2026',d.index>='2026'),('covid',(d.index>='2020-02-01')&(d.index<'2020-05-01'))):
        x=d[sel]; eq=np.exp(x.cumsum()); rows.append(dict(filtro=nome,param=par,periodo=per,ret_ano=round(x.mean()*365,3),sharpe=round(x.mean()/x.std()*np.sqrt(365),2),dd=round((eq/eq.cummax()-1).min(),3)))
def gate(on_daily):  # on_daily: Series diaria (decidida ate 00h UTC do dia, sem olhar a frente) -> mascara horaria
    m=on_daily.reindex(R.index.floor('D')).values.astype(bool)
    return np.where(m[:,None],pv0,0)
base=ret(pv0); rec('sem filtro','',base)
btc=R['BTCUSDT'].fillna(0); bc=btc.cumsum()
dclose=bc.resample('D').last().shift(1)   # fechamento de ontem (antes das 00h)
dret=btc.resample('D').sum().shift(1)
# volatilidade BTC 30d vs mediana 365d
vol=dret.rolling(30).std(); 
for q in ('baixa','alta'):
    on=vol<vol.rolling(365,min_periods=90).median() if q=='baixa' else vol>=vol.rolling(365,min_periods=90).median()
    rec('vol BTC 30d',q,ret(gate(on)))
for N in (50,200):
    ma=dclose.rolling(N).mean()
    rec(f'BTC vs MA{N}','acima',ret(gate(dclose>ma))); rec(f'BTC vs MA{N}','abaixo',ret(gate(dclose<=ma)))
# correlacao media entre moedas (30d diario)
Dm=R.where(E).resample('D').sum(min_count=1).shift(1)
corr=Dm.rolling(30,min_periods=20).corr().groupby(level=0).apply(lambda c: np.nanmean(c.values[np.triu_indices_from(c.values,1)]))
med=corr.rolling(365,min_periods=90).median()
rec('correlacao 30d','baixa',ret(gate(corr<med))); rec('correlacao 30d','alta',ret(gate(corr>=med)))
# movimento do mercado no proprio candle 00h (conhecido no momento da entrada)
mk=pd.Series(np.where(hr==0,(R.where(E).mean(1)).values,np.nan),index=R.index).dropna(); mk.index=mk.index.floor('D')
for k in (0.005,0.01,0.02):
    rec('|mercado no candle 00h| <',k,ret(gate(mk.abs()<k)))
# versao neutra: sinal = -(r_i - media do candle) -> long/short relativo
rr=np.nan_to_num(R.values); mm=np.nanmean(np.where(Ev,R.values,np.nan),1)
sN=-np.sign(rr-np.nan_to_num(mm)[:,None])
p=pd.DataFrame(np.where(keep[:,None],sN,np.nan)).ffill(limit=23).fillna(0).values; p=np.where(Ev,p,0)
pvN=np.vstack([np.zeros(p.shape[1]),p[:-1]]); rN=ret(pvN); rec('neutra ao mercado','sinal relativo',rN)
# componente direcional (indice)
rec('so direcao do indice','',base-rN)
T=pd.DataFrame(rows); T.to_csv('regime_grade.csv',index=False)
print(T.pivot_table(index=['filtro','param'],columns='periodo',values=['sharpe','dd','ret_ano'],sort=False).round(2).to_string())
