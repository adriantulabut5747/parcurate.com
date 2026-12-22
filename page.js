import { Guard, caret } from './guard.js';
import { MASCOTS, SCALE } from './mascots.js';
const $ = s => document.querySelector(s), el = (t, p = {}, ...c) => { const n = Object.assign(document.createElement(t), p); n.append(...c); return n; };
const CATS = { ai: 'AI', movies: 'Movies', anime: 'Anime', asiandrama: 'Asian drama', manga: 'Manga', gaming: 'Gaming', webgaming: 'Web games', music: 'Music', parcode: 'Coding', torrenting: 'Torrenting', fun: 'Fun' };
const names = Object.keys(MASCOTS), scene = $('#scene'), guard = new Guard(scene, 'art/'), q = $('#q'), out = $('#out'), stage = $('#stage');
let who = null, sites = [], front = 'A';
fetch('sites.json').then(r => r.json()).then(d => { sites = d; if (q.value) search(); });

const tabs = names.map(k => { const b = el('button', { type: 'button', id: 't-' + k }, el('img', { src: `art/${k}.svg`, alt: '', width: 34, height: 34 }), MASCOTS[k].name); b.setAttribute('role', 'tab'); b.setAttribute('aria-controls', 'stage'); b.onclick = () => { location.hash = k; pick(k, true); }; return b; });
$('#tabs').append(...tabs);
$('#tabs').onkeydown = e => { const d = { ArrowRight: 1, ArrowLeft: -1 }[e.key]; if (d) { const i = (names.indexOf(who) + d + names.length) % names.length; tabs[i].focus(); tabs[i].click(); } };

async function pick(k, tapped) {
  if (k === who) return; who = k; const m = MASCOTS[k];
  document.body.dataset.who = k; tabs.forEach((b, i) => { b.setAttribute('aria-selected', names[i] === k); b.tabIndex = names[i] === k ? 0 : -1; });
  $('#name').textContent = m.name; $('#line').textContent = m.line; q.placeholder = m.ask; clear(); q.value = ''; rate(m); small(k, m);
  if (tapped && stage.getBoundingClientRect().bottom < innerHeight * .4) scrollTo({ top: 0, behavior: matchMedia('(prefers-reduced-motion: reduce)').matches ? 'auto' : 'smooth' });
  scene.classList.add('swap'); const next = front === 'A' ? 'B' : 'A', img = $('#plate' + next); img.src = `art/${k}.webp`;
  try { await Promise.all([img.decode(), guard.load(k)]); } catch { if (who === k) $('#line').textContent = m.line + ' (The picture didn\u2019t load. Tap the name again.)'; if (who === k) who = null; return; }
  if (who !== k) return; $('#plate' + front).classList.remove('on'); img.classList.add('on'); front = next;
  await guard.show(k); scene.classList.remove('swap');
  names.forEach(n => { if (n !== k) { new Image().src = `art/${n}.webp`; } });
}

function rate(m) {
  $('#rh').textContent = `${m.name}, rated honestly`; $('#total').textContent = m.total; $('#why').textContent = m.why; $('#weak').textContent = m.weak;
  if (!$('#bars').children.length) $('#bars').append(...SCALE.map(s => el('div', {}, el('dt', { textContent: s }), el('dd', { className: 'bar' }, el('i')), el('dd', { className: 'n' }))));
  [...$('#bars').children].forEach((d, i) => { d.querySelector('i').style.width = m.marks[i] * 10 + '%'; d.querySelector('.n').textContent = m.marks[i]; });
}
function small(k, m) {
  const pic = (s, n) => el('img', { src: s, alt: '', width: n, height: n });
  const fig = (t, ...c) => el('figure', {}, ...c, el('figcaption', { textContent: t }));
  $('#sizes').replaceChildren(fig('App icon', el('div', { className: 'app' }, pic(`art/${k}-app.webp`, 104))), fig('Logo mark', pic(`art/${k}.svg`, 96)), fig('64, 32 and 16 pixels', el('div', { className: 'row' }, pic(`art/${k}.svg`, 64), pic(`art/${k}.svg`, 32), pic(`art/${k}.svg`, 16))), fig('Browser tab', el('div', { className: 'tab' }, pic(`art/${k}.svg`, 16), 'Parchive')));
}
$('#jobs').append(...names.map(k => el('li', {}, el('img', { src: `art/${k}-card.webp`, alt: '', loading: 'lazy' }), el('b', { textContent: MASCOTS[k].job[0] }), el('span', { textContent: MASCOTS[k].job[1] }))));

const row = s => { const a = el('a', { className: 'site', href: s[1], target: '_blank', rel: 'noopener noreferrer' }, el('i', { textContent: s[0].replace(/^the /i, '')[0].toUpperCase(), ariaHidden: 'true' }), el('span', {}, el('b', { textContent: s[0] }), el('small', { textContent: s[3] || CATS[s[2]] }))); return a; };
const list = a => el('ul', {}, ...a.map(s => el('li', {}, row(s))));
const clear = () => { out.replaceChildren(); guard.puzzled(false); };
function search() {
  const words = q.value.trim().toLowerCase().split(/\s+/).filter(Boolean); if (!words.length) return clear();
  const hit = []; for (const s of sites) { const n = s[0].toLowerCase(), hay = `${n} ${s[3]} ${CATS[s[2]]} ${s[4]}`.toLowerCase(); if (words.every(w => hay.includes(w))) hit.push([n.startsWith(words[0]) ? 0 : n.includes(words[0]) ? 1 : 2, s]); }
  hit.sort((a, b) => a[0] - b[0]); guard.puzzled(!hit.length);
  out.replaceChildren(hit.length ? list(hit.slice(0, 3).map(h => h[1])) : el('p', { className: 'empty', textContent: MASCOTS[who]?.none || 'Nothing by that name.' }));
}
const eye = () => guard.look(...caret(q));
q.oninput = () => { search(); eye(); guard.nod(); }; q.onfocus = eye; q.onblur = () => guard.look(null); q.onkeyup = eye;

const pool = () => sites.filter(s => s[5]), seen = [];
$('#fetch').onclick = async () => {
  if (!sites.length) return; q.value = ''; clear(); await guard.call(); const f = $('.flash'); f.classList.remove('go'); void f.offsetWidth; f.classList.add('go');
  const p = pool().filter(s => !seen.includes(s[1])), s = p[Math.random() * p.length | 0]; seen.push(s[1]); if (seen.length > 60) seen.shift();
  const l = list([s]); l.classList.add('got'); out.replaceChildren(l);
};
$('#none').onclick = async () => { clear(); q.value = ''; for (const c of 'zxqvj') { q.value += c; search(); eye(); guard.nod(); await new Promise(r => setTimeout(r, 90)); } };

addEventListener('pointermove', e => { if (e.pointerType === 'mouse' && document.activeElement !== q && scrollY < innerHeight) guard.look(e.clientX, e.clientY); }, { passive: true });
stage.addEventListener('pointerdown', e => { if (e.pointerType !== 'mouse' && !e.target.closest('.front')) guard.look(e.clientX, e.clientY); });

const note = $('#sent'), choices = [...names.map(k => [MASCOTS[k].name, `I pick ${MASCOTS[k].name} as the Parchive mascot.`]), ['All three', 'Keep all three Parchive mascots, each with a job.']];
const btns = choices.map(([t]) => el('button', { type: 'button', textContent: t, hidden: true })); $('#choices').append(...btns);
globalThis.claude?.use?.('room').then(async room => {
  const can = await room?.canSendToClaudeSession?.().catch(() => 'off'), deliver = 'userActivation' in MessageEvent.prototype ? 'send' : 'stage';
  btns.forEach((b, i) => { b.hidden = can !== 'available'; b.onclick = () => { note.textContent = ''; room.sendToClaudeSession({ choice: choices[i][1] }, { deliver }).then(() => { note.textContent = 'Check the channel.'; }).catch(() => { note.textContent = 'This may not have reached Claude.'; }); }; });
}).catch(() => {});

const want = () => names.includes(location.hash.slice(1)) ? location.hash.slice(1) : names[0];
addEventListener('hashchange', () => pick(want())); pick(want());
