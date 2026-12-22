// Everything the site knows: sites.json (one entry per site), the glossary, the starter kits and the setup list.
// To add a category: one line in CATS, its group names in GROUPS, and two pictures in art/relics (name-dim.webp, name-lit.webp).
export const CATS = [
  { id: 'ai', label: 'AI tools', line: 'Chatbots, picture makers, voices, and a few things nobody asked for.' },
  { id: 'movies', label: 'Movies', line: 'What to watch, where to watch it and how to watch it together.' },
  { id: 'anime', label: 'Anime', line: 'New shows, old shows and a shelf of cartoons.' },
  { id: 'asiandrama', label: 'Asian drama', line: 'Clear the weekend. You said one episode.' },
  { id: 'manga', label: 'Manga', line: 'Manga, manhwa and comics, all for reading in the browser.' },
  { id: 'gaming', label: 'Gaming', line: 'Stores, mods, emulators and the tools around them.' },
  { id: 'webgaming', label: 'Web games', line: 'Plays in the tab you already have open. Chess and cubing live here too.' },
  { id: 'music', label: 'Music', line: 'Playlists, tuners, tabs, and help with that song stuck in your head.' },
  { id: 'parcode', label: 'Parcode', line: 'Learn it, build it, break it, put it online.' },
  { id: 'torrenting', label: 'Torrents', line: 'Torrent sites and game price trackers. Read the glossary before you go in.' },
  { id: 'fun', label: 'Fun', line: 'No use at all. That is the point.' },
];
export const GROUPS = {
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

// What the front page, "Fetch me a site" and site of the day may pick from. Everything else is still listed and searchable.
const PICKS = {
  ai: ['official', 'multimodel', 'search', 'tts', 'videogen', 'imagegen', 'audiogen', 'voicechanger', 'voiceremoval', 'prompts'],
  parcode: Object.keys(GROUPS.parcode), webgaming: Object.keys(GROUPS.webgaming), fun: Object.keys(GROUPS.fun),
  music: ['playlist', 'ytmusic', 'tools', 'guitar'], gaming: ['general', 'mods', 'infocompat', 'gamingtools'],
  movies: ['discovery', 'premium', 'watchparty'], anime: ['premium'], asiandrama: ['premium'], torrenting: ['paid'],
};
const NOT_PICKED = new Set(['Sci-Bot', 'L1B3RT4S', 'Leaked Prompts', 'ChatGPT System Prompt']);

export const catOf = Object.fromEntries(CATS.map(c => [c.id, c]));
export const groupName = s => GROUPS[s.cat]?.[s.group] || s.group || '';
export const host = u => { try { return new URL(u).hostname.replace(/^www\./, ''); } catch { return ''; } };
export const keyOf = u => String(u).replace(/^https?:\/\/(www\.)?/, '').replace(/\/$/, '');
export const fold = s => String(s ?? '').normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase();

export const db = { sites: [], byKey: new Map(), byName: new Map(), picks: [], kits: [], setup: [], terms: null };

const json = async f => { const r = await fetch(f); if (!r.ok) throw new Error(f); return r.json(); };

export async function load() {
  const [sites, kits, setup] = await Promise.all([json('sites.json'), json('data/kits.json'), json('data/setup.json')]);
  db.sites = sites.map((s, i) => ({
    ...s, i, key: keyOf(s.link), host: host(s.link), tags: (s.keywords || []).map(k => String(k).toLowerCase()),
    low: fold(s.name), hay: fold([s.name, s.sub, host(s.link), catOf[s.cat]?.label, GROUPS[s.cat]?.[s.group], ...(s.keywords || [])].join(' ')),
  }));
  for (const s of db.sites) { if (!db.byKey.has(s.key)) db.byKey.set(s.key, s); if (!db.byName.has(s.name)) db.byName.set(s.name, s); }
  const seen = new Set();
  db.picks = db.sites.filter(s => PICKS[s.cat]?.includes(s.group) && !NOT_PICKED.has(s.name) && !seen.has(s.key) && seen.add(s.key));
  db.kits = kits.map(k => ({ ...k, steps: k.steps.map(([n, why]) => ({ site: db.byName.get(n), why })).filter(x => x.site) }));
  db.setup = setup.map(s => ({ ...s, key: keyOf(s.link), host: host(s.link), sub: s.tag, cat: '', group: '', tags: [] }));
}
/* The same word is explained once per topic in the file. Looking at every topic at once, near-copies fold into one and only real second meanings stay. */
const wordsOf = t => new Set(fold(t.def).split(/[^a-z0-9]+/).filter(w => w.length > 3));
const alike = (a, b) => { const A = wordsOf(a), B = wordsOf(b); let n = 0; for (const w of A) n += B.has(w); return n / Math.min(A.size, B.size) >= .3; };
export function folded(terms) {
  const by = new Map();
  for (const t of terms) { const k = t.low.replace(/[^a-z0-9]/g, ''), v = by.get(k); if (!v) by.set(k, [t]); else if (!v.some(o => alike(o, t))) v.push(t); }
  return [...by.values()];
}
export async function glossary() {
  if (!db.terms) db.terms = (await json('data/glossary.json')).map(([term, def, cat], i) => ({ term, def, cat, i, low: fold(term) })).sort((a, b) => a.low.localeCompare(b.low));
  return db.terms;
}

// The same pick for everyone on the same day, without a server.
export function ofTheDay(d = new Date()) {
  let n = Math.imul(d.getFullYear() * 372 + d.getMonth() * 31 + d.getDate(), 2654435761) >>> 0; n ^= n >>> 15; n = Math.imul(n, 2246822519) >>> 0; n ^= n >>> 13;
  return db.picks[(n >>> 0) % db.picks.length];
}
export function similar(s, n = 4) {
  const tags = new Set(s.tags);
  return db.sites.filter(o => o.key !== s.key && o.cat === s.cat && o.group === s.group)
    .map(o => [o.tags.filter(t => tags.has(t)).length + (o.i > s.i ? .5 : 0) - Math.abs(o.i - s.i) / 1000, o]).sort((a, b) => b[0] - a[0]).slice(0, n).map(x => x[1]);
}
