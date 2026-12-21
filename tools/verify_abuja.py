"""Synthetic research examples only. No real data, roles or release mechanism."""
from pathlib import Path
import json,csv
from decimal import Decimal as D
root=Path(__file__).resolve().parents[1]
def read(p):return (root/p).read_text(encoding='utf-8')
def check(ok,label):
    if not ok:raise ValueError(label)
d=json.loads(read('fixtures/abuja.json'))
check(d['mode']=='simulation' and d['external_release'] is False and d['site_eligibility']=='unverified','scope')
c=d['common']
rows=[dict(c,**x) for x in d['synthetic_demand']]
def internal(rows,disclosure_risk=False):
    accepted={}
    for x in rows:
        if x.get('withdrawn',True) or x.get('expiry','')<=d['as_of']:continue
        if any(x.get(k)!=c[k] for k in ('product','route','basis','period','scope')):continue
        key=x['end_use']
        if key in accepted and accepted[key]!=x:return None
        accepted[key]=x
    grouped={}
    for x in accepted.values():
        grouped[x['group']]=grouped.get(x['group'],0)+x['scm']
    total=sum(grouped.values())
    if disclosure_risk or len(grouped)<d['min_groups'] or max(grouped.values())*100>total*d['max_share_percent']:return None
    return total
check(internal(rows)==internal(rows+rows)==1000000,'duplicate demand')
check(internal(rows,True) is None,'inference')
for fail in [dict(withdrawn=True),dict(expiry=d['as_of']),dict(scope='interview'),dict(group='A'),dict(product='LPG'),dict(route='CNG_truck'),dict(basis='different'),dict(period='other'),dict(scm=3500000)]:
    check(internal(rows[:2]+[dict(rows[2],**fail)]+rows[3:]) is None,'blocked scenario '+str(fail))
check(sum(r['scm'] for r in rows if r['group']!='C')==950000,'withdrawal')
def ratio(costs,unit,comparable=True):
    if not comparable or not unit or unit<0 or not costs or None in costs:return None
    return (D(sum(costs))/100/unit).quantize(D('0.01'))
check([ratio([x['kobo']],x['kwh']) for x in d['power']]==[D('300'),D('186.67')],'power')
check([ratio(x['kobo'],x['km']) for x in d['fleet']]==[150,120],'trips')
check(ratio([4800000,400000],400)==130 and all(z is None for z in (ratio([10],0),ratio([10],None),ratio([10,None],10),ratio([10],1,False))),'incomplete comparison')
for row in csv.DictReader(read('requirements.csv').splitlines()):
    if row['id'][:2] in ('AK','GS','PN','AU','EN'):
        check(row['id']+'   '+row['requirement']+'.' in read('PRD.md'),row['id'])
for a in ('AB0','AB1','AB2'):check('## '+a in read('ABUJA_BUILD_PROMPTS.md'),a)
for tag in ('Gas roadmap','Compare energy costs','₦186.67','₦350,000','Invite my customer','₦0 outstanding'):check(tag in read('website/LitravaEnergies_Preview.html'),tag)
for f in (root/'research').glob('*.csv'):
    grid=list(csv.reader(f.read_text(encoding='utf-8').splitlines()))
    check(all(len(r)==len(grid[0]) for r in grid),str(f))
print('PASS  Abuja sample cohort, suppression, energy, permissions scenarios, prompts and study templates')
