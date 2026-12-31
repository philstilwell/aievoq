"""Reconcile the private issue, individual runs, source tables and comparison fields."""
import json
from decimal import Decimal as D
from issue_baselines import ROOT, RPS, DATA, rows, ledger, freeze, render_baselines

data = freeze()
entries = ledger()
assert len(data)==61 and len(entries)==62
assert all(x['source'].startswith('https://') and x['observation'] and x['comparison_rule'] for x in entries)
assert {x['metric'] for x in entries if x['change_points']!=''}=={x['metric'] for x in entries if x['year_change_points']!=''}=={k for k in data if k.startswith("RPSGENAI")}
assert all(x['basis']!='forecast' for x in entries)
assert data['salesforce_attrition_rate']['qualifier']=='approximate'
assert data['adobe_ai_first_revenue']['qualifier']=='above'
assert data['access_gpt-ada']['qualifier']=='at least'
assert [data['erdos_'+k]['numerator'] for k in ('first','first_three','any_32','all_32','attempts')]==[8,5,10,3,198]
for code,now,prior,delta in [('RPSGENAIASSISTWRKHRSALL','4.71','5.31','-0.61'),('RPSGENAITSALL','1.54','2.08','-0.55')]:
    r=data[code]
    assert round(D(r['value']),2)==D(now) and round(r['q3_2026'],2)==D(prior) and round(r['change_points'],2)==D(delta)
assert data['erdos_usd_per_pass']['value']==D('2368.050811')
assert data['toolathlon_difference']['value']==D('-6.6')
assert data['handsoff_steps']['numerator']=='' and data['handsoff_whole']['denominator']==32
assert data['research_unaided_short']['value']==46 and data['research_unaided_long']['value']==35
assert [r['value'] for r in entries if r['metric']=='claude_augmentation']==['20.0','18.83']
assert all(x['change_points']=='' for x in entries if x['basis']!='quarterly survey')
panels=json.loads((DATA.parents[1]/'content/key-statistics-v0.72.json').read_text())['panels']
for code,q,change,annual,panel in [('LWWORK','32.4','-2.5','-2.7',0),('EDLWWOR','9.7','-1.8',None,1)]:
    r=data[RPS+code]
    assert round(D(r['value']),1)==D(q) and panels['census']['metrics'][panel]['value']==q+'%'
    assert round(r['change_points'],1)==D(change)
    if annual:assert round(r['year_change_points'],1)==D(annual)
for ix,code in enumerate(('ALL','LWALL')):
    r=data[RPS+code]
    row=json.loads((ROOT/'human-adoption-2026-12-30.json').read_text())['charts']['human_reach']['rows'][ix]
    assert row['values']==[float(round(D(x),1)) for x in (r['q3_2026'],r['value'])]
    assert D(str(row['change_pp']))==round(r['change_points'],2)
    assert D(rows('human_reach-2026-12-30.csv')[ix*2+1]['percent'])==D(r['value'])
assert render_baselines() in (DATA.parent/'index.html').read_text()
print('61 measures / 62 readings. Eight quarterly series, separate trials, flagged bounds and dated records verified.')
