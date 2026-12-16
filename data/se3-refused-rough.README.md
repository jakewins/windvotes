# data/se3-refused-rough.csv: rough refused SE3 wind capacity (step 13b, reviewed)

Made by hand on 2026-12-16 by agent "13b-author". There is no script. The method, arithmetic and caveats are in
`research/13b-se3-refused-capacity.md`.

- **Rows.** Each offshore row is one named project. The three onshore rows (A, B, C) are aggregate components from Westander/Chalmers EO3 statistics, converted to MW with era ratings and scaled by the SE4 inventory/aggregate ratio (low 0.569 × 0.85, central 0.763, high 1.15).
- **Totals.** Sum `mw_low` / `mw_central` / `mw_high` over all rows to get 17.9 / 24.7 / 36.2 GW (after the step-13b review; author draft 17.9 / 25.0 / 35.8). Rows with `in_total = "high only"` carry 0 in low and central. Rows marked "no (in SE4 set)" carry 0 everywhere and are listed for context.
- **Columns.** `is_estimate = true` marks derived MW. Every row has a source URL, publisher and a short verbatim quote. All sources were accessed 2026-12-16.
- **Scope.** Not an inventory, and not used by the sim.
