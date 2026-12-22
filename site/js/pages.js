// Each page of the site as a function that returns its HTML. app.js decides which one to show and handles every press.
// Every page but the front one uses the same frame: a side list, a heading, a row of tools, then the content.
import { db, CATS, catOf, GROUPS, groupName, glossary, folded, today, fold } from './data.js';
import { icon } from './icons.js';
import { esc, row, fav, saveBtn, plural, ago, mark, tidy } from './ui.js';
import { store } from './store.js';
import { search } from './search.js';

const once = list => { const seen = new Set(); return list.filter(s => !seen.has(s.key) && seen.add(s.key)); };
const of = id => once(db.sites.filter(s => s.cat === id)), total = () => db.byKey.size;
const sorted = list => store.sort === 'az' ? [...list].sort((a, b) => a.low.localeCompare(b.low)) : store.sort === 'opened' ? [...list].sort((a, b) => (store.opened(b.key)?.at || 0) - (store.opened(a.key)?.at || 0)) : list;
const thumb = (id, size = 72) => `<img class="obj" src="art/topics/${id}.webp" alt="" width="${size}" height="${size}" decoding="async">`;
const btn = (act, text, ic = '', more = '') => `<button class="btn" type="button" data-act="${act}"${more}>${ic ? icon(ic) : ''}${text}</button>`;

/* ---------- the frame ---------- */
const frame = (side, main) => `<div class="page">${side}<div class="main">${main}</div></div>`;
const head = ({ title, text = '', img = '', acts = '' }) => `<header class="head${img ? ' pic' : ''}">${img ? thumb(img, 88) : ''}<div><h1>${esc(title)}</h1>${text ? `<p>${text}</p>` : ''}</div>${acts ? `<div class="acts">${acts}</div>` : ''}</header>`;
const side = (label, items) => `<nav class="side" aria-label="${label}"><ul>${items.join('')}</ul></nav>`;
const link = (href, name, n, on) => `<li><a href="${href}"${on ? ' aria-current="page"' : ''}>${esc(name)}${n === '' ? '' : `<span>${n}</span>`}</a></li>`;
const topics = id => side('Topics', [link('#all', 'All sites', total(), id === 'all'), ...CATS.map(c => link('#' + c.id, c.label, of(c.id).length, c.id === id))]);
const library = now => {
  const F = store.folders, b = (id, name, n) => `<li><button type="button" data-folder="${id}"${now === id ? ' aria-current="page"' : ''}>${esc(name)}<span>${n}</span></button></li>`;
  return side('Your library', [b('*', 'All saved', store.saved.length), ...F.map(f => b(f.id, f.name, store.in(f.id).length)), F.length ? b('', 'Unsorted', store.in('').length) : '', link('#recent', 'Recently opened', store.recent.length, now === 'recent')]);
};
const field = (id, label, value = '') => `<div class="field"><span>${icon('search')}</span><input type="search" id="${id}" placeholder="${label}" aria-label="${label}" autocomplete="off" value="${esc(value)}"></div>`;
const sortPick = `<label class="pick">Sort <select data-act="sort"><option value="shelf">Default</option><option value="az">A to Z</option><option value="opened">Last opened</option></select></label>`;
const empty = (title, text, acts = '') => `<div class="nil"><h2>${title}</h2><p>${text}</p>${acts ? `<div class="acts">${acts}</div>` : ''}</div>`;

/* ---------- front page ---------- */
export function home() {
  const [day, ...rest] = today(), recent = store.recent.slice(0, 6);
  return `<section class="block"><div class="bh"><h2>Topics</h2></div>
    <ul class="cells">${CATS.map(c => `<li><a href="#${c.id}">${thumb(c.id)}<span><b>${esc(c.label)}</b><small>${plural(of(c.id).length, 'site')}</small></span></a></li>`).join('')}<li><a href="#all">${thumb('all')}<span><b>All sites</b><small>${total()} in total</small></span></a></li></ul></section>
  ${recent.length ? `<section class="block"><div class="bh"><h2>Recently opened</h2><a href="#recent">See all</a></div><ul class="sites">${recent.map(s => row(s)).join('')}</ul></section>` : ''}
  <section class="block"><div class="bh"><h2>Picked for today</h2><p>New picks every day.</p></div>
    <div class="today"><article class="feature" data-key="${esc(day.key)}">${fav(day, 'big')}<h3>${esc(day.name)}</h3><p>${esc(tidy(day.sub))}</p><p class="in"><a href="#${day.cat}">${esc(catOf[day.cat].label)}</a>, ${esc(groupName(day))}</p>
      <div class="acts"><a class="btn hot" href="${esc(day.link)}" target="_blank" rel="noopener noreferrer">Open site</a><button class="btn" type="button" data-act="save">${icon('bookmark', store.has(day.key) ? 'on' : '')}<span>${store.has(day.key) ? 'Saved' : 'Save'}</span></button></div></article>
    <ul class="sites">${rest.map(s => row(s, { where: true })).join('')}</ul></div></section>
  <section class="block"><div class="bh"><h2>Starter kits</h2><p>Short lists of sites, in the order to use them.</p></div>${kitRows()}</section>
  ${setup()}`;
}
const kitRows = () => `<ul class="kitrows">${db.kits.map(k => { const n = store.steps(k.id).size; return `<li><a href="#kit-${k.id}"><span class="t"><b>${esc(k.title)}</b><small>${esc(k.line)}</small></span><span class="favs">${k.steps.slice(0, 6).map(x => fav(x.site)).join('')}</span><span class="c">${n ? `${n} of ${k.steps.length} done` : plural(k.steps.length, 'site')}</span>${icon('next')}</a></li>`; }).join('')}</ul>`;
const setup = () => `<section class="block"><div class="bh"><h2>Browser essentials</h2><p>Tools worth having before you try new sites.</p></div>
  <ul class="tools5">${db.setup.map(s => `<li data-key="${esc(s.key)}"><a href="${esc(s.link)}" target="_blank" rel="noopener noreferrer">${fav(s)}<b>${esc(s.name)}</b><i>${esc(s.tag)}</i><span>${esc(s.blurb)}</span></a></li>`).join('')}</ul></section>`;

/* ---------- a topic, or all of them ---------- */
export function category(id) {
  const c = catOf[id], here = of(id), groups = Object.keys(GROUPS[id]).filter(g => here.some(s => s.group === g));
  return frame(topics(id), `${head({ title: c.label, text: `${esc(c.line)} ${plural(here.length, 'site')}.`, img: id })}
  <div class="tools">${field('filter', `Filter ${plural(here.length, 'site')}`)}${sortPick}${btn('random', 'Random site', 'shuffle', ` data-from="${id}"`)}</div>
  ${groups.length > 1 ? `<div class="chips" role="group" aria-label="Sections"><button type="button" class="chip" data-g="" aria-pressed="true">All</button>${groups.map(g => `<button type="button" class="chip" data-g="${esc(g)}" aria-pressed="false">${esc(GROUPS[id][g])}</button>`).join('')}</div>` : ''}
  <div id="list">${list(id)}</div>`);
}
const group = (title, n, body, more = '') => `<section class="group"><div class="bh"><h2>${title}</h2><span class="c">${n}</span></div>${body}${more}</section>`;
const sites = (v, o) => `<ul class="sites">${v.map(s => row(s, o)).join('')}</ul>`;
export function list(id, text = '', g = '') {
  const words = fold(text).trim().split(/\s+/).filter(Boolean);
  const src = db.sites.filter(s => s.cat === id && (!g || s.group === g) && words.every(w => s.hay.includes(w)));
  const by = new Map(); for (const k of Object.keys(GROUPS[id])) by.set(k, []); for (const s of src) { if (!by.has(s.group)) by.set(s.group, []); by.get(s.group).push(s); }
  const out = [...by].filter(([, v]) => v.length).map(([k, v]) => { v = sorted(once(v)); return group(esc(groupName({ cat: id, group: k })), v.length, sites(v, { words })); }).join('');
  return out || empty('No matches in this topic', 'Try fewer letters, or <button class="link" type="button" data-act="find">search all topics</button>.');
}
export function all(text = '') {
  return frame(topics('all'), `${head({ title: 'All sites', text: `${total()} sites in ${CATS.length} topics.`, img: 'all' })}
  <div class="tools">${field('filter', 'Filter all sites', text)}${sortPick}${btn('random', 'Random site', 'shuffle')}</div>
  <div id="list">${allList(text)}</div>`);
}
export function allList(text = '') {
  if (text.trim()) {
    const r = search(text, 200), v = store.sort === 'shelf' ? r.sites : sorted(r.sites);
    return r.total ? `${r.guess ? `<p class="fine">No results for \u201c${esc(text)}\u201d. Showing results for \u201c${esc(r.guess)}\u201d.</p>` : ''}${group('Results', r.total, sites(v, { words: r.words, where: true }))}` : empty('No results', 'Try a shorter word, or search by what the site does.');
  }
  return CATS.map(c => { const v = sorted(of(c.id)); return group(`<a href="#${c.id}">${esc(c.label)}</a>`, v.length, sites(v.slice(0, 6)), v.length > 6 ? `<p class="all"><a href="#${c.id}">See all ${v.length} in ${esc(c.label)}</a></p>` : ''); }).join('');
}

/* ---------- saved, shared and recent ---------- */
export function saved(folder = null, order = 'mine', arrange = false) {
  const here = store.in(folder), f = folder && store.folder(folder), any = store.saved.length || store.folders.length;
  const show = order === 'az' ? [...here].sort((a, b) => fold(a.name).localeCompare(fold(b.name))) : order === 'new' ? [...here].sort((a, b) => b.at - a.at) : here;
  const name = f ? f.name : folder === '' ? 'Unsorted' : 'Saved', opt = (v, t) => `<option value="${v}"${order === v ? ' selected' : ''}>${t}</option>`;
  const main = `${head({ title: name, text: any ? (here.length ? `${plural(here.length, 'site')}, kept in this browser.` : 'No sites here yet.') : 'Sites you save are kept here, in this browser.', acts: f ? btn('sharefolder', 'Share', 'share', here.length ? '' : ' disabled') + btn('renamefolder', 'Rename', 'pen') + btn('dropfolder', 'Delete', 'trash') : btn('newfolder', 'New folder', 'plus') + btn('backup', 'Back up', 'save') })}
  ${store.broken ? '<p class="warn">This browser isn\u2019t letting Parchive store anything, so saved sites will be gone when you close the tab. Private windows often do this.</p>' : ''}
  ${show.length > 1 ? `<div class="tools"><label class="pick">Sort <select data-act="savedsort">${opt('mine', 'My order')}${opt('new', 'Newest first')}${opt('az', 'A to Z')}</select></label>${order === 'mine' ? btn('arrange', arrange ? 'Done' : 'Reorder', arrange ? 'check' : 'menu', ` aria-pressed="${arrange}"`) : ''}</div>` : ''}
  ${show.length ? `<ul class="sites kept">${show.map((s, i) => row({ ...s, sub: s.note || s.sub }, { tail: arrange ? `<button class="ib" type="button" data-act="mv" data-d="-1" aria-label="Move ${esc(s.name)} up"${i ? '' : ' disabled'}>${icon('up')}</button><button class="ib" type="button" data-act="mv" data-d="1" aria-label="Move ${esc(s.name)} down"${i < show.length - 1 ? '' : ' disabled'}>${icon('down')}</button>` : '' })).join('')}</ul>`
    : any ? empty('Nothing in this folder yet', 'Open the details of a saved site and choose this folder.')
      : empty('Nothing saved yet', `Select the bookmark ${icon('bookmark')} next to any site to save it. You can then sort saved sites into folders, add notes, and share a folder as a link.`, '<a class="btn hot" href="#all">Browse all sites</a><a class="btn" href="#kits">See starter kits</a>')}`;
  return frame(library(folder == null ? '*' : folder), main);
}
export function shared(p) {
  const v = p.keys.map(k => db.byKey.get(k)).filter(Boolean), gone = p.keys.length - v.length;
  return frame(library('shared'), `${head({ title: p.name || 'Shared folder', text: v.length ? `A folder someone shared with you. ${plural(v.length, 'site')}.${gone ? ` ${plural(gone, 'more site')} ${gone === 1 ? 'is' : 'are'} no longer listed.` : ''}` : 'Someone shared this folder with you, but its sites are no longer listed here.', acts: v.length ? `<button class="btn hot" type="button" data-act="keepshared">${icon('bookmark')}Save all ${v.length}</button>` : '<a class="btn" href="#all">Browse all sites</a>' })}${v.length ? sites(v, { where: true }) : ''}`);
}
export function recent() {
  const r = store.recent;
  return frame(library('recent'), `${head({ title: 'Recently opened', text: r.length ? `The last ${plural(r.length, 'site')} you opened from Parchive. This list stays in this browser.` : 'Sites you open from Parchive are listed here, in this browser only.', acts: r.length ? btn('forget', 'Clear list', 'trash') : '' })}
  ${r.length ? sites(r.map(s => ({ ...s, sub: `Opened ${ago(s.at)}${s.n > 1 ? `, ${s.n} times in total` : ''}` }))) : empty('Nothing opened yet', 'Open any site and it will show up here, so you can find it again.', '<a class="btn hot" href="#all">Browse all sites</a>')}`);
}

/* ---------- starter kits ---------- */
export function kits(id) {
  const k = db.kits.find(x => x.id === id), list = side('Starter kits', [link('#kits', 'All kits', db.kits.length, !k), ...db.kits.map(x => link('#kit-' + x.id, x.title, store.steps(x.id).size ? `${store.steps(x.id).size}/${x.steps.length}` : x.steps.length, x === k))]);
  if (!k) return frame(list, `${head({ title: 'Starter kits', text: 'Short lists of sites for getting something done, in the order to use them. Your progress is kept in this browser.' })}${kitRows()}`);
  const done = store.steps(k.id), n = k.steps.length, d = Math.min(done.size, n), kept = k.steps.every(x => store.has(x.site.key));
  return frame(list, `${head({ title: k.title, text: esc(k.line), img: k.topic, acts: `<button class="btn${kept ? '' : ' hot'}" type="button" data-act="savekit"${kept ? ' disabled' : ''}>${icon('bookmark', kept ? 'on' : '')}${kept ? 'All saved' : `Save all ${n}`}</button>` })}
  <div data-kit="${k.id}"><p class="prog"><progress max="${n}" value="${d}" aria-label="Progress"></progress><span>${d} of ${n} done</span></p>
  <ol class="steps">${k.steps.map((x, i) => `<li class="site${done.has(i) ? ' done' : ''}" data-key="${esc(x.site.key)}"><button class="tick" type="button" role="checkbox" data-act="step" data-i="${i}" aria-checked="${done.has(i)}" aria-label="Done with ${esc(x.site.name)}"><span>${icon('check')}</span></button><a href="${esc(x.site.link)}" target="_blank" rel="noopener noreferrer">${fav(x.site)}<span class="tx"><b>${i + 1}. ${esc(x.site.name)}</b><small>${esc(x.why)}</small></span></a>${saveBtn(x.site)}<button class="ib" type="button" data-act="more" aria-label="Details for ${esc(x.site.name)}">${icon('more')}</button></li>`).join('')}</ol></div>`);
}

/* ---------- glossary ---------- */
export async function words(text = '', cat = '') {
  await glossary(); const used = CATS.filter(c => db.terms.some(t => t.cat === c.id)), n = id => folded(db.terms.filter(t => !id || t.cat === id)).length;
  const b = (id, name) => `<li><button type="button" data-gcat="${id}"${id === cat ? ' aria-current="page"' : ''}>${esc(name)}<span>${n(id)}</span></button></li>`;
  return frame(side('Glossary topics', [b('', 'All words'), ...used.map(c => b(c.id, c.label))]), `${head({ title: 'Glossary', text: 'Words you will come across on these sites, explained in plain language.' })}
  <div class="tools">${field('gfilter', 'Look up a word', text)}</div><div id="list">${wordList(text, cat)}</div>`);
}
export function wordList(text = '', cat = '') {
  const w = fold(text).trim(), hit = db.terms.filter(t => (!cat || t.cat === cat) && (!w || t.low.includes(w) || w.length > 2 && fold(t.def).includes(w))).sort((a, b) => w ? (b.low.startsWith(w) - a.low.startsWith(w)) : 0), by = new Map();
  for (const v of folded(hit)) { const c = v[0].at[0], l = w ? '' : /[a-z]/.test(c) ? c.toUpperCase() : '#'; if (!by.has(l)) by.set(l, []); by.get(l).push(v); }
  if (!hit.length) return empty('No words match', 'Try a shorter part of the word.');
  const one = m => `<div data-t="${m[0].i}"><dt>${mark(m[0].term, w ? [w] : null)}</dt>${m.map(t => `<dd>${m.length > 1 ? `<span>${esc(catOf[t.cat].label)}:</span> ` : ''}${esc(t.def)}</dd>`).join('')}</div>`;
  return `${w ? '' : `<nav class="letters" aria-label="Letters">${[...by.keys()].map(l => `<button type="button" data-act="letter" data-l="${l}">${l}</button>`).join('')}</nav>`}<div class="terms">${[...by].map(([l, v]) => `<section${l ? ` id="g-${l === '#' ? '0' : l}"` : ''}>${l ? `<h2>${l}</h2>` : ''}<dl>${v.map(one).join('')}</dl></section>`).join('')}</div>`;
}

/* ---------- about ---------- */
export const about = () => frame(topics(''), `${head({ title: 'About Parchive' })}
  <div class="prose"><p>Parchive is a curated directory of ${total()} websites in ${CATS.length} topics. It is part of Parchrome.</p>
  <h2>The sites it links to</h2><p>Every link goes to a website that someone else runs. Parchive doesn\u2019t host their content and doesn\u2019t check them for safety. Being listed isn\u2019t a recommendation, so use your own judgement and follow the law where you live.</p>
  <h2>What is stored about you</h2><p>There are no accounts. Your saved sites, folders, notes, kit progress and recently opened list are kept in this browser and are not sent to Parchive. Clearing your browser data removes them, so make a backup if you want to keep them.</p><p>The small site icons are loaded from Google\u2019s icon service, so Google can see that this page asked for them.</p>
  <h2>Moving to another browser</h2><p>Save a backup file here, then load it on the other device. You can also save everything as a normal bookmarks file.</p><div class="acts">${btn('backup', 'Back up saved sites', 'save')}${btn('keys', 'Keyboard shortcuts', 'keys')}</div></div>`);
