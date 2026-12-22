# Parchive

A hand-sorted vault of useful websites (610 of them), part of Parchrome.

Plain HTML, CSS and JavaScript. No build step, no server code, no libraries. It runs on any static host.

## Run it

`cd site && python -m http.server 8000`, then open http://localhost:8000. Opening the file directly won't load the lists.

Checks: `node test/logic.mjs` (saved sites, folders, backups, search, and that no cracked, repack or torrent site ends up on the front page or in a kit).

## Change things

| To change | Edit |
| --- | --- |
| The sites | `site/sites.json` (`name`, `link`, `icon`, `sub`, `cat`, `group`, `keywords`) |
| Category names and group names | `CATS` and `GROUPS` in `site/js/data.js` |
| What the front page may pick from (strip, daily pick, random site) | `PICKS` and `NOT_PICKED` in `site/js/data.js` |
| What the raven says | `SAYS` in `site/js/mascots.js` |
| Starter kits, the setup list, the glossary | `site/data/*.json` |
| Colours, type, spacing | the top of `site/style.css` |

A new site shows up by itself in its category, in search and in "Everything". Icons that fail to load fall back to the first letter.

## How it is put together

- `index.html` holds the frame: header, gate, dialogs, dock.
- `app.js` reads the address (`#gaming`, `#stash`, `#kit-chess`) and draws that page.
- `js/pages.js` one function per page. `js/ui.js` rows, buttons, messages. `js/search.js` the search list. `js/store.js` everything a visitor keeps.
- `js/guard.js` the raven. Its head was rendered from 39 angles plus a depth map; WebGL bends between the nearest ones, so it turns smoothly. Without WebGL it steps between the angles, and with reduced motion on it holds still.
- `js/icons.js` the interface icons, `art/` the mark, stone, raven and the relic for each category.

What a visitor saves stays in their own browser (`localStorage`). They can back it up to a file, export it for any browser's bookmarks, or share a folder as a link. Syncing between devices by itself would need a server, so it isn't there.

## The art

Everything drawn here is original. The source is in `art/` at the top of the repo: shapes are carved as maths in Python (`sdf.py`, `raven.py`, `vault.py`), the raven's 2,400 or so feathers are laid one by one (`plume.py`), everything is lit and rendered in Blender (`scene.py`, `relics.py`), then packed for the web (`pack.py`). You only need it to redraw something.

Type: Grenze Gotisch and Hanken Grotesk, both under the SIL Open Font License (`site/fonts/`).
