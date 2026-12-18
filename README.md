# Parcurate

A curated list of useful websites (610 of them), moved out of Parchrome's old Web Resources section.

This is a mockup: plain HTML/CSS/JS, no build step. The real design comes later.

- `site/sites.json`: every site (`name`, `link`, `icon`, `sub`, `cat`, `group`, `keywords`). Add a site here, never in the HTML.
- `site/app.js`: draws the list, the category tabs and the search.

Run it: `cd site && python -m http.server 8000`, then open http://localhost:8000 (opening the file directly won't load the JSON).
