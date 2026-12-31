"""A dated public forecast register; no outcome is inferred from missing evidence."""
from pathlib import Path
from html import escape
import json, re

ROOT = Path(__file__).resolve().parents[1]
CONTEXT = json.loads((ROOT/'content/edition-v0.72.json').read_text())['forecast_context']
BASE = '/issues/2026-q4/'

def render_forecasts(register):
    record = json.loads((ROOT/'forecasts/data'/register).read_text())
    forecasts = record['forecasts']
    locked=record['status']=='locked'
    assert len(forecasts)==8 and record['scorecard']['locked']==(len(forecasts) if locked else 0)
    from datetime import date
    label=date.fromisoformat(record['as_of']).strftime('%B %d')
    state='On record' if locked else 'Provisional'
    comment='The original questions, odds and tests are fixed for review. Earlier versions remain available.' if locked else 'The forecasts remain provisional until publication. Earlier versions remain available.'
    assert all(f['status'] == ('locked' if locked else 'draft') and f['outcome'] is None and bool(f['locked_at'])==locked for f in forecasts), 'Update the renderer for a new forecast cohort before publishing outcomes.'
    cards = []
    changes=[]
    for f in sorted(forecasts,key=lambda q:0 if q['id'].endswith('Q04') else 1):
        status_line=('On record since '+f['locked_at'][:10]) if locked else 'Provisional'
        short = f['id'].split('-')[-1]
        probability = round(100*f['probability'])
        previous=round(100*f['previous_probability'])
        direction='Yes' if probability>50 else 'No' if probability<50 else 'Even'
        changes.append(f'<li><a href="#{short.lower()}">{short}</a><b>{previous}% → {probability}%</b><span>{escape(f["revision_reason"])}</span></li>')
        refs = ', '.join(f'<a href="{BASE}sources/#source-{n}">[{n}]</a>' for n in f['refs'])
        update=escape(f.get('closing_context',CONTEXT.get(short,'')))
        update=re.sub(r'\[(\d+)\]',lambda m:f'<a href="{BASE}sources/#source-{m[1]}">{m[0]}</a>',update)
        context='<p><strong>December update</strong> · '+update+'</p>' if update else ''
        more=''
        if short=='Y01':
            more='<p><a href="/statistics/#referral-swing">What happened to the fish tags? See the daily figures →</a></p>'
        if short in ('Q01','Y02'):
            more='<p><a download href="/statistics/data/2026-12-30/business-use.csv">Survey readings and dates (CSV) ↓</a></p>'
        if short=='Q04':
            more='<p><a href="/statistics/#workplace-dip">Compare the missing minutes across 22 occupations →</a></p>'
        if short=='Y04':
            more=f'<p><a href="{BASE}who-gets-through-the-gate/">Who gets through the gate? →</a> &nbsp; <a href="/forecasts/data/{record["methodology"]}">How to count the 30 days →</a></p>'
        cards.append(f'''<article class="forecast-card" data-horizon="{escape(f['horizon'])}" id="{short.lower()}">
<div class="forecast-meta"><span>{short} / {escape(f['horizon'])}</span><span class="forecast-status">{state}</span></div>
<h3>{escape(f['title'])}</h3><p class="forecast-claim">{escape(f['claim'])}</p>
<div class="forecast-probability"><span><strong>{probability}%</strong> chance of Yes</span><span>Our call · {direction}</span></div>
<div class="forecast-bar" data-call="{direction}" aria-hidden="true"><span style="width:{probability}%"></span></div>
<dl class="forecast-dates"><div><dt>Outcome window</dt><dd>{f['start']} to {f['end']}</dd></div><div><dt>Evidence cutoff</dt><dd>{f['evidence_cutoff']}</dd></div></dl>
<p><strong>Why we lean this way</strong> · {escape(f['rationale'])}</p><p><strong>What could change it</strong> · {escape(f['risk'])}</p>
{context}<details><summary>Baseline, sources &amp; exact test</summary><p><strong>Starting point</strong> · {escape(f['baseline'])} {refs}</p><p><strong>The test</strong> · {escape(f['rule'])}</p><p class="forecast-record-id">{f['id']} · Version {f['version']} · Created {f['created_on']} · {status_line}</p></details>{more}</article>''')
    earlier='<li><a href="/forecasts/data/forecast-register-2026-12-22.json">December 22 proposals · JSON</a></li>'
    earlier+='<li><a href="/forecasts/data/forecast-register-2026-12-30.json">December 30 proposals · JSON</a></li>'
    if locked:
        earlier+='<li><a href="/forecasts/data/forecast-register-2026-12-31-proposed.json">December 31 revision before the final check · JSON</a></li>'
    pilots = ''.join(f'<tr><th scope="row">{escape(f["label"])}</th><td>{escape(f["claim"])}<br><strong>Against:</strong> {escape(f["against"])}</td><td><span class="pilot-status" aria-hidden="true">Status</span>Open<br><span class="pilot-note">No probability recorded</span></td></tr>' for f in record['pilots'])
    return f'''<div class="reading-toolbar"><a href="{BASE}#contents">← Contents</a><span>Register dated {label}, 2026</span></div>
<section class="forecast-hero"><div><p class="eyebrow">The next season</p><h1>Expectations.<br><em>Open to evidence.</em></h1><p class="forecast-deck">Dated predictions about AI’s next quarter and next year. A public record of what we expect, what happens, and what changes our minds.</p><p class="forecast-draft-note"><strong>2027 outlook.</strong> Eight forecasts. The probabilities are editorial judgments. {comment}</p><div class="issue-actions"><a class="button" href="#outlook">Explore the forecasts ↓</a><a href="#scorecard">View the scorecard</a></div></div><figure><img src="/assets/issue-01/next-season.webp" width="1500" height="500" alt="The Ledgerfinch gathers reserves, the Relay Octopus secures shelter and tools, and the Proofweaver strengthens a web as colder weather approaches."><figcaption>The first frost is coming. What would you put aside today?</figcaption></figure></section>
<aside class="concept-intro"><p class="concept-label">AI concept</p><p>A forecast says what outcome is expected and when. Its probability expresses uncertainty. Its test states what evidence will decide it. Keeping these together allows a later result to challenge the original prediction fairly.</p></aside>
<section id="outlook" class="forecast-outlook"><div class="contents-heading"><div><p class="eyebrow">Eight forecasts / two horizons</p><h2>Where might the habitat change?</h2></div><a href="{BASE}the-next-season/">Read the full outlook →</a></div><p>Q1 2027 means January–March. The annual horizon covers January–December 2027. Evidence can arrive later. The original six forecasts date from October 30, 2026. The December 22 addition covers access to models. On December 30 we added the workplace rebound. Six calls lean Yes and two lean No. All percentages give the chance of Yes.</p>
<details class="forecast-decisions" id="decisions"><summary>Why the odds changed · December 30 to 31</summary><p>Every percentage is a chance of Yes. Two calls shifted to No. The October trials remain separate.</p><ul>{''.join(sorted(changes))}</ul><p><a href="/forecasts/data/forecast-register-2026-12-30.json">Earlier questions and odds</a> · <a href="/forecasts/data/{record['methodology']}">Evidence and scoring rules</a></p></details>
<div class="forecast-filter" hidden><label for="forecast-horizon">Show forecasts for</label><select id="forecast-horizon"><option value="">Both horizons</option><option>Next quarter</option><option>Next year</option></select><span id="forecast-filter-status" role="status">{len(forecasts)} forecasts</span></div>
<div class="forecast-grid">{''.join(cards)}</div><p class="forecast-note">The two business-adoption forecasts share a topic and may move together. A company’s growth can have many causes. A supplier’s report still needs independent testing.</p></section>
<section id="scorecard" class="forecast-scorecard"><p class="eyebrow">The naturalist’s scorecard</p><h2>How to grade a forecast once the results are in</h2><p>When outcomes are due, every original prediction will sit beside the evidence and the verdict. Misses remain part of the record.</p><div class="forecast-metrics"><div><strong>{record['scorecard']['locked']}</strong><span>Locked issue forecasts</span></div><div><strong>0</strong><span>Resolved locked forecasts</span></div><div><strong>Not yet available</strong><span>Hit rate &amp; probability error</span></div></div>
<div class="forecast-empty"><p><strong>No completed track record yet.</strong> Eight forecasts look ahead to 2027. Three October pilots have a separate record. There is no prior resolved issue cohort for a quarter-to-quarter comparison.</p><p>Each result will include the original question and odds, the evidence, and what changed our minds. We’ll show hits out of the number scored, the average probability error, and which questions remain open or unscored. Quarterly and annual results will remain separate.</p></div>
<details><summary>How will accuracy be measured?</summary><p><strong>Hit rate</strong> is correct directional calls divided by resolved directional calls. A forecast above 50% favors yes; below 50% favors no. Exactly 50% has no directional call.</p><p><strong>Binary Brier error</strong> measures the gap between a probability and an outcome: (probability − outcome)², with outcome 1 for yes and 0 for no. Average it across resolved eligible forecasts. It ranges from 0 (best) to 1 (worst). A 70% forecast scores 0.09 if the event happens and 0.49 if it does not. This is an illustration, not an AIEVOQ result.</p><p>Missing evidence is not a miss. Pending and unresolvable records remain visible but unscored. The original locked probability is retained, and each forecast counts once. A confidence chart will wait until enough outcomes accumulate; a few hits cannot establish well-judged confidence.</p><p><a href="{BASE}the-naturalist-s-scorecard/">Read the scoring rules and academic sources →</a></p></details>
<h3>The October pilot envelopes</h3><p>Recorded October 27, 2026. Public evidence cutoff: December 31, 2026. These earlier editorial forecasts have no numerical probabilities and will be reviewed separately from the finalized issue cohort.</p><div class="forecast-table-scroll" role="region" aria-label="Original October pilot forecasts"><table><thead><tr><th>Envelope</th><th>Original wording and test</th><th>Status</th></tr></thead><tbody>{pilots}</tbody></table></div><p><a href="{BASE}the-three-sealed-envelopes/">Read their complete original context →</a></p></section>
<section class="forecast-archive"><p class="eyebrow">The inspectable record</p><h2>Dates stay attached.</h2><p>{comment}</p><ul><li><a href="/forecasts/data/{register}">{label} register · JSON</a></li><li><a href="/forecasts/data/{register[:-5]}.csv">Eight forecasts · CSV</a></li><li><a href="/forecasts/data/{record['methodology']}">{label} scoring rules and Q04 and Y04 examples · text</a></li>{earlier}<li><a href="/forecasts/data/forecast-register-2026-10-30.json">October 30 register · JSON</a></li><li><a href="/forecasts/data/forecast-register-2026-10-30.csv">October 30 · Six provisional forecasts · CSV</a></li><li><a href="/forecasts/data/methodology-2026-10-30.md">October 30 scoring rules · text</a></li></ul><p>Related reading: <a href="{BASE}the-next-season/">The next season</a> · <a href="{BASE}the-naturalist-s-scorecard/">The naturalist’s scorecard</a> · <a href="/statistics/">The statistical census</a></p></section>'''
