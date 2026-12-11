import json,subprocess,time
B='https://mainnet.zklighter.elliot.ai/api/v1'
def get(u):
    for k in range(6):
        r=subprocess.run(['curl','-s',u],capture_output=True,text=True).stdout
        try: return json.loads(r)
        except Exception: time.sleep(5*(k+1))
    return {}
S=1781900000
for name,m in [('XAU',92),('NAS100',181),('CL',145),('BTC',1),('ETH',0)]:
  for kind in ('candles','fundings'):
    d={};end=int(time.time())
    for i in range(30):
        j=get(f'{B}/{kind}?market_id={m}&resolution=1h&start_timestamp={S}&end_timestamp={end}&count_back=500')
        c=j.get('c' if kind=='candles' else 'fundings') or []
        if len(c)<2: break
        tk='t' if kind=='candles' else 'timestamp'
        for x in c: d[x[tk]]=x
        n=min(x[tk] for x in c); n=n//1000 if kind=='candles' else n; n-=1
        if n>=end or n<S: break
        end=n; time.sleep(1)
    json.dump([d[t] for t in sorted(d)],open(f'L_{name}_{kind}.json','w')); print(name,kind,len(d),flush=True)
