// Role roadmaps: one topic graph per role, a side panel per topic, progress from this browser.
(function () {
  var D = window.ROADMAP, graph = document.getElementById("rmGraph");
  if (!D || !graph) return;
  var root = document.body.dataset.root || "", summary = document.getElementById("rmSummary");
  var drawer = document.getElementById("rmDrawer"), back = document.getElementById("rmBack");
  var tabs = Array.prototype.slice.call(document.querySelectorAll(".rm-tabs [data-role]"));

  function read(key, fallback) {
    try { var v = localStorage.getItem(key); return v === null ? fallback : JSON.parse(v); } catch (e) { return fallback; }
  }
  function write(key, value) { try { localStorage.setItem(key, JSON.stringify(value)); } catch (e) {} }
  function esc(t) { var d = document.createElement("div"); d.textContent = t; return d.innerHTML; }

  var progress = read("dws.progress", {}) || {};
  function done(key) { return progress[key] === "done"; }
  function count(tid) {
    var ls = D.topics[tid].lessons, n = 0;
    ls.forEach(function (k) { if (done(k)) n++; });
    return { done: n, total: ls.length };
  }
  function roleById(id) { return D.roles.filter(function (r) { return r.id === id; })[0]; }
  function topicIds(role) { return [].concat.apply([], role.rows); }
  function isUseful(role, tid) { return role.useful.indexOf(tid) > -1; }
  function parents(role, tid) { return role.edges.filter(function (e) { return e[1] === tid; }).map(function (e) { return e[0]; }); }

  // The next topic: the first core topic, top to bottom, that is not finished.
  function here(role) {
    var ids = topicIds(role).filter(function (t) { return !isUseful(role, t); });
    for (var i = 0; i < ids.length; i++) { var c = count(ids[i]); if (c.done < c.total) return ids[i]; }
    return null;
  }
  function nextLesson(tid) {
    var ls = D.topics[tid].lessons;
    for (var i = 0; i < ls.length; i++) if (!done(ls[i])) return ls[i];
    return ls[0];
  }

  var role, lastNode;

  let includeOptional = false;
  function drawGraph() {
    const cur = here(role);
    const visible = tid => includeOptional || !isUseful(role,tid);
    const stages = role.rows.map((row,i)=>{
      const ids = row.filter(visible);
      if(!ids.length) return "";
      // Draw one main branch per topic. The drawer still lists all prerequisites.
      const children=new Map([[null,[]]]);
      for(const id of ids){
        const parent=ids.filter(p=>parents(role,id).includes(p)).pop() || null;
        children.get(parent).push(id);
        children.set(id,[]);
      }
      function branches(id){
        const nodes=children.get(id);
        if(!nodes.length) return {html:"",width:1};
        let width=0;
        const html=nodes.map(tid=>{
          const t=D.topics[tid], c=count(tid), optional=isUseful(role,tid);
          const sub=branches(tid);
          width+=sub.width;
          const status=c.done===c.total?"Done":cur===tid?"Next":optional?"Optional":"";
          return '<li style="--leaves:'+sub.width+'"><button type="button" data-topic="'+tid+'" class="tree-topic t-'+t.track+
            (cur===tid?' current':'')+(optional?' extra':'')+'"><b>'+esc(t.name)+'</b>'+
            '<span class="rm-bar"><i style="width:'+100*c.done/c.total+'%"></i></span>'+
            '<span class="tree-count">'+c.done+' / '+c.total+'<strong>'+status+'</strong></span></button>'+sub.html+'</li>';
        }).join("");
        return {html:'<ul class="tree-branches">'+html+'</ul>',width};
      }
      return '<section class="tree-stage"><h2><span>0'+(i+1)+'</span>'+esc(D.stages[i])+'</h2>'+
        branches(null).html+'</section>';
    }).join("");
    const toggle = role.useful.length ? '<label><input id="optionalBranches" type="checkbox" '+(includeOptional?'checked':'')+'> Show optional topics</label>':'';
    graph.innerHTML='<div class="tree-tools"><b>'+topicIds(role).filter(visible).length+' topics</b>'+toggle+
      '<a class="tree-jump" href="#rmSummary">My progress ↓</a><a href="'+root+'sql/">SQL practice ↗</a></div><div class="tree-map">'+stages+'</div>';
    const control=document.getElementById("optionalBranches");
    if(control)control.onchange=()=>{
      includeOptional=control.checked;
      drawGraph();
      document.getElementById("optionalBranches").focus({preventScroll:true});
    };
    graph.querySelectorAll("[data-topic]").forEach(function(b) {
      b.addEventListener("click", function(){lastNode=b;openTopic(b.dataset.topic);});
    });
  }

  function drawSummary() {
    var ids = topicIds(role), core = ids.filter(function (t) { return !isUseful(role, t); });
    var total = 0, n = 0, byType = {};
    core.forEach(function (tid) {
      D.topics[tid].lessons.forEach(function (k) {
        var type = D.lessons[k][2], d = done(k);
        total++; if (d) n++;
        byType[type] = byType[type] || [0, 0]; byType[type][1]++; if (d) byType[type][0]++;
      });
    });
    var usefulCount = ids.filter(function (t) { return isUseful(role, t); }).reduce(function (s, t) { return s + D.topics[t].lessons.length; }, 0);
    var cur = here(role), r = 34, circ = 2 * Math.PI * r, frac = total ? n / total : 0;
    var next = cur ? nextLesson(cur) : null, L = next && D.lessons[next];
    var types = Object.keys(byType).map(function (t) { return "<li><span>" + esc(t) + "</span><b>" + byType[t][0] + " / " + byType[t][1] + "</b></li>"; }).join("");
    summary.innerHTML = '<p class="eyebrow">' + esc(role.name) + '</p><p class="rm-blurb">' + esc(role.blurb) + "</p>" +
      '<div class="rm-ring"><svg viewBox="0 0 80 80" width="96" height="96" aria-hidden="true"><circle cx="40" cy="40" r="' + r + '" class="rm-ring-bg"/>' +
      '<circle cx="40" cy="40" r="' + r + '" class="rm-ring-fg" stroke-dasharray="' + (circ * frac) + " " + circ + '" transform="rotate(-90 40 40)"/></svg>' +
      '<div><b>' + n + " / " + total + '</b><span>core lessons done</span></div></div>' +
      '<ul class="rm-types">' + types + "</ul>" +
      (L ? '<a class="btn btn-primary rm-continue" href="' + root + L[1] + '"><span class="pn-label">' + (n ? "Continue" : "Start here") + "</span>" + esc(L[0]) + "</a>"
         : '<p class="note">Core lessons complete. Explore a topic or try a mock interview.</p>') +
      '<a class="btn btn-secondary rm-continue" href="' + root + (role.mock || "mock/") + '">' +
      (role.mock ? "Practise a mock interview" : "Browse mock interviews") + '</a>' +
      (usefulCount ? '<p class="note">'+usefulCount+' optional lessons available in the tree.</p>' : '') +
      '<p class="note">Progress is saved in this browser.</p>';
  }

  function openTopic(tid) {
    var t = D.topics[tid], c = count(tid), pre = parents(role, tid);
    var rows = t.lessons.map(function (k) {
      var L = D.lessons[k], st = progress[k];
      return '<tr><td><span class="dot"' + (st ? ' data-state="' + st + '"' : "") + ' role="img" aria-label="' + (st === "done" ? "Done" : st ? "In progress" : "Not started") + '"><svg viewBox="0 0 12 12" aria-hidden="true"><path d="M3 6.2 5.1 8.3 9 4" fill="none" stroke="#fff" stroke-width="1.7"/></svg></span></td>' +
        '<td><a href="' + root + L[1] + '">' + esc(L[0]) + '</a></td><td><span class="chip">' + esc(L[2]) + "</span></td><td class=\"rm-min\">" + (L[3] ? L[3] + " min" : "") + "</td></tr>";
    }).join("");
    drawer.innerHTML = '<div class="rm-drawer-head"><div><p class="eyebrow">' + (isUseful(role, tid) ? "Optional topic" : "Core topic") + '</p><h2 id="rmDrawerTitle">' + esc(t.name) + '</h2>' +
      '<p class="note">' + c.done + " of " + c.total + ' lessons done</p></div><button type="button" class="btn-close" id="rmClose">Close</button></div>' +
      '<span class="rm-bar rm-bar-big" aria-hidden="true"><i style="width:' + Math.round(100 * c.done / c.total) + '%"></i></span>' +
      (t.quiz ? '<a class="panel rm-quiz" href="' + root + t.quiz + '"><span><b>Take the ' + esc(t.name) + ' quiz</b><span>' + t.quizN + ' questions, each with the answer</span></span><span aria-hidden="true">→</span></a>' : "") +
      (pre.length ? '<h3 class="rm-sub">Learn first</h3><div class="rm-pre">' + pre.map(function (p) {
        var pc = count(p); return '<button type="button" class="panel rm-pre-card" data-topic="' + p + '"><b>' + esc(D.topics[p].name) + "</b><span>" + pc.done + " / " + pc.total + " done</span></button>";
      }).join("") + "</div>" : "") +
      '<h3 class="rm-sub">Lessons</h3><div class="rm-table-wrap"><table class="rm-table"><thead><tr><th><span class="sr">Status</span></th><th>Lesson</th><th>Type</th><th>Time</th></tr></thead><tbody>' + rows + "</tbody></table></div>";
    drawer.className = "rm-drawer t-" + t.track;
    drawer.hidden = false; back.hidden = false;
    document.body.classList.add("rm-open");
    document.getElementById("rmClose").addEventListener("click", closeTopic);
    drawer.querySelectorAll(".rm-pre-card").forEach(function (b) { b.addEventListener("click", function () { openTopic(b.dataset.topic); }); });
    drawer.scrollTop = 0;
    document.getElementById("rmClose").focus();
  }
  function closeTopic() {
    drawer.hidden = true; back.hidden = true;
    document.body.classList.remove("rm-open");
    if (lastNode && document.contains(lastNode)) lastNode.focus();
  }
  back.addEventListener("click", closeTopic);
  document.addEventListener("keydown", function (e) { if (e.key === "Escape" && !drawer.hidden) closeTopic(); });

  function setRole(id, push) {
    if(!drawer.hidden) closeTopic();
    includeOptional=false;
    role = roleById(id) || D.roles[0];
    tabs.forEach(function (t) {
      var on = t.dataset.role === role.id;
      t.setAttribute("aria-selected", on); t.tabIndex = on ? 0 : -1;
    });
    graph.setAttribute("aria-labelledby", "tab-" + role.id);
    write("dws.role", role.id);
    if (push) history.replaceState(null, "", "#" + role.id);
    drawGraph(); drawSummary();
  }
  tabs.forEach(function (t, i) {
    t.addEventListener("click", function () { setRole(t.dataset.role, true); });
    t.addEventListener("keydown", function (e) {
      var k = e.key === "ArrowRight" ? 1 : e.key === "ArrowLeft" ? -1 : 0;
      if (!k) return;
      var n = tabs[(i + k + tabs.length) % tabs.length]; n.focus(); setRole(n.dataset.role, true);
    });
  });
  window.addEventListener("hashchange", function () {
    const id=location.hash.slice(1);
    if (roleById(id)) setRole(id,false);
  });
  setRole(roleById(location.hash.slice(1)) ? location.hash.slice(1) : read("dws.role", D.roles[0].id), false);
})();
