"""Baixa candles 1m da API publica da Lighter (para conferir candidatos no preco da propria venue).
Uso: python lighter_1m.py ETH 0 180  -> data/lighter_1m/ETH.parquet (ultimos 180 dias)"""
import os, sys, time, json, urllib.request
import pandas as pd
D = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
URL = 'https://mainnet.zklighter.elliot.ai/api/v1/candles?market_id={m}&resolution=1m&start_timestamp={s}&end_timestamp={e}&count_back={n}'


def get(sym, mid, dias):
    end = int(time.time()) * 1000; start = end - dias * 86400000; rows = []; e = end
    while e > start:
        s = max(start, e - 500 * 60000)
        for k in range(5):
            try:
                d = json.load(urllib.request.urlopen(URL.format(m=mid, s=s, e=e, n=500), timeout=30)); break
            except Exception:
                time.sleep(2 * (k + 1))
        c = d.get('c') or []
        rows += c; e = s
    x = pd.DataFrame(rows).drop_duplicates('t').sort_values('t')
    x.index = pd.to_datetime(x.t, unit='ms', utc=True)
    x = x.rename(columns=dict(o='open', h='high', l='low', c='close', v='volume'))[['open', 'high', 'low', 'close', 'volume']]
    os.makedirs(os.path.join(D, 'data', 'lighter_1m'), exist_ok=True)
    x.to_parquet(os.path.join(D, 'data', 'lighter_1m', f'{sym}.parquet'))
    return x


if __name__ == '__main__':
    x = get(sys.argv[1], int(sys.argv[2]), int(sys.argv[3]))
    print(sys.argv[1], len(x), x.index[0], x.index[-1])
