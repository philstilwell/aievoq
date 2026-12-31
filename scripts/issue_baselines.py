"""Issue 01. Keep the original readings immutable and rebuild every displayed comparison."""
import csv
import io
import json
from datetime import date
from decimal import Decimal as D
from pathlib import Path
from workplace_dip import workplace_dip

DATA = Path(__file__).resolve().parents[1] / 'statistics/data'
STAMP = '2026-12-30'
ROOT = DATA / STAMP
DOWNLOAD = '/statistics/data/'+STAMP+'/'
FROZEN = DATA / '2026-12-31' / 'issue-record.csv'
EPOCH = 'https://github.com/epoch-research/LeanOpenProblems-results/tree/92d87bf2d98fbdde7027ff6ad7e0bdaddcd1a4fb'
RPS = 'RPSGENAIUSAGESHARE'
RATES = ['ALL','LWALL','EDLWALL','WORK','LWWORK','EDLWWOR']


def rows(name):
    with (ROOT/name).open(encoding='utf-8-sig',newline='') as f:
        return list(csv.DictReader(f))


def adoption():
    data = rows('us-adoption.csv')
    periods = ['2025-Q4','2026-Q1','2026-Q2','2026-Q3','2026-Q4']
    assert len(data)==30
    series = {}
    for code in RATES:
        group = [r for r in data if r['series']==RPS+code]
        assert [r['quarter'] for r in group]==periods
        assert len({(r['population'],r['measure'],r['updated'],r['source']) for r in group})==1
        series[code] = {r['quarter']:D(r['percent']) for r in group}
    for period in periods:
        for k in [0,3]:
            a,b,c = [series[x][period] for x in RATES[k:k+3]]
            assert 100 >= a >= b >= c >= 0
    return series


def ledger():
    results = []
    def add(key,topic,value,unit,scope,observed,published,source,rule,kind,
            num='',den='',retrieved=STAMP,prior='',year='',version='1',note=''):
        assert not published or not retrieved or published[:10] <= retrieved
        assert D(value).is_finite()
        assert prior=='' or kind=='quarterly survey'
        assert not den or D(den)>0
        results.append(dict(edition='2026-Q4',metric=key,definition_version=version,topic=topic,
            basis=kind,observation=observed,publication_or_update=published,retrieved=retrieved,
            qualifier={'Approximate':'approximate','Strictly greater than':'above','Lower bound':'at least'}.get(note.split('.')[0],''),value=value,unit=unit,numerator=num,denominator=den,population_or_method=scope,
            q3_2026=prior,change_points=D(value)-D(prior) if prior!='' else '',
            q4_2025=year,year_change_points=D(value)-D(year) if year!='' else '',
            comparison_rule=rule,notes=note,source=source))
    history = adoption()
    for r in rows('us-adoption.csv'):
        if r['quarter']!='2026-Q4':
            continue
        code = r['series'][len(RPS):]
        rule = 'Repeat this RPS question on this population. Compare unrounded estimates.'
        detail = 'Daily means every workday for work or every day for other use.' if code=='EDLWALL' else ''
        add(r['series'],'Adoption',r['percent'],'percent',r['population']+' / generative AI / '+r['measure'],
            '2026-Q4 (November wave)',r['updated'],r['source'],rule,'quarterly survey',
            prior=history[code]['2026-Q3'],year=history[code]['2025-Q4'],note=detail)
    hours = rows('work-hours.csv')
    assert len(hours)==10
    for code in ('RPSGENAIASSISTWRKHRSALL','RPSGENAITSALL'):
        parts = [r for r in hours if r['series']==code]
        assert [r['quarter'] for r in parts]==list(history['ALL'])
        r = parts[-1]
        add(code,'Work time',r['percent'],'percent',r['population']+' / '+r['measure'],
            '2026-Q4 (November wave)',r['updated'],r['source'],
            'Use same RPS question, time ranges and denominator. Include nonusers at zero.',
            'quarterly survey',prior=D(parts[-2]['percent']),year=D(parts[0]['percent']),
            note='Worker estimates. No job-level time tracking or measured productivity gain.')
    q = rows('../quarterly/2026-Q4-through-2026-12-29.csv')
    for key in ['employer_use','payroll_high','payroll_low']:
        r = max((x for x in q if x['metric']==key),key=lambda z:z['end'])
        assert r['status']=='interim'
        obs = r['end'] if r['start']==r['end'] else r['start']+' to '+r['end']
        add(key,'Adoption' if key=='employer_use' else 'Employment',r['value'],r['unit'],r['population'],
            obs,r['published'],r['url'],r['selection']+' on the same definition. Await final period.',
            'interim',retrieved=r['retrieved'],version=r['definition'],
            note='Standard error 0.35 points. Revised question.' if key=='employer_use' else 'Exposure does not establish cause.')
    raw = rows('erdos-trials.csv')
    assert len(raw)==len(set(r['item'] for r in raw))==68
    for r in raw:
        line = r['trials_01_to_32']
        assert len(line)==32 and set(line)<=set('Y.') and line.count('Y')==int(r['prerelease_successes'])
        assert r['postrelease_pass'] in {'0','1'} and D(r['postrelease_model_usd'])>=0
    passed = sum(int(r['postrelease_pass']) for r in raw)
    spent = sum(D(r['postrelease_model_usd']) for r in raw)
    missed = sum(D(r['postrelease_model_usd']) for r in raw if r['postrelease_pass']=='0')
    counts = [int(r['prerelease_successes']) for r in raw]
    assert (passed,spent,missed,sum(counts))==(8,D('18944.406488'),D('18013.5897508'),198)
    for k,v,n in [('first',passed,68),('first_three',sum(r['trials_01_to_32'].startswith('YYY') for r in raw),68),
                  ('all_32',counts.count(32),68),('any_32',68-counts.count(0),68),('attempts',sum(counts),2176),
                  ('usd_per_pass',spent,passed),('miss_spend',missed,spent)]:
        money = k=='usd_per_pass'
        scope = 'FrontierMath Erdos 68 / GPT-6.2 Astra / nominal USD 300 per attempt / '
        scope += 'one attempt at release rates' if k in ('first','usd_per_pass','miss_spend') else '32 attempts at earlier rates in sorted run directory order'
        add('erdos_'+k,'Cost' if k in ('usd_per_pass','miss_spend') else 'Capability' if k=='first' else 'Reliability',
            round(v/n,6) if money else round(100*D(v)/n,6),'USD per accepted proof' if money else 'percent',scope,
            'run dates unconfirmed','2026-12-16',EPOCH,'Same set, verifier, tools, price basis, trial order and budget. Report fresh tasks separately.',
            'technical report',v,n,note='Data commit Dec 15. Logged model charges exclude human labor. The two experiments use different rates.')
    for label,score in [('whole',0),('steps',38.5)]:
        add('handsoff_'+label,'Human help',str(score),'percent','Opus 5.5 with Claude Code, 24 hours per project, no human rescue',
            'run dates unconfirmed','2026-12-01','https://arxiv.org/abs/2612.01122','Same 32 projects, initial brief, software, limits and checks.',
            'preprint',0 if label=='whole' else '',32 if label=='whole' else 388,
            note='Table 2 and section 4.2. Subtask percentage as reported, no count inferred.')
    tasks = rows('agentperturb.csv')
    assert len({x['model'] for x in tasks})==len(tasks)==10
    perf = [round(sum(D(x['toolathlon_'+c+'_pct']) for x in tasks)/10,1) for c in ('original','changed')]
    assert perf==[D('25.0'),D('18.4')],perf
    for label,v in zip(['original','changed','difference'],[*perf,perf[1]-perf[0]]):
        add('toolathlon_'+label,'Adaptability',v,'percentage points' if label=='difference' else 'percent',
            'Mean across ten models. 25 of 79 tasks with complete coverage, 12 variations each.',
            'run dates unconfirmed',tasks[0]['published'],tasks[0]['report'],'Keep model list, tools, tasks and changes fixed. Changed minus original.',
            'preprint',note='AgentPerturb Table 1 and Appendix A. Within-test comparison. No individual win or loss counts inferred.')
    for key,val in [('more',21),('less',23)]:
        add('review_time_'+key,'Human help',val,'percent','US employees 18+ in organizations using AI at least a few times a week at work',
            '2026-08-05 to 2026-08-19','2026-11-16','https://www.gallup.com/workplace/716585/ai-changing-employees-spend-time-work.aspx',
            'Repeat Gallup question on checking and correcting among frequent users. Direction only.',
            'prior-quarter survey',note='Reported in Q4. Subgroup count not supplied here.')
    for key,val,base in [('objections',6,'consequential design decisions made by Codex'),('after_six_hours',35,'subsequent objections to those decisions')]:
        add('codex_'+key,'Human help',val,'percent','Internal OpenAI research / '+base,'2026-10 to 2026-11',
            '2026-12-18','https://openai.com/index/human-oversight-of-ai-research/','Keep classification and follow-up period fixed.',
            'supplier study',note='Approximate. An unchallenged decision may still be wrong.')
    for x in rows('claude-code.csv'):
        if x['metric_id']=='collaboration_bucket_augmentation_pct':
            add('claude_augmentation','Human help',x['value'],'percent','Global user-initiated Claude Code sessions, Free/Pro/Max, excluding unclassified',
                x['date_start'][:7],x['published'],x['source'],'Repeat same classification, service, sample and month length convention.',
                'supplier month',version='v1.0',note='Anthropic Economic Index CC BY. Iteration, learning or validation.')
    for x in rows('../2026-12-31/model-access.csv'):
        if x['interval']=='ongoing':
            days = (date.fromisoformat(x['observed_on'])-date.fromisoformat(x['restricted_notice'])).days
            assert days==int(x['elapsed_calendar_days'])
            add('access_'+x['model'].lower().replace(' ','_'),'Access',days,'elapsed days',x['market']+' / '+x['model']+' / '+x['terms'],
                x['observed_on'],x['restricted_notice'],x['sources'],'Count calendar days to ordinary paid availability or the next cutoff.',
                'open wait',retrieved=x['observed_on'],note='Lower bound. Selected cases only. Publication date is first restricted notice.')
    for x in rows('../research-checks-2026-12-31-0709pt.csv'):
        if x['series']=='contact' and x['measure']!='Authors contacted':
            add('science_'+('replies' if x['measure']=='Author replied' else 'acknowledged'),'Research',x['percent'],'percent',
                'Science Audit / '+x['measure']+' / selected papers with author contact. '+x['scope'],x['observation_start']+' to '+x['observation_end'],
                x['as_of'],x['source'],'Follow this cohort at a common age. Do not infer fraud from a reply.',
                'interim cohort',x['papers'],x['denominator'],x['retrieved_on'])
    fiscal = rows('../2026-12-19/revenue.csv')
    for company in sorted({x['company'] for x in fiscal}):
        x = max((r for r in fiscal if r['company']==company),key=lambda r:r['period_end'])
        for col,unit in [('revenue_usd_billion','USD billion'),('reported_yoy_growth_pct','percent year on year')]:
            add(company.split()[0].lower()+'_'+col,'Neighboring markets',x[col],unit,company+' / '+x['metric']+' / '+x['period'],
                'period ending '+x['period_end'],x['published_on'],x['source_url'],'Use the same fiscal calendar, business perimeter and company rounding.',
                'company report',retrieved=x['retrieved_on'],note='Revenue is not a measure of AI attribution.')
    for key,hours,rate in [('short','2 to 4',46),('long','4 to 8',35)]:
        add('research_unaided_'+key,'Human help',rate,'percent','OpenAI research tasks estimated at '+hours+' hours of human work. Completed without intervention.',
            '2026-10','2026-11-18','https://openai.com/index/research-acceleration-jagged-frontier/',
            'Keep original method and duration bands. Check for changes in tasks delegated.',
            'supplier estimate',note='Original November text. December 23 update revises methods. Do not join the two releases.')
    early = json.loads((DATA/'article-panels-2026-10-28.json').read_text())
    for ref,metric,price in zip(('4','7'),('haiku55','terra61'),early['panels']['prices']['metrics']):
        add('basket_'+metric,'Cost',price['value'].strip('$'),'USD',price['label']+' / standard 1M input and 250k output tokens, prompts up to 100k',
            '2026-10-28','',early['sources'][ref]['url'],'Repeat same tier, model, billed quantities and currency. No discounts or extras.',
            'list price',retrieved='2026-10-28',note='A text basket measures prices, not cost per completed job.')
    add('electricity_world','Resources',early['panels']['energy']['metrics'][0]['value'].split()[0],'TWh',
        'World data centers, including non-AI loads','2025','2026',early['sources']['74']['url'],
        'Update annually, separate forecast revisions from estimates. Never interpolate quarters.',
        'annual estimate',retrieved='',note='International Energy Agency. Preserved in October 28 snapshot.')
    for x in rows('../disclosures-2026-12-22.csv'):
        if x['observation_end']<'2026-09-30' or x['status']=='forecast':
            continue
        key = (x['company']+'_'+x['metric']).lower().replace(' ','_').replace('-','_')
        flag = {'~':'Approximate','>':'Strictly greater than'}.get(x['value'][0],'')
        add(key,'Demand',x['value'].lstrip('~>'),x['unit'],x['company']+' / '+x['metric']+' / '+x['scope'],
            'period ending '+x['observation_end'],x['published_on'],x['source'],'Keep company, fiscal window, definition and scope fixed.',
            'company '+x['status'],retrieved=x['retrieved_on'],note=flag)
    for x in rows('../publisher-clicks-2026-12-22.csv'):
        add('publisher_'+x['measure'].lower().replace(' ','_').replace('-','_'),'Neighboring markets',x['value'],x['unit'],
            x['denominator']+'. '+x['scope'],x['observed_from']+' to '+x['observed_to'],x['last_updated_on'],x['source'],
            'Use identical portfolio, eligibility and coverage. This window crosses quarters.','publisher sample',retrieved=x['retrieved_on'])
    assert len({(x['metric'],x['observation']) for x in results})==len(results)
    return results


def freeze(create=False):
    data = ledger()
    f = io.StringIO()
    w = csv.DictWriter(f,fieldnames=data[0],lineterminator='\n')
    w.writeheader()
    w.writerows(data)
    if create and not FROZEN.exists():
        with FROZEN.open('x',encoding='utf-8',newline='') as out:
            out.write(f.getvalue())
    if FROZEN.read_text()!=f.getvalue():
        raise ValueError('Baseline file disagrees with sources. Check the change and use a new dated file.')
    return {x['metric']:x for x in data}


def render_baselines():
    data = freeze()
    def get(key):
        return data[key]['value']
    def comparison(period,title):
        parts = []
        for i,code in enumerate(RATES):
            item = data[RPS+code]
            prior,current = item[period],D(item['value'])
            delta = current-prior
            places = 2 if 0 < abs(delta) < D('.1') else 1
            name = ['Any use','Past week','Daily','Any use','Past week','Every workday'][i]
            if i in (0,3):
                group = ('All adults · Any purpose' if i==0 else 'Employed adults · For work')
                parts.append(f'<tr class="qr-sub"><th scope="rowgroup" colspan="4">{group}</th></tr>')
            change = f'{delta:+.{places}f}'.replace('-','−')
            parts.append(f'<tr><th scope="row">{name}</th><td>{prior:.1f}%</td><td>{current:.1f}%</td><td>{change}</td></tr>')
            if i==2:
                parts.append('</tbody><tbody>')
        parts.append('</tbody><tbody><tr class="qr-sub"><th scope="rowgroup" colspan="4">Share of all work hours</th></tr>')
        for code,label in [('RPSGENAIASSISTWRKHRSALL','AI use'),('RPSGENAITSALL','Time saved')]:
            item=data[code]
            prior,current=item[period],D(item['value'])
            change=f'{current-prior:+.2f}'.replace('-','−')
            parts.append(f'<tr><th scope="row">{label}</th><td>{prior:.2f}%</td><td>{current:.2f}%</td><td>{change}</td></tr>')
        return f"""<div class="survey-pair survey-{period}">
        <table aria-label="Use of generative AI, {title} to Q4 2026"><thead><tr>
        <th scope="col">U.S. ages<br>18–64</th><th scope="col">{title.replace(" ","<br>")}</th><th scope="col">Q4<br>2026</th>
        <th scope="col">Change<br>in points</th></tr></thead><tbody>{''.join(parts)}</tbody></table></div>"""

    proof = []
    for row in sorted(rows('erdos-trials.csv'),key=lambda r:(-int(r['prerelease_successes']),int(r['item'].split('.')[0][5:]))):
        wins = int(row['prerelease_successes'])
        if not wins:
            continue
        label = row['item'].split('.')[0][5:]+(' (i)' if row['item'].endswith('.i') else '')
        marks = ''.join('<i class="hit"></i>' if x=='Y' else '<i></i>' for x in row['trials_01_to_32'])
        proof.append(f'<li><span>{label}</span><span class="trials" aria-hidden="true">{marks}</span><b>{wins}/32</b></li>')
    assert len(proof)==10
    billing = data['erdos_usd_per_pass']
    share = get('erdos_miss_spend')
    changed = get('toolathlon_changed')
    return f"""
    <div id="issue-readings">
    <p class="measure-label">01 &nbsp; / &nbsp; The November survey</p>
    <h3>Did AI use at work keep up?</h3>
    <p>Just over half of American adults aged 18–64 used generative AI in the past week. That share barely moved from Q3. Among employed adults, work use in the past week fell by 2.5 percentage points.</p>
    <fieldset><legend>Compare Q4 2026 with</legend>
    <input type="radio" name="survey-period" id="survey-quarter" checked><label for="survey-quarter">Last quarter</label>
    <input type="radio" name="survey-period" id="survey-year"><label for="survey-year">A year ago</label>
    {comparison('q3_2026','Q3 2026')}{comparison('q4_2025','Q4 2025')}</fieldset>
    <p class="qr-dates">The first six rows count people. The last two count hours. Workers estimated how long they used AI and how much longer the same work would have taken without it. Changes use unrounded estimates.</p>
    <details><summary>Who counted, and when?</summary>
    <p>The U.S. Real-Time Population Survey asked about generative AI. Daily users count in the weekly group. The Q4 survey took place in November. “Past week” means the week before the survey. Daily use means every workday on the job or every day outside work. Small moves may reflect sampling. This measures the share of people using AI. It cannot tell us who kept using it.</p>
    <p>For <a href="{data['RPSGENAIASSISTWRKHRSALL']['source']}">hours using AI</a>, the survey uses the midpoint of the range implied by workers’ answers. For <a href="{data['RPSGENAITSALL']['source']}">time saved</a>, it uses their estimates of additional hours needed without AI. Both measures include nonusers at zero. Neither measures the time spent correcting a finished job.</p>
    <p>Gallup asks employees how often they use AI at work. Its separate series below includes a broader range of AI tools.</p>
    <p><a href="{data[RPS+'LWWORK']['source']}">St. Louis Fed · work use</a> · <a href="{data[RPS+'LWALL']['source']}">All adults</a> · December 22 update · <a href="https://www.genaiadoptiontracker.com/">Survey calendar</a></p></details>
    <a class="qr-file" download href="{DOWNLOAD}us-adoption.csv">Six adoption measures over five quarters (CSV)&nbsp;↓</a>
    <a class="qr-file" download href="{DOWNLOAD}work-hours.csv">Work hours over five quarters (CSV)&nbsp;↓</a>
    </div>
    {workplace_dip(rows, data, DOWNLOAD)}
    <div id="proof-repeat" class="reading-block">
    <p class="measure-label">02 &nbsp; / &nbsp; Repeatability</p>
    <h3>Which problems could it solve again?</h3>
    <p>Epoch AI gave GPT-6.2 Astra 32 tries at each of 68 mathematical problems. A checker had to accept the proof. These ten problems yielded at least once. The other 58 resisted all 32 tries.</p>
    <div class="proof-grid"><p><b>No.</b> <span>Attempt 1 → 32</span> <b>Wins</b></p>
    <ol aria-label="Problems with at least one accepted proof">{''.join(proof)}</ol>
    <p class="trial-key"><i class="hit"></i> Accepted &nbsp; <i></i> Miss</p></div>
    <p class="qr-insight"><strong>Five of 68</strong> passed on each of the first three attempts. Just <strong>three of 68</strong> passed on every attempt. Problem 97 waited until try ten for its first success.</p>
    <details><summary>Why keep both counts?</summary><p>A mathematician needs just one sound proof. Someone depending on the same system day after day cares about consistency. Count the first three numbered runs for a short test and all 32 for a longer one. A miss on any of those runs breaks the streak.</p>
    <p>The repeat test used a $300 budget per try at earlier prices. The one-try test below used release prices. Keep them separate and check fresh problems as solutions become public.</p></details>
    <a class="qr-file" href="{DOWNLOAD}erdos-trials.csv" download>All 68 problems and their attempts (CSV)&nbsp;↓</a>
    </div>
    <div id="proof-bill" class="reading-block">
    <p class="measure-label">03 &nbsp; / &nbsp; Cost of success</p>
    <h3>Who pays for the misses?</h3>
    <p>In a separate test the same model had one try per problem at a budget of $300. Eight proofs passed. The other 60 attempts consumed <strong>{share:.1f}%</strong> of the model bill.</p>
    <div class="bill-graphic"><span style="width:{100-share:.4f}%"></span></div>
    <div class="bill-text"><span>Passes <b>$930.82</b></span><span>Misses <b>$18,013.59</b></span></div>
    <p class="qr-insight"><strong>${billing['numerator']:,.2f} ÷ 8 = ${billing['value']:,.2f} per accepted proof.</strong> That covers the model charges. The cost of human review remains open.</p>
    <p class="qr-dates"><a href="https://epoch.ai/publications/inference-scaling-research-mathematics">Epoch AI · December 16 technical report</a> · Calculations from the <a href="{EPOCH}">recorded attempts</a>. Some runs went slightly over budget.</p>
    </div>
    <div id="changing-conditions" class="reading-block">
    <p class="measure-label">04 &nbsp; / &nbsp; Changing conditions</p>
    <h3>Can the octopus still find the key?</h3>
    <p>Change one detail, such as the description of a tool. Ten AI systems faced 25 tasks and twelve variations of each. Their average success rate fell by <strong>6.6 percentage points</strong>.</p>
    <ol class="qr-bars" aria-label="Average success on a scale of zero to 100 percent">
    <li><strong>{get('toolathlon_original')}%</strong><span style="--percent:25%"></span>Original</li>
    <li><strong>{changed}%</strong><span style="--percent:{changed}%"></span>Altered</li></ol>
    <p class="qr-dates"><a href="{data['toolathlon_original']['source']}">AgentPerturb · October 23 preprint</a> · The study budget covered all versions for 25 of 79 Toolathlon tasks. Both bars come from the same experiment. <a href="{DOWNLOAD}agentperturb.csv" download>Ten model scores (CSV)</a></p>
    </div>
    <div id="human-help" class="reading-block">
    <p class="measure-label">05 &nbsp; / &nbsp; Human help</p>
    <h3>Who had to finish the job?</h3>
    <p>Left alone after the initial instructions, Claude Opus 5.5 with Claude Code earned full marks on <strong>38.5%</strong> of 388 steps in simulated projects. It finished <strong>0 of 32</strong> projects perfectly. Each had a 24-hour limit. <a href="{data['handsoff_whole']['source']}">HandsOffBench · December 1 preprint</a></p>
    <details><summary>Four glimpses of the human workload</summary>
    <p><strong>Finishing alone.</strong> OpenAI estimated that agents finished {get('research_unaided_short')}% of research tasks expected to take a person two to four hours, and {get('research_unaided_long')}% of those expected to take four to eight hours. Researchers chose what to delegate. <a href="{data['research_unaided_short']['source']}">October estimates · November 18 report, original method</a></p>
    <p><strong>Checking.</strong> Among U.S. employees who often used AI at work, 21% reported spending more time reviewing or correcting work and 23% less. <a href="{data['review_time_more']['source']}">Gallup · surveyed August 5–19, reported November 16</a></p>
    <p><strong>Objections.</strong> OpenAI says researchers challenged about 6% of consequential design decisions by Codex. Of those objections, 35% came over six hours later. Silence can hide an unnoticed error. <a href="{data['codex_objections']['source']}">October and November · reported December 18</a></p>
    <p><strong>Collaboration.</strong> Anthropic classified 18.83% of October’s eligible Claude Code sessions as learning, checking or refining work together, down from 20.00% in September. These figures cover classified sessions started by users on personal plans worldwide. <a href="https://www.anthropic.com/research/economic-index-data-release-december-2026">Anthropic Economic Index · December 15</a> · <a href="{DOWNLOAD}claude-code.csv" download>Monthly data (CSV)</a></p>
    <p>We still need a clock. For each accepted job, how many minutes did people spend giving instructions, checking results and fixing mistakes, including the failures?</p></details>
    </div>
    <div id="baseline-file" class="reading-block"><p class="measure-label">06 &nbsp; / &nbsp; Following the evidence</p>
    <h3>Which numbers can we compare next?</h3>
    <p>The survey above already has five quarters. In the experiments, keep the tasks, budget, tools and grading rules fixed. When a test gets too easy, try both tests on the same systems before retiring the old one.</p>
    <p>Other measures have their own clocks. Two <a href="#model-access">access waits</a> were still running on December 31. November <a href="#employment">payrolls</a> are provisional for the quarter. Follow <a href="#neighboring-habitats">company sales</a> by each firm’s financial calendar. The file also includes <a href="#research-integrity">replies from authors</a>, a <a href="#prices">fixed price comparison</a> and <a href="#energy">annual electricity use</a>.</p>
    <a class="qr-file" href="/statistics/data/2026-12-31/issue-record.csv" download>Download {len(data)} measures with dates and sources (CSV)&nbsp;↓</a>
    </div>"""



if __name__=='__main__':
    print(len(freeze(create=True)), 'measures checked')
