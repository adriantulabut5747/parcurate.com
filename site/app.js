// The front door: which page to show, and what every press does.
import './js/icons.js';
import { icon } from './js/icons.js';
import { db, load, catOf, CATS, groupName, similar } from './js/data.js';
import { store, bookmarksHtml, packFolder, unpackFolder } from './js/store.js';
import { $, esc, fav, row, find, toast as say, seat, copy, saveFile, calm, inPreview, plural, tidy } from './js/ui.js';
import { searchBox } from './js/search.js';
import * as page from './js/pages.js';

const view = $('#view'), body = document.body, dlg = { find: $('#find'), sheet: $('#sheet'), random: $('#random'), ask: $('#ask') };
const ui = { folder: null, order: 'mine', arrange: false, find: '', term: null, shared: null, gcat: '' };
let at = { page: 'home', id: '' };

/* ---------- pages ---------- */
const ALSO = { stash: 'saved' };                         // the old name of a page still opens it
function where() {
  let h = location.hash.slice(1); try { h = decodeURIComponent(h); } catch { h = ''; } h = ALSO[h] || h;
  if (catOf[h]) return { page: 'cat', id: h };
  if (h.startsWith('kit-')) return { page: 'kits', id: h.slice(4) };
  if (h.startsWith('shared-')) { const p = unpackFolder(h.slice(7)); if (p) { ui.shared = p; return { page: 'shared', id: h }; } }
  if (['all', 'saved', 'recent', 'kits', 'glossary', 'about'].includes(h)) return { page: h, id: '' };
  return { page: 'home', id: '' };
}
const names = { all: 'All sites', saved: 'Saved', recent: 'Recently opened', kits: 'Starter kits', glossary: 'Glossary', shared: 'Shared folder', about: 'About' };
const pages = { home: page.home, cat: () => page.category(at.id), all: () => page.all(ui.find), saved: () => page.saved(ui.folder, ui.order, ui.arrange), recent: page.recent, kits: () => page.kits(at.id), shared: () => page.shared(ui.shared), glossary: () => page.words('', ui.gcat), about: page.about };
async function draw() {
  const p = at.page, h = await pages[p](); body.dataset.page = p; view.innerHTML = h;
  const s = $('[data-act=sort]', view); if (s) s.value = store.sort;
  settle(); if (ui.term) { const t = $(`[data-t="${ui.term.i}"]`, view); ui.term = null; if (t) { t.scrollIntoView({ block: 'center' }); t.classList.add('lit'); } }
  const kit = p === 'kits' && db.kits.find(k => k.id === at.id);
  document.title = p === 'home' ? 'Parchive: useful websites, sorted by topic' : `${p === 'cat' ? catOf[at.id].label : kit ? kit.title : names[p]} | Parchive`;
  const nav = p === 'cat' ? 'all' : p === 'shared' || p === 'recent' ? 'saved' : p; document.querySelectorAll('.bar nav a, .dock a').forEach(a => a.getAttribute('href') === '#' + nav ? a.setAttribute('aria-current', 'page') : a.removeAttribute('aria-current'));
  counts();
}
// On a phone the side list is a row that scrolls sideways: bring the current entry into view.
function settle() { const u = $('.side ul', view), on = u && $('[aria-current]', u); if (on) u.scrollLeft = on.offsetLeft - u.offsetLeft - (u.clientWidth - on.offsetWidth) / 2; }
async function go(first) {
  const next = where(), same = next.page === at.page && next.id === at.id; if (same && !first && next.page !== 'all') return;
  if (next.page !== 'all') ui.find = ''; if (next.page !== 'glossary') ui.gcat = ''; at = next; ui.arrange = false;
  await draw(); if (!first) { if (!$('.lit', view)) scrollTo(0, 0); view.focus({ preventScroll: true }); }
}
const shut = () => { for (const d of Object.values(dlg)) if (d.open) d.close(); };
addEventListener('hashchange', () => { shut(); go(); });
const nav = (hash, o = {}) => { shut(); if (o.q != null) ui.find = o.q; if (o.term) ui.term = o.term; if (location.hash === '#' + hash) { at = { page: '', id: '' }; go(); } else location.hash = hash; };
function counts() { const n = store.saved.length; document.querySelectorAll('[data-n]').forEach(e => { e.textContent = n || ''; e.hidden = !n; }); }

// Redraw only what a change touches, so the page never jumps.
store.on(() => {
  counts();
  if (['saved', 'recent', 'kits'].includes(at.page)) { if (ui.folder && !store.folder(ui.folder)) ui.folder = null; return redraw(); }
  view.querySelectorAll('.save').forEach(b => { const on = store.has(b.closest('[data-key]').dataset.key); if (b.getAttribute('aria-pressed') !== String(on)) { b.setAttribute('aria-pressed', on); b.setAttribute('aria-label', b.getAttribute('aria-label').replace(/^(Save|Remove)/, on ? 'Remove' : 'Save')); } });
  view.querySelectorAll('.feature').forEach(f => label($('[data-act=save]', f), store.has(f.dataset.key)));
});
const label = (b, on) => { $('span', b).textContent = on ? 'Saved' : 'Save'; $('.i', b).classList.toggle('on', on); };
function redraw() {                                       // same page, new content: keep the scroll and the focus where they were
  const y = scrollY, x = $('.side ul', view)?.scrollLeft, f = document.activeElement, tag = view.contains(f) && (f.dataset.act || f.dataset.folder != null) && { act: f.dataset.act, d: f.dataset.d, i: f.dataset.i, folder: f.dataset.folder, key: f.closest('[data-key]')?.dataset.key };
  view.innerHTML = pages[at.page](); const u = $('.side ul', view); if (u && x != null) u.scrollLeft = x; scrollTo(0, y); if (!tag) return;
  const q = (n, v) => v != null ? `[data-${n}="${CSS.escape(v)}"]` : '', el = view.querySelector(`${tag.key ? q('key', tag.key) + ' ' : ''}${q('act', tag.act)}${q('d', tag.d)}${q('i', tag.i)}${q('folder', tag.folder)}`); if (el && !el.disabled) el.focus({ preventScroll: true });
}

/* ---------- search ---------- */
const q = $('#q'), fq = $('#fq'), opened = s => store.visit(s);
const heroBox = searchBox(q, $('#qr'), { go: (h, it) => { heroBox.clear(); q.blur(); nav(h, { q: it.q, term: it.term }); }, open: opened });
const findBox = searchBox(fq, $('#fr'), { go: (h, it) => { findBox.clear(); nav(h, { q: it.q, term: it.term }); }, open: opened, suggest: true });
// One search box at a time: the one in the header waits until the big one has scrolled away.
new IntersectionObserver(([e]) => document.body.classList.toggle('up', e.isIntersecting), { rootMargin: '-64px 0px 0px' }).observe(q);
q.addEventListener('blur', () => setTimeout(() => { if (document.activeElement !== q) heroBox.hide(); }, 120));
function openFind() { dlg.find.showModal(); findBox.draw(); fq.focus(); fq.select(); }

/* ---------- random site ---------- */
const had = [];
$('#from').innerHTML = `<option value="">All topics</option>${CATS.map(c => `<option value="${c.id}">${esc(c.label)}</option>`).join('')}`;
function openRandom(from = '') { $('#from').value = from; if (!dlg.random.open) dlg.random.showModal(); pickOne(); }
function pickOne() {
  const from = $('#from').value; let pool = db.picks.filter(s => !from || s.cat === from); const fresh = pool.filter(s => !had.includes(s.key) && !store.opened(s.key)); pool = fresh.length ? fresh : pool.length > 1 ? pool.filter(s => s.key !== had.at(-1)) : pool;
  const s = pool[Math.random() * pool.length | 0], box = $('#caught'); if (!s) { box.innerHTML = '<p class="d">There is nothing to pick from in this topic. Choose another one.</p>'; return; }
  had.push(s.key); if (had.length > 120) had.shift(); box.innerHTML = `<div data-key="${esc(s.key)}">${who(s, 'h3')}<div class="acts">${openSave(s)}</div></div>`;
}
$('#from').onchange = pickOne;
const who = (s, h, id = '') => { const full = db.byKey.get(s.key) || s; return `<div class="who">${fav(s, 'big')}<div><${h}${id ? ` id="${id}"` : ''}>${esc(s.name)}</${h}><p>${esc(full.host || s.key)}</p></div></div>${full.sub ? `<p class="d">${esc(tidy(full.sub))}</p>` : ''}`; };
const openSave = s => { const on = store.has(s.key); return `<a class="btn hot" href="${esc(s.link)}" target="_blank" rel="noopener noreferrer">Open site</a><button class="btn" type="button" data-act="save">${icon('bookmark', on ? 'on' : '')}<span>${on ? 'Saved' : 'Save'}</span></button>`; };

/* ---------- the details of one site ---------- */
function openSheet(k) {
  const s = find(k), full = db.byKey.get(k) || s, it = store.item(k); if (!s) return; const seen = store.opened(k), like = full.group ? similar(full) : [], tags = [...new Set(full.tags || [])].slice(0, 8);
  dlg.sheet.innerHTML = `<div data-key="${esc(k)}"><button class="ib shut" type="button" data-act="shut" aria-label="Close">${icon('close')}</button>
    ${who(s, 'h2', 'shn')}
    <div class="acts">${openSave(s)}<button class="btn sq" type="button" data-act="copylink" aria-label="Copy link">${icon('copy')}</button>${navigator.share && !inPreview ? `<button class="btn sq" type="button" data-act="share" aria-label="Share">${icon('share')}</button>` : ''}</div>
    ${it ? `<div class="keep"><label>Folder<select data-act="tofolder"><option value="">Unsorted</option>${store.folders.map(f => `<option value="${f.id}"${f.id === it.folder ? ' selected' : ''}>${esc(f.name)}</option>`).join('')}<option value="+">New folder\u2026</option></select></label><label>Note<textarea data-act="note" rows="2" maxlength="400" placeholder="A note to yourself">${esc(it.note)}</textarea></label></div>` : ''}
    <dl class="facts">${catOf[full.cat] ? `<div><dt>Topic</dt><dd><a href="#${full.cat}">${esc(catOf[full.cat].label)}</a>${full.group ? `, ${esc(groupName(full))}` : ''}</dd></div>` : ''}${seen ? `<div><dt>Opened</dt><dd>${plural(seen.n, 'time')} from Parchive</dd></div>` : ''}${tags.length ? `<div><dt>Tags</dt><dd class="tags">${tags.map(t => `<button class="tag" type="button" data-act="tag">${esc(t)}</button>`).join('')}</dd></div>` : ''}</dl>
    ${like.length ? `<h3>Similar sites</h3><ul class="sites">${like.map(x => row(x)).join('')}</ul>` : ''}</div>`;
  if (!dlg.sheet.open) dlg.sheet.showModal(); dlg.sheet.scrollTop = 0; seat();
}

/* ---------- small questions ---------- */
function ask({ title, text = '', field, value = '', ok = 'Save', body: extra = '' }) {
  return new Promise(done => {
    dlg.ask.innerHTML = `<form method="dialog"><h2 id="askt">${esc(title)}</h2>${text ? `<p class="d">${esc(text)}</p>` : ''}${field ? `<label>${esc(field)}<input name="v" maxlength="40" value="${esc(value)}" autocomplete="off" required></label>` : ''}${extra}<div class="acts">${ok ? `<button class="btn hot" value="ok">${esc(ok)}</button>` : ''}<button class="btn" type="button" data-act="shut">${ok ? 'Cancel' : 'Close'}</button></div></form>`;
    dlg.ask.returnValue = ''; dlg.ask.onclose = () => done(dlg.ask.returnValue === 'ok' ? $('input[name=v]', dlg.ask)?.value.trim() || true : null); dlg.ask.showModal(); $('input[name=v]', dlg.ask)?.select();
  });
}
// Puts a list into one folder. Sites already kept in another folder stay where they are, and an empty folder is never made.
function gather(name, list) {
  const free = list.filter(s => !store.item(s.key)?.folder);
  if (!free.length) { say('These are all in your folders already'); return null; }
  const f = store.addFolder(name); store.saveMany(free, f.id);
  say(`Saved ${plural(free.length, 'site')} to ${f.name}${free.length < list.length ? '. The rest were already in a folder' : ''}`); return f.id;
}
const newFolder = () => ask({ title: 'New folder', field: 'Folder name', ok: 'Create folder' }).then(n => n && store.addFolder(n));
const shareText = (name, items) => `${name}\n` + items.map(s => `${s.name}: ${s.link}`).join('\n');
function toggle(k) {                                      // the random dialog's own button already says Saved
  const tell = dlg.random.open ? () => {} : say;
  if (store.has(k)) { const name = find(k)?.name, undo = store.drop(k); tell(`Removed ${name || 'the site'} from Saved`, undo); return false; }
  const s = find(k); store.save(s, at.page === 'saved' && ui.folder || ''); tell(`Saved ${s.name}`); return true;
}

/* ---------- every press ---------- */
const act = {
  reload: () => location.reload(), find: openFind, random: b => { shut(); openRandom(b.dataset.from); }, again: pickOne,
  shut: b => b.closest('dialog').close(),
  menu: () => ask({ title: 'More', ok: '', body: `<ul class="menu">${[['#kits', 'list', 'Starter kits'], ['#glossary', 'book', 'Glossary'], ['#recent', 'clock', 'Recently opened'], ['#about', 'info', 'About and privacy']].map(([h, i, t]) => `<li><a href="${h}">${icon(i)}${t}</a></li>`).join('')}<li><button type="button" data-act="random">${icon('shuffle')}Random site</button></li><li><button type="button" data-act="backup">${icon('save')}Back up saved sites</button></li></ul>` }),
  more: b => openSheet(b.closest('[data-key]').dataset.key),
  save(b) { const k = b.closest('[data-key]').dataset.key, on = toggle(k); if (b.closest('#sheet .sites')) { b.setAttribute('aria-pressed', on); return; } if (b.closest('#sheet')) { const top = dlg.sheet.scrollTop; openSheet(k); dlg.sheet.scrollTop = top; $('[data-act=save]', dlg.sheet)?.focus(); } else if (b.isConnected && $('span', b)) label(b, on); },
  copylink: b => copy(find(b.closest('[data-key]').dataset.key).link, 'Link copied'),
  share: b => { const s = find(b.closest('[data-key]').dataset.key); navigator.share({ title: s.name, url: s.link }).catch(() => {}); },
  tag: b => nav('all', { q: b.textContent }),
  newfolder: async () => { const f = await newFolder(); if (f) { ui.folder = f.id; redraw(); } },
  renamefolder: async () => { const f = store.folder(ui.folder), n = await ask({ title: 'Rename folder', field: 'Folder name', value: f.name, ok: 'Rename' }); if (n) store.renameFolder(f.id, n); },
  dropfolder() { const f = store.folder(ui.folder), n = store.in(f.id).length, undo = store.dropFolder(f.id); ui.folder = null; redraw(); say(`Deleted the folder ${f.name}.${n ? ' Its sites are still saved.' : ''}`, undo); },
  async sharefolder() {
    const f = store.folder(ui.folder), items = store.in(f.id), known = items.filter(s => db.byKey.has(s.key)), text = shareText(f.name, items);
    if (inPreview) return copy(text, 'Copied as a list. On the live site this makes a link.');
    const url = `${location.origin}${location.pathname}#shared-${packFolder(f.name, known.map(s => s.key))}`;
    if (navigator.share) try { await navigator.share({ title: `${f.name}, a Parchive folder`, url }); return; } catch (e) { if (e.name === 'AbortError') return; } copy(url, 'Link to this folder copied');
  },
  keepshared() { const list = ui.shared.keys.map(k => db.byKey.get(k)).filter(Boolean), f = gather(ui.shared.name || 'Shared', list); ui.folder = f; nav('saved'); },
  savekit() { const k = db.kits.find(x => x.id === at.id); gather(k.title, k.steps.map(x => ({ ...x.site, note: x.why }))); },
  step: b => store.step(b.closest('[data-kit]').dataset.kit, +b.dataset.i),
  arrange() { ui.arrange = !ui.arrange; redraw(); }, mv: b => store.move(b.closest('[data-key]').dataset.key, +b.dataset.d),
  forget: () => say('List cleared', store.forget()),
  letter: b => $(`#g-${b.dataset.l === '#' ? '0' : b.dataset.l}`)?.scrollIntoView({ behavior: calm.matches ? 'auto' : 'smooth' }),
  backup() {
    shut(); ask({ title: 'Back up saved sites', ok: '', text: 'Saved sites are only kept in this browser. Make a copy before you clear your browser data, or to move them to another device.', body: `<ul class="menu"><li><button type="button" data-act="bjson">${icon('save')}Save a backup file</button></li><li><button type="button" data-act="bhtml">${icon('bookmark')}Save as browser bookmarks</button></li><li><button type="button" data-act="blist">${icon('copy')}Copy as a text list</button></li><li><label>${icon('open')}Load a backup file<input type="file" accept=".json,application/json" data-act="restore" class="vh"></label></li></ul>` });
  },
  bjson: () => saveFile('parchive-saved.json', store.backup(), 'application/json'), bhtml: () => saveFile('parchive-bookmarks.html', bookmarksHtml(), 'text/html'), blist: () => copy(shareText('Saved on Parchive', store.saved), 'List copied'),
  keys: () => ask({ title: 'Keyboard shortcuts', ok: '', body: `<dl class="keys">${[['/', 'Search'], ['R', 'Random site'], ['S', 'Saved'], ['G', 'Glossary'], ['H', 'Home'], ['?', 'Show this list'], ['Esc', 'Close a dialog']].map(([k, t]) => `<div><dt>${t}</dt><dd><kbd>${k}</kbd></dd></div>`).join('')}</dl><label class="tog"><input type="checkbox" data-act="onekey"${store.onekey ? ' checked' : ''}>Turn on single key shortcuts</label>` }),
};
$('.skip').onclick = e => { e.preventDefault(); view.focus(); view.scrollIntoView(); };  // its #view would read as a page address
document.addEventListener('click', e => {
  const b = e.target.closest('[data-act]'); if (b && b.tagName === 'BUTTON') { e.preventDefault(); act[b.dataset.act]?.(b); return; }
  const a = e.target.closest('a[target=_blank]'); if (a && !a.classList.contains('opt')) { const k = a.closest('[data-key]')?.dataset.key, s = k && find(k); if (s) setTimeout(() => store.visit(s), 60); return; }
  const f = e.target.closest('[data-folder]'); if (f) { ui.folder = f.dataset.folder === '*' ? null : f.dataset.folder; ui.arrange = false; if (at.page === 'saved') { redraw(); settle(); scrollTo(0, 0); } else nav('saved'); return; }
  const g = e.target.closest('[data-gcat]'); if (g) { ui.gcat = g.dataset.gcat; g.closest('ul').querySelectorAll('button').forEach(x => x === g ? x.setAttribute('aria-current', 'page') : x.removeAttribute('aria-current')); $('#list').innerHTML = page.wordList($('#gfilter').value, ui.gcat); settle(); return; }
  const c = e.target.closest('.chip'); if (c) { c.parentNode.querySelectorAll('.chip').forEach(x => x.setAttribute('aria-pressed', x === c)); relist(); return; }
  const l = e.target.closest('a[href^="#"]'); if (l && l.getAttribute('href') === location.hash) { const d = l.closest('dialog'); if (d) d.close(); if (l.closest('.bar, .dock, .foot')) scrollTo(0, 0); }
  if (l && l.getAttribute('href') === '#saved') ui.folder = null;
});
const relist = () => { const f = $('#filter'), g = $('.chip[aria-pressed=true]', view)?.dataset.g || ''; $('#list').innerHTML = at.page === 'all' ? page.allList(f.value) : page.list(at.id, f.value, g); };
document.addEventListener('input', e => {
  const t = e.target; if (t.id === 'filter') { if (at.page === 'all') ui.find = t.value; clearTimeout(relist.t); relist.t = setTimeout(relist, 60); }
  if (t.id === 'gfilter') $('#list').innerHTML = page.wordList(t.value, ui.gcat);
  if (t.dataset.act === 'note') { clearTimeout(act.t); const k = t.closest('[data-key]').dataset.key, v = t.value; act.t = setTimeout(() => store.edit(k, { note: v.trim() }), 300); }
});
document.addEventListener('change', async e => {
  const t = e.target, k = t.closest('[data-key]')?.dataset.key;
  if (t.dataset.act === 'onekey') store.onekey = t.checked;
  if (t.dataset.act === 'sort') { store.setSort(t.value); relist(); }
  if (t.dataset.act === 'savedsort') { ui.order = t.value; ui.arrange = false; redraw(); }
  if (t.dataset.act === 'tofolder') { let id = t.value; if (id === '+') { const f = await newFolder(); id = f ? f.id : store.item(k).folder; } store.edit(k, { folder: id }); openSheet(k); if (t.value === '+' || id) say(id ? `Moved to ${store.folder(id).name}` : 'Moved out of its folder'); }
  if (t.dataset.act === 'restore' && t.files[0]) try { const n = store.restore(await t.files[0].text()); dlg.ask.close(); say(n ? `Added ${plural(n, 'site')} from the backup` : 'Everything in that file was already here'); } catch { say('That file isn\u2019t a Parchive backup'); }
});
for (const d of Object.values(dlg)) { d.addEventListener('click', e => { if (e.target === d) d.close(); }); d.addEventListener('close', seat); }
addEventListener('keydown', e => {
  if (e.defaultPrevented || e.altKey) return; const typing = e.target.matches('input,textarea,select'), busy = Object.values(dlg).some(d => d.open);
  if ((e.key === 'k' && (e.metaKey || e.ctrlKey)) || (e.key === '/' && !typing && store.onekey)) { e.preventDefault(); if (busy) return; if (at.page === 'home' && q.getBoundingClientRect().top > 60) q.focus(); else openFind(); return; }
  if (typing || !store.onekey || e.metaKey || e.ctrlKey || busy) return;
  const k = e.key.toLowerCase(); if (k === 'r') openRandom(); else if (k === 's') { ui.folder = null; nav('saved'); } else if (k === 'g') nav('glossary'); else if (k === 'h') nav('home'); else if (k === '?') act.keys();
});

load().then(() => { document.querySelectorAll('[data-total]').forEach(e => { e.textContent = db.byKey.size; }); return go(true); }).catch(() => { view.innerHTML = '<div class="nil"><h2>The list didn\u2019t load</h2><p>Check your connection, then try again.</p><div class="acts"><button class="btn hot" type="button" data-act="reload">Try again</button></div></div>'; });
