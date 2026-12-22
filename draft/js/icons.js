// One icon set: 24 by 24, a single 1.6 line, round ends. Only the bookmark is ever filled, and only when something is saved.
const I = {
  search: '<circle cx="11" cy="11" r="6.5"/><path d="M16 16l4.5 4.5"/>',
  home: '<path d="M4 11l8-7 8 7v9h-5.5v-6h-5v6H4z"/>',
  grid: '<rect x="4" y="4" width="6.5" height="6.5" rx="1"/><rect x="13.5" y="4" width="6.5" height="6.5" rx="1"/><rect x="4" y="13.5" width="6.5" height="6.5" rx="1"/><rect x="13.5" y="13.5" width="6.5" height="6.5" rx="1"/>',
  bookmark: '<path d="M6.5 4h11v16L12 15.8 6.5 20z"/>',
  folder: '<path d="M3.5 6.5a1 1 0 0 1 1-1h5l2 2.5h8a1 1 0 0 1 1 1V18a1 1 0 0 1-1 1h-15a1 1 0 0 1-1-1z"/>',
  list: '<path d="M9 6.5h11M9 12h11M9 17.5h11M4 6.5h1M4 12h1M4 17.5h1"/>',
  book: '<path d="M12 6.5C10 5 7 4.6 4 5v13c3-.4 6 0 8 1.5 2-1.5 5-1.9 8-1.5V5c-3-.4-6 0-8 1.5zM12 6.5v13"/>',
  clock: '<circle cx="12" cy="12" r="8"/><path d="M12 7.5V12l3 2"/>',
  shuffle: '<path d="M3.5 17h3c4.5 0 6-10 10.5-10h3.5M3.5 7h3c1.7 0 2.9 1.4 3.9 3M13.5 14c1 1.7 2 3 3.5 3h3.5M18 4.5L20.5 7 18 9.5M18 14.5l2.5 2.5-2.5 2.5"/>',
  copy: '<rect x="8.5" y="8.5" width="11.5" height="11.5" rx="1.5"/><path d="M15.5 8.5V5.5A1.5 1.5 0 0 0 14 4H5.5A1.5 1.5 0 0 0 4 5.5V14a1.5 1.5 0 0 0 1.5 1.5h3"/>',
  share: '<path d="M12 15V4M8 7.5L12 3.5l4 4M7 11.5H5.5V20h13v-8.5H17"/>',
  more: '<path d="M6 12h.01M12 12h.01M18 12h.01" stroke-width="2.4"/>',
  close: '<path d="M6 6l12 12M18 6L6 18"/>',
  back: '<path d="M14.5 5.5L8 12l6.5 6.5"/>', next: '<path d="M9.5 5.5L16 12l-6.5 6.5"/>', down: '<path d="M5.5 9.5L12 16l6.5-6.5"/>', up: '<path d="M5.5 14.5L12 8l6.5 6.5"/>',
  check: '<path d="M5 12.5l4.5 4.5L19 7.5"/>', plus: '<path d="M12 5v14M5 12h14"/>',
  trash: '<path d="M4.5 7h15M9.5 7V4.5h5V7M6.5 7l.8 13h9.4l.8-13M10.5 11v5M13.5 11v5"/>',
  pen: '<path d="M4.5 19.5l1-4.5L16 4.5l3.5 3.5L9 18.5zM13.5 7l3.5 3.5"/>',
  save: '<path d="M12 4v11M8 11.5l4 4 4-4M4.5 19.5h15"/>', open: '<path d="M12 15.5V4.5M8 8.5l4-4 4 4M4.5 19.5h15"/>',
  info: '<circle cx="12" cy="12" r="8"/><path d="M12 11v5M12 8h.01"/>',
  keys: '<rect x="3" y="6.5" width="18" height="11" rx="1.5"/><path d="M7 10.5h.01M11 10.5h.01M15 10.5h.01M8.5 14h7"/>',
  menu: '<path d="M4 7h16M4 12h16M4 17h16"/>',
};
export const icon = (n, c = '') => `<svg class="i ${c}" viewBox="0 0 24 24" aria-hidden="true">${I[n] || ''}</svg>`;
document.querySelectorAll('[data-icon]').forEach(e => e.insertAdjacentHTML('afterbegin', icon(e.dataset.icon)));
