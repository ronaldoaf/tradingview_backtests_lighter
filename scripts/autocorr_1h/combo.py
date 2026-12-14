import numpy as np,pandas as pd,os
os.chdir('/home/user/ac')
exec(open('regime.py').read().split("rec('sem filtro'")[0])
base=ret(pv0); bd=base.resample('D').sum()
def curve_on(d,N): eq=np.exp(d.cumsum()); return (eq>eq.rolling(N).mean()).shift(1).fillna(True).astype(bool)
btc=R['BTCUSDT'].fillna(0); dclose=btc.cumsum().resample('D').last().shift(1)
for M in (30,50,100):
  bon=(dclose>dclose.rolling(M).mean())
  sh=ret(gate(bon)).resample('D').sum()   # sombra ja filtrada pelo BTC
  for N in (0,30,50,100,150):
    for v in ('AND sombra base','sombra filtrada'):
        if N==0 and v=='sombra filtrada': continue
        if N==0: d=sh
        elif v=='AND sombra base': d=bd*(curve_on(bd,N)&bon.reindex(bd.index).fillna(False)).astype(float)
        else: d=sh*curve_on(sh,N).astype(float)
        rec(f'BTC>MA{M}',f'{v} N={N}',pd.Series(d.values,index=d.index))
rec('so curva N=50','',pd.Series((bd*curve_on(bd,50).astype(float)).values,index=bd.index))
rec('sem filtro','',base)
T=pd.DataFrame(rows); T.to_csv('combo_grade.csv',index=False)
print(T.pivot_table(index=['filtro','param'],columns='periodo',values=['sharpe','dd','ret_ano'],sort=False).round(2).to_string())
