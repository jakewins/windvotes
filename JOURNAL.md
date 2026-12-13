# Journal

Append-only log. Newest entries at the bottom. Each entry has: date, who (human or
agent role), step from TASK.md, what was done, what's open. Reviewers log their
findings here, and authors log how each finding was resolved.

---

## 2026-12-13 — lead — setup
- Wrote TASK.md and the TOML schema for parks. Study period is Q4 2026.
- Prior exploration (in conversation, not yet in repo):
  - On 2026-12-12, SE4 tracked DK2/DE/LT at about 200–220 EUR/MWh in daytime QHs,
    with SE3 at about 135–150. SE3→SE4 was congested all day. SE4 net import was
    1.2–2.0 GW.
  - A rough ATC-style headroom estimate for SE4 to decouple from the continent at
    09:00 was about 1–1.8 GW.
  - Westander 2021–2025: in SE4, 27/32 projects and 367/400 turbines were vetoed.
    Their 2014–2023 report: 397 turbines in SE4 not granted a permit.
  - Nov 2024 government offshore rejections that are clearly off Skåne: Triton
    (~1.4 GW), Skåne/Ørsted (~1.5 GW), Arkona/Eolus (~1.4 GW). Neptunus (OX2,
    3.1 GW) location is unconfirmed.
- Useful free endpoints (no auth):
  - `https://dataportal-api.nordpoolgroup.com/api/DayAheadPrices?date=YYYY-MM-DD&market=DayAhead&deliveryArea=SE3,SE4,DK2,GER,LT,PL&currency=EUR`
  - `https://dataportal-api.nordpoolgroup.com/api/DayAheadFlow?date=YYYY-MM-DD&deliveryArea=SE4`
  - `https://api.open-meteo.com/v1/forecast?...&hourly=wind_speed_100m` (also the
    historical-forecast and archive APIs)

## 2026-12-13 — agent: 7a-research — step 7a
- Wrote `research/7a-explainers.md`: 14 explainer examples (SVT elmarknaden, Nicky Case,
  NYT You Draw It / rent-vs-buy, Ciechanowski, Bret Victor, Pudding, OWID, Distill,
  Ember, Carbon Brief, Electricity Maps, Bloomberg), plus cross-cutting patterns,
  anti-patterns and a recommended page structure.
- Key finding: SVT published an interactive SE1–SE4 price explainer on 2026-12-09
  (svt.se/datajournalistik/elmarknaden). It ends by asking what would bring the
  area prices back together, which our site answers. Link to it as the neutral primer.
- URLs checked by HTTP 200 where possible. NYT, Bloomberg and Electricity Maps block
  bots, so those URLs are from memory and not verified.
- Open: 7b should turn the recommended stepper into the minimal argument path.
