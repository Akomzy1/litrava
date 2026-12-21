"""Illustrative LPG calculations."""
from pathlib import Path
from decimal import Decimal as D
import json
g=json.loads((Path(__file__).resolve().parents[1]/'fixtures/gas.json').read_text())
def mass(q,u):
    if u not in ('kg','t'):raise ValueError('basis')
    x=D(q)*(1000 if u=='t' else 1)
    if not x.is_finite() or x<0 or x*1000!=int(x*1000):raise ValueError('quantity')
    return x
def check(ok):
    if not ok: raise ValueError('Gas example mismatch')
i=g['invoice']
check(not g['live'] and g['mode']=='simulation')
check((mass(i['qty'],i['unit'])-mass(i['receipt_kg'],'kg'))*i['rate_kobo_kg']==35000000)
check([D(q)*r+f for q,u,r,f in g['quotes'] if mass(q,u)==20000]==[2010000000,2000000000])
for q,u in [('2','L'),('100','SCM'),('15','tons'),('0.0001','kg'),('-2','t')]:
    try:mass(q,u)
    except ValueError:continue
    raise ValueError('invalid unit or quantity accepted')
a,b,c,d=g['close_kg']
check(a+b-c-d==50)
for qty,daily,reserve,lead,days,review in g['branches']:
    check(qty/daily==days and (qty-reserve)/daily-lead==review)
print('PASS  LPG mass, unit exclusions, quotes, stock and branch review timing')
