// Search over sites, places on the site and the glossary, with a guess when a word is misspelled.
import { db, CATS, glossary, fold, folded } from './data.js';
import { icon } from './icons.js';
import { fav, mark, esc, plural, tidy } from './ui.js';
import { store } from './store.js';

const PLACES = [['Saved', 'saved', 'bookmark', 'bookmarks folders stash'], ['Recently opened', 'recent', 'clock', 'history visited'], ['Starter kits', 'kits', 'list', 'guides lists'], ['Glossary', 'glossary', 'book', 'words terms meaning'], ['All sites', 'all', 'grid', 'everything browse'], ['About Parchive', 'about', 'info', 'privacy help']];
export function search(text, limit = 7) {
  const words = fold(text).trim().split(/\s+/).filter(Boolean); if (!words.length) return { words, sites: [], places: [], terms: [], total: 0 };
  let hits = rank(words), guess = '';
  if (!hits.length) { const w = words.map(near); if (w.every(Boolean) && w.some((x, i) => x !== words[i])) { hits = rank(w); if (hits.length) guess = w.join(' '); } }
  const has = t => words.every(w => fold(t).includes(w));
  return {
    words: guess ? guess.split(' ') : words, guess, total: hits.length, sites: hits.slice(0, limit), all: hits,
    places: [...CATS.filter(c => has(c.label + ' ' + c.id)).map(c => ({ name: c.label, go: c.id, cat: c.id, note: plural(new Set(db.sites.filter(s => s.cat === c.id).map(s => s.key)).size, 'site') })), ...PLACES.filter(p => has(p[0] + ' ' + p[3])).map(p => ({ name: p[0], go: p[1], icon: p[2], note: '' }))].slice(0, 3),
    terms: folded((db.terms || []).filter(t => words.every(w => t.low.includes(w)))).slice(0, 2).map(v => v[0]),
  };
}
function rank(words) {
  const out = [], q = words.join(' ');
  for (const s of db.sites) {
    if (!words.every(w => s.hay.includes(w))) continue;
    let n = s.low === q ? 100 : s.low.startsWith(q) ? 60 : new RegExp('(^|[^a-z0-9])' + words[0].replace(/[^a-z0-9]/g, '\\$&')).test(s.low) ? 40 : s.low.includes(words[0]) ? 24 : s.host.includes(words[0]) ? 14 : 0;
    if (store.has(s.key)) n += 9; const o = store.opened(s.key); if (o) n += Math.min(6, o.n * 2); out.push([n - s.i / 1000, s]);
  }
  const seen = new Set(); return out.sort((a, b) => b[0] - a[0]).map(x => x[1]).filter(s => !seen.has(s.key) && seen.add(s.key));
}
let vocab;
function near(w) {                                         // the closest word used anywhere in the list, one or two slips away
  if (w.length < 4) return db.sites.some(s => s.hay.includes(w)) ? w : '';
  if (!vocab) { vocab = new Map(); for (const s of db.sites) for (const t of s.hay.split(/[^a-z0-9]+/)) if (t.length > 3) vocab.set(t, (vocab.get(t) || 0) + 1); }
  if (vocab.has(w)) return w; let best = '', bd = w.length > 6 ? 3 : 2, bn = 0;
  for (const [t, n] of vocab) { if (Math.abs(t.length - w.length) > 2 || t[0] !== w[0] && t[1] !== w[1]) continue; const d = slips(w, t, bd); if (d < bd || d === bd && best && n > bn) { best = t; bd = d; bn = n; } }
  return best;
}
function slips(a, b, max) {
  let p = [], c = Array.from({ length: b.length + 1 }, (_, i) => i), pp;
  for (let i = 1; i <= a.length; i++) { pp = p; p = c; c = [i]; let low = i; for (let j = 1; j <= b.length; j++) { c[j] = Math.min(p[j] + 1, c[j - 1] + 1, p[j - 1] + (a[i - 1] !== b[j - 1])); if (i > 1 && j > 1 && a[i - 1] === b[j - 2] && a[i - 2] === b[j - 1]) c[j] = Math.min(c[j], pp[j - 2] + 1); low = Math.min(low, c[j]); } if (low > max) return 99; }
  return c[b.length];
}

// Turns a text field and an empty box under it into a search with arrow keys.
let uid = 0;
export function searchBox(input, panel, { go, open, suggest = false }) {
  const id = 'r' + ++uid; let items = [], at = -1; panel.id = id;
  Object.entries({ role: 'combobox', 'aria-controls': id, 'aria-expanded': 'false', 'aria-autocomplete': 'list', autocomplete: 'off', spellcheck: 'false', enterkeyhint: 'search' }).forEach(([k, v]) => input.setAttribute(k, v));
  panel.setAttribute('role', 'listbox'); panel.setAttribute('aria-label', 'Search results');
  const opt = (kind, i, body, href) => `<a class="opt ${kind}" role="option" id="${id}-${i}" tabindex="-1" aria-selected="false" ${href.startsWith('#') ? '' : 'target="_blank" rel="noopener noreferrer"'} href="${esc(href)}">${body}</a>`;
  function draw() {
    const r = search(input.value), W = r.words; items = []; at = -1; let o = '';
    if (!W.length) {                                       // nothing typed yet: the last sites opened here, or the topics
      if (!suggest) { panel.innerHTML = ''; return done(false); }
      const last5 = store.recent.slice(0, 5); o = `<p class="note">${last5.length ? 'Recently opened' : 'Topics'}</p>`;
      for (const x of last5) { items.push({ site: x }); o += opt('s', items.length - 1, `${fav(x)}<span class="tx"><b>${esc(x.name)}</b></span>`, x.link); }
      if (!last5.length) for (const c of CATS) { items.push({ go: c.id }); o += opt('p', items.length - 1, `<span class="fav rel"><img src="art/topics/${c.id}.webp" alt="" width="36" height="36"></span><span class="tx"><b>${esc(c.label)}</b></span>`, '#' + c.id); }
      panel.innerHTML = o; return done(true);
    }
    if (r.guess) o += `<p class="note">No results for \u201c${esc(input.value.trim())}\u201d. Showing results for <b>${esc(r.guess)}</b>.</p>`;
    for (const p of r.places) { items.push({ go: p.go }); o += opt('p', items.length - 1, `<span class="fav rel">${p.cat ? `<img src="art/topics/${p.cat}.webp" alt="" width="36" height="36">` : icon(p.icon)}</span><span class="tx"><b>${mark(p.name, W)}</b><small>${p.note || 'Page'}</small></span>`, '#' + p.go); }
    for (const s of r.sites) { items.push({ site: s }); o += opt('s', items.length - 1, `${fav(s)}<span class="tx"><b>${mark(s.name, W)}</b><small>${esc(CATS.find(c => c.id === s.cat)?.label || '')}${s.sub ? ': ' + mark(tidy(s.sub), W) : ''}</small></span>${store.has(s.key) ? icon('bookmark', 'on') : ''}`, s.link); }
    for (const t of r.terms) { items.push({ go: 'glossary', term: t }); o += opt('t', items.length - 1, `<span class="fav rel">${icon('book')}</span><span class="tx"><b>${mark(t.term, W)}</b><small>Glossary: ${esc(t.def)}</small></span>`, '#glossary'); }
    if (r.total > r.sites.length) { items.push({ go: 'all', q: r.words.join(' ') }); o += opt('m', items.length - 1, `See all ${r.total} results`, '#all'); }
    panel.innerHTML = o || `<p class="none"><b>No results.</b> Try a shorter word, or search by what the site does.</p>`;
    done(true);
  }
  function done(show) { panel.hidden = !show; input.setAttribute('aria-expanded', String(show && items.length > 0)); input.removeAttribute('aria-activedescendant'); }
  const move = d => { if (!items.length) return; at = (at + d + items.length + (at < 0 && d < 0 ? 1 : 0)) % items.length; panel.querySelectorAll('.opt').forEach((e, i) => { const on = i === at; e.setAttribute('aria-selected', on); if (on) { input.setAttribute('aria-activedescendant', e.id); e.scrollIntoView({ block: 'nearest' }); } }); };
  const choose = (i, ev) => { const it = items[i]; if (!it) return; if (it.site) { open(it.site); return; } ev?.preventDefault(); go(it.go, it); };
  input.addEventListener('input', draw); input.addEventListener('focus', () => { glossary(); draw(); });
  input.addEventListener('keydown', e => {
    if (e.key === 'ArrowDown' || e.key === 'ArrowUp') { e.preventDefault(); move(e.key === 'ArrowDown' ? 1 : -1); }
    else if (e.key === 'Enter' && !e.isComposing) { e.preventDefault(); if (at < 0 && !input.value.trim()) return; const i = at < 0 ? 0 : at; if (i >= 0) panel.querySelectorAll('.opt')[i].click(); }
    else if (e.key === 'Escape' && input.value) { e.preventDefault(); e.stopPropagation(); input.value = ''; draw(); }
  });
  panel.addEventListener('mousedown', e => e.preventDefault());
  panel.addEventListener('click', e => { const a = e.target.closest('.opt'); if (a) choose(+a.id.split('-')[1], e); });
  return { draw, clear() { input.value = ''; draw(); }, hide() { panel.hidden = true; input.setAttribute('aria-expanded', 'false'); } };
}
