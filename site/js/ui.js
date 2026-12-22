// Small helpers every page shares: building elements, site icons, site rows and the message at the bottom.
import { icon } from './icons.js';
import { store } from './store.js';
import { db, catOf, host } from './data.js';
export const $ = (s, r = document) => r.querySelector(s);
export const esc = s => String(s ?? '').replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
export const html = (t) => { const e = document.createElement('template'); e.innerHTML = t.trim(); return e.content.firstElementChild; };
export const calm = matchMedia('(prefers-reduced-motion: reduce)');
export const inPreview = !!globalThis.claude;             // the preview page can't save files or load other sites' pictures

const letter = n => (String(n).replace(/^the\s+/i, '').match(/[A-Za-z0-9]/) || ['?'])[0].toUpperCase();
export const fav = (s, c = '') => `<span class="fav ${c}" data-l="${esc(letter(s.name))}">${s.icon ? `<img src="${esc(s.icon.replace(/^\//, ''))}" alt="" width="32" height="32" loading="lazy" decoding="async" referrerpolicy="no-referrer">` : ''}</span>`;
// a missing picture leaves the carved letter behind it
document.addEventListener('error', e => { if (e.target.matches?.('.fav img')) e.target.remove(); }, true);
document.addEventListener('load', e => { if (e.target.matches?.('.fav img')) e.target.parentNode.classList.add('has'); }, true);

export const mark = (text, words) => {
  text = String(text ?? ''); if (!words?.length) return esc(text);
  const low = text.toLowerCase(), cut = []; for (const w of words) { const i = low.indexOf(w); if (i >= 0) cut.push([i, i + w.length]); }
  cut.sort((a, b) => a[0] - b[0]); let o = '', at = 0; for (const [a, b] of cut) { if (a < at) continue; o += esc(text.slice(at, a)) + '<mark>' + esc(text.slice(a, b)) + '</mark>'; at = b; } return o + esc(text.slice(at));
};
export const saveBtn = s => { const on = store.has(s.key); return `<button class="ib save" type="button" data-act="save" aria-pressed="${on}" aria-label="${on ? 'Remove' : 'Save'} ${esc(s.name)}">${icon('ribbon')}</button>`; };
export const row = (s, { words, tail = '', where = false } = {}) => `<li class="site" data-key="${esc(s.key)}">
  <a href="${esc(s.link)}" target="_blank" rel="noopener noreferrer">${fav(s)}<span class="tx"><b>${mark(s.name, words)}</b><small>${where && catOf[s.cat] ? esc(catOf[s.cat].label) + (s.sub ? ', ' : '') : ''}${s.sub ? mark(s.sub.replace(/\s•\s/g, ', '), words) : where && catOf[s.cat] ? '' : esc(host(s.link))}</small></span>${store.opened(s.key) ? '<span class="seen">Opened</span>' : ''}</a>
  ${tail || `${saveBtn(s)}<button class="ib" type="button" data-act="more" aria-label="More about ${esc(s.name)}">${icon('more')}</button>`}</li>`;
export const find = k => db.byKey.get(k) || store.item(k) || store.opened(k) || db.setup.find(s => s.key === k);

let gone; const box = $('#toast');
// an open dialog covers the page and blocks presses on it, so the message sits inside the top one
export const seat = () => { const to = [...document.querySelectorAll('dialog[open]')].pop() || document.body; if (box.parentNode !== to) to.append(box); };
export function toast(text, undo) {
  seat(); clearTimeout(gone); box.innerHTML = `<p>${esc(text)}</p>${undo ? '<button type="button">Undo</button>' : ''}`; box.classList.add('on');
  if (undo) $('button', box).onclick = () => { undo(); box.classList.remove('on'); };
  gone = setTimeout(() => box.classList.remove('on'), undo ? 6000 : 3000);
}
export async function copy(text, said = 'Copied') { try { await navigator.clipboard.writeText(text); toast(said); return true; } catch { toast('Your browser blocked copying. Select the text and copy it yourself.'); return false; } }
export function saveFile(name, text, type) {
  if (inPreview) return copy(text, 'The preview can\u2019t save files, so it\u2019s on your clipboard.');
  const a = document.createElement('a'); a.href = URL.createObjectURL(new Blob([text], { type })); a.download = name; a.click(); setTimeout(() => URL.revokeObjectURL(a.href), 4000); toast(`Saved ${name}`);
}
export const ago = t => { const m = (Date.now() - t) / 6e4; return m < 2 ? 'just now' : m < 60 ? `${m | 0} minutes ago` : m < 120 ? 'an hour ago' : m < 1440 ? `${m / 60 | 0} hours ago` : m < 2880 ? 'yesterday' : m < 43200 ? `${m / 1440 | 0} days ago` : new Date(t).toLocaleDateString(undefined, { day: 'numeric', month: 'short', year: 'numeric' }); };
export const plural = (n, one, many = one + 's') => `${n} ${n === 1 ? one : many}`;
