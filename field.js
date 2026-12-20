// The issue and all its evidence remain readable with scripting disabled.
(() => {
  const one = s => document.querySelector(s);
  const nav = one('#site-nav'), toggle = one('.menu-toggle');
  if (nav && toggle) {
    const narrow = matchMedia('(max-width: 760px)');
    const setMenu = show => {
      toggle.hidden = !narrow.matches;
      nav.hidden = narrow.matches && !show;
      toggle.setAttribute('aria-expanded', String(show));
      toggle.querySelector('span').textContent = show ? '−' : '+';
    };
    setMenu(false);
    narrow.addEventListener('change', () => setMenu(false));
    toggle.onclick = () => setMenu(nav.hidden);
    document.addEventListener('keydown',e => {
      if (e.key === 'Escape' && !toggle.hidden && !nav.hidden) {
        setMenu(false);
        toggle.focus();
      }
    });
    nav.querySelectorAll('a').forEach(a => {
      if (location.pathname === a.pathname) a.setAttribute('aria-current','page');
    });
  }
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
    try {
      const saved=JSON.parse(sessionStorage.getItem('aievoq-reading'));
      if (saved && saved.target === location.hash && /^\/issues\/2026-q4\/[a-z0-9-]+\/#reading-\d+$/.test(saved.path)) {
        back.href=saved.path;
        back.hidden=false;
      }
    } catch {}
  }
  document.querySelectorAll('a.reference[id]').forEach(link=>{
    link.addEventListener('click',()=>{
      try{sessionStorage.setItem('aievoq-reading',JSON.stringify({path:location.pathname+'#'+link.id,target:link.hash}));}catch{}
    });
  });
  function reveal(){
    const el=document.getElementById(location.hash.slice(1));
    if(!el)return;
    const closed=el.closest('details:not([open])');
    if(closed){closed.open=true;el.scrollIntoView({block:'center'});}
  }
  reveal();window.addEventListener('hashchange',reveal);
  document.querySelectorAll('.article-table').forEach(box=>{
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
})();
