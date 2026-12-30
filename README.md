# blaneware.github.io

Static, Google-indexable local quote-matching sites served at [https://blaneware.github.io/](https://blaneware.github.io/).

- `/orange-beach-seawall/` — Orange Beach and Gulf Shores seawall and bulkhead
- `/coastal-bend-seawall/` — Coastal Bend seawall and bulkhead
- `/417-refrigeration/` — 417 commercial refrigeration
- `/rgv-crane-rental/` and `/rgv-crane-rental/es/` — RGV crane and heavy rigging
- `/amarillo-crane-rental/` — Panhandle crane and rigging
- `/trial-alarm/` — Subscription Reminder, the indexable reminder site. After the repository is renamed, `/trial-alarm/` forwards to `/subscription-reminder/` and keeps the path and query.

Quote and partner forms post JSON to the matching `apps.grok.bot` intake APIs. GitHub Pages deploys from `main` through `.github/workflows/pages.yml`.

Regenerate pages with `python3 scripts/generate_sites.py`. Verify with `python3 scripts/verify_sites.py`.
