// Each page of the site as a function that returns its HTML. app.js decides which one to show and handles every press.
import { db, CATS, catOf, GROUPS, groupName, glossary, folded, ofTheDay, fold } from './data.js';
import { icon } from './icons.js';
import { esc, row, fav, saveBtn, plural, ago, mark } from './ui.js';
import { store } from './store.js';
import { search } from './search.js';
import { WHO, VOICE } from './mascots.js';

const count = id => db.sites.filter(s => s.cat === id).length;
const relic = (id, lit) => `<img class="${lit ? 'lit' : 'dim'}" src="art/relics/${id}-${lit ? 'lit' : 'dim'}.webp" alt="" width="480" height="552" loading="lazy" decoding="async">`;
const niche = (id, name, note, on) => `<a class="niche${on ? ' on' : ''}" href="#${id}" data-cat="${id}"${on ? ' aria-current="page"' : ''}>${relic(id, 0)}${relic(id, 1)}<span class="plate"><b>${esc(name)}</b>${note ? `<small>${note}</small>` : ''}</span></a>`;
const sorted = list => store.sort === 'az' ? [...list].sort((a, b) => a.low.localeCompare(b.low)) : store.sort === 'opened' ? [...list].sort((a, b) => (store.opened(b.key)?.at || 0) - (store.opened(a.key)?.at || 0)) : list;
const once = list => { const seen = new Set(); return list.filter(s => !seen.has(s.key) && seen.add(s.key)); };
const sortPick = `<label class="pick">Order <select data-act="sort"><option value="shelf">As shelved</option><option value="az">A to Z</option><option value="opened">Last opened</option></select></label>`;

/* ---------- front page ---------- */
let strip; // the same 24 for the whole visit
export function home() {
  strip ||= [...db.picks].sort(() => Math.random() - .5).slice(0, 24);
  const day = ofTheDay(), recent = store.recent.slice(0, 6), kits = db.kits;
  const run = h => strip.map(s => `<li><a href="${esc(s.link)}" data-key="${esc(s.key)}" target="_blank" rel="noopener noreferrer"${h ? ' tabindex="-1"' : ''}>${fav(s)}${esc(s.name)}</a></li>`).join('');
  return `
  <section class="strip" aria-label="A few from the vault"><div class="belt"><ul>${run(0)}</ul><ul aria-hidden="true">${run(1)}</ul></div><button class="ib" type="button" data-act="belt" aria-pressed="false" aria-label="Stop the moving strip"><span class="pz"></span></button></section>
  <section class="wall" id="wall" aria-labelledby="wh"><h2 id="wh" class="vh">Categories</h2>${CATS.map(c => niche(c.id, c.label, plural(count(c.id), 'site'))).join('')}${niche('all', 'Everything', plural(db.sites.length, 'site'))}</section>
  <section class="today">
    <article class="day"><h2>Pulled off the shelf today</h2>
      <div class="find1" data-key="${esc(day.key)}">${fav(day, 'big')}<div><h3>${esc(day.name)}</h3><p>${esc(day.sub.replace(/\s•\s/g, ', '))}</p></div></div>
      <div class="acts" data-key="${esc(day.key)}"><a class="btn hot" href="${esc(day.link)}" target="_blank" rel="noopener noreferrer">Open ${esc(day.name)}</a>${saveBtn(day)}</div>
      <p class="fine">Everyone gets the same one. It changes at midnight.</p></article>
    <div class="mine"><h2>${recent.length ? 'Where you left off' : 'Your trail starts here'}</h2>
      ${recent.length ? `<ul class="sites">${recent.map(s => row(s, { tail: `<span class="when">${ago(s.at)}</span>` })).join('')}</ul><p><a class="go" href="#recent">All you have opened ${icon('next')}</a></p>` : `<p class="lead">Sites you open get listed here, so you can find the one from last Tuesday. Only this browser knows.</p>`}</div>
  </section>
  <section class="kith"><div class="head"><h2>Start with a kit</h2><p>A few sites in the right order, for when you know what you want to do and not where to begin.</p></div>
    <ol class="rows">${kits.map(kitLine).join('')}</ol></section>
  ${setup()}`;
}
const kitLine = k => { const done = store.steps(k.id).size; return `<li><a href="#kit-${k.id}"><span class="t">${esc(k.title)}</span><span class="favs">${k.steps.slice(0, 6).map(x => fav(x.site)).join('')}</span><span class="c">${done ? `${done} of ${k.steps.length} done` : plural(k.steps.length, 'site')}</span>${icon('next')}</a></li>`; };
const setup = () => `<section class="setup" id="setup"><div class="head"><h2>Before you go down</h2><p>Five things worth having in place first. All of them have a free version except the VPN.</p></div>
  <ol>${db.setup.map(s => `<li data-key="${esc(s.key)}"><a href="${esc(s.link)}" target="_blank" rel="noopener noreferrer">${fav(s, 'big')}<b>${esc(s.name)}</b><i>${esc(s.tag)}</i><span>${esc(s.blurb)}</span></a></li>`).join('')}</ol></section>`;

/* ---------- a category, or everything ---------- */
export function shelf(id) { return `<nav class="shelf" aria-label="Categories">${CATS.map(c => niche(c.id, c.label, '', c.id === id)).join('')}${niche('all', 'Everything', '', id === 'all')}</nav>`; }
export function category(id) {
  const c = catOf[id], here = db.sites.filter(s => s.cat === id), groups = Object.keys(GROUPS[id]).filter(g => here.some(s => s.group === g));
  return `${shelf(id)}
  <div class="title"><h1>${esc(c.label)}</h1><p>${esc(c.line)}</p></div>
  <div class="tools"><div class="field sm"><span data-i>${icon('search')}</span><input type="search" id="filter" placeholder="Filter ${plural(here.length, 'site')}" aria-label="Filter ${esc(c.label)}" autocomplete="off"></div>${sortPick}<button class="btn sm" type="button" data-act="fetch" data-from="${id}">${icon('feather')}Fetch one</button></div>
  ${groups.length > 1 ? `<div class="chips" role="group" aria-label="Sections"><button type="button" class="chip" data-g="" aria-pressed="true">All</button>${groups.map(g => `<button type="button" class="chip" data-g="${esc(g)}" aria-pressed="false">${esc(GROUPS[id][g])}</button>`).join('')}</div>` : ''}
  <div id="list">${list(id)}</div>`;
}
export function list(id, text = '', group = '') {
  const words = fold(text).trim().split(/\s+/).filter(Boolean);
  const src = db.sites.filter(s => s.cat === id && (!group || s.group === group) && words.every(w => s.hay.includes(w)));
  const by = new Map(); for (const g of Object.keys(GROUPS[id])) by.set(g, []); for (const s of src) { if (!by.has(s.group)) by.set(s.group, []); by.get(s.group).push(s); }
  const out = [...by].filter(([, v]) => v.length).map(([g, v]) => { v = sorted(once(v)); return `<section class="group"><h2>${esc(groupName({ cat: id, group: g }))}<span>${v.length}</span></h2><ul class="sites">${v.map(s => row(s, { words })).join('')}</ul></section>`; }).join('');
  return out || `<div class="nil"><h2>Nothing on this shelf matches</h2><p>Try fewer letters, or <button class="link" type="button" data-act="find">search everything</button>.</p></div>`;
}
export function all(text = '') {
  return `${shelf('all')}
  <div class="title"><h1>Everything</h1><p>${plural(db.sites.length, 'site')} on ${CATS.length} shelves. Type to narrow it down.</p></div>
  <div class="tools"><div class="field sm"><span data-i>${icon('search')}</span><input type="search" id="filter" placeholder="Filter every site" aria-label="Filter every site" autocomplete="off" value="${esc(text)}"></div>${sortPick}</div>
  <div id="list">${allList(text)}</div>`;
}
export function allList(text = '') {
  if (text.trim()) { const r = search(text, 200); return r.total ? `<section class="group"><h2>${plural(r.total, 'match', 'matches')}<span></span></h2>${r.guess ? `<p class="fine">Nothing for \u201c${esc(text)}\u201d, so this is ${esc(r.guess)}.</p>` : ''}<ul class="sites">${(store.sort === 'shelf' ? r.sites : sorted(r.sites)).map(s => row(s, { words: r.words, where: true })).join('')}</ul></section>` : `<div class="nil"><h2>${esc(VOICE[WHO.gate].none)}</h2><p>Try a shorter word, or what the site is for.</p></div>`; }
  return CATS.map(c => { const v = sorted(once(db.sites.filter(s => s.cat === c.id))); return `<section class="group"><h2><a href="#${c.id}">${esc(c.label)}</a><span>${count(c.id)}</span></h2><ul class="sites">${v.slice(0, 9).map(s => row(s)).join('')}</ul>${v.length > 9 ? `<p><a class="go" href="#${c.id}">All ${count(c.id)} in ${esc(c.label)} ${icon('next')}</a></p>` : ''}</section>`; }).join('');
}

/* ---------- stash ---------- */
export function stash(folder = null, order = 'mine', arrange = false) {
  const v = VOICE[WHO.stash], F = store.folders, here = store.in(folder), f = folder && store.folder(folder);
  const show = order === 'az' ? [...here].sort((a, b) => fold(a.name).localeCompare(fold(b.name))) : order === 'new' ? [...here].sort((a, b) => b.at - a.at) : here;
  const chip = (id, name, n) => `<button type="button" class="chip" data-folder="${id ?? '*'}" aria-pressed="${folder === id}">${esc(name)}<b>${n}</b></button>`;
  return `<section class="den"><div class="scene" id="stashScene"></div><div class="front"><h1>Your stash</h1><p>${esc(store.saved.length ? v.stash : v.empty)}</p>
    <div class="acts"><button class="btn" type="button" data-act="newfolder">${icon('plus')}New folder</button><button class="btn" type="button" data-act="backup">${icon('save')}Back up or move</button></div></div></section>
  ${store.broken ? '<p class="warn">This browser isn\u2019t letting Parchive save anything, so your stash will be gone when you close the tab. Private windows do that.</p>' : ''}
  ${store.saved.length || F.length ? `<div class="chips" role="group" aria-label="Folders">${chip(null, 'All', store.saved.length)}${F.map(x => chip(x.id, x.name, store.in(x.id).length)).join('')}${F.length ? chip('', 'Loose', store.in('').length) : ''}</div>
  <div class="tools">${f ? `<h2>${esc(f.name)}</h2><button class="ib" type="button" data-act="renamefolder" aria-label="Rename this folder">${icon('pen')}</button><button class="ib" type="button" data-act="dropfolder" aria-label="Delete this folder">${icon('trash')}</button><button class="btn sm" type="button" data-act="sharefolder"${here.length ? '' : ' disabled'}>${icon('share')}Share folder</button>` : ''}
    <label class="pick">Order <select data-act="stashsort"><option value="mine"${order === 'mine' ? ' selected' : ''}>My order</option><option value="new"${order === 'new' ? ' selected' : ''}>Newest first</option><option value="az"${order === 'az' ? ' selected' : ''}>A to Z</option></select></label>
    ${order === 'mine' && here.length > 1 ? `<button class="btn sm" type="button" data-act="arrange" aria-pressed="${arrange}">${arrange ? 'Done arranging' : 'Arrange'}</button>` : ''}</div>
  ${show.length ? `<ul class="sites kept">${show.map((s, i) => row({ ...s, sub: s.note || s.sub }, { tail: arrange ? `<button class="ib" type="button" data-act="mv" data-d="-1" aria-label="Move ${esc(s.name)} up"${i ? '' : ' disabled'}>${icon('up')}</button><button class="ib" type="button" data-act="mv" data-d="1" aria-label="Move ${esc(s.name)} down"${i < show.length - 1 ? '' : ' disabled'}>${icon('down')}</button>` : '' })).join('')}</ul>` : `<div class="nil"><h2>Nothing in here yet</h2><p>Press the ribbon next to any site, then pick this folder.</p></div>`}`
    : `<div class="nil"><h2>How saving works</h2><p>Press the ribbon ${icon('ribbon', 'on')} beside any site and it lands here. Then sort it into folders, add a note, or share a folder with someone.</p><div class="acts"><a class="btn hot" href="#all">Find something to save</a><a class="btn" href="#kits">Save a whole kit</a></div></div>`}`;
}
export function shared(p) {
  const list = p.keys.map(k => db.byKey.get(k)).filter(Boolean);
  if (!list.length) return `<div class="title"><h1>${esc(p.name)}</h1><p>Someone shared this folder with you, but none of its sites are listed here any more.</p></div><div class="acts"><a class="btn hot" href="#all">Browse everything</a></div>`;
  return `<div class="title"><h1>${esc(p.name)}</h1><p>Someone shared this folder with you. ${list.length < p.keys.length ? `${plural(p.keys.length - list.length, 'site')} in it ${p.keys.length - list.length === 1 ? 'is' : 'are'} no longer listed here.` : ''}</p></div>
  <div class="tools"><button class="btn hot" type="button" data-act="keepshared">${icon('ribbon')}Save all ${list.length} to my stash</button></div><ul class="sites">${list.map(s => row(s, { where: true })).join('')}</ul>`;
}
export function recent() {
  const r = store.recent; return `<div class="title"><h1>Recently opened</h1><p>${r.length ? `The last ${plural(r.length, 'site')} you opened from here. Only this browser knows.` : 'Nothing yet. Open a site and it gets listed here, in this browser only.'}</p></div>
  ${r.length ? `<div class="tools"><button class="btn sm" type="button" data-act="forget">${icon('trash')}Clear this list</button></div><ul class="sites">${r.map(s => row({ ...s, sub: `${ago(s.at)}${s.n > 1 ? `, ${s.n} times so far` : ''}` })).join('')}</ul>` : `<p class="acts"><a class="btn hot" href="#all">Browse the wall</a></p>`}`;
}

/* ---------- kits ---------- */
export function kits(id) {
  const k = db.kits.find(x => x.id === id), open = k || db.kits[0], done = store.steps(open.id), kept = open.steps.every(x => store.has(x.site.key));
  return `<div class="kits${k ? ' picked' : ''}"><div class="menu"><div class="title"><h1>Starter kits</h1><p>A few sites in the right order. Tick them off as you go.</p></div>
    <ol>${db.kits.map(x => `<li><a href="#kit-${x.id}"${x === open ? ' aria-current="true"' : ''}><img src="art/relics/${x.relic}-lit.webp" alt="" width="60" height="69" loading="lazy"><span><b>${esc(x.title)}</b><small>${store.steps(x.id).size ? `${store.steps(x.id).size} of ${x.steps.length} done` : plural(x.steps.length, 'site')}</small></span></a></li>`).join('')}</ol></div>
  <article class="kit" data-kit="${open.id}"><a class="go backto" href="#kits">${icon('back')} All kits</a><img class="big" src="art/relics/${open.relic}-lit.webp" alt="" width="480" height="552"><h2>${esc(open.title)}</h2><p>${esc(open.line)}</p>
    <ol class="steps">${open.steps.map((x, i) => `<li class="${done.has(i) ? 'done' : ''}" data-key="${esc(x.site.key)}"><button class="tick" type="button" data-act="step" data-i="${i}" aria-pressed="${done.has(i)}" aria-label="Done with ${esc(x.site.name)}">${done.has(i) ? icon('check') : `<span>${i + 1}</span>`}</button><a href="${esc(x.site.link)}" target="_blank" rel="noopener noreferrer">${fav(x.site)}<span class="tx"><b>${esc(x.site.name)}</b><small>${esc(x.why)}</small></span></a>${saveBtn(x.site)}</li>`).join('')}</ol>
    <div class="acts"><button class="btn${kept ? '' : ' hot'}" type="button" data-act="savekit"${kept ? ' disabled' : ''}>${icon('ribbon')}${kept ? 'All of it is in your stash' : 'Save the whole kit'}</button></div></article></div>${setup()}`;
}

/* ---------- glossary ---------- */
export async function words(text = '', cat = '') {
  await glossary(); const used = CATS.filter(c => db.terms.some(t => t.cat === c.id));
  return `<div class="title"><h1>Glossary</h1><p>${folded(db.terms).length} words you will run into down here, in plain language.</p></div>
  <div class="tools"><div class="field sm"><span data-i>${icon('search')}</span><input type="search" id="gfilter" placeholder="Look up a word" aria-label="Look up a word" autocomplete="off" value="${esc(text)}"></div><label class="pick">Topic <select id="gcat"><option value="">All</option>${used.map(c => `<option value="${c.id}"${c.id === cat ? ' selected' : ''}>${esc(c.label)}</option>`).join('')}</select></label></div><div id="list">${wordList(text, cat)}</div>`;
}
export function wordList(text = '', cat = '') {
  const w = fold(text).trim(), hit = db.terms.filter(t => (!cat || t.cat === cat) && (!w || t.low.includes(w) || w.length > 2 && fold(t.def).includes(w))).sort((a, b) => w ? (b.low.startsWith(w) - a.low.startsWith(w)) : 0), by = new Map();
  for (const v of folded(hit)) { const c = v[0].low[0], l = w ? '' : /[a-z]/.test(c) ? c.toUpperCase() : '#'; if (!by.has(l)) by.set(l, []); by.get(l).push(v); }
  if (!hit.length) return `<div class="nil"><h2>That word isn\u2019t in here</h2><p>Try a shorter piece of it.</p></div>`;
  return `${w ? '' : `<nav class="rail" aria-label="Letters">${[...by.keys()].map(l => `<button type="button" data-act="letter" data-l="${l}">${l}</button>`).join('')}</nav>`}<div class="terms">${[...by].map(([l, v]) => `<section${l ? ` id="g-${l === '#' ? '0' : l}"` : ''}>${l ? `<h2>${l}</h2>` : ''}<dl>${v.map(m => `<div data-t="${m[0].i}"><dt>${mark(m[0].term, w ? [w] : null)}</dt>${m.map(t => `<dd>${m.length > 1 ? `<i>${esc(catOf[t.cat].label)}</i> ` : ''}${esc(t.def)}</dd>`).join('')}</div>`).join('')}</dl></section>`).join('')}</div>`;
}
