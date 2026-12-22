// The front door: which page to show, and what every press does.
import './js/icons.js';
import { icon } from './js/icons.js';
import { db, load, catOf, CATS, groupName, similar, ofTheDay } from './js/data.js';
import { store, bookmarksHtml, packFolder, unpackFolder } from './js/store.js';
import { $, esc, html, fav, row, find, toast as say, seat, copy, saveFile, calm, inPreview, plural } from './js/ui.js';
import { search, searchBox } from './js/search.js';
import * as page from './js/pages.js';
import { stage } from './js/stage.js';
import { caret } from './js/guard.js';
import { NAME, SAYS } from './js/mascots.js';

const view = $('#view'), body = document.body, dlg = { find: $('#find'), sheet: $('#sheet'), fetch: $('#fetch'), ask: $('#ask') };
const ui = { folder: null, order: 'mine', arrange: false, find: '', term: null, shared: null };
let at = { page: 'home', id: '' };

/* ---------- mascots ---------- */
const gate = stage($('#gateScene'), NAME, { eager: true }); let den = null, courier = null;
const later = f => ('requestIdleCallback' in window ? requestIdleCallback(f, { timeout: 2500 }) : setTimeout(f, 600));
addEventListener('load', () => later(() => { if (!navigator.connection?.saveData) gate.ready(); }));
addEventListener('pointermove', e => { if (e.pointerType !== 'mouse') return; if (document.activeElement !== q) gate.look(e.clientX, e.clientY); den?.look(e.clientX, e.clientY); }, { passive: true });
addEventListener('pointerdown', e => { if (e.pointerType !== 'mouse') { gate.look(e.clientX, e.clientY); den?.look(e.clientX, e.clientY); } }, { passive: true });

/* ---------- pages ---------- */
function where() {
  let h = location.hash.slice(1); try { h = decodeURIComponent(h); } catch { h = ''; }
  if (!h || h === 'home' || h === 'view') return { page: 'home', id: '' };
  if (catOf[h]) return { page: 'cat', id: h };
  if (h.startsWith('kit-')) return { page: 'kits', id: h.slice(4) };
  if (h.startsWith('shared-')) { const p = unpackFolder(h.slice(7)); if (p) { ui.shared = p; return { page: 'shared', id: h }; } }
  if (['all', 'stash', 'recent', 'kits', 'glossary'].includes(h)) return { page: h, id: '' };
  return { page: 'home', id: '' };
}
const names = { home: 'Parchive', all: 'Everything', stash: 'Your stash', recent: 'Recently opened', kits: 'Starter kits', glossary: 'Glossary', shared: 'Shared folder' };
async function draw() {
  const p = at.page; body.dataset.page = p; if (p !== 'stash') den = null;
  view.innerHTML = p === 'home' ? page.home() : p === 'cat' ? page.category(at.id) : p === 'all' ? page.all(ui.find) : p === 'stash' ? page.stash(ui.folder, ui.order, ui.arrange) : p === 'recent' ? page.recent() : p === 'kits' ? page.kits(at.id) : p === 'shared' ? page.shared(ui.shared) : '';
  if (p === 'glossary') view.innerHTML = await page.words();
  const s = $('[data-act=sort]', view); if (s) s.value = store.sort;
  if (p === 'stash') { den = stage($('#stashScene'), NAME); den.ready(); }
  if (p === 'home') torch($('#wall'));
  const shelf = $('.shelf', view), on = shelf && $('.on', shelf); if (on) shelf.scrollLeft = on.offsetLeft - (shelf.clientWidth - on.offsetWidth) / 2;
  if (ui.term) { const t = $(`[data-t="${ui.term.i}"]`, view); ui.term = null; if (t) { t.scrollIntoView({ block: 'center' }); t.classList.add('lit'); } }
  document.title = p === 'cat' ? `${catOf[at.id].label} | Parchive` : p === 'home' ? 'Parchive' : `${names[p]} | Parchive`;
  const nav = p === 'cat' ? 'all' : p; document.querySelectorAll('.bar nav a, .dock a').forEach(a => a.getAttribute('href') === '#' + nav ? a.setAttribute('aria-current', 'page') : a.removeAttribute('aria-current'));
  counts();
}
async function go(first) {
  const next = where(), same = next.page === at.page && next.id === at.id; if (same && !first) { if (next.page !== 'all') return; }
  if (next.page !== 'all') ui.find = ''; const from = at; at = next; ui.arrange = false;
  const swap = async () => { await draw(); if (!first && !ui.keep) scrollTo(0, 0); };
  if (!first && document.startViewTransition && !calm.matches) {
    const pair = next.page === 'cat' && next.id || from.page === 'cat' && from.id, tag = () => { const n = pair && [...view.querySelectorAll(`.niche[data-cat="${pair}"]`)][0]; if (n) n.style.viewTransitionName = 'relic'; };
    tag(); const t = document.startViewTransition(async () => { await swap(); tag(); }); t.finished.finally(() => view.querySelectorAll('.niche').forEach(n => { n.style.viewTransitionName = ''; })); await t.updateCallbackDone;
  } else await swap();
  if (!first) view.focus({ preventScroll: true });
}
addEventListener('hashchange', () => { for (const d of Object.values(dlg)) if (d.open) d.close(); go(); });
const nav = (hash, o = {}) => { for (const d of Object.values(dlg)) if (d.open) d.close(); if (o.q != null) ui.find = o.q; if (o.term) ui.term = o.term; if (location.hash === '#' + hash) { at = { page: '', id: '' }; go(); } else location.hash = hash; };
function counts() { const n = store.saved.length; document.querySelectorAll('[data-n]').forEach(e => { e.textContent = n || ''; e.hidden = !n; }); }

// Redraw only what a change touches, so the page never jumps.
store.on(() => {
  counts(); if (at.page === 'stash') { if (ui.folder && !store.folder(ui.folder)) ui.folder = null; refreshStash(); return; }
  view.querySelectorAll('.save').forEach(b => { const k = b.closest('[data-key]').dataset.key, on = store.has(k); if (b.getAttribute('aria-pressed') !== String(on)) { b.setAttribute('aria-pressed', on); b.setAttribute('aria-label', b.getAttribute('aria-label').replace(/^(Save|Remove)/, on ? 'Remove' : 'Save')); } });
  if (at.page === 'kits') { const y = scrollY; view.innerHTML = page.kits(at.id); scrollTo(0, y); } if (at.page === 'recent') { const y = scrollY; view.innerHTML = page.recent(); scrollTo(0, y); }
});
function refreshStash() {                                   // keep the scene running, swap the rest
  const t = html(`<div>${page.stash(ui.folder, ui.order, ui.arrange)}</div>`), old = $('.den', view), y = scrollY, focus = document.activeElement?.dataset?.act && [document.activeElement.dataset.act, document.activeElement.dataset.d, document.activeElement.closest('[data-key]')?.dataset.key];
  if (!old) return draw(); $('.den p', view).textContent = $('.den p', t).textContent; while (old.nextSibling) old.nextSibling.remove(); $('.den', t).remove(); view.append(...t.childNodes); scrollTo(0, y);
  if (focus?.[2]) view.querySelector(`[data-key="${CSS.escape(focus[2])}"] [data-act="${focus[0]}"]${focus[1] ? `[data-d="${focus[1]}"]` : ''}`)?.focus({ preventScroll: true });
}

/* ---------- the wall: your pointer is a torch ---------- */
function torch(wall) {
  if (!wall) return; const cells = [...wall.querySelectorAll('.niche')];
  if (matchMedia('(hover:hover)').matches) {
    let x = 0, y = 0, raf = 0; const paint = () => { raf = 0; for (const c of cells) { const r = c.getBoundingClientRect(); c.style.setProperty('--x', x - r.left + 'px'); c.style.setProperty('--y', y - r.top + 'px'); } };
    wall.addEventListener('pointermove', e => { x = e.clientX; y = e.clientY; wall.classList.add('held'); raf ||= requestAnimationFrame(paint); }, { passive: true });
    wall.addEventListener('pointerleave', () => wall.classList.remove('held'));
  } else {                                                 // on a phone the light follows your scrolling
    const seen = new IntersectionObserver(es => es.forEach(e => e.target.classList.toggle('near', e.isIntersecting)), { rootMargin: '-34% 0px -38% 0px' }); cells.forEach(c => seen.observe(c));
  }
}

/* ---------- search ---------- */
const q = $('#q'), fq = $('#fq'), opened = s => store.visit(s);
const react = who => (r, text) => { if (!who) return; who.puzzled(!!text && !r.total && !r.places.length && !r.terms.length); if (document.activeElement === q) who.look(...caret(q)); };
const gateBox = searchBox(q, $('#qr'), { go: (h, it) => { gateBox.clear(); q.blur(); nav(h, { q: it.q, term: it.term }); }, open: opened, onresult: react(gate) });
const findBox = searchBox(fq, $('#fr'), { go: (h, it) => { findBox.clear(); nav(h, { q: it.q, term: it.term }); }, open: opened, empty: () => store.recent.slice(0, 5) });
q.addEventListener('focus', () => { gate.ready(); gate.look(...caret(q)); }); q.addEventListener('input', () => gate.nod()); q.addEventListener('blur', () => { gate.look(null); setTimeout(() => { if (document.activeElement !== q) gateBox.hide(); }, 120); });
for (const e of ['keyup', 'click']) q.addEventListener(e, () => gate.look(...caret(q)));
function openFind() { dlg.find.showModal(); findBox.draw(); fq.focus(); fq.select(); }

/* ---------- fetch me a site ---------- */
const had = []; let hunting = 0;
$('#from').innerHTML = `<option value="">anywhere</option>${CATS.map(c => `<option value="${c.id}">${esc(c.label)}</option>`).join('')}`;
async function openFetch(from = '') {
  $('#fth').textContent = SAYS.fetch; $('#from').value = from; $('#caught').innerHTML = ''; dlg.fetch.showModal();
  courier ||= stage($('#fetchScene'), NAME); await Promise.race([courier.ready(), new Promise(r => setTimeout(r, 1200))]); hunt();
}
async function hunt() {
  const me = ++hunting, from = $('#from').value; let pool = db.picks.filter(s => !from || s.cat === from); const fresh = pool.filter(s => !had.includes(s.key) && !store.opened(s.key)); if (fresh.length) pool = fresh; else pool = pool.filter(s => s.key !== had.at(-1));
  const s = pool[Math.random() * pool.length | 0]; if (!s) return; had.push(s.key); if (had.length > 120) had.shift();
  $('#caught').innerHTML = ''; await courier.call(); if (me !== hunting || !dlg.fetch.open) return;
  dlg.fetch.classList.remove('flash'); void dlg.fetch.offsetWidth; dlg.fetch.classList.add('flash');
  $('#caught').innerHTML = `<div class="catch" data-key="${esc(s.key)}">${fav(s, 'big')}<div><h3>${esc(s.name)}</h3><p>${esc([catOf[s.cat].label, groupName(s)].join(', '))}</p><p class="d">${esc((s.sub || s.host).replace(/\s•\s/g, ', '))}</p></div><div class="acts"><a class="btn hot" href="${esc(s.link)}" target="_blank" rel="noopener noreferrer">Open it</a><button class="btn" type="button" data-act="save">${icon('ribbon', store.has(s.key) ? 'on' : '')}<span>${store.has(s.key) ? 'Saved' : 'Save it'}</span></button></div></div>`;
}
$('#from').onchange = hunt;

/* ---------- one site, up close ---------- */
function openSheet(k) {
  const s = find(k), full = db.byKey.get(k) || s, it = store.item(k); if (!s) return; const seen = store.opened(k), like = full.group ? similar(full) : [];
  dlg.sheet.innerHTML = `<div data-key="${esc(k)}"><button class="ib shut" type="button" data-act="shut" aria-label="Close">${icon('close')}</button>
    <div class="who">${fav(s, 'big')}<div><h2 id="shn">${esc(s.name)}</h2><p>${esc(full.host || k)}</p></div></div>
    ${full.sub ? `<p class="d">${esc(full.sub.replace(/\s•\s/g, ', '))}</p>` : ''}
    <div class="acts"><a class="btn hot" href="${esc(s.link)}" target="_blank" rel="noopener noreferrer">Open</a><button class="btn" type="button" data-act="save">${icon('ribbon', it ? 'on' : '')}<span>${it ? 'Saved' : 'Save'}</span></button><button class="ib line" type="button" data-act="copylink" aria-label="Copy the link">${icon('copy')}</button>${navigator.share && !inPreview ? `<button class="ib line" type="button" data-act="share" aria-label="Share">${icon('share')}</button>` : ''}</div>
    ${it ? `<div class="keep"><label>Folder<select data-act="tofolder"><option value="">Loose</option>${store.folders.map(f => `<option value="${f.id}"${f.id === it.folder ? ' selected' : ''}>${esc(f.name)}</option>`).join('')}<option value="+">New folder…</option></select></label><label>Note to yourself<textarea data-act="note" rows="2" maxlength="400" placeholder="Why you kept it">${esc(it.note)}</textarea></label></div>` : ''}
    <dl class="facts">${catOf[full.cat] ? `<div><dt>Shelf</dt><dd><a href="#${full.cat}">${esc(catOf[full.cat].label)}</a>${full.group ? `, ${esc(groupName(full))}` : ''}</dd></div>` : ''}${seen ? `<div><dt>Opened</dt><dd>${plural(seen.n, 'time')} from here</dd></div>` : ''}${full.tags?.length ? `<div><dt>Tagged</dt><dd>${[...new Set(full.tags)].slice(0, 8).map(t => `<button class="link" type="button" data-act="tag">${esc(t)}</button>`).join(' ')}</dd></div>` : ''}</dl>
    ${like.length ? `<h3>On the same shelf</h3><ul class="sites">${like.map(x => row(x)).join('')}</ul>` : ''}</div>`;
  if (!dlg.sheet.open) dlg.sheet.showModal(); dlg.sheet.scrollTop = 0; seat();
}

/* ---------- small questions ---------- */
function ask({ title, text = '', field, value = '', ok = 'Save', body: extra = '' }) {
  return new Promise(done => {
    dlg.ask.innerHTML = `<form method="dialog"><h2 id="askt">${esc(title)}</h2>${text ? `<p>${esc(text)}</p>` : ''}${field ? `<label>${esc(field)}<input name="v" maxlength="40" value="${esc(value)}" autocomplete="off" required></label>` : ''}${extra}<div class="acts">${ok ? `<button class="btn hot" value="ok">${esc(ok)}</button>` : ''}<button class="btn" type="button" data-act="shut">${ok ? 'Cancel' : 'Close'}</button></div></form>`;
    dlg.ask.returnValue = ''; dlg.ask.onclose = () => done(dlg.ask.returnValue === 'ok' ? $('input[name=v]', dlg.ask)?.value.trim() || true : null); dlg.ask.showModal(); $('input[name=v]', dlg.ask)?.select();
  });
}
const newFolder = () => ask({ title: 'New folder', field: 'Name', ok: 'Make it' }).then(n => n && store.addFolder(n));
function shareText(name, items) { return `${name}\n` + items.map(s => `${s.name}: ${s.link}`).join('\n'); }

function toggle(k) {                                    // the card in the fetch window already says Saved, and a message there would cover the raven
  const toast = dlg.fetch.open ? () => {} : say;
  if (store.has(k)) { const undo = store.drop(k); toast(`Took ${find(k)?.name || 'it'} out of your stash`, undo); return false; }
  const s = find(k); store.save(s, at.page === 'stash' && ui.folder || ''); toast(`${s.name} is in your stash`); return true;
}

/* ---------- every press ---------- */
const act = {
  reload: () => location.reload(), find: openFind, fetch: b => openFetch(b.dataset.from), again: hunt,
  shut: b => b.closest('dialog').close(),
  more: b => openSheet(b.closest('[data-key]').dataset.key),
  save(b) { const k = b.closest('[data-key]').dataset.key, on = toggle(k), t = $('span', b); if (b.closest('#sheet')) { const top = dlg.sheet.scrollTop; openSheet(k); dlg.sheet.scrollTop = top; } else if (t) { t.textContent = on ? 'Saved' : 'Save it'; $('.i', b).classList.toggle('on', on); } if (!b.isConnected) return; b.classList.remove('pop'); void b.offsetWidth; b.classList.add('pop'); if (b.closest('#sheet .sites')) { b.setAttribute('aria-pressed', on); } },
  belt(b) { const p = b.getAttribute('aria-pressed') !== 'true'; b.setAttribute('aria-pressed', p); b.setAttribute('aria-label', p ? 'Start the moving strip' : 'Stop the moving strip'); b.closest('.strip').classList.toggle('held', p); },
  copylink: b => copy(find(b.closest('[data-key]').dataset.key).link, 'Link copied'),
  share: b => { const s = find(b.closest('[data-key]').dataset.key); navigator.share({ title: s.name, url: s.link }).catch(() => {}); },
  tag: b => nav('all', { q: b.textContent }),
  newfolder: async () => { const f = await newFolder(); if (f) { ui.folder = f.id; refreshStash(); } },
  renamefolder: async () => { const f = store.folder(ui.folder), n = await ask({ title: 'Rename folder', field: 'Name', value: f.name }); if (n) store.renameFolder(f.id, n); },
  dropfolder() { const f = store.folder(ui.folder), n = store.in(f.id).length, undo = store.dropFolder(f.id); ui.folder = null; refreshStash(); say(`Deleted ${f.name}. ${n ? 'Its sites are still in your stash.' : ''}`, undo); },
  async sharefolder() {
    const f = store.folder(ui.folder), items = store.in(f.id), known = items.filter(s => db.byKey.has(s.key)), text = shareText(f.name, items);
    if (inPreview) return copy(text, 'Copied as a list. On the real site this makes a link.');
    const url = `${location.origin}${location.pathname}#shared-${packFolder(f.name, known.map(s => s.key))}`;
    if (navigator.share) try { await navigator.share({ title: `${f.name}, a Parchive folder`, url }); return; } catch (e) { if (e.name === 'AbortError') return; } copy(url, 'Link to this folder copied');
  },
  keepshared() { const f = store.addFolder(ui.shared.name || 'Shared'), n = store.saveMany(ui.shared.keys.map(k => db.byKey.get(k)).filter(Boolean), f.id); ui.folder = f.id; say(n ? `${plural(n, 'site')} saved` : 'You already had all of these'); nav('stash'); },
  savekit(b) { const k = db.kits.find(x => x.id === b.closest('[data-kit]').dataset.kit), f = store.addFolder(k.title), n = store.saveMany(k.steps.map(x => ({ ...x.site, note: x.why })), f.id); say(n ? `${plural(n, 'site')} saved to ${k.title}` : 'You already had all of these'); },
  step: b => store.step(b.closest('[data-kit]').dataset.kit, +b.dataset.i),
  arrange() { ui.arrange = !ui.arrange; refreshStash(); }, mv: b => store.move(b.closest('[data-key]').dataset.key, +b.dataset.d),
  forget: () => say('List cleared', store.forget()),
  letter: b => $(`#g-${b.dataset.l === '#' ? '0' : b.dataset.l}`)?.scrollIntoView({ behavior: calm.matches ? 'auto' : 'smooth' }),
  backup() {
    ask({ title: 'Back up or move your stash', ok: '', text: 'Your stash is only in this browser. Take a copy before you clear it, or to carry it to another one.', body: `<div class="ways"><button class="btn" type="button" data-act="bjson">${icon('save')}Save a backup file</button><button class="btn" type="button" data-act="bhtml">${icon('book')}Save as browser bookmarks</button><button class="btn" type="button" data-act="blist">${icon('copy')}Copy as a plain list</button><label class="btn">${icon('open')}Load a backup file<input type="file" accept=".json,application/json" data-act="restore" class="vh"></label></div>` });
  },
  bjson: () => saveFile('parchive-stash.json', store.backup(), 'application/json'), bhtml: () => saveFile('parchive-bookmarks.html', bookmarksHtml(), 'text/html'), blist: () => copy(shareText('My Parchive stash', store.saved), 'List copied'),
  keys: () => ask({ title: 'Keyboard shortcuts', ok: '', body: '<dl class="keys"><div><dt><kbd>/</kbd></dt><dd>Search from anywhere</dd></div><div><dt><kbd>R</kbd></dt><dd>Fetch a random site</dd></div><div><dt><kbd>S</kbd></dt><dd>Open your stash</dd></div><div><dt><kbd>G</kbd></dt><dd>Open the glossary</dd></div><div><dt><kbd>H</kbd></dt><dd>Back to the gate</dd></div><div><dt><kbd>?</kbd></dt><dd>Show this list</dd></div><div><dt><kbd>Esc</kbd></dt><dd>Close whatever is open</dd></div></dl><label class="tog"><input type="checkbox" data-act="onekey"' + (store.onekey ? ' checked' : '') + '>Use the single key shortcuts</label>' }),
};
document.addEventListener('click', e => {
  const b = e.target.closest('[data-act]'); if (b && b.tagName === 'BUTTON') { e.preventDefault(); act[b.dataset.act]?.(b); return; }
  const a = e.target.closest('a[target=_blank]'); if (a && !a.classList.contains('opt')) { const k = a.closest('[data-key]')?.dataset.key, s = k && find(k); if (s) setTimeout(() => store.visit(s), 60); return; }
  const c = e.target.closest('.chip'); if (c) { if (c.dataset.folder != null) { ui.folder = c.dataset.folder === '*' ? null : c.dataset.folder; ui.arrange = false; refreshStash(); } else { c.parentNode.querySelectorAll('.chip').forEach(x => x.setAttribute('aria-pressed', x === c)); relist(); } return; }
  const l = e.target.closest('dialog a[href^="#"]'); if (l && l.getAttribute('href') === location.hash) l.closest('dialog').close();
});
const relist = () => { const f = $('#filter'), g = $('.chip[aria-pressed=true][data-g]', view)?.dataset.g || ''; $('#list').innerHTML = at.page === 'all' ? page.allList(f.value) : page.list(at.id, f.value, g); };
document.addEventListener('input', e => {
  const t = e.target; if (t.id === 'filter') { if (at.page === 'all') ui.find = t.value; clearTimeout(relist.t); relist.t = setTimeout(relist, 60); }
  if (t.id === 'gfilter') $('#list').innerHTML = page.wordList(t.value, $('#gcat').value);
  if (t.dataset.act === 'note') { clearTimeout(act.t); const k = t.closest('[data-key]').dataset.key, v = t.value; act.t = setTimeout(() => store.edit(k, { note: v.trim() }), 300); }
});
document.addEventListener('change', async e => {
  const t = e.target, k = t.closest('[data-key]')?.dataset.key;
  if (t.id === 'gcat') $('#list').innerHTML = page.wordList($('#gfilter').value, t.value);
  if (t.dataset.act === 'onekey') store.onekey = t.checked;
  if (t.dataset.act === 'sort') { store.setSort(t.value); relist(); }
  if (t.dataset.act === 'stashsort') { ui.order = t.value; ui.arrange = false; refreshStash(); }
  if (t.dataset.act === 'tofolder') { let id = t.value; if (id === '+') { const f = await newFolder(); id = f ? f.id : store.item(k).folder; } store.edit(k, { folder: id }); openSheet(k); if (t.value === '+' || id) say(id ? `Moved to ${store.folder(id).name}` : 'Moved out of its folder'); }
  if (t.dataset.act === 'restore' && t.files[0]) try { const n = store.restore(await t.files[0].text()); dlg.ask.close(); say(n ? `Added ${plural(n, 'site')} from the backup` : 'Everything in that file was already here'); } catch { say('That file isn\u2019t a Parchive backup'); }
});
for (const d of Object.values(dlg)) { d.addEventListener('click', e => { if (e.target === d) d.close(); }); d.addEventListener('close', seat); }
addEventListener('keydown', e => {
  if (e.defaultPrevented || e.altKey) return; const typing = e.target.matches('input,textarea,select');
  if ((e.key === 'k' && (e.metaKey || e.ctrlKey)) || (e.key === '/' && !typing && store.onekey)) { e.preventDefault(); if (Object.values(dlg).some(d => d.open)) return; if (at.page === 'home' && $('#gate').getBoundingClientRect().bottom > 260) q.focus(); else openFind(); return; }
  if (typing || !store.onekey || e.metaKey || e.ctrlKey || Object.values(dlg).some(d => d.open)) return;
  const k = e.key.toLowerCase(); if (k === 'r') openFetch(); else if (k === 's') nav('stash'); else if (k === 'g') nav('glossary'); else if (k === 'h') nav('home'); else if (k === '?') act.keys();
});

load().then(() => go(true)).catch(() => { view.innerHTML = '<div class="nil"><h2>The list didn\u2019t load</h2><p>Check your connection, then try again.</p><div class="acts"><button class="btn hot" type="button" data-act="reload">Try again</button></div></div>'; });
