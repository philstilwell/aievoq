"""Spot-check the current issue against the dated source files used in the charts."""
from pathlib import Path
import json
import re
from datetime import date
from html import unescape
import reading_charts as plots
import edition

ROOT = Path(__file__).resolve().parents[1]
def check():
    info=edition.INFO
    content=ROOT/'content'
    manifest=json.loads((content/'migration-manifest.json').read_text())
    panels=json.loads((content/f"key-statistics-v{manifest['version']}.json").read_text())['panels']
    pages={item['source_index']:(ROOT/item['path'][1:]/'index.html').read_text() for item in manifest['pages']}
    stats=(ROOT/'statistics/index.html').read_text()
    for index,kind in [(73,'storm_ranges'),(11,'adoption_trend'),(13,'math_budgets'),(13,'capability_baseline'),(12,'employment_trend')]:
        graphic=plots.diagram(kind,info)
        assert pages[index].count(graphic)==1,kind
        if kind in ('storm_ranges','math_budgets','employment_trend'):
            assert stats.count(graphic)==1,kind
    assert stats.count(plots.diagram('employment_trend',info,'all'))==1
    def plain(s):return ' '.join(unescape(re.sub(r'<[^>]+>',' ',s)).split())
    # A repeated panel must say the same thing as the one in the issue.
    shared=re.findall(r'<aside [^>]*data-panel="([^"]+)"[^>]*>.*?</aside>',stats,re.S)
    assert len(set(shared))==len(shared)==12
    clean_pages=[re.sub(r' id="reading-[0-9]+"','',s) for s in pages.values()]
    for key in shared:
        box=re.search(r'<aside [^>]*data-panel="'+re.escape(key)+r'"[^>]*>.*?</aside>',stats,re.S)[0]
        assert any(box in html for html in clean_pages),('Statistics page differs from the issue',key)
    intros=re.findall(r'<div class="concept-intro">.*?</div>',stats,re.S)
    assert len(intros)==8
    for opening in intros:
        assert any(plain(opening) in plain(html) for html in pages.values()),plain(opening)
    def table(index,cls):
        pattern=r'<div class="article-table reading-table '+cls+r'".*?</table></div>'
        markup=re.findall(pattern,pages[index],re.S)
        assert len(markup)==1,cls
        if index in (11,15) or (index==66 and cls.startswith('ref-share')):
            assert stats.count(markup[0])==1,cls
        return [[plain(x) for x in re.findall('<td[^>]*>(.*?)</td>',line)] for line in re.findall('<tr>(.*?)</tr>',markup[0])[1:]]
    groups=table(66,'ref-share')+table(66,'ref-share missing-labels')
    ref=plots.records('2026-12-19/referrals.csv')
    for provider,*values in groups:
        for month,value in zip(('2026-09','2026-10','2026-11'),values,strict=True):
            row=next(r for r in ref if r['month']==month and r['provider']==('Google Gemini' if provider=='Gemini' else provider))
            assert value==f"{float(row['share_pct']):.2f}%"+('*' if provider!='Google' and month!='2026-09' else '')
    assert len(groups)==4
    assert 'href="/issues/2026-q4/neighboring-habitats/#watch-reading-the-river-gauge"' in pages[66]
    finances=plots.records('2026-12-19/revenue.csv')
    for unit,amount,change,annual in table(15,'money-rows stack-rows'):
        a,b=[r for r in finances if unit.startswith(r['company'])][-2:]
        precision=1 if b['amount_precision_usd_billion']=='0.1' else 3
        left,right=map(lambda t:float(t['revenue_usd_billion']),(a,b))
        assert amount==f'{left:.{precision}f} → {right:.{precision}f}'
        assert change==('≈ ' if precision==1 else '')+f'{100*(right/left-1):+.1f}%'
        assert annual==' → '.join(r['reported_yoy_growth_pct']+'%' for r in (a,b))
        assert unit.endswith(' → '.join(date.fromisoformat(r['period_end']).strftime('%b %-d') for r in (a,b)))
    survey=plots.records('2026-12-19/census.csv')
    for values,r in zip(table(66,'census-rows stack-rows'),survey,strict=True):
        assert values[2:]==[r['recent_use_pct']+'%',r['expect_use_next_6_months_pct']+'%']
    assert table(11,'census-rows stack-rows')[-1][2:]==values[2:]==[m['value'] for m in panels['adoption']['metrics']]
    for values,r in zip(table(12,'job-rows'),plots.payroll(),strict=True):
        assert values[1:]==[plots.signed(r[key]) for key in ('all_high_yoy_pct','all_least_yoy_pct')]
    for part in (4,5):
        assert len(table(part,'field-questions stack-rows'))==6
        assert all(line[0].endswith('?') for line in table(part,'field-questions stack-rows'))
    record=[r for r in plots.records(info['forecastbench_download']) if r['use']=='issue snapshot']
    for row,metric in zip(record,panels['forecast-race']['metrics'],strict=True):
        assert metric['value']==row['Overall'] and row['N'] in metric['label']
        assert '–'.join(map(str,json.loads(row['Overall 95% CI']))) in panels['forecast-race']['limits']
    for k in ('Market','Dataset'):
        for r in record:assert f"{r[k]} ({r['N '+k.lower()]} questions)" in plain(pages[73])
    assert all(phrase in text for text in [pages[34],stats] for phrase in ['15% more','19% longer'])
    assert '41 of 41' in pages[63]
    import csv
    with (edition.ROOT/'statistics/data'/edition.INFO['access_download']).open() as f:
        waits=[int(r['elapsed_calendar_days']) for r in csv.DictReader(f) if r['interval']=='ongoing']
    assert all(f"{n} day{'s' if n!=1 else ''} so far" in pages[79] for n in waits)
    assert 'Not yet available' in pages[60]
    # Protect the two ballot presentations and the original alternatives in the revision table.
    register = json.loads((ROOT/'forecasts/data'/info['forecast_register']).read_text())
    older = json.loads((ROOT/'forecasts/data/forecast-register-2026-12-30.json').read_text())
    codes = list(info['ballot'])
    expected = {f['id'][-3:]:round(f['probability']*100) for f in register['forecasts']}
    assert list(expected)==codes and len(expected)==8
    for html in (pages[59],(ROOT/'forecasts/index.html').read_text()):
        ballot = html.split('id="reader-ballot"',1)[1].split('</section>',1)[0]
        assert '4.91%' not in ballot and '95.16%' not in ballot
        assert dict(re.findall(r'aria-labelledby="prompt-(\w+)" data-odds="(\d+)"',ballot))=={k:str(n) for k,n in expected.items()}
    changes=table(59,'forecast-change')
    for row,card in zip(changes,(older,register),strict=True):
        assert row[1:]==[f"{f['probability']:.0%}" for f in card['forecasts']]
    assert pages[59].index('id="reader-ballot"')<pages[59].index('id="key-forecast-register"')
    assert pages[59].index('<h3 id="q04-')<pages[59].index('<h3 id="q01-')
    visits=plots.records('2026-12-30/chatbot-visits.csv')
    daily={x['period']:x['share_pct']+'%' for x in visits if x['frequency']=='daily'}
    monthly={x['period']:x['share_pct']+'%' for x in visits if x['frequency']=='monthly'}
    assert [m['value'] for m in panels['river']['metrics']]==[daily[key] for key in ('2026-11-30','2026-12-01','2026-12-02')]
    assert 'Partial month' in next(r['status'] for r in visits if r['period']=='2026-12')
    for html in (pages[66],stats):
        assert html.count(edition.referral_chart())==1 and monthly['2026-12'] in html
    assert monthly['2026-12'] in pages[59] and monthly['2026-11'] in pages[66]

    # Compare rates in a fixed pool of search, social and chatbot referrals.
    from decimal import Decimal as D
    mix='2026-12-31/referral-mix.csv'
    rates=plots.records(mix)
    assert [x['date'] for x in rates]==['2026-11-30','2026-12-01','2026-12-02']
    for row in rates:
        pct=D(row['chatgpt_pct_of_chatbot'])
        assert daily[row['date']]==f'{pct:.2f}%'
        other=D(row['chatbot_pct_of_three_routes'])*(100-pct)
        assert D(row['other_chatbots_est_per_10000'])==round(other,1) and round(other)==7
    assert [round(100-D(r['chatgpt_pct_of_chatbot'])) for r in rates[::2]]==[95,6]
    assert mix in pages[15] and 'Of every 10,000 visits traced' in plain(pages[15]) and 'about seven' in plain(pages[15]) and '95% to 6%' in plain(pages[15])
    assert 'What changed for the other chatbots?' in edition.referral_chart()
