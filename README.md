# Parchive

A curated list of useful websites (610 of them), moved out of Parchrome's old Web Resources section.

Plain HTML/CSS/JS, no build step. Light and dark follow the visitor's device; the header band takes the colour of the open category.

- `site/sites.json`: every site (`name`, `link`, `icon`, `sub`, `cat`, `group`, `keywords`). Add a site here, never in the HTML.
- `site/app.js`: draws the list, the category tabs and the search. Category colours (`CATS`) and readable group names (`GROUPS`) live at the top.
- `site/style.css`: the whole look.

Run it: `cd site && python -m http.server 8000`, then open http://localhost:8000 (opening the file directly won't load the JSON).
