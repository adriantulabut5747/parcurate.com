# Parchive

A curated directory of useful websites, sorted by topic. Part of Parchrome.

Plain HTML, CSS and JavaScript. No build step, no server code, no libraries. It runs on any static host.

## Run it

`cd site && python -m http.server 8000`, then open http://localhost:8000. Opening the file directly won't load the lists.

Checks: `node test/logic.mjs` (saved sites, folders, backups, search, and that no cracked, repack or torrent site ends up on the front page or in a starter kit).

## Change things

| To change | Edit |
| --- | --- |
| The sites | `site/sites.json` (`name`, `link`, `icon`, `sub`, `cat`, `group`, `keywords`) |
| Topic names, their one-line descriptions, group names | `CATS` and `GROUPS` in `site/js/data.js` |
| What the front page and the random button may pick from | `PICKS` and `NOT_PICKED` in `site/js/data.js` |
| Starter kits, the setup list, the glossary | `site/data/*.json` |
| Colours, type sizes, spacing | the top of `site/style.css` |

A new site shows up by itself in its topic, in search and in "All sites". A link listed twice is shown and counted once. Icons that fail to load fall back to the first letter.

## How it is put together

- `index.html` holds the frame: header, front page search, dialogs, footer and the phone bar.
- `app.js` reads the address (`#gaming`, `#saved`, `#kit-chess`) and draws that page.
- `js/pages.js` has one function per page, all on the same template. `js/ui.js` rows, buttons, messages. `js/search.js` the search list. `js/store.js` everything a visitor keeps. `js/icons.js` the interface icons.
- `art/` the mark, the app icons, the raven and one picture per topic.

What a visitor saves stays in their own browser (`localStorage`). They can back it up to a file, export it for any browser's bookmarks, or share a folder as a link. Syncing between devices by itself would need a server, so it isn't there.

## The art

Everything drawn here is original. The source is in `art/` at the top of the repo. Shapes are carved as maths in Python (`sdf.py`, `raven.py`, `relics.py`, `vault.py`) and the raven's feathers are laid one by one (`plume.py`). `studio.py` photographs the models in Blender with the lights and materials from `rig.py` and `scene.py`, `pack.py` trims the pictures for the web, and `flat.py` draws the mark and the icons. You only need any of it to redraw something.

Type: Geist, under the SIL Open Font License (`site/fonts/`).
