import sys,numpy as np,pandas as pd,matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
import os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));import tvlib as T
from study_hurst_ac import hurst_ac
a=sys.argv[1]
if a=='btceth':
  b=T.resample(T.load_m1v('btc'),'15min').close;e=T.resample(T.load_m1v('eth'),'15min').close;c=(b/e).dropna();df=c.to_frame('close')
else:
  df=T.resample(T.load_m1v(a),'15min');c=df.close
pre=np.log(c/c.shift(16))*100;pos=np.log(c.shift(-16)/c)*100
H,ac=hurst_ac(c.to_numpy(),100)
for nm,x,lab in [('hurst',H,'Hurst N=100'),('autocorr',ac,'Autocorrelação lag-1, N=100')]:
  d=pd.DataFrame({'x':x,'pre':pre.values,'pos':pos.values}).dropna()
  d['q']=pd.qcut(d.x,5);d['rq']=pd.qcut(d.pre,5)
  P=lambda f:d.pivot_table(index='q',columns='rq',values='pos',aggfunc=f,observed=True)
  mu=P('mean');pp=P(lambda s:(s>0).mean());sd=P(lambda s:s.mean()/s.std()*np.sqrt(len(s)/16))
  print(nm);print(mu.round(3).values);print(sd.round(1).values);print([str(i) for i in mu.index]);print([str(i) for i in mu.columns])
  f=lambda iv:f'{iv.left:.2f} a {iv.right:.2f}'
  fig,ax=plt.subplots(figsize=(9,6.5));v=np.abs(mu.values).max()
  im=ax.imshow(mu.values[::-1],cmap='RdBu',vmin=-v,vmax=v)
  for i in range(5):
    for j in range(5):
      r=4-i;z=mu.values[r,j];ax.text(j,i,f'{z:+.3f}%\n{pp.values[r,j]:.0%} pos\nt={sd.values[r,j]:+.1f}',ha='center',va='center',fontsize=8.5,color='white' if abs(z)>0.6*v else 'black')
  ax.set_xticks(range(5),[f(x) for x in mu.columns],fontsize=8);ax.set_yticks(range(5),[f(x) for x in mu.index[::-1]],fontsize=8)
  ax.set_xlabel('Retorno das 4h anteriores (%, quintis)');ax.set_ylabel(lab+' (quintis)')
  ax.set_title(f'{'BTC/ETH' if a=='btceth' else a.upper()} 15m {df.index[0].year}-{df.index[-1].year}: retorno médio das 4h seguintes (%)');plt.colorbar(im,label='%');plt.tight_layout()
  plt.savefig(f'/mnt/project-files/estrategias/hurst_ac/{a}_heatmap_{nm}_ret4h.png',dpi=130)
