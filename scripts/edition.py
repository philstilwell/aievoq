"""Reading aids shared by the issue and the two permanent departments."""
from html import escape
from pathlib import Path
import reading_charts
import re,json,hashlib
ROOT=Path(__file__).resolve().parents[1]
BASE='/issues/2026-q4/'
INFO=json.loads((ROOT/'content/edition-v0.72.json').read_text())
OUTLOOK=json.loads((ROOT/'forecasts/data'/INFO['forecast_register']).read_text())['forecasts']
ASSETS=json.loads((ROOT/'content/web-assets.json').read_text())
from datetime import date
CUTOFF=date.fromisoformat(INFO['reviewed_on']).strftime('%B %d, %Y')
def pdf_button():
    return f'<a class="button pdf-download" href="https://archive.aievoq.com/2026-Q4.pdf">Download the issue (PDF) <small>{INFO["pdf_bytes"]/1e6:.1f} MB</small><span aria-hidden="true">↓</span></a>'
def assets(files=('field.css','field.js','reader.css','webzine.js')):
    tags=[]
    for file in files:
        url='/'+file+'?v='+hashlib.sha256((ROOT/file).read_bytes()).hexdigest()[:10]
        tags.append(f'<link rel="stylesheet" href="{url}">' if file.endswith('css') else f'<script src="{url}" defer></script>')
    return ''.join(tags)

def menu(home=False):
    pdf=pdf_button().replace('Download the issue (PDF)','<span class="download-label">Download</span>PDF').replace('button pdf-download','save-issue pdf-download') if home else ''
    return f"""<header class="journal-head">
<a class="journal-logo" href="/" aria-label="AI Evolution Quarterly home"><b>AI</b> EVOLUTION<small>Quarterly &nbsp; / &nbsp; Issue 01</small></a>
<nav id="site-nav" aria-label="Main navigation"><a href="{BASE}#contents">Contents</a><a href="/statistics/">Statistics</a><a href="/forecasts/">Forecasts</a><a href="{BASE}sources/">Sources</a><a class="see-cover" href="{BASE}">Issue cover</a></nav>
<div class="journal-actions"><a class="lookup" href="{BASE}#contents"><svg aria-hidden="true" width="16" height="16" viewBox="0 0 18 18" fill="none" stroke="currentColor" stroke-width="2"><circle cx="7" cy="7" r="5.7"/><path d="m11 11 6 6"/></svg>Search</a>{pdf}
<button class="menu-toggle" aria-label="Menu" type="button" aria-controls="site-nav" aria-expanded="false" hidden><b>Menu</b> <span aria-hidden="true">+</span></button></div></header>"""

def homepage(articles,panels,count,sources):
    minutes={a['slug']:a['minutes'] for a in articles}
    body=(ROOT/'content/home.html.in').read_text().format(
        **{name:escape(panels[key]['metrics'][0]['value']) for name,key in
           [('catalogue','math-catalogue'),('adoption','winter-use'),('payroll','employment'),('solutions','capability')]},
        features=count,oct=minutes['october-22-design'],nov=minutes['chinas-taxis-take-root'],dec=minutes['who-saw-the-storm-coming'])
    return f"""<!doctype html>
<html lang="en"><head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>AIEVOQ — AI Evolution Quarterly</title>
<meta name="description" content="A natural history of artificial intelligence. Follow a Proofweaver through a rain of mathematical papers, explore the quarterly statistics and make your own forecasts.">
<meta name="theme-color" content="#112735"><link rel="canonical" href="https://aievoq.com/">
<link rel="icon" href="/assets/favicon.svg" type="image/svg+xml">
<meta property="og:type" content="website"><meta property="og:title" content="AI Evolution Quarterly — The struggle for a niche">
<meta property="og:description" content="When mathematical papers fall like rain, which proof would you check first?">
<meta property="og:url" content="https://aievoq.com/">
<meta property="og:image" content="https://aievoq.com/assets/issue-01/mathematical-rain.webp">
<meta property="og:image:alt" content="A Proofweaver catches a shower of mathematical papers.">
<meta name="twitter:card" content="summary_large_image">
{assets(('landing.css','reader.css','webzine.js'))}</head>
<body class="home-page"><a class="skip-link" href="#main">Skip to content</a>
{menu(True)}
<main id="main">{body}</main>
<footer><span>© 2026 Phil Stilwell &nbsp; · &nbsp; AI Evolution Quarterly</span>
<span>Reporting through {CUTOFF} &nbsp; · &nbsp; <a href="{BASE}sources/">{sources} sources →</a></span></footer>
</body></html>
"""

def measure_index():
    items=[('quarterly-record','Quarter by quarter'),('proof-repeat','Repeat tests'),('december','December readings'),('open-weights','Open models'),('model-access','Model access'),
           ('research-integrity','Research integrity'),('field-readings','Field notes'),('census-compare','Business adoption'),
           ('human-adoption','Individual use'),('neighboring-habitats','Search & software'),('employment','Employment'),
           ('forecast-race','Forecast contest'),('capability','Math capability'),('prices','Prices'),('energy','Energy'),('archive','Archive')]
    return '<nav class="measure-nav" aria-label="Choose a measure"><strong>Measures</strong>'+''.join(
        f'<a href="#{anchor}">{escape(label)}</a>' for anchor,label in items)+'</nav>'

def name(a):
    return INFO['display'].get(str(a['index']),a['subtitle'] if a['title'].startswith('October ') and a['index']!=17 else a['title'])
def callout(inline,article,body,articles,panels):
    key=str(article['index'])
    item=INFO['callbacks'].get(key)
    if not item:return body
    href=BASE+articles[item['origin']-1]['slug']+'/#key-'+item['key']
    return f'''<aside class="key-statistics callback" id="key-{item['key']}" data-panel="{item['key']}" aria-label="Key statistics"><p class="key-statistics-title">Key statistics</p><dl><div><dt>{inline(item['copy'])}</dt><dd>{escape(item['value'])}</dd></div></dl><a class="return-record" href="{href}">Full comparison and sources →</a><details><summary>Measurement notes</summary>{body}</details></aside>'''
def replay_chart(points):
    def trace(k,title,tone):
        coords=[(38+(n-1)*9.8,9+(2024-row[k])*2.6) for n,row in enumerate(points,1)]
        path=' '.join(f'{x:.1f},{y:.1f}' for x,y in coords)
        marks=''.join(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="2" data-year="{row[k]}"/>' for (x,y),row in zip(coords,points))
        ticks=''.join(f'<text x="{coords[n-1][0]:.1f}" y="77" text-anchor="middle">{n}</text>' for n in (1,10,20,30,40))
        return f'''<div class="year-trace" style="color:{tone}"><strong>{title}</strong>
        <svg viewBox="-4 -2 438 88" aria-hidden="true">
          <path d="M38 9H421M38 58.4H421" stroke="#d7d2c9" fill="none"/>
          <text x="0" y="13">2024</text><text x="0" y="62">2005</text>{ticks}
          <polyline points="{path}" fill="none" stroke="currentColor" stroke-linejoin="round" stroke-width="1.7"/>
          <g fill="currentColor">{marks}</g>
          <g class="row-marker" visibility="hidden" stroke="currentColor" fill="none">
            <path d="M0 3V64" stroke-dasharray="3 2"/><circle r="4.6" stroke-width="1.8"/>
          </g>
        </svg></div>'''
    return f'''<figure class="evidence-plot replay-plot">
      <figcaption><span>Table 1 &nbsp; / &nbsp; Starting number 42</span>All 40 years, in the same order</figcaption>
      {trace(1,'Printed year','var(--cobalt)')}{trace(2,'Computer pick','var(--copper)')}
      <div class="row-selector" hidden><label for="study-row">Table row</label>
        <input type="range" min="1" max="40" value="1" step="1" id="study-row">
        <output for="study-row"></output></div>
      <div class="evidence-foot">Each dot represents one row in the retracted review.
        <a download href="/statistics/data/{INFO['integrity_replay_download']}">All 40 rows (CSV) ↓</a></div>
    </figure>'''

def reply_chart(data):
    total,answered,ack=data
    bars=''.join(f'''<div class="reply-row" data-count="{n}"><span>{title}</span>
      <div class="reply-track"><i style="width:{n/total:.3%};background:var(--{tone})"></i></div>
      <b>{n}</b><strong>{'100%' if total==n else f'{n/total:.1%}'}</strong></div>'''
      for title,n,tone in [('Authors contacted',total,'ink'),('Author replied',answered,'cobalt'),('Error acknowledged',ack,'copper')])
    return f'''<figure class="evidence-plot reply-plot">
      <figcaption><span>Science Audit &nbsp; / &nbsp; December 15–31, 2026 · 7:09 a.m. Pacific</span>What came back?</figcaption>
      <div class="reply-bases" role="group" aria-label="Which papers should count as the whole group?" hidden>
        <button type="button" aria-pressed="true">All {total} papers</button>
        <button type="button" aria-pressed="false">{answered} with replies</button>
      </div>{bars}
      <div class="reply-detail" aria-live="polite">Authors acknowledged errors in {ack} papers. That’s {ack/total:.1%} of all {total} papers and {ack/answered:.1%} of the {answered} with replies.</div>
      <div class="evidence-foot">Each paper counts once per bar.
        <a download href="/statistics/data/{INFO['integrity_replies_download']}">Dec 31, 7:09 a.m. (CSV) ↓</a> <a download href="/statistics/data/research-checks-2026-12-29-1902pt.csv">Dec 29, 7:02 p.m. (CSV) ↓</a> <a download href="/statistics/data/research-checks-2026-12-29.csv">Dec 29, 10:49 a.m. (CSV) ↓</a></div>
    </figure>'''

def integrity_reading():
    return f'''<!-- integrity --><section class="dec-readings" id="research-integrity" aria-labelledby="integrity-title">
      <div><p class="eyebrow">Quarterly watch &nbsp; / &nbsp; Research integrity</p>
      <h2 id="integrity-title">The immune system of science</h2>
      <p>What happens when AI flags a paper? <a href="https://scienceaudit.ai/">Science Audit</a> contacted authors about possible errors. Even a promise to look into a question counts as a reply. An acknowledged error can be as small as a mislabeled caption.</p>
      <p>These selected papers give us a first reading on author responses. A journal decision can take months.</p>
      <a href="{BASE}the-immune-system-of-science/">Read about the table that gave itself away →</a></div>
      {evidence_chart('integrity_replies')}</section><!-- /integrity -->'''

def limits_chart(rows):
    # Table 13 gives signed point changes relative to the same full-answer condition.
    # The labels supply the direction so the bars show magnitude only.
    bars=''.join(f'''<div class="limit-row" data-return="{abs(will):.2f}" data-frustration="{frus:.2f}">
      <span>{escape(label)}</span><div class="limit-track" aria-hidden="true"><i style="width:{abs(will)/3:.3%}"></i></div>
      <strong>{abs(will):.2f} pts</strong></div>''' for label,will,frus in rows)
    return f'''<figure class="evidence-plot limits-plot">
      <figcaption><span>480 participants &nbsp; / &nbsp; 3,840 ratings &nbsp; / &nbsp; 2025</span>How much does a refusal cost?</figcaption>
      <div class="limit-options" role="group" aria-label="Choose a survey question" hidden>
        <button type="button" aria-pressed="true">Willingness to return</button>
        <button type="button" aria-pressed="false">Frustration</button>
      </div>
      <div class="limit-summary" aria-live="polite"><b>Drop in willingness to return</b> compared with a full answer, on a scale of 1 to 7.</div>
      {bars}
      <div class="limit-note">People rated how likely they were to use the chatbot again. A shorter bar means a smaller drop.</div>
      <div class="evidence-foot">Zheng and colleagues, Table 13. Estimated differences in rating points.
        <a download href="/statistics/data/{INFO['refusal_cost_download']}">Both measures (CSV) ↓</a></div>
    </figure>'''

def evidence_chart(kind):
    from field_evidence import read_chart
    raw=read_chart(kind,INFO)
    if kind=='refusal_cost':return limits_chart(raw)
    if kind=='integrity_replay':return replay_chart(raw)
    if kind=='integrity_replies':return reply_chart(raw)
    if kind=='discovery_path':
        stages,counts=raw
        steps=''.join(f'<li><time>{when}</time><b>{stage}</b><span>{detail}</span></li>' for when,stage,detail in stages)
        cuts=''.join(f'<li><b>{count}</b>{label}</li>' for count,label in counts)
        return f'''<figure class="evidence-plot orbit" aria-labelledby="orbit-caption">
          <figcaption id="orbit-caption"><span>Kepler-80 g · Journal dates</span>One planet, three papers</figcaption>
          <ol class="orbit-stages">{steps}</ol>
          <ol class="orbit-counts" aria-label="Successively stricter AI score thresholds in the 2018 paper">{cuts}</ol>
          <div class="evidence-foot">AI scores in the original search. Each count includes the next smaller group.
          <a download href="/statistics/data/{INFO["kepler_download"]}">Dates, counts and papers (CSV) ↓</a></div>
        </figure>'''
    x=lambda hour: 26+hour*3.3
    y=lambda count: 164-count*2.96
    lines=[]
    for k in range(0,51,10):
        lines.append(f'<path d="M26 {y(k)}H356" stroke="#d8d3c5"/><text x="19" y="{y(k)+4}" text-anchor="end">{k}</text>')
    for t in (0,24,48,72,100):
        lines.append(f'<text x="{x(t)}" y="190" text-anchor="middle">{t}</text>')
    for i,color in ((1,'#964328'),(2,'#1255c7')):
        path=f'M26 {y(raw[0][i]):.2f}'+''.join(f'H{x(t):.1f}V{y(raw[t][i]):.2f}' for t in range(1,101))
        dash='stroke-dasharray="5 2"' if i==1 else ''
        lines.append(f'<path d="{path}" fill="none" stroke="{color}" stroke-width="2.2" {dash}/>'
                     f'<text x="365" y="{y(raw[-1][i])+5}" font-weight="700" font-size="16" fill="{color}">{raw[-1][i]}</text>'
                     f'<circle data-mark="{i}" cx="356" cy="{y(raw[-1][i])}" r="3.3" stroke="#fff" fill="{color}"/>')
    import csv
    with (ROOT/'statistics/data'/INFO['finch_download']).open() as source:
        apple=json.dumps([[r['apple_leaf_slot_58_score'],r['apple_leaf_slot_58_grade']] for r in csv.DictReader(source)],separators=(',',':'))
    points=json.dumps([r[1:] for r in raw],separators=(',',':'))
    return f'''<figure class="evidence-plot selection" aria-labelledby="selection-caption">
      <figcaption id="selection-caption"><span>Contest replays · Runs out of 355</span>Which entries held up?</figcaption>
      <div class="key-lines"><span>Reached medal level at least once</span><span>At medal level at this hour</span></div>
      <svg viewBox="0 0 392 201" role="img" aria-label="Hour 0 to 100. At hour 24, 40 runs had reached medal level and 34 were there. By hour 100 those counts were 50 and 42.">
        <path class="picked-hour" stroke="#122833" stroke-dasharray="2 3" d="M356 9V164"/>
        {''.join(lines)}<text x="385" y="190" text-anchor="end">h</text>
      </svg>
      <div class="hour-reader" hidden data-counts="{points}" data-apple='{apple}'>
        <label for="hour-slider">Explore by hour</label>
        <input type="range" id="hour-slider" aria-describedby="leaf-criteria" min="0" max="100" step="1" value="100">
        <output for="hour-slider"></output><div class="leaf-score"></div>
        <small id="leaf-criteria">Higher scores win. Gold starts at 0.97836 and bronze at 0.97361.</small>
        <div class="hour-stops"><button type="button" value="24">Hour 24</button><button type="button" value="39" aria-label="Hour 39">39</button><button type="button" value="40" aria-label="Hour 40">40</button><button type="button" value="100" aria-label="Finish at hour 100">Finish</button></div>
      </div>
      <div class="evidence-foot">September 2024 experiment · December 2026 recount
      <a download href="/statistics/data/{INFO["finch_download"]}">All 101 checkpoints (CSV) ↓</a></div>
    </figure>'''

def trend():
    vals=[19.1,21.7,23.8]
    points=[(46+i*119,112-v*3.2) for i,v in enumerate(vals)]
    trace=' '.join(f'{x},{y:.1f}' for x,y in points)
    labels=''.join(f'<circle cx="{x}" cy="{y}" r="4" fill="#1255c7"/><text x="{x}" y="{y-11}" font-weight="700">{v}%</text><text x="{x}" y="90">Q{i+1}</text><text x="{x}" y="106" font-size="11">{period}</text>' for i,((x,y),v,period) in enumerate(zip(points,vals,['Mar 9–22','Jun 15–28','Sep 7–20'])))
    return f'''<figure class="paired-trend"><figcaption><span>Q2 to Q3 · 2026</span><strong>+2.1</strong> percentage points<p>U.S. employer businesses reporting recent AI use. Each point is a two-week snapshot.</p></figcaption><svg viewBox="0 0 330 119" role="img" aria-label="Recent business AI use, 19.1 percent in March, 21.7 in June and 23.8 in September."><g font-size="13" text-anchor="middle" fill="#132432" font-family="Arial,sans-serif"><path stroke="#1255c7" fill="none" stroke-width="2.6" d="M{trace}"/>{labels}</g></svg><a class="trend-source" href="{BASE}sources/#source-86">U.S. Census Bureau · Oct 22 release [86]</a></figure>'''
def choices():
    return f'''<nav class="issue-choice" aria-label="Choose a reading path">
      <a href="{BASE}october-6/"><b>Read the lead story →</b><span>Which proof would you check first?</span></a>
      <a href="{BASE}the-december-readings/"><b>Go to the numbers →</b><span>Start with the latest readings.</span></a></nav>'''

def winter():
    calls = {item["id"].rsplit("-",1)[1]:item for item in OUTLOOK}
    assert list(calls)==list(INFO['ballot'])
    items=[]
    for code, question in INFO['ballot'].items():
        if code in ('Q01','Y01'):
            items.append('<h3>'+('January–March 2027' if code=='Q01' else 'Full year 2027')+'</h3>')
        probability=round(100*calls[code]['probability'])
        options=''.join(f'<label><input type="radio" name="choice-{code}" value="{value}"><span>{value}</span></label>' for value in ('Yes','No'))
        items.append(f'''<div class="ballot-row" role="group" aria-labelledby="prompt-{code}" data-odds="{probability}">
          <div id="prompt-{code}"><b>{code}</b> {escape(question)}</div>
          <div class="ballot-options">{options}</div>
          <div class="call-details" hidden></div></div>''')
    return '''<section class="reader-ballot" id="reader-ballot" aria-labelledby="ballot-title">
      <span class="ballot-kicker">Field ballot · 2027</span>
      <h2 id="ballot-title">What would you bet on?</h2>
      <p>'''+escape(INFO['ballot_context'])+''' Your choices stay on this page.</p>
      <p class="ballot-labs">Q02 follows OpenAI, Anthropic, Google DeepMind, Meta and Mistral.</p>
      <div class="ballot-items">'''+''.join(items)+'''</div>
      <div class="ballot-actions" hidden><button type="button" data-reveal>Compare with AIEVOQ</button>
      <button type="button" data-clear>Start over</button></div>
      <p role="status" class="ballot-tally"></p>
      <noscript>Read on for the probabilities and the terms of each forecast.</noscript>
      </section>'''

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
    return choices()+'<div class="paths">'+route(articles,[d['target'] for d in INFO['months'].values()],'Monthly features')+route(articles,[74,75,76,77,78],'New field notes')+route(articles,[18,40,69,63,70],'The mathematics upheaval')+route(articles,[68,71,72,25],'Across borders')+route(articles,[26,34,59],'Work and the next season')+route(articles,[7,8,9],'By species')+route(articles,[10,66,15],'By the numbers')+'</div>'
def prepare(a,body,articles):
    key=str(a['index'])
    if key in INFO['months']:body=month_story(a,body,articles)
    month_back=''
    if key in {str(d['target']) for d in INFO['months'].values()}:
        month,info=next((k,d) for k,d in INFO['months'].items() if str(d['target'])==key)
        month_back=f'<p class="update-link"><a href="{BASE}{articles[int(month)-1]["slug"]}/">← {info["name"]} in brief</a></p>'
    if key in INFO['hero']:
        body=body.replace('<figure class="species-reading">','<figure class="species-reading"><div class="frame-mark">').replace('loading="lazy"><figcaption><h3>Reading the portrait','loading="eager"></div><figcaption><h3>Reading the portrait')
        body=body.replace('alt="'+a['title']+'"','alt="'+{'7':'A moss-green bird sorts ivory tiles, one held in its narrow beak.','8':'A teal octopus holds a key, paper tray and pen, tethered by a cord.','9':'A blue spider spins a geometric web, with an amber thread stretching to a separate checking frame.'}[key]+'"')
        first=body.index('<h2 ')
        stop=body.index('</figure>')+9
        segment=body[first:stop]
        title,rest=segment.split('</h2>',1)
        body=body[:first]+'<div class="portrait-pair">'+rest+title+'</h2></div>'+body[stop:]
    for word,slug in [('Reading the river gauge','neighboring-habitats/#watch-reading-the-river-gauge'),
                      ('The December readings','the-december-readings/'),('Work under pressure','work-under-pressure/'),
                      ('Adoption spreads','adoption-spreads/')]:
        body=body.replace(f'<strong>{word}</strong>',f'<strong><a href="{BASE}{slug}">{word}</a></strong>')
    if key=='15':
        body=body.replace('<h3>Growth in neighboring habitats</h3>','<h3>Growth in neighboring habitats · October 30 record</h3>')
        body=body.replace('<div class="article-table reading-table money-rows','<h3>December update · Revenue and growth</h3><div class="article-table reading-table money-rows')
    if key=='10':
        for phrase,num in [('Adoption',11),('Employment',12),('Capability',13),('Reliability',13),('Cost per success',49),('Human help',21),('Adaptability',51),('Access',79)]:
            body=body.replace('<strong>'+phrase+'</strong>',f'<strong><a href="{BASE}{articles[num-1]["slug"]}/">{phrase}</a></strong>')
    if key=='34':body=body.replace('<strong>Fork it</strong>',f'<a href="{BASE}{articles[34]["slug"]}/">Fork it</a>')
    if key in ('34','59','60'):
        msg={'11':'Four newer surveys are now available.', '15':'Some visits lost their source labels. New software revenue reports are in.', '59':'See how changes in questions and referral labels affect the comparison.', '60':'See how changes in questions and referral labels affect the comparison.', '32':'See the four subsequent survey windows.', '34':'The employer survey tracks use separately from these nine behaviors.'}.get(key,'The September baseline now has October and November follow-ups.')
        stop=body.find('</aside>')+8
        body=body[:stop]+f'<p class="update-link"><a href="{BASE}the-december-readings/">December update ↗</a> {msg}</p>'+body[stop:]
    if key in ('13','34','66','74','75','76','77','78'):
        data='<p class="update-link"><a download href="/statistics/data/2026-12-21/field-readings.csv">Download the field notes data (CSV) ↓</a> Dates, samples, units and original sources</p>'
        body=body.replace('</aside>','</aside>'+data,1)
    if key=='79':
        data='<p class="update-link"><a href="/issues/2026-q4/the-next-season/#y04-a-second-harvest-behind-the-gate-1">Will the gap widen? Forecast Y04 →</a> &nbsp; <a href="/statistics/#model-access">Track model access →</a> &nbsp; <a download href="/statistics/data/2026-12-22/model-access.csv">December 22 routes (CSV) ↓</a> · <a download href="/statistics/data/'+INFO['access_download']+'">December 31 intervals (CSV) ↓</a></p>'
        body=body.replace('</aside>','</aside>'+data,1)
    if key=='68':body=body.replace('</aside>','</aside>'+open_shares(),1)
    if key=='15':
        def add_file(anchor,stop,links):
            nonlocal body
            idx=body.index(stop,body.index(anchor))+len(stop)
            body=body[:idx]+'<p class="update-link">'+' · '.join(f'<a download href="/statistics/data/{file}">{label} (CSV) ↓</a>' for label,file in links)+'</p>'+body[idx:]
        add_file('id="key-clicks"','</aside>',[('Publisher clicks · Dec 22','publisher-clicks-2026-12-22.csv')])
        add_file('id="chart-adjacent_assistants"','</figure>',[('Visits · Dec 19','2026-12-19/referrals.csv'),('Other chatbots per 10,000 visits · Nov 30–Dec 2','2026-12-31/referral-mix.csv')])
        add_file('money-rows stack-rows','</table></div>',[('Revenue · Dec 19','2026-12-19/revenue.csv'),('Disclosures · Dec 22','disclosures-2026-12-22.csv')])
    if key=='66':
        pos=body.index('</aside>',body.index('id="key-river"'))+8
        body=body[:pos]+referral_chart()+body[pos:]
    if key=='73':
        download=f'<p class="update-link"><a download href="/statistics/data/{INFO["forecastbench_download"]}">December 31 scores and question counts (CSV) ↓</a> Selected scores and question counts from ForecastBench · <a href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a></p>'
        body=body.replace('</table></div>','</table></div>'+download,1)
    if key=='11':body=body.replace('</h2>','</h2>'+trend(),1)
    if key=='59':
        body=body.replace('<h3 id="q02-', '<p class="update-link"><a download href="/statistics/data/2026-12-30/business-use.csv">Business use · 28 survey readings and dates (CSV) ↓</a></p><h3 id="q02-')
        body=body.replace('<h3 id="y02-', '<p class="update-link"><a href="/statistics/#referral-swing">Compare the daily readings →</a></p><h3 id="y02-')
        body=body.replace('<h3 id="next-quarter-', '<p class="update-link"><a href="/forecasts/#decisions">Why the odds changed →</a></p><h3 id="next-quarter-')
        start=body.index('<aside class="key-statistics')
        plate=body.index('<figure class="editorial-plate')
        stop=body.index('</figure>',plate)+9
        body=body[:start]+body[plate:stop].replace('loading="lazy"','loading="eager"')+winter()+body[start:plate]+body[stop:]
        body=body.replace('<h2 ','<h2 class="outlook-deck" ',1)
        for f in OUTLOOK:
            code=f['id'].split('-')[-1]
            body=re.sub('(<h3 id="'+code.lower()+'-[^"]+">)([^<]+)</h3>',lambda m:m[1]+m[2]+'</h3><p class="test-dates">Outcome by '+f['end']+' &nbsp; / &nbsp; Evidence by '+f['evidence_cutoff']+'</p>',body)
        body=body.replace('<h3 id="q01-', '<p class="update-link"><a href="/forecasts/#q04">See the exact Q04 test →</a> &nbsp; <a href="/statistics/#workplace-dip">Where did the missing minutes go? →</a></p><h3 id="q01-')
        body=body.replace('<h3 id="a-window-for-events-a-window-for-evidence-1">','<p class="update-link"><a href="/forecasts/#y04">See the full Y04 record →</a> &nbsp; <a href="/statistics/#model-access">Compare access dates →</a></p><h3 id="a-window-for-events-a-window-for-evidence-1">')
    links=INFO['routes'].get(key)
    if links:
        headings=[(k,t)for k,t in re.findall(r'<h3 id="([^"]+)">([^<]+)</h3>',body)]
        options=''.join(f'<a href="#{next(k for k,t in headings if t.startswith(prefix))}">{escape(label)}</a>' for prefix,label in links)
        location=body.find('</aside>')+8
        body=body[:location]+'<nav aria-label="In this article" class="jump-row"><span>In this article</span>'+options+'</nav>'+body[location:]
    baseline_links={
        '10':('quarterly-record','Compare quarters and download the figures'),
        '13':('proof-repeat','See which problems passed on all 32 attempts'),
        '19':('human-help','Who checks the work?'),
        '21':('human-help','Compare whole projects with individual steps'),
        '27':('workplace-dip','Explore the missing minutes and compare 22 occupations'),
        '33':('human-help','See the evidence on human effort'),
        '34':('workplace-dip','See how daily use and time saved changed'),
        '49':('proof-bill','See what the 60 misses cost'),
        '51':('changing-conditions','Compare the original and altered tasks')}
    if key in baseline_links:
        marker,label=baseline_links[key]
        body+=f'<p class="update-link"><a href="/statistics/#{marker}">{label} →</a></p>'
    # The next story comes before optional routes and source notes.
    body+='<!-- reading-order -->'+month_back
    if key in ('1','10'):body+=choices()
    if key in INFO['links']:
        if key=='1':
            body+=month_strip(articles)
        else:
            order=[n for dept in INFO['departments'] for n in dept['ids']]
            pos=order.index(a['index'])
            skip=set(order[max(0,pos-1):pos+2])
            if key=='10':skip.update((18,66))  # Already offered in the two reading choices.
            if key in INFO['months']:skip.add(INFO['months'][key]['target'])
            related=[i for i in INFO['links'][key] if i not in skip]
            if related:body+=route(articles,related,'Related reading')
            if key=='2':body+=month_strip(articles)
    return body
def forecast_hero(html):
    s=html.index('<section class="forecast-hero">')
    e=html.index('<section id="outlook"')
    art=re.search('<figure>.*?</figure>',html[s:e],re.S)[0]
    html=html.replace('<section id="outlook"', '<p class="update-link"><a href="/issues/2026-q4/the-december-readings/">December evidence ↗</a> The business survey uses a new label for AI and some chatbot visits lost their labels. These changes matter when checking Q01, Y01 and Y02.</p><section id="outlook"')
    return html[:s]+'''<section class="forecast-hero"><p class="eyebrow">2027 outlook &nbsp; / &nbsp; Reporting through '''+CUTOFF+'''</p><h1>The next <em>season.</em></h1><div class="concept-intro"><span class="concept-label">AI concept</span><p>Will AI save workers more time? Will a new model stay behind a locked gate for weeks? Make your own call before you see our odds. Each prediction has a deadline and a test so you can come back and check it.</p></div>'''+art+winter()+'''<div class="issue-actions"><a class="button" href="#outlook">Explore eight forecasts ↓</a><a href="#q04">Q04 · Workplace rebound</a><a href="#y04">Y04 · Model access</a><a href="#scorecard">View the scorecard</a><a href="/issues/2026-q4/who-saw-the-storm-coming/">AI vs. expert forecasters →</a></div></section>'''+html[e:]
def update_landing(articles,statistics,render_chart,panels,count,sources):
    (ROOT/'index.html').write_text(homepage(articles,panels,count,sources))
    path=ROOT/'statistics/index.html'
    html=path.read_text()
    html=re.sub('<!-- field assets -->.*?<!-- /field assets -->',lambda _: '<!-- field assets -->'+assets()+'<!-- /field assets -->',html,flags=re.S)
    html=re.sub('<header class="(?:masthead|journal-head)">.*?</header>',lambda _:menu(),html,count=1,flags=re.S)
    html=re.sub('<!-- measures -->.*?<!-- /measures -->', '',html, flags=re.S)
    html=html.replace('<main id="main">','<main id="main"><!-- measures -->'+measure_index()+'<!-- /measures -->')
    html=re.sub('<p class="eyebrow"><span class="status-dot".*?</p>',f'<p class="eyebrow"><span class="status-dot" aria-hidden="true"></span> Q4 2026 · Reporting through {CUTOFF}</p>',html,count=1)
    html=re.sub('<div id="census-compare">.*?</figure></div>','',html,flags=re.S)
    html=html.replace('<section class="stat-section" id="adoption"','<div id="census-compare">'+trend()+'</div><section class="stat-section" id="adoption"')
    for key,label in [('winter-use','Business adoption'),('employment','Employment / ages 22–25'),('capability','Selected mathematics test')]:
        value=escape(panels[key]['metrics'][0]['value']).replace('%','<small>%</small>')
        html=re.sub('(<span>'+label+'</span><strong>).*?</strong>',lambda m:m[1]+value+'</strong>',html,count=1)
    for kind in ('human_frequency','human_reach'):
        pattern=f'<figure class="human-chart" id="chart-{kind}">.*?</figure>'
        html=re.sub(pattern,lambda m:render_chart(kind),html,count=1,flags=re.S)
    for key,index in [('census',10),('human-barriers',34),('human-benefits',34),('prices',14),('energy',16),('human-frequency',34),('capability',13),('adoption',11),('employment',12),('adoption-responses',34),('adjacent-search',15),('adjacent-software',15)]:
        pattern=f'<aside [^>]*data-panel="{key}".*?</aside>'
        html=re.sub(pattern,lambda m:statistics(key,index),html,count=1,flags=re.S)
    # Keep the permanent page in step with the eight corresponding issue articles.
    for section,index in [('main',10),('adoption',11),('human-adoption',34),('neighboring-habitats',15),('employment',12),('capability',13),('prices',14),('energy',16)]:
        lead=re.search(r'\[CONCEPT: (.+?)\]',articles[index-1]['raw'])[1]
        start=html.index(f'id="{section}"')
        pattern=r'(<div class="concept-intro"><span class="concept-label">AI concept</span><p>).*?(</p>)'
        part,n=re.subn(pattern,lambda m:m[1]+escape(lead)+m[2],html[start:],count=1)
        assert n==1,section
        html=html[:start]+part
    html=updated_comparisons(html,articles)
    html=re.sub('<!-- readings -->.*?<!-- /readings -->','',html,flags=re.S)
    html=html.replace('<div id="census-compare">',field_readings()+'<div id="census-compare">',1)
    html=re.sub('<!-- winter -->.*?<!-- /winter -->','',html,flags=re.S)
    html=html.replace('<p class="reading-note">',winter_readings()+'<p class="reading-note">',1)
    html=re.sub('<!-- open weights -->.*?<!-- /open weights -->','',html,flags=re.S)
    view=(f'<!-- open weights --><section id="open-weights"><p class="eyebrow">China / Models that travel</p>'
          f'<h2>Where open models come from</h2>'
          f'<p>Seven labs based in China supplied the models that processed 83% of OpenRouter’s identified open-weight tokens in the year through November. Open weights let others download and adapt a model’s learned settings under its license.</p>'
          f'{open_shares()}<a href="{BASE}chinas-open-models-travel/">How a model from China learned Wolof →</a></section><!-- /open weights -->')
    html=re.sub(r'<!-- access -->.*?<!-- /access -->','',html,flags=re.S)
    html=re.sub(r'<!-- integrity -->.*?<!-- /integrity -->','',html,flags=re.S)
    html=html.replace('<!-- readings -->',view+access_reading()+integrity_reading()+'<!-- readings -->',1)
    from quarterly_record import render_record
    html=re.sub('<!-- quarterly record -->.*?<!-- /quarterly record -->','',html,flags=re.S)
    assert html.count('<!-- winter -->')==1
    html=html.replace('<!-- winter -->',render_record()+'<!-- winter -->',1)
    path.write_text(html)

def referral_chart():
    rows=reading_charts.records('2026-12-30/chatbot-visits.csv')
    by_day={r['period']:r['share_pct'] for r in rows if r['frequency']=='daily'}
    days=[('2026-11-30','Nov 30'),('2026-12-01','Dec 1'),('2026-12-02','Dec 2')]
    bars=''.join(f'<li><span>{label}</span><i aria-hidden="true"><b style="width:{by_day[day]}%"></b></i><strong>{by_day[day]}%</strong></li>' for day,label in days)
    return f'''<figure class="referral-swing" id="referral-swing"><figcaption>Who sent the visitor?</figcaption>
    <p>ChatGPT’s share of website visits traceable to a chatbot · Worldwide, all platforms · Daily, 0–100%</p>
    <ul>{bars}</ul>
    <p>From December 2 through 29 the daily share stayed between 93.94% and 97.68%. <a href="{BASE}neighboring-habitats/#watch-reading-the-river-gauge">What changed for the other chatbots?</a></p>
    <small><a href="https://gs.statcounter.com/ai-chatbot-market-share">Statcounter Global Stats</a> · <a href="https://creativecommons.org/licenses/by-sa/3.0/">CC BY-SA 3.0</a> · Retrieved December 30, 2026. The month is incomplete. Revisions are possible for 45 days.</small>
    <a class="swing-download" download href="/statistics/data/2026-12-30/chatbot-visits.csv">Daily and monthly readings (CSV) ↓</a></figure>'''

def winter_readings():
    path='/statistics/data/2026-12-19/'
    return f'''<!-- winter --><section class="dec-readings" id="december" aria-labelledby="dec-title"><div><p class="eyebrow">Business and traffic data · Dated observations</p><h2 id="dec-title">The December readings</h2>
    <p>Four new Census Bureau releases show recent use among U.S. employer businesses. The form uses “Super Intelligence” for AI. These dates cover reported use.</p>
    <figure class="dec-bars"><figcaption>Reported use in the previous two weeks</figcaption>'''+''.join(f'<div><span>{dates}</span><i><b style="width:{pct}%"></b></i><strong>{pct:.1f}%</strong></div>' for dates,pct in [('Oct 5–18',24.2),('Oct 19–Nov 1',25.0),('Nov 2–15',24.6),('Nov 16–29',24.7)])+f'''<small>Scale 0–100% · Census Bureau releases of Nov 5, Nov 19, Dec 3 and Dec 17. Small differences fall within survey uncertainty.</small></figure></div>
    <div><p><strong>Work.</strong> In November, payroll employment for ages 22–25 fell 4.2% year over year in the most exposed jobs and 1.3% in the least exposed jobs. Across all five groups combined, employment at those ages fell 3.1%. ADP Research, December 17.</p>
    <p><strong>Traffic.</strong> ChatGPT accounted for 95.16% of visits Statcounter traced to chatbots in December’s partial count, up from 4.91% in November. More visits likely became recognizable as coming from ChatGPT. The figures tell us little about people switching tools. <a href="#referral-swing">See the daily readings ↓</a></p>
    <p><strong>Software.</strong> Quarterly revenue rose 13% year over year at Salesforce through October 31 and 11% at Adobe through November 27. ServiceNow reported 20.5% growth through September 30.</p>
    <a href="{BASE}the-december-readings/">Read the comparisons and sources →</a>
    <p>More data (CSV) · <a download href="/statistics/data/publisher-clicks-2026-12-22.csv">Publisher clicks · Dec 22</a> · <a download href="/statistics/data/disclosures-2026-12-22.csv">Subscription renewals and AI disclosures · Dec 22</a> · <a download href="/statistics/data/{INFO["forecastbench_download"]}">ForecastBench · Dec 31</a> · <a download href="/statistics/data/{INFO["finch_download"]}">AI contest entries · Dec 28</a> · <a download href="/statistics/data/{INFO["kepler_download"]}">Kepler-80 g · Dec 28</a></p>
    <p class="downloads">December 19 files &nbsp; <a download href="{path}census.csv">Survey</a> · <a download href="{path}employment.csv">Jobs</a> · <a download href="{path}referrals.csv">Visits</a> · <a download href="{path}revenue.csv">Revenue</a> · <a download href="{path}clicks.csv">Search clicks</a></p>
    <small>Visits from Statcounter Global Stats, <a href="https://creativecommons.org/licenses/by-sa/3.0/">CC BY-SA 3.0</a>. The survey line and September referral charts preserve the October record.</small></div></section><!-- /winter -->'''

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
    path='/statistics/data/'+INFO['access_download']
    with (ROOT/path.lstrip('/')).open() as data:
        records=list(DictReader(data))
    clock={row['model']:row for row in records if row['elapsed_calendar_days']}
    def days(model):
        n=int(clock[model]['elapsed_calendar_days'])
        return f'{n} day' + ('s' if n != 1 else '')
    return f'''<!-- access --><section class="dec-readings" id="model-access" aria-labelledby="access-title">
    <div><p class="eyebrow">Model access · United States · December 31, 2026</p>
    <h2 id="access-title">How long does a head start last?</h2>
    <p>Count calendar days from a public announcement of restricted access until a wider rollout begins. We keep counting while the restriction applies.</p>
    <a href="{BASE}who-gets-through-the-gate/">Who gets through the gate? Five routes into AI →</a><br><a href="/forecasts/#y04">Will the gap widen in 2027? Forecast Y04 →</a></div>
    <div><p class="eyebrow">One completed interval</p>
    <p><strong>GPT-5.6 Sol · {days('GPT-5.6 Sol')}</strong><br>June 26 to July 9. The rollout began on eligible paid ChatGPT plans.</p>
    <p class="eyebrow">Two clocks still running</p>
    <p><strong>Claude Mythos 5.2 · {days('Claude Mythos 5.2')} so far</strong><br>Since November 9. Anthropic screens organizations.</p>
    <p><strong>GPT-Ada · {days('GPT-Ada')} so far</strong><br>Since December 21. OpenAI selects Voyager partners.</p>
    <a download href="{path}">December 31 intervals (CSV) ↓</a> · <a download href="/statistics/data/2026-12-22/model-access.csv">December 22 routes (CSV) ↓</a></div>
    </section><!-- /access -->'''

def updated_comparisons(html,articles):
    """Refresh the statistics page without changing the dated downloads."""
    def article_table(slug,cls):
        s=(ROOT/'issues/2026-q4'/slug/'index.html').read_text()
        return re.search(r'<div class="article-table reading-table '+cls+r'".*?</table></div>',s,re.S)[0]
    def insert(anchor,name,body):
        nonlocal html
        html=re.sub('<!-- '+name+' -->.*?<!-- /'+name+' -->','',html,flags=re.S)
        assert anchor in html,anchor
        html=html.replace(anchor,'<!-- '+name+' -->'+body+'<!-- /'+name+' -->'+anchor,1)
    # The December comparison replaces the earlier revenue table in both narrow and wide layouts.
    html=re.sub(r'(?:<p class="human-note">On narrow screens, scroll the table horizontally[^<]*</p>)?'
                r'<div class="human-table-scroll adjacent-revenue".*?</table></div><p><a download [^>]*>[^<]*</a></p>',
                '',html,count=1,flags=re.S)
    html=html.replace('Q4 remains open. September referral shares and earlier company quarters provide the opening record; October earnings releases report earlier periods. No completed Q4 outcome is shown.', 'The charts preserve the October record. The tables add November referrals and the December reports from Salesforce and Adobe.')
    html=html.replace('On a specialist test of <strong>68 mathematical conjectures</strong>, the highest reported score is <strong>3 resolved</strong>. A difficult, defined challenge gives future editions a useful place to look for change.', 'In the <strong>October 28 record</strong>, the highest score was <strong>3 of 68</strong>. Each model had one attempt at each problem, with a limit of $300 and 72 hours.')
    html=html.replace('Neighboring habitats / snapshot 30 October 2026','Neighboring habitats / October record and December updates')
    html=html.replace('<h3>Growth in neighboring habitats</h3>','<h3>Growth in neighboring habitats · October 30 record</h3>')
    html=re.sub(r'(<h2 id="adoption-title">).*?(</h2>)',lambda m:m[1]+escape(articles[10]['subtitle'])+m[2],html,count=1)
    html=html.replace('Share of U.S. employer businesses</h3>', 'U.S. employers · October 22 record</h3>')
    insert('<div class="chart-card"><div class="chart-top"><h3>U.S. employers · October 22 record','survey comparisons',
           article_table('adoption-spreads','census-rows stack-rows')+
           f'<p class="data-note">* The October form changed. November stands apart from the earlier series. See <a href="{BASE}the-december-readings/">the four new survey windows</a>.</p>')
    insert('<figure class="human-chart" id="chart-adjacent_search">','label comparisons',
           '<h3>September to November · Visits with an identifiable source</h3>'+
           article_table('the-december-readings','ref-share')+article_table('the-december-readings','ref-share missing-labels')+
           f'<p class="data-note">* Missing ChatGPT labels can shift every chatbot’s share. These figures count visits from clicked links. <a href="{BASE}the-december-readings/">Definitions and sources</a> · Statcounter, CC BY-SA 3.0. <a download href="/statistics/data/2026-12-19/referrals.csv">Visits · retrieved Dec 19 (CSV)</a></p>'+referral_chart())
    insert('<h3>AI disclosures: keep the measuring stick visible</h3>','quarter comparisons',
           '<h3>December update · Revenue and growth</h3>'+article_table('neighboring-habitats','money-rows stack-rows')+
           f'<p>Google reports one segment. The other rows cover whole companies. Salesforce rounds to $0.1 billion. For the acquisition and reporting dates, see <a href="{BASE}neighboring-habitats/">Neighboring habitats</a>. <a download href="/statistics/data/2026-12-19/revenue.csv">December 19 revenue (CSV)</a> · <a download href="/statistics/data/disclosures-2026-12-22.csv">December 22 disclosures (CSV)</a>.</p>')
    rows=reading_charts.payroll()
    start=html.index('<section class="stat-section" id="employment"')
    end=html.index('</section>',start)
    block=html[start:end].replace('Work under pressure in September','Work under pressure through November')
    block=re.sub('<p class="section-intro">.*?</p>', '<p class="section-intro">Among workers aged 22–25, the annual growth gap narrowed from 3.9 points in September to 2.9 points in November. The least exposed group lost ground faster.</p>',block,flags=re.S)
    charts=''.join(f'<div data-age="{age}"'+(' hidden' if age=='all' else '')+'>'+reading_charts.diagram('employment_trend',INFO,age)+'</div>' for age in ('young','all'))
    block=block[:block.index('</select></div></div>')]+'''</select></div></div><div id="employment-chart">'''+charts+'''</div>
<p class="chart-caption">June–November 2026. Figures from each ADP release as published. Exposure measures tasks that AI could affect. The payroll changes alone cannot identify a cause.</p></div>
'''+block[block.index('<details class="data-details">'):]
    block=block.replace('All four monthly releases','All six monthly releases')
    def row(r):
        values=[r['month']]+[reading_charts.signed(r[f'{group}_{key}_yoy_pct']) for group in ('young','all') for key in ('high','least')]+[r['published']]
        return '<tr>'+''.join(f'<td>{x}</td>' for x in values)+'</tr>'
    block=re.sub('<tbody>.*?</tbody>', '<tbody>'+''.join(map(row,rows))+'</tbody>',block,flags=re.S)
    block=block.replace('Download employment data (CSV)</a>', 'June–September (CSV)</a> · <a download href="data/2026-12-19/employment.csv">October–November (CSV)</a>')
    latest=f' · <a href="{rows[-2]["source"]}">October</a> · <a href="{rows[-1]["source"]}">November</a>'
    block=block.replace(latest,'').replace('September</a>. These are one evidence family.', 'September</a>'+latest+'. These are one evidence family.')
    html=html[:start]+block+html[end:]
    scores=[r for r in reading_charts.records(INFO['forecastbench_download']) if r['use']=='issue snapshot']
    from datetime import date
    day=date.fromisoformat(scores[0]['table_date']).strftime('%B %d')
    insert('<section class="stat-section" id="capability"', 'forecast ranges',
           f'<section class="stat-section" id="forecast-race"><h2>How close was the forecasting contest?</h2><p>ForecastBench, {day} · Brier Index out of 100. Higher scores are better. {scores[0]["Team"]} faced {scores[0]["N"]} questions and experts {scores[1]["N"]}. The question sets differ. For each question, the middle probability given by the experts represents the group.</p>'+reading_charts.diagram('storm_ranges',INFO)+f'<p>Forecasting Research Institute · CC BY-SA 4.0 · <a href="{BASE}who-saw-the-storm-coming/">Question types and sources</a> · <a download href="/statistics/data/{INFO["forecastbench_download"]}">{day} results (CSV)</a></p></section>')
    insert('<p class="update-link"><a href="/issues/2026-q4/a-demanding-proving-ground/">December 16 experiment','math spending',reading_charts.diagram('math_budgets',INFO))
    return html
