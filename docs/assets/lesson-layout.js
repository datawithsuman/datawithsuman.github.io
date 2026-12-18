(() => {
  const lesson = document.querySelector('.lesson');
  if (!lesson) return;
  // Keep the original table and header relationships when presenting rows as cards.
  lesson.querySelectorAll('.lx table.t').forEach(table => {
    const [head,...rows] = table.rows;
    if (!head || !rows.length || table.matches('[data-o]') || table.querySelector('[colspan],[rowspan],input,button')) return;
    const names = Array.from(head.cells, cell => cell.textContent.trim());
    if (!head.querySelector('th') && names.length === 2) {
      table.classList.add('read-rows');
      return;
    }
    if (!head.querySelector('th') || !rows.every(row => row.cells.length === names.length)) return;
    table.classList.add('read-rows');
    head.classList.add('read-head');
    rows.forEach(row => Array.from(row.cells).forEach((cell,i) => {
      if (names[i]) cell.dataset.column = names[i];
    }));
  });
  const notes = new Map();
  const observer = new ResizeObserver(entries => {
    for (const {target} of entries) {
      const wide = target.clientWidth && target.scrollWidth > target.clientWidth + 2;
      notes.get(target).hidden = !wide;
      if (wide) target.tabIndex = 0;
      else target.removeAttribute('tabindex');
    }
  });
  function track(el) {
    if (notes.has(el)) return;
    const note = document.createElement('small');
    note.className = 'pan-note';
    note.hidden = true;
    note.textContent = 'Scroll sideways to see the full ' + (el.matches('.tw') ? 'table' : 'diagram') + ' →';
    (el.closest('.reader .stage') || el).before(note);
    notes.set(el,note);
    observer.observe(el);
  }
  lesson.querySelectorAll('.lx .tw,.lx .scroll').forEach(track);
  lesson.querySelectorAll('.eq[data-tex]').forEach(eq => {
    function ready() {
      const mj = eq.querySelector('mjx-container');
      if (!mj) return false;
      const expand = document.createElement('button');
      expand.className = 'expand-math';
      expand.type = 'button';
      expand.textContent = 'Enlarge equation';
      expand.setAttribute('aria-haspopup','dialog');
      expand.onclick = () => {
        const dialog = document.createElement('dialog');
        dialog.className = 'math-view';
        dialog.setAttribute('aria-label','Enlarged equation');
        dialog.innerHTML = '<button type="button">Close</button><div class="math-scroll" tabindex="0" role="region" aria-label="Equation"></div><small>Scroll sideways to read the full equation →</small>';
        const region = dialog.querySelector('.math-scroll');
        region.append(MathJax.tex2svg(eq.dataset.tex,{display:true}));
        dialog.querySelector('button').onclick = () => dialog.close();
        dialog.onclose = () => dialog.remove();
        document.body.append(dialog);
        dialog.showModal();
        dialog.querySelector('small').hidden = region.scrollWidth <= region.clientWidth;
        region.focus();
      };
      eq.closest('.stage').after(expand);
      return true;
    }
    if (!ready()) {
      const watcher = new MutationObserver(() => { if (ready()) watcher.disconnect(); });
      watcher.observe(eq,{childList:true});
    }
  });
  const compact = matchMedia('(max-width: 820px)');
  compact.addEventListener('change', () => {
    const contents = document.querySelector('.contents-box');
    if (contents) contents.open = !compact.matches;
  });
})();
