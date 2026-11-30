# adentro-social

Public images for Adentro VA's social posts. Buffer attaches images by public URL, so each
week's finished post graphics live here and are linked as
`https://raw.githubusercontent.com/juliangs-adentro/adentro-social/main/<path>`.

Only finished, public post graphics go in this repo. Nothing private: no client data, no
screenshots of real systems, no drafts awaiting a client's OK.

## Layout
- `YYYY-MM-DD/` — one folder per week (the Monday's date), e.g. `2026-12-07/jeremy-square.png`
- `kit/` — the card maker: `make_card.py`, brand fonts (Fraunces, Figtree; SIL Open Font
  Licence, see `kit/fonts/*-OFL.txt`), and `example.json`
- `examples/` — sample cards from `kit/example.json`

## Making cards
```
pip install playwright && python3 -m playwright install chromium   # if needed
python3 kit/make_card.py kit/example.json
```
A spec sets `out`, `size` (square 1080×1080 · landscape 1200×627 · google 1200×900 ·
story 1080×1920), `kind` (headline | quote), `kicker`, `text` (`*words*` = gold italic),
`attribution` for quotes, and optional `footer`. The script warns if text overflows.

Brand: teal `#0d2b2b`, gold `#d9a441`, off-white `#f4efe6`, muted `#b9c6c3`.
Quotes must be the client's exact approved words (see the project's marketing plan).
