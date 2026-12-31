# AIEVOQ — AI Evolution Quarterly

The public website for **https://aievoq.com**: an illustrated quarterly exploring AI through an evolutionary-biology analogy, by Phil Stilwell.

## December 29 comparisons

The article pages and the PDF draw the adoption, payroll, mathematics and forecasting charts from the same records in `scripts/reading_charts.py`. The permanent statistics page includes the updated referral and revenue tables. The age selector switches between the two payroll series. In a new quarter, preserve each dated download, add the new observations and check for changes in the definitions before updating the series.

The issue check calls `scripts/check_comparisons.py` to compare the published values, counts, dates and access labels with the article tables and source files. If the forecasting leader or score range changes, review the chart labels and axis together with the text before closing the issue.

## Website

This is a static webzine with local artwork, full reading pages and a statistical census. Cloudflare Pages adds Web Analytics when serving the publication. The contents search runs in the browser. All articles and sources remain readable without JavaScript.

The first issue is at `/issues/2026-q4/`. The issue contains 79 articles and field notes, plus front matter and a guide to the evidence, 58 Key statistics panels, 332 numbered sources, all 46 illustrated scenes, the species and human casts, and 32 figure placements. The forecasting download includes September 30 and both December 26 and 28 standings. The contents page supports full manuscript search and department filtering. Each reading page has a permanent URL and previous/next links; citations open the matching source entry. The homepage links to the full articles.

Q4 has one December 31 release in two formats. The reading pages and PDF use the same manuscript. The home and contents buttons point to the R2 archive. The issue record stores the exact file size and SHA-256 checksum. Verify the public PDF before deploying those links.

The web edition reuses the three fictional species, all forty-six illustrated scenes, eight public-figure caricatures and the approved cover. The website uses lightweight WebP copies; charts retain their original vector shapes and labels. The original report and full-resolution artwork are maintained separately. No new images were generated for the migration.

The design echoes the report with charcoal, cobalt, ivory, copper and amber; small capsule illustrations with 3px borders; softly rounded information panels; subtle shadows; and large unframed artwork with fading edges. Native HTML disclosure controls provide optional extra detail without JavaScript. The statistics page progressively adds SVG charts and two display controls; its tables and downloads remain available without JavaScript. System fonts avoid external font requests.

The opening census has two routes. One leads to the mathematics story after the three portraits. The other leads to the detailed numbers. The department order in the edition file also controls the article navigation. Keep existing article addresses when changing the order.

The eight questions in the edition file appear before the forecasts, both in the issue and on the register page. The comparison uses the probabilities in the dated register. Reader picks stay in the page and clear on reset. Check the questions against the full tests before closing. Q04 gives 55% to both weekly use at work and estimated savings rising above November 2026. Keep one verdict for the pair and the unrounded thresholds in the [dated method](forecasts/data/methodology-2026-12-30.md). Keep the three October trials separate.

## Content and artwork

- `index.html`: webzine home, featured articles and publication status.
- `issues/2026-q4/`: complete contents, 81 reading sections and the combined source ledger.
- `field.css` and `field.js` add the amber and charcoal design, mobile navigation, table labels, source finder and return links.
- `content/edition-v0.61.json` holds the short repeat comparisons, source contexts, species codes and reading routes shared by the web and print editions. `scripts/edition.py` renders these for the web.
- Both editions use the 101 MLE-bench checkpoints and three Kepler-80 g papers in the December 28 files under `statistics/data/`. The shared reader in `scripts/field_evidence.py` checks the counts before drawing the charts. The web reader can move through the checkpoints by hour.
- `webzine.css`, `webzine.js`: reading layouts, print stylesheet and optional contents search.
- `content/`: exact versioned manuscript, statistics panels, figure captions and migration inventory.
- `scripts/build_webzine.py`: dependency-free generator for the reading pages, source ledger, search index and sitemap.
- `scripts/check_webzine.py`: content-preservation, citation, image and local-link audit.
- `assets/issue-01/`: optimized copies of approved artwork and vector figures exported from the print source; no new generated art.
- `styles.css`: responsive layouts, accessible focus states and reduced-motion support.
- `forecasts/`: permanent forecast register, next-quarter/year filters, exact tests and downloadable dated records. Draft probabilities are editorial judgments; no track record is implied.
- `statistics/`: permanent census with five charts, source notes, static data tables, CSV downloads and a dated JSON archive. See `statistics/README.md` for the update rules.
- `assets/ledgerfinch.webp`, `relay-octopus.webp`, `proofweaver.webp`: the recurring species.
- `assets/mathematical-rain.webp`, `learning-nursery.webp`, `naturalist-surprised.webp`: capsule illustrations from the existing report.
- `assets/watering-hole.webp`: the established demand scene, also used for social sharing metadata.

The site introduces questions and features without assigning unsupported survival scores, confirming a speciation event, or presenting unfinished quarter-end reporting as final. Keep the imagined cast and conceptual comparisons distinct from documented claims.

The immune system of science links the December field notes to the research integrity section of Statistics. Figure 41 pairs a repaired butterfly with a disguised specimen. It links to the selected full-size second version. Both charts use the December 29 tables in `statistics/data/`. The reply chart counts distinct papers. Its denominator switch selects either all contacted papers or only papers with replies. The separate file sample is independent of these figures.

When guards chase off the bees follows the model access story. The ant and bee illustration opens the full-size original. Its chart compares willingness to return and frustration after four kinds of replies. The signed estimates in `statistics/data/chatbot-limits-2026-12-29.csv` use a full answer as the reference. The accompanying Pew survey measures attitudes toward regulation and personal control.

## Hosting

Namecheap handles registration and renewal. Cloudflare manages DNS and serves [aievoq.com](https://aievoq.com/) through the Pages project [aievoq.pages.dev](https://aievoq.pages.dev/). Pages automatically builds the `main` branch of this repository. Both the main domain and `www` point to `aievoq.pages.dev` through Cloudflare. A permanent redirect sends www readers to the same path and query on the main HTTPS site. It leaves `/.well-known/` available for certificate checks.

The Pages build runs `python3 scripts/pages_build.py` and serves `tmp/pages`. It checks the committed reading pages and publishes the website, illustrations, data downloads, verification file and sitemap. Rebuild the web edition before committing editorial changes. Use an empty output directory for local staging.

Cloudflare Web Analytics is enabled under Pages → Metrics. The dashboard groups the public hostnames under `aievoq.pages.dev`. Cloudflare inserts the analytics script automatically. Keep the site templates free of duplicate tracking scripts.

### Publishing a quarterly PDF

Files in the R2 bucket `aievoq-archive` are publicly readable by their exact names at `archive.aievoq.com`. The archive has no public file listing. Keep workshop drafts in the editorial workspace.

1. After the December 31 evidence review, upload the final issue to `aievoq-archive`. For the December 31 release, use `2026-Q4.pdf` with `Content-Type: application/pdf` and `Content-Disposition: attachment; filename="AI-Evolution-Quarterly-2026-Q4.pdf"`. Check for an existing file first and preserve the original when issuing corrections.
2. Download `https://archive.aievoq.com/2026-Q4.pdf` without signing in. Match its SHA-256 checksum to the approved PDF and open the last page.
3. Link directly to the verified file with a prominent **Download the issue (PDF)** button and the final size in MB. Place it beside **Read the issue** on the homepage (`index.html`) and **Start reading** on the issue contents page (`issue-actions` in `scripts/build_webzine.py`). Keep the PDF outside the Pages build.
4. Regenerate the issue and check the web edition before pushing to `main`. After Cloudflare Pages deploys, test both downloads and both reading links on desktop and mobile.
5. For every quarter, distribute the identical verified PDF to Academia.edu and PhilArchive using the academic PDF upload workflow. Check for existing records first. Verify **Periodicals** on Academia.edu and in Insights, choose PhilPapers subjects for the issue and verify the PhilPeople listing. Include both academic links and any pending checks in the release report.

### Previous hosting configuration

The original GitHub Pages site serves the root of `main` using the repository's `CNAME` file. These are the fallback records for that host.

| Type | Host | Value |
| --- | --- | --- |
| A | @ | 185.199.108.153 |
| A | @ | 185.199.109.153 |
| A | @ | 185.199.110.153 |
| A | @ | 185.199.111.153 |
| CNAME | www | philstilwell.github.io |

Keep existing mail and verification records when updating web routing. Verify HTTPS on the active host for both the main domain and www.

## Local review

Rebuild with `python3 scripts/build_webzine.py`, then run `python3 scripts/check_webzine.py`. Serve this directory with any static web server, for example `python3 -m http.server 4173`, then open `http://localhost:4173`.

The generator reads the saved draft in `content/`; never edit generated article HTML by hand. Preserve numbered source versions when revising. The original editorial workspace also contains `production/export_webzine_assets.py`, which reuses the approved print figure definitions, verifies embedded fonts in temporary PDF intermediates, and exports browser-ready SVG figures and WebP artwork. Temporary PDFs are removed automatically. Rebuilding the website from the checked-in source requires only Python's standard library and the retained assets.

© 2026 Phil Stilwell. No additional license is granted for the text or artwork.

## Article openings

Every article and substantive feature begins with an **AI concept** panel that defines the real AI subject before the biological comparison. Use ordinary language and explain why the distinction matters. Keep the label and styling consistent with the magazine. The issue page has ten panels, and the statistical census has six. Article length remains flexible during development; do not compress copy merely to match a prior layout.

## Key statistics panels

Evidence-bearing features have a warm ivory **Key statistics** panel after the concept opening. Six appear on the homepage and six in the census. Each shows named sources and dates, comparisons where supported, and the limits that change interpretation. Definitions come from the magazine’s reviewed article-panel record. The downloadable companion is `statistics/data/article-panels-2026-10-28.json`; the original census data remain unchanged.

Keep observed rates, experimental effects, company evaluations, plans and projections distinct. Never label an experiment, model-version comparison or annual forecast as a quarter-to-quarter trend. If a section has no suitable measured result, omit the panel.

## October 30 editorial update

Draft 0.19 adds one dated Elephant-Goldfish field note and a background-research panel. Four new sources distinguish the launch/documentation from two earlier academic studies. The existing census remains frozen at October 28; none of its readings have been refreshed. The new workflow is not classified as a confirmed species or a measured productivity gain. Existing article URLs are preserved.

Draft 0.20 adds the dedicated elephant-and-goldfish ImageGen plate to the October 22 design article, replacing its temporary office-reef illustration. It illustrates complementary roles without changing the article's evidence or statistical claims.

Draft 0.21 adds The adoption gradient: nine editorial patterns, three side branches, an audit for extraordinary productivity claims and a historically qualified quantum analogy. Its two-study statistics panel distinguishes output per hour from time per task and labels earlier research separately from Q4 evidence. A user-supplied nine-part natural-history overview opens at full size; the existing working-human illustration remains alongside the text. All prior evidence remains preserved.

Draft 0.22 integrates the human-adoption statistics into the feature and the census page. Four responsive charts share one frozen October 30 data record with the print edition: workplace frequency, two-year general-use comparison, non-user barriers and perceived benefits. Three recurring panels retain separate populations, dates and refresh rules. Quarterly workplace comparisons are Q1-to-Q2; other comparisons are explicitly unavailable or two-year changes. JavaScript only switches paired-chart views; all values, tables and downloads remain available without it.

Draft 0.23 added the Linux companion feature, with Q3 statement dating, Q4 policy developments, a disclosed-assistance count, and two academic studies of software forks. The October 14 label-rule change is a measurement break; no new anti-AI lineage or measured productivity gain is asserted. Earlier statistical snapshots are unchanged.

Draft 0.24 retitles that feature "Fork it: the right for purists to branch", adds conditional outlooks for AI-free practices and communities, and introduces the penguin-colony ImageGen plate. It preserves the published article URL. The February 2026 METR update qualifies use of the early-2025 slowdown result; no numerical survival probabilities or lifespans are claimed.

Draft 0.25 shortens the Linux feature and centers suspicion, dissent and accountability for AI-assisted work. It adds two earlier academic studies of algorithmic trust; forking becomes a brief closing point. Existing statistics and the illustration remain.


Draft 0.26 adds **Neighboring habitats**: separate September search/AI referral shares, Google Search & other revenue and a fixed Salesforce/ServiceNow/Adobe watchlist. Three charts, two Key statistics panels, four CSVs and a frozen JSON record are shared with the print edition. Periods, publication dates, source definitions and missing comparisons stay visible. The growth chart can compare both reports or show the latest report.

To rebuild these census panels, run `python3 scripts/build_adjacent_panels.py`; the article is generated by `scripts/build_webzine.py`. Both use `scripts/adjacent_components.py` and the explicitly dated data snapshot. Future observations must be saved as new dated records, not overwritten. See `statistics/README.md`.


Draft 0.27 adds the river illustration and plain-language definitions to Neighboring habitats. Charts explain what a referral counts and which pool of visits supplies each percentage. The recurring census includes a framed explanation; the article definition table fits narrow screens. Data revision r2 changes explanatory wording only, retaining every observation and original archive file.

Draft 0.29 adds a dedicated seasonal-preparation plate to The next season and the permanent forecast register. The species preserve their original identities; weather is a metaphor for changing conditions. The October 30 forecast register and all statistical records remain unchanged.

Draft 0.30 adds two short developing field notes within existing articles: publisher training preferences and flexible electricity demand. A third panel holds the October referral update pending source reconciliation. These 232 words add no new articles or statistical observations. Six new source entries preserve announcement dates and distinguish peer-reviewed background from preprints and prospective commitments. Earlier numerical records and forecasts remain unchanged.


Draft 0.31 simplifies illustration captions, removes repeated reminders that the artwork is metaphorical, and replaces prompt-like alternative text with concise visual descriptions. Figure numbers and useful explanations remain. Statistical definitions, qualifications, frozen records, source entries and forecasts are unchanged.


## December 19 design revision

Draft 0.32 keeps the November 2 evidence cutoff and the October 30 draft forecasts. The mobile menu opens with the keyboard and closes with Escape. Following a citation saves its return address for the current tab only. Each source also links to a related article without scripting. Old article addresses stay in place when titles change.

Run `python3 scripts/build_webzine.py` and `python3 scripts/check_webzine.py` after an editorial update. The generator refreshes both reading pages and shared design links on the home and statistics pages. The three quarter comparison uses the final survey window contained within each quarter. Keep the crossing September–October window separate.

## Draft 0.33 / December 19, 2026

The print directory, online contents, search filters and previous and next article links follow the eight departments in `content/edition-v0.33.json`. The source numbers are permanent identifiers. The order in that file controls the reading sequence. The October and November summaries keep their existing addresses. The online edition now opens with three consecutive monthly summaries after the front matter and welcome.

Use `python3 scripts/build_webzine.py` and `python3 scripts/check_webzine.py` from the repository root. The December update preserves earlier snapshots and adds five downloads in `statistics/data/2026-12-19/`. Visit shares use Statcounter Global Stats data under [CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/). Keep the limitations with any chart. The draft forecasts have their original dates and thresholds.

## Draft 0.34 / December 19, 2026

Five additional reading sections cover Chinese models, the Shanghai proof collaboration, the scientific outlook, regional languages and robotaxis. The existing mathematics feature retains the address /issues/2026-q4/what-did-the-spider-catch/. The expectations feature now pairs an April publication with a December announcement. The original dated predictions remain intact.

The OpenRouter comparison appears in the China article and on /statistics/#open-weights. The print and web charts use the open_shares rows in the edition record. The matching download is statistics/data/open-models-2026-12-19.csv. Preserve the distinction between the full year to November and its final eight weeks. The two periods overlap.

## Draft 0.35 / December 19, 2026

Figure 28 shows the Proofweaver extending its web to DNA, a cell and a galaxy. The [article](https://aievoq.com/issues/2026-q4/after-mathematics/) loads a 1500 × 500 WebP copy and links to the original 2172 × 724 PNG. Both images retain the full composition. The 28 scenes appear in 44 places. All evidence and forecast dates remain unchanged.

## Draft 0.36 / December 20, 2026

[China’s open models travel](issues/2026-q4/chinas-open-models-travel/) pairs the original seed dispersal panorama with the OpenRouter chart. The page loads a 1500 × 500 WebP and links to the full 2172 × 724 PNG.

[Who saw the storm coming?](issues/2026-q4/who-saw-the-storm-coming/) opens the forecasts department. Keep the [four comparison rows](statistics/data/forecastbench-2026-12-17.csv) fixed to September 30 and December 17. They are selected columns from the Forecasting Research Institute’s ForecastBench tournament files, shared under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). Each row links to its original. The human reference is a median forecast per question from the July 2024 panel. FutureEval uses its own points per question. The separate October forecast register remains unchanged.

## Draft 0.37 / December 20, 2026

The issue opens with [October](issues/2026-q4/october-in-brief/), [November](issues/2026-q4/november-in-brief/) and [December](issues/2026-q4/december-in-brief/). Each month has one featured article, a sourced statistic, a dated list of events and links to longer stories. The old October and combined November–December addresses forward to the current briefs. The older October timeline is now part of the dated text, with its source links.

The months section of the edition file supplies the navigation, coverage dates and featured statistics. The three new statistics panels reuse existing readings. At year end, update the December coverage dates only after reviewing the remaining days.

[Who saw the storm coming?](issues/2026-q4/who-saw-the-storm-coming/) carries the full storm panorama. The December page uses a small capsule linked to the article. The original PNG is available on the article page.

## Draft 0.38 / December 21, 2026

The December 31 release remains in preparation. Five new field notes cover AI teams, classrooms, conversations, water demand and news habits. The quarterly workplace and adult surveys now compare Q2 and Q3. Use the [dated downloads](statistics/data/2026-12-21/) for these charts. The October math chart retains the original budget and sample. The December experiment is a separate comparison.

Use the issue builder to refresh the web edition and both updated adoption charts. Keep older dated files unchanged. Check the broken attribution of some chatbot visits before resolving any forecast tied to that measure.

## Draft 0.39 / December 22, 2026

The [opening essay](https://aievoq.com/issues/2026-q4/welcome-to-the-ai-jungle/) links the cost of feeding to the cost of correctly sorting a message. [Who gets through the gate?](https://aievoq.com/issues/2026-q4/who-gets-through-the-gate/) joins Demand & power. The [access reading](https://aievoq.com/statistics/#model-access) uses [a dated US comparison](statistics/data/2026-12-22/model-access.csv) with five routes and a historical example. Measure elapsed calendar days from the public restricted announcement to the start of a wider standard offer. Keep unfinished waits separate. Recheck the exact version, country, product, permitted uses and conditions before recording a change. Preserve this file when collecting the next quarter.

## Draft 0.40 / December 22, 2026

[Who gets through the gate?](https://aievoq.com/issues/2026-q4/who-gets-through-the-gate/) opens with Figure 31, an orchard shared unequally. The [original illustration](assets/issue-01/garden-gate-original.png) opens from the picture or its caption. The earlier gated web remains in its other articles.

## Draft 0.41 / December 22, 2026

[Forecast Y04](https://aievoq.com/forecasts/#y04) asks whether a second generation will reach approved organizations while the first remains unavailable to the public. The [December register](forecasts/data/forecast-register-2026-12-22.json) adds one annual prediction to the six original October drafts. See the [test and examples](forecasts/data/methodology-2026-12-22.md) for the 30-day rule. Preserve both dated registers. The current edition file chooses the register for the site and the PDF.


## Issue 01 production

The December 26 preparation added evidence on changing advice in prolonged conversations, nurses’ authority to decline a tool, clicks from search answers, customer retention and changing task definitions. December 26 tournament data are a new dated file. The published forecasts require a separate dated record before the prediction windows begin. Preserve previous versions when recording the final observations.

## Search and sharing

Cloudflare runs `scripts/search_metadata.py` through the Pages build. Inspect
`tmp/pages` for the final titles, descriptions, article illustrations and
structured data. The build checks each sitemap URL against its canonical link
and rejects duplicate titles or descriptions and missing preview files.
Keep the Google Search Console verification file and its exact URL intact.
For a new issue, scope topic labels, cover fallback and publication date to
the new issue directory and retain the previous issue's metadata.
