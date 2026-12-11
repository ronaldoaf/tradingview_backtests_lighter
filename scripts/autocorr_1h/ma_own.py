import numpy as np,pandas as pd,os
os.chdir('/home/user/ac')
exec(open('regime.py').read().split("rec('sem filtro'")[0])
base=ret(pv0); rec('sem filtro','',base)
C=R.fillna(0).cumsum()                      # log-preco
dc=C.resample('D').last().shift(1)          # fechamento de ontem (conhecido as 00h)
for N in (10,20,50):
    ab=(dc>dc.rolling(N).mean())
    m=ab.reindex(R.index.floor('D')).values
    for lado,mm in (('acima',m),('abaixo',~m)):
        rec(f'proprio ativo vs MA{N}',lado,ret(np.where(mm,pv0,0)))
T=pd.DataFrame(rows); T.to_csv('ma_own_grade.csv',index=False)
print(T.pivot_table(index=['filtro','param'],columns='periodo',values=['sharpe','dd','ret_ano'],sort=False).round(2).to_string())
