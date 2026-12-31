// The issue, its sources and its department links are usable before this loads.
(() => {
  const one = s => document.querySelector(s);
  const nav = one('#site-nav'), toggle = one('.menu-toggle');
  const lookup = one('.lookup');
  const narrow = matchMedia('(max-width: 900px)');
  function menu(open) {
    toggle.hidden = !narrow.matches;
    nav.hidden = narrow.matches && !open;
    toggle.setAttribute('aria-expanded', String(open));
    toggle.querySelector('span').textContent = open ? '−' : '+';
  }
  if (nav && toggle) {
    menu(false);
    narrow.addEventListener('change', () => menu(false));
    toggle.onclick = () => menu(nav.hidden);
    document.addEventListener('keydown', e => {
      if (e.key === 'Escape' && !toggle.hidden && !nav.hidden) {
        menu(false);
        toggle.focus();
      }
    });
    nav.querySelectorAll('a').forEach(a => {
      if (a.pathname === location.pathname && !a.classList.contains('see-cover')) a.setAttribute('aria-current','page');
      a.addEventListener('click', () => menu(false));
    });
    document.addEventListener('click', e => {
      if (!nav.hidden && !toggle.hidden && !e.target.closest('.journal-head')) menu(false);
    });

  }

  // Save a search with its browser history entry. No queries are sent to a service.
  const inline = one('#contents-tools');
  const state = () => history.state?.journal || {};
  const remember = patch => {
    try {
      history.replaceState({...history.state, journal:{...state(), ...patch}}, '');
    } catch { /* A storage restriction never blocks a link. */ }
  };
  const fold = s => s.replace(/&/g,' and ').normalize('NFKD').replace(/[\u0300-\u036f]/g,'').toLowerCase()
    .replace(/[’']/g,'').replace(/[^\p{Letter}\p{Number}]+/gu,' ').trim();
  let loading;
  function getIndex() {
    if (!loading) loading = fetch('/issues/2026-q4/search-index.json').then(r => {
      if (!r.ok) throw new Error('Search unavailable');
      return r.json();
    }).then(items => items.map(r => ({
      ...r, words:fold([r.label,r.title,r.subtitle,r.category,...r.terms,r.text].join(' '))
    }))).catch(err => { loading = null; throw err; });
    return loading;
  }
  const make = (tag, text, cls) => {
    const el = document.createElement(tag);
    el.textContent = text;
    if (cls) el.className = cls;
    return el;
  };
  function issueLink(slug) {
    const filename = location.protocol === 'file:' ? 'index.html' : '';
    return new URL(slug + '/' + filename, lookup.href).href;
  }
  const slugHere = location.pathname.replace(/index\.html$/,'').split('/').filter(Boolean).pop();
  const toolbar = one('.article-page .reading-toolbar a');
  if (toolbar) {
    try {
      const saved = JSON.parse(sessionStorage.getItem('aievoq-result'));
      if (saved?.slug === slugHere && (saved.q || saved.dept)) {
        const url = new URL(lookup.href);
        url.hash = 'contents?' + new URLSearchParams(saved);
        toolbar.textContent = '← Search results';
        toolbar.href = url.href;
      }
    } catch {}
  }

  let dialog;
  function wire(form, records, modal) {
    const input = form.querySelector('input');
    const dept = form.querySelector('select');
    const scope = modal ? dialog : one('#contents');
    const status = scope.querySelector('[role=status]');
    const groups = [...scope.querySelectorAll('.contents-group')];
    const results = scope.querySelector('.hits');
    const key = modal ? 'popup' : 'list';
    const initial = state()[key] || {};
    const entries = new Map([...scope.querySelectorAll('.contents-entry')].map(el => [el.dataset.slug,el]));
    const returning = !modal && location.hash.startsWith('#contents?');
    const params = new URLSearchParams(returning ? location.hash.slice(10) : '');
    input.value = params.get('q') ?? initial.q ?? '';
    dept.value = params.get('dept') ?? initial.dept ?? '';
    const save = () => remember({[key]:{q:input.value,dept:dept.value}});
    function update() {
      const q = fold(input.value);
      const tokens = q.split(' ').filter(Boolean);
      const active = !!(q || dept.value);
      const matches = [];
      for (const record of records) {
        const found = (!dept.value || record.category === dept.value) && tokens.every(t => record.words.includes(t));
        const entry = entries.get(record.slug);
        if (entry) {
          entry.hidden = !found;
          entry.querySelector('.match-label')?.remove();
        }
        if (!found) continue;
        const terms = q && record.terms.find(term => fold(term).includes(q));
        const alias = terms && !fold(record.label).includes(q) ? terms : '';
        if (entry && alias) entry.querySelector('strong').after(make('span',alias,'match-label'));
        matches.push({record,alias,priority:q && (alias || fold(record.label).includes(q)) ? 0 : 1});
      }
      if (modal) {
        const list = document.createDocumentFragment();
        for (const {record:r, alias} of matches.sort((a,b)=>a.priority-b.priority)) {
          const link = make('a','');
          link.href = issueLink(r.slug);
          link.dataset.slug = r.slug;
          link.append(make('strong',r.label));
          if (alias) link.append(make('span',alias,'match-label'));
          link.append(make('small',r.category+' · '+r.minutes+' min'));
          list.append(link);
        }
        results.replaceChildren(list);
        results.scrollTop = 0;
      } else {
        groups.forEach(group => { group.hidden = !group.querySelector('.contents-entry:not([hidden])'); });
        one('.browse-options').hidden = active;
        scope.querySelectorAll('.to-index').forEach(link => {
          link.textContent = active ? 'Back to search ↑' : 'All departments ↑';
        });
        one('#no-results').hidden = matches.length !== 0;
      }
      status.hidden = !modal && !active;
      status.textContent = matches.length+' of '+records.length+' sections' +
        (!matches.length && modal ? ' · Try a shorter search or all departments.' : '');
      save();
    }
    input.addEventListener('input',update);
    dept.addEventListener('change',update);
    form.addEventListener('submit',e => {
      e.preventDefault();
      (modal ? results.querySelector('a') : scope.querySelector('.contents-entry:not([hidden]) a'))?.focus();
    });
    form.addEventListener('reset',e => {
      e.preventDefault();
      input.value = dept.value = '';
      update();
      input.focus();
    });
    scope.addEventListener('click', e => {
      const row = e.target.closest('[data-slug]');
      if (!row) return;
      const saved = {slug:row.dataset.slug, q:input.value, dept:dept.value};
      try { sessionStorage.setItem('aievoq-result', JSON.stringify(saved)); } catch {}
      remember(modal ? {top:scrollY, hitTop:results.scrollTop, hit:saved.slug} : {top:scrollY, entry:saved.slug});
    });
    form.hidden = false;
    update();
    if (!modal) {
      const row = entries.get(params.get('slug') || state().entry);
      if (returning) {
        try { history.replaceState(history.state,'','#contents'); } catch {}
        (row && !row.hidden ? row : scope).scrollIntoView({block:row?'center':'start'});
        if (row && !row.hidden) row.querySelector('a').focus({preventScroll:true});
      } else if (initial && row && Number.isFinite(state().top)) {
        requestAnimationFrame(() => scrollTo(0,state().top));
      } else if (location.hash === '#contents') scope.scrollIntoView();
    }
  }
  // Android keyboards can reduce just the visible part of the page.
  function fitSearch() {
    const view = window.visualViewport;
    const useView = view && view.scale === 1;
    const height = useView ? view.height : innerHeight;
    const compact = height < 475 || height < innerHeight - 80;
    dialog.classList.toggle('compact', compact);
    if (compact) {
      dialog.style.setProperty('--search-height', Math.floor(height * .96) + 'px');
      dialog.style.setProperty('--search-top', Math.round((useView ? view.offsetTop : 0) + height * .02) + 'px');
    }
  }
  async function openSearch(restore = false) {
    if (nav && toggle) menu(false);
    if (!dialog) {
      const records = await getIndex();
      if (!dialog) {
        dialog = document.createElement('dialog');
        dialog.className = 'journal-search';
        dialog.setAttribute('aria-labelledby','look-title');
        dialog.innerHTML = '<div class="look-head"><h2 id="look-title">Search the issue</h2><button type="button">Close ×</button></div>'+
          '<form role="search"><input type="search" aria-label="Find an article, concept or name" placeholder="Try robotaxis, jobs, mathematics…" autocomplete="off">'+
          '<select aria-label="Department"><option value="">All departments</option></select><button type="reset">Clear</button></form>'+
          '<p role="status"></p><div class="hits"></div>';
        document.body.append(dialog);
        for (const name of new Set(records.map(r=>r.category))) dialog.querySelector('select').add(new Option(name));
        dialog.querySelector('button').onclick = () => dialog.close();
        dialog.addEventListener('close', () => {
          window.removeEventListener('resize',fitSearch);
          window.visualViewport?.removeEventListener('resize',fitSearch);
          window.visualViewport?.removeEventListener('scroll',fitSearch);
          remember({open:false});
          lookup.focus({preventScroll:true});
        });
        wire(dialog.querySelector('form'),records,true);
      }
    }
    fitSearch();
    if (!dialog.open) {
      dialog.showModal();
      window.addEventListener('resize',fitSearch);
      window.visualViewport?.addEventListener('resize',fitSearch);
      window.visualViewport?.addEventListener('scroll',fitSearch);
    }
    remember({open:true});
    dialog.querySelector('input').focus({preventScroll:true});
    if (restore) {
      const results = dialog.querySelector('.hits');
      results.scrollTop = state().hitTop || 0;
      [...results.children].find(a => a.dataset.slug === state().hit)?.focus({preventScroll:true});
    }
  }
  if (typeof HTMLDialogElement !== 'undefined') {
    lookup.setAttribute('aria-haspopup','dialog');
    lookup.addEventListener('click',e => {
      if (e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return;
      e.preventDefault();
      openSearch().catch(() => {location.href = lookup.href;});
    });
    if (state().open) openSearch(true).catch(()=>remember({open:false}));
  }
  if (inline) getIndex().then(records=>wire(inline,records,false)).catch(() => {
    const status = one('#search-status');
    status.hidden = false;
    status.textContent = 'Search is unavailable. Browse the full list below.';
  });
})();

// Keep a compact, synchronized guide beside long stories or above phone text.
(() => {
  const story = document.querySelector('article.reading-article');
  const measures = document.querySelector('.measure-nav');
  if (!story && !measures) return;
  function expandEvidence() {
    if (!['#key-winter-use','#key-employment','#key-capability'].includes(location.hash)) return;
    const details = document.getElementById(location.hash.slice(1))?.querySelector('details');
    if (details) details.open = true;
  }
  expandEvidence();
  window.addEventListener('hashchange',expandEvidence);
  let guide = measures;
  if (story) {
    const jump = story.querySelector('.jump-row');
    const headings = [...story.querySelectorAll(':scope > h3[id], :scope > h2[id]')];
    if (!jump && !story.querySelector('#reader-ballot') && Number(story.dataset.minutes) < 3) return;
    const stops = new Map();
    story.id = 'article-start';
    stops.set(story,'Opening');
    const add = (el, title) => { if (el && el.id && !stops.has(el)) stops.set(el,title); };
    add(story.querySelector('[id^="key-"]'),'Key statistics');
    add(story.querySelector('#reader-ballot'),'Your predictions');
    if (jump) {
      jump.querySelectorAll('a').forEach(link => add(document.getElementById(link.hash.slice(1)),link.textContent.trim()));
    } else {
      headings.forEach(h => add(h,h.textContent.trim()));
    }
    const sources = story.querySelector('.article-sources');
    if (sources) { sources.id = 'article-evidence'; add(sources,'Sources'); }
    if (stops.size < 3) return;
    const box = document.createElement('div');
    box.className = 'reading-layout';
    guide = document.createElement('nav');
    guide.className = 'story-map';
    guide.setAttribute('aria-label','In this article');
    const title = document.createElement('strong');
    title.textContent = 'In this article';
    guide.append(title);
    for (const [el,label] of [...stops].sort(([a],[b]) => a.compareDocumentPosition(b) & 4 ? -1 : 1)) {
      const link = document.createElement('a');
      link.href = '#'+el.id;
      link.textContent = label;
      guide.append(link);
    }
    const contents = document.createElement('a');
    contents.href = document.querySelector('.lookup').href;
    contents.className = 'return-contents';
    contents.textContent = 'Contents';
    guide.append(contents);
    story.before(box);
    box.append(guide,story);
    if (jump) jump.hidden = true;
  }
  const pairs = [...guide.querySelectorAll('a[href^="#"]')].map(link=>[link,document.getElementById(link.hash.slice(1))]).filter(([,el])=>el);
  const picker = document.createElement('select');
  const label = story ? 'In this article' : 'Choose a measure';
  picker.setAttribute('aria-label', label);
  if (measures) picker.add(new Option('Choose a measure',''));
  for (const [link,el] of pairs) picker.add(new Option(link.textContent,el.id));
  guide.insertBefore(picker,guide.querySelector('a'));
  guide.classList.add('with-picker');
  let previous = scrollY, queued = false;
  function sync() {
    // Use the displayed control so shorter windows and zoom follow the same rules as CSS.
    const usePicker = picker.getClientRects().length > 0;
    const limit = usePicker ? guide.offsetHeight + 50 : 65;
    // Short final sections can reach the bottom of the page before they reach the top.
    const requested = pairs.find(([link]) => link.hash === location.hash);
    const atEnd = scrollY + innerHeight >= document.documentElement.scrollHeight - 2;
    let active = [...pairs].reverse().find(([,el])=>el.getBoundingClientRect().top < limit) || (story ? pairs[0] : null);
    if (requested) {
      const el = requested[1], top = el.getBoundingClientRect().top;
      const landing = parseFloat(getComputedStyle(el).scrollMarginTop) || 0;
      if (Math.abs(top - landing) < 2 || (atEnd && top >= landing - 2 && top < innerHeight)) active = requested;
    }
    for (const [link,el] of pairs) {
      if (el === active?.[1]) link.setAttribute('aria-current','location');
      else link.removeAttribute('aria-current');
    }
    if (document.activeElement !== picker) picker.value = active?.[1].id || '';
    if (active && !usePicker && guide.scrollHeight > guide.clientHeight) {
      const link = active[0], top = link.offsetTop;
      if (top < guide.scrollTop || top + link.offsetHeight > guide.scrollTop + guide.clientHeight)
        guide.scrollTop = Math.max(0,top - guide.clientHeight/2);
    }
    if (story && usePicker) {
      const y = scrollY;
      if (y < previous || y < 100) guide.classList.remove('quiet');
      else if (y > previous + 3 && y > guide.parentNode.offsetTop + 100 && !guide.matches(':focus-within')) guide.classList.add('quiet');
      previous = y;
    }
    queued = false;
  }
  picker.onchange = () => {
    if (!picker.value) { window.scrollTo(0,0); picker.blur(); return; }
    const target = document.getElementById(picker.value);
    location.hash = picker.value;
    target.tabIndex = -1;
    target.focus({preventScroll:true});
    target.scrollIntoView();
  };
  function schedule() { if (!queued) { queued = true; requestAnimationFrame(sync); } }
  window.addEventListener('hashchange',schedule);
  window.addEventListener('scroll',schedule,{passive:true});
  window.addEventListener('resize',schedule);
  window.addEventListener('load',sync);
  sync();
})();

/* Hypothetical batches, kept separate from the quarterly observations. */
;(() => {
  const accepted = document.querySelector('#qr-jobs')
  if (!accepted) return
  const result = document.querySelector('#qr-result')
  function calculate() {
    const n = accepted.valueAsNumber
    result.value = n ? n + ' of 100 passed. $' + (100 / n).toFixed(2) +
      ' each, ' + (100 < n * 1.5 ? 'below' : 'above') + ' the first batch’s $1.50.'
      : '0 passed. There is no finished job to price. The $100 was still spent.'
  }
  accepted.addEventListener('input', calculate)
  calculate()
  accepted.closest('.qr-demo').hidden = false
})()
