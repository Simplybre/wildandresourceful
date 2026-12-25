/* Free browser-only planners. No network requests. Only the return tracker saves, and only in this browser. */
(() => {
  const tool = document.querySelector('[data-tool]');
  if (!tool) return;
  tool.querySelector('[data-print]').addEventListener('click', () => window.print());
  if (tool.dataset.tool === 'campground') {
    const extras = document.getElementById('packing-extras');
    const input = document.getElementById('packing-extra');
    const update = () => {
      const all = tool.querySelectorAll('input[type=checkbox]');
      const packed = tool.querySelectorAll('input[type=checkbox]:checked').length;
      document.getElementById('packing-progress').textContent = `${packed} of ${all.length} items packed`;
    };
    const add = () => {
      const text = input.value.trim();
      if (!text) { input.focus(); return; }
      const row = document.createElement('div'); row.className = 'packing-extra-row';
      const label = document.createElement('label');
      const checkbox = document.createElement('input'); checkbox.type = 'checkbox';
      label.append(checkbox, document.createTextNode(text));
      const remove = document.createElement('button'); remove.type = 'button'; remove.className = 'remove-row';
      remove.textContent = 'Remove'; remove.setAttribute('aria-label', `Remove ${text}`);
      remove.addEventListener('click', () => { row.remove(); update(); input.focus(); });
      row.append(label, remove); extras.append(row); input.value = ''; input.focus(); update();
    };
    tool.addEventListener('change', update);
    document.getElementById('add-packing-extra').addEventListener('click', add);
    input.addEventListener('keydown', event => { if (event.key === 'Enter') { event.preventDefault(); add(); } });
    tool.querySelector('[data-reset]').addEventListener('click', () => {
      if (!confirm('Clear your checkmarks and extra items? Print first if you want to keep a copy.')) return;
      tool.querySelectorAll('input[type=checkbox]').forEach(c => { c.checked = false; });
      extras.replaceChildren(); input.value = ''; update();
    });
    update();
  }
  if (tool.dataset.tool === 'returns') {
    // Holiday 2026 windows from each store's policy page, checked 2026-12-25.
    const RULES = [
      ['Target: electronics or entertainment', '2026-11-01', '2026-12-24', '2027-01-24'],
      ['Target: Apple, Beats, unlocked or prepaid phone', '2026-11-01', '2026-12-24', '2027-01-08'],
      ['Target: most Target Plus items', '2026-11-01', '2026-12-24', '2027-01-24'],
      ['Best Buy: most items', '2026-10-30', '2026-12-31', '2027-01-15'],
      ['Amazon: most items', '2026-11-01', '2026-12-31', '2027-01-31'],
      ['Amazon: Apple product', '2026-11-01', '2026-12-31', '2027-01-15'],
      ['Walmart: most items', '2026-10-01', '2026-12-31', '2027-01-31'],
      ['Kohl’s: store merchandise', '2026-10-04', '2026-12-30', '2027-01-31'],
      ['Sephora at Kohl’s', '2026-10-30', '2026-12-30', '2027-01-31'],
      ['Another store or item', '', '', '']
    ];
    const KEY = 'wr-return-tracker';
    const $ = id => document.getElementById(id);
    const form = $('return-form'), field = form.elements;
    const money = n => n.toLocaleString('en-US', {style: 'currency', currency: 'USD'});
    const asDate = v => { const [y, m, d] = v.split('-').map(Number); return new Date(y, m - 1, d); };
    const pretty = v => asDate(v).toLocaleDateString('en-US', {month: 'short', day: 'numeric'});
    const daysLeft = v => { const t = new Date(); return Math.round((asDate(v) - new Date(t.getFullYear(), t.getMonth(), t.getDate())) / 864e5); };
    const real = v => /^\d{4}-\d{2}-\d{2}$/.test(v);
    let items = [];
    try {
      const saved = JSON.parse(localStorage.getItem(KEY) || '[]');
      if (Array.isArray(saved)) items = saved.filter(x => x && typeof x.item === 'string' && real(x.due));
    } catch { items = []; }
    const save = () => { try { localStorage.setItem(KEY, JSON.stringify(items)); } catch { /* list still works for this visit */ } };
    RULES.forEach((rule, i) => field.rule.add(new Option(rule[0], i)));
    const fillDue = () => {
      const [, from, to, by] = RULES[field.rule.value];
      const bought = field.bought.value;
      if (!bought) { $('return-hint').textContent = ''; return; }
      const match = by && bought >= from && bought <= to;
      field.due.value = match ? by : '';
      $('return-hint').textContent = match ? `Return by ${pretty(by)}. Change it if your receipt says something else.` : 'No holiday date for this one. Type the return date from your receipt.';
    };
    field.rule.addEventListener('change', fillDue);
    field.bought.addEventListener('change', fillDue);
    const button = (text, label, run) => {
      const b = document.createElement('button'); b.type = 'button'; b.className = 'remove-row';
      b.textContent = text; b.setAttribute('aria-label', label); b.addEventListener('click', run); return b;
    };
    const draw = () => {
      items.sort((a, b) => a.done - b.done || a.due.localeCompare(b.due));
      $('return-list').replaceChildren(...items.map(entry => {
        const left = daysLeft(entry.due);
        const row = document.createElement('li');
        row.className = entry.done ? 'is-done' : left < 0 ? 'is-late' : left <= 7 ? 'is-soon' : '';
        const when = document.createElement('p'); when.className = 'return-when';
        const big = document.createElement('b'); big.textContent = pretty(entry.due);
        const note = document.createElement('span');
        note.textContent = entry.done ? 'Returned' : left < 0 ? 'Date passed' : left === 0 ? 'Last day' : left === 1 ? '1 day left' : `${left} days left`;
        when.append(big, note);
        const what = document.createElement('p'); what.className = 'return-what';
        const name = document.createElement('b'); name.textContent = entry.item;
        const store = document.createElement('span'); store.textContent = [entry.store, entry.price ? money(entry.price) : ''].filter(Boolean).join(' · ');
        what.append(name, store);
        const acts = document.createElement('div'); acts.className = 'return-acts';
        acts.append(
          button(entry.done ? 'Undo' : 'Returned it', `${entry.done ? 'Undo returned' : 'Mark returned'}: ${entry.item}`, () => { entry.done = !entry.done; save(); draw(); }),
          button('Remove', `Remove ${entry.item}`, () => { items = items.filter(x => x !== entry); save(); draw(); field.thing.focus(); }));
        row.append(when, what, acts); return row;
      }));
      const open = items.filter(x => !x.done);
      const next = open.find(x => daysLeft(x.due) >= 0);
      $('return-money').textContent = money(open.filter(x => daysLeft(x.due) >= 0).reduce((sum, x) => sum + (x.price || 0), 0));
      $('return-next').textContent = next ? pretty(next.due) : 'None';
      $('return-empty').hidden = items.length > 0;
    };
    form.addEventListener('submit', event => {
      event.preventDefault();
      const item = field.thing.value.trim();
      const problem = !item ? ['thing', 'Tell the tracker what the item is.'] : !field.bought.value ? ['bought', 'Add the date it was bought.'] : !field.due.value ? ['due', 'Add the return date from your receipt.'] : field.due.value < field.bought.value ? ['due', 'The return date is before the day it was bought.'] : !field.price.validity.valid ? ['price', 'Use a price from $0 to $100,000, with no more than two decimals.'] : null;
      $('return-error').textContent = problem ? problem[1] : '';
      if (problem) { field[problem[0]].focus(); return; }
      items.push({item, store: RULES[field.rule.value][0], due: field.due.value, price: Number(field.price.value || 0), done: false});
      const keep = field.rule.value; form.reset(); field.rule.value = keep; $('return-hint').textContent = '';
      save(); draw(); field.thing.focus();
    });
    tool.querySelector('[data-reset]').addEventListener('click', () => {
      if (!items.length || !confirm('Clear your whole return list?')) return;
      items = []; save(); draw();
    });
    draw();
  }
})();
