import json,subprocess,time,urllib.request,pandas as pd,sys
D=int(sys.argv[1]); now=int(time.time()); S=now-D*86400
def lget(u):
    for k in range(6):
        r=subprocess.run(['curl','-s',u],capture_output=True,text=True).stdout
        try: return json.loads(r)
        except Exception: time.sleep(5*(k+1))
    return {}
def aget(p): return json.load(urllib.request.urlopen(urllib.request.Request('https://mapi.alphax.com'+p,headers={'User-Agent':'Mozilla/5.0'}),timeout=30))
for a,m in [('NAS100',181),('CL',145),('XAU',92),('BTC',1),('ETH',0)][:int(sys.argv[2])]:
    d={};end=now
    while end>S:
        c=lget(f'https://mainnet.zklighter.elliot.ai/api/v1/candles?market_id={m}&resolution=1m&start_timestamp={S}&end_timestamp={end}&count_back=500').get('c') or []
        if len(c)<2:break
        for x in c:d[x['t']]=x['c']
        end=min(x['t'] for x in c)//1000-1;time.sleep(.5)
    L=pd.Series(d);L.index=pd.to_datetime(L.index,unit='ms')
    out=[];to=None
    while True:
        x=aget(f'/api/quote/v1/klines?symbol={a}-SWAP-USDT&interval=1m&limit=1000'+(f'&to={to}' if to else ''))['data']
        x=[y for y in x if to is None or y['t']<to]
        if not x:break
        out=x+out;to=x[0]['t']
        if to/1000<S:break
        time.sleep(.2)
    A=pd.DataFrame(out);A.index=pd.to_datetime(A.t,unit='ms')
    df=pd.DataFrame({'L':L,'A':A.c.astype(float)}).dropna().sort_index();df.to_csv(f'm1_{a}.csv');print(a,len(df),df.index.min(),df.index.max(),flush=True)
