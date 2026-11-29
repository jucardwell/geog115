# GEOG 115: Geospatial Technologies, Maps, and Society (Spring 2027)

Course website, built with Quarto and published to GitHub Pages on every push to `main`.
Structure and styles follow the GEOG 391 site.

## Editing

- **Schedule:** `course/schedule.csv`. One row per class day. `kind` is `class`, `activity`, `project`, `off` or `final`.
  `before` takes `ep:1-5` for Card-ography episodes or plain text. `due` uses names from `course/assignments.csv`.
  `link` names the page with that day's activity instructions.
- **Course facts** (meeting time, room, office hours): `_variables.yml`.
- **Podcast episodes:** `course/episodes.csv`.
- **Assignment and activity pages:** the `.qmd` files at the top level (for example `maps_in_the_wild.qmd`).
- **Slides (optional):** drop `slides/2027-01-06.pdf` (or `.pptx`) and it is linked on the schedule once that day arrives.
- **Title-band background:** `python3 scripts/make_background.py` redraws `assets/rhumb.svg`, a portolan-chart rhumb-line network.

Preview another week of "This Week" with `?today=2027-02-15` on the home page.

## Publishing

In the repository's Settings > Pages, set Source to **GitHub Actions** once. After that, every push to `main` rebuilds the site.
