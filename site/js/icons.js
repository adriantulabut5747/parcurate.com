// One hand-drawn icon set: 24 by 24, square cut ends, and a solid wedge (class w) where light would catch the stone.
const I = {
  search: '<path class="w" d="M10.5 7.2c1.5 1.7 1.5 4.9 0 6.600c-1.5-1.7-1.5-4.9 0-6.600z"/><path d="M10.5 3.500a7 7 0 1 0 0 14a7 7 0 0 0 0-14zM15.6 15.600L21 21"/>',
  gate: '<path class="w" d="M10.3 2.500h3.400l-.7 4h-2z"/><path d="M4 21V11a8 8 0 0 1 16 0v10M8 21V11.500a4 4 0 0 1 8 0V21M2.5 21h19"/>',
  wall: '<path class="w" d="M4.5 9.500V7a3 3 0 0 1 3-3z"/><path d="M3.5 10.500V7a3.5 3.5 0 0 1 7 0v3.500zM13.5 10.500V7a3.5 3.5 0 0 1 7 0v3.500zM3.5 21v-3.500a3.5 3.5 0 0 1 7 0V21zM13.5 21v-3.500a3.5 3.5 0 0 1 7 0V21z"/>',
  feather: '<path class="w" d="M20.5 3.500c-6 .2-10.5 3.5-11.8 8.500l-.7 4z"/><path d="M20.5 3.500C12 3.8 6.5 8.5 6.5 15.500v2c7.5.5 13-5 14-14zM3.5 20.500L15 9M9.5 17v-3.500M13 15.200V11"/>',
  chest: '<path class="w" d="M10 10.500h4v4.500h-4z"/><path d="M3.5 12V8.500l2.5-4h12l2.5 4V20h-17zM3.5 12H10M14 12h6.500M10 10.500h4V15h-4z"/>',
  ribbon: '<path class="w" d="M6.5 3.500h11V21L12 16.200z"/><path d="M6.5 3.500h11V21L12 16.200L6.5 21z"/>',
  folder: '<path class="w" d="M3.5 10h17l-1.5 9.500H4z"/><path d="M3.5 19.500V5h6l2 2.500h9v12zM3.5 11h17"/>',
  note: '<path class="w" d="M15 3.500L19.5 8H15z"/><path d="M4.5 3.500H15L19.5 8v12.500h-15zM8 11.500h8M8 15.500h5.5"/>',
  copy: '<path class="w" d="M4 4h5v5H4z"/><path d="M8.5 8.500H20V20H8.500zM15.5 8.500V4H4v11.500h4.5"/>',
  share: '<path class="w" d="M8 7.500l4-4.500l4 4.500z"/><path d="M12 5v10.500M7.5 11h-3v9.500h15V11h-3"/>',
  out: '<path class="w" d="M20.5 3.500V11L13 3.500z"/><path d="M10.5 5h-6v14.500H19v-6M11 13l7-7"/>',
  more: '<path class="w" d="M12 3l2 2-2 2-2-2zM12 10l2 2-2 2-2-2zM12 17l2 2-2 2-2-2z"/>',
  close: '<path d="M5 5l14 14M19 5L5 19"/>', back: '<path class="w" d="M3 12l6-5.500v11z"/><path d="M8 12h13"/>',
  next: '<path class="w" d="M21 12l-6-5.500v11z"/><path d="M16 12H3"/>', down: '<path d="M5 9l7 7 7-7"/>', up: '<path d="M5 15l7-7 7 7"/>',
  check: '<path d="M4 12.500l5.5 5.500L20.5 6"/>', plus: '<path d="M12 4v16M4 12h16"/>',
  trash: '<path class="w" d="M8 3h8v3H8z"/><path d="M3.5 6.500h17M5.5 6.500l1 14h11l1-14M10 10.500v6M14 10.500v6"/>',
  pen: '<path class="w" d="M3.5 20.500L5 15.500l3.5 3.500z"/><path d="M5 15.500L16.5 4L20 7.500L8.5 19M3.5 20.500l5-1.500L5 15.500zM14 6.500l3.5 3.5"/>',
  save: '<path class="w" d="M7 12l5 5.500l5-5.500z"/><path d="M12 3v10.500M4 15.500v5h16v-5"/>', open: '<path class="w" d="M7 9l5-5.500L17 9z"/><path d="M12 7.500V18M4 15.500v5h16v-5"/>',
  book: '<path class="w" d="M12 6.500C10 4.8 7 4.3 3.5 4.500V18c3.5-.2 6.5.3 8.5 2z"/><path d="M12 6.500C10 4.8 7 4.3 3.5 4.500V18c3.5-.2 6.5.3 8.5 2 2-1.7 5-2.2 8.5-2V4.500C17 4.3 14 4.8 12 6.500zM12 6.500V20"/>',
  satchel: '<path class="w" d="M3.5 8h17v3L12 15 3.5 11z"/><path d="M3.5 8h17v12.500h-17zM8.5 8V6a2.5 2.5 0 0 1 2.5-2.500h2A2.5 2.5 0 0 1 15.5 6v2M3.5 11L12 15l8.5-4M12 13.500v4"/>',
  key: '<path class="w" d="M8 5.500L11.5 9 8 12.5 4.5 9z"/><path d="M8 3.500L13.5 9 8 14.5 2.5 9zM12 10.500L21 19.500M17 15.500l-2.5 2.500M20 18.500l-2 2"/>',
  glass: '<path class="w" d="M8 20c.5-3 2-4.5 4-5.5 2 1 3.5 2.5 4 5.500z"/><path d="M4.5 3.500h15M4.5 20.500h15M6.5 3.500c0 5 3 6.5 5.5 8.5 2.5-2 5.5-3.5 5.5-8.500M6.5 20.500c0-5 3-6.5 5.5-8.5 2.5 2 5.5 3.5 5.5 8.5"/>',
  flame: '<path class="w" d="M12 20.500c-2.5 0-4-1.7-4-3.8 0-2 1.7-3 2.7-5.2 1.7 1.3 5.3 3 5.3 5.7 0 2-1.7 3.3-4 3.300z"/><path d="M12 20.500c-4 0-6.5-2.7-6.5-6.200C5.5 10 10 8 10.5 2.500c4 2 8 6.5 8 11.5 0 4-2.7 6.5-6.5 6.500z"/>',
};
export const icon = (n, c = '') => `<svg class="i ${c}" viewBox="0 0 24 24" aria-hidden="true">${I[n] || ''}</svg>`;
document.querySelectorAll('[data-icon]').forEach(e => e.insertAdjacentHTML('afterbegin', icon(e.dataset.icon)));
