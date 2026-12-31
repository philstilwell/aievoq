"""Build the Q4 comparison file from frozen source tables. Run directly to seal it once."""
import csv
import io
import json
from datetime import date
from decimal import Decimal
from pathlib import Path

DATA = Path(__file__).resolve().parents[1] / 'statistics/data'
AS_OF = '2026-12-29'
OUTPUT = 'quarterly/2026-Q4-through-' + AS_OF + '.csv'
NAMES = {'employer_use':'Employers using AI', 'frequent_use':'Employees using AI often',
         'payroll_high':'Jobs most exposed to AI', 'payroll_low':'Jobs least exposed to AI'}


def records(file):
    with (DATA/file).open(encoding='utf-8-sig', newline='') as src:
        yield from csv.DictReader(src)


def compare(rows):
    """Compare adjacent endpoints only. Keep point changes separate from growth rates."""
    previous = {}
    ordered = sorted(rows, key=lambda x: (x['metric'], x['start']))
    for x in ordered:
        year, month = map(int, x['start'][:7].split('-'))
        q = year*4 + (month-1)//3
        for tag in (x['start'], x['end']):
            day = date.fromisoformat(tag+'-01' if len(tag)==7 else tag)
            assert day.year*4 + (day.month-1)//3 == q
        assert x['start'] <= x['end'] <= x['published'] <= x['evidence_through']
        assert not x['retrieved'] or x['published'] <= x['retrieved'] <= x['evidence_through']
        assert x['unit'] in ('percent','percent year on year')
        assert Decimal(x['value']).is_finite()
        x.update(quarter=f'{year}-Q{q%4+1}', previous_quarter='', change_points='', comparison='')
        if x['status'] == 'interim':
            x['comparison'] = 'Within quarter only'
            continue
        assert x['status'] == 'endpoint'
        k = (x['metric'], q)
        if k in previous:
            raise ValueError('Duplicate quarter endpoint: '+str(k))
        prev = previous.get((x['metric'], q-1))
        previous[k] = x
        if not prev:
            x['comparison'] = 'No prior endpoint'
        elif any(x[f] != prev[f] for f in ('definition','unit','population','selection')):
            x['comparison'] = 'Series break'
        else:
            x['comparison'] = 'Comparable'
            x['previous_quarter'] = prev['quarter']
            x['change_points'] = str(Decimal(x['value'])-Decimal(prev['value']))
    return ordered


def readings():
    result = []
    def add(metric, definition, population, selection, start, end, value, published, retrieved,
            url, source, status='endpoint', error=''):
        result.append(dict(metric=metric, definition=definition, population=population,
                           selection=selection, start=start, end=end, status=status, value=str(value),
                           unit='percent year on year' if metric.startswith('payroll') else 'percent',
                           standard_error_points=error, published=published, retrieved=retrieved,
                           evidence_through=AS_OF, url=url, frozen_input=source))
    employer = 'US employer businesses in Census survey scope'
    rule = 'Last two-week window wholly inside quarter'
    file = '2026-10-28/adoption-quarter-snapshots.csv'
    for r in records(file):
        if r['period'].startswith('Q'):
            add('employer_use','btos-business-ai',employer,rule,r['reference_start'],r['reference_end'],
                r['recent_pct'],r['published'],'2026-10-27','https://www.census.gov/hfp/btos/downloads/National.xlsx',
                file,error=r['recent_se_pp'])
    file = '2026-12-19/census.csv'
    for r in records(file):
        add('employer_use','btos-si',employer,rule,r['observation_start'],r['observation_end'],
            r['recent_use_pct'],r['published_on'],r['retrieved_on'],r['source'],file,'interim',r['recent_se_pp'])
    people = 'U.S. employees aged 18+ working for organizations'
    wave = 'Gallup quarterly survey, a few times a week or more at work'
    file = '2026-10-30/human-adoption-2026-10-30.json'
    info = json.loads((DATA/file).read_text())
    r = info['sources']['99']
    chart = info['charts']['human_frequency']['rows'][1]
    assert chart['label'] == 'A few times a week or more'
    add('frequent_use','gallup-weekly-1',people,wave,'2026-02-04','2026-02-19',
        chart['values'][0],r['published'],'',r['url'],file)
    file = '2026-12-21/human_frequency-2026-12-21.csv'
    for r in records(file):
        if r['measure'] == chart['label']:
            assert r['population'] == people
            start,end = {'May 2026':('2026-05','2026-05'),'August 5–19, 2026':('2026-08-05','2026-08-19')}[r['observation']]
            add('frequent_use','gallup-weekly-1',people,wave,start,end,r['percent'],
                r['publication_or_update'],r['retrieved'],r['source_url'],file)
    def payroll(month, high, low, gap, publication, retrieval, url, f):
        assert Decimal(high)-Decimal(low) == Decimal(gap)
        for group, value in [('high',high),('low',low)]:
            add('payroll_'+group,'adp-canaries-1','US payroll jobs, ADP analysis, ages 22–25, '+group+' exposure',
                'Quarter-end month',month,month,value,publication,retrieval,url,f,
                'endpoint' if int(month[-2:])%3 == 0 else 'interim')
    file = '2026-10-28/employment-monthly.csv'
    for r in records(file):
        payroll(r['month'],r['young_high_yoy_pct'],r['young_least_yoy_pct'],r['young_gap_pp'],
                r['published'],'',r['source'],file)
    file = '2026-12-19/employment.csv'
    for r in records(file):
        if r['age_group'] == '22–25':
            payroll(r['observation'],r['high_exposure_pct'],r['least_exposed_pct'],r['difference_pp'],
                    r['published_on'],r['retrieved_on'],r['source'],file)
    return compare(result)


def snapshot(seal=False):
    rows = readings()
    out = io.StringIO()
    writer = csv.DictWriter(out,fieldnames=rows[0].keys(),lineterminator='\n')
    writer.writeheader()
    writer.writerows(rows)
    path = DATA/OUTPUT
    if seal and not path.exists():
        path.parent.mkdir(exist_ok=True)
        with path.open('x',encoding='utf-8',newline='') as f:
            f.write(out.getvalue())
    if path.read_bytes() != out.getvalue().encode():
        raise ValueError('Frozen readings differ. Issue a new dated snapshot and record the revision.')
    return rows


def fmt(value, unit, sign=False):
    num = Decimal(value)
    val = f'{num:+.1f}' if sign and num else f'{num:.1f}'
    return val.replace('-','−').removesuffix('.0')+unit


def render_record():
    from issue_baselines import render_baselines
    rows = snapshot()
    ends = {(x['metric'],x['quarter']):x for x in rows if x['status']=='endpoint'}
    def pair(q):
        cur = f'2026-Q{q}'
        last = f'2026-Q{q-1}'
        table = ''
        for key, name in NAMES.items():
            a,b = ends.get((key,last)),ends.get((key,cur))
            def cell(r):
                if not r:
                    return '<td><span class="qr-empty">—</span></td>'
                return '<td>'+fmt(r['value'],'%',key.startswith('payroll'))+'</td>'
            delta = '<span class="qr-empty">—</span>'
            if b and b['comparison']=='Comparable':
                delta = fmt(b['change_points'],'',True)
            table += f'<tr><th scope="row">{name}</th>{cell(a)}{cell(b)}<td>{delta}</td></tr>'
        dates = {2:'Mar 9–22 and Jun 15–28 · Feb 4–19 and May · June only',
                 3:'Jun 15–28 and Sep 7–20 · May and Aug 5–19 · June and September'}[q]
        insight = {2:'The employee survey rose two points. The payroll series in this record starts in June, so there is no earlier figure to compare.',
                   3:'A smaller decline still means fewer jobs. In the most exposed occupations, employment fell 4.3% in June and 3.7% in September compared with a year earlier.'}[q]
        return f"""<div class="qr-pair qr-{q}"><table aria-label="Quarter {q-1} to quarter {q}, 2026">
        <thead><tr><th scope="col">U.S. measures</th><th scope="col">Q{q-1}</th><th scope="col">Q{q}</th><th scope="col">Change<br>in points</th></tr></thead>
        <tbody>{table}</tbody></table><p class="qr-dates"><b>Survey and payroll dates</b> in row order<br>{dates}</p>
        <p class="qr-insight">{insight}</p></div>"""
    recent = [r for r in rows if r['quarter']=='2026-Q4' and r['metric']=='employer_use']
    assert [r['end'] for r in recent] == ['2026-10-18','2026-11-01','2026-11-15','2026-11-29']
    marks = ''.join(f'<li><strong>{fmt(r["value"],"%")}</strong><span style="--percent:{r["value"]}%"></span>{d}</li>'
                    for r,d in zip(recent,('Oct 18','Nov 1','Nov 15','Nov 29')))
    return f"""<!-- quarterly record --><section id="quarterly-record" aria-labelledby="qr-title">
    <header><p class="qr-over">Quarter by quarter &nbsp; / &nbsp; 2026</p><h2 id="qr-title">What changed?</h2>
    <p>Who used AI this quarter? Could it do the same job twice? What did a good result cost?</p></header>
    <div class="qr-body">{render_baselines()}
    <div class="reading-block"><p class="measure-label">Earlier readings &nbsp; / &nbsp; 2026</p>
    <h3>Businesses, employees and jobs</h3>
    <p>A business can buy AI for everyone while only a handful of people use it. These U.S. surveys count different groups.</p>
    <fieldset><legend>Compare two quarters</legend>
    <input type="radio" name="qr-range" id="qr-early"><label for="qr-early">Q1 → Q2</label>
    <input type="radio" name="qr-range" id="qr-late" checked><label for="qr-late">Q2 → Q3</label>
    {pair(2)}{pair(3)}</fieldset>
    <p>Frequent use means at least a few times a week at work. The two jobs rows track payrolls for ages 22–25 against the same month a year earlier. A dash means no reading here. Moving from 30% to 32% adds two percentage points.</p>
    <h3>When the Census Bureau changed its question</h3><p>The Census Bureau changed how it described AI. These four surveys use the new wording. Each bar shows the share of U.S. employers reporting AI use in the two weeks ending on that date.</p>
    <ol class="qr-bars" aria-label="Employer use on a zero to 100 percent scale">{marks}</ol>
    <p>All four estimates fell within a single percentage point. Sampling alone could account for small differences. The final Q4 Census window, Gallup employee survey and December ADP payrolls were still pending on December 29.</p>
    <details><summary>Check the sources and dates</summary><p>For employers, take the last complete two-week window inside each quarter. For employees, take Gallup’s survey for that quarter. For jobs, use the final month. These are snapshots. A result released in November can describe August.</p>
    <p><a href="#census-compare">Census Bureau · employers</a> &nbsp; <a href="#human-adoption">Gallup · employees</a> &nbsp; <a href="#employment">ADP · payrolls</a></p>
    <p>The file includes the sample dates, publication dates, available retrieval dates, survey errors where recorded and source links. A missing date or error stays blank. May has month precision.</p></details>
    <a class="qr-file" href="/statistics/data/{OUTPUT}" download>Download the quarterly record (CSV) ↓</a></div>
    <div id="work-test"><p class="qr-over">Try it &nbsp; / &nbsp; A worked example</p><h3>What did a finished job cost?</h3>
    <p>Imagine two assistants each tackling 100 jobs. The first batch costs $90 including retries and human review. Only 60 jobs pass inspection. Each usable result costs $1.50. The second batch costs $100. How many jobs have to pass to beat the first?</p>
    <div class="qr-demo" hidden><label for="qr-jobs">Jobs accepted from the second batch</label>
    <input id="qr-jobs" type="range" min="0" max="100" value="80" step="1">
    <output for="qr-jobs" id="qr-result"></output></div>
    <details><summary>What would make it a fair test?</summary><p>The second batch needs 67 successes. At 66 the cost is still above $1.50. Keep the task mix, deadline, permission rules and quality checks fixed. Report the share completed, the share without rescue and the minutes of human work per success. Repeat each job three times, then change one condition and see which jobs fail.</p></details>
    </div></div></section><!-- /quarterly record -->"""


if __name__ == '__main__':
    print(len(snapshot(seal=True)), 'observations verified')
