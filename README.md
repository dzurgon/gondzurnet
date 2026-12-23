# ben.gondzur.net

Personal site of Benjamin Gondzur, built with [Zola](https://www.getzola.org/) **0.16.1** (newer Zola versions reject this config's language/taxonomy syntax) using a customized [papaya](https://github.com/justint/papaya) theme.

- `zola serve`: local preview at http://127.0.0.1:1111
- `deploy/publish.sh`: build and rsync `public/` to `~/docker/caddy/sites/ben`, which Caddy serves at https://ben.gondzur.net

Content lives in `content/` (`blog/`, `projects/`, `about/`); templates in `templates/`; styles in `sass/main.scss`.
- `deploy/pixelate.py [WIDTH] [NOISE]`: regenerate the pixel-art homepage banner (`static/banner-pixel.png`) from `static/banner.jpg` (defaults: 400 px wide, smaller = chunkier; grain 2.7, 0 = none)
