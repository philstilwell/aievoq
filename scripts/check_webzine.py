"""Audit the migration for lost manuscript text, missing assets and broken links."""
from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import urljoin, urlsplit, unquote
import collections
import hashlib
import json
import re

ROOT=Path(__file__).resolve().parents[1]
BASE='/issues/2026-q4/'
class Document(HTMLParser):
    def __init__(self,text):
        super().__init__(convert_charrefs=True)
        self.ids=[];self.links=[];self.text=[];self.tags=[];self.images=[]
        self.feed(text)
    def handle_starttag(self,tag,attrs):
        attrs=dict(attrs);self.tags.append((tag,attrs))
        if 'id' in attrs:self.ids.append(attrs['id'])
        for key in ['href','src']:
            if key in attrs:self.links.append(attrs[key])
        if tag=='img':self.images.append(attrs)
    def handle_data(self,text):self.text.append(text)

def compact(text):return re.sub(r'[^\w]','',text).lower()

manifest=json.loads((ROOT/'content/migration-manifest.json').read_text())
source=ROOT/'content'/f"q4-2026-v{manifest['version']}.md"
assert hashlib.sha256(source.read_bytes()).hexdigest()==manifest['source_sha256']
sections=source.read_text().split('---PAGE---')
docs={p:Document(p.read_text()) for p in ROOT.rglob('*.html')
      if p.relative_to(ROOT).parts[0] not in {'.git', 'tmp'}}
failures=[];local_links=0
for path,doc in docs.items():
    if len(doc.ids)!=len(set(doc.ids)):failures.append(f'Duplicate IDs: {path.relative_to(ROOT)}')
    for image in doc.images:
        if not image.get('alt'):failures.append(f'Missing image description: {path}')
    for link in doc.links:
        url=urlsplit(urljoin('https://aievoq.com/'+str(path.relative_to(ROOT)),link))
        if url.netloc!='aievoq.com' or url.scheme not in ['https','http']:continue
        target=ROOT/unquote(url.path).lstrip('/')
        if target.is_dir():target=target/'index.html'
        local_links+=1
        if not target.is_file():failures.append(f'Missing {link} in {path.relative_to(ROOT)}')
        elif url.fragment and target.suffix=='.html' and unquote(url.fragment) not in docs[target].ids:
            failures.append(f'Missing anchor {link} in {path.relative_to(ROOT)}')

sources=docs[ROOT/(BASE.strip('/'))/'sources/index.html']
source_text=compact(' '.join(sources.text))
panels=json.loads((ROOT/'content'/f"key-statistics-v{manifest['version']}.json").read_text())['panels']
checked_lines=0
for i,section in enumerate(sections):
    if i==0:continue
    if re.search(r'^# Sources',section,re.M):rendered=source_text
    else:
        entry=next(x for x in manifest['pages'] if x['source_index']==i)
        rendered=compact(' '.join(docs[ROOT/entry['path'].strip('/')/'index.html'].text))
    for line in section.splitlines():
        line=line.strip()
        if not line:continue
        if re.match(r'\[(FIGURE|PLATE):',line):continue
        if re.match(r'^\|[\s:|\-]+\|$',line):continue
        stat=re.fullmatch(r'\[STATS:([^\]]+)\]',line)
        if stat:
            d=panels[stat[1]]
            texts=[d[k] for k in ['scope','comparison','limits','source']]+[v for m in d['metrics'] for v in m.values()]
        elif line.startswith('[CONCEPT:'):texts=[line[len('[CONCEPT:'):-1]]
        elif line.startswith('[NOTE:'):texts=line[len('[NOTE:'):-1].split('|',1)
        elif line.startswith('[WATCH:'):texts=line[len('[WATCH:'):-1].split('|',1)
        elif line.startswith('|'):texts=line.strip('|').split('|')
        else:texts=[re.sub(r'^#+ ','',line)]
        for text in texts:
            checked_lines+=1
            if compact(text) not in rendered:failures.append(f'Lost text in section {i}: {text[:100]}')

article_docs=[docs[ROOT/p['path'].strip('/')/'index.html'] for p in manifest['pages']]
tags=[t for d in article_docs for t in d.tags]
concepts=sum('concept-intro' in a.get('class','').split() for t,a in tags)
stats=sum('key-statistics' in a.get('class','').split() for t,a in tags)
plates=sum('editorial-plate' in a.get('class','').split() for t,a in tags)
field_notes=sum('field-watch' in a.get('class','').split() for t,a in tags)
notes=sum('quarter-note' in a.get('class','').split() for t,a in tags)
assert notes==source.read_text().count('[NOTE:')
assert field_notes==source.read_text().count('[WATCH:')
assert (concepts,stats,plates)==(manifest['concept_panels'],manifest['statistic_panels'],manifest['plate_placements']),(concepts,stats,plates)
assert {f'source-{i}' for i in range(1,manifest['source_count']+1)} <= set(sources.ids)
if '[FIGURE:refusal_cost]' in source.read_text():
    from edition import evidence_chart
    article=(ROOT/'issues/2026-q4/when-guards-chase-off-the-bees/index.html').read_text()
    assert article.count(evidence_chart('refusal_cost'))==1
    assert article.count('data-panel="public-control"')==1
if '[FIGURE:integrity_replay]' in source.read_text():
    # Prevent stale copies on either the article or permanent statistics page.
    from edition import evidence_chart
    article=(ROOT/'issues/2026-q4/the-immune-system-of-science/index.html').read_text()
    stats_page=(ROOT/'statistics/index.html').read_text()
    assert article.count(evidence_chart('integrity_replay'))==1
    assert article.count(evidence_chart('integrity_replies'))==1
    assert stats_page.count(evidence_chart('integrity_replies'))==1
    assert stats_page.count('id="research-integrity"')==1
    if 'id="issue-readings"' in stats_page:
        from issue_baselines import render_baselines
        assert stats_page.count(render_baselines())==1
        assert stats_page.count('href="#research-integrity"')==2
        assert re.search('<nav class="measure-nav".*?</nav>',stats_page,re.S)[0].count('href="#research-integrity"')==1
    else:
        assert stats_page.count('href="#research-integrity"')==1
if '[FIGURE:storm_ranges]' in source.read_text():
    from check_comparisons import check
    check()
# Shared entry points must survive the closing rebuild and later data updates.
issue_root=ROOT/BASE.strip('/')
home=docs[ROOT/'index.html']
issue=docs[issue_root/'index.html']
records=json.loads((issue_root/'search-index.json').read_text())
assert len(records)==len(article_docs)==len({r['slug'] for r in records})
assert {r['slug'] for r in records}=={p['path'].strip('/').split('/')[-1] for p in manifest['pages']}
assert any('Robotaxis in Guangzhou' in r['terms'] and r['slug']=='chinas-taxis-take-root' for r in records)
assert issue.ids.index('article-search') < issue.ids.index('group-quarter-in-brief')
assert BASE+'welcome-to-the-ai-jungle/' in issue.links
assert '/forecasts/#reader-ballot' in home.links
for story,key in [('the-december-readings','winter-use'),('work-under-pressure','employment'),('a-demanding-proving-ground','capability')]:
    assert BASE+story+'/#key-'+key in home.links
for doc in [home,issue,sources,docs[ROOT/'statistics/index.html'],docs[ROOT/'forecasts/index.html'],*article_docs]:
    assert len([a for tag,a in doc.tags if tag=='a' and a.get('class')=='lookup'])==1
    assert sum(link.startswith('/webzine.js?') for link in doc.links)==1
    assert sum(link.startswith('/reader.css?') for link in doc.links)==1
summary={'quarter_notes':notes,'passed':not failures,'html_pages':len(docs),'checked_manuscript_lines_and_cells':checked_lines,'local_links_and_assets_checked':local_links,'concept_panels':concepts,'key_statistics_panels':stats,'developing_field_notes':field_notes,'illustration_placements':plates,'numbered_sources':manifest['source_count'],'failures':failures}
print(json.dumps(summary,indent=2))
if failures:raise SystemExit(1)
