"""Offline examples only."""
from pathlib import Path
import json
v=json.loads((Path(__file__).resolve().parents[1]/'fixtures/enterprise.json').read_text())
def check(ok):
    if not ok:raise ValueError('Enterprise example mismatch')
total,*rejected,eligible=v['batch']
check(v['mode']=='simulation' and total-sum(rejected)==eligible==180)
check(len({(b,s) for _,b,s in v['invites']})==1)
i=v['invoice']
bal=i['rate_kobo']*i['order_l']
check(bal-sum(i['receipts_l'])*i['rate_kobo']==65000000)
seen={}
for k,due,expected in i['events']:
    if k not in seen:
        seen[k]=due
        bal-=due
    check(seen[k]==due and bal==expected)
start,billed,paid,credits,disputed,out,clear=v['statement']
check(start+billed-paid-credits==out and out-disputed==clear)
for origin,mode,bid,award,bill,qty,held,target in v['fees']:
    check(target == 0 and 0 <= held <= qty)
print('PASS  Enterprise invoices, replay, reversal, private invitations, statements and fee examples')
