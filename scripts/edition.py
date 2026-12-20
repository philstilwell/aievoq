"""Reading aids shared by the issue and the two permanent departments."""
from html import escape
from pathlib import Path
import re,json,hashlib
ROOT=Path(__file__).resolve().parents[1]
BASE='/issues/2026-q4/'
INFO=json.loads((ROOT/'content/edition-v0.32.json').read_text())
OUTLOOK=json.loads((ROOT/'forecasts/data/forecast-register-2026-10-30.json').read_text())['forecasts']
ASSETS=json.loads((ROOT/'content/web-assets.json').read_text())
def assets():
    return ''.join(f'<link rel="stylesheet" href="/{file}?v={hashlib.sha256((ROOT/file).read_bytes()).hexdigest()[:10]}">' if file.endswith('css') else f'<script src="/{file}?v={hashlib.sha256((ROOT/file).read_bytes()).hexdigest()[:10]}" defer></script>' for file in ('field.css','field.js'))
def menu():
    return f'''<button class="menu-toggle" type="button" aria-controls="site-nav" aria-expanded="false" hidden>Menu <span aria-hidden="true">+</span></button><nav id="site-nav" aria-label="Main navigation"><a href="{BASE}">Read the issue</a><a href="/statistics/">Statistics</a><a href="/forecasts/">Forecasts</a><a href="{BASE}sources/">Sources</a></nav>'''
def name(a):
    return INFO['display'].get(str(a['index']),a['subtitle'] if a['title'].startswith('October ') else a['title'])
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
def paths(articles):
    return '<div class="paths">'+route(articles,[18,26,59],'Three stories to start')+route(articles,[17,54],'By date')+route(articles,[7,8,9],'By species')+route(articles,[10,15,34],'By the numbers')+'</div>'
def prepare(a,body,articles):
    key=str(a['index'])
    if key in INFO['hero']:
        body=body.replace('<figure class="species-reading">','<figure class="species-reading"><div class="frame-mark">').replace('loading="lazy"><figcaption><h3>Reading the portrait','loading="eager"></div><figcaption><h3>Reading the portrait')
        body=body.replace('alt="'+a['title']+'"','alt="'+{'7':'A moss-green bird sorts ivory tiles, one held in its narrow beak.','8':'A teal octopus holds a key, paper tray and pen, tethered by a cord.','9':'A blue spider spins a geometric web, with an amber thread stretching to a separate checking frame.'}[key]+'"')
        first=body.index('<h2 ')
        stop=body.index('</figure>')+9
        segment=body[first:stop]
        title,rest=segment.split('</h2>',1)
        body=body[:first]+'<div class="portrait-pair">'+rest+title+'</h2></div>'+body[stop:]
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
    links=INFO['routes'].get(key)
    if links:
        headings=[(k,t)for k,t in re.findall(r'<h3 id="([^"]+)">([^<]+)</h3>',body)]
        options=''.join(f'<a href="#{next(k for k,t in headings if t.startswith(prefix))}">{escape(label)}</a>' for prefix,label in links)
        location=body.find('</aside>')+8
        body=body[:location]+'<nav aria-label="In this article" class="jump-row"><span>In this article</span>'+options+'</nav>'+body[location:]
    if key in INFO['links']:body+=route(articles,INFO['links'][key],'Follow the trail')
    return body
def forecast_hero(html):
    s=html.index('<section class="forecast-hero">')
    e=html.index('<section id="outlook"')
    art=re.search('<figure>.*?</figure>',html[s:e],re.S)[0]
    return html[:s]+'''<section class="forecast-hero"><p class="eyebrow">Forecasts &amp; accountability &nbsp; / &nbsp; October 30 draft</p><h1>The next <em>season.</em></h1><div class="concept-intro"><span class="concept-label">AI concept</span><p>A forecast names an outcome, a deadline and a test. The probability is an editorial judgment. Each prediction stays on record so readers can see how well it held up.</p></div>'''+art+winter().replace('/forecasts/#q01','#q01')+'''<div class="issue-actions"><a class="button" href="#outlook">Explore six drafts ↓</a><a href="#scorecard">View the scorecard</a></div></section>'''+html[e:]
def update_landing():
    for name in ['index.html','statistics/index.html']:
        path=ROOT/name
        html=path.read_text()
        html=re.sub(r'<!-- field assets -->.*?<!-- /field assets -->','',html,flags=re.S)
        html=html.replace('</head>','<!-- field assets -->'+assets()+'<!-- /field assets --></head>')
        html=re.sub(r'(?:<button class="menu-toggle".*?</button>)?<nav [^>]*aria-label="Main navigation".*?</nav>',menu(),html,count=1,flags=re.S)
        if name=='index.html':
            html=html.replace('<body>','<body class="home-page">')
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
        path.write_text(html)
