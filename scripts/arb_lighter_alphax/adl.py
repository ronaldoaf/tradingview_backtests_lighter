# Downloader publico AlphaX (sem login). Uso: python3 dl.py TQQQ SQQQ
import sys,json,urllib.request,time,pandas as pd
H='https://mapi.alphax.com'
def get(p):
    return json.load(urllib.request.urlopen(urllib.request.Request(H+p,headers={'User-Agent':'Mozilla/5.0'}),timeout=30))
def funding(sym):
    out=[];fr=0
    while True:
        q=f'/api/v1/futures/history_funding_rates?symbol_id={sym}-SWAP-USDT&limit=500'+(f'&from_id={fr}' if fr else '')
        d=get(q)
        if not d: break
        new=[x for x in d if not out or int(x['id'])<int(out[-1]['id'])]
        if not new: break
        out+=new; fr=new[-1]['id']; time.sleep(.2)
    df=pd.DataFrame(out); df['t']=pd.to_datetime(df.settleTime.astype('int64'),unit='ms'); df['rate']=df.settleRate.astype(float)
    return df[['t','rate']].sort_values('t').drop_duplicates()
def klines(sym,iv='1h'):
    out=[];to=None
    while True:
        q=f'/api/quote/v1/klines?symbol={sym}-SWAP-USDT&interval={iv}&limit=1000'+(f'&to={to}' if to else '')
        d=get(q)['data']
        d=[x for x in d if to is None or x['t']<to]
        if not d: break
        out=d+out; to=d[0]['t']; time.sleep(.2)
    df=pd.DataFrame(out); df['t']=pd.to_datetime(df.t,unit='ms')
    return df[['t','o','h','l','c','v']].astype({'o':float,'h':float,'l':float,'c':float,'v':float}).drop_duplicates('t').sort_values('t')
if __name__=='__main__':
    for s in sys.argv[1:]:
        f=funding(s); f.to_csv(f'{s}_funding.csv',index=False)
        k=klines(s); k.to_csv(f'{s}_1h.csv',index=False)
        print(s,'funding',len(f),f.t.min(),f.t.max(),'| 1h',len(k),k.t.min(),k.t.max())
