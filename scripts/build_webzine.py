"""Build the complete web issue from preserved editorial sources (stdlib only)."""
from pathlib import Path
from html import escape
import collections
import hashlib
import json
import math
import reading_charts
import re
import unicodedata
from adoption_components import render_chart
from adjacent_components import render_adjacent_chart
from forecast_components import render_forecasts
import edition

ROOT = Path(__file__).resolve().parents[1]
BASE = '/issues/2026-q4/'
ORIGIN = 'https://aievoq.com'
VERSION = edition.INFO['version']
CSS_VERSION = hashlib.sha256((ROOT/'webzine.css').read_bytes()).hexdigest()[:12]
DATE = edition.INFO['reviewed_on']
REVIEW_DATE = edition.CUTOFF
SOURCE = ROOT/'content'/f'q4-2026-v{VERSION}.md'
raw = SOURCE.read_text()
assets = json.loads((ROOT/'content/web-assets.json').read_text())
panels = json.loads((ROOT/'content'/f'key-statistics-v{VERSION}.json').read_text())['panels']
OUT = ROOT/BASE.strip('/')
OUT.mkdir(parents=True,exist_ok=True)

def slug(text):
    # Keep the already published address when the headline changes.
    if text == 'Riemann and the rush of proofs':return 'what-did-the-spider-catch'
    if text == 'The mimicry watch':return 'more-features-for-the-field-journal'
    if text == 'How to read the evidence':return 'our-continuing-workshop'
    if text == 'Fork it: the right for purists to branch':
        return "fork-it-the-right-to-branch"
    ascii_text = unicodedata.normalize('NFKD',text).encode('ascii','ignore').decode().lower()
    return re.sub(r'[^a-z0-9]+','-',ascii_text).strip('-')

def inline(text):
    """The manuscript uses bold, emphasis, bare URLs and numbered references."""
    pattern = r'https?://[^\s<>]+|\*\*(?!\s)([^*]+)\*\*|\*(?!\s)([^*]+)\*|\[(\d+)\]'
    result=[]; start=0
    for m in re.finditer(pattern,text):
        result.append(escape(text[start:m.start()]))
        if m.group(1): result.append('<strong>'+inline(m.group(1))+'</strong>')
        elif m.group(2): result.append('<em>'+inline(m.group(2))+'</em>')
        elif m.group(3): result.append(f'<a class="reference" href="{BASE}sources/#source-{m.group(3)}" aria-label="Source {m.group(3)}">[{m.group(3)}]</a>')
        else:
            url=m.group().rstrip('.,;')
            result.append(f'<a href="{escape(url,quote=True)}">{escape(url)}</a>'+escape(m.group()[len(url):]))
        start=m.end()
    result.append(escape(text[start:]))
    return ''.join(result)

GROUPS=edition.INFO['departments']
order=[i for d in GROUPS for i in d['ids']]
def category(index):
    return next((d['name'] for d in GROUPS if index in d['ids']),'Sources')

sections=[]
for index,section in enumerate(raw.split('---PAGE---')):
    title=re.search(r'^# (.+)',section,re.M)
    if not title: continue
    subtitle=re.search(r'^## (.+)',section,re.M)
    title=title.group(1)
    sections.append({'index':index,'title':title,'subtitle':subtitle.group(1) if subtitle else '', 'slug':edition.INFO.get('article_paths',{}).get(str(index),slug(title)),'raw':section.strip(),'category':category(index),'minutes':max(1,math.ceil(len(section.split())/220)), 'source':title.startswith('Sources')})
articles=[a for a in sections if not a['source']]
source_sections=[a for a in sections if a['source']]
refs={}
for a in source_sections:
    for n,body in re.findall(r'^\[(\d+)\] (.+)$',a['raw'],re.M):
        assert n not in refs, f'Duplicate source {n}'
        refs[n]=body
assert set(map(int, refs)) == set(range(1, len(refs)+1))
ARTICLE_COUNT = raw.count('[CONCEPT:')
STATS_COUNT = raw.count('[STATS:')
SOURCE_COUNT = len(refs)

def image(item,alt,cls='',eager=False):
    return f'<img src="{item["src"]}" width="{item["width"]}" height="{item["height"]}" alt="{escape(alt,quote=True)}" class="{cls}" loading="{"eager" if eager else "lazy"}" decoding="async">'

def figure(kind):
    if kind in reading_charts.CHARTS:return reading_charts.diagram(kind,edition.INFO)
    if kind in ('finch_selection','discovery_path','integrity_replay','integrity_replies','refusal_cost'):
        return edition.evidence_chart(kind)
    if kind.startswith('adjacent_'):
        return render_adjacent_chart(kind)
    if kind.startswith('human_'):
        return render_chart(kind)
    if kind=='cast_cover':
        return '<div class="issue-cast">'+''.join(f'<figure><img src="/assets/{k}.webp" width="1122" height="1402" alt="{n}" loading="lazy"><figcaption>{n}</figcaption></figure>' for k,n in [('ledgerfinch','The Ledgerfinch'),('relay-octopus','The Relay Octopus'),('proofweaver','The Proofweaver')])+'</div>'
    if kind.startswith('people_pair'):
        pairs=[('sam-altman','dario-amodei'),('demis-hassabis','fei-fei-li'),('jensen-huang','arthur-mensch'),('mark-zuckerberg','elon-musk')]
        html='<div class="people-pair">'
        for key in pairs[int(kind[-1])-1]:
            p=assets['portraits'][key]
            html+=f'<figure>{image(p,"Editorial caricature of "+p["name"])}<figcaption><h3>{escape(p["name"])}</h3><p class="portrait-title">{escape(edition.INFO.get("portrait_titles",{}).get(key,p["title"]))}</p><p>{inline(p["role_line"])}</p><p>{inline(edition.INFO["portrait_captions"][key])}</p></figcaption></figure>'
        return html+'</div>'
    item=assets['figures'][kind]
    if item['type']=='portrait':
        name={'ledgerfinch':'The Ledgerfinch','relay_octopus':'The Relay Octopus','proofweaver':'The Proofweaver'}[kind]
        return f'<figure class="species-reading"><img src="{item["src"]}" width="1122" height="1402" alt="{name}" loading="lazy"><figcaption><h3>Reading the portrait</h3><dl>'+''.join(f'<div><dt>{escape(a)}</dt><dd>{escape(b)}</dd></div>' for a,b in edition.INFO.get('species_entries',{}).get(kind,item['entries']))+'</dl></figcaption></figure>'
    title=item['text'].splitlines()[0].strip().title()
    readable_text='\n'.join(re.sub(r'\s+',' ',line).strip() for line in item['text'].splitlines() if line.strip())
    return f'<figure class="issue-diagram"><div class="diagram-scroll" tabindex="0" role="region" aria-label="{escape(title,quote=True)}; scroll to see the full figure">{image(item,title+". Full text follows below.")}</div><figcaption><a href="{item["src"]}">Enlarge figure</a> <span>Scroll across on small screens.</span></figcaption><details><summary>Read the figure’s text <span aria-hidden="true">+</span></summary><pre>{inline(readable_text)}</pre></details></figure>'

def statistics(key,idx):
    d=panels[key]
    head=f'<p class="key-statistics-title">Key statistics</p><p class="key-statistics-scope">{inline(d["scope"])}</p><dl>'+''.join(f'<div><dt>{inline(m["label"])}</dt><dd>{inline(m["value"])}</dd></div>' for m in d['metrics'])+'</dl>'
    comparison=f'<p class="key-statistics-comparison">{inline(d["comparison"])}</p>'
    bottom=comparison+f'<p class="key-statistics-limit">{inline(d["limits"])}</p><p class="key-statistics-source">{inline(d["source"])} '+', '.join(inline(f'[{n}]') for n in d['refs'])+'</p>'
    if str(idx) in edition.INFO['months']:
        return edition.month_feature(inline,idx,head+bottom)
    if str(idx) in edition.INFO['callbacks']:
        return edition.callout(inline,articles[idx-1],head+bottom,articles,panels)
    if key=='winter-use':
        bottom=bottom.replace('These are survey estimates.', 'The revised survey calls AI “Super Intelligence”. These are survey estimates.')
    if key in {'river','research-integrity','forecast-race','clicks','public-control','employment','learning','barclays','human-frequency','access'}:
        return f'<aside class="key-statistics" id="key-{key}" data-panel="{key}" aria-label="Key statistics">'+head+bottom+'</aside>'
    return f'<aside class="key-statistics" id="key-{key}" data-panel="{key}" aria-label="Key statistics">'+head+comparison+'<details><summary>How to read this · Sources</summary>'+bottom.removeprefix(comparison)+'</details></aside>'

def render(section,source_mode=False,idx=None):
    lines=section.strip().splitlines(); out=[];i=0; headings=collections.Counter()
    while i<len(lines):
        line=lines[i].strip();i+=1
        if not line or line.startswith('# '): continue
        if line.startswith('[CONCEPT:'):
            out.append('<div class="concept-intro"><span class="concept-label">AI concept</span><p>'+inline(line[len('[CONCEPT:'):-1].strip())+'</p></div>');continue
        m=re.fullmatch(r'\[NOTE:([^|]+)\|(.+)\]',line)
        if m:
            copy=m[2].strip()
            comparison=''
            if ' :: ' in copy:
                fields,copy=copy.split(' :: ',1)
                cells=fields.split(' // ')
                assert 2<=len(cells)<=3
                comparison='<ul class="note-figures">'+''.join('<li>'+inline(cell)+'</li>' for cell in cells)+'</ul>'
            out.append('<aside class="quarter-note"><h3>'+inline(m[1].strip())+'</h3>'+comparison+'<p>'+inline(copy)+'</p></aside>');continue
        m=re.fullmatch(r'\[WATCH:([^|]+)\|(.+)\]',line)
        if m:
            out.append('<aside class="field-watch" id="watch-'+slug(m[1].strip())+'" aria-label="Field note"><p class="field-watch-label">Field note</p><h3>'+inline(m[1].strip())+'</h3><p>'+inline(m[2].strip())+'</p></aside>');continue
        m=re.fullmatch(r'\[STATS:([^\]]+)\]',line)
        if m:out.append(statistics(m[1],idx));continue
        m=re.fullmatch(r'\[FIGURE:(\w+)\]',line)
        if m:out.append(figure(m[1]));continue
        m=re.fullmatch(r'\[PLATE:([a-z-]+):(\d+)\]',line)
        if m:
            item=assets['plates'][m[1]]
            caption=edition.INFO.get('plate_captions',{}).get(m[1],item['caption'])
            caption=edition.INFO.get('article_captions',{}).get(str(idx),{}).get(m[1],caption)
            cls='editorial-plate editorial-plate-small' if int(m[2])<=100 else 'editorial-plate'
            artwork=image(item,item['alt'],eager=(m[1] in ('after-mathematics','open-models-travel','storm-watch','garden-gate','finch-seed','pioneer-tree','two-watersheds','mimicry-watch','flock-payroll','hard-seeds','river-gauge','taxi-beetles','acacia-guards','paper-wing','wrong-doorway','second-nest','flight-paths','morning-test','bird-band')))
            full_link=''
            if item.get('full_size') and str(idx) not in edition.INFO['months']:
                href=escape(item['full_size'],quote=True)
                artwork=f'<a href="{href}" aria-label="Open illustration at full size">{artwork}</a>'
                label='View full-size illustration' if m[1] in ('after-mathematics','open-models-travel','storm-watch','garden-gate','finch-seed','pioneer-tree','two-watersheds','mimicry-watch','flock-payroll','hard-seeds','river-gauge','taxi-beetles','acacia-guards','paper-wing','wrong-doorway','second-nest','flight-paths','morning-test','bird-band') else 'View full-size overview'
                full_link=f' <a href="{href}">{label}</a>'
            out.append(f'<figure class="{cls}">'+artwork+f'<figcaption><span>Figure {item["number"]:02}</span> {inline(caption)}{full_link}</figcaption></figure>');continue
        if line.startswith('|'):
            block=[line]
            while i<len(lines) and lines[i].strip().startswith('|'):block.append(lines[i].strip());i+=1
            rows=[[cell.strip() for cell in r.strip('|').split('|')] for r in block if not re.match(r'^\|[\s:|\-]+\|$',r)]
            definition_table=rows[0]==['Term','Meaning and example']
            table_class='article-table definition-table' if definition_table else 'article-table'
            table_type={'Chance of Yes':'forecast-change','Of search referrals':'ref-share','Of chatbot referrals':'ref-share missing-labels',
                'Shared dynamic':'field-questions stack-rows','December update / Quarter ends':'money-rows stack-rows',
                'Observation month':'job-rows','Window':'census-rows stack-rows','Use dates':'census-rows stack-rows',
                'What to watch':'baseline-rows stack-rows','Kind of question':'score-rows stack-rows'}.get(rows[0][0])
            if table_type:table_class+=' reading-table '+table_type
            table_label='Terms, meanings and examples' if definition_table else 'Data table; scroll horizontally if needed'
            if table_type:table_label=rows[0][0]+' • '+rows[0][-1]
            table=f'<div class="{table_class}" role="region" tabindex="0" aria-label="{table_label}"><table><thead><tr>'+''.join('<th scope="col">'+inline(c)+'</th>' for c in rows[0])+'</tr></thead><tbody>'
            for row in rows[1:]:
                table+='<tr>'
                for col,cell in enumerate(row):
                    attrs=f' data-field="{escape(rows[0][col],quote=True)}"' if table_type else ''
                    value=inline(cell)
                    if col==0 and table_type and cell.startswith('**') and '** ' in cell:
                        title,other=cell.split('** ',1)
                        value=inline(title+'**')+' <span>'+inline(other)+'</span>'
                    if table_type and col>0:value='<span>'+value+'</span>'
                    table+=f'<td{attrs}>{value}</td>'
                table+='</tr>'
            out.append(table+'</tbody></table></div>');continue
        if line.startswith('##'):
            level=3 if line.startswith('### ') else 2
            text=line[level+1:];key=slug(edition.INFO.get('heading_aliases',{}).get(str(idx),{}).get(text,text));headings[key]+=1
            out.append(f'<h{level} id="{key}-{headings[key]}">{inline(text)}</h{level}>');continue
        block=[line]
        while i<len(lines) and lines[i].strip() and not lines[i].startswith(('#','|','[FIGURE:','[PLATE:','[CONCEPT:','[STATS:','[WATCH:','[NOTE:')):
            block.append(lines[i].strip());i+=1
        text=' '.join(block)
        ref=re.match(r'^\[(\d+)\] ',text) if source_mode else None
        if ref:
            origin=articles[source_context[ref[1]]-1]
            fragment=('#the-seed-the-finch-left-behind-1' if ref[1] in ('289','290','291','292') else
                      '#the-ecology-of-discovery-1' if ref[1] in ('293','294','295') else
                      '#when-an-author-writes-back-1' if 300<=int(ref[1])<=303 else
                      '#who-gets-the-veto-1' if 309<=int(ref[1])<=313 else '')
            where=f'<a class="record-story" href="{BASE}{origin["slug"]}/{fragment}">Cited in {escape(edition.name(origin))} →</a>'
            out.append(f'<p class="source-entry" id="source-{ref[1]}"><span class="source-number">[{ref[1]}]</span> '+inline(text[ref.end():])+where+'</p>')
        else:out.append('<p>'+inline(text)+'</p>')
    return '\n'.join(out)

def shell(title,description,path,body,extra_head='',body_class=''):
    if 'class="human-chart"' in body:
        extra_head += '<link rel="stylesheet" href="/statistics/human-adoption.css?v=0.29"><script src="/statistics/human-adoption.js?v=0.22" defer></script>'
    canonical=ORIGIN+path
    share_image='/assets/watering-hole.webp'
    if path==BASE+'who-saw-the-storm-coming/':share_image=assets['plates']['storm-watch']['src']
    extra_head+=edition.assets()
    return f'''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{escape(title)} — AIEVOQ</title><meta name="description" content="{escape(description,quote=True)}"><meta name="theme-color" content="#132432">
<link rel="canonical" href="{canonical}"><link rel="icon" href="/assets/favicon.svg" type="image/svg+xml"><link rel="stylesheet" href="/styles.css"><link rel="stylesheet" href="/webzine.css?v={CSS_VERSION}">
<meta property="og:type" content="article"><meta property="og:title" content="{escape(title,quote=True)}"><meta property="og:description" content="{escape(description,quote=True)}"><meta property="og:url" content="{canonical}"><meta property="og:image" content="{ORIGIN}{share_image}"><meta name="twitter:card" content="summary_large_image">{extra_head}</head>
<body class="{body_class}"><a class="skip-link" href="#main">Skip to content</a><div class="page">
{edition.menu()}
<main id="main">{body}</main><footer><div><a class="footer-brand" href="/">AIEVOQ</a><p>AI Evolution Quarterly · Phil Stilwell<br><a href="{BASE}">Issue cover</a> · <a href="{BASE}#contents">Contents</a></p></div><p class="footer-motto">Observe. Question. Revisit.</p><p class="copyright">© 2026 Phil Stilwell</p></footer></div></body></html>'''

def write(path,html):
    dest=ROOT/path.strip('/')/'index.html';dest.parent.mkdir(parents=True,exist_ok=True);dest.write_text(html)

assert sorted(order)==[a['index'] for a in articles]
reading=[articles[i-1] for i in order]
for number,record in enumerate(reading,1):record['ordinal']=number
search=[]
source_context=dict(edition.INFO['source_context'])
terms=json.loads((ROOT/'content/search-terms.json').read_text())
for pos,a in enumerate(reading):
    path=BASE+a['slug']+'/'
    headline=edition.name(a)
    article_context=a['category']+(' · '+a['title'] if headline!=a['title'] else '')
    if a['index']==80: article_context+=' · Quarterly watch'
    if str(a['index']) in edition.INFO['hero']: article_context+=' · '+edition.INFO['hero'][str(a['index'])]
    concept=re.search(r'\[CONCEPT: (.+)\]',a['raw'])
    description=concept[1] if concept else a['subtitle']
    header=f'<div class="reading-toolbar"><a href="{BASE}#group-{slug(a["category"])}">← Contents</a><span>{pos+1:02} / {len(reading)} · Q4 2026</span></div><article class="reading-article"><header class="article-heading"><p class="eyebrow">{escape(article_context)} <span class="slash">/</span> {a["minutes"]} min read</p><h1>{escape(headline)}</h1><p class="edition-date">By Phil Stilwell · Evidence through {REVIEW_DATE}</p></header>'
    body_source=a['raw'].replace('## '+a['subtitle']+'\n','',1) if headline!=a['title'] else a['raw']
    body=edition.prepare(a,render(body_source,idx=a['index']),articles)
    if str(a['index']) in edition.INFO['months']:
        header=header.replace('<article class="reading-article">',edition.month_tabs(articles,a['index'])+'<article class="reading-article month-brief">')
    if a['index']==59:
        header='<div class="season-intro">'+header.split('<article class="reading-article">')[0]+'</div><article class="reading-article"><section class="season-night">'+header.split('<article class="reading-article">')[1]
        body=body.replace('<section class="reader-ballot"','</section><section class="reader-ballot"',1)
    if a['index'] in (7,8,9,59,15,68,70,73):header=header.replace('class="reading-article"','class="reading-article wide-story"')
    header=header.replace('<article class=',f'<article data-minutes="{a["minutes"]}" class=',1)
    # Give every actual citation an address so a reader can return from the source.
    count=iter(range(1,9999))


    numbers=sorted(set(re.findall(r'\[(\d+)\]',a['raw']))|{str(n) for k in re.findall(r'\[STATS:([^\]]+)\]',a['raw']) for n in panels[k]['refs']},key=int)
    source_note=''
    if a['index'] in (55,56,57,58): numbers=sorted(set(numbers)|set(re.findall(r'aria-label="Source (\d+)"',body)),key=int)
    for n in numbers:source_context.setdefault(n,a['index'])
    if numbers:
        source_note='<aside class="article-sources"><h2>Sources for this article</h2><p>'+', '.join(inline(f'[{n}]') for n in numbers)+f'</p><p>Open a numbered reference for its full citation, date and limitations in the <a href="{BASE}sources/">source ledger</a>.</p></aside>'
    def address_citations(markup):
        return re.sub('<a class="reference"',lambda m:f'<a class="reference" id="reading-{next(count)}"',markup)
    body=address_citations(body)
    source_note=address_citations(source_note)
    previous=reading[pos-1] if pos else None
    nxt=reading[pos+1] if pos<len(reading)-1 else None
    crossing=edition.INFO['crossings'].get(str(a['index']))
    assert bool(crossing)==bool(nxt and a['category']!=nxt['category'])
    lead=''
    label='Next in '+escape(nxt['category']) if nxt else 'Source ledger'
    if crossing:
        assert nxt['index']==crossing['to']
        number=next(n for n,d in enumerate(GROUPS,1) if nxt['index'] in d['ids'])
        label=f'Next / {number:02}  {escape(nxt["category"])}'
        lead=f'<em>{escape(crossing["text"])}</em>'
    nav='<nav class="article-pagination" aria-label="Continue reading">'
    nav+=f'<a rel="prev" href="{BASE+previous["slug"]+"/" if previous else BASE}"><span>← Previous</span><strong>{escape(edition.name(previous)) if previous else "Issue contents"}</strong></a>'
    nav+=f'<a rel="next" href="{BASE+nxt["slug"]+"/" if nxt else BASE+"sources/"}"><span>{label} →</span><strong>{escape(edition.name(nxt)) if nxt else "Sources and figure notes"}</strong>{lead}</a></nav>'
    assert body.count('<!-- reading-order -->')==1
    body=body.replace('<!-- reading-order -->',nav)
    data={'@context':'https://schema.org','@type':'Article','headline':headline,'description':description,'author':{'@type':'Person','name':'Phil Stilwell'},'dateModified':DATE,'isPartOf':{'@type':'PublicationIssue','name':'AI Evolution Quarterly — Q4 2026','issueNumber':'1'},'mainEntityOfPage':ORIGIN+path}
    write(path,shell(headline,description,path,header+body+source_note+'</article>', '<script type="application/ld+json">'+json.dumps(data).replace('<','\\u003c')+'</script>','article-page'))
    search.append({'slug':a['slug'],'label':headline,'terms':terms.get(a['slug'],[])+edition.INFO.get('old_titles',{}).get(str(a['index']),[]),'minutes':a['minutes'],'title':headline+' '+a['title'],'subtitle':a['subtitle'],'category':a['category'],'text':re.sub(r'\[(?:CONCEPT|STATS|FIGURE|PLATE|WATCH):',' ',a['raw'])})

# Preserve addresses readers may have bookmarked in earlier drafts.
for old,idx in [('october-the-trail-so-far',17),('november-december',54)]:
    target=BASE+articles[idx-1]['slug']+'/'
    label=escape(articles[idx-1]['title'])
    write(BASE+old+'/',f'''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{label} — AIEVOQ</title><link rel="icon" href="/assets/favicon.svg"><link rel="canonical" href="{ORIGIN}{target}">
<script>location.replace("{target}"+location.search+location.hash)</script>
<noscript><meta http-equiv="refresh" content="0;url={target}"></noscript></head>
<body><a href="{target}">{label}</a> · <a href="{BASE}december-in-brief/">December in brief</a></body></html>''')

# Source sections stay together, with unique numbered destinations.
source_toc='<nav class="source-toc" aria-label="Source sections">'+''.join(f'<a href="#source-section-{a["index"]}">{escape(a["title"])}</a>' for a in source_sections)+'</nav>'
source_html=f'<div class="reading-toolbar"><a href="{BASE}#contents">← Contents</a><span>Issue 01 · Q4 2026</span></div><header class="sources-heading"><p class="eyebrow">The evidence trail</p><h1>Sources &amp; figure notes</h1><p>All {SOURCE_COUNT} references, with the original research notes, attribution and limits. Selected evidence reviewed through {REVIEW_DATE}.</p></header>'+source_toc+'<div class="reading-article source-ledger">'
for a in source_sections:
    source_html+=f'<section id="source-section-{a["index"]}" class="source-section"><h2 class="source-section-title">{escape(a["title"])}</h2>'+render(a['raw'],True)+'</section>'
source_html=source_html.replace('</header>','</header><form class="source-finder" id="find-source" hidden><label for="source-no">Find a source by number</label><input type="number" inputmode="numeric" min="1" max="'+str(SOURCE_COUNT)+'" required id="source-no" placeholder="1–'+str(SOURCE_COUNT)+'"><button>Find</button><a hidden id="back-to-reading">Back to the article ↑</a></form>',1)
source_html+=f'</div><p class="end-link"><a href="{BASE}#contents">Contents ↑</a></p>'
write(BASE+'sources/',shell('Sources & figure notes',f'All {SOURCE_COUNT} sources and research notes for the first issue of AI Evolution Quarterly.',BASE+'sources/',source_html))

hero=f'''<section class="issue-cover"><div><p class="eyebrow">Volume 1 / Issue 1 / October–December 2026</p><h1>The struggle<br>for a <em>niche.</em></h1><p class="issue-deck">Biological Metaphors that Reflect the Discoveries and Complexities within This Quarter's AI Ecosystem</p><p class="issue-description">We know how birds compete for food. What can that tell us about AI systems competing for work?</p><div class="issue-actions"><a class="button" href="{BASE}welcome-to-the-ai-jungle/">Start reading <span aria-hidden="true">→</span></a>{edition.pdf_button()}<a href="#contents">Contents ↓</a></div><p class="issue-version">Reporting through {REVIEW_DATE}</p></div><figure><a href="{BASE}welcome-to-the-ai-jungle/">{image(assets['cover'],'AI Evolution Quarterly, issue 01: an illustrated AI ecosystem on warm ivory paper.',eager=True)}</a><figcaption>The first issue · Phil Stilwell</figcaption></figure></section>
<div class="issue-facts"><span><strong>{ARTICLE_COUNT}</strong> articles &amp; field notes</span><span><strong>{STATS_COUNT}</strong> Key statistics panels</span><span><strong>{SOURCE_COUNT}</strong> sources</span><a href="/statistics/">Interactive census &amp; data →</a></div>'''
contents='''<section id="contents" class="issue-contents"><div class="contents-heading"><div><p class="eyebrow">Explore the complete issue</p><h2>Contents</h2></div><p>'''+f'{len(reading)} sections · {ARTICLE_COUNT} articles and field notes, plus the issue introduction and the evidence guide.'+'''</p></div><form class="contents-tools" id="contents-tools" role="search" hidden><div><label for="article-search">Find an article, concept or name</label><input id="article-search" type="search" placeholder="Try robotaxis, jobs, math…" autocomplete="off"></div><div><label for="department">Department</label><select id="department"><option value="">All departments</option>'''+''.join(f'<option>{escape(name)}</option>' for name in [d["name"] for d in GROUPS])+'''</select></div><button type="reset">Clear</button></form><p id="search-status" role="status" hidden></p><p id="no-results" hidden>No matching articles. Try a broader term or choose all departments.</p>'''
jumps=''.join(f'<a href="#group-{slug(d["name"])}"><b>{number:02}</b>{escape(d["name"])}</a>' for number,d in enumerate(GROUPS,1))
contents+=f'<div class="browse-options"><nav class="part-index" aria-label="Jump to a department">{jumps}</nav>'+edition.month_strip(articles)+'<details class="topics"><summary>Explore by topic</summary>'+edition.paths(articles)+'</details></div>'
for number,d in enumerate(GROUPS,1):
    name=d['name']
    group=[a for a in reading if a['category']==name]
    contents+=f'<section class="contents-group" aria-labelledby="group-{slug(name)}"><div class="group-label"><h3 id="group-{slug(name)}">{number:02} &nbsp; {escape(name)}</h3><p class="department-hint">{escape(d["hint"])}</p><a class="to-index" href="#contents">All departments ↑</a></div><ol>'
    for a in group:
        label="Issue and contents" if a["index"]==1 else edition.name(a)
        sub=a['title'] if a['title'].startswith('October ') and a['index']!=17 else a['subtitle']
        contents+=f'<li class="contents-entry" data-slug="{a["slug"]}" data-category="{escape(name,quote=True)}"><a href="{BASE+a["slug"]}/"><span class="contents-number">{a["ordinal"]:02}</span><span><strong>{escape(label)}</strong><small>{escape(sub)}</small></span><span class="reading-time">{a["minutes"]} min <span aria-hidden="true">↗</span></span></a></li>'
    contents+='</ol></section>'
contents+=f'</section><aside class="issue-evidence"><div><p class="eyebrow">Keep the evidence close</p><h2>Where did that number come from?</h2><p>Find all {SOURCE_COUNT} citations and the complete research notes, including the limits of each comparison and the provenance of the illustrations.</p><a href="{BASE}sources/">Open the source ledger →</a></div><div><h3>What counts as a change?</h3><p>A new model can outperform its predecessor in one test. A quarterly trend asks a different question. Did the same measure move over time?</p><p><a href="{BASE}our-continuing-workshop/">How to read the evidence →</a></p></div></aside>'
write(BASE,shell('Issue 01 — The struggle for a niche',f'Read the full illustrated Q4 2026 webzine: {ARTICLE_COUNT} articles and field notes, {STATS_COUNT} Key statistics panels and {SOURCE_COUNT} sources.',BASE,hero+contents,'','issue-page'))
(OUT/'search-index.json').write_text(json.dumps(search,ensure_ascii=False)+'\n')

write('/forecasts/', shell('Forecasts & scorecard', 'Dated AI forecasts for the next quarter and year, with preserved tests, evidence and a future accuracy scorecard.', '/forecasts/', edition.forecast_hero(render_forecasts(edition.INFO["forecast_register"])), '<link rel="stylesheet" href="/forecasts/forecasts.css?v=20261231a"><script src="/forecasts/forecasts.js?v=0.42" defer></script>', 'forecast-page'))

# Explicit, reproducible inventory used by the migration audit.
manifest={'version':VERSION,'reviewed_on':edition.INFO['reviewed_on'],'release_target':edition.INFO['release_target'],'design_updated_on':DATE,'source_sha256':hashlib.sha256(SOURCE.read_bytes()).hexdigest(),'source_sections':len(sections),'editorial_articles':sum('[CONCEPT:' in a['raw'] for a in articles),'article_pages':len(articles),'concept_panels':raw.count('[CONCEPT:'),'statistic_panels':raw.count('[STATS:'),'source_count':len(refs),'source_sections_count':len(source_sections),'plate_placements':raw.count('[PLATE:'),'figure_placements':raw.count('[FIGURE:'),'pages':[{'source_index':a['index'],'title':a['title'],'path':BASE+a['slug']+'/','category':a['category']} for a in reading]}
(ROOT/'content/migration-manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n')
urls=['/','/statistics/','/forecasts/',BASE,BASE+'sources/']+[a['path'] for a in manifest['pages']]
(ROOT/'sitemap.xml').write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'+''.join(f'<url><loc>{ORIGIN+url}</loc><lastmod>{DATE}</lastmod></url>\n' for url in urls)+'</urlset>\n')
edition.update_landing(articles,statistics,render_chart,panels,ARTICLE_COUNT,SOURCE_COUNT)
print(f'Built {len(articles)} reading pages, contents and source ledger. {manifest["concept_panels"]} concept panels; {manifest["statistic_panels"]} statistic panels; {len(refs)} sources.')
