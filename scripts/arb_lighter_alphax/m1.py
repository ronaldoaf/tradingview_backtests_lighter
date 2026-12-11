import pandas as pd,numpy as np,glob
for f in sorted(glob.glob('m1_*.csv')):
    d=pd.read_csv(f,index_col=0,parse_dates=True);b=np.log(d.L/d.A)*1e4
    m=b.rolling(360,min_periods=60).median();dev=b-m
    s=f"{f[3:-4]}: dev sd {dev.std():.1f} p99 {dev.abs().quantile(.99):.1f} AC1 {dev.autocorr(1):.2f} AC5 {dev.autocorr(5):.2f} AC30 {dev.autocorr(30):.2f} |"
    for k in (5,10,20):
      for lag in (1,5):
        bb=b.values;mm=m.values;dd=dev.values;tr=[];pos=0;i=0;n=len(bb)
        while i<n-lag:
            if not np.isnan(mm[i]) and abs(dd[i])>k:
                p=-np.sign(dd[i]);j=i+lag;e=bb[j]
                while j<n-1 and p*(bb[j]-mm[j])<0 and j-i<1440: j+=1
                tr.append(p*(bb[j]-e)-4);i=j+1
            else:i+=1
        tr=np.array(tr);s+=f" k{k}L{lag}: {len(tr)}tr {tr.mean() if len(tr) else 0:.1f}bps"
    print(s)
