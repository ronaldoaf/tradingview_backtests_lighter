"""Junta os zips do data.binance.vision (funding mensal e metrics diario com OI 5m) em parquet.
uso: python parse_binance.py <pasta_dl> -> results/filtro_oi_funding/{fund,oi}_<SYM>.parquet"""
import os, sys, glob, zipfile
import pandas as pd
D = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
src = sys.argv[1]; out = os.path.join(D, 'results', 'filtro_oi_funding'); os.makedirs(out, exist_ok=True)
def rd(f):
    with zipfile.ZipFile(f) as z:
        return pd.read_csv(z.open(z.namelist()[0]))
for kind, pat in [('fund', 'fund/*.zip'), ('oi', 'met/*.zip')]:
    fs = sorted(glob.glob(os.path.join(src, pat)))
    for sym in sorted({os.path.basename(f).split('-')[0] for f in fs}):
        x = pd.concat([rd(f) for f in fs if os.path.basename(f).startswith(sym + '-')])
        if kind == 'fund':
            x = pd.DataFrame({'rate': x.last_funding_rate.values},
                             index=pd.to_datetime(x.calc_time, unit='ms', utc=True)).sort_index()
        else:
            x = pd.DataFrame({'oi': x.sum_open_interest.values, 'oi_usd': x.sum_open_interest_value.values},
                             index=pd.to_datetime(x.create_time, utc=True)).sort_index()
        x = x[~x.index.duplicated()]
        x.to_parquet(os.path.join(out, f'{kind}_{sym}.parquet'))
        print(kind, sym, x.index[0], x.index[-1], len(x))
