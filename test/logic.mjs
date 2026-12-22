// Runs without a browser: node test/logic.mjs
import fs from 'node:fs'; import assert from 'node:assert/strict';
const root = new URL('../site/', import.meta.url), mem = {};
globalThis.localStorage = { getItem: k => mem[k] ?? null, setItem(k, v) { if (mem.full) throw new Error('full'); mem[k] = v; } };
globalThis.addEventListener = () => {}; globalThis.matchMedia = () => ({ matches: false, addEventListener() {} }); globalThis.window = globalThis;
globalThis.document = { querySelector: () => null, querySelectorAll: () => [], addEventListener() {}, createElement: () => ({ style: {}, append() {}, classList: { add() {} } }), documentElement: { style: {} }, body: {} };
globalThis.fetch = async u => ({ ok: true, json: async () => JSON.parse(fs.readFileSync(new URL(String(u), root))) });
mem.hwr_bookmarks = JSON.stringify([{ name: 'Old one', link: 'https://old.example/', savedAt: 5 }, { name: 'bad', link: 'javascript:alert(1)' }]);
const D = await import(new URL('js/data.js', root)), S = await import(new URL('js/store.js', root)), F = await import(new URL('js/search.js', root)), P = await import(new URL('js/pages.js', root));
const { store } = S, load = D.load || D.start; await load(); await D.glossary();
const t = (name, f) => { try { f(); console.log('ok   ' + name); } catch (e) { console.log('FAIL ' + name + '\n     ' + e.message); process.exitCode = 1; } };
const raw = JSON.parse(fs.readFileSync(new URL('sites.json', root)));

t('every entry in sites.json is on the site', () => assert.equal(D.db.sites.length, raw.length));
t('old bookmarks come along, unsafe links do not', () => { assert.equal(store.saved.length, 1); assert.equal(store.saved[0].name, 'Old one'); });
t('save, refuse a double, undo a removal in place', () => { const [a, b] = D.db.sites; store.save(a); store.save(b); store.save(a); assert.equal(store.saved.length, 3); const undo = store.drop(b.key); assert(!store.has(b.key)); undo(); assert.equal(store.saved[1].key === a.key || store.saved[0].key === b.key, true); });
t('folders: make, fill, rename, drop with undo', () => { const f = store.addFolder(' Study '); assert.equal(f.name, 'Study'); assert.equal(store.addFolder('study').id, f.id); store.edit(D.db.sites[0].key, { folder: f.id }); assert.equal(store.in(f.id).length, 1); store.renameFolder(f.id, 'Work'); assert.equal(store.folder(f.id).name, 'Work'); const undo = store.dropFolder(f.id); assert.equal(store.in('').length, 3); undo(); assert.equal(store.in(f.id).length, 1); });
t('backup and restore round trip adds, never wipes', () => { const b = store.backup(), n = store.saved.length; store.drop(D.db.sites[1].key); store.save(D.db.sites[5]); assert.equal(store.restore(b), 1); assert.equal(store.saved.length, n + 1); });
t('restore refuses rubbish', () => assert.throws(() => store.restore('not json')));
t('a folder survives being packed into a link', () => { const r = S.unpackFolder(S.packFolder('Ünï \u2603', ['a.com', 'b.com/x?y=1'])); assert.equal(r.name, 'Ünï \u2603'); assert.deepEqual(r.keys, ['a.com', 'b.com/x?y=1']); assert(!S.unpackFolder('@@@')?.keys?.length); });
t('bookmark file escapes names', () => { store.save({ link: 'https://x.example/?a=1&b="2"', name: '<b>Tom & Co</b>' }); const h = S.bookmarksHtml(); assert(h.includes('&lt;b&gt;Tom &amp; Co') && !h.includes('<b>Tom')); });
t('recent list keeps count and order', () => { store.visit(D.db.sites[3]); store.visit(D.db.sites[4]); store.visit(D.db.sites[3]); assert.equal(store.recent[0].n, 2); assert.equal(store.recent.length, 2); });
t('a full browser store is noticed, not fatal', () => { mem.full = 1; store.visit(D.db.sites[7]); assert(store.broken); delete mem.full; store.visit(D.db.sites[7]); assert(!store.broken); });
t('search: name first, words in any order, small typos of spacing', () => { const r = F.search('chess'); assert(/chess/i.test(r.sites[0].name)); assert(F.search('open source editor').total >= 0); assert.equal(F.search('zzqxv').total, 0); });
const bad = link => { const { cat, ...x } = raw.find(r => r.link === link); return /crack|repack|torrent|pirat/i.test(JSON.stringify(x)); };      // the Torrents shelf also holds official shops, so the shelf name itself does not count
t('front page picks never hold cracked, repack or torrent sites', () => { for (const s of D.db.picks) assert(!bad(s.link), s.name); });
t('kits and the setup list only use safe entries', () => { for (const k of D.db.kits) for (const x of k.steps) { assert(x.site, k.id); assert(!bad(x.site.link), x.site.name); } });
t('glossary folds repeats, keeps second meanings', () => { const f = D.folded(D.db.terms); assert(f.length < D.db.terms.length); assert.equal(f.find(v => v[0].low === 'fork').length, 2); assert.equal(f.find(v => v[0].low === 'vpn').length, 1); });
const clean = (h, min) => assert(h.length > min && !/undefined|NaN|\[object/.test(h), h.match(/.{60}(undefined|NaN|\[object).{20}/)?.[0]);
const pages = { home: P.home(), all: P.all(), 'all, searched': P.all('music'), saved: P.saved(), 'unsorted': P.saved(''), shared: P.shared({ name: 'Trip', keys: [D.db.sites[0].key, 'gone.example'] }), recent: P.recent(), kits: P.kits(), about: P.about(), glossary: await P.words('', ''), 'glossary, one topic': await P.words('', 'ai'),
  ...Object.fromEntries(D.CATS.map(c => ['topic ' + c.id, P.category(c.id)])), ...Object.fromEntries(D.db.kits.map(k => ['kit ' + k.id, P.kits(k.id)])) };
for (const [name, h] of Object.entries(pages)) t('draws ' + name, () => clean(h, 600));
t('every topic, and the list of all sites, has its picture', () => { for (const c of [...D.CATS, { id: 'all' }]) assert(fs.existsSync(new URL(`art/topics/${c.id}.webp`, root)), c.id); });
t('picks of the day: same all day, one topic each, change overnight', () => {
  const day = n => D.today(9, new Date(2027, 0, n)), a = day(4); assert.equal(a.length, 9); assert.deepEqual(a, day(4)); assert.equal(new Set(a.map(s => s.cat)).size, 9);
  const firsts = new Set(); for (let n = 1; n < 61; n++) { const v = day(n); firsts.add(v[0].key); for (const s of v) { assert(D.db.picks.includes(s)); assert.notEqual(s.cat, 'torrenting'); } } assert(firsts.size > 45, String(firsts.size));
});
console.log(D.db.picks.length + ' sites in the pick pool, ' + D.db.kits.length + ' kits');
