"""Issue 01. Compare two RPS waves and a separate, shorter poll. Keep scenarios out of the time series."""
from decimal import Decimal as D
from html import escape


def workplace_dip(rows, data, download):
    def pair(code):
        item = data['RPSGENAI'+code]
        return D(item['q3_2026']), D(item['value'])

    weekly = pair('USAGESHARELWWORK')
    daily = pair('USAGESHAREEDLWWOR')
    fall = weekly[0]-weekly[1]
    every = daily[0]-daily[1]
    assisted = pair('ASSISTWRKHRSALL')
    saved = pair('TSALL')
    scenario = saved[0] * assisted[1] / assisted[0]
    minutes = [rate*24 for rate in (saved[0], scenario, saved[1])]
    assert [round(x) for x in minutes] == [50,44,37]
    assert [round(x,2) for x in (fall,every,fall-every)] == [D('2.48'),D('1.78'),D('.70')]
    assert round(every*100/fall)==72
    bars = ''.join(f'<div class="clock-row"><span>{label}</span><b>{value:.0f} min</b>'
                   f'<i aria-hidden="true" style="width:{value*100/60:.4f}%"></i></div>'
                   for label,value in zip(('August estimate','If only hours changed','November estimate'),minutes))
    sources = rows('workplace-occupations.csv')
    def job_table(measure):
        groups = {}
        for r in sources:
            if r['measure'] != measure:
                continue
            assert r['source']=='https://fred.stlouisfed.org/data/'+r['series'] and r['updated']=='2026-12-22'
            name = r['population'].removesuffix(' Occupations')
            record = groups.setdefault(name,dict(link=r['source']))
            assert record['link']==r['source'] and r['quarter'] not in record
            record[r['quarter']] = D(r['percent'])
        assert len(groups)==22
        html = ''
        falling = set()
        for name,row in sorted(groups.items()):
            before,after = row['2026-Q3'],row['2026-Q4']
            assert before!=after
            if after<before:
                falling.add(name)
            delta = f'{after-before:+.2f}'.replace('-','−')
            html += (f'<tr><th scope="row"><a href="{row["link"]}">{escape(name)}</a></th>'
                     f'<td>{before:.2f}%</td><td>{after:.2f}%</td><td>{delta}</td></tr>')
        return groups,falling,html
    jobs,lower,table = job_table('Time saved')
    assisted_jobs,less_use,other_table = job_table('Hours assisted')
    assert len(sources)==88 and jobs.keys()==assisted_jobs.keys()
    assert len(lower)==13 and len(less_use)==13 and len(lower ^ less_use)==10
    assert 'Sales and Related' in less_use-lower
    survey = rows('workplace-poll.csv')
    shares = []
    for month,base in [('2026-10',1291),('2026-11',1298)]:
        items=[r for r in survey if r['field_dates'].startswith(month) and r['question']=='us4_work_services']
        assert len(items)==2 and {r['response'] for r in items}=={'None (no AI use for work)','No answer'}
        assert all(int(r['base'])==base and r['question']=='us4_work_services' for r in items)
        shares.append(100-sum(D(r['weighted_percent']) for r in items))
    assert shares==[D('43.50'),D('47.36')]
    new_tasks, = [r for r in survey if r['question']=='us7_job_changes']
    assert new_tasks['weighted_percent']=='11.94' and new_tasks['base']=='1298'
    return f"""<div class="reading-block" id="workplace-dip">
    <p class="measure-label">Field note &nbsp; / &nbsp; August to November 2026</p>
    <h3>Where did the missing minutes go?</h3>
    <p>Among U.S. workers aged 18–64, the share of hours spent using generative AI fell by <strong>{100*(1-assisted[1]/assisted[0]):.0f}%</strong>. The share they estimated it saved fell by <strong>{100*(1-saved[1]/saved[0]):.0f}%</strong>. Why did the second fall so much faster?</p>
    <div class="minutes-chart" role="group" aria-label="Estimated time saved in a 40-hour week, on a scale of zero to 60 minutes">
    <p>Time saved in a 40-hour week</p>{bars}
    <div class="clock-axis" aria-hidden="true"><span>0</span><span>30</span><span>60 min</span></div></div>
    <p>Start with August’s 50 minutes. If savings had fallen in step with AI-assisted hours, November would have come in at <strong>44 minutes</strong>. The survey estimate was <strong>37 minutes</strong>. What might account for the other seven minutes?</p>
    <p class="qr-dates">Real-Time Population Survey · U.S. workers aged 18–64, including nonusers · December 22 release. The striped bar shows a calculation. The solid bars translate survey answers into minutes. Nobody timed a shift.</p>
    <p><strong>Fewer daily visitors.</strong> Of the {fall:.2f} percentage points lost in weekly work use, {every:.2f} came from the group using AI every workday and {fall-every:.2f} from those using it on fewer days. That puts <strong>{100*every/fall:.0f}% of the decline</strong> in the daily group. The totals can’t tell us whether individual workers cut back, stopped or started.</p>
    <p><strong>Harder seeds to crack?</strong> A finch can get less food from the same feeder when only tough seeds remain. In a <a href="https://doi.org/10.1287/orsc.2025.21838">randomized study of 758 consultants</a>, AI helped people work faster on 18 tasks. On a different management problem, people with AI were less likely to get the right answer. Tasks do change. In <a href="https://epoch.ai/data/polling/2026-11">November’s Epoch AI and Ipsos poll</a>, 12% of U.S. workers said they used AI for tasks that had become part of their jobs since May. We don’t know whether those tasks were harder.</p>
    <p><strong>What about checking the answers?</strong> In <a href="https://www.gallup.com/workplace/716585/ai-changing-employees-spend-time-work.aspx">Gallup’s August survey</a>, 21% of frequent workplace AI users said they spent more time reviewing and correcting work since taking up AI. Another 23% spent less. We’d need to follow the same workers on comparable jobs, timing the work through the last correction and checking its quality.</p>
    <p class="qr-dates"><a href="/forecasts/#q04">Will both weekly use and time savings rebound in Q1? See forecast Q04 →</a></p>
    <details class="job-detail"><summary>Compare 22 occupations · 13 down, 9 up</summary>
    <p>In eight groups both shares fell. In four both rose. In <strong>ten</strong> they went opposite ways. Sales workers reported less time with AI but more time saved. A smaller group counts as much as a large one here, so these counts cannot tell us which jobs drove the national change.</p>
    <fieldset><legend>Share of all work hours in each occupation</legend>
    <input id="job-save" type="radio" name="job-metric" checked><label for="job-save">Time saved</label>
    <input id="job-use" type="radio" name="job-metric"><label for="job-use">AI use</label>
    <table class="job-save"><caption>Estimated time saved. Change in percentage points.</caption>
    <thead><tr><th scope="col">Occupation</th><th scope="col">Aug</th><th scope="col">Nov</th><th scope="col">Change</th></tr></thead><tbody>{table}</tbody></table>
    <table class="job-use"><caption>Estimated time using AI. Change in percentage points.</caption>
    <thead><tr><th scope="col">Occupation</th><th scope="col">Aug</th><th scope="col">Nov</th><th scope="col">Change</th></tr></thead><tbody>{other_table}</tbody></table></fieldset>
    <p class="qr-dates">Select a group for its St. Louis Fed series. Changes use unrounded estimates. A small difference may be sampling variation.</p>
    <a class="qr-file" download href="{download}workplace-occupations.csv">22 occupations, both measures and sources (CSV) ↓</a></details>
    <details><summary>Could autumn or the survey itself explain the dip?</summary>
    <p>Weekly work use had already fallen from 39.2% in May to 34.8% in August. From <a href="https://fred.stlouisfed.org/data/RPSGENAIUSAGESHARELWWORK">August to November 2025</a>, weekly use rose from 32.0% to 35.0%. <a href="https://fred.stlouisfed.org/data/RPSGENAITSALL">Estimated savings</a> rose from 1.76% to 1.99%. There’s too little history to establish a seasonal pattern.</p>
    <p>Epoch AI and Ipsos asked employed Americans aged 18 and over to select services used for paid work in the previous seven days. About <strong>{shares[0]:.1f}%</strong> selected at least one on <a href="https://epoch.ai/data/polling/2026-10">October 9–11</a> and <strong>{shares[1]:.1f}%</strong> on <a href="https://epoch.ai/data/polling/2026-11">November 13–15</a>. Listing services may jog memories. That poll also starts later and includes older workers. A rise since October can fit inside a decline since August.</p>
    <p class="qr-dates">Question 4 · 1,291 and 1,298 employed respondents. From 100% subtract the weighted shares for “none” and no answer. People could name several services. The two surveys can’t establish a nationwide retreat.</p>
    <a class="qr-file" download href="{download}workplace-poll.csv">Poll responses and sources for questions 4 and 7 (CSV) ↓</a></details>
    <details><summary>What did forecasters expect? How did we get 44 minutes?</summary>
    <p>On December 10, the <a href="https://leap.forecastingresearch.org/reports/wave14">Forecasting Research Institute</a> published four groups’ forecasts for November. Their median predictions ranged from 5.8% to 6.0% of hours assisted and from 2.2% to 2.4% saved. Both readings came in below all four medians.</p>
    <p>Multiply each share saved by 2,400 minutes. For the middle bar, multiply August’s saving by the ratio of November’s AI-assisted share to August’s. Using rounded values gives 50 × 4.71 ÷ 5.31 ≈ 44 minutes. The chart uses full precision.</p>
    <p class="qr-dates">The <a href="https://doi.org/10.1287/mnsc.2025.02523">survey researchers</a> use ranges for active time with AI and for extra time workers think they would have needed without it. Changes in these estimates alone cannot measure productivity.</p></details></div>"""
