# How this site is built

The site is plain HTML: one folder per page (`/about/index.html`, `/features/dutch-lessons/index.html`, ...).
Those files are generated. Don't edit them by hand; edit the sources here and rebuild.

- `pages/` — the page designs, copied from the Hoi Plofje design canvas
- `features.json` — the one list of features (name, one-liner, icon, URL). It fills the menu,
  the footer, the features page, the home grid and every "Keep going" block.
- `images.json` — maps canvas image ids to the files in `/assets/img/`
  A wide screenshot is unreadable on a phone: give it a close-up with
  `<picture><source media="(max-width:640px)" srcset="/_blob/<id>">...</picture>`
- `build.py` — turns the above into the finished pages, `404.html` and `sitemap.xml`

Rebuild after any change:

    python3 _src/build.py

Shared styles are in `/assets/css/site.css`, the menu script in `/assets/js/site.js`.
GitHub Pages skips this `_src` folder, so none of it is published.
