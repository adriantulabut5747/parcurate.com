// Every site lives in sites.json ({ name, link, icon, sub, cat, group, keywords }); this page only draws it.
// Add a category: one line in CATS (c = header colour, d = darker-theme colour if c is too close to the dark ground)
// and its group names in GROUPS. A group missing from GROUPS shows its raw id.
{
const CATS = [
  { id: 'all', label: 'All', c: '#2b3140', d: '#363d50' },
  { id: 'ai', label: 'AI Tools', c: '#4338a8' },
  { id: 'movies', label: 'Movies', c: '#9b1c24' },
  { id: 'anime', label: 'Anime', c: '#a52a48' },
  { id: 'asiandrama', label: 'Asian Drama', c: '#7d3a96' },
  { id: 'manga', label: 'Manga', c: '#25252b', d: '#45454f' },
  { id: 'gaming', label: 'Gaming', c: '#1d6369' },
  { id: 'webgaming', label: 'Web Games', c: '#a33f15' },
  { id: 'music', label: 'Music', c: '#1f5ea0' },
  { id: 'parcode', label: 'Parcode', c: '#3f5168' },
  { id: 'torrenting', label: 'Torrents', c: '#6c4a2b' },
  { id: 'fun', label: 'Fun', c: '#7a5d0e' },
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
const themeMeta = document.querySelector('meta[name=theme-color]');
const dark = matchMedia('(prefers-color-scheme: dark)');
const byId = Object.fromEntries(CATS.map(c => [c.id, c]));
const esc = s => String(s ?? '').replace(/[&<>"']/g, ch => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[ch]));
let sites = [], cat = 'all';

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
  return `<li><a href="${esc(s.link)}" target="_blank" rel="noopener noreferrer">${icon}<span class="tx"><b>${hit(s.name, words)}</b><small>${hit(s.sub, words)}</small></span></a></li>`;
}

function block(name, items, shown, c, words, moreId) {
  return `<section style="--c:${c}"><h3>${esc(name)} <span>${items.length}</span></h3><ul>${shown.map(s => row(s, words)).join('')}</ul>` +
    (moreId ? `<button class="more" type="button" data-more="${moreId}">Show all ${items.length} in ${esc(byId[moreId].label)}</button>` : '') + '</section>';
}

function paint() {
  const C = byId[cat], root = document.documentElement.style;
  root.setProperty('--cat-l', C.c);
  root.setProperty('--cat-d', C.d || C.c);
  themeMeta.content = dark.matches ? (C.d || C.c) : C.c;
}

function draw() {
  const raw = q.value.trim(), words = raw.toLowerCase(), C = byId[cat];
  box.classList.toggle('typing', !!raw);
  paint();
  for (const b of tabs.children) b.setAttribute('aria-selected', b.dataset.cat === cat);
  list.setAttribute('aria-labelledby', 't-' + cat);
  const pool = sites.filter(s => (cat === 'all' || s.cat === cat) &&
    (!words || [s.name, s.sub, ...(s.keywords || [])].join(' ').toLowerCase().includes(words)));
  title.textContent = raw ? `Results in ${cat === 'all' ? 'all categories' : C.label}` : (cat === 'all' ? 'All sites' : C.label);
  count.textContent = raw ? `${pool.length} ${pool.length === 1 ? 'site matches' : 'sites match'} “${raw}”` : `${pool.length} sites`;

  if (!pool.length) {
    list.innerHTML = `<div class="empty"><b>No sites match “${esc(raw)}”</b>Try a shorter word${cat === 'all' ? '' : ', or search every category'}.<br><button type="button" id="reset">${cat === 'all' ? 'Clear search' : 'Search all categories'}</button></div>`;
    return;
  }
  let html = '';
  if (cat === 'all') {
    for (const c of CATS.slice(1)) {
      const items = pool.filter(s => s.cat === c.id);
      if (!items.length) continue;
      const cut = !raw && items.length > PREVIEW;
      html += block(c.label, items, cut ? items.slice(0, PREVIEW) : items, c.c, words, cut ? c.id : '');
    }
  } else {
    const order = Object.keys(GROUPS[cat] || {}), groups = {};
    for (const s of pool) (groups[s.group] ??= []).push(s);
    const rank = g => { const i = order.indexOf(g); return i < 0 ? 99 : i; };
    for (const g of Object.keys(groups).sort((a, b) => rank(a) - rank(b)))
      html += block(GROUPS[cat]?.[g] || g, groups[g], groups[g], C.c, words, '');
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
dark.addEventListener?.('change', paint);

fetch('sites.json').then(r => r.json()).then(data => {
  sites = data;
  q.placeholder = `Search ${sites.length} sites`;
  tabs.innerHTML = CATS.map(c => {
    const n = c.id === 'all' ? sites.length : sites.filter(s => s.cat === c.id).length;
    return `<button type="button" role="tab" id="t-${c.id}" data-cat="${c.id}" aria-controls="list" aria-selected="false">${esc(c.label)} <span>${n}</span></button>`;
  }).join('');
  go(location.hash.slice(1) || 'all', false);
}).catch(() => {
  list.innerHTML = '<p class="empty"><b>The list didn’t load</b>Reload the page to try again.</p>';
});
}
