// The issue and all its evidence remain readable with scripting disabled.
(() => {
  const one = s => document.querySelector(s);
  const finder=one('#find-source');
  if(finder){
    finder.hidden=false;
    finder.onsubmit=e=>{
      e.preventDefault();
      const selected=one('#source-'+Number(one('#source-no').value));
      if (selected) {
        location.hash=selected.id;
        selected.tabIndex=-1;
        selected.focus({preventScroll:true});
        selected.scrollIntoView({block:'start'});
      }
    };
    const back=one('#back-to-reading');
    function returnLink() {
      back.hidden=true;
      finder.parentNode.querySelectorAll('.record-story[data-related]').forEach(link=>{
        link.hidden=false;
        link.textContent=link.dataset.related;
        delete link.dataset.related;
      });
      try {
        const saved=JSON.parse(sessionStorage.getItem('aievoq-reading'));
        if (saved && saved.target === location.hash && /^\/issues\/2026-q4\/[a-z0-9-]+\/#reading-\d+$/.test(saved.path)) {
          back.href=saved.path;
          back.textContent='← Back to '+(saved.title || 'the article');
          back.hidden=false;
          const other=one(saved.target+' .record-story');
          if(other) {
            other.dataset.related=other.textContent;
            if (new URL(back.href).pathname===other.pathname) other.hidden=true;
            else other.textContent=other.textContent.replace(/^Cited in /,'Also cited in ');
          }
        }
      } catch {}
    }
    returnLink();
    const clearFinder = () => document.documentElement.style.setProperty('--finder-height',(finder.offsetHeight + 18)+'px');
    clearFinder();
    new ResizeObserver(clearFinder).observe(finder);
    window.addEventListener('hashchange',returnLink);
  }
  document.querySelectorAll('a.reference[id]').forEach(link=>{
    link.addEventListener('click',()=>{
      try{sessionStorage.setItem('aievoq-reading',JSON.stringify({path:location.pathname+'#'+link.id,title:one(".reading-article h1")?.textContent,target:link.hash}));}catch{}
    });
  });
  function reveal(){
    const el=document.getElementById(location.hash.slice(1));
    if(!el)return;
    const closed=el.closest('details:not([open])');
    if(closed){closed.open=true;el.scrollIntoView({block:'center'});}
  }
  reveal();window.addEventListener('hashchange',reveal);
  document.querySelectorAll('.article-table:not(.reading-table)').forEach(box=>{
    const cols=box.querySelectorAll('thead th');
    if (cols.length<=3){
      box.classList.add('stack-table');
      box.querySelectorAll('tbody tr').forEach(row=>[...row.cells].forEach((cell,i)=>{
        cell.dataset.label=cols[i].textContent;
      }));
    }
  });
  document.querySelectorAll('.article-table:not(.stack-table),.human-table-scroll,.forecast-table-scroll,.table-scroll').forEach(box=>{
    const cue=document.createElement('p');cue.className='table-hint';cue.textContent='Scroll across for more columns →';
    box.before(cue);
    const resize=()=>{cue.hidden=!box.clientWidth || box.scrollWidth<=box.clientWidth+2};
    resize();if('ResizeObserver' in window)new ResizeObserver(resize).observe(box);
  });
  document.querySelectorAll('a[href^="#"]').forEach(link=>{
    if(!link.hash)return;
    const dest=document.getElementById(link.hash.slice(1));
    if(dest?.classList.contains('forecast-card')){
      link.addEventListener('click',()=>{
        if(dest.hidden){
          const select=one('#forecast-horizon');
          select.value='';select.dispatchEvent(new Event('change'));
        }
      });
    }
  });

  const reader=one('.hour-reader');
  if (reader) {
    const data=JSON.parse(reader.dataset.counts);
    const apple=JSON.parse(reader.dataset.apple);
    const slider=reader.querySelector('input');
    const figure=reader.closest('figure');
    const stops=reader.querySelectorAll('button');
    const displayHour=()=>{
      const hour=Number(slider.value);
      const [ever,now]=data[hour];
      const x=26+hour*3.3;
      figure.querySelector('.picked-hour').setAttribute('d','M'+x+' 9V164');
      figure.querySelectorAll('[data-mark]').forEach(dot=>{
        dot.setAttribute('cx',x);
        dot.setAttribute('cy',164-data[hour][Number(dot.dataset.mark)-1]*2.96);
      });
      const text='Hour '+hour+' · '+ever+' reached medal level · '+now+' qualify now · '+(ever-now)+' fell back';
      reader.querySelector('output').textContent=text;
      const [score,grade]=apple[hour];
      const leaf='Apple leaf · '+(score?score+' · '+grade+(grade==='below bronze'?'':' level'):grade);
      reader.querySelector('.leaf-score').textContent=leaf;
      slider.setAttribute('aria-valuetext',text+'. '+leaf);
      stops.forEach(btn=>btn.setAttribute('aria-pressed',String(btn.value===slider.value)));
    };
    slider.addEventListener('input',displayHour);
    stops.forEach(btn=>btn.addEventListener('click',()=>{slider.value=btn.value;displayHour()}));
    displayHour();
    reader.hidden=false;
  }
})();

// A row in the table and a paper in the follow-up are different units.
(() => {
  document.querySelectorAll('.replay-plot').forEach(plot => {
    const panel = plot.querySelector('.row-selector');
    const slider = panel.querySelector('input');
    const readRow = () => {
      const years = Array.from(plot.querySelectorAll('.year-trace'), trace => {
        const point = trace.querySelectorAll('[data-year]')[slider.valueAsNumber - 1];
        const guide = trace.querySelector('.row-marker');
        guide.setAttribute('visibility', 'visible');
        guide.setAttribute('transform', 'translate(' + point.getAttribute('cx') + ' 0)');
        guide.querySelector('circle').setAttribute('cy', point.getAttribute('cy'));
        return point.dataset.year;
      });
      panel.querySelector('output').value = slider.value + ' / 40  ·  Printed ' + years[0] + '  ·  Computer ' + years[1];
    };
    slider.addEventListener('input', readRow);
    readRow();
    panel.hidden = false;
  });
  document.querySelectorAll('.reply-plot').forEach(plot => {
    const group = plot.querySelector('.reply-bases');
    const buttons = group.querySelectorAll('button');
    const bars = plot.querySelectorAll('.reply-row');
    const count = i => Number(bars[i].dataset.count);
    const select = i => {
      const percent = n => n === count(i) ? '100%' : (100 * n / count(i)).toFixed(1) + '%';
      buttons.forEach((button, j) => button.setAttribute('aria-pressed', String(i === j)));
      bars.forEach((bar, j) => {
        bar.hidden = j < i;
        if (bar.hidden) return;
        bar.querySelector('i').style.width = 100 * count(j) / count(i) + '%';
        bar.querySelector('strong').textContent = percent(count(j));
      });
      plot.querySelector('.reply-detail').textContent = 'Authors acknowledged errors in ' + count(2) +
        ' papers. That’s ' + percent(count(2)) + ' of ' + (i ? 'the ' + count(i) +
        ' papers with replies. The other ' + (count(0) - count(i)) + ' had no reply yet.' :
        'all ' + count(i) + ' papers, including those still awaiting a reply.');
    };
    buttons.forEach((button, i) => button.addEventListener('click', () => select(i)));
    select(0);
    group.hidden = false;
  });
})();

// In the same experiment, willingness fell and frustration rose. Both scales run from 1 to 7.
document.querySelectorAll('.limits-plot').forEach(plot => {
  const options = plot.querySelector('.limit-options');
  const buttons = options.querySelectorAll('button');
  const heading = plot.querySelector('.limit-summary b');
  const note = plot.querySelector('.limit-note');
  const originalHeading = heading.textContent;
  const originalNote = note.textContent;
  buttons.forEach((button, index) => button.addEventListener('click', () => {
    buttons.forEach((b, j) => b.setAttribute('aria-pressed', String(index === j)));
    heading.textContent = index ? 'Rise in frustration' : originalHeading;
    note.textContent = index ? 'People rated their frustration after reading each reply. A shorter bar means a smaller increase.' : originalNote;
    plot.querySelectorAll('.limit-row').forEach(row => {
      const gap = index ? row.dataset.frustration : row.dataset.return;
      row.querySelector('i').style.width = (100 * Number(gap) / 3) + '%';
      row.querySelector('strong').textContent = gap + ' pts';
    });
  }));
  options.hidden = false;
});

// Ballots live in the page. No account, storage or network request is needed.
document.querySelectorAll('.reader-ballot').forEach(ballot => {
  const rows = [...ballot.querySelectorAll('.ballot-row')];
  const reveal = ballot.querySelector('[data-reveal]');
  const tally = ballot.querySelector('.ballot-tally');
  const first = document.createElement('div');
  first.className = 'first-call';
  first.tabIndex = -1;
  tally.after(first);
  let shown = false;
  function refresh() {
    let count = 0, agree = 0;
    for (const row of rows) {
      const choice = row.querySelector('input:checked')?.value;
      const odds = Number(row.dataset.odds);
      const expected = odds > 50 ? 'Yes' : odds < 50 ? 'No' : 'Even';
      const detail = row.querySelector('.call-details');
      if (choice) {
        count++;
        if (choice === expected) agree++;
      }
      detail.hidden = !shown;
      detail.textContent = shown ? 'Our call · ' + expected + '. Chance of Yes · ' + odds + '%. ' +
        (choice ? (expected === 'Even' ? 'Even odds.' : choice === expected ? 'You agree.' : 'You see it differently.') : 'You passed.') : '';
    }
    first.hidden = !shown || !count;
    first.replaceChildren();
    if (!first.hidden) {
      const row = rows.find(r => r.querySelector('input:checked'));
      const question = document.createElement('strong');
      question.textContent = row.querySelector('[id^="prompt-"]').textContent;
      const verdict = document.createElement('span');
      verdict.textContent = 'You chose '+row.querySelector('input:checked').value+' · '+row.querySelector('.call-details').textContent;
      first.append(question,verdict);
    }
    reveal.disabled = !count;
    reveal.textContent = shown ? 'Hide the odds' : 'Compare with AIEVOQ';
    tally.textContent = shown ? (count === 1 ?
      (agree ? 'You and AIEVOQ agree on this prediction.' : 'You and AIEVOQ disagree on this prediction.') :
      'You and AIEVOQ agree on ' + agree + ' of your ' + count + ' calls. The outcomes are still ahead.') : count + ' of ' + rows.length + ' answered';
  }
  ballot.addEventListener('change', refresh);
  reveal.addEventListener('click', () => {
    shown = !shown;
    refresh();
    if (shown && matchMedia('(max-width: 760px)').matches) {
      tally.scrollIntoView({block:'start'});
      first.focus({preventScroll:true});
    }
  });
  ballot.querySelector('[data-clear]').addEventListener('click', () => {
    ballot.querySelectorAll('input').forEach(input => {input.checked = false;});
    shown = false; refresh();
    ballot.querySelector('input').focus({preventScroll:true});
    ballot.scrollIntoView({block:'start'});
  });
  ballot.querySelector('.ballot-actions').hidden = false;
  refresh();
});
// A long page can lose several screens of text above the reader when a phone or tablet turns.
(() => {
  if (!document.querySelector('main')) return;
  if (!navigator.maxTouchPoints && !matchMedia('(pointer: coarse)').matches) return;
  let width = innerWidth, anchor, frame;
  // On a short landscape screen the first quarter can still be toolbar or card padding.
  const readingLine = () => Math.min(150, Math.round(innerHeight * .45));
  function remember() {
    if (width !== innerWidth) return;
    anchor = null;
    if (scrollY < 80 || document.querySelector('dialog[open]')) return;
    for (const y of [readingLine(), readingLine() + 26, readingLine() - 26]) {
      const point = document.elementFromPoint(innerWidth * .56, y);
      if (!point?.closest('main') || point.closest('nav,.source-finder')) continue;
      const el = point.closest('tr,.contents-entry,.source-entry,.forecast-card,h1,h2,h3,h4,p,li,figcaption,figure,summary,section');
      if (!el) continue;
      const rect = el.getBoundingClientRect();
      anchor = {el, hash:location.hash, top:rect.top, fraction:(y - rect.top) / rect.height};
      if (!el.matches('section')) break;
    }
  }
  function schedule() {
    cancelAnimationFrame(frame);
    frame = requestAnimationFrame(remember);
  }
  window.addEventListener('scroll',schedule,{passive:true});
  window.addEventListener('resize',() => {
    const change = Math.abs(innerWidth - width);
    width = innerWidth;
    // A link followed during the resize takes precedence over the old passage.
    if (change > 60 && anchor && anchor.hash === location.hash && !document.querySelector('dialog[open]')) {
      const {el,top,fraction} = anchor;
      const rect = el.getBoundingClientRect();
      if (rect.height) {
        const desired = top < 0 ? readingLine() - fraction * rect.height : top;
        window.scrollBy({top:rect.top - desired,behavior:'instant'});
      }
    }
    schedule();
  });
  remember();
})();
