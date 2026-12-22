"""Reading aids shared by the issue and the two permanent departments."""
from html import escape
from pathlib import Path
import re,json,hashlib
ROOT=Path(__file__).resolve().parents[1]
BASE='/issues/2026-q4/'
INFO=json.loads((ROOT/'content/edition-v0.41.json').read_text())
OUTLOOK=json.loads((ROOT/'forecasts/data'/INFO['forecast_register']).read_text())['forecasts']
ASSETS=json.loads((ROOT/'content/web-assets.json').read_text())
def assets():
    return ''.join(f'<link rel="stylesheet" href="/{file}?v={hashlib.sha256((ROOT/file).read_bytes()).hexdigest()[:10]}">' if file.endswith('css') else f'<script src="/{file}?v={hashlib.sha256((ROOT/file).read_bytes()).hexdigest()[:10]}" defer></script>' for file in ('field.css','field.js'))
def menu():
    return f'''<button class="menu-toggle" type="button" aria-controls="site-nav" aria-expanded="false" hidden>Menu <span aria-hidden="true">+</span></button><nav id="site-nav" aria-label="Main navigation"><a href="{BASE}">Read the issue</a><a href="/statistics/">Statistics</a><a href="/forecasts/">Forecasts</a><a href="{BASE}sources/">Sources</a></nav>'''
def name(a):
    return INFO['display'].get(str(a['index']),a['subtitle'] if a['title'].startswith('October ') and a['index']!=17 else a['title'])
def callout(inline,article,body,articles,panels):
    key=str(article['index'])
    item=INFO['callbacks'].get(key)
    if not item:return body
    href=BASE+articles[item['origin']-1]['slug']+'/#key-'+item['key']
    return f'''<aside class="key-statistics callback" id="key-{item['key']}" data-panel="{item['key']}" aria-label="Key statistics"><p class="key-statistics-title">Key statistics</p><dl><div><dt>{inline(item['copy'])}</dt><dd>{escape(item['value'])}</dd></div></dl><a class="return-record" href="{href}">Full comparison and sources →</a><details><summary>Measurement notes</summary>{body}</details></aside>'''
def trend():
    vals=[19.1,21.7,23.8]
    points=[(46+i*119,112-v*3.2) for i,v in enumerate(vals)]
    trace=' '.join(f'{x},{y:.1f}' for x,y in points)
    labels=''.join(f'<circle cx="{x}" cy="{y}" r="4" fill="#1255c7"/><text x="{x}" y="{y-11}" font-weight="700">{v}%</text><text x="{x}" y="90">Q{i+1}</text><text x="{x}" y="106" font-size="11">{period}</text>' for i,((x,y),v,period) in enumerate(zip(points,vals,['Mar 9–22','Jun 15–28','Sep 7–20'])))
    return f'''<figure class="paired-trend"><figcaption><span>Q2 to Q3 · 2026</span><strong>+2.1</strong> percentage points<p>U.S. employer businesses reporting recent AI use. Each point is a two-week snapshot.</p></figcaption><svg viewBox="0 0 330 119" role="img" aria-label="Recent business AI use, 19.1 percent in March, 21.7 in June and 23.8 in September."><g font-size="13" text-anchor="middle" fill="#132432" font-family="Arial,sans-serif"><path stroke="#1255c7" fill="none" stroke-width="2.6" d="M{trace}"/>{labels}</g></svg><a class="trend-source" href="{BASE}sources/#source-86">U.S. Census Bureau · Oct 22 release [86]</a></figure>'''
def winter():
    q=OUTLOOK[0]
    return f'''<div class="winter-question"><div><span>Draft probability</span><strong>{round(q["probability"]*100)}%</strong><small>October 30, 2026</small></div><div><span>Q01 &nbsp; / &nbsp; January–March 2027</span><h3>Who comes back to drink?</h3><p>{escape(q['claim'])}</p><a href="/forecasts/#q01">Evidence due May 31, 2027 ↗</a></div></div>'''
def route(articles,nums,caption):
    return f'<nav class="trail-links" aria-label="{caption}"><span>{caption}</span>'+''.join(f'<a href="{BASE}{articles[i-1]["slug"]}/">{escape(name(articles[i-1]))} <b aria-hidden="true">↗</b></a>' for i in nums)+'</nav>'
def open_shares():
    groups=[]
    for row in INFO['open_shares']:
        bars=''
        for field,label in [('tokens','Tokens'),('spend','Spending')]:
            value=row[field]
            bars+=f'<div class="lab-bar {field}"><span>{label}</span><i aria-hidden="true"><b style="width:{value*2}%"></b></i><strong>{value}%</strong></div>'
        groups.append(f'<div class="lab-row"><b>{escape(row["lab"])}</b><div>{bars}</div></div>')
    return (f'<figure class="open-shares"><figcaption><span>OpenRouter · Dec 2025 – Nov 2026</span>'
            f'<strong>DeepSeek and Moonshot AI by volume and spending</strong>Two Chinese labs and their shares of open-weight activity. Tokens are pieces of text. Each bar runs from 0 to 50%.</figcaption>{"".join(groups)}'
            f'<div class="lab-notes">Each share uses its own total, tokens or spending. Unidentified models excluded.</div>'
            f'<div class="lab-data"><a href="{BASE}sources/#source-190">OpenRouter · Dec 8 [190]</a>'
            '<a download href="/statistics/data/open-models-2026-12-19.csv">Download data (CSV) ↓</a></div></figure>')

def month_strip(articles):
    cards=[]
    for idx,d in INFO['months'].items():
        img=ASSETS['plates'][d['art']]
        url=BASE+articles[int(idx)-1]['slug']+'/'
        cards.append(f'<a href="{url}"><img src="{img["src"]}" alt="{escape(img["alt"],quote=True)}" width="{img["width"]}" height="{img["height"]}" loading="lazy"><span>{d["span"]} <b aria-hidden="true">↗</b></span><strong>{escape(d["topic"])}</strong></a>')
    return '<nav class="month-strip" aria-label="Quarter in brief">'+''.join(cards)+'</nav>'

def month_tabs(articles,idx):
    tabs=[]
    for key,d in INFO['months'].items():
        url=BASE+articles[int(key)-1]['slug']+'/'
        current=' aria-current="page"' if str(idx)==key else ''
        tabs.append(f'<a href="{url}"{current}>{d["name"]}</a>')
    return '<nav class="month-tabs" aria-label="Choose a month">'+''.join(tabs)+'</nav>'

def month_feature(inline,idx,details):
    d=INFO['months'][str(idx)]
    return (f'<aside class="key-statistics month-highlight" data-panel="{d["stat"]}" id="key-{d["stat"]}" aria-label="Key statistics">'
            f'<p class="key-statistics-title">Key statistics</p><p class="month-value"><strong>{d["figure"]}</strong>{inline(d["note"])}</p>'
            f'<details><summary>Comparison, scope and sources</summary>{details}</details></aside>')

def month_story(a,body,articles):
    d=INFO['months'][str(a['index'])]
    url=BASE+articles[d['target']-1]['slug']+'/'
    start=body.index('<aside class="key-statistics')
    mid=body.index('<figure class="editorial-plate',start)
    end=body.index('</figure>',mid)+len('</figure>')
    plate=body[mid:end].replace('loading="lazy"','loading="eager"')
    plate=plate.replace('<img ',f'<a href="{url}" aria-label="Read {escape(d["story"],quote=True)}"><img ').replace('<figcaption>','</a><figcaption>')
    plate=re.sub(r'(</span>) .*?</figcaption>',lambda m:m[1]+f' <a href="{url}">{escape(d["story"])} ↗</a></figcaption>',plate)
    rows=[]
    for line in body[end:].strip().splitlines():
        row=re.fullmatch(r'<p><strong>('+d['name']+r' [\d–]+) / (.+?)</strong> (.+)</p>',line)
        if not row:raise ValueError(f'Missing monthly date in {line[:72]}')
        rows.append(f'<li><span>{row[1]}</span><p><strong>{row[2]}</strong> {row[3]}</p></li>')
    return (body[:start]+'<div class="month-lead">'+plate+body[start:mid]+'</div>'
            f'<h3 class="month-range">{d["span"]}, 2026 <span>Field notes</span></h3><ol class="month-events">'+''.join(rows)+'</ol>')

def paths(articles):
    return month_strip(articles)+'<div class="paths">'+route(articles,[d['target'] for d in INFO['months'].values()],'Monthly features')+route(articles,[74,75,76,77,78],'New field notes')+route(articles,[69,63,70],'The mathematics upheaval')+route(articles,[68,71,72,25],'Across borders')+route(articles,[26,34,59],'Work and the next season')+route(articles,[7,8,9],'By species')+route(articles,[10,66,15],'By the numbers')+'</div>'
def prepare(a,body,articles):
    key=str(a['index'])
    if key in INFO['months']:body=month_story(a,body,articles)
    if key in {str(d['target']) for d in INFO['months'].values()}:
        month,info=next((k,d) for k,d in INFO['months'].items() if str(d['target'])==key)
        body+=f'<p class="update-link"><a href="{BASE}{articles[int(month)-1]["slug"]}/">← {info["name"]} in brief</a></p>'
    if key in INFO['hero']:
        body=body.replace('<figure class="species-reading">','<figure class="species-reading"><div class="frame-mark">').replace('loading="lazy"><figcaption><h3>Reading the portrait','loading="eager"></div><figcaption><h3>Reading the portrait')
        body=body.replace('alt="'+a['title']+'"','alt="'+{'7':'A moss-green bird sorts ivory tiles, one held in its narrow beak.','8':'A teal octopus holds a key, paper tray and pen, tethered by a cord.','9':'A blue spider spins a geometric web, with an amber thread stretching to a separate checking frame.'}[key]+'"')
        first=body.index('<h2 ')
        stop=body.index('</figure>')+9
        segment=body[first:stop]
        title,rest=segment.split('</h2>',1)
        body=body[:first]+'<div class="portrait-pair">'+rest+title+'</h2></div>'+body[stop:]
    if key in ('11','12','15','26','28','29','32','34','59','60'):
        msg={'11':'Four newer surveys are now available.', '15':'Some visits lost their source labels. New software revenue reports are in.', '59':'The survey and referral measures need a comparability check before the drafts are locked.', '60':'The survey and referral measures need a comparability check before the drafts are locked.', '32':'See the four subsequent survey windows.', '34':'The employer survey tracks use separately from these nine behaviors.'}.get(key,'The September baseline now has October and November follow-ups.')
        stop=body.find('</aside>')+8
        body=body[:stop]+f'<p class="update-link"><a href="{BASE}the-december-readings/">December update ↗</a> {msg}</p>'+body[stop:]
    if key in ('13','34','66','74','75','76','77','78'):
        data='<p class="update-link"><a download href="/statistics/data/2026-12-21/field-readings.csv">Download the field notes data (CSV) ↓</a> Dates, samples, units and original sources</p>'
        body=body.replace('</aside>','</aside>'+data,1)
    if key=='79':
        data='<p class="update-link"><a href="/issues/2026-q4/the-next-season/#y04-a-second-harvest-behind-the-gate-1">Will the gap widen? Forecast Y04 →</a> &nbsp; <a href="/statistics/#model-access">Track model access →</a> &nbsp; <a download href="/statistics/data/2026-12-22/model-access.csv">Download dates, terms and sources (CSV) ↓</a></p>'
        body=body.replace('</aside>','</aside>'+data,1)
    if key=='68':body=body.replace('</aside>','</aside>'+open_shares(),1)
    if key=='73':
        download='<p class="update-link"><a download href="/statistics/data/forecastbench-2026-12-17.csv">Download the four comparison rows (CSV) ↓</a> Selected scores and question counts from ForecastBench · <a href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a></p>'
        body=body.replace('</table></div>','</table></div>'+download,1)
    if key=='11':body=body.replace('</h2>','</h2>'+trend(),1)
    if key=='59':
        start=body.index('<aside class="key-statistics')
        plate=body.index('<figure class="editorial-plate')
        stop=body.index('</figure>',plate)+9
        body=body[:start]+body[plate:stop].replace('loading="lazy"','loading="eager"')+winter()+body[start:plate]+body[stop:]
        body=body.replace('<h2 ','<h2 class="outlook-deck" ',1)
        for f in OUTLOOK:
            code=f['id'].split('-')[-1]
            body=re.sub('(<h3 id="'+code.lower()+'-[^"]+">)([^<]+)</h3>',lambda m:m[1]+m[2]+'</h3><p class="test-dates">Outcome by '+f['end']+' &nbsp; / &nbsp; Evidence by '+f['evidence_cutoff']+'</p>',body)
        body=body.replace('<h3 id="a-window-for-events-a-window-for-evidence-1">','<p class="update-link"><a href="/forecasts/#y04">See the full Y04 record →</a> &nbsp; <a href="/statistics/#model-access">Compare access dates →</a></p><h3 id="a-window-for-events-a-window-for-evidence-1">')
    links=INFO['routes'].get(key)
    if links:
        headings=[(k,t)for k,t in re.findall(r'<h3 id="([^"]+)">([^<]+)</h3>',body)]
        options=''.join(f'<a href="#{next(k for k,t in headings if t.startswith(prefix))}">{escape(label)}</a>' for prefix,label in links)
        location=body.find('</aside>')+8
        body=body[:location]+'<nav aria-label="In this article" class="jump-row"><span>In this article</span>'+options+'</nav>'+body[location:]
    if key in INFO['links']:
        if key=='1':
            body+=f'<p class="update-link"><a href="{BASE}{articles[1]["slug"]}/">Why begin with a bird? Read the opening essay →</a></p>'+month_strip(articles)
        elif key=='2':
            body+=route(articles,INFO['links'][key],'Follow the analogy')+month_strip(articles)
        else:
            related=INFO['links'][key]
            if key in INFO['months']:related=[i for i in related if i!=INFO['months'][key]['target']]
            body+=route(articles,related,'Follow the trail')
    return body
def forecast_hero(html):
    s=html.index('<section class="forecast-hero">')
    e=html.index('<section id="outlook"')
    art=re.search('<figure>.*?</figure>',html[s:e],re.S)[0]
    html=html.replace('<section id="outlook"', '<p class="update-link"><a href="/issues/2026-q4/the-december-readings/">December evidence ↗</a> The business survey uses a new label for AI and some chatbot visits lost their labels. Check comparability before locking Q01, Y01 and Y02.</p><section id="outlook"')
    return html[:s]+'''<section class="forecast-hero"><p class="eyebrow">Forecasts &amp; accountability &nbsp; / &nbsp; December 22 draft</p><h1>The next <em>season.</em></h1><div class="concept-intro"><span class="concept-label">AI concept</span><p>A forecast names an outcome, a deadline and a test. The probability is an editorial judgment. Each prediction stays on record so readers can see how well it held up.</p></div>'''+art+winter().replace('/forecasts/#q01','#q01')+'''<div class="issue-actions"><a class="button" href="#outlook">Explore seven drafts ↓</a><a href="#y04">Y04 · Model access</a><a href="#scorecard">View the scorecard</a><a href="/issues/2026-q4/who-saw-the-storm-coming/">AI vs. expert forecasters →</a></div></section>'''+html[e:]
def update_landing(articles,statistics,render_chart):
    for name in ['index.html','statistics/index.html']:
        path=ROOT/name
        html=path.read_text()
        html=re.sub(r'<!-- field assets -->.*?<!-- /field assets -->','',html,flags=re.S)
        html=html.replace('</head>','<!-- field assets -->'+assets()+'<!-- /field assets --></head>')
        html=re.sub(r'(?:<button class="menu-toggle".*?</button>)?<nav [^>]*aria-label="Main navigation".*?</nav>',menu(),html,count=1,flags=re.S)
        if name=='index.html':
            html=html.replace('<body>','<body class="home-page">')
            html=re.sub(r'<!-- month menu -->.*?<!-- /month menu -->','',html,flags=re.S)
            html=html.replace('<aside class="world-field"', '<!-- month menu -->'+month_strip(articles)+'<!-- /month menu --><aside class="world-field"',1)
            html=re.sub(r'<aside class="webzine-banner" aria-label="The complete web edition">.*?</aside>','',html,flags=re.S)
            if 'id="front-reading"' not in html:
                html=html.replace('<p class="hero-note">','''<a id="front-reading" href="/statistics/#adoption"><strong>+2.1</strong><span><b>percentage points</b> · Business AI use<br>21.7% in June to 23.8% in September<br><small>U.S. employer snapshots · Census Bureau · 2026 ↗</small></span></a><p class="hero-note">''')
            html=html.replace('The numbers behind a changing ecosystem. Track AI adoption, work, capability and costs, with biological metaphors that make the changes memorable.','Who gains a new skill? Who loses a foothold? Follow the evidence through a quarter of changing work, costs and capabilities.').replace('Imagined species. Recognizable functions. Real questions.','LF-01 &nbsp; / &nbsp; RO-01 &nbsp; / &nbsp; PW-01')
            html=html.replace('further November and December reporting will follow.','the next field notes will cover the remaining weeks.')
            if 'href="#approach"' not in html:html=html.replace('For the curious. No lab coat required.','For the curious. <a href="#approach">How the analogy works</a>')
        else:
            html=html.replace('<body>','<body class="stats-page">')
            html=re.sub('<div id="census-compare">.*?</figure></div>','',html,flags=re.S)
            if 'id="census-compare"' not in html:html=html.replace('<section class="stat-section" id="adoption"','<div id="census-compare">'+trend()+'</div><section class="stat-section" id="adoption"')
            if 'href="#archive">Archive' not in html:html=html.replace('<a href="#energy">05 Energy</a>','<a href="#energy">05 Energy</a><a href="#archive">Archive</a>')
        if name=='statistics/index.html':
            for kind in ('human_frequency','human_reach'):
                pattern=f'<figure class="human-chart" id="chart-{kind}">.*?</figure>'
                html=re.sub(pattern,lambda m:render_chart(kind),html,count=1,flags=re.S)
            for key,index in [('human-frequency',34),('capability',13)]:
                pattern=f'<aside [^>]*data-panel="{key}".*?</aside>'
                html=re.sub(pattern,lambda m:statistics(key,index),html,count=1,flags=re.S)
            html=re.sub('<!-- readings -->.*?<!-- /readings -->','',html,flags=re.S)
            html=html.replace('<div id="census-compare">',field_readings()+'<div id="census-compare">',1)
            html=re.sub('<!-- winter -->.*?<!-- /winter -->','',html,flags=re.S)
            html=html.replace('<p class="reading-note">',winter_readings()+'<p class="reading-note">',1)
            html=re.sub('<!-- open weights -->.*?<!-- /open weights -->','',html,flags=re.S)
            if 'href="#open-weights"' not in html:
                html=html.replace('<a href="#adoption">01 Adoption</a>','<a href="#open-weights">Open models</a><a href="#adoption">01 Adoption</a>')
            view=(f'<!-- open weights --><section id="open-weights"><p class="eyebrow">China / Models that travel</p>'
                  f'<h2>Where open models come from</h2>'
                  f'<p>Seven labs based in China supplied the models that processed 83% of OpenRouter’s identified open-weight tokens in the year through November. Open weights let others download and adapt a model’s learned settings under its license.</p>'
                  f'{open_shares()}<a href="{BASE}chinas-open-models-travel/">How a model from China learned Wolof →</a></section><!-- /open weights -->')
            html=re.sub(r'<!-- access -->.*?<!-- /access -->','',html,flags=re.S)
            if 'href="#model-access"' not in html:
                html=html.replace('<a href="#open-weights">Open models</a>','<a href="#open-weights">Open models</a><a href="#model-access">Model access</a>')
            html=html.replace('<!-- readings -->',view+access_reading()+'<!-- readings -->',1)
        path.write_text(html)

def winter_readings():
    path='/statistics/data/2026-12-19/'
    return f'''<!-- winter --><section class="dec-readings" id="december" aria-labelledby="dec-title"><div><p class="eyebrow">Business and traffic data · December 19 snapshot</p><h2 id="dec-title">The December readings</h2>
    <p>Four new Census Bureau releases show recent use among U.S. employer businesses. The form uses “Super Intelligence” for AI. These dates cover reported use.</p>
    <figure class="dec-bars"><figcaption>Reported use in the previous two weeks</figcaption>'''+''.join(f'<div><span>{dates}</span><i><b style="width:{pct}%"></b></i><strong>{pct:.1f}%</strong></div>' for dates,pct in [('Oct 5–18',24.2),('Oct 19–Nov 1',25.0),('Nov 2–15',24.6),('Nov 16–29',24.7)])+f'''<small>Scale 0–100% · Census Bureau releases of Nov 5, Nov 19, Dec 3 and Dec 17. Small differences fall within survey uncertainty.</small></figure></div>
    <div><p><strong>Work.</strong> In November, payroll employment for ages 22–25 fell 4.2% year over year in the most exposed jobs and 1.3% in the least exposed jobs. Across all five groups combined, employment at those ages fell 3.1%. ADP Research, December 17.</p>
    <p><strong>Traffic.</strong> Some ChatGPT clicks lost their identifying labels. October and November chatbot shares cannot tell us how many users switched services.</p>
    <p><strong>Software.</strong> Quarterly revenue rose 13% year over year at Salesforce through October 31 and 11% at Adobe through November 27. ServiceNow reported 20.5% growth through September 30.</p>
    <a href="{BASE}the-december-readings/">Read the comparisons and sources →</a>
    <p class="downloads">Download data &nbsp; <a download href="{path}census.csv">Survey</a> · <a download href="{path}employment.csv">Jobs</a> · <a download href="{path}referrals.csv">Visits</a> · <a download href="{path}revenue.csv">Revenue</a> · <a download href="{path}clicks.csv">Search clicks</a></p>
    <small>Visits from Statcounter Global Stats, <a href="https://creativecommons.org/licenses/by-sa/3.0/">CC BY-SA 3.0</a>. The charts below preserve the opening October records.</small></div></section><!-- /winter -->'''

def field_readings():
    return f'''<!-- readings --><section class="dec-readings" id="field-readings" aria-labelledby="added-title">
    <div><p class="eyebrow">People &amp; AI · December 21 review</p>
    <h2 id="added-title">A reader without a click</h2>
    <p>U.S. adults who get news from chatbots at least sometimes, in two August surveys by Pew Research Center.</p>
    <figure class="dec-bars"><figcaption>Share of all adults · scale from 0 to 100%</figcaption>
    <div><span>2025</span><i><b style="width:9%"></b></i><strong>9%</strong></div>
    <div><span>2026</span><i><b style="width:15%"></b></i><strong>15%</strong></div></figure>
    <a href="{BASE}a-reader-without-a-click/">What a publisher can see →</a></div>
    <div><p class="eyebrow">Field notes · Evidence and downloads</p>
    <p><a href="#use-frequency">At work</a> · Gallup found frequent use rose from 30% to 32% of U.S. employees between May and August. A separate survey of all working-age adults found a small dip in use for any purpose.</p>
    <p><a href="{BASE}the-conversation-next-door/">After hours</a> · 74% of 1,853 current users in a U.S. survey reported both benefits and drawbacks.</p>
    <p><a href="{BASE}the-second-water-bill/">Downstream</a> · Power plants accounted for 60% of estimated water consumption for 1,451 U.S. data centers in 2024.</p>
    <p><a href="{BASE}the-errand-that-grew-a-detour/">Agents</a> &nbsp; · &nbsp; <a href="{BASE}what-did-the-pupil-keep/">Classrooms</a> &nbsp; · &nbsp; <a href="{BASE}a-demanding-proving-ground/">Math budgets</a></p>
    <a download href="/statistics/data/2026-12-21/field-readings.csv">Download measures, dates and sources (CSV) ↓</a></div>
    </section><!-- /readings -->'''

def access_reading():
    from csv import DictReader
    path='/statistics/data/2026-12-22/model-access.csv'
    with (ROOT/path.lstrip('/')).open() as data:
        records=list(DictReader(data))
    clock={row['model']:row for row in records if row['elapsed_calendar_days']}
    def days(model):
        n=int(clock[model]['elapsed_calendar_days'])
        return f'{n} day' + ('s' if n != 1 else '')
    return f'''<!-- access --><section class="dec-readings" id="model-access" aria-labelledby="access-title">
    <div><p class="eyebrow">Model access · United States · December 22, 2026</p>
    <h2 id="access-title">How long does a head start last?</h2>
    <p>Count calendar days from a public announcement of restricted access until a wider rollout begins. We keep counting while the restriction applies.</p>
    <a href="{BASE}who-gets-through-the-gate/">Who gets through the gate? Five routes into AI →</a><br><a href="/forecasts/#y04">Will the gap widen in 2027? Forecast Y04 →</a></div>
    <div><p class="eyebrow">One completed interval</p>
    <p><strong>GPT-5.6 Sol · {days('GPT-5.6 Sol')}</strong><br>June 26 to July 9. The rollout began on eligible paid ChatGPT plans.</p>
    <p class="eyebrow">Two clocks still running</p>
    <p><strong>Claude Mythos 5.2 · {days('Claude Mythos 5.2')} so far</strong><br>Since November 9. Anthropic screens organizations.</p>
    <p><strong>GPT-Ada · {days('GPT-Ada')} so far</strong><br>Since December 21. OpenAI selects Voyager partners.</p>
    <a download href="{path}">Download dates, terms and sources (CSV) ↓</a></div>
    </section><!-- /access -->'''
