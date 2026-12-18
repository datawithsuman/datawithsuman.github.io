// Only the public walkthrough, prediction and finite experiment outputs are requested.
(() => {
  const box = document.getElementById('experiment');
  if (!box) return;
  const body = box.querySelector('.xp-body');
  const esc = s => String(s ?? '').replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;').replaceAll('"','&quot;');
  const para = s => s ? '<p>'+esc(s)+'</p>' : '';
  const button = (act,text,on) => '<button type="button" data-xp="'+act+'"'+
    (on == null ? '' : ' aria-pressed="'+on+'"')+'>'+esc(text)+'</button>';
  const fold = (label,html) => '<details><summary>'+esc(label)+'</summary>'+html+'</details>';
  const choices = (items,value) => items.map((x,i)=>'<option value="'+i+'"'+(value===i?' selected':'')+'>'+esc(x)+'</option>').join('');
  let units, busy=false, index=0, mode=0;
  const memory = new Map();
  const state = () => memory.get(index);
  function display() {
    const u=units[index];
    if (!memory.has(index)) memory.set(index,{stage:0, settings:[...u.initial]});
    const s=state();
    const switcher=units.length>1?'<label>Activity<select data-unit>'+choices(units.map(v=>v.title),index)+'</select></label>':'';
    const tabs='<div class="xp-switch">'+button('learn','Learn',!mode)+button('run','Experiment',!!mode)+'</div>';
    let content;
    if (!mode) {
      const [q,opts]=u.quiz;
      content='<h3>'+esc(u.prompt)+'</h3>'+para(u.situation)+para(u.intro)+
        fold('Need a refresher?',para(u.before)+(u.tip?'<b>'+esc(u.tip[0])+'</b>'+para(u.tip[1]):''))+
        '<div class="xp-predict"><small>Make a prediction</small><h4>'+esc(q)+'</h4>'+
        opts.map(([name],i)=>button('answer-'+i,name,s.answer===i)).join('')+
        '<div role="status" class="xp-feedback"></div></div>'+
        '<div class="xp-steps">'+u.stages.map(([name],i)=>button('step-'+i,(i+1)+' · '+name,s.stage===i)).join('')+'</div>'+
        '<div class="xp-trace" tabindex="-1" aria-live="polite"></div>'+
        '<div class="xp-next"></div>'+
        u.reading.map(([title,note])=>fold(title,para(note))).join('')+
        (u.sources.length?fold('Sources and further reading',u.sources.map(([label,url,why])=>'<p><a href="'+esc(url)+'" target="_blank" rel="noopener noreferrer">'+esc(label)+' ↗</a> '+esc(why)+'</p>').join('')):'');
    } else {
      content='<h3>'+esc(u.title)+'</h3>'+para(u.goal)+
        '<div class="xp-fields">'+u.fields.map(([name,opts],i)=>'<label>'+esc(name)+'<select data-field="'+i+'">'+choices(opts,s.settings[i])+'</select></label>').join('')+'</div>'+
        '<div class="xp-result" aria-live="polite"></div><div class="xp-actions">'+button('pin','Save for comparison')+button('reset','Reset experiment')+'</div>'+
        '<div class="xp-compare"></div><small>Illustrative replay · Changes stay on this page. No live service is called.</small>';
    }
    body.innerHTML=switcher+tabs+content;
    if(mode)simulate();else learn();
  }
  function learn(){
    const u=units[index],s=state();
    const [,title,how,trace,why]=u.stages[s.stage];
    body.querySelector('.xp-next').innerHTML=s.stage+1<u.stages.length
      ?button('advance','Next step →'):button('try','Try the experiment →');
    body.querySelector('.xp-trace').innerHTML='<small>Step '+(s.stage+1)+' of '+u.stages.length+'</small><b>'+esc(title)+'</b>'+para(how)+(trace?'<strong>'+esc(trace)+'</strong>':'')+para(why);
    if(s.answer!=null){
      const correct=s.answer===u.quiz[2];
      const feedback=body.querySelector('.xp-feedback');
      feedback.classList.toggle('xp-correct',correct);
      feedback.textContent=(correct?'Correct. ':'Try again. ')+u.quiz[1][s.answer][1];
    }
  }
  function evidence(u,r){
    if(!r.table)return '';
    const [headers,rows]=r.table;
    let chart='';
    if(u.id==='continuous-batching'){
      chart='<p>Each coloured cell is one active tick for that request.</p>'+['A','B','C','D'].map(k=>
        '<div class="xp-line"><b>'+k+'</b>'+rows.map(([tick,active])=>'<span class="'+(active.includes(k)?'xp-on':'')+'">'+(active.includes(k)?esc(tick):'·')+'</span>').join('')+'</div>').join('');
    }
    if(u.id==='adapter-capstone'){
      chart='<p>Correct answers out of eight at each checkpoint</p>'+rows.map(([step,loss,fresh,old])=>
        '<div class="xp-pair"><b>Step '+esc(step)+'</b><span>New '+esc(fresh)+'</span><meter min="0" max="8" value="'+esc(fresh)+'"></meter><span>Old '+esc(old)+'</span><meter min="0" max="8" value="'+esc(old)+'"></meter></div>').join('');
    }
    return chart+'<div class="xp-sheet" tabindex="0" role="region" aria-label="Experiment trace"><table><thead><tr>'+
      headers.map(h=>'<th scope="col">'+esc(h)+'</th>').join('')+'</tr></thead><tbody>'+
      rows.map(row=>'<tr>'+row.map(v=>'<td>'+esc(v)+'</td>').join('')+'</tr>').join('')+'</tbody></table></div>';
  }
  function simulate(){
    const u=units[index],s=state();
    const key=s.settings.reduce((n,v,i)=>n*u.fields[i][1].length+v,0);
    const r=u.results?u.results[key]:{metrics:u.size[key>>2],trace:u.study[key%4],why:u.space[key>>2]};
    const metrics=rows=>'<div class="xp-metrics">'+rows.map(([label,value])=>'<div><small>'+esc(label)+'</small><b>'+esc(value)+'</b></div>').join('')+'</div>';
    body.querySelector('.xp-result').innerHTML=metrics(r.metrics)+evidence(u,r)+
      (r.trace.length?'<ol>'+r.trace.map(t=>'<li>'+esc(t)+'</li>').join('')+'</ol>':'')+para(r.why);
    const sheet=body.querySelector('.xp-sheet');
    if(sheet && sheet.scrollWidth>sheet.clientWidth+2){
      const hint=document.createElement('small');
      hint.textContent='Scroll sideways to see all columns →';
      sheet.before(hint);
    }
    const pin=body.querySelector('[data-xp=pin]');
    pin.disabled=!r.metrics.length||s.saved?.key===key;
    pin.textContent=s.saved?.key===key?'Saved':s.saved?'Replace comparison':'Save for comparison';
    pin.onclick=()=>{
      s.saved={key,metrics:r.metrics,label:s.settings.map((v,i)=>u.fields[i][0]+' · '+u.fields[i][1][v]).join(' / ')};
      simulate();
    };
    body.querySelector('.xp-compare').innerHTML=s.saved?'<h4>Saved run</h4>'+para(s.saved.label)+metrics(s.saved.metrics):'';
  }
  body.addEventListener('change',e=>{
    const f=e.target;
    if(f.hasAttribute('data-unit')){index=Number(f.value);display();body.querySelector('[data-unit]').focus({preventScroll:true})}
    else if(f.hasAttribute('data-field')){state().settings[+f.dataset.field]=+f.value;simulate()}
  });
  body.addEventListener('click',e=>{
    const act=e.target.dataset.xp;
    if(!act||act==='pin')return;
    if(act==='reload'){load();return}
    const [type,n]=act.split('-');
    if(type==='advance'){
      body.querySelector('[data-xp="step-'+(state().stage+1)+'"]').click();
      const trace=body.querySelector('.xp-trace');
      trace.focus({preventScroll:true});
      trace.scrollIntoView({block:'nearest'});
      return;
    }
    if(type==='answer'||type==='step'){
      state()[type==='step'?'stage':'answer']=+n;
      body.querySelectorAll('[data-xp^="'+type+'-"]').forEach(b=>b.setAttribute('aria-pressed',b===e.target));
      learn();return;
    }
    if(act==='reset'){state().settings=[...units[index].initial];delete state().saved}
    else mode=act==='learn'?0:1;
    display();
    body.querySelector('[data-xp="'+(mode?'run':'learn')+'"]').focus({preventScroll:true});
    if(act==='try')box.scrollIntoView({block:'start'});
  });
  async function load(){
    if(!box.open||busy||units)return;
    busy=true;
    body.innerHTML='<p role="status">Loading activity…</p>';
    try{
      const res=await fetch(box.dataset.src);
      if(!res.ok)throw Error();
      units=await res.json();
      display();
    }catch{
      units=null;
      body.innerHTML='<p role="alert">The activity could not load. You can still read the lesson below.</p>'+button('reload','Retry');
    }finally{busy=false}
  }
  function followLink(){if(location.hash==='#experiment'){box.open=true;load()}}
  box.addEventListener('toggle',load);
  window.addEventListener('hashchange',followLink);
  followLink();
})();
