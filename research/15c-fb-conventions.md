# 15C: Nordic flow-based conventions for micro-Euphemia

Status: **FB specialist findings, 2026-12-16.** Each item gives sources, a data check and a
"consequence for the model" line. The checks used the cached JAO files (64 days of
`fb_nonredundant`, 6116 QH with net positions) and, for item 1d, six days of JAO
`fbDomainShadowPrice`, fetched into `$TMPDIR` only (2026-10-20, 11-09, 11-10, 11-25, 12-04,
12-12; 572 QH).

Main sources:

- [H] JAO, *Nordic Publication Tool Handbook* (current, 29 pp.):
  https://publicationtool.jao.eu/nordic/Nordic_PublicationHandbook
- [CCM] Nordic TSOs, *CCM proposal (CACM Art. 20(2))*, approved version, ACER:
  https://acer.europa.eu/en/Electricity/MARKET-CODES/CAPACITY-ALLOCATION-AND-CONGESTION-MANAGEMENT/16%20CCM%20%20%20Aprroved/Action%204%20-%20CCM%20Nordic%20amended%20proposal%20approved.pdf
- [E] NEMO Committee, *EUPHEMIA Public Description* (Dec 2025):
  https://www.nemo-committee.eu/assets/files/euphemia-public-description.pdf
- [NPL] Nord Pool, *Loss functionality*: https://nordpoolgroup.com/en/trading/Day-ahead-trading/loss-functionality
- [NPS] Nord Pool, *Explanation document for Nordic line sets* (Mar 2022):
  https://www.nordpoolgroup.com/49594f/globalassets/download-center/day-ahead/explanation-document-for-nordic-line-sets-march-2022-.pdf
- [AHC] JAO, *Confirmation of Core Advanced Hybrid Coupling go-live*:
  https://www.jao.eu/news/confirmation-core-advanced-hybrid-coupling-go-live

---

## 1. PTDF convention, slack, balance and HVDC hubs

**Convention.** [H]: "Zone to slack PTDFs – Values describe how much the flow on the CNE would
increase in response to a 1MW increase of the net-position of a given bidding zone." [CCM Art. 10]:
"the product of the NP vector and the PTDF matrix shall be less than or equal to the RAM vector:
NP ∙ PTDF ≤ RAM". The flow is `Flow_FB = PTDF·NP + F0` ([H], "Shadow Price and Flow FB").
NP sign for virtual hubs [H]: "the sign of net positions for virtual bidding zones is positive when
power is flowing from the virtual bidding zone to the adjacent real bidding zone". So positive
means injection into the AC grid (export from the zone's point of view is a negative hub value).

**There are two synchronous areas, and each balances on its own.** [H] Table 1 puts DK1 in
"Central Europe" and all other real zones in "Nordic". The min/max-flow LP in [H] imposes
"0 = Σ NP(g) ∀ G∈Γ … bidding zones belonging to the same synchronous area or virtual bidding
zones belonging to the same HVDC link". Data checks:

- Nordic area {SE1–4, NO1–5, FI, DK2 and their hubs: FI_EL, FI_FS, NO2_ND, NO2_SK, NO2_NK,
  SE3_FS, SE3_KS, SE3_SWL, SE4_SWL, SE4_BC, SE4_NB, SE4_SP, DK2_KO, DK2_SB}: |ΣNP| ≤ 4e-5 MW.
- DK1 area {DK1, DK1_CO, DK1_DE, DK1_KS, DK1_SK, DK1_SB}: |ΣNP| ≤ 2e-5 MW.
- Both hold on all 7460 QH. A global ΣNP = 0 is therefore a weaker condition than the real one.

**Slack.** No PTDF column is all zero. In the DK1 area the slack is effectively DK1_DE: DK1_DE
has PTDF 0 on every DK1-area row with a non-zero DK1 PTDF. In the Nordic area most rows
behave as if the slack were DK2. Example: `SVK_SNITT_4 (SE3>SE4)` has PTDF 1 for every hub
north of cut 4 and 0 for SE4, its hubs and DK2. `DK2_SV_IMP` has PTDF 1 for all Nordic hubs
except DK2's own. A few Energinet DK2 rows have non-zero DK2 PTDFs.

**Does the slack matter?** Not if balance holds *per area*. Adding a constant c_A to the PTDFs
of area A's hubs on a row changes PTDF·NP by c_A·Σ_{A} NP = 0. With only a global balance, a
shift that differs between areas changes the constraint. The LP could then move energy between
DK1 and the Nordic area without using KS, SK or SB.

**Duals: verified exactly.** With the published CNEC shadow prices μ_k
(`fbDomainShadowPrice`, field `shadowPrice`), the observed prices satisfy
`p_z = π_area − Σ_k μ_k PTDF_kz`. I took π_Nordic = p_DK2 + Σμ PTDF_DK2 and checked SE2, SE3 and
SE4 over 572 QH: max |error| = 0.009 €/MWh (price rounding). π_Nordic − π_DK1 has a median of
9 € and reaches 179 €, so the two areas have separate balance duals. Every row with μ > 0 has
margin ≤ 0.01 MW (complementary slackness holds). Example at 2026-12-04 15:45 UTC:
π_N = 744.60, SE4 = π_N + 1.20 = 745.80, SE3 = π_N − 337.10 = 407.50, SE2 = 3.92. All match.

**Virtual hubs / AHC.** [CCM Art. 10(7)]: "HVDC interconnections and AC interconnections between
CCRs shall be managed by the advanced hybrid coupling, i.e. PTDFs and RAMs will be applied to the
Nordic access node of those connections, where the Nordic access nodes shall be a virtual bidding
zone." [E §4.4]: FB net position "should be read as the net position of a market as a result of
the exchanges via the meshed (flow-based) network (thus excluding the exchange via ATC lines)".
The pair linking (hub a ↔ hub b, or hub ↔ external zone) is therefore an **ATC line in Euphemia,
outside the published domain**. It carries the line's loss factor and ramping limits (items 4
and 5). The FB file holds only per-hub capacity rows (AC_Maximum/Minimum, PTCs such as
`DK1_SV_IMP`). Pair data (6116 QH): no QH has one end of a pair non-zero while the other end is
zero. When a lossless pair flows, its two hub prices are equal (SWL, ratio 1.000). Storebælt
prices sit at exactly 0.982 = 1 − 0.018.

*Consequence for the model:* replace `Σ_hubs NP = 0` with **two** balances (Nordic area and DK1
area). Keep the pair constraints (`NP_a = −f_ab + (1−ℓ)f_ba`, …). Using the published shadow
prices (§7) is the most reliable dual source.

## 2. RAM, minRAM, PTC and allocation-constraint rows

**`ram` is final.** [H]: "RAM = Fmax − FRM − F0 + FRA + AMR − FAAC − IVA". The API fields map
as fall = F0 ("flow on CNEC in case of zero net positions"), fnrao = FRA, and aac = FAAC ("used to
represent allocations for frequency restorative reserves"). Data check: `ram = fmax − frm − fall
+ fnrao + amr − aac − iva` holds to < 0.6 MW on **all 710 500 rows**. `ram` is the RAM after
validation (IVA) and after FRR reservation (FAAC). Euphemia uses it as is.

**No 70 % minRAM in the Nordic CCR.** [H]: "AMR – Adjustment for minimum RAM is used to ensure
that RAM is always greater than or equal to 0". [CCM Art. 15(6)]: "When a negative RAM is
calculated but not applied in capacity allocation, the RAM value shall be set to zero". The 70 %
MACZT is only monitored ([H], "Non-Market Border Allocations"). AMR > 0 occurs on only 68 of
710 500 rows. IVA ≠ 0 occurs on 4848 rows, 3756 of them from SvK.

**Row types.** [H]: "'CNE' refers to a real network element … 'PTC' refers to a combined dynamic
constraint defined for a group of network elements". Allocation constraints are "translated to a
CNEC-like constraint by setting zone-to-slack PTDF of the associated virtual bidding zone to +1 or
-1 and the RAM equal to the value of the allocation constraint. This approach is used to set
capacities for HVDC lines and capacities for interconnectors to external CCRs." All three kinds
are plain `PTDF·NP ≤ RAM` rows, so treat them identically. Their meaning:

- *Single-hub PTCs* (PTDF ±1 on one hub) are HVDC and external-link capacities at the Nordic end:
  `DK1_EO_*` (DK1–DE, 3500), `DK1_NL_*` (COBRA, 0/700), `DK1_SV_*` (Konti-Skan DK1 end, 715,
  export 353 when FRR is reserved), `DK1_SN_*` (Skagerrak), `DK2_DK_*` (Storebælt), `DK2_VE_*`
  (Kontek + Kriegers Flak CGS, 1000 import / 985 export), `FI_PTC_FI_EL_*` (1016),
  `FI_PTC_FI_FS_*` (1200), `SVK_KONTI-SKAN (…)` (SE3 end), `SVK_SVL NORR` (SWL 600),
  `SVK_SWEPOL (…)` (appears in outages).
- *Multi-hub PTCs* are flow cuts: `SVK_SNITT_1..4`, `SVK_SNITT_4AC`, `DK2_SV_IMP/EXP` (SE4↔DK2
  Öresund), `FI_PTC_RAC_*` (SE1↔FI), `SVK_HASLE`, `SVK_OFOTEN`, `SVK_NEA`, Statnett corridors.
- *ALLOCATION_CONSTRAINT* rows, typical RAMs (MW; PTDF +1 on the hub for `AC_Maximum_h`, so it
  caps NP_h, and −1 for `AC_Minimum_h`, so it caps −NP_h):

  | hub | AC_Maximum (import cap, Nordic end) | AC_Minimum (export cap, Nordic end) |
  |---|---|---|
  | SE4_BC | 600 | 615 |
  | SE4_NB | 700 | 700 |
  | SE4_SP | 600 | 600 |
  | NO2_NK | 1400 | 1444 |
  | NO2_ND | 700 | 723 |
  | NO2_SK | 893–1632 (median 1139) | 919 (rare) |
  | DK1_SB | 590 | 600 |
  | DK2_SB | – | 600 (rare) |
  | SE3_SWL | **0 always** (SE4→SE3 impossible) | 0 (in 2468 of 6116 QH: SWL out) … 1200 |

  The 600/615, 700/723 and 1400/1444 asymmetries are the loss factors: the capacity applies to the
  sending end, so 615·(1−0.024) = 600, 723·(1−0.032) = 700 and 1444·(1−0.031) = 1400 (item 4).

*Consequence for the model:* use `ram` as published, with no minRAM or FRM adjustments, and
treat CNE, PTC and AC rows alike. The Konti-Skan export RAM can drop to about 350 when FRR is
reserved (FAAC); that is already in `ram`.

## 3. Plain FB or FB-intuitive?

**Plain FB: non-intuitive outcomes are allowed.** [E §4.4]: "The flow based modeling … can
potentially result in 'non-intuitive' situations that happen when the energy goes from high
priced areas to low priced areas … Economic surplus maximization can therefore lead to these
non-intuitive situations." Neither [CCM] nor [H] contains an intuitiveness patch. The ACER
annex on the Nordic CCM notes stakeholder questions about "non-intuitive flows" but adds no patch.
Data check (Nord Pool SE4 border flows):

- Of 53 QH with SE4→SE3 AC flow > 10 MW, 47 have p_SE4 > p_SE3 + 0.5.
- Of 6095 QH with SE3→SE4 AC flow > 10 MW, 117 have p_SE3 > p_SE4 + 0.5.
- SE2 at 3.92 € while SE1 and FI are near 0–30 € and SE3 is at 407 € (2026-12-04 15:45) is
  likewise PTDF-weighted pricing.

*Consequence for the model:* no intuitiveness constraint. Prices come from duals of the
plain-FB LP. A zone can export at a higher price than its importing neighbour.

## 4. HVDC losses

**Mechanism.** [CCM Art. 6(1)(c)]: "Export quantity = (1 – 'Loss Factor') * Import quantity".
[NPL]: "A sell position of 100 MW at power exchange A will lead to buy position of 97.6 MW at
power exchange B (assuming a loss factor of 2.4%)" and "The capacity limits allocated to each
line apply to flows before losses." [E §4.3.2]: losses sit on ATC lines, i.e. on the hub–hub or
hub–external line, never inside the FB domain.

**Which links.** [NPL]: "Loss functionality is currently implemented on the Baltic cable between
Sweden and Germany (SE4 and DE), the NorNed cable …, the NordLink cable … and the North Sea Link …
In addition, loss functionality is also applied on the Nordic internal cables Storebælt,
Skagerrak and Konti-Skan." [H] Appendix (SvK allocation constraints): "KontiSkan: RR= QPRE, 300,
IFL=0.025; Skagerrak: RR=225, ILF=0.029; Storebelt: RR=300, ILF= 0.018". [NPS]: "Skagerrak:
2,9%; NordLink: 3,1%; NorNed: 3,2 %".

| link | hub(s) | ℓ | evidence | confidence |
|---|---|---|---|---|
| Konti-Skan SE3–DK1 | SE3_KS/DK1_KS | 0.025 | [H], NP ratio 0.975 | high |
| Skagerrak NO2–DK1 | NO2_SK/DK1_SK | 0.029 | [H], [NPS], NP ratio 0.971 | high |
| Storebælt DK1–DK2 | DK1_SB/DK2_SB | 0.018 | [H], NP ratio 0.982, hub price ratio exactly 0.982 | high |
| Fenno-Skan SE3–FI | SE3_FS/FI_FS | 0 | not in [NPL]; NP ratio 1.000 | high |
| SWL SE3–SE4 | SE3_SWL/SE4_SWL | 0 | NP ratio 1.000; hub prices equal when flowing | high |
| Baltic Cable SE4–DE | SE4_BC | 0.024 | [NPL] example, AC 600/615; 97 % of idle QH inside the ±2.4 % band | high |
| NordLink NO2–DE | NO2_NK | 0.031 | [NPS]; AC 1400/1444 | high |
| NorNed NO2–NL | NO2_ND | 0.032 | [NPS]; AC 700/723 | high |
| NordBalt SE4–LT | SE4_NB | 0 | not in [NPL]; AC 700/700; hub price = LT price in 98 % of export QH | high |
| SwePol SE4–PL | SE4_SP | 0 | not in [NPL]; AC 600/600 | medium-high |
| Kontek + KF CGS DK2–DE | DK2_KO | 0 | not in [NPL]; hub/DE price ratio mode 1.000 | medium |
| Estlink FI–EE | FI_EL | 0 | not in [NPL]; PTC 1016/1016 | medium-high |
| COBRA DK1–NL | DK1_CO | 0 | not in [NPL]; PTC 700/700 | medium |
| DK1–DE (AC) | DK1_DE | 0 | AC border; hub price = DE in most unconstrained QH | high |

**Where the loss sits.** Every hub NP is measured at the Nordic end. For an external hub h:

- export (NP_h < 0): the far zone receives (1−ℓ)|NP_h|;
- import (NP_h > 0): the far zone sends NP_h/(1−ℓ).
- The capacity (AC_Minimum) is the sending-end value.

The value of a 1 MW decrease of NP_h is therefore p_far/(1−ℓ) while importing and (1−ℓ)·p_far
while exporting. This is what design v0 §3 already uses.

**No-flow band.** Yes. On an idle lossy link, the hub price can sit anywhere in
[(1−ℓ)p_far, p_far/(1−ℓ)]. Data: on Baltic Cable, 97 % of idle QH (n = 190) have the implied
SE4_BC hub price inside the 2.4 % band, so the €1–3 SE4–DE gaps on an idle BC are losses. SE4–PL
and SE4–LT gaps are **not** losses (ℓ = 0):

- SwePol idle gaps lie outside any band in 100 % of QH. They come from QPRE hourly freezing
  (item 5) and PL-side Core constraints.
- On NordBalt, 98 % of exporting QH have hub price = LT price exactly. The remaining import QH
  are at the 700 MW limit.

*Consequence for the model:* use the ℓ in the table. Apply losses only on the pair/ATC lines,
never inside the FB rows. The external-segment values in v0 §3 are right, but they need the
right ℓ (BC 0.024, NK 0.031, ND 0.032, all other external links 0).

## 5. Ramping

**Rules.** [CCM Art. 6(1)(b)]: "Ramping rates define the maximum flow changes on HVDC
interconnections between market time units". [E §4.3.4]: the ramp limits flow(t) − flow(t−1),
"For period 1, the limitation of flow takes into account the value of the flow of the last
period of the previous day". [E §4.3.6]: line-set ramping limits the sum of flows on a set of
lines. [H] Appendix: "QPRE … When activated, the ramping rate is altered for the day ahead to
only allow ramping on the first MTU of each hour, setting the other MTUs ramping rate to 0."
Konti-Skan is listed as "RR= QPRE, 300".

**Observed per-QH limits** (sending-end MW per 15 min, from netpos ΔNP between consecutive QH,
7460 QH). These are empirical maxima with a large spike exactly at the value:

| link | ramp/QH | within-hour change? | share of QH steps at the limit |
|---|---|---|---|
| Konti-Skan | **330** (DK1 end 322 = 330·0.975), only at :00 | **never (QPRE)** | 7 % of :00 steps |
| SwePol | **300**, only at :00 | **never** (QPRE-like; source not found, data only) | 10 % of :00 steps |
| Baltic Cable | 330 | yes | 0.2 % |
| NordBalt | 330 | yes | 1.2 % |
| Fenno-Skan | 600 | yes | 1.4 % |
| Storebælt | 330 | yes | 0.6 % |
| Kontek | 330 | yes | 4.4 % |
| Estlink | 330 | yes | 0.2 % |
| Skagerrak | 250 | yes | 6.9 % |
| NorNed | 309 (619 at :00) | yes | 1.4 % |
| NordLink | 500 (619 at :00) | yes | 2.4 % |
| NO2 line set (SK+ND+NK) | 750 | yes | 1.6 % |
| SWL, COBRA, DK1–DE | none seen (jumps of 1200/700/3000) | – | – |

The handbook values (KS 300, SK 225, SB 300) are lower than observed (330, 250, 330), so the
handbook table is probably out of date. Use the observed values. I found no aggregate Nordic or
SE ramp limit: the Nordic-area HVDC sum jumps by up to 1922 MW per QH.

**Effect on a single-QH model.**

1. **Konti-Skan and SwePol are constant within each hour.** At :15, :30 and :45 their flow is
   fixed to the :00 value. A per-QH LP that lets SE3_KS or SE4_SP move breaks this. Their hub
   prices then reflect the hourly block, which is why the SwePol and KS price ratios scatter
   (KS receive/send ratio median 0.957, not 0.975).
2. At ramp-binding QHs (a few % for KO, SK, KS and SP at :00), observed prices include
   intertemporal duals that a single-QH LP cannot reproduce. This matters for baseline
   reproduction, and the published μ plus the price-dual fit will show it as residuals on those
   hubs.
3. If the counterfactual changes every QH by a similar amount, ramp limits between QHs rarely
   bind, because ramp limits Δ between QHs, not the deviation from NP0.

*Consequence for the model:* central case: **fix SE3_KS/DK1_KS and SE4_SP at NP0**. They are
QPRE, and KS is in any case often limited to about 350 MW export by FAAC. Sensitivity: solve the
4 QHs of an hour jointly, with KS and SP changes equal across the 4 QHs. This also fits item 6.
Optionally bound other external hubs by |d_h| ≤ ramp only as a stress test.

## 6. Time resolution of the domain

The FB domain is published per 15-min MTU row, but the domain is **hourly**. In all 1537 hours,
the 4 QHs have identical non-redundant row sets (cnecName, contName, ram, all 31 PTDFs). Net
positions and prices vary per QH. [E §4.4] allows FB inputs coarser than the allocation MTU
("any configuration of input data is supported").

Backup domains: 2026-11-06 has 32 QH with a **spanning backup** (row names carry
`_MTU00_<mRID>` suffixes, the intersection of two MTUs' domains; [H] "Spanning Backup CNECs").
JAO publishes no net positions for those QHs either, so exclude them.

*Consequence for the model:* one domain per hour. A joint 4-QH solve per hour costs little extra
and enables the QPRE treatment in item 5. Drop 2026-11-06 spanning-backup QHs.

## 7. Other ways "PTDF·NP ≤ RAM + balance + pair links" can be wrong

1. **Global vs per-area balance** (item 1). This is the one structural error in v0.
2. **Constraints outside the Nordic domain.** Since trading day 2026-06-10 (delivery 06-11), Core
   runs Advanced Hybrid Coupling [AHC]: "Core project parties are pleased to confirm the
   readiness for the go-live of Advanced Hybrid Coupling planned for trading day 10th of June
   2026". Hansa/Nordic HVDC links into Core are then also constrained by Core CNECs on the far
   side; which links exactly is not verified. Data agrees: BC, SP and KO hub prices diverge from
   DE/PL prices by more than the loss band in most flowing QHs. NordBalt (Baltic side) does not.
   The v0 "external gate" is a reasonable proxy. NordBalt can be treated as clean: hub price = LT
   price unless at 700 MW.
3. **External-link capacity is priced on the ATC line, not in the Nordic μ.** At 2026-12-04 15:45,
   `AC_Maximum_SE4_NB` and `AC_Minimum_NO2_NK` bind with **zero** published shadow price. The
   SE4_NB hub price (748.1) differs from LT (640.0) by the ATC-line congestion rent. Do not expect
   μ(AC rows) to explain hub-vs-external gaps.
4. **Redundancy.** The non-redundant set was computed with lossless pair balance ([H] Γ). With
   losses, the pair sum is −ℓf, an error of a few MW at most. This is negligible but explains
   margins of order 1e-5 to 1e-2.
5. **Non-market borders.** NSL and Viking Link are not hubs. Their forecast flows are inside F0
   ([H]: "These non-market borders are not included in the FB domain used for market coupling").
   Hold them fixed; that is already the case.
6. **Line sets** ([NPS], [E §4.3.7]): the old ATC line sets (NO1A, DK1A, SE3→NO1+DK1) are
   superseded by FB PTCs. The NO2 HVDC ramp set (item 5) remains. None touches SE3/SE4 except
   through Konti-Skan.
7. **Rounding.** The domain has PTDFs to 5 decimals and RAM to 1 MW. NP0 is feasible to 3e-5 MW.
8. **Published shadow prices exist.** `https://publicationtool.jao.eu/nordic/api/data/fbDomainShadowPrice`
   (same query form as `finalComputation`, about 20 MB/day with `Filter={"NonRedundant":true}`)
   gives Euphemia's μ_k and Flow_FB per row and QH. They reproduce SE2/SE3/SE4 prices to 0.009 €.
   The v0 §4.1 dual *fit* can be replaced by these exact duals. Absorber values then become
   v_z = π_area − Σμ PTDF_z for every Nordic zone and hub, including NO/FI zones that have no
   price in `prices.pqt`.

## Data checks requested

- **(a) NP0 feasibility:** all 6116 QH, all rows: min margin −3.0e-5 MW (always `DK2_SV_IMP`).
  Feasible.
- **(b) Allocation constraints:** see the item 2 table. They exist only for SE4_BC/NB/SP,
  NO2_NK/ND/SK, DK1_SB, DK2_SB and SE3_SWL. All other link capacities are single-hub PTCs.
- **(c) 2026-12-04 15:45 UTC (16:45 CET), 124 non-redundant rows.** Margin < 1 MW, with μ
  (€/MWh) where published:

  | row | type | RAM | margin | μ |
  |---|---|---|---|---|
  | FI_PTC_RAC_SE1-FI | PTC | 1901 | 0.000 | 24.15 |
  | FI_PTC_FI_EL_EXPORT | PTC | 1016 | 0.000 | 252.83 |
  | 15326_11 65% 420 Namsos-Ogndal + 300 Tunnsjødal-Verdal | CNE | 553 | 0.000 | 295.66 |
  | CL7 S1-2 (CT172_Tovåsen) | CNE | 1103 | 0.000 | 56.81 |
  | SVK_SNITT_3 (ÖST>VÄST) | PTC | 5002 | 0.000 | 771.10 |
  | FL6 S5-6 (FT64_Hemsjö) - FL24_S1-2 | CNE | 717 | 0.000 | 20.28 |
  | DK1_NL_IMP | PTC | 700 | 0.000 | 0 |
  | AC_Minimum_NO2_NK | AC | 1444 | 0.000 | 0 |
  | AC_Maximum_SE4_NB | AC | 700 | 0.000 | 0 |
  | DK1_SN_IMP | PTC | 1139 | 0.017 | 0 |
  | DK1_SV_IMP | PTC | 713 | 0.275 | 0 |

  SE3's 338 € discount to SE4 is almost entirely cut 3 (μ = 771 × PTDF). SE4's +1.20 € over π_N
  comes from Hemsjö and the SE1–FI / Estlink rows.

The scripts are ad hoc in `$TMPDIR/fb/` and were not committed. To reproduce item 1's dual check,
fetch `fbDomainShadowPrice` for the days of interest. If the model uses it, it belongs in
`data/raw/jao/`, which is the lieutenant's call.

## What in design v0 I think is wrong or missing

1. **§3 `Σ_hubs NP = 0` must be two constraints**: the Nordic synchronous area (incl. DK2) and the
   DK1 area {DK1, DK1_CO, DK1_DE, DK1_KS, DK1_SK, DK1_SB}. Otherwise slack-dependent and
   unphysical DK1↔Nordic transfers are possible, for example via the DK1 absorber.
2. **§4.1 dual fitting is unnecessary**: JAO publishes μ_k (`fbDomainShadowPrice`), which
   reproduces zone prices to rounding. Use μ, π_N and π_DK1 directly. Keep the fit only as a
   fallback, for external hubs where Core AHC and ATC-line rents act.
3. **Konti-Skan and SwePol are hourly blocks (QPRE)**: fix them at NP0 in the central case, or
   solve per hour.
4. **The domain is hourly**: 4 identical QH domains per hour. The 2026-11-06 spanning-backup QHs
   should be excluded (they have no net positions anyway).
5. **Loss factors for external links** are missing from v0. Use BC 0.024, NK 0.031, ND 0.032 and
   0 for NB, SP, KO, EL, CO and DK1_DE. The internal values in v0 are correct.
6. **SWL**: one-way SE3→SE4 (AC_Maximum_SE3_SWL = 0 always). Export capacity is 0 in 2468 of 6116
   QH (40 %, outage) and otherwise up to 1200, also limited by `SVK_SVL NORR` 600 when that row is
   present. v0 states the one-way part; the frequent full outage matters for SE3→SE4 headroom.
