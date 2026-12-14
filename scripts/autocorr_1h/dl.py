import json,urllib.request,time,os,sys
from concurrent.futures import ThreadPoolExecutor
B='https://data-api.binance.vision/api/v3'
def get(u):
    for k in range(5):
        try: return json.load(urllib.request.urlopen(u,timeout=30))
        except Exception: time.sleep(2*(k+1))
    return []
STABLE={'USDC','BUSD','TUSD','FDUSD','USDP','DAI','PAX','EUR','GBP','AUD','UST','USDS','SUSD','PAXG','AEUR','EURI','USD1','XUSD','BFUSD','RLUSD','USDE','TRY','BRL','U','XAUT','USTC'}
def klines(s,iv,start):
    out=[]
    while True:
        j=get(f'{B}/klines?symbol={s}&interval={iv}&startTime={start}&limit=1000')
        if not j: break
        out+=j; start=j[-1][0]+1
        if len(j)<1000: break
    return out
if sys.argv[1]=='w':
    ex=get(f'{B}/exchangeInfo')
    syms=[x['symbol'] for x in ex['symbols'] if x['quoteAsset']=='USDT' and x['baseAsset'] not in STABLE
          and not any(x['baseAsset'].endswith(t) for t in ('UP','DOWN','BULL','BEAR'))]
    print(len(syms), sum(x['status']!='TRADING' for x in ex['symbols'] if x['symbol'] in syms))
    def f(s): json.dump(klines(s,'1w',0),open(f'd1w/{s}.json','w'))
    list(ThreadPoolExecutor(24).map(f,syms))
else:
    syms=open('need.txt').read().split()
    def f(s):
        if not os.path.exists(f'd1h/{s}.json'): json.dump(klines(s,'1h',1546300800000),open(f'd1h/{s}.json','w'))
    list(ThreadPoolExecutor(24).map(f,syms))
