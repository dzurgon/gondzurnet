# ben.gondzur.net

Personal site of Benjamin Gondzur, built with [Zola](https://www.getzola.org/) **0.16.1** (newer Zola versions reject this config's language/taxonomy syntax) using a customized [papaya](https://github.com/justint/papaya) theme.

- `zola serve`: local preview at http://127.0.0.1:1111
- `deploy/publish.sh`: build and rsync `public/` to `~/docker/caddy/sites/ben`, which Caddy serves at https://ben.gondzur.net

Content lives in `content/` (`blog/`, `projects/`, `about/`); templates in `templates/`; styles in `sass/main.scss`.
- `deploy/apod.py`: refreshes `apod.json` (NASA Astronomy Picture of the Day, read from science.nasa.gov/apod/) for the footer widget. Runs hourly from the user crontab and writes straight into `~/docker/caddy/sites/ben/`; `publish.sh` leaves that file alone. Log: `~/.local/state/gondzurnet-apod.log`
