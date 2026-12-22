// What a visitor keeps: folders, saved sites, notes, what they opened and how far they got in a kit.
// It lives in this browser only (localStorage). Nothing is sent anywhere.
import { keyOf } from './data.js';
const KEY = 'parchive', OLD = 'hwr_bookmarks', MAX_RECENT = 60;
const blank = () => ({ v: 1, folders: [], saved: [], recent: [], kits: {}, sort: 'shelf', onekey: true });
const subs = new Set(); let broken = false, state = read();

function read() {
  let s = blank();
  try { const raw = localStorage.getItem(KEY); if (raw) s = clean(JSON.parse(raw)); else s = adopt(s); } catch { broken = true; }
  return s;
}
function clean(o) {
  const b = blank(); if (!o || typeof o !== 'object') return b;
  const site = x => x && typeof x.link === 'string' && /^https?:\/\//i.test(x.link) && typeof x.name === 'string';
  const txt = (v, n) => typeof v === 'string' ? v.slice(0, n) : '';
  const folders = (Array.isArray(o.folders) ? o.folders : []).filter(f => f && f.id && typeof f.name === 'string').map(f => ({ id: String(f.id).replace(/[^\w-]/g, '').slice(0, 24), name: f.name.slice(0, 40) }));
  const ids = new Set(folders.map(f => f.id)), seen = new Set();
  const saved = (Array.isArray(o.saved) ? o.saved : []).filter(site).map(x => ({ key: keyOf(x.link), link: x.link, name: txt(x.name, 120), icon: /^(https?:)?\//i.test(x.icon || '') ? x.icon : '', sub: txt(x.sub, 160), cat: txt(x.cat, 24), note: txt(x.note, 400), folder: ids.has(x.folder) ? x.folder : '', at: +x.at || Date.now() })).filter(x => !seen.has(x.key) && seen.add(x.key));
  const recent = (Array.isArray(o.recent) ? o.recent : []).filter(site).map(x => ({ key: keyOf(x.link), link: x.link, name: txt(x.name, 120), icon: /^(https?:)?\//i.test(x.icon || '') ? x.icon : '', sub: txt(x.sub, 160), cat: txt(x.cat, 24), at: +x.at || 0, n: +x.n || 1 })).slice(0, MAX_RECENT);
  return { ...b, folders, saved, recent, kits: o.kits && typeof o.kits === 'object' ? o.kits : {}, sort: ['shelf', 'az', 'opened'].includes(o.sort) ? o.sort : 'shelf', onekey: o.onekey !== false };
}
function adopt(s) {                                       // bookmarks kept by the old Web Resources pages
  try { const old = JSON.parse(localStorage.getItem(OLD) || '[]'); if (old.length) return clean({ ...s, saved: old.map(b => ({ ...b, at: b.savedAt })) }); } catch {}
  return s;
}
function commit() { try { localStorage.setItem(KEY, JSON.stringify(state)); broken = false; } catch { broken = true; } subs.forEach(f => f()); }
addEventListener('storage', e => { if (e.key === KEY) { state = read(); subs.forEach(f => f()); } });

const pick = s => ({ key: s.key || keyOf(s.link), link: s.link, name: s.name, icon: s.icon || '', sub: s.sub || '', cat: s.cat || '' });
export const store = {
  on(f) { subs.add(f); return () => subs.delete(f); },
  get broken() { return broken; },
  get saved() { return state.saved; }, get folders() { return state.folders; }, get recent() { return state.recent; }, get sort() { return state.sort; },
  setSort(v) { state.sort = v; commit(); },
  get onekey() { return state.onekey; }, set onekey(v) { state.onekey = !!v; commit(); },
  has: k => state.saved.some(x => x.key === k), item: k => state.saved.find(x => x.key === k), folder: id => state.folders.find(f => f.id === id),
  opened: k => state.recent.find(x => x.key === k),
  in: id => id == null ? state.saved : state.saved.filter(x => x.folder === id),
  save(s, folder = '', note = '') { const p = pick(s), i = state.saved.findIndex(x => x.key === p.key); if (i >= 0) return state.saved[i]; const it = { ...p, note, folder, at: Date.now() }; state.saved.unshift(it); commit(); return it; },
  saveMany(list, folder = '') { let n = 0; for (const s of [...list].reverse()) { const p = pick(s), old = state.saved.find(x => x.key === p.key); if (old) { if (folder && !old.folder) old.folder = folder; continue; } state.saved.unshift({ ...p, note: s.note || '', folder, at: Date.now() }); n++; } commit(); return n; },
  drop(k) { const i = state.saved.findIndex(x => x.key === k); if (i < 0) return () => {}; const [it] = state.saved.splice(i, 1); commit(); return () => { if (!store.has(k)) { state.saved.splice(i, 0, it); commit(); } }; },
  edit(k, o) { const it = store.item(k); if (it) { Object.assign(it, o); commit(); } },
  move(k, d) { const a = state.saved, i = a.findIndex(x => x.key === k); if (i < 0) return; let j = i + d; while (a[j] && a[j].folder !== a[i].folder) j += d; if (!a[j]) return; [a[i], a[j]] = [a[j], a[i]]; commit(); },
  addFolder(name) { name = name.trim().slice(0, 40); if (!name) return null; const same = state.folders.find(f => f.name.toLowerCase() === name.toLowerCase()); if (same) return same; const f = { id: Math.random().toString(36).slice(2, 9), name }; state.folders.push(f); commit(); return f; },
  renameFolder(id, name) { const f = store.folder(id); if (f && name.trim()) { f.name = name.trim().slice(0, 40); commit(); } },
  dropFolder(id) { const i = state.folders.findIndex(f => f.id === id); if (i < 0) return () => {}; const [f] = state.folders.splice(i, 1), keys = state.saved.filter(x => x.folder === id).map(x => x.key); state.saved.forEach(x => { if (x.folder === id) x.folder = ''; }); commit(); return () => { state.folders.splice(i, 0, f); state.saved.forEach(x => { if (keys.includes(x.key)) x.folder = id; }); commit(); }; },
  visit(s) { const p = pick(s), i = state.recent.findIndex(x => x.key === p.key), n = i < 0 ? 1 : state.recent.splice(i, 1)[0].n + 1; state.recent.unshift({ ...p, at: Date.now(), n }); state.recent.length = Math.min(state.recent.length, MAX_RECENT); commit(); },
  forget() { const old = state.recent; state.recent = []; commit(); return () => { state.recent = old; commit(); }; },
  step(kit, i) { const a = new Set(state.kits[kit] || []); a.has(i) ? a.delete(i) : a.add(i); state.kits[kit] = [...a]; commit(); },
  steps: kit => new Set(Array.isArray(state.kits[kit]) ? state.kits[kit] : []),
  backup: () => JSON.stringify({ app: 'Parchive', ...state }, null, 1),
  restore(text) {                                         // adds to what is there, never wipes it
    const o = clean(JSON.parse(text)), map = {}; let n = 0;
    for (const f of o.folders) map[f.id] = store.addFolder(f.name)?.id || '';
    for (const x of [...o.saved].reverse()) if (!store.has(x.key)) { state.saved.unshift({ ...x, folder: map[x.folder] || '' }); n++; }
    commit(); return n;
  },
};

// A file any browser can import as bookmarks.
export function bookmarksHtml() {
  const e = s => String(s).replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
  const line = (x, p) => `${p}<DT><A HREF="${e(x.link)}" ADD_DATE="${Math.round(x.at / 1000)}">${e(x.name)}</A>\n${x.note ? `${p}<DD>${e(x.note)}\n` : ''}`;
  let o = '<!DOCTYPE NETSCAPE-Bookmark-file-1>\n<META HTTP-EQUIV="Content-Type" CONTENT="text/html; charset=UTF-8">\n<TITLE>Bookmarks</TITLE>\n<H1>Bookmarks</H1>\n<DL><p>\n  <DT><H3>Parchive</H3>\n  <DL><p>\n';
  for (const f of state.folders) { o += `    <DT><H3>${e(f.name)}</H3>\n    <DL><p>\n`; store.in(f.id).forEach(x => { o += line(x, '      '); }); o += '    </DL><p>\n'; }
  store.in('').forEach(x => { o += line(x, '    '); }); return o + '  </DL><p>\n</DL><p>\n';
}
// A folder packed into a link: only the name and which sites, so whoever opens it sees them from this site's own list.
export const packFolder = (name, keys) => btoa(String.fromCharCode(...new TextEncoder().encode(JSON.stringify([name, ...keys])))).replace(/\+/g, '-').replace(/\//g, '_').replace(/=+$/, '');
export function unpackFolder(t) {
  try { const a = JSON.parse(new TextDecoder().decode(Uint8Array.from(atob(t.replace(/-/g, '+').replace(/_/g, '/')), c => c.charCodeAt(0)))); if (Array.isArray(a) && a.every(x => typeof x === 'string')) return { name: a[0].slice(0, 40), keys: a.slice(1, 200) }; } catch {} return null;
}
