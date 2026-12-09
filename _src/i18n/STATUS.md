# Language support: paused

Work in progress, kept on this branch for a later project.

Done
- Build support: `_src/i18n.py`, language folders (/es/, /tl/, /zh/, /id/, /vi/, /ar/),
  language switcher in the header, hreflang tags, sitemap alternates, Arabic set to right-to-left.
- Translations of all 611 texts: Spanish (es), Tagalog (tl), Chinese Simplified (zh).
  Machine-written by Claude; a native speaker should review them.

Still to do
- Translate into Indonesian (id), Vietnamese (vi) and Arabic (ar).
  Untranslated texts fall back to English, so those pages are mostly English for now.
- Capture app screenshots in each language from app.hoiplofje.nl (test account) and save them as
  /assets/img/<lang>/<same file name>.webp; the build picks them up automatically.
- Check every language at desktop and phone width, especially Arabic (right-to-left).
- Decide how to publish: merge after the English multi-page site is live.

Workflow: edit `source/<lang>.tsv` (id|translation per line), run `python3 source/tsv2json.py <lang>`
from `_src/i18n/` (adjust its paths), then `python3 _src/build.py`.
