// Who stands where. To use one mascot everywhere, put the same name three times.
// If the one at the gate changes, change the preloaded picture in index.html too.
export const WHO = { gate: 'cerberus', fetch: 'raven', stash: 'raccoon' };
export const VOICE = {
  cerberus: { none: 'All three heads looked. Nothing by that name.', fetch: 'Cerberus dug this up', stash: 'Nobody gets past him. Your sites stay in this browser.', empty: 'Three heads, nothing to guard. Save a site and give them something to do.' },
  raven: { none: 'The raven checked every shelf. Nothing by that name.', fetch: 'The raven brought you this', stash: 'The raven keeps the list. Your sites stay in this browser.', empty: 'The raven\u2019s satchel is empty. Save a site and it goes in here.' },
  raccoon: { none: 'Went through the whole heap. Nothing by that name.', fetch: 'Look what the raccoon found', stash: 'The raccoon sits on it. Your sites stay in this browser.', empty: 'Nothing to sit on yet. Save a site and the raccoon will look after it.' },
};
