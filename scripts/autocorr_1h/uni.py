import json,glob,os,pandas as pd
v={}
for f in glob.glob('d1w/*.json'):
    j=json.load(open(f))
    if j: v[os.path.basename(f)[:-5]]=pd.Series({r[0]:float(r[7]) for r in j})
V=pd.DataFrame(v).sort_index(); V.index=pd.to_datetime(V.index,unit='ms')
bad=[c for c in V if c[:-4] in ('SPCXB','SNDKB','MUB','CRCLB','SOXLB') or c[:-4].endswith('B') and len(c)>8 and c[:-5].isupper() and False]
EXC={'USDSB','RWUSD','U','XAUT','PAXG','USDE','USD1'}
ok=('BNB','DGB','TRB','CKB','SHIB','MOB','PHB','VIB','AMB','ARB')
V=V[[c for c in V if c[:-4] not in EXC and not (c[:-4].endswith('B') and c[:-4] not in ok)]]
rows={}
for m in pd.date_range('2019-02-01','2026-12-01',freq='MS'):
    w=V[(V.index<=m-pd.Timedelta(days=7))&(V.index>m-pd.Timedelta(days=35))].sum()
    rows[m]=list(w.nlargest(20).index)
top=pd.Series(rows); top.to_pickle('top20m.pkl')
s=sorted(set(sum(top.tolist(),[]))); open('need.txt','w').write(' '.join(s))
print(len(s)); print(top.iloc[[0,40,-1]].tolist())
