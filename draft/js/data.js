// Everything the site knows: sites.json (one entry per site), the glossary, the starter kits and the setup list.
// To add a topic: one line in CATS, its group names in GROUPS, and one picture in art/topics (id.webp).
export const CATS = [
  { id: 'ai', label: 'AI tools', line: 'Chatbots, image and video generators, voices, search and prompts.' },
  { id: 'movies', label: 'Movies', line: 'Streaming, finding something to watch, watch parties and subtitles.' },
  { id: 'anime', label: 'Anime', line: 'Anime streaming, subscriptions and classic cartoons.' },
  { id: 'asiandrama', label: 'Asian drama', line: 'K-dramas, C-dramas and the services that stream them.' },
  { id: 'manga', label: 'Manga', line: 'Manga, manhwa and comics you can read in the browser.' },
  { id: 'gaming', label: 'Gaming', line: 'Stores, mods, emulators and tools for PC and console players.' },
  { id: 'webgaming', label: 'Web games', line: 'Games that run in a browser tab, plus chess and speedcubing.' },
  { id: 'music', label: 'Music', line: 'Playlists, music tools, guitar tabs and tuners.' },
  { id: 'parcode', label: 'Coding', line: 'Courses, editors, libraries, design and hosting for people who code.' },
  { id: 'torrenting', label: 'Torrents', line: 'Torrent indexes and price trackers for PC games.' },
  { id: 'fun', label: 'Fun', line: 'Small websites made to play with, create on and learn from.' },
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

// What the front page and Random site may pick from. Everything else is still listed and searchable.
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
    low: fold(s.name), hay: fold([s.name, s.sub, host(s.link), s.cat, catOf[s.cat]?.label, GROUPS[s.cat]?.[s.group], ...(s.keywords || [])].join(' ')),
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
  if (!db.terms) db.terms = (await json('data/glossary.json')).map(([term, def, cat], i) => ({ term, def, cat, i, low: fold(term), at: fold(term).replace(/^[^a-z0-9]+/, '') })).sort((a, b) => a.at.localeCompare(b.at));
  return db.terms;
}

// The same picks for everyone on the same day, without a server: the site of the day first, then one from each of the other topics.
const mix = n => { n = Math.imul(n, 2654435761) >>> 0; n ^= n >>> 15; n = Math.imul(n, 2246822519) >>> 0; return (n ^ n >>> 13) >>> 0; };
export function today(n = 9, d = new Date()) {
  const day = d.getFullYear() * 372 + d.getMonth() * 31 + d.getDate(), lead = db.picks.filter(s => s.sub && s.cat !== 'torrenting'), first = lead[mix(day) % lead.length], out = [first];
  const topics = CATS.filter(c => c.id !== first.cat && c.id !== 'torrenting').map(c => [mix(day + c.id.length * 7919 + c.id.charCodeAt(0) * 104729), c.id]).sort((a, b) => a[0] - b[0]);
  for (const [h, id] of topics) { const pool = db.picks.filter(s => s.cat === id); if (pool.length && out.length < n) out.push(pool[h % pool.length]); }
  return out;
}
export function similar(s, n = 4) {
  const tags = new Set(s.tags);
  return db.sites.filter(o => o.key !== s.key && o.cat === s.cat && o.group === s.group)
    .map(o => [o.tags.filter(t => tags.has(t)).length + (o.i > s.i ? .5 : 0) - Math.abs(o.i - s.i) / 1000, o]).sort((a, b) => b[0] - a[0]).slice(0, n).map(x => x[1]);
}
