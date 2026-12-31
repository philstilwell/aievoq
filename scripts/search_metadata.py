"""Add search and sharing metadata to the staged public edition only."""
from html import escape, unescape
from html.parser import HTMLParser
import json
import re
from urllib.parse import urljoin
from xml.etree import ElementTree

HOME = 'https://aievoq.com/'
NAME = 'AI Evolution Quarterly'
ISSUE = 'issues/2026-q4/'
COVER = 'assets/issue-01/cover.webp'
TITLES = {
    '': 'AI Evolution Quarterly | AI Research, Statistics & Forecasts',
    'statistics': 'AI Statistics | Adoption, Jobs, Costs & Energy Use',
    'forecasts': 'AI Forecasts & Accuracy Scorecard',
    '2026-q4': 'AI Evolution Quarterly Q4 2026 | The Struggle for a Niche',
    'sources': 'AI Research Sources & Figure Notes | Q4 2026',
    'ai-evolution-quarterly': 'Issue 01 Title Page | AI Evolution Quarterly, Q4 2026',
    'our-continuing-workshop': 'How to Read the Evidence | AI Research Methods',
}
DESCRIPTIONS = {
    '': 'Explore how artificial intelligence evolves through illustrated field notes, quarterly AI adoption data, research on jobs and energy use, and testable forecasts.',
    '2026-q4': 'Read the Q4 2026 issue of AI Evolution Quarterly. Explore AI in mathematics, work and science, search the contents or download the illustrated PDF.',
    'ai-evolution-quarterly': 'Open the first issue of AI Evolution Quarterly by Phil Stilwell, The Struggle for a Niche, covering October through December 2026.',
    'our-continuing-workshop': 'Follow a statistic back to its source and see how AI Evolution Quarterly checks evidence, compares results and tracks changes across issues.',
    'forecasts': 'Compare AI forecasts for the next quarter and year. See the probability, evidence and test for each prediction, then follow the results on the scorecard.',
}
# Keep the magazine headline visible in the article. Clarify its topic in search.
TOPICS = {
    'october-6': 'AI and mathematical proofs',
    'october-14-16': 'AI proof verification',
    'october-25-26': 'AI research access',
    'october-7': 'AI computer use',
    'october-8-13': 'AI agent permissions',
    'october-21': 'AI and learning',
    'october-21-employment': 'Entry-level jobs and AI',
    'october-22-design': 'AI memory',
    'october-26-research': 'AI in consulting',
    'the-ledgerfinch': 'Routine AI tasks',
    'the-proofweaver': 'AI reasoning',
    'the-relay-octopus': 'AI agents and tools',
    'the-feeding-bill': 'AI token prices',
    'the-metabolic-bill': 'Data center electricity use',
    'the-second-water-bill': 'Data center water use',
    'who-gets-the-current': 'AI and the power grid',
    'the-borrowed-metabolism': 'Dependence on AI',
    'the-price-of-feathers': 'The cost of checking AI work',
    'the-immune-system-of-science': 'Research integrity',
    'a-local-ear': 'Speech recognition',
    'a-reader-without-a-click': 'AI and news traffic',
    'neighboring-habitats': 'AI referral traffic',
    'a-partnership-worth-keeping': 'AI in customer service',
    'what-did-the-pupil-keep': 'AI in education',
    'the-errand-that-grew-a-detour': 'AI agent oversight',
    'the-shrinking-habitat': 'AI and employment',
    'work-under-pressure': 'Job exposure to AI',
    'who-saw-the-storm-coming': 'AI vs. human forecasters',
    'when-guards-chase-off-the-bees': 'Chatbot refusals',
    'the-next-season': 'AI forecasts',
    'the-speciation-hearing': 'AI specialization',
    'the-quarterly-census': 'AI adoption and use',
    'the-adoption-gradient': 'AI use at work and home',
    'the-human-cast': 'AI model access',
    'who-holds-the-key': 'AI agent authorization',
    'adoption-spreads': 'AI adoption trends',
    'the-employment-field-notebook': 'AI and job tasks',
    'the-december-readings': 'AI traffic and revenue',
}


class Images(HTMLParser):
    def __init__(self, body):
        super().__init__()
        self.images = []
        self.feed(body)

    def handle_starttag(self, tag, attrs):
        if tag == 'img':
            a = dict(attrs)
            if a.get('src', '').endswith(('.webp', '.jpg', '.png')) and a.get('alt'):
                self.images.append(a)


def polish(root):
    urls = [e.text for e in ElementTree.parse(root/'sitemap.xml').iterfind('.//{*}loc')]
    seen = set()
    descriptions = set()
    for url in urls:
        path = url.removeprefix(HOME)
        if not url.startswith(HOME) or not url.endswith('/') or '..' in path or path.startswith('/'):
            raise ValueError(url)
        page = root/path/'index.html'
        head, body = page.read_text().split('</head>', 1)
        if head.count(f'rel="canonical" href="{url}"') != 1 or 'noindex' in head:
            raise ValueError(f'Check indexing directives for {url}')
        key = path.rstrip('/').split('/')[-1]
        original = unescape(re.search(r'<title>(.*?)</title>', head)[1]).removesuffix(' — AIEVOQ')
        title = TITLES.get(key, original)
        if key in ('october-in-brief','november-in-brief','december-in-brief'):
            title = original.split()[0] + ' 2026 AI News in Brief'
        if key in TOPICS:
            title = f'{TOPICS[key]} | {original}'
        if NAME not in title and len(title) <= 54:
            title += ' — AIEVOQ'
        desc = DESCRIPTIONS.get(key, unescape(re.search(r'name="description" content="(.*?)"', head)[1]))
        if len(desc) > 165:
            sentences = re.split(r'(?<=[.!?]) (?=[A-Z“])', desc)
            while len(sentences) > 1 and len(' '.join(sentences)) > 165 and len(' '.join(sentences[:-1])) >= 85:
                sentences.pop()
            desc = ' '.join(sentences)
        if title in seen or desc in descriptions:
            raise ValueError(f'Duplicate search metadata for {url}')
        seen.add(title)
        descriptions.add(desc)

        images = Images(body).images
        image = next((a for a in images if '/issue-01/' in a['src']), None)
        if not image and images and path.startswith(ISSUE):
            image = images[0]
        if not image:
            image = dict(src='/'+COVER, alt='Illustrated cover of AI Evolution Quarterly, Issue 01', width='1100', height='1424')
        src = urljoin(url, image['src'])
        if not src.startswith(HOME) or not (root/src.removeprefix(HOME)).is_file():
            raise ValueError(src)

        article = re.search(r'<script type="application/ld\+json">(.*?)</script>', head)
        data = json.loads(article[1]) if article else {'@type': 'CollectionPage'}
        data.update({'@context':'https://schema.org', 'url':url, 'description':desc,
                     'image':src, 'inLanguage':'en', 'name':original if article else title})
        if article and path.startswith(ISSUE):
            data.update(datePublished='2026-12-31', isAccessibleForFree=True)
            data['isPartOf'].update(url=HOME+ISSUE, isPartOf={'@type':'Periodical','name':NAME,'url':HOME})
        graph = [data]
        if not path:
            graph.append({'@context':'https://schema.org','@type':'WebSite','name':NAME,'alternateName':'AIEVOQ','url':HOME})
        else:
            trail = [(NAME, HOME)]
            if path.startswith(ISSUE) and path != ISSUE:
                trail.append(('Q4 2026', HOME+ISSUE))
            trail.append((original,url))
            graph.append({'@context':'https://schema.org','@type':'BreadcrumbList','itemListElement':[
                {'@type':'ListItem','position':i,'name':name,'item':link}
                for i,(name,link) in enumerate(trail,1)]})

        tags = {'description':desc, 'robots':'max-image-preview:large', 'author':'Phil Stilwell',
                'og:site_name':NAME, 'og:type':'article' if article else 'website',
                'og:title':title, 'og:url':url, 'og:description':desc, 'og:image':src,
                'og:image:alt':image['alt'], 'twitter:card':'summary_large_image',
                'twitter:title':title,'twitter:description':desc,'twitter:image':src,'twitter:image:alt':image['alt']}
        for dim in ('width','height'):
            if image.get(dim):
                tags['og:image:'+dim] = image[dim]
        if 'datePublished' in data:
            tags['article:published_time'] = data['datePublished']
        head = re.sub(r'<title>.*?</title>|<meta (?:name|property)="(?:description|robots|author|og:[^"]+|twitter:[^"]+)"[^>]*>', '', head)
        if article:
            head = head.replace(article[0], '')
        lines = [f'<title>{escape(title)}</title>']
        for name, value in tags.items():
            attr = 'property' if name.startswith(('og:', 'article:')) else 'name'
            lines.append(f'<meta {attr}="{name}" content="{escape(value)}">')
        schema = json.dumps(graph, ensure_ascii=False).replace('<', r'\u003c')
        lines.append(f'<script type="application/ld+json">{schema}</script>')
        head = re.sub(r'\n{2,}', '\n', head)
        page.write_text(head+'\n'+'\n'.join(lines)+'\n</head>'+body)
    print(f'Checked and enriched {len(seen)} sitemap pages.')
