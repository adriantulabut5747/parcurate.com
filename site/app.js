// Every site lives in sites.json ({ name, link, icon, sub, cat, group, keywords }); this page only draws it.
const CATS = { all: 'All', ai: 'AI Tools', anime: 'Anime', asiandrama: 'Asian Drama', gaming: 'Gaming', webgaming: 'Web Games', manga: 'Manga', movies: 'Movies', music: 'Music', parcode: 'Parcode', torrenting: 'Torrents', fun: 'Fun' };
const tabs = document.getElementById('tabs'), grid = document.getElementById('grid'), q = document.getElementById('q'), count = document.getElementById('count');
let sites = [], cat = 'all';

for (const [id, label] of Object.entries(CATS)) {
  const b = document.createElement('button');
  b.textContent = label;
  b.onclick = () => { cat = id; draw(); };
  b.dataset.cat = id;
  tabs.append(b);
}

function draw() {
  const words = q.value.trim().toLowerCase();
  const shown = sites.filter(s => (cat === 'all' || s.cat === cat) &&
    (!words || [s.name, s.sub, ...(s.keywords || [])].join(' ').toLowerCase().includes(words)));
  for (const b of tabs.children) b.setAttribute('aria-pressed', b.dataset.cat === cat);
  count.textContent = shown.length + ' sites';
  grid.replaceChildren(...shown.map(s => {
    const a = document.createElement('a');
    a.href = s.link; a.target = '_blank'; a.rel = 'noopener noreferrer';
    const img = new Image(); img.src = s.icon; img.alt = ''; img.loading = 'lazy';
    const text = document.createElement('span');
    const name = document.createElement('b'); name.textContent = s.name;
    const sub = document.createElement('small'); sub.textContent = s.sub || '';
    text.append(name, sub);
    a.append(img, text);
    return a;
  }));
}

q.oninput = draw;
fetch('sites.json').then(r => r.json()).then(list => { sites = list; draw(); })
  .catch(() => { count.textContent = "Couldn't load the list."; });
