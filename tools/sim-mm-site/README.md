# tools/sim-mm-site — page-facing extract of data/sim-mm (step 15E)

One script, `sim_mm_site.py`, that writes `data/sim-mm-site/site.json` (see
`data/sim-mm-site/README.md` for the keys and definitions). It

1. classifies the counted parks (read from the inputs; 126 in the current run: 47 SE4 + 79 SE3,
   K = 100) of sim-mm's `central_combined` run by `[rejection] decided_by`
   in their TOML into three "vems nej" groups and clears one point per QH per group (plus a
   baseline and an all-parks point) with `micro-euphemia-batch -j 8`;
2. loads the `central_combined` cube (`sim_mm.load_cube`) for cross-checks (bill, neighbour
   band, refuser end points);
3. passes through `data/sim-mm/summary.pqt` and `daily_max.pqt` (run `central_combined`).

It imports `tools/sim-mm/sim_mm.py` read-only and never writes into `data/sim-mm/`.

    PYTHONPATH=tools/sim-mm .venv/bin/python tools/sim-mm-site/sim_mm_site.py [--rerun]

(`uv run` cannot lock its cache in the agent sandbox; the venv has every dependency.) The refuser
points are re-cleared only when they changed, the output is missing, or `--rerun` is given.
The script stops with an error if any check fails.
