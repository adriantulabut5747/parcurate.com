// Every site lives in sites.json ({ name, link, icon, sub, cat, group, keywords }); this page only draws it.
// Add a category: one line in CATS and its group names in GROUPS. A group missing from GROUPS shows its raw id.
{
const CATS = [
  { id: 'all', label: 'All' },
  { id: 'ai', label: 'AI Tools' },
  { id: 'movies', label: 'Movies' },
  { id: 'anime', label: 'Anime' },
  { id: 'asiandrama', label: 'Asian Drama' },
  { id: 'manga', label: 'Manga' },
  { id: 'gaming', label: 'Gaming' },
  { id: 'webgaming', label: 'Web Games' },
  { id: 'music', label: 'Music' },
  { id: 'parcode', label: 'Parcode' },
  { id: 'torrenting', label: 'Torrents' },
  { id: 'fun', label: 'Fun' },
];
const GROUPS = {
  ai: { official: 'Chatbots', multimodel: 'Many models in one place', search: 'AI search and research', tts: 'Text to speech', videogen: 'Video generators', imagegen: 'Image generators', audiogen: 'Music and audio generators', voicechanger: 'Voice changers', voiceremoval: 'Vocal removers', prompts: 'Prompts' },
  movies: { free: 'Free streaming', premium: 'Subscriptions', general: 'Video platforms', discovery: 'Find something to watch', watchparty: 'Watch parties', magnet: 'Magnet links', subtitle: 'Subtitles', converter: 'Converters', downloader: 'Downloaders' },
  anime: { free: 'Free streaming', premium: 'Subscriptions', cartoon: 'Cartoons', general: 'Video platforms' },
  asiandrama: { free: 'Free streaming', premium: 'Subscriptions', general: 'Video platforms' },
  manga: { free: 'Manga', general: 'Comics' },
  gaming: { general: 'Stores and platforms', free: 'Free games', mods: 'Mods', emulation: 'Emulators', infocompat: 'Info and compatibility', gamingtools: 'Tools' },
  webgaming: { free: 'Browser games', chess: 'Chess', cubing: 'Speedcubing' },
  music: { playlist: 'Playlists', ytmusic: 'YouTube Music mixes', tools: 'Music tools', guitar: 'Guitar', converter: 'Converters', mods: 'Modded apps', apps: 'Apps' },
  parcode: { courses: 'Courses', css: 'CSS', js: 'JavaScript playgrounds', games: 'Coding games', vcs: 'Version control', editors: 'Online editors', uilibs: 'UI libraries', design: 'Design', api: 'APIs', cheatsheets: 'Cheat sheets', hosting: 'Hosting', aitools: 'AI for coding' },
  torrenting: { free: 'Torrent sites', paid: 'Game deals' },
  fun: { toys: 'Toys', creative: 'Make something', learn: 'Learn something' },
};
const PREVIEW = 8; // sites per category on the All tab before "Show all"

const $ = id => document.getElementById(id);
const tabs = $('tabs'), list = $('list'), q = $('q'), box = $('box'), count = $('count'), title = $('title'), main = $('main');
const byId = Object.fromEntries(CATS.map(c => [c.id, c]));
const esc = s => String(s ?? '').replace(/[&<>"']/g, ch => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[ch]));
let sites = [], cat = 'all';

const host = u => { try { return new URL(u).hostname.replace(/^www\./, ''); } catch { return ''; } };
const letter = n => (String(n).match(/[A-Za-z0-9]/) || ['•'])[0].toUpperCase();

function hit(text, words) {
  text = String(text || '');
  const i = words ? text.toLowerCase().indexOf(words) : -1;
  if (i < 0) return esc(text);
  return esc(text.slice(0, i)) + '<mark>' + esc(text.slice(i, i + words.length)) + '</mark>' + esc(text.slice(i + words.length));
}

function row(s, words) {
  const icon = s.icon
    ? `<span class="ic"><img src="${esc(s.icon)}" alt="" width="22" height="22" loading="lazy" decoding="async" data-l="${esc(letter(s.name))}"></span>`
    : `<span class="ic l" aria-hidden="true">${esc(letter(s.name))}</span>`;
  return `<li><a href="${esc(s.link)}" target="_blank" rel="noopener noreferrer" title="${esc(host(s.link))}">${icon}<span class="tx"><b>${hit(s.name, words)}</b><small>${s.sub ? hit(s.sub, words) : `<i>${esc(host(s.link))}</i>`}</small></span></a></li>`;
}

function block(name, items, shown, words, moreId) {
  return `<section><h3>${esc(name)} <span>${items.length}</span></h3><ul>${shown.map(s => row(s, words)).join('')}</ul>` +
    (moreId ? `<button class="more" type="button" data-more="${moreId}">show all ${items.length} in ${esc(byId[moreId].label.toLowerCase())}</button>` : '') + '</section>';
}

function draw() {
  const raw = q.value.trim(), words = raw.toLowerCase(), C = byId[cat];
  box.classList.toggle('typing', !!raw);
  for (const b of tabs.children) b.setAttribute('aria-selected', b.dataset.cat === cat);
  list.setAttribute('aria-labelledby', 't-' + cat);
  const pool = sites.filter(s => (cat === 'all' || s.cat === cat) &&
    (!words || [s.name, s.sub, ...(s.keywords || [])].join(' ').toLowerCase().includes(words)));
  const path = '~/' + C.label.toLowerCase().replace(/\s+/g, '-');
  title.innerHTML = raw ? `${esc(path)} <em>grep "${esc(raw)}"</em>` : esc(path);
  count.textContent = raw ? `${pool.length} ${pool.length === 1 ? 'match' : 'matches'}` : `${pool.length} entries`;

  if (!pool.length) {
    list.innerHTML = `<div class="empty"><b>0 matches for “${esc(raw)}”</b>Try a shorter word${cat === 'all' ? '' : ', or search every category'}.<br><button type="button" id="reset">${cat === 'all' ? 'clear search' : 'search all categories'}</button></div>`;
    return;
  }
  let html = '';
  if (cat === 'all') {
    for (const c of CATS.slice(1)) {
      const items = pool.filter(s => s.cat === c.id);
      if (!items.length) continue;
      const cut = !raw && items.length > PREVIEW;
      html += block(c.label, items, cut ? items.slice(0, PREVIEW) : items, words, cut ? c.id : '');
    }
  } else {
    const order = Object.keys(GROUPS[cat] || {}), groups = {};
    for (const s of pool) (groups[s.group] ??= []).push(s);
    const rank = g => { const i = order.indexOf(g); return i < 0 ? 99 : i; };
    for (const g of Object.keys(groups).sort((a, b) => rank(a) - rank(b)))
      html += block(GROUPS[cat]?.[g] || g, groups[g], groups[g], words, '');
  }
  list.innerHTML = html;
}

function go(id, fromUser) {
  cat = byId[id] ? id : 'all';
  if (fromUser) history.replaceState(null, '', cat === 'all' ? location.pathname + location.search : '#' + cat);
  draw();
  $('t-' + cat)?.scrollIntoView({ block: 'nearest', inline: 'nearest' });
}
const toTop = () => { if (scrollY > main.offsetTop - 60) scrollTo({ top: main.offsetTop - 60 }); };

tabs.addEventListener('click', e => { const b = e.target.closest('button'); if (b) { go(b.dataset.cat, true); toTop(); } });
tabs.addEventListener('keydown', e => {
  if (e.key !== 'ArrowLeft' && e.key !== 'ArrowRight') return;
  const i = CATS.findIndex(c => c.id === cat) + (e.key === 'ArrowRight' ? 1 : -1);
  const next = CATS[(i + CATS.length) % CATS.length];
  go(next.id, true); $('t-' + next.id).focus();
});
list.addEventListener('click', e => {
  const m = e.target.closest('[data-more]');
  if (m) { go(m.dataset.more, true); toTop(); return; }
  if (e.target.id === 'reset') { if (cat !== 'all') go('all', true); else { q.value = ''; draw(); } q.focus(); }
});
// A favicon that fails to load becomes a letter tile in the category's colour.
list.addEventListener('error', e => {
  const img = e.target;
  if (img.tagName !== 'IMG') return;
  const tile = img.parentNode;
  tile.classList.add('l'); tile.setAttribute('aria-hidden', 'true'); tile.textContent = img.dataset.l;
}, true);
q.addEventListener('input', draw);
q.addEventListener('keydown', e => { if (e.key === 'Escape') { q.value = ''; draw(); } });
$('clear').addEventListener('click', () => { q.value = ''; draw(); q.focus(); });
addEventListener('keydown', e => {
  if (e.key === '/' && document.activeElement !== q && !e.ctrlKey && !e.metaKey && !e.altKey) { e.preventDefault(); q.focus(); }
});
addEventListener('hashchange', () => go(location.hash.slice(1) || 'all', false));

fetch('sites.json').then(r => r.json()).then(data => {
  sites = data;
  q.placeholder = `search ${sites.length} sites`;
  tabs.innerHTML = CATS.map(c => {
    const n = c.id === 'all' ? sites.length : sites.filter(s => s.cat === c.id).length;
    return `<button type="button" role="tab" id="t-${c.id}" data-cat="${c.id}" aria-controls="list" aria-selected="false">${esc(c.label)} <span>${n}</span></button>`;
  }).join('');
  go(location.hash.slice(1) || 'all', false);
}).catch(() => {
  list.innerHTML = '<p class="empty"><b>The index didn’t load</b>Reload the page to try again.</p>';
});
}
