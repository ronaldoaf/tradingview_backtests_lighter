import json,urllib.request,time
def get(p): return json.load(urllib.request.urlopen(urllib.request.Request('https://mapi.alphax.com'+p,headers={'User-Agent':'Mozilla/5.0'}),timeout=30))
for s in ['XAU','NAS100','CL','BTC','ETH']:
  out=[]
  for k in range(5):
    d=get(f'/api/quote/v1/depth?symbol={s}-SWAP-USDT')
    d=d.get('data',d)
    if isinstance(d,list): d=d[0]
    b=[(float(p),float(q)) for p,q in d['b']];a=[(float(p),float(q)) for p,q in d['a']]
    m=(b[0][0]+a[0][0])/2
    def cost(side,usd):
      rem=usd;tot=0
      for p,q in side:
        v=min(rem,p*q);tot+=v*abs(p/m-1);rem-=v
        if rem<=0:break
      return tot/usd*1e4 if rem<=0 else float('nan')
    out.append(((a[0][0]-b[0][0])/m*1e4,cost(a,5000),cost(a,20000)))
    time.sleep(1)
  print(s,[tuple(round(x,2) for x in o) for o in out])
