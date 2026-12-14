(() => {
  "use strict";
  const $ = id => document.getElementById(id);
  const read = (key, fallback) => {
    try { return JSON.parse(localStorage.getItem('dws.' + key)) ?? fallback; }
    catch { return fallback; }
  };
  const save = (key,value) => {
    try { localStorage.setItem('dws.' + key,JSON.stringify(value)); } catch {}
  };
  const clean = s => s.toLowerCase().replace(/[^a-z0-9]+/g,' ').trim();
  const aliases = {
    'rag-end-to-end':'rag retrieval augmented generation',
    'embeddings-and-vector-indexes':'vector db vector database vector search hnsw',
    'continuous-batching':'gpu batching dynamic batching continuous batching llm scheduling',
    'kv-cache-and-pagedattention':'kv cache key value cache paged attention',
    'ensembles-voting-and-stacking':'bagging stacking voting ensembles',
    'confidence-intervals-and-bootstrap':'bootstrap sampling',
    'probability-metrics':'probability calibration brier score',
    'gradient-descent':'adam rmsprop momentum',
    'gradient-boosting':'boosting adaboost lightgbm catboost xgboost',
    'self-attention':'attention transformer attention',
    'support-vector-machines':'svm',
    'model-context-protocol':'mcp'
  };
  window.rankLessons = (index,query) => {
    const q = clean(query), terms = q.split(' ');
    if (!q) return [];
    return index.map(r => {
      const title=clean(r.title), slug=r.url.split('/').filter(Boolean).pop();
      const alias=aliases[slug] || '', fields=[title,alias,clean(r.module),clean(r.trackName),clean(r.text+' '+r.type)];
      let score=title===q ? 1000 : (' '+alias+' ').includes(' '+q+' ') ? 600 : title.startsWith(q) ? 400 : 0;
      for (const term of terms) {
        const match=fields.findIndex(f=>(' '+f).includes(' '+term));
        if (match<0) return null;
        score += [60,40,20,10,1][match];
      }
      return {r,score};
    }).filter(Boolean).sort((a,b)=>b.score-a.score).map(x=>x.r);
  };

  const toggle=document.querySelector('.u-toggle'), nav=$('primaryNav');
  const menus=[...nav.querySelectorAll('details')];
  function closeMenu() {
    menus.forEach(m=>m.open=false);
    toggle.setAttribute('aria-expanded','false');
  }
  toggle.onclick=()=>toggle.getAttribute('aria-expanded')==='true' ? closeMenu() : toggle.setAttribute('aria-expanded','true');
  menus.forEach(m=>m.ontoggle=()=>{if(m.open) menus.forEach(n=>{if(m!==n)n.open=false;});});
  document.addEventListener('click',e=>{
    if ((!nav.contains(e.target)&&!toggle.contains(e.target)) || e.target.closest('#primaryNav a')) closeMenu();
  });
  document.addEventListener('focusin',e=>{if(!nav.contains(e.target)&&e.target!==toggle)closeMenu();});
  document.addEventListener('keydown',e=>{
    if(e.key!=='Escape') return;
    const open=menus.find(m=>m.open);
    if(open){open.open=false;open.querySelector('summary').focus();}
    else if(toggle.getAttribute('aria-expanded')==='true'){closeMenu();toggle.focus();}
  });

  const demo=document.querySelector('.u-demo');
  if (demo) {
    const weights=JSON.parse(demo.dataset.weights), words=[...demo.querySelectorAll('button')];
    function show(i) {
      const row=weights[i], best=row.indexOf(Math.max(...row));
      const x=50+i*100;
      demo.querySelector('svg').innerHTML=row.map((w,j)=>{
        const y=50+j*100, rise=70+Math.abs(j-i)*25;
        const d=i===j ? 'M'+x+' 148c-46-70 46-70 0 0' : 'M'+x+' 148 C'+x+' '+(148-rise)+' '+y+' '+(148-rise)+' '+y+' 148';
        return '<path d="'+d+'" fill="none" stroke="#2864df" stroke-width="'+(1.5+w/10)+'" opacity="'+(j===best?1:.35)+'"/><circle cx="'+y+'" cy="148" r="5" fill="#2864df"/>';
      }).join('');
      words.forEach((b,j)=>{
        b.setAttribute('aria-pressed',j===i);
        b.dataset.weight=row[j]+'%';
        b.classList.toggle('u-best',j===best);
        b.setAttribute('aria-label',b.textContent+', '+row[j]+' percent');
      });
      demo.querySelector('p').textContent='“'+words[i].textContent+'” gives '+row[best]+'% of its attention to '+(best===i?'itself':'“'+words[best].textContent+'”')+'.';
    }
    words.forEach((b,i)=>b.onclick=()=>show(i));
    show(3);
  }

  if ($('freeModules')) {
    const free=$('freeModules'), area=$('areaPick'), query=$('courseQuery');
    const modules=[...free.querySelectorAll('details.module')];
    const slug=s=>clean(s).replaceAll(' ','-');
    let wasFiltering=false;
    const states=new Map();
    function filter() {
      let count=0, total=0;
      const rail=$('topicRail');
      rail.replaceChildren();
      const intro=document.createElement('b');
      intro.textContent='Modules';
      rail.append(intro);
      const q=clean(query.value);
      const hits=new Set(q ? window.rankLessons(window.SEARCH_INDEX,q).map(r=>r.url) : []);
      const visible=new Set();
      modules.forEach(m=>{
        const pick=!area.value || m.dataset.area===area.value;
        let found=0;
        m.querySelectorAll('a.row:not(.quiz-row)').forEach(a=>{
          if(pick) total++;
          const matches=pick && (!q || hits.has('tracks/'+document.body.className.slice(2)+'/'+a.getAttribute('href')) || clean(m.dataset.area).includes(q));
          a.closest('li').hidden=!matches;
          if(matches)found++;
        });
        m.hidden=!found;
        if(found) {
          visible.add(m.dataset.area);
          const link=document.createElement('a');
          link.textContent=m.querySelector('h2,h3')?.textContent || m.dataset.area;
          link.href='#'+m.id;
          link.onclick=e=>{e.preventDefault();m.open=true;m.querySelector('summary').focus();m.scrollIntoView();};
          const num=document.createElement('span');num.textContent=found;link.append(num);
          rail.append(link);
        }
        m.querySelectorAll('.quiz-li').forEach(el=>el.hidden=!!q);
        if(!wasFiltering)states.set(m,m.open);
        if(q || area.value) m.open=!!found;
        else if(wasFiltering)m.open=states.get(m);
        count+=found;
      });
      rail.hidden=!area.value || rail.childElementCount<3;
      $('freeTab').querySelector('span').textContent=total;
      wasFiltering=!!(q||area.value);
      free.querySelectorAll('.part-title').forEach(h=>h.hidden=!visible.has(h.textContent));
      free.querySelectorAll('.soon').forEach(el=>el.hidden=wasFiltering);
      $('courseStatus').textContent=count?count+' lesson'+(count===1?'':'s')+(area.value?' in '+area.value:''):'No matches. Try a different topic or fewer words.';
    }
    function update() {
      const hash=location.hash.slice(1);
      const choice=[...area.options].find(o=>slug(o.value)===hash);
      area.value=choice?.value || '';
      query.value='';
      const banner=$('classicalIntro');
      if(banner) {
        banner.hidden=hash!=='classical-ml';
        const band=document.querySelector('.band');
        band.hidden=!banner.hidden;
        const heading=banner.querySelector('.h1-track');
        if(!banner.hidden) {
          heading.setAttribute('role','heading');
          heading.setAttribute('aria-level','1');
        } else heading.removeAttribute('aria-level');
      }
      filter();
      if(banner&&!banner.hidden)window.scrollTo(0,0);
      else if(choice?.value)document.querySelector('.u-controls').scrollIntoView();
      if(hash.startsWith('module-')) {
        const target=$(hash);
        if(target){target.open=true;target.scrollIntoView();}
      }
    }
    area.onchange=()=>{location.hash=slug(area.value)||'lessons';};
    query.oninput=filter;
    window.addEventListener('hashchange',update);
    update();
  }

  const questions=document.querySelectorAll('.quiz-q[data-score-key]');
  questions.forEach(q=>{
    const options=[...q.querySelectorAll('.u-choice')], feedback=document.createElement('p');
    feedback.setAttribute('role','status');
    q.querySelector('.quiz-opts').after(feedback);
    const prior=read('checks',{})[q.dataset.scoreKey];
    if(prior)feedback.textContent=prior.correct?'Last attempt correct.':'Try this one again.';
    options.forEach(b=>b.onclick=()=>{
      const correct=b.dataset.correct==='1';
      options.forEach(o=>o.setAttribute('aria-pressed',b===o));
      feedback.textContent=correct?'Correct. Open the explanation to check your reasoning.':'Try again or open the explanation below.';
      const scores=read('checks',{});
      const today=new Date();
      const days=new Set(read('days',[]));
      days.add([today.getFullYear(),String(today.getMonth()+1).padStart(2,'0'),String(today.getDate()).padStart(2,'0')].join('-'));
      save('days',[...days]);
      scores[q.dataset.scoreKey]={correct,lesson:q.dataset.review,quiz:location.pathname,question:q.id};
      save('checks',scores);
    });
  });

  if($('studyStats')) {
    window.reviewResults=()=>{
      const box=$('studyStats'), scores=Object.values(read('checks',{})).filter(v=>v && typeof v.correct==='boolean');
      const missed=scores.filter(s=>!s.correct), lessons=new Set(missed.map(s=>s.lesson));
      box.textContent=scores.length ? (scores.length-missed.length)+' of '+scores.length+' questions correct on the latest attempt.':'Answer a quiz question to see your results here.';
      const links=document.createElement('div');
      links.className='u-reviews';
      window.SEARCH_INDEX.forEach(r=>{
        if(!lessons.has(r.url.slice(7,-1)))return;
        const a=document.createElement('a');
        a.href='../'+r.url;a.textContent='Review '+r.title+' →';links.append(a);
      });
      const retry=missed.find(s=>/^[/]quiz[/][a-z0-9-]+[/]$/.test(s.quiz) && /^q[0-9]+$/.test(s.question));
      if(retry){
        const a=document.createElement('a');
        a.href=retry.quiz+'#'+retry.question;
        a.textContent='Retry a missed question →';links.prepend(a);
      }
      const code=read('oobPassed',false);
      if(code)links.append('Python · Out-of-bag rows ✓ 5 tests passed');
      if(!scores.length){
        const a=document.createElement('a');a.href='../roadmap/';a.textContent='Find a topic quiz →';links.append(a);
      }
      box.append(links);
    };
    window.reviewResults();
  }

  if($('codeArea')) {
    const editor=$('codeArea'), result=$('codeResult');
    editor.value=read('oobDraft',editor.value);
    editor.oninput=()=>save('oobDraft',editor.value);
    function run(full) {
      const worker=new Worker('../assets/python-worker.js');
      $('runCode').disabled=$('gradeCode').disabled=true;
      result.textContent='Loading Python…';
      function finish(msg) {
        worker.terminate(); clearTimeout(timer);
        result.textContent=msg;
        $('runCode').disabled=$('gradeCode').disabled=false;
      }
      const timer=setTimeout(()=>finish('Time limit reached. Check the connection or look for a loop that never ends.'),25000);
      worker.onmessage=e=>{
        if(e.data.passed && full) save('oobPassed',true);
        finish(e.data.text);
      };
      worker.onerror=()=>finish('Python could not start. Check the connection and retry.');
      worker.postMessage({code:editor.value,full});
    }
    $('runCode').onclick=()=>run(false);
    $('gradeCode').onclick=()=>run(true);
  }
})();
