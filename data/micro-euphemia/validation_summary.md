# micro-Euphemia validation

> **Round 3 (2026-12-17, final):** the current central is the `15b-dr-r3` section in the "Round 3" block at the end; bands `15b-dr-r3-s0.25/-s4` (headline), `-s0.5/-s2`, `-ksfixed`, `-extcap`. Earlier blocks (round 2, 1, 0) are history.

> **Round 2 (2026-12-17):** the current central is the `15b-dr-r2` section in the "Round 2" block at the end (KS/SP free, external "stuck" rule, realised link caps/outages, depth-scaled elasticities). Earlier blocks are history.

> **Round 1 (2026-12-17):** the central model is now `neighbour_response="responsive"` (two-sided
> neighbours, far-zone nodes, curtailable added wind; calibration Dp). Its results are the
> `15b-dr-resp*` sections in the "Round 1" block at the end. Sections above that block are the
> round-0 "fixed" model and the superseded absorb-only "linear" variant (`15b-dr-nr*`).

Generated 2026-12-16 23:51 UTC by `micro-euphemia-validate`. Prices: prices_allzones+step5. Parquet: data/micro-euphemia/validation_<spec>_*.pqt. Errors are model − observed (JAO NP0, Nord Pool prices).

## `standin`: STAND-IN synthetic curves (FB-machinery test)

### (i) Baseline, added = 0

QHs: 6116; status: ok 6116; dual source: published 6116

| quantity | error distribution (model − observed) |
|---|---|
| SE3 price (EUR/MWh) | n=6116, mean(signed) -3.69e-08, mean|.| 7.69e-08, p50 9.32e-12, p90 4.42e-11, p99 1.02e-10, max 5.01e-05  |
| SE4 price (EUR/MWh) | n=6116, mean(signed) 1.31e-07, mean|.| 1.62e-07, p50 1.05e-11, p90 4.42e-11, p99 1.07e-10, max 4.94e-05  |
| NP SE3 (MW) | n=6116, mean(signed) -0.0577, mean|.| 0.107, p50 0, p90 0, p99 0, max 12.5  |
| NP SE4 (MW) | n=6116, mean(signed) 0.0593, mean|.| 0.108, p50 0, p90 0, p99 0, max 12.5  |
| hub NP SE4_BC (MW) | n=6116, mean(signed) 0, mean|.| 0, p50 0, p90 0, p99 0, max 0  |
| hub NP SE4_NB (MW) | n=6116, mean(signed) 0, mean|.| 0, p50 0, p90 0, p99 0, max 0  |
| hub NP SE4_SP (MW) | n=6116, mean(signed) 0, mean|.| 0, p50 0, p90 0, p99 0, max 0  |
| hub NP SE3_SWL (MW) | n=6116, mean(signed) 0, mean|.| 0, p50 0, p90 0, p99 0, max 0  |
| hub NP SE3_KS (MW) | n=6116, mean(signed) 0, mean|.| 0, p50 0, p90 0, p99 0, max 0  |
| hub NP SE3_FS (MW) | n=6116, mean(signed) -2.33e-06, mean|.| 2.33e-06, p50 0, p90 0, p99 0, max 0.00712  |
| hub NP DK2_KO (MW) | n=6116, mean(signed) 0, mean|.| 0, p50 0, p90 0, p99 0, max 0  |
| sum abs(absorbed), all absorbers + external hubs (MW) | n=6116, mean(signed) 0.00168, mean|.| 0.00168, p50 0, p90 0, p99 0, max 0.682  |

- QHs with abs price error > 0.01 / 1 / 5 EUR/MWh: 0 / 0 / 0; with any absorber/external moved > 1 MW: 0
- dual fit stage 1 (SE3+SE4 residual) > 1e-3: 0; max abs(mu - mu_published): n=6116, mean(signed) 0.0354, mean|.| 0.0354, p50 0.0102, p90 0.0544, p99 0.467, max 15.9 EUR/MWh
- dual: max other-Nordic price residual n=6116, mean(signed) 0.462, mean|.| 0.462, p50 0.00901, p90 0.738, p99 10.1, max 26.2 EUR/MWh
- dual: max internal-HVDC KKT violation (ATC-line rent / ramping; closes that direction) n=6116, mean(signed) 631, mean|.| 631, p50 65, p90 1.56e+03, p99 1.7e+03, max 1.7e+03 EUR/MWh
- runtime per QH (prepare + solve + 4 price solves): mean 0.077 s, p90 0.087 s

Worst 15 QHs by max abs price error:

| ts_utc | p_obs SE3/SE4 | model SE3/SE4 | range SE3 | range SE4 | NP err SE3/SE4 | dual | binding at NP0 (mu) |
|---|---|---|---|---|---|---|---|
| 2026-11-26 06:45 | 348.95/348.97 | 348.95/348.97 | [348.95, 348.95] | [348.97, 348.97] | 12.5/-12.5 | published | 13792_325  25% 420 Rød-Hasle + 420 Rjukan-Sylling (64.2); AC_Minimum_DK1_SB (21.7); AC_Minimum_SE3_SWL (0.0) |
| 2026-10-24 21:15 | 3.10/3.70 | 3.10/3.70 | [3.10, 3.10] | [3.70, 3.70] | -12.2/12.5 | published | AC_Minimum_SE3_SWL (1696.8); SVK_NEA (SE2->NO3) (53.7); DK2_SV_IMP (6.5); AC_Minimum_SE4_NB (1.7) |
| 2026-10-13 23:00 | 3.79/4.26 | 3.79/4.26 | [3.79, 3.79] | [4.26, 4.26] | -12.1/12.5 | published | AC_Minimum_SE3_SWL (1696.2); DK2_SV_IMP (116.8); L12697_103.270.443  100% 420 Klæbu-Surna + 420 Borgvik-Hasle + 420 Loviseholm-Halden (111.3); AC_Minimum_SE4_NB (77.9) |
| 2026-10-24 03:30 | 18.63/18.73 | 18.63/18.73 | [18.63, 18.63] | [18.73, 18.73] | -12.1/12.5 | published | AC_Minimum_SE3_SWL (1681.4); SVK_NEA (SE2->NO3) (10.4); 15320_10  55% 300 Flesaker-Tegneby + 300 Flesaker-Sylling (5.8); AC_Minimum_SE4_NB (0.4) |
| 2026-10-25 04:30 | -0.45/0.06 | -0.45/0.06 | [-0.45, -0.45] | [0.06, 0.06] | -12.1/12.5 | published | AC_Minimum_SE3_SWL (1700.4); SVK_NEA (SE2->NO3) (49.9); DK1_SN_EXP (27.4); L12697_103.270.443  100% 420 Klæbu-Surna + 420 Borgvik-Hasle + 420 Loviseholm-Halden (21.6) |
| 2026-10-25 04:45 | -0.41/0.12 | -0.41/0.12 | [-0.41, -0.41] | [0.12, 0.12] | -12.1/12.5 | published | AC_Minimum_SE3_SWL (1700.3); SVK_NEA (SE2->NO3) (51.8); DK1_SN_EXP (23.1); L12697_103.270.443  100% 420 Klæbu-Surna + 420 Borgvik-Hasle + 420 Loviseholm-Halden (16.9) |
| 2026-10-25 04:15 | -0.45/0.06 | -0.45/0.06 | [-0.45, -0.45] | [0.06, 0.06] | -12.1/12.5 | published | AC_Minimum_SE3_SWL (1700.4); SVK_NEA (SE2->NO3) (49.9); DK1_SN_EXP (38.0); L12697_103.270.443  100% 420 Klæbu-Surna + 420 Borgvik-Hasle + 420 Loviseholm-Halden (32.5) |
| 2026-10-25 03:30 | -0.60/-0.02 | -0.60/-0.02 | [-0.60, -0.60] | [-0.02, -0.02] | -12.1/12.5 | published | AC_Minimum_SE3_SWL (1700.5); SVK_NEA (SE2->NO3) (56.4); DK1_SN_EXP (17.4); L12697_103.270.443  100% 420 Klæbu-Surna + 420 Borgvik-Hasle + 420 Loviseholm-Halden (10.4) |
| 2026-10-25 03:00 | -0.40/0.17 | -0.40/0.17 | [-0.40, -0.40] | [0.17, 0.17] | -12.1/12.5 | published | AC_Minimum_SE3_SWL (1700.3); SVK_NEA (SE2->NO3) (55.4); DK1_SN_EXP (17.4); L12697_103.270.443  100% 420 Klæbu-Surna + 420 Borgvik-Hasle + 420 Loviseholm-Halden (10.4) |
| 2026-10-25 00:15 | 0.15/0.66 | 0.15/0.66 | [0.15, 0.15] | [0.66, 0.66] | -12.1/12.5 | published | AC_Minimum_SE3_SWL (1699.8); DK1_SN_EXP (53.9); SVK_NEA (SE2->NO3) (49.0); L12697_103.270.443  100% 420 Klæbu-Surna + 420 Borgvik-Hasle + 420 Loviseholm-Halden (48.5) |
| 2026-10-25 00:00 | 0.48/1.02 | 0.48/1.02 | [0.48, 0.48] | [1.02, 1.02] | -12.1/12.5 | published | AC_Minimum_SE3_SWL (1699.5); DK1_SN_EXP (54.3); SVK_NEA (SE2->NO3) (51.9); L12697_103.270.443  100% 420 Klæbu-Surna + 420 Borgvik-Hasle + 420 Loviseholm-Halden (48.2) |
| 2026-10-25 00:45 | 0.00/0.48 | -0.00/0.48 | [-0.00, 0.00] | [0.48, 0.48] | -12.1/12.5 | published | AC_Minimum_SE3_SWL (1699.9); DK1_SN_EXP (53.0); L12697_103.270.443  100% 420 Klæbu-Surna + 420 Borgvik-Hasle + 420 Loviseholm-Halden (48.1); SVK_NEA (SE2->NO3) (46.2) |
| 2026-10-25 07:00 | -0.01/0.44 | -0.01/0.44 | [-0.01, -0.01] | [0.44, 0.44] | -12.0/12.5 | published | AC_Minimum_SE3_SWL (1700.0); DK1_SN_EXP (60.7); L12697_103.270.443  100% 420 Klæbu-Surna + 420 Borgvik-Hasle + 420 Loviseholm-Halden (58.4); SVK_NEA (SE2->NO3) (42.7) |
| 2026-10-25 07:15 | -0.01/0.44 | -0.01/0.44 | [-0.01, -0.01] | [0.44, 0.44] | -12.0/12.5 | published | AC_Minimum_SE3_SWL (1699.9); DK1_SN_EXP (63.6); L12697_103.270.443  100% 420 Klæbu-Surna + 420 Borgvik-Hasle + 420 Loviseholm-Halden (61.1); SVK_NEA (SE2->NO3) (42.7) |
| 2026-10-25 07:30 | -0.01/0.44 | -0.01/0.44 | [-0.01, -0.01] | [0.44, 0.44] | -12.0/12.5 | published | AC_Minimum_SE3_SWL (1699.9); DK1_SN_EXP (63.4); L12697_103.270.443  100% 420 Klæbu-Surna + 420 Borgvik-Hasle + 420 Loviseholm-Halden (59.9); SVK_NEA (SE2->NO3) (42.7) |

### (ii) Step-5 facts: added SE4 MW 0..3000

**2026-12-04 15:45 UTC** — binding at 0: SVK_SNITT_3 (ÖST>VÄST) [PTC] (771.1); 15326_11  65% 420 Namsos-Ogndal + 300 Tunnsjødal-Verdal [CNE] (295.7); FI_PTC_FI_EL_EXPORT [PTC] (252.8); AC_Maximum_SE4_NB [AC] (108.1); CL7 S1-2 (CT172_Tovåsen) [CNE] (56.8); FI_PTC_RAC_SE1-FI [PTC] (24.1); FL6 S5-6 (FT64_Hemsjö) - FL24_S1-2 [CNE] (20.3); DK1_NL_IMP [PTC] (14.3). dNP_SE4/da (0->200 MW) = 0.94

| added SE4 MW | SE3 | SE4 | spread | NP SE3 | NP SE4 | absorbed (MW) |
|---|---|---|---|---|---|---|
| 0 | 407.50 | 745.80 | 338.30 | -4321 | -1987 |  |
| 200 | 407.67 | 745.16 | 337.49 | -4308 | -1800 | SE1 6; DK2 195 |
| 500 | 407.75 | 738.30 | 330.55 | -4304 | -1738 | SE1 8; DK2 259 |
| 1000 | 407.75 | 723.30 | 315.55 | -4304 | -1738 | SE1 8; DK2 259 |
| 1500 | 407.75 | 719.18 | 311.43 | -4289 | -1375 | SE1 14; NO2 15; DK2 259; SE4_BC 356 |
| 2000 | 408.00 | 640.11 | 232.11 | -4266 | -953 | SE1 23; NO2 34; DK2 259; SE4_BC 615; SE4_NB 158 |
| 3000 | 408.25 | 636.79 | 228.54 | -4243 | 47 | SE1 31; NO2 76; DK2 259; SE4_BC 615; SE4_NB 1131 |

**2026-11-09 16:15 UTC** — binding at 0: CL7_S3-4 (GUSTAFS_4_CT72) - CL22_S5-6 [CNE] (1517.6); CL3_S7 (ÅKER_4_CT30) [CNE] (1409.9); FI_PTC_FI_EL_EXPORT [PTC] (387.7); AC_Maximum_SE4_NB [AC] (105.6); L13704_183  70% 420 Namsos-Ogndal + 300 Tunnsjødal-Verdal [CNE] (84.3); DK1_NL_IMP [PTC] (47.0); AC_Maximum_SE3_SWL [AC] (22.6). dNP_SE4/da (0->200 MW) = 0.44

| added SE4 MW | SE3 | SE4 | spread | NP SE3 | NP SE4 | absorbed (MW) |
|---|---|---|---|---|---|---|
| 0 | 434.07 | 680.39 | 246.32 | -4040 | -2026 |  |
| 200 | 434.16 | 677.25 | 243.09 | -4028 | -1938 | DK2 99 |
| 500 | 434.57 | 677.18 | 242.61 | -3986 | -1638 | NO4 2; DK2 440 |
| 1000 | 435.07 | 674.63 | 239.56 | -3950 | -1213 | NO4 3; DK2 695; SE4_BC 205 |
| 1500 | 435.07 | 663.89 | 228.82 | -3946 | -1081 | NO4 3; DK2 695; SE4_BC 341 |
| 2000 | 435.07 | 648.89 | 213.82 | -3946 | -1081 | NO4 3; DK2 695; SE4_BC 341 |
| 3000 | 434.32 | 599.54 | 165.22 | -4016 | -96 | DK2 695; SE4_BC 956; SE4_NB 303 |

**2026-11-10 07:30 UTC** — binding at 0: CL7_S3-4 (GUSTAFS_4_CT72) - CL22_S5-6 [CNE] (1295.0); CL3_S7 (ÅKER_4_CT30) [CNE] (1211.3); SVK_SWEPOL (PL->SE4) [PTC] (621.4); FI_PTC_FI_EL_EXPORT [PTC] (462.6); PowerTransformer ENDK DK1 ASR KT51  1 Terminal : P [CNE] (410.8); AC_Maximum_SE4_NB [AC] (162.0); L13704_183  70% 420 Namsos-Ogndal + 300 Tunnsjødal-Verdal [CNE] (85.0); DK2_VE_IMP [PTC] (71.2); 16146_11  65% 420 Klæbu-Surna + 300 Klæbu-Orkdal [CNE] (25.1); DK1_NL_IMP [PTC] (21.6); AC_Maximum_SE3_SWL [AC] (19.0); SVK_SNITT_4 (SE3->SE4) [PTC] (0.0). dNP_SE4/da (0->200 MW) = 0.00

| added SE4 MW | SE3 | SE4 | spread | NP SE3 | NP SE4 | absorbed (MW) |
|---|---|---|---|---|---|---|
| 0 | 384.03 | 594.93 | 210.90 | -4008 | -2051 |  |
| 200 | 384.03 | 588.93 | 204.90 | -4008 | -2051 |  |
| 500 | 384.03 | 579.93 | 195.90 | -4008 | -2051 |  |
| 1000 | 384.03 | 568.58 | 184.55 | -4008 | -1939 | DK2 113 |
| 1500 | 384.03 | 568.58 | 184.55 | -4008 | -1439 | DK2 613 |
| 2000 | 384.03 | 509.30 | 125.27 | -4008 | -1042 | DK2 998; SE4_BC 11 |
| 3000 | 384.03 | 485.41 | 101.38 | -4008 | -42 | DK2 998; SE4_BC 510; SE4_NB 501 |

### (iii) Response on random QHs

300 QHs, added [0, 200, 250, 500, 750, 1000, 1250, 1500, 1750, 2000, 2250, 2500, 2750, 3000] MW, one zone at a time (failed solves: 0).

- added SE4: own-price increases 1 of 3900 steps (max 3.21e-05); cross-price increases 652 steps in 192 QHs (max 19.3, median 0.399 EUR/MWh per grid step)
- added SE3: own-price increases 5 of 3900 steps (max 2.17e-05); cross-price increases 903 steps in 178 QHs (max 2.33, median 0.401 EUR/MWh per grid step)

- dNP_SE4/da_SE4 at 0->200 MW (15B: observed 0.63–0.81 MW/MW, 0.74 overall): all 300 QHs mean 0.73, p10/50/90 0.00/0.94/0.94; QHs with SE4 > 200 EUR/MWh (168): mean 0.80, median 0.94

| added MW (zone) | SE4 near floor | SE4 <= 0 | SE3 near floor | SE3 <= 0 | SE4 spill > 1 MW |
|---|---|---|---|---|---|
| 500 (SE4) | 0.0% | 0.0% | 0.0% | 1.3% | 0.0% |
| 1000 (SE4) | 2.3% | 1.3% | 0.0% | 1.7% | 0.0% |
| 2000 (SE4) | 21.3% | 6.3% | 0.0% | 1.0% | 5.0% |
| 3000 (SE4) | 49.0% | 9.0% | 0.0% | 1.3% | 8.0% |
| 500 (SE3) | 0.0% | 0.0% | 0.0% | 2.0% | 0.0% |
| 1000 (SE3) | 0.0% | 0.0% | 0.0% | 2.3% | 0.0% |
| 2000 (SE3) | 0.0% | 0.3% | 0.0% | 4.0% | 0.0% |
| 3000 (SE3) | 0.0% | 0.7% | 0.0% | 4.3% | 0.0% |

### (iv) Added SE4 MW needed vs step 5 / step 14 (expensive QHs)

status: ok 300

| quantity | distribution (MW) |
|---|---|
| model_mw_to_se3_plus_1 | n=300 (finite 300), mean 4507, p10/25/50/75/90 1729/2559/4121/6865/7686 |
| model_mw_to_spread_10 | n=300 (finite 300), mean 3271, p10/25/50/75/90 1357/2031/3008/4189/5850 |
| headroom_mw | n=300 (finite 300), mean 814, p10/25/50/75/90 300/300/300/1252/2032 |
| export_headroom_fb_mw | n=300 (finite 300), mean 514, p10/25/50/75/90 0/0/0/952/1732 |
| beta14_to_spread_10_mw | n=300 (finite 300), mean 6272, p10/25/50/75/90 1535/3165/6423/8857/11049 |
| beta14_to_se3_mw | n=300 (finite 300), mean 7181, p10/25/50/75/90 2444/4074/7332/9766/11958 |

spread <= 10 reached with SE3 or SE4 near its curve floor: 218 QHs

finite & beta>0 (300 QHs): corr(model, beta-14) 0.24; median ratio model/beta-14 0.52; implied mean beta (spread-10)/MW = 0.0213 (median)

## `15b-dr`: 15B curves + price-responsive demand (15B's proposed central)

### (0) 15B curve alone at the observed NP (no network)

| zone | DR | n | p_obs inside step-curve clearing interval | mean abs(mid - p_obs) | p99 | max | n width > 1 |
|---|---|---|---|---|---|---|---|
| SE3 | False | 6148 | 1.000 | 0.51 | 1.00 | 2.47 | 3167 |
| SE3 | True | 6148 | 1.000 | 0.24 | 0.50 | 2.47 | 105 |
| SE4 | False | 6148 | 1.000 | 0.54 | 1.98 | 2.55 | 3182 |
| SE4 | True | 6148 | 1.000 | 0.26 | 0.91 | 2.49 | 94 |

### (i) Baseline, added = 0

QHs: 6116; status: ok 6116; dual source: published 6116

| quantity | error distribution (model − observed) |
|---|---|
| SE3 price (EUR/MWh) | n=6116, mean(signed) 0.234, mean|.| 0.236, p50 0.225, p90 0.44, p99 0.564, max 2.45  |
| SE4 price (EUR/MWh) | n=6116, mean(signed) 0.314, mean|.| 0.315, p50 0.29, p90 0.512, p99 0.83, max 2.47  |
| NP SE3 (MW) | n=6116, mean(signed) -7.71e-05, mean|.| 0.000361, p50 2.27e-12, p90 1.15e-10, p99 1.59e-10, max 0.868  |
| NP SE4 (MW) | n=6116, mean(signed) 7.71e-05, mean|.| 0.000361, p50 8.19e-12, p90 4.5e-11, p99 4.02e-10, max 0.868  |
| hub NP SE4_BC (MW) | n=6116, mean(signed) -4.71e-13, mean|.| 1.31e-12, p50 0, p90 0, p99 1.91e-11, max 1.52e-09  |
| hub NP SE4_NB (MW) | n=6116, mean(signed) -3.53e-12, mean|.| 5e-12, p50 0, p90 2.65e-12, p99 6.59e-11, max 9.41e-09  |
| hub NP SE4_SP (MW) | n=6116, mean(signed) 0, mean|.| 0, p50 0, p90 0, p99 0, max 0  |
| hub NP SE3_SWL (MW) | n=6116, mean(signed) 1.46e-13, mean|.| 3.23e-12, p50 0, p90 0, p99 1.13e-10, max 5.86e-10  |
| hub NP SE3_KS (MW) | n=6116, mean(signed) 0, mean|.| 0, p50 0, p90 0, p99 0, max 0  |
| hub NP SE3_FS (MW) | n=6116, mean(signed) -4.12e-12, mean|.| 8.22e-12, p50 0, p90 2.19e-11, p99 1.62e-10, max 9.82e-10  |
| hub NP DK2_KO (MW) | n=6116, mean(signed) -3.28e-13, mean|.| 5.12e-13, p50 0, p90 0, p99 1.57e-11, max 4.06e-10  |
| sum abs(absorbed), all absorbers + external hubs (MW) | n=6116, mean(signed) 9.27e-11, mean|.| 9.27e-11, p50 9.04e-12, p90 2.11e-10, p99 1.23e-09, max 5.2e-08  |

- QHs with abs price error > 0.01 / 1 / 5 EUR/MWh: 6058 / 61 / 0; with any absorber/external moved > 1 MW: 0
- dual fit stage 1 (SE3+SE4 residual) > 1e-3: 0; max abs(mu - mu_published): n=6116, mean(signed) 0.0354, mean|.| 0.0354, p50 0.0102, p90 0.0544, p99 0.467, max 15.9 EUR/MWh
- dual: max other-Nordic price residual n=6116, mean(signed) 0.462, mean|.| 0.462, p50 0.00901, p90 0.738, p99 10.1, max 26.2 EUR/MWh
- dual: max internal-HVDC KKT violation (ATC-line rent / ramping; closes that direction) n=6116, mean(signed) 631, mean|.| 631, p50 65, p90 1.56e+03, p99 1.7e+03, max 1.7e+03 EUR/MWh
- runtime per QH (prepare + solve + 4 price solves): mean 0.111 s, p90 0.135 s

Worst 15 QHs by max abs price error:

| ts_utc | p_obs SE3/SE4 | model SE3/SE4 | range SE3 | range SE4 | NP err SE3/SE4 | dual | binding at NP0 (mu) |
|---|---|---|---|---|---|---|---|
| 2026-12-04 16:45 | 443.53/700.03 | 444.26/702.50 | [443.53, 445.00] | [700.00, 705.00] | 0.0/0.0 | published | CL7 S1-2 (CT172_Tovåsen) (1051.2); SVK_SNITT_3 (ÖST>VÄST) (542.7); 15326_11  65% 420 Namsos-Ogndal + 300 Tunnsjødal-Verdal (187.8); FI_PTC_FI_EL_EXPORT (170.6) |
| 2026-12-04 17:15 | 393.10/650.03 | 393.55/652.50 | [393.10, 394.00] | [650.00, 655.00] | 0.0/0.0 | published | CL7 S1-2 (CT172_Tovåsen) (664.7); SVK_SNITT_3 (ÖST>VÄST) (562.0); FI_PTC_FI_EL_EXPORT (203.0); 15326_11  65% 420 Namsos-Ogndal + 300 Tunnsjødal-Verdal (188.7) |
| 2026-12-04 14:15 | 400.05/677.54 | 402.50/678.77 | [400.00, 405.00] | [677.54, 680.00] | 0.0/0.0 | published | SVK_SNITT_3 (ÖST>VÄST) (602.2); CL7 S1-2 (CT172_Tovåsen) (529.5); FI_PTC_FI_EL_EXPORT (182.0); 15326_11  65% 420 Namsos-Ogndal + 300 Tunnsjødal-Verdal (131.8) |
| 2026-12-04 18:00 | 400.06/666.34 | 402.50/668.17 | [400.00, 405.00] | [666.34, 670.00] | -0.0/-0.0 | published | CL7 S1-2 (CT172_Tovåsen) (607.8); SVK_SNITT_3 (ÖST>VÄST) (590.1); FI_PTC_FI_EL_EXPORT (232.6); 15326_11  65% 420 Namsos-Ogndal + 300 Tunnsjødal-Verdal (196.5) |
| 2026-11-10 17:30 | 430.08/489.18 | 432.50/489.59 | [430.01, 435.00] | [489.18, 490.00] | 0.0/0.0 | published | CL7_S3-4 (GUSTAFS_4_CT72) - CL22_S5-6 (1501.7); SVK_SWEPOL (SE4->PL) (1200.2); PowerTransformer ENDK DK1 ASR KT51  1 Terminal : P (411.0); FI_PTC_RAC_SE1-FI (234.2) |
| 2026-11-10 07:30 | 384.03/594.93 | 384.50/597.32 | [384.00, 385.00] | [594.93, 599.72] | 0.0/-0.0 | published | CL7_S3-4 (GUSTAFS_4_CT72) - CL22_S5-6 (1295.0); CL3_S7 (ÅKER_4_CT30) (1211.3); SVK_SWEPOL (SE4->PL) (1078.6); FI_PTC_FI_EL_EXPORT (462.6) |
| 2026-12-04 12:00 | 348.77/600.11 | 348.88/602.50 | [348.77, 349.00] | [600.01, 605.00] | 0.0/0.0 | published | SVK_SNITT_3 (ÖST>VÄST) (558.4); CL7 S3-4 (CT72_Gustafs) - CL22_S5-6 (283.4); FI_PTC_FI_EL_EXPORT (191.7); 15326_11  65% 420 Namsos-Ogndal + 300 Tunnsjødal-Verdal (123.0) |
| 2026-12-04 12:45 | 376.22/585.26 | 376.53/587.63 | [376.06, 377.00] | [585.26, 590.00] | -0.0/-0.0 | published | CL7 S3-4 (CT72_Gustafs) - CL22_S5-6 (785.6); SVK_SNITT_3 (ÖST>VÄST) (428.4); FI_PTC_FI_EL_EXPORT (162.1); 15326_11  65% 420 Namsos-Ogndal + 300 Tunnsjødal-Verdal (74.0) |
| 2026-12-04 15:30 | 382.75/690.16 | 382.86/692.51 | [382.73, 383.00] | [690.02, 695.00] | 0.0/0.0 | published | SVK_SNITT_3 (ÖST>VÄST) (699.7); FI_PTC_FI_EL_EXPORT (266.1); 15326_11  65% 420 Namsos-Ogndal + 300 Tunnsjødal-Verdal (259.5); CL7 S1-2 (CT172_Tovåsen) (139.2) |
| 2026-12-04 16:15 | 392.62/715.31 | 393.25/717.64 | [392.50, 394.00] | [715.27, 720.00] | 0.0/0.0 | published | SVK_SNITT_3 (ÖST>VÄST) (739.4); 15326_11  65% 420 Namsos-Ogndal + 300 Tunnsjødal-Verdal (274.9); FI_PTC_FI_EL_EXPORT (170.1); CL7 S1-2 (CT172_Tovåsen) (69.8) |
| 2026-12-04 08:15 | 443.89/635.23 | 444.44/637.52 | [443.89, 445.00] | [635.04, 640.00] | -0.0/0.0 | published | CL7 S1-2 (CT172_Tovåsen) (1608.0); SVK_SNITT_3 (ÖST>VÄST) (361.3); FI_PTC_FI_EL_EXPORT (93.7); FI_PTC_RAC_SE1-FI (65.7) |
| 2026-12-04 07:00 | 473.10/669.85 | 474.05/672.12 | [473.10, 475.00] | [669.85, 674.40] | 0.0/-0.0 | published | CL7 S3-4 (CT72_Gustafs) - CL22_S5-6 (1484.6); SVK_SNITT_3 (ÖST>VÄST) (360.0); FI_PTC_RAC_SE1-FI (195.1); DK2_SV_IMP (45.6) |
| 2026-12-04 06:30 | 481.28/650.43 | 483.14/652.69 | [481.28, 485.00] | [650.37, 655.00] | -0.0/0.0 | published | CL7 S1-2 (CT172_Tovåsen) (2007.8); SVK_SNITT_3 (ÖST>VÄST) (304.1); FI_PTC_RAC_SE1-FI (92.5); FI_PTC_FI_EL_EXPORT (62.2) |
| 2026-12-04 13:15 | 357.50/595.49 | 357.75/597.74 | [357.50, 358.00] | [595.49, 600.00] | 0.0/0.0 | published | SVK_SNITT_3 (ÖST>VÄST) (519.2); CL7 S3-4 (CT72_Gustafs) - CL22_S5-6 (432.2); FI_PTC_FI_EL_EXPORT (216.5); 15326_11  65% 420 Namsos-Ogndal + 300 Tunnsjødal-Verdal (109.3) |
| 2026-12-04 16:00 | 395.15/710.56 | 395.58/712.77 | [395.15, 396.00] | [710.53, 715.00] | 0.0/0.0 | published | SVK_SNITT_3 (ÖST>VÄST) (718.8); 15326_11  65% 420 Namsos-Ogndal + 300 Tunnsjødal-Verdal (268.5); FI_PTC_FI_EL_EXPORT (195.0); CL7 S1-2 (CT172_Tovåsen) (154.2) |

### (ii) Step-5 facts: added SE4 MW 0..3000

**2026-12-04 15:45 UTC** — binding at 0: SVK_SNITT_3 (ÖST>VÄST) [PTC] (784.8); FI_PTC_FI_EL_EXPORT [PTC] (252.9); 15326_11  65% 420 Namsos-Ogndal + 300 Tunnsjødal-Verdal [CNE] (220.0); AC_Maximum_SE4_NB [AC] (112.2); FL6 S5-6 (FT64_Hemsjö) - FL24_S1-2 [CNE] (18.9); FI_PTC_RAC_SE1-FI [PTC] (18.7); DK1_NL_IMP [PTC] (14.3). dNP_SE4/da (0->200 MW) = 0.98

| added SE4 MW | SE3 | SE4 | spread | NP SE3 | NP SE4 | absorbed (MW) |
|---|---|---|---|---|---|---|
| 0 | 408.75 | 747.76 | 339.01 | -4321 | -1987 |  |
| 200 | 420.00 | 744.32 | 324.32 | -4308 | -1792 | SE1 6; DK2 203 |
| 500 | 425.00 | 717.73 | 292.73 | -4301 | -1512 | SE1 9; NO2 8; DK2 259; SE4_BC 220 |
| 1000 | 450.00 | 639.86 | 189.86 | -4267 | -1076 | SE1 23; NO2 31; DK2 259; SE4_BC 615; SE4_NB 38 |
| 1500 | 455.00 | 639.83 | 184.83 | -4264 | -576 | SE1 24; NO2 44; DK2 259; SE4_BC 615; SE4_NB 527 |
| 2000 | 463.24 | 632.29 | 169.05 | -4253 | -80 | SE1 27; NO2 65; DK2 259; SE4_BC 615; SE4_NB 1010 |
| 3000 | 374.00 | 444.69 | 70.69 | -4411 | 684 | SE1 53; NO2 254; DK2 259; SE4_BC 615; SE4_NB 1400 |

**2026-11-09 16:15 UTC** — binding at 0: CL7_S3-4 (GUSTAFS_4_CT72) - CL22_S5-6 [CNE] (1508.7); CL3_S7 (ÅKER_4_CT30) [CNE] (1449.1); FI_PTC_FI_EL_EXPORT [PTC] (386.1); AC_Maximum_SE4_NB [AC] (111.5); L13704_183  70% 420 Namsos-Ogndal + 300 Tunnsjødal-Verdal [CNE] (57.8); DK1_NL_IMP [PTC] (47.0); AC_Maximum_SE3_SWL [AC] (21.9). dNP_SE4/da (0->200 MW) = 0.96

| added SE4 MW | SE3 | SE4 | spread | NP SE3 | NP SE4 | absorbed (MW) |
|---|---|---|---|---|---|---|
| 0 | 434.54 | 682.56 | 248.03 | -4040 | -2026 |  |
| 200 | 455.53 | 674.32 | 218.79 | -4013 | -1834 | DK2 218 |
| 500 | 460.00 | 673.62 | 213.62 | -4010 | -1534 | NO4 1; DK2 180; SE4_BC 341 |
| 1000 | 510.00 | 640.31 | 130.31 | -3946 | -1058 | NO4 3; DK2 695; SE4_BC 364 |
| 1500 | 520.00 | 640.07 | 120.07 | -3934 | -558 | NO4 4; DK2 695; SE4_BC 876 |
| 2000 | 455.00 | 604.07 | 149.07 | -4017 | -90 | DK2 695; SE4_BC 956; SE4_NB 307 |
| 3000 | 379.70 | 585.37 | 205.67 | -4136 | 898 | NO2 94; DK2 695; SE4_BC 956; SE4_NB 1083 |

**2026-11-10 07:30 UTC** — binding at 0: CL7_S3-4 (GUSTAFS_4_CT72) - CL22_S5-6 [CNE] (1295.0); CL3_S7 (ÅKER_4_CT30) [CNE] (1211.3); SVK_SWEPOL (PL->SE4) [PTC] (621.4); FI_PTC_FI_EL_EXPORT [PTC] (462.6); PowerTransformer ENDK DK1 ASR KT51  1 Terminal : P [CNE] (410.8); AC_Maximum_SE4_NB [AC] (162.0); L13704_183  70% 420 Namsos-Ogndal + 300 Tunnsjødal-Verdal [CNE] (85.0); DK2_VE_IMP [PTC] (71.2); 16146_11  65% 420 Klæbu-Surna + 300 Klæbu-Orkdal [CNE] (25.1); DK1_NL_IMP [PTC] (21.6); AC_Maximum_SE3_SWL [AC] (19.0). dNP_SE4/da (0->200 MW) = 0.87

| added SE4 MW | SE3 | SE4 | spread | NP SE3 | NP SE4 | absorbed (MW) |
|---|---|---|---|---|---|---|
| 0 | 384.50 | 597.32 | 212.82 | -4008 | -2051 |  |
| 200 | 384.50 | 568.58 | 184.08 | -4008 | -1877 | DK2 175 |
| 500 | 384.50 | 568.58 | 184.08 | -4008 | -1577 | DK2 475 |
| 1000 | 384.50 | 568.58 | 184.08 | -4008 | -1077 | DK2 975 |
| 1500 | 384.50 | 488.22 | 103.72 | -4008 | -694 | DK2 998; SE4_BC 340; SE4_NB 20 |
| 2000 | 384.50 | 485.41 | 100.91 | -4008 | -196 | DK2 998; SE4_BC 370; SE4_NB 488 |
| 3000 | 372.27 | 463.84 | 91.57 | -4072 | 769 | DK2 998; SE4_BC 955; SE4_NB 804 |

### (iii) Response on random QHs

300 QHs, added [0, 200, 250, 500, 750, 1000, 1250, 1500, 1750, 2000, 2250, 2500, 2750, 3000] MW, one zone at a time (failed solves: 0).

- added SE4: own-price increases 13 of 3900 steps (max 3.6e-05); cross-price increases 916 steps in 231 QHs (max 38.7, median 0.896 EUR/MWh per grid step)
- added SE3: own-price increases 14 of 3900 steps (max 3.09e-06); cross-price increases 679 steps in 198 QHs (max 44.3, median 3.08 EUR/MWh per grid step)

- dNP_SE4/da_SE4 at 0->200 MW (15B: observed 0.63–0.81 MW/MW, 0.74 overall): all 300 QHs mean 0.89, p10/50/90 0.62/0.99/1.00; QHs with SE4 > 200 EUR/MWh (168): mean 0.94, median 0.99

| added MW (zone) | SE4 near floor | SE4 <= 0 | SE3 near floor | SE3 <= 0 | SE4 spill > 1 MW |
|---|---|---|---|---|---|
| 500 (SE4) | 5.0% | 5.0% | 0.7% | 2.0% | 0.0% |
| 1000 (SE4) | 6.3% | 6.7% | 0.7% | 2.3% | 0.0% |
| 2000 (SE4) | 9.7% | 10.0% | 0.3% | 1.0% | 4.7% |
| 3000 (SE4) | 13.7% | 13.7% | 0.7% | 1.3% | 7.7% |
| 500 (SE3) | 0.0% | 0.0% | 5.0% | 5.3% | 0.0% |
| 1000 (SE3) | 0.0% | 0.0% | 7.0% | 7.7% | 0.0% |
| 2000 (SE3) | 0.0% | 0.3% | 14.3% | 15.0% | 0.0% |
| 3000 (SE3) | 0.7% | 1.0% | 18.7% | 19.7% | 0.0% |

### (v) Absorption-cap sensitivity (cap per absorber / external hub, MW)

100 sample QHs + the 3 fact QHs. Means over the sample (change vs added 0, EUR/MWh):

| cap | dNP_SE4/da 0->200 | dSE4 +1000 | dSE3 +1000 | dSE4 +2000 | dSE3 +2000 |
|---|---|---|---|---|---|
| inf | 0.88 | -30.8 | -0.9 | -93.5 | -9.9 |
| 1000 | 0.88 | -31.0 | -1.1 | -98.6 | -11.3 |
| 250 | 0.88 | -59.1 | -7.8 | -142.4 | -34.1 |
| 0 | 0.20 | -187.6 | -52.1 | -331.0 | -94.4 |

Fact QHs (SE3 / SE4 price at added SE4 0 / 1000 / 2000 MW):

| QH | cap | SE3 | SE4 |
|---|---|---|---|
| 2026-11-09 16:15 | 0 | 435 / 302 / 187 | 683 / 305 / 187 |
| 2026-11-09 16:15 | 250 | 435 / 494 / 382 | 683 / 613 / 382 |
| 2026-11-09 16:15 | 1000 | 435 / 510 / 455 | 683 / 640 / 604 |
| 2026-11-09 16:15 | inf | 435 / 510 / 455 | 683 / 640 / 604 |
| 2026-11-10 07:30 | 0 | 385 / 284 / 174 | 597 / 287 / 174 |
| 2026-11-10 07:30 | 250 | 385 / 385 / 356 | 597 / 497 / 356 |
| 2026-11-10 07:30 | 1000 | 385 / 385 / 385 | 597 / 569 / 485 |
| 2026-11-10 07:30 | inf | 385 / 385 / 385 | 597 / 569 / 485 |
| 2026-12-04 15:45 | 0 | 409 / 306 / 180 | 748 / 306 / 180 |
| 2026-12-04 15:45 | 250 | 409 / 426 / 294 | 748 / 505 / 345 |
| 2026-12-04 15:45 | 1000 | 409 / 450 / 461 | 748 / 640 / 620 |
| 2026-12-04 15:45 | inf | 409 / 450 / 463 | 748 / 640 / 632 |

### (iv) Added SE4 MW needed vs step 5 / step 14 (expensive QHs)

status: ok 300

| quantity | distribution (MW) |
|---|---|
| model_mw_to_se3_plus_1 | n=300 (finite 300), mean 3335, p10/25/50/75/90 488/1533/3350/4863/6318 |
| model_mw_to_spread_10 | n=300 (finite 300), mean 2506, p10/25/50/75/90 469/1094/2500/3574/5156 |
| headroom_mw | n=300 (finite 300), mean 814, p10/25/50/75/90 300/300/300/1252/2032 |
| export_headroom_fb_mw | n=300 (finite 300), mean 514, p10/25/50/75/90 0/0/0/952/1732 |
| beta14_to_spread_10_mw | n=300 (finite 300), mean 6272, p10/25/50/75/90 1535/3165/6423/8857/11049 |
| beta14_to_se3_mw | n=300 (finite 300), mean 7181, p10/25/50/75/90 2444/4074/7332/9766/11958 |

spread <= 10 reached with SE3 or SE4 near its curve floor: 2 QHs

finite & beta>0 (300 QHs): corr(model, beta-14) 0.19; median ratio model/beta-14 0.40; implied mean beta (spread-10)/MW = 0.0278 (median)

## `15b-supply`: 15B curves, price-taking demand (demand_mw)

### (i) Baseline, added = 0

QHs: 6116; status: ok 6116; dual source: published 6116

| quantity | error distribution (model − observed) |
|---|---|
| SE3 price (EUR/MWh) | n=6116, mean(signed) 0.587, mean|.| 0.587, p50 0.585, p90 0.936, p99 1, max 2.45  |
| SE4 price (EUR/MWh) | n=6116, mean(signed) 0.685, mean|.| 0.689, p50 0.672, p90 0.96, p99 1.9, max 7.03  |
| NP SE3 (MW) | n=6116, mean(signed) -1.29e-12, mean|.| 5.79e-12, p50 4.55e-13, p90 1.73e-11, p99 5.09e-11, max 9.75e-11  |
| NP SE4 (MW) | n=6116, mean(signed) 2.98e-13, mean|.| 5.06e-12, p50 1.36e-12, p90 9.09e-12, p99 6.84e-11, max 7.09e-10  |
| hub NP SE4_BC (MW) | n=6116, mean(signed) 3.08e-14, mean|.| 2.11e-13, p50 0, p90 0, p99 4.24e-12, max 1.33e-10  |
| hub NP SE4_NB (MW) | n=6116, mean(signed) -9.9e-15, mean|.| 1e-12, p50 0, p90 1.62e-12, p99 1.9e-11, max 6.86e-10  |
| hub NP SE4_SP (MW) | n=6116, mean(signed) 0, mean|.| 0, p50 0, p90 0, p99 0, max 0  |
| hub NP SE3_SWL (MW) | n=6116, mean(signed) -6.44e-13, mean|.| 2.01e-12, p50 0, p90 0, p99 2.17e-11, max 6.01e-09  |
| hub NP SE3_KS (MW) | n=6116, mean(signed) 0, mean|.| 0, p50 0, p90 0, p99 0, max 0  |
| hub NP SE3_FS (MW) | n=6116, mean(signed) 1.21e-14, mean|.| 1.28e-12, p50 0, p90 2.88e-12, p99 1.9e-11, max 2.7e-10  |
| hub NP DK2_KO (MW) | n=6116, mean(signed) -2.37e-13, mean|.| 5.58e-13, p50 0, p90 0, p99 5.24e-12, max 7.29e-10  |
| sum abs(absorbed), all absorbers + external hubs (MW) | n=6116, mean(signed) 2.63e-11, mean|.| 2.63e-11, p50 1.83e-12, p90 3.87e-11, p99 4.88e-10, max 1.8e-09  |

- QHs with abs price error > 0.01 / 1 / 5 EUR/MWh: 6116 / 353 / 1; with any absorber/external moved > 1 MW: 0
- dual fit stage 1 (SE3+SE4 residual) > 1e-3: 0; max abs(mu - mu_published): n=6116, mean(signed) 0.0354, mean|.| 0.0354, p50 0.0102, p90 0.0544, p99 0.467, max 15.9 EUR/MWh
- dual: max other-Nordic price residual n=6116, mean(signed) 0.462, mean|.| 0.462, p50 0.00901, p90 0.738, p99 10.1, max 26.2 EUR/MWh
- dual: max internal-HVDC KKT violation (ATC-line rent / ramping; closes that direction) n=6116, mean(signed) 631, mean|.| 631, p50 65, p90 1.56e+03, p99 1.7e+03, max 1.7e+03 EUR/MWh
- runtime per QH (prepare + solve + 4 price solves): mean 0.078 s, p90 0.084 s

Worst 15 QHs by max abs price error:

| ts_utc | p_obs SE3/SE4 | model SE3/SE4 | range SE3 | range SE4 | NP err SE3/SE4 | dual | binding at NP0 (mu) |
|---|---|---|---|---|---|---|---|
| 2026-12-08 00:00 | 28.65/47.83 | 29.33/40.80 | [28.65, 30.00] | [31.82, 49.78] | -0.0/0.0 | published | SVK_HASLE (SE3>NO1) (176.3); ACLineSegment ENDK DK2 E_MSOS-SOS 1  F Terminal : F (119.1); PowerTransformer ENDK DK1 TJE KT51  2 Terminal : S (105.4); 16146_11  45% 420 Nea-Klæbu + 420 Namsos-Ogndal + 300 Tunnsjødal-Verdal (66.5) |
| 2026-11-15 08:30 | 41.72/65.35 | 41.86/62.14 | [41.72, 42.00] | [57.12, 67.16] | 0.0/0.0 | published | 13427_11  40% 420 Hasle-Langerud + Hasle    T6 Transformator P (81.5); 15351_11  55% S Ertsmyra 420 Pol1 X (Side 2) + 55% S Ertsmyra 420 Pol2 X (Side 2) + 420 Loviseholm-Halden + 420 Borgvik-Hasle (79.7); L13461_11  55% 420 Nea-Klæbu + 420 Namsos-Ogndal + 300 Tunnsjødal-Verdal (60.0); SVK_SNITT_3 (ÖST>VÄST) (59.1) |
| 2026-11-10 17:15 | 459.84/525.00 | 461.90/527.50 | [459.84, 463.96] | [525.00, 530.00] | 0.0/-0.0 | published | CL7_S3-4 (GUSTAFS_4_CT72) - CL22_S5-6 (1661.1); SVK_SWEPOL (SE4->PL) (1163.3); PowerTransformer ENDK DK1 ASR KT51  1 Terminal : P (720.2); FI_PTC_RAC_SE1-FI (257.0) |
| 2026-11-11 13:45 | 366.57/405.01 | 367.21/407.50 | [366.42, 368.00] | [405.01, 410.00] | -0.0/0.0 | published | CL7_S1-2 (TOVÅSEN_4_CT172) (903.5); L13704_183  70% 420 Namsos-Ogndal + 300 Tunnsjødal-Verdal (465.9); FI_PTC_RAC_SE1-FI (120.7); CL3_S7 (ÅKER_4_CT30) (95.9) |
| 2026-12-04 16:45 | 443.53/700.03 | 444.27/702.50 | [443.53, 445.00] | [700.00, 705.00] | 0.0/0.0 | published | CL7 S1-2 (CT172_Tovåsen) (1051.2); SVK_SNITT_3 (ÖST>VÄST) (542.7); 15326_11  65% 420 Namsos-Ogndal + 300 Tunnsjødal-Verdal (187.8); FI_PTC_FI_EL_EXPORT (170.6) |
| 2026-12-04 17:15 | 393.10/650.03 | 393.55/652.50 | [393.10, 394.00] | [650.00, 655.00] | 0.0/0.0 | published | CL7 S1-2 (CT172_Tovåsen) (664.7); SVK_SNITT_3 (ÖST>VÄST) (562.0); FI_PTC_FI_EL_EXPORT (203.0); 15326_11  65% 420 Namsos-Ogndal + 300 Tunnsjødal-Verdal (188.7) |
| 2026-11-09 06:45 | 286.75/444.97 | 287.37/447.42 | [286.75, 288.00] | [444.97, 449.88] | 0.0/-0.0 | published | CL7_S1-2 (TOVÅSEN_4_CT172) (956.0); CL3_S7 (ÅKER_4_CT30) (930.4); CL7_S3-4 (GUSTAFS_4_CT72) - CL22_S5-6 (209.4); FI_PTC_FI_EL_EXPORT (187.8) |
| 2026-12-04 14:15 | 400.05/677.54 | 402.50/678.77 | [400.00, 405.00] | [677.54, 680.00] | 0.0/0.0 | published | SVK_SNITT_3 (ÖST>VÄST) (602.2); CL7 S1-2 (CT172_Tovåsen) (529.5); FI_PTC_FI_EL_EXPORT (182.0); 15326_11  65% 420 Namsos-Ogndal + 300 Tunnsjødal-Verdal (131.8) |
| 2026-12-04 18:00 | 400.06/666.34 | 402.50/668.17 | [400.00, 405.00] | [666.34, 670.00] | 0.0/-0.0 | published | CL7 S1-2 (CT172_Tovåsen) (607.8); SVK_SNITT_3 (ÖST>VÄST) (590.1); FI_PTC_FI_EL_EXPORT (232.6); 15326_11  65% 420 Namsos-Ogndal + 300 Tunnsjødal-Verdal (196.5) |
| 2026-10-29 15:45 | 166.60/455.07 | 167.30/457.50 | [166.60, 168.00] | [455.00, 460.00] | 0.0/0.0 | published | FL8_S2-4 (HALL_4_FT81) (1267.1); DK1_NL_EXP (1245.6); AC_Minimum_SE3_SWL (1237.3); FI_PTC_FI_EL_EXPORT (351.7) |
| 2026-11-10 17:30 | 430.08/489.18 | 432.50/490.45 | [430.01, 435.00] | [489.18, 491.72] | 0.0/0.0 | published | CL7_S3-4 (GUSTAFS_4_CT72) - CL22_S5-6 (1501.7); SVK_SWEPOL (SE4->PL) (1200.2); PowerTransformer ENDK DK1 ASR KT51  1 Terminal : P (411.0); FI_PTC_RAC_SE1-FI (234.2) |
| 2026-11-10 07:30 | 384.03/594.93 | 385.00/597.32 | [384.00, 386.00] | [594.93, 599.72] | 0.0/0.0 | published | CL7_S3-4 (GUSTAFS_4_CT72) - CL22_S5-6 (1295.0); CL3_S7 (ÅKER_4_CT30) (1211.3); SVK_SWEPOL (SE4->PL) (1078.6); FI_PTC_FI_EL_EXPORT (462.6) |
| 2026-12-04 11:15 | 298.14/534.93 | 299.01/537.32 | [298.03, 300.00] | [534.93, 539.72] | 0.0/0.0 | published | SVK_SNITT_3 (ÖST>VÄST) (538.2); FI_PTC_FI_EL_EXPORT (183.7); 15326_11  65% 420 Namsos-Ogndal + 300 Tunnsjødal-Verdal (118.4); CL7 S3-4 (CT72_Gustafs) - CL22_S5-6 (69.0) |
| 2026-12-04 12:00 | 348.77/600.11 | 349.38/602.50 | [348.77, 350.00] | [600.01, 605.00] | 0.0/0.0 | published | SVK_SNITT_3 (ÖST>VÄST) (558.4); CL7 S3-4 (CT72_Gustafs) - CL22_S5-6 (283.4); FI_PTC_FI_EL_EXPORT (191.7); 15326_11  65% 420 Namsos-Ogndal + 300 Tunnsjødal-Verdal (123.0) |
| 2026-12-04 06:15 | 389.07/544.92 | 389.53/547.30 | [389.07, 390.00] | [544.92, 549.68] | 0.0/-0.0 | published | CL7 S1-2 (CT172_Tovåsen) (1452.2); SVK_SNITT_3 (ÖST>VÄST) (298.2); FI_PTC_RAC_SE1-FI (150.2); DK2_SV_IMP (28.8) |

### (ii) Step-5 facts: added SE4 MW 0..3000

**2026-12-04 15:45 UTC** — binding at 0: SVK_SNITT_3 (ÖST>VÄST) [PTC] (784.8); FI_PTC_FI_EL_EXPORT [PTC] (252.9); 15326_11  65% 420 Namsos-Ogndal + 300 Tunnsjødal-Verdal [CNE] (220.0); AC_Maximum_SE4_NB [AC] (112.2); FL6 S5-6 (FT64_Hemsjö) - FL24_S1-2 [CNE] (18.9); FI_PTC_RAC_SE1-FI [PTC] (18.7); DK1_NL_IMP [PTC] (14.3). dNP_SE4/da (0->200 MW) = 0.98

| added SE4 MW | SE3 | SE4 | spread | NP SE3 | NP SE4 | absorbed (MW) |
|---|---|---|---|---|---|---|
| 0 | 408.75 | 747.76 | 339.01 | -4321 | -1987 |  |
| 200 | 420.00 | 744.32 | 324.32 | -4308 | -1792 | SE1 6; DK2 203 |
| 500 | 425.00 | 717.73 | 292.73 | -4301 | -1512 | SE1 9; NO2 8; DK2 259; SE4_BC 220 |
| 1000 | 450.00 | 639.86 | 189.86 | -4267 | -1076 | SE1 23; NO2 31; DK2 259; SE4_BC 615; SE4_NB 38 |
| 1500 | 455.00 | 639.83 | 184.83 | -4264 | -576 | SE1 24; NO2 44; DK2 259; SE4_BC 615; SE4_NB 527 |
| 2000 | 463.24 | 632.29 | 169.05 | -4253 | -80 | SE1 27; NO2 65; DK2 259; SE4_BC 615; SE4_NB 1010 |
| 3000 | 312.05 | 373.92 | 61.87 | -4445 | 713 | SE1 48; NO2 255; DK2 259; SE4_BC 615; SE4_NB 1400 |

**2026-11-09 16:15 UTC** — binding at 0: CL7_S3-4 (GUSTAFS_4_CT72) - CL22_S5-6 [CNE] (1508.7); CL3_S7 (ÅKER_4_CT30) [CNE] (1449.1); FI_PTC_FI_EL_EXPORT [PTC] (386.1); AC_Maximum_SE4_NB [AC] (111.5); L13704_183  70% 420 Namsos-Ogndal + 300 Tunnsjødal-Verdal [CNE] (57.8); DK1_NL_IMP [PTC] (47.0); AC_Maximum_SE3_SWL [AC] (21.9). dNP_SE4/da (0->200 MW) = 0.96

| added SE4 MW | SE3 | SE4 | spread | NP SE3 | NP SE4 | absorbed (MW) |
|---|---|---|---|---|---|---|
| 0 | 434.54 | 682.56 | 248.03 | -4040 | -2026 |  |
| 200 | 455.53 | 674.32 | 218.79 | -4013 | -1834 | DK2 218 |
| 500 | 460.00 | 673.62 | 213.62 | -4010 | -1534 | NO4 1; DK2 180; SE4_BC 341 |
| 1000 | 510.00 | 640.31 | 130.31 | -3946 | -1058 | NO4 3; DK2 695; SE4_BC 364 |
| 1500 | 520.00 | 640.07 | 120.07 | -3934 | -558 | NO4 4; DK2 695; SE4_BC 876 |
| 2000 | 455.00 | 604.07 | 149.07 | -4017 | -90 | DK2 695; SE4_BC 956; SE4_NB 307 |
| 3000 | 365.51 | 584.44 | 218.94 | -4131 | 894 | NO2 99; DK2 695; SE4_BC 956; SE4_NB 1079 |

**2026-11-10 07:30 UTC** — binding at 0: L13704_183  70% 420 Namsos-Ogndal + 300 Tunnsjødal-Verdal [CNE] (752.0); SVK_SWEPOL (PL->SE4) [PTC] (603.9); CL3_S7 (ÅKER_4_CT30) [CNE] (538.3); PowerTransformer ENDK DK1 ASR KT51  1 Terminal : P [CNE] (527.6); CL7_S3-4 (GUSTAFS_4_CT72) - CL22_S5-6 [CNE] (298.2); FI_PTC_FI_EL_EXPORT [PTC] (249.5); AC_Maximum_SE4_NB [AC] (126.6); SVK_SNITT_4 (SE3->SE4) [PTC] (124.2); DK2_VE_IMP [PTC] (88.8); DK1_NL_IMP [PTC] (21.5). dNP_SE4/da (0->200 MW) = 0.88

| added SE4 MW | SE3 | SE4 | spread | NP SE3 | NP SE4 | absorbed (MW) |
|---|---|---|---|---|---|---|
| 0 | 385.00 | 597.32 | 212.32 | -4008 | -2051 |  |
| 200 | 385.00 | 568.58 | 183.58 | -4008 | -1875 | DK2 176 |
| 500 | 385.00 | 568.58 | 183.58 | -4008 | -1575 | DK2 476 |
| 1000 | 385.00 | 568.58 | 183.58 | -4008 | -1075 | DK2 976 |
| 1500 | 385.00 | 488.22 | 103.22 | -4008 | -639 | DK2 998; SE4_BC 340; SE4_NB 75 |
| 2000 | 385.00 | 485.41 | 100.41 | -4008 | -139 | DK2 998; SE4_BC 422; SE4_NB 493 |
| 3000 | 347.31 | 460.35 | 113.04 | -4057 | 841 | NO2 23; NO4 2; DK2 998; SE4_BC 955; SE4_NB 866 |

### (iii) Response on random QHs

300 QHs, added [0, 200, 250, 500, 750, 1000, 1250, 1500, 1750, 2000, 2250, 2500, 2750, 3000] MW, one zone at a time (failed solves: 0).

- added SE4: own-price increases 23 of 3900 steps (max 3.98e-05); cross-price increases 915 steps in 235 QHs (max 51.3, median 1.05 EUR/MWh per grid step)
- added SE3: own-price increases 23 of 3900 steps (max 0.000187); cross-price increases 593 steps in 197 QHs (max 140, median 3.81 EUR/MWh per grid step)

- dNP_SE4/da_SE4 at 0->200 MW (15B: observed 0.63–0.81 MW/MW, 0.74 overall): all 300 QHs mean 0.91, p10/50/90 0.78/0.99/1.00; QHs with SE4 > 200 EUR/MWh (168): mean 0.95, median 0.99

| added MW (zone) | SE4 near floor | SE4 <= 0 | SE3 near floor | SE3 <= 0 | SE4 spill > 1 MW |
|---|---|---|---|---|---|
| 500 (SE4) | 5.7% | 5.7% | 0.7% | 2.0% | 0.0% |
| 1000 (SE4) | 6.7% | 7.0% | 0.7% | 2.3% | 0.3% |
| 2000 (SE4) | 9.7% | 10.0% | 0.3% | 1.0% | 5.0% |
| 3000 (SE4) | 14.7% | 15.0% | 0.7% | 1.3% | 8.0% |
| 500 (SE3) | 0.0% | 0.0% | 6.7% | 7.0% | 0.0% |
| 1000 (SE3) | 0.0% | 0.0% | 12.0% | 12.7% | 0.0% |
| 2000 (SE3) | 0.0% | 0.3% | 17.0% | 17.7% | 0.0% |
| 3000 (SE3) | 0.7% | 1.0% | 20.3% | 21.7% | 0.0% |

### (iv) Added SE4 MW needed vs step 5 / step 14 (expensive QHs)

status: ok 300

| quantity | distribution (MW) |
|---|---|
| model_mw_to_se3_plus_1 | n=300 (finite 300), mean 3132, p10/25/50/75/90 430/1436/3154/4609/5938 |
| model_mw_to_spread_10 | n=300 (finite 300), mean 2369, p10/25/50/75/90 371/1064/2354/3379/4727 |
| headroom_mw | n=300 (finite 300), mean 814, p10/25/50/75/90 300/300/300/1252/2032 |
| export_headroom_fb_mw | n=300 (finite 300), mean 514, p10/25/50/75/90 0/0/0/952/1732 |
| beta14_to_spread_10_mw | n=300 (finite 300), mean 6272, p10/25/50/75/90 1535/3165/6423/8857/11049 |
| beta14_to_se3_mw | n=300 (finite 300), mean 7181, p10/25/50/75/90 2444/4074/7332/9766/11958 |

spread <= 10 reached with SE3 or SE4 near its curve floor: 4 QHs

finite & beta>0 (300 QHs): corr(model, beta-14) 0.20; median ratio model/beta-14 0.39; implied mean beta (spread-10)/MW = 0.0285 (median)

## `15b-dr-x0.5`: 15B slope x0.5, with DR

### (i) Baseline, added = 0

QHs: 6116; status: infeasible:HighsModelStatus.kUnknown 1, ok 6115; dual source: published 6115

| quantity | error distribution (model − observed) |
|---|---|
| SE3 price (EUR/MWh) | n=6115, mean(signed) 0.231, mean|.| 0.234, p50 0.225, p90 0.44, p99 0.774, max 2.45  |
| SE4 price (EUR/MWh) | n=6115, mean(signed) 0.308, mean|.| 0.311, p50 0.28, p90 0.509, p99 0.907, max 2.47  |
| NP SE3 (MW) | n=6115, mean(signed) 1.3e-05, mean|.| 0.000451, p50 2.27e-12, p90 1.24e-10, p99 1.59e-10, max 1.42  |
| NP SE4 (MW) | n=6115, mean(signed) -1.3e-05, mean|.| 0.000451, p50 6.14e-12, p90 5e-11, p99 3.84e-10, max 1.42  |
| hub NP SE4_BC (MW) | n=6115, mean(signed) -2.92e-13, mean|.| 1.12e-12, p50 0, p90 0, p99 1.67e-11, max 1.22e-09  |
| hub NP SE4_NB (MW) | n=6115, mean(signed) -3.18e-12, mean|.| 4.43e-12, p50 0, p90 1.95e-12, p99 7.13e-11, max 7.55e-09  |
| hub NP SE4_SP (MW) | n=6115, mean(signed) 0, mean|.| 0, p50 0, p90 0, p99 0, max 0  |
| hub NP SE3_SWL (MW) | n=6115, mean(signed) 2.95e-14, mean|.| 3.4e-12, p50 0, p90 0, p99 1.02e-10, max 1.5e-09  |
| hub NP SE3_KS (MW) | n=6115, mean(signed) 0, mean|.| 0, p50 0, p90 0, p99 0, max 0  |
| hub NP SE3_FS (MW) | n=6115, mean(signed) -4.17e-12, mean|.| 7.25e-12, p50 0, p90 1.73e-11, p99 1.24e-10, max 7.96e-10  |
| hub NP DK2_KO (MW) | n=6115, mean(signed) -1.59e-13, mean|.| 4.12e-13, p50 0, p90 0, p99 1.12e-11, max 3.36e-10  |
| sum abs(absorbed), all absorbers + external hubs (MW) | n=6115, mean(signed) 8.62e-11, mean|.| 8.62e-11, p50 6.94e-12, p90 1.99e-10, p99 1.21e-09, max 4.18e-08  |

- QHs with abs price error > 0.01 / 1 / 5 EUR/MWh: 6059 / 73 / 0; with any absorber/external moved > 1 MW: 0
- dual fit stage 1 (SE3+SE4 residual) > 1e-3: 0; max abs(mu - mu_published): n=6115, mean(signed) 0.0354, mean|.| 0.0354, p50 0.0102, p90 0.0544, p99 0.467, max 15.9 EUR/MWh
- dual: max other-Nordic price residual n=6115, mean(signed) 0.462, mean|.| 0.462, p50 0.00901, p90 0.738, p99 10.1, max 26.2 EUR/MWh
- dual: max internal-HVDC KKT violation (ATC-line rent / ramping; closes that direction) n=6115, mean(signed) 631, mean|.| 631, p50 65, p90 1.56e+03, p99 1.7e+03, max 1.7e+03 EUR/MWh
- runtime per QH (prepare + solve + 4 price solves): mean 0.118 s, p90 0.144 s

Worst 15 QHs by max abs price error:

| ts_utc | p_obs SE3/SE4 | model SE3/SE4 | range SE3 | range SE4 | NP err SE3/SE4 | dual | binding at NP0 (mu) |
|---|---|---|---|---|---|---|---|
| 2026-12-04 17:15 | 393.10/650.03 | 393.81/652.50 | [392.78, 394.83] | [650.00, 655.00] | -0.0/0.0 | published | CL7 S1-2 (CT172_Tovåsen) (664.7); SVK_SNITT_3 (ÖST>VÄST) (562.0); FI_PTC_FI_EL_EXPORT (203.0); 15326_11  65% 420 Namsos-Ogndal + 300 Tunnsjødal-Verdal (188.7) |
| 2026-12-04 16:45 | 443.53/700.03 | 444.38/702.50 | [443.53, 445.23] | [700.00, 705.00] | -0.0/0.0 | published | CL7 S1-2 (CT172_Tovåsen) (1051.2); SVK_SNITT_3 (ÖST>VÄST) (542.7); 15326_11  65% 420 Namsos-Ogndal + 300 Tunnsjødal-Verdal (187.8); FI_PTC_FI_EL_EXPORT (170.6) |
| 2026-11-10 07:30 | 384.03/594.93 | 384.50/597.39 | [384.00, 385.00] | [594.93, 599.86] | 0.0/0.0 | published | CL7_S3-4 (GUSTAFS_4_CT72) - CL22_S5-6 (1295.0); CL3_S7 (ÅKER_4_CT30) (1211.3); SVK_SWEPOL (SE4->PL) (1078.6); FI_PTC_FI_EL_EXPORT (462.6) |
| 2026-12-04 14:15 | 400.05/677.54 | 402.50/678.81 | [400.00, 405.00] | [677.54, 680.08] | 0.0/0.0 | published | SVK_SNITT_3 (ÖST>VÄST) (602.2); CL7 S1-2 (CT172_Tovåsen) (529.5); FI_PTC_FI_EL_EXPORT (182.0); 15326_11  65% 420 Namsos-Ogndal + 300 Tunnsjødal-Verdal (131.8) |
| 2026-12-04 18:00 | 400.06/666.34 | 402.50/667.86 | [400.00, 405.00] | [665.72, 670.00] | -0.0/0.0 | published | CL7 S1-2 (CT172_Tovåsen) (607.8); SVK_SNITT_3 (ÖST>VÄST) (590.1); FI_PTC_FI_EL_EXPORT (232.6); 15326_11  65% 420 Namsos-Ogndal + 300 Tunnsjødal-Verdal (196.5) |
| 2026-12-04 07:00 | 473.10/669.85 | 474.05/672.27 | [473.10, 475.00] | [669.85, 674.70] | -0.0/0.0 | published | CL7 S3-4 (CT72_Gustafs) - CL22_S5-6 (1484.6); SVK_SNITT_3 (ÖST>VÄST) (360.0); FI_PTC_RAC_SE1-FI (195.1); DK2_SV_IMP (45.6) |
| 2026-11-10 17:30 | 430.08/489.18 | 432.50/489.59 | [430.00, 435.00] | [489.18, 490.00] | -0.0/0.0 | published | CL7_S3-4 (GUSTAFS_4_CT72) - CL22_S5-6 (1501.7); SVK_SWEPOL (SE4->PL) (1200.2); PowerTransformer ENDK DK1 ASR KT51  1 Terminal : P (411.0); FI_PTC_RAC_SE1-FI (234.2) |
| 2026-12-04 12:00 | 348.77/600.11 | 348.69/602.50 | [348.38, 349.00] | [600.00, 605.00] | 0.0/0.0 | published | SVK_SNITT_3 (ÖST>VÄST) (558.4); CL7 S3-4 (CT72_Gustafs) - CL22_S5-6 (283.4); FI_PTC_FI_EL_EXPORT (191.7); 15326_11  65% 420 Namsos-Ogndal + 300 Tunnsjødal-Verdal (123.0) |
| 2026-12-04 13:30 | 382.35/649.76 | 382.54/652.14 | [382.08, 383.00] | [649.76, 654.52] | -0.0/0.0 | published | SVK_SNITT_3 (ÖST>VÄST) (591.4); CL7 S3-4 (CT72_Gustafs) - CL22_S5-6 (363.3); FI_PTC_FI_EL_EXPORT (216.3); 15326_11  65% 420 Namsos-Ogndal + 300 Tunnsjødal-Verdal (134.7) |
| 2026-12-04 12:45 | 376.22/585.26 | 376.52/587.63 | [376.03, 377.00] | [585.26, 590.00] | -0.0/0.0 | published | CL7 S3-4 (CT72_Gustafs) - CL22_S5-6 (785.6); SVK_SNITT_3 (ÖST>VÄST) (428.4); FI_PTC_FI_EL_EXPORT (162.1); 15326_11  65% 420 Namsos-Ogndal + 300 Tunnsjødal-Verdal (74.0) |
| 2026-12-04 15:30 | 382.75/690.16 | 382.68/692.51 | [382.36, 383.00] | [690.01, 695.00] | 0.0/0.0 | published | SVK_SNITT_3 (ÖST>VÄST) (699.7); FI_PTC_FI_EL_EXPORT (266.1); 15326_11  65% 420 Namsos-Ogndal + 300 Tunnsjødal-Verdal (259.5); CL7 S1-2 (CT172_Tovåsen) (139.2) |
| 2026-12-04 16:15 | 392.62/715.31 | 393.23/717.63 | [392.25, 394.21] | [715.26, 720.00] | 0.0/0.0 | published | SVK_SNITT_3 (ÖST>VÄST) (739.4); 15326_11  65% 420 Namsos-Ogndal + 300 Tunnsjødal-Verdal (274.9); FI_PTC_FI_EL_EXPORT (170.1); CL7 S1-2 (CT172_Tovåsen) (69.8) |
| 2026-12-04 12:15 | 334.40/594.64 | 334.55/596.96 | [334.10, 335.00] | [594.64, 599.28] | -0.0/0.0 | published | SVK_SNITT_3 (ÖST>VÄST) (589.6); FI_PTC_FI_EL_EXPORT (183.7); 15326_11  65% 420 Namsos-Ogndal + 300 Tunnsjødal-Verdal (136.4); CL7 S3-4 (CT72_Gustafs) - CL22_S5-6 (119.6) |
| 2026-12-04 07:30 | 484.81/656.53 | 487.10/657.97 | [484.81, 489.38] | [655.94, 660.00] | -0.0/0.0 | published | CL7 S3-4 (CT72_Gustafs) - CL22_S5-6 (1748.5); SVK_SNITT_3 (ÖST>VÄST) (284.1); FI_PTC_RAC_SE1-FI (128.6); FI_PTC_FI_EL_EXPORT (31.9) |
| 2026-12-04 08:15 | 443.89/635.23 | 445.14/637.51 | [443.89, 446.40] | [635.02, 640.00] | 0.0/0.0 | published | CL7 S1-2 (CT172_Tovåsen) (1608.0); SVK_SNITT_3 (ÖST>VÄST) (361.3); FI_PTC_FI_EL_EXPORT (93.7); FI_PTC_RAC_SE1-FI (65.7) |

### (ii) Step-5 facts: added SE4 MW 0..3000

**2026-12-04 15:45 UTC** — binding at 0: SVK_SNITT_3 (ÖST>VÄST) [PTC] (779.4); FI_PTC_FI_EL_EXPORT [PTC] (252.9); 15326_11  65% 420 Namsos-Ogndal + 300 Tunnsjødal-Verdal [CNE] (187.5); AC_Maximum_SE4_NB [AC] (112.3); FL6 S5-6 (FT64_Hemsjö) - FL24_S1-2 [CNE] (19.0); DK1_NL_IMP [PTC] (14.3); FI_PTC_RAC_SE1-FI [PTC] (11.5). dNP_SE4/da (0->200 MW) = 0.99

| added SE4 MW | SE3 | SE4 | spread | NP SE3 | NP SE4 | absorbed (MW) |
|---|---|---|---|---|---|---|
| 0 | 408.75 | 747.63 | 338.88 | -4321 | -1987 |  |
| 200 | 430.00 | 743.63 | 313.63 | -4307 | -1790 | SE1 6; DK2 205 |
| 500 | 442.92 | 716.05 | 273.13 | -4300 | -1500 | SE1 9; NO2 8; DK2 259; SE4_BC 232 |
| 1000 | 493.94 | 639.59 | 145.65 | -4267 | -1032 | SE1 23; NO2 32; DK2 259; SE4_BC 615; SE4_NB 81 |
| 1500 | 498.32 | 639.56 | 141.24 | -4264 | -532 | SE1 24; NO2 45; DK2 259; SE4_BC 615; SE4_NB 570 |
| 2000 | 520.00 | 627.93 | 107.93 | -4249 | -36 | SE1 29; NO2 69; DK2 259; SE4_BC 615; SE4_NB 1052 |
| 3000 | 347.04 | 413.90 | 66.86 | -4513 | 773 | SE1 38; NO2 257; DK2 259; SE4_BC 615; SE4_NB 1400 |

**2026-11-09 16:15 UTC** — binding at 0: CL7_S3-4 (GUSTAFS_4_CT72) - CL22_S5-6 [CNE] (1514.9); CL3_S7 (ÅKER_4_CT30) [CNE] (1439.9); FI_PTC_FI_EL_EXPORT [PTC] (386.3); AC_Maximum_SE4_NB [AC] (111.3); L13704_183  70% 420 Namsos-Ogndal + 300 Tunnsjødal-Verdal [CNE] (62.2); DK1_NL_IMP [PTC] (47.0); AC_Maximum_SE3_SWL [AC] (22.2). dNP_SE4/da (0->200 MW) = 0.98

| added SE4 MW | SE3 | SE4 | spread | NP SE3 | NP SE4 | absorbed (MW) |
|---|---|---|---|---|---|---|
| 0 | 435.53 | 682.53 | 247.00 | -4040 | -2026 |  |
| 200 | 456.52 | 674.11 | 217.59 | -4027 | -1830 | DK2 86; SE4_BC 123 |
| 500 | 485.00 | 670.12 | 185.12 | -4009 | -1530 | NO4 1; DK2 185; SE4_BC 341 |
| 1000 | 556.06 | 639.36 | 83.30 | -3962 | -1044 | DK2 695; SE4_BC 365 |
| 1500 | 571.86 | 639.06 | 67.19 | -3952 | -544 | DK2 695; SE4_BC 875 |
| 2000 | 460.00 | 605.17 | 145.17 | -4025 | -56 | DK2 695; SE4_BC 956; SE4_NB 334 |
| 3000 | 372.00 | 585.07 | 213.07 | -4135 | 936 | NO2 104; DK2 695; SE4_BC 956; SE4_NB 1112 |

**2026-11-10 07:30 UTC** — binding at 0: 16146_11  65% 420 Klæbu-Surna + 300 Klæbu-Orkdal [CNE] (838.3); SVK_SWEPOL (PL->SE4) [PTC] (603.2); CL3_S7 (ÅKER_4_CT30) [CNE] (565.3); PowerTransformer ENDK DK1 ASR KT51  1 Terminal : P [CNE] (532.4); CL7_S3-4 (GUSTAFS_4_CT72) - CL22_S5-6 [CNE] (467.5); FI_PTC_FI_EL_EXPORT [PTC] (276.6); AC_Maximum_SE4_NB [AC] (125.0); SVK_SNITT_4 (SE3->SE4) [PTC] (103.7); DK2_VE_IMP [PTC] (89.6); DK1_NL_IMP [PTC] (21.5). dNP_SE4/da (0->200 MW) = 0.93

| added SE4 MW | SE3 | SE4 | spread | NP SE3 | NP SE4 | absorbed (MW) |
|---|---|---|---|---|---|---|
| 0 | 384.50 | 597.39 | 212.89 | -4008 | -2051 |  |
| 200 | 384.50 | 568.58 | 184.08 | -4008 | -1865 | DK2 187 |
| 500 | 384.50 | 568.58 | 184.08 | -4008 | -1565 | DK2 487 |
| 1000 | 384.50 | 568.58 | 184.08 | -4008 | -1065 | DK2 987 |
| 1500 | 384.50 | 488.22 | 103.72 | -4008 | -650 | DK2 998; SE4_BC 340; SE4_NB 64 |
| 2000 | 384.50 | 485.41 | 100.91 | -4008 | -152 | DK2 998; SE4_BC 410; SE4_NB 492 |
| 3000 | 371.37 | 463.76 | 92.40 | -4069 | 823 | NO2 13; DK2 998; SE4_BC 955; SE4_NB 848 |

## `15b-dr-x2`: 15B slope x2, with DR

### (i) Baseline, added = 0

QHs: 6116; status: ok 6116; dual source: published 6116

| quantity | error distribution (model − observed) |
|---|---|
| SE3 price (EUR/MWh) | n=6116, mean(signed) 0.235, mean|.| 0.237, p50 0.23, p90 0.445, p99 0.549, max 2.45  |
| SE4 price (EUR/MWh) | n=6116, mean(signed) 0.316, mean|.| 0.317, p50 0.3, p90 0.524, p99 0.721, max 2.47  |
| NP SE3 (MW) | n=6116, mean(signed) 0.000545, mean|.| 0.000764, p50 2.27e-12, p90 1.19e-10, p99 1.59e-10, max 4.01  |
| NP SE4 (MW) | n=6116, mean(signed) -0.000545, mean|.| 0.000764, p50 8.19e-12, p90 5.07e-11, p99 3.8e-10, max 4.01  |
| hub NP SE4_BC (MW) | n=6116, mean(signed) -3.53e-13, mean|.| 1.07e-12, p50 0, p90 0, p99 1.83e-11, max 1.61e-09  |
| hub NP SE4_NB (MW) | n=6116, mean(signed) -4.15e-12, mean|.| 5.47e-12, p50 0, p90 2.09e-12, p99 8.22e-11, max 9.86e-09  |
| hub NP SE4_SP (MW) | n=6116, mean(signed) 0, mean|.| 0, p50 0, p90 0, p99 0, max 0  |
| hub NP SE3_SWL (MW) | n=6116, mean(signed) 9.85e-14, mean|.| 3.88e-12, p50 0, p90 0, p99 1.02e-10, max 1.44e-09  |
| hub NP SE3_KS (MW) | n=6116, mean(signed) 0, mean|.| 0, p50 0, p90 0, p99 0, max 0  |
| hub NP SE3_FS (MW) | n=6116, mean(signed) -3.82e-12, mean|.| 8.44e-12, p50 0, p90 2.23e-11, p99 1.67e-10, max 9.58e-10  |
| hub NP DK2_KO (MW) | n=6116, mean(signed) -3.01e-13, mean|.| 5.33e-13, p50 0, p90 0, p99 1.57e-11, max 3.81e-10  |
| sum abs(absorbed), all absorbers + external hubs (MW) | n=6116, mean(signed) 9.56e-11, mean|.| 9.56e-11, p50 1.01e-11, p90 2.09e-10, p99 1.34e-09, max 5.45e-08  |

- QHs with abs price error > 0.01 / 1 / 5 EUR/MWh: 6059 / 56 / 0; with any absorber/external moved > 1 MW: 0
- dual fit stage 1 (SE3+SE4 residual) > 1e-3: 0; max abs(mu - mu_published): n=6116, mean(signed) 0.0354, mean|.| 0.0354, p50 0.0102, p90 0.0544, p99 0.467, max 15.9 EUR/MWh
- dual: max other-Nordic price residual n=6116, mean(signed) 0.462, mean|.| 0.462, p50 0.00901, p90 0.738, p99 10.1, max 26.2 EUR/MWh
- dual: max internal-HVDC KKT violation (ATC-line rent / ramping; closes that direction) n=6116, mean(signed) 631, mean|.| 631, p50 65, p90 1.56e+03, p99 1.7e+03, max 1.7e+03 EUR/MWh
- runtime per QH (prepare + solve + 4 price solves): mean 0.102 s, p90 0.121 s

Worst 15 QHs by max abs price error:

| ts_utc | p_obs SE3/SE4 | model SE3/SE4 | range SE3 | range SE4 | NP err SE3/SE4 | dual | binding at NP0 (mu) |
|---|---|---|---|---|---|---|---|
| 2026-12-04 16:45 | 443.53/700.03 | 444.27/702.50 | [443.53, 445.00] | [700.00, 705.00] | 0.0/-0.0 | published | CL7 S1-2 (CT172_Tovåsen) (1051.2); SVK_SNITT_3 (ÖST>VÄST) (542.7); 15326_11  65% 420 Namsos-Ogndal + 300 Tunnsjødal-Verdal (187.8); FI_PTC_FI_EL_EXPORT (170.6) |
| 2026-12-04 17:15 | 393.10/650.03 | 393.55/652.50 | [393.10, 394.00] | [650.00, 655.00] | 0.0/0.0 | published | CL7 S1-2 (CT172_Tovåsen) (664.7); SVK_SNITT_3 (ÖST>VÄST) (562.0); FI_PTC_FI_EL_EXPORT (203.0); 15326_11  65% 420 Namsos-Ogndal + 300 Tunnsjødal-Verdal (188.7) |
| 2026-12-04 14:15 | 400.05/677.54 | 402.50/678.77 | [400.01, 405.00] | [677.54, 680.00] | 0.0/0.0 | published | SVK_SNITT_3 (ÖST>VÄST) (602.2); CL7 S1-2 (CT172_Tovåsen) (529.5); FI_PTC_FI_EL_EXPORT (182.0); 15326_11  65% 420 Namsos-Ogndal + 300 Tunnsjødal-Verdal (131.8) |
| 2026-12-04 18:00 | 400.06/666.34 | 402.50/668.17 | [400.01, 405.00] | [666.34, 670.00] | -0.0/0.0 | published | CL7 S1-2 (CT172_Tovåsen) (607.8); SVK_SNITT_3 (ÖST>VÄST) (590.1); FI_PTC_FI_EL_EXPORT (232.6); 15326_11  65% 420 Namsos-Ogndal + 300 Tunnsjødal-Verdal (196.5) |
| 2026-11-10 17:30 | 430.08/489.18 | 432.51/489.59 | [430.02, 435.00] | [489.18, 490.00] | 0.0/0.0 | published | CL7_S3-4 (GUSTAFS_4_CT72) - CL22_S5-6 (1501.7); SVK_SWEPOL (SE4->PL) (1200.2); PowerTransformer ENDK DK1 ASR KT51  1 Terminal : P (411.0); FI_PTC_RAC_SE1-FI (234.2) |
| 2026-12-04 12:00 | 348.77/600.11 | 348.89/602.51 | [348.77, 349.00] | [600.02, 605.00] | 0.0/0.0 | published | SVK_SNITT_3 (ÖST>VÄST) (558.4); CL7 S3-4 (CT72_Gustafs) - CL22_S5-6 (283.4); FI_PTC_FI_EL_EXPORT (191.7); 15326_11  65% 420 Namsos-Ogndal + 300 Tunnsjødal-Verdal (123.0) |
| 2026-12-04 12:45 | 376.22/585.26 | 376.56/587.63 | [376.13, 377.00] | [585.26, 590.00] | -0.0/-0.0 | published | CL7 S3-4 (CT72_Gustafs) - CL22_S5-6 (785.6); SVK_SNITT_3 (ÖST>VÄST) (428.4); FI_PTC_FI_EL_EXPORT (162.1); 15326_11  65% 420 Namsos-Ogndal + 300 Tunnsjødal-Verdal (74.0) |
| 2026-12-04 15:30 | 382.75/690.16 | 382.88/692.52 | [382.75, 383.00] | [690.04, 695.00] | 0.0/0.0 | published | SVK_SNITT_3 (ÖST>VÄST) (699.7); FI_PTC_FI_EL_EXPORT (266.1); 15326_11  65% 420 Namsos-Ogndal + 300 Tunnsjødal-Verdal (259.5); CL7 S1-2 (CT172_Tovåsen) (139.2) |
| 2026-12-04 16:15 | 392.62/715.31 | 393.31/717.64 | [392.62, 394.00] | [715.28, 720.00] | 0.0/-0.0 | published | SVK_SNITT_3 (ÖST>VÄST) (739.4); 15326_11  65% 420 Namsos-Ogndal + 300 Tunnsjødal-Verdal (274.9); FI_PTC_FI_EL_EXPORT (170.1); CL7 S1-2 (CT172_Tovåsen) (69.8) |
| 2026-12-04 08:15 | 443.89/635.23 | 444.44/637.54 | [443.89, 445.00] | [635.08, 640.00] | -0.0/0.0 | published | CL7 S1-2 (CT172_Tovåsen) (1608.0); SVK_SNITT_3 (ÖST>VÄST) (361.3); FI_PTC_FI_EL_EXPORT (93.7); FI_PTC_RAC_SE1-FI (65.7) |
| 2026-12-04 06:30 | 481.28/650.43 | 483.14/652.70 | [481.28, 485.00] | [650.40, 655.00] | 0.0/-0.0 | published | CL7 S1-2 (CT172_Tovåsen) (2007.8); SVK_SNITT_3 (ÖST>VÄST) (304.1); FI_PTC_RAC_SE1-FI (92.5); FI_PTC_FI_EL_EXPORT (62.2) |
| 2026-11-10 16:00 | 445.46/533.42 | 447.73/533.88 | [445.46, 450.00] | [533.42, 534.33] | 0.0/0.0 | published | CL7_S1-2 (TOVÅSEN_4_CT172) (1789.5); SVK_SWEPOL (SE4->PL) (1150.7); PowerTransformer ENDK DK1 ASR KT51  1 Terminal : P (408.2); CL3_S7 (ÅKER_4_CT30) (305.2) |
| 2026-12-04 15:00 | 450.49/715.51 | 452.74/717.71 | [450.49, 455.00] | [715.42, 720.00] | -0.0/0.0 | published | CL7 S1-2 (CT172_Tovåsen) (1076.4); SVK_SNITT_3 (ÖST>VÄST) (548.9); FI_PTC_FI_EL_EXPORT (225.1); 15326_11  65% 420 Namsos-Ogndal + 300 Tunnsjødal-Verdal (193.5) |
| 2026-12-04 13:15 | 357.50/595.49 | 357.75/597.74 | [357.50, 358.00] | [595.49, 600.00] | 0.0/-0.0 | published | SVK_SNITT_3 (ÖST>VÄST) (519.2); CL7 S3-4 (CT72_Gustafs) - CL22_S5-6 (432.2); FI_PTC_FI_EL_EXPORT (216.5); 15326_11  65% 420 Namsos-Ogndal + 300 Tunnsjødal-Verdal (109.3) |
| 2026-11-10 07:30 | 384.03/594.93 | 384.50/597.18 | [384.00, 385.00] | [594.93, 599.44] | -0.0/0.0 | published | CL7_S3-4 (GUSTAFS_4_CT72) - CL22_S5-6 (1295.0); CL3_S7 (ÅKER_4_CT30) (1211.3); SVK_SWEPOL (SE4->PL) (1078.6); FI_PTC_FI_EL_EXPORT (462.6) |

### (ii) Step-5 facts: added SE4 MW 0..3000

**2026-12-04 15:45 UTC** — binding at 0: SVK_SNITT_3 (ÖST>VÄST) [PTC] (771.1); 15326_11  65% 420 Namsos-Ogndal + 300 Tunnsjødal-Verdal [CNE] (295.6); FI_PTC_FI_EL_EXPORT [PTC] (252.8); AC_Maximum_SE4_NB [AC] (108.1); CL7 S1-2 (CT172_Tovåsen) [CNE] (56.8); FI_PTC_RAC_SE1-FI [PTC] (24.1); FL6 S5-6 (FT64_Hemsjö) - FL24_S1-2 [CNE] (20.3); DK1_NL_IMP [PTC] (14.3). dNP_SE4/da (0->200 MW) = 0.95

| added SE4 MW | SE3 | SE4 | spread | NP SE3 | NP SE4 | absorbed (MW) |
|---|---|---|---|---|---|---|
| 0 | 408.75 | 747.90 | 339.15 | -4321 | -1987 |  |
| 200 | 415.00 | 744.66 | 329.66 | -4308 | -1797 | SE1 6; DK2 198 |
| 500 | 415.00 | 718.57 | 303.57 | -4303 | -1537 | SE1 8; NO2 6; DK2 259; SE4_BC 195 |
| 1000 | 430.00 | 670.00 | 240.00 | -4267 | -1114 | SE1 23; NO2 29; DK2 259; SE4_BC 615 |
| 1500 | 430.00 | 639.98 | 209.98 | -4265 | -665 | SE1 23; NO2 42; DK2 259; SE4_BC 615; SE4_NB 440 |
| 2000 | 435.00 | 634.67 | 199.67 | -4260 | -173 | SE1 25; NO2 57; DK2 259; SE4_BC 615; SE4_NB 921 |
| 3000 | 402.84 | 477.64 | 74.80 | -4340 | 517 | SE1 41; NO2 170; DK2 259; SE4_BC 615; SE4_NB 1400 |

**2026-11-09 16:15 UTC** — binding at 0: CL7_S3-4 (GUSTAFS_4_CT72) - CL22_S5-6 [CNE] (1514.9); CL3_S7 (ÅKER_4_CT30) [CNE] (1439.9); FI_PTC_FI_EL_EXPORT [PTC] (386.3); AC_Maximum_SE4_NB [AC] (111.3); L13704_183  70% 420 Namsos-Ogndal + 300 Tunnsjødal-Verdal [CNE] (62.2); DK1_NL_IMP [PTC] (47.0); AC_Maximum_SE3_SWL [AC] (22.2). dNP_SE4/da (0->200 MW) = 0.96

| added SE4 MW | SE3 | SE4 | spread | NP SE3 | NP SE4 | absorbed (MW) |
|---|---|---|---|---|---|---|
| 0 | 434.54 | 682.62 | 248.09 | -4040 | -2026 |  |
| 200 | 445.00 | 675.72 | 230.72 | -4013 | -1834 | DK2 217 |
| 500 | 456.52 | 674.11 | 217.59 | -3986 | -1542 | NO4 2; DK2 417; SE4_BC 119 |
| 1000 | 474.06 | 650.00 | 175.94 | -3946 | -1081 | NO4 3; DK2 695; SE4_BC 341 |
| 1500 | 476.51 | 641.16 | 164.65 | -3934 | -590 | NO4 4; DK2 695; SE4_BC 843 |
| 2000 | 450.00 | 602.98 | 152.98 | -4003 | -154 | NO4 1; DK2 695; SE4_BC 956; SE4_NB 257 |
| 3000 | 382.77 | 585.35 | 202.58 | -4187 | 822 | NO2 23; DK2 695; SE4_BC 956; SE4_NB 1027 |

**2026-11-10 07:30 UTC** — binding at 0: CL7_S3-4 (GUSTAFS_4_CT72) - CL22_S5-6 [CNE] (1294.6); CL3_S7 (ÅKER_4_CT30) [CNE] (1211.1); SVK_SWEPOL (PL->SE4) [PTC] (621.5); FI_PTC_FI_EL_EXPORT [PTC] (462.4); PowerTransformer ENDK DK1 ASR KT51  1 Terminal : P [CNE] (411.3); AC_Maximum_SE4_NB [AC] (162.1); L13704_183  70% 420 Namsos-Ogndal + 300 Tunnsjødal-Verdal [CNE] (85.9); DK2_VE_IMP [PTC] (71.3); 16146_11  65% 420 Klæbu-Surna + 300 Klæbu-Orkdal [CNE] (24.0); DK1_NL_IMP [PTC] (21.6); AC_Maximum_SE3_SWL [AC] (19.0). dNP_SE4/da (0->200 MW) = 0.75

| added SE4 MW | SE3 | SE4 | spread | NP SE3 | NP SE4 | absorbed (MW) |
|---|---|---|---|---|---|---|
| 0 | 384.50 | 597.18 | 212.68 | -4008 | -2051 |  |
| 200 | 384.50 | 568.58 | 184.08 | -4008 | -1901 | DK2 151 |
| 500 | 384.50 | 568.58 | 184.08 | -4008 | -1601 | DK2 451 |
| 1000 | 384.50 | 568.58 | 184.08 | -4008 | -1101 | DK2 951 |
| 1500 | 384.50 | 509.30 | 124.80 | -4008 | -736 | DK2 998; SE4_BC 318 |
| 2000 | 384.50 | 488.22 | 103.72 | -4008 | -282 | DK2 998; SE4_BC 340; SE4_NB 432 |
| 3000 | 378.00 | 465.10 | 87.10 | -4051 | 670 | DK2 998; SE4_BC 955; SE4_NB 726 |

## `15b-supply-x0.5`: 15B slope x0.5, supply only

### (i) Baseline, added = 0

QHs: 6116; status: ok 6116; dual source: published 6116

| quantity | error distribution (model − observed) |
|---|---|
| SE3 price (EUR/MWh) | n=6116, mean(signed) 0.638, mean|.| 0.638, p50 0.645, p90 0.964, p99 1.09, max 2.45  |
| SE4 price (EUR/MWh) | n=6116, mean(signed) 0.833, mean|.| 0.84, p50 0.817, p90 1.07, p99 2.02, max 9.63  |
| NP SE3 (MW) | n=6116, mean(signed) 1.58e-12, mean|.| 7.72e-12, p50 9.09e-13, p90 2.91e-11, p99 4.73e-11, max 7.71e-11  |
| NP SE4 (MW) | n=6116, mean(signed) -4.31e-12, mean|.| 8.51e-12, p50 1.82e-12, p90 1.42e-11, p99 1.61e-10, max 8.8e-10  |
| hub NP SE4_BC (MW) | n=6116, mean(signed) -1.33e-13, mean|.| 2.75e-13, p50 0, p90 0, p99 5.75e-12, max 4.33e-10  |
| hub NP SE4_NB (MW) | n=6116, mean(signed) -1.36e-13, mean|.| 1.19e-12, p50 0, p90 1.99e-12, p99 2.23e-11, max 2.05e-10  |
| hub NP SE4_SP (MW) | n=6116, mean(signed) 0, mean|.| 0, p50 0, p90 0, p99 0, max 0  |
| hub NP SE3_SWL (MW) | n=6116, mean(signed) -1.61e-13, mean|.| 1.33e-12, p50 0, p90 0, p99 3.41e-11, max 5.85e-10  |
| hub NP SE3_KS (MW) | n=6116, mean(signed) 0, mean|.| 0, p50 0, p90 0, p99 0, max 0  |
| hub NP SE3_FS (MW) | n=6116, mean(signed) 9.95e-14, mean|.| 1.41e-12, p50 0, p90 4.17e-12, p99 2.07e-11, max 1.39e-10  |
| hub NP DK2_KO (MW) | n=6116, mean(signed) 7.2e-14, mean|.| 3.41e-13, p50 0, p90 0, p99 7.62e-12, max 1.22e-10  |
| sum abs(absorbed), all absorbers + external hubs (MW) | n=6116, mean(signed) 3.42e-11, mean|.| 3.42e-11, p50 2.21e-12, p90 5.64e-11, p99 6e-10, max 1.99e-09  |

- QHs with abs price error > 0.01 / 1 / 5 EUR/MWh: 6116 / 826 / 2; with any absorber/external moved > 1 MW: 0
- dual fit stage 1 (SE3+SE4 residual) > 1e-3: 0; max abs(mu - mu_published): n=6116, mean(signed) 0.0354, mean|.| 0.0354, p50 0.0102, p90 0.0544, p99 0.467, max 15.9 EUR/MWh
- dual: max other-Nordic price residual n=6116, mean(signed) 0.462, mean|.| 0.462, p50 0.00901, p90 0.738, p99 10.1, max 26.2 EUR/MWh
- dual: max internal-HVDC KKT violation (ATC-line rent / ramping; closes that direction) n=6116, mean(signed) 631, mean|.| 631, p50 65, p90 1.56e+03, p99 1.7e+03, max 1.7e+03 EUR/MWh
- runtime per QH (prepare + solve + 4 price solves): mean 0.083 s, p90 0.090 s

Worst 15 QHs by max abs price error:

| ts_utc | p_obs SE3/SE4 | model SE3/SE4 | range SE3 | range SE4 | NP err SE3/SE4 | dual | binding at NP0 (mu) |
|---|---|---|---|---|---|---|---|
| 2026-12-08 00:00 | 28.65/47.83 | 29.32/38.20 | [28.65, 30.00] | [25.91, 50.49] | 0.0/-0.0 | published | SVK_HASLE (SE3>NO1) (176.3); ACLineSegment ENDK DK2 E_MSOS-SOS 1  F Terminal : F (119.1); PowerTransformer ENDK DK1 TJE KT51  2 Terminal : S (105.4); 16146_11  45% 420 Nea-Klæbu + 420 Namsos-Ogndal + 300 Tunnsjødal-Verdal (66.5) |
| 2026-11-15 08:30 | 41.72/65.35 | 41.87/56.55 | [41.72, 42.02] | [45.23, 67.87] | 0.0/-0.0 | published | 13427_11  40% 420 Hasle-Langerud + Hasle    T6 Transformator P (81.5); 15351_11  55% S Ertsmyra 420 Pol1 X (Side 2) + 55% S Ertsmyra 420 Pol2 X (Side 2) + 420 Loviseholm-Halden + 420 Borgvik-Hasle (79.7); L13461_11  55% 420 Nea-Klæbu + 420 Namsos-Ogndal + 300 Tunnsjødal-Verdal (60.0); SVK_SNITT_3 (ÖST>VÄST) (59.1) |
| 2026-10-19 07:15 | 160.08/256.59 | 161.01/259.44 | [160.02, 162.00] | [256.34, 262.55] | -0.0/0.0 | published | RL6_S2 (HALLSBERG_2_OT12) - FL5_S1-2 (2790.5); AC_Minimum_SE3_SWL (1494.0); FL8_S2-4 (HALL_4_FT81) (247.5); CL7_S3-4 (GUSTAFS_4_CT72) - CL26_S4-6 (152.2) |
| 2026-10-30 23:00 | 182.03/246.71 | 183.00/249.51 | [182.00, 184.00] | [246.43, 252.59] | -0.0/0.0 | published | AC_Minimum_SE3_SWL (1462.7); L12697_103.270.443  80% 420 Klæbu-Surna + 420 Nea-Högåsen (142.3); 15326_103  70% 420 Namsos-Ogndal + 300 Tunnsjødal-Verdal (123.4); SVK_SNITT_3 (SE3) (90.7) |
| 2026-11-10 17:15 | 459.84/525.00 | 462.16/527.50 | [459.84, 464.48] | [525.00, 530.00] | -0.0/0.0 | published | CL7_S3-4 (GUSTAFS_4_CT72) - CL22_S5-6 (1661.1); SVK_SWEPOL (SE4->PL) (1163.3); PowerTransformer ENDK DK1 ASR KT51  1 Terminal : P (720.2); FI_PTC_RAC_SE1-FI (257.0) |
| 2026-11-11 13:45 | 366.57/405.01 | 367.18/407.50 | [366.21, 368.14] | [405.01, 410.00] | -0.0/0.0 | published | CL7_S1-2 (TOVÅSEN_4_CT172) (903.5); L13704_183  70% 420 Namsos-Ogndal + 300 Tunnsjødal-Verdal (465.9); FI_PTC_RAC_SE1-FI (120.7); CL3_S7 (ÅKER_4_CT30) (95.9) |
| 2026-11-09 06:45 | 286.75/444.97 | 287.30/447.45 | [286.59, 288.00] | [444.97, 449.94] | -0.0/0.0 | published | CL7_S1-2 (TOVÅSEN_4_CT172) (956.0); CL3_S7 (ÅKER_4_CT30) (930.4); CL7_S3-4 (GUSTAFS_4_CT72) - CL22_S5-6 (209.4); FI_PTC_FI_EL_EXPORT (187.8) |
| 2026-12-04 16:45 | 443.53/700.03 | 444.38/702.50 | [443.53, 445.23] | [700.00, 705.00] | -0.0/0.0 | published | CL7 S1-2 (CT172_Tovåsen) (1051.2); SVK_SNITT_3 (ÖST>VÄST) (542.7); 15326_11  65% 420 Namsos-Ogndal + 300 Tunnsjødal-Verdal (187.8); FI_PTC_FI_EL_EXPORT (170.6) |
| 2026-12-04 17:15 | 393.10/650.03 | 393.81/652.50 | [392.78, 394.83] | [650.00, 655.00] | 0.0/0.0 | published | CL7 S1-2 (CT172_Tovåsen) (664.7); SVK_SNITT_3 (ÖST>VÄST) (562.0); FI_PTC_FI_EL_EXPORT (203.0); 15326_11  65% 420 Namsos-Ogndal + 300 Tunnsjødal-Verdal (188.7) |
| 2026-11-10 07:30 | 384.03/594.93 | 385.00/597.39 | [384.00, 386.00] | [594.93, 599.86] | -0.0/0.0 | published | CL7_S3-4 (GUSTAFS_4_CT72) - CL22_S5-6 (1295.0); CL3_S7 (ÅKER_4_CT30) (1211.3); SVK_SWEPOL (SE4->PL) (1078.6); FI_PTC_FI_EL_EXPORT (462.6) |
| 2026-12-04 11:15 | 298.14/534.93 | 299.01/537.39 | [298.01, 300.00] | [534.93, 539.86] | 0.0/0.0 | published | SVK_SNITT_3 (ÖST>VÄST) (538.2); FI_PTC_FI_EL_EXPORT (183.7); 15326_11  65% 420 Namsos-Ogndal + 300 Tunnsjødal-Verdal (118.4); CL7 S3-4 (CT72_Gustafs) - CL22_S5-6 (69.0) |
| 2026-12-04 06:15 | 389.07/544.92 | 389.77/547.38 | [388.75, 390.79] | [544.92, 549.84] | -0.0/0.0 | published | CL7 S1-2 (CT172_Tovåsen) (1452.2); SVK_SNITT_3 (ÖST>VÄST) (298.2); FI_PTC_RAC_SE1-FI (150.2); DK2_SV_IMP (28.8) |
| 2026-11-10 14:45 | 488.30/569.91 | 489.15/572.36 | [488.30, 490.00] | [569.91, 574.82] | -0.0/0.0 | published | CL7_S3-4 (GUSTAFS_4_CT72) - CL22_S5-6 (1593.1); SVK_SWEPOL (SE4->PL) (1116.9); L13704_183  70% 420 Namsos-Ogndal + 300 Tunnsjødal-Verdal (282.6); FI_PTC_RAC_SE1-FI (234.4) |
| 2026-12-04 14:15 | 400.05/677.54 | 402.50/678.81 | [400.00, 405.00] | [677.54, 680.08] | 0.0/0.0 | published | SVK_SNITT_3 (ÖST>VÄST) (602.2); CL7 S1-2 (CT172_Tovåsen) (529.5); FI_PTC_FI_EL_EXPORT (182.0); 15326_11  65% 420 Namsos-Ogndal + 300 Tunnsjødal-Verdal (131.8) |
| 2026-11-09 19:15 | 286.38/449.90 | 287.07/452.35 | [286.15, 288.00] | [449.90, 454.80] | -0.0/0.0 | published | CL7_S3-4 (GUSTAFS_4_CT72) - CL22_S5-6 (999.0); CL3_S7 (ÅKER_4_CT30) (923.9); N-0 ACLineSegment (ZBR) ENDK DK1 C_KIN-LAG ZX  N Terminal : N (55.5); FI_PTC_FI_EL_EXPORT (53.4) |

### (ii) Step-5 facts: added SE4 MW 0..3000

**2026-12-04 15:45 UTC** — binding at 0: SVK_SNITT_3 (ÖST>VÄST) [PTC] (779.4); FI_PTC_FI_EL_EXPORT [PTC] (252.9); 15326_11  65% 420 Namsos-Ogndal + 300 Tunnsjødal-Verdal [CNE] (187.5); AC_Maximum_SE4_NB [AC] (112.3); FL6 S5-6 (FT64_Hemsjö) - FL24_S1-2 [CNE] (19.0); DK1_NL_IMP [PTC] (14.3); FI_PTC_RAC_SE1-FI [PTC] (11.5). dNP_SE4/da (0->200 MW) = 0.99

| added SE4 MW | SE3 | SE4 | spread | NP SE3 | NP SE4 | absorbed (MW) |
|---|---|---|---|---|---|---|
| 0 | 408.75 | 747.63 | 338.88 | -4321 | -1987 |  |
| 200 | 430.00 | 743.63 | 313.63 | -4307 | -1790 | SE1 6; DK2 205 |
| 500 | 442.92 | 716.05 | 273.13 | -4300 | -1500 | SE1 9; NO2 8; DK2 259; SE4_BC 232 |
| 1000 | 493.94 | 639.59 | 145.65 | -4267 | -1032 | SE1 23; NO2 32; DK2 259; SE4_BC 615; SE4_NB 81 |
| 1500 | 498.32 | 639.56 | 141.24 | -4264 | -532 | SE1 24; NO2 45; DK2 259; SE4_BC 615; SE4_NB 570 |
| 2000 | 520.00 | 627.93 | 107.93 | -4249 | -36 | SE1 29; NO2 69; DK2 259; SE4_BC 615; SE4_NB 1052 |
| 3000 | 272.26 | 328.46 | 56.20 | -4417 | 840 | SE1 123; NO2 334; DK2 259; SE4_BC 615; SE4_NB 1400 |

**2026-11-09 16:15 UTC** — binding at 0: CL7_S3-4 (GUSTAFS_4_CT72) - CL22_S5-6 [CNE] (1514.9); CL3_S7 (ÅKER_4_CT30) [CNE] (1439.9); FI_PTC_FI_EL_EXPORT [PTC] (386.3); AC_Maximum_SE4_NB [AC] (111.3); L13704_183  70% 420 Namsos-Ogndal + 300 Tunnsjødal-Verdal [CNE] (62.2); DK1_NL_IMP [PTC] (47.0); AC_Maximum_SE3_SWL [AC] (22.2). dNP_SE4/da (0->200 MW) = 0.98

| added SE4 MW | SE3 | SE4 | spread | NP SE3 | NP SE4 | absorbed (MW) |
|---|---|---|---|---|---|---|
| 0 | 435.53 | 682.53 | 247.00 | -4040 | -2026 |  |
| 200 | 456.52 | 674.11 | 217.59 | -4027 | -1830 | DK2 86; SE4_BC 123 |
| 500 | 485.00 | 670.12 | 185.12 | -4009 | -1530 | NO4 1; DK2 185; SE4_BC 341 |
| 1000 | 556.06 | 639.36 | 83.30 | -3962 | -1044 | DK2 695; SE4_BC 365 |
| 1500 | 571.86 | 639.06 | 67.19 | -3952 | -544 | DK2 695; SE4_BC 875 |
| 2000 | 460.00 | 605.17 | 145.17 | -4025 | -56 | DK2 695; SE4_BC 956; SE4_NB 334 |
| 3000 | 364.81 | 584.32 | 219.51 | -4086 | 934 | NO2 152; NO4 3; DK2 695; SE4_BC 956; SE4_NB 1109 |

**2026-11-10 07:30 UTC** — binding at 0: CL7_S3-4 (GUSTAFS_4_CT72) - CL22_S5-6 [CNE] (1294.6); CL3_S7 (ÅKER_4_CT30) [CNE] (1211.1); SVK_SWEPOL (PL->SE4) [PTC] (621.5); FI_PTC_FI_EL_EXPORT [PTC] (462.4); PowerTransformer ENDK DK1 ASR KT51  1 Terminal : P [CNE] (411.3); AC_Maximum_SE4_NB [AC] (162.1); L13704_183  70% 420 Namsos-Ogndal + 300 Tunnsjødal-Verdal [CNE] (85.9); DK2_VE_IMP [PTC] (71.3); 16146_11  65% 420 Klæbu-Surna + 300 Klæbu-Orkdal [CNE] (24.0); DK1_NL_IMP [PTC] (21.6); AC_Maximum_SE3_SWL [AC] (19.0). dNP_SE4/da (0->200 MW) = 0.94

| added SE4 MW | SE3 | SE4 | spread | NP SE3 | NP SE4 | absorbed (MW) |
|---|---|---|---|---|---|---|
| 0 | 385.00 | 597.39 | 212.39 | -4008 | -2051 |  |
| 200 | 385.00 | 568.58 | 183.58 | -4008 | -1863 | DK2 188 |
| 500 | 385.00 | 568.58 | 183.58 | -4008 | -1563 | DK2 488 |
| 1000 | 385.00 | 568.58 | 183.58 | -4008 | -1063 | DK2 988 |
| 1500 | 385.00 | 488.22 | 103.22 | -4008 | -595 | DK2 998; SE4_BC 340; SE4_NB 119 |
| 2000 | 385.00 | 485.41 | 100.41 | -4008 | -95 | DK2 998; SE4_BC 462; SE4_NB 497 |
| 3000 | 304.54 | 455.00 | 150.46 | -4060 | 893 | NO2 29; NO4 3; DK2 998; SE4_BC 955; SE4_NB 909 |

## `15b-supply-x2`: 15B slope x2, supply only

### (i) Baseline, added = 0

QHs: 6116; status: ok 6116; dual source: published 6116

| quantity | error distribution (model − observed) |
|---|---|
| SE3 price (EUR/MWh) | n=6116, mean(signed) 0.558, mean|.| 0.558, p50 0.553, p90 0.935, p99 1, max 2.45  |
| SE4 price (EUR/MWh) | n=6116, mean(signed) 0.603, mean|.| 0.605, p50 0.584, p90 0.929, p99 1.85, max 2.5  |
| NP SE3 (MW) | n=6116, mean(signed) 1.31e-12, mean|.| 2.91e-12, p50 1.71e-13, p90 1e-11, p99 1.96e-11, max 3.66e-11  |
| NP SE4 (MW) | n=6116, mean(signed) -1.54e-12, mean|.| 3.71e-12, p50 6.82e-13, p90 5.91e-12, p99 5e-11, max 9.8e-10  |
| hub NP SE4_BC (MW) | n=6116, mean(signed) -5.25e-14, mean|.| 2.03e-13, p50 0, p90 0, p99 2.7e-12, max 2.97e-10  |
| hub NP SE4_NB (MW) | n=6116, mean(signed) -4.44e-15, mean|.| 6.4e-13, p50 0, p90 7.9e-13, p99 1.25e-11, max 8.99e-11  |
| hub NP SE4_SP (MW) | n=6116, mean(signed) 0, mean|.| 0, p50 0, p90 0, p99 0, max 0  |
| hub NP SE3_SWL (MW) | n=6116, mean(signed) 7.75e-14, mean|.| 6.69e-13, p50 0, p90 0, p99 1.39e-11, max 4.16e-10  |
| hub NP SE3_KS (MW) | n=6116, mean(signed) 0, mean|.| 0, p50 0, p90 0, p99 0, max 0  |
| hub NP SE3_FS (MW) | n=6116, mean(signed) -3.14e-13, mean|.| 7.14e-13, p50 0, p90 1.6e-12, p99 1.04e-11, max 1.35e-10  |
| hub NP DK2_KO (MW) | n=6116, mean(signed) -1.63e-13, mean|.| 4.05e-13, p50 0, p90 0, p99 4.28e-12, max 6.06e-10  |
| sum abs(absorbed), all absorbers + external hubs (MW) | n=6116, mean(signed) 1.59e-11, mean|.| 1.59e-11, p50 9.53e-13, p90 2.38e-11, p99 3.14e-10, max 1.26e-09  |

- QHs with abs price error > 0.01 / 1 / 5 EUR/MWh: 6116 / 233 / 0; with any absorber/external moved > 1 MW: 0
- dual fit stage 1 (SE3+SE4 residual) > 1e-3: 0; max abs(mu - mu_published): n=6116, mean(signed) 0.0354, mean|.| 0.0354, p50 0.0102, p90 0.0544, p99 0.467, max 15.9 EUR/MWh
- dual: max other-Nordic price residual n=6116, mean(signed) 0.462, mean|.| 0.462, p50 0.00901, p90 0.738, p99 10.1, max 26.2 EUR/MWh
- dual: max internal-HVDC KKT violation (ATC-line rent / ramping; closes that direction) n=6116, mean(signed) 631, mean|.| 631, p50 65, p90 1.56e+03, p99 1.7e+03, max 1.7e+03 EUR/MWh
- runtime per QH (prepare + solve + 4 price solves): mean 0.069 s, p90 0.071 s

Worst 15 QHs by max abs price error:

| ts_utc | p_obs SE3/SE4 | model SE3/SE4 | range SE3 | range SE4 | NP err SE3/SE4 | dual | binding at NP0 (mu) |
|---|---|---|---|---|---|---|---|
| 2026-11-10 17:15 | 459.84/525.00 | 461.38/527.50 | [459.84, 462.92] | [525.00, 530.00] | -0.0/0.0 | published | CL7_S3-4 (GUSTAFS_4_CT72) - CL22_S5-6 (1661.1); SVK_SWEPOL (SE4->PL) (1163.3); PowerTransformer ENDK DK1 ASR KT51  1 Terminal : P (720.2); FI_PTC_RAC_SE1-FI (257.0) |
| 2026-11-11 13:45 | 366.57/405.01 | 367.28/407.50 | [366.57, 368.00] | [405.01, 410.00] | 0.0/0.0 | published | CL7_S1-2 (TOVÅSEN_4_CT172) (903.5); L13704_183  70% 420 Namsos-Ogndal + 300 Tunnsjødal-Verdal (465.9); FI_PTC_RAC_SE1-FI (120.7); CL3_S7 (ÅKER_4_CT30) (95.9) |
| 2026-12-04 16:45 | 443.53/700.03 | 444.27/702.50 | [443.53, 445.00] | [700.00, 705.00] | 0.0/-0.0 | published | CL7 S1-2 (CT172_Tovåsen) (1051.2); SVK_SNITT_3 (ÖST>VÄST) (542.7); 15326_11  65% 420 Namsos-Ogndal + 300 Tunnsjødal-Verdal (187.8); FI_PTC_FI_EL_EXPORT (170.6) |
| 2026-12-04 17:15 | 393.10/650.03 | 393.55/652.50 | [393.10, 394.00] | [650.00, 655.00] | 0.0/0.0 | published | CL7 S1-2 (CT172_Tovåsen) (664.7); SVK_SNITT_3 (ÖST>VÄST) (562.0); FI_PTC_FI_EL_EXPORT (203.0); 15326_11  65% 420 Namsos-Ogndal + 300 Tunnsjødal-Verdal (188.7) |
| 2026-12-04 14:15 | 400.05/677.54 | 402.50/678.77 | [400.01, 405.00] | [677.54, 680.00] | 0.0/0.0 | published | SVK_SNITT_3 (ÖST>VÄST) (602.2); CL7 S1-2 (CT172_Tovåsen) (529.5); FI_PTC_FI_EL_EXPORT (182.0); 15326_11  65% 420 Namsos-Ogndal + 300 Tunnsjødal-Verdal (131.8) |
| 2026-12-04 18:00 | 400.06/666.34 | 402.50/668.17 | [400.01, 405.00] | [666.34, 670.00] | -0.0/-0.0 | published | CL7 S1-2 (CT172_Tovåsen) (607.8); SVK_SNITT_3 (ÖST>VÄST) (590.1); FI_PTC_FI_EL_EXPORT (232.6); 15326_11  65% 420 Namsos-Ogndal + 300 Tunnsjødal-Verdal (196.5) |
| 2026-10-29 15:45 | 166.60/455.07 | 167.30/457.50 | [166.60, 168.00] | [455.01, 460.00] | 0.0/0.0 | published | FL8_S2-4 (HALL_4_FT81) (1267.1); DK1_NL_EXP (1245.6); AC_Minimum_SE3_SWL (1237.3); FI_PTC_FI_EL_EXPORT (351.7) |
| 2026-11-10 17:30 | 430.08/489.18 | 432.51/489.59 | [430.02, 435.00] | [489.18, 490.00] | 0.0/0.0 | published | CL7_S3-4 (GUSTAFS_4_CT72) - CL22_S5-6 (1501.7); SVK_SWEPOL (SE4->PL) (1200.2); PowerTransformer ENDK DK1 ASR KT51  1 Terminal : P (411.0); FI_PTC_RAC_SE1-FI (234.2) |
| 2026-12-04 12:00 | 348.77/600.11 | 349.38/602.51 | [348.77, 350.00] | [600.02, 605.00] | 0.0/0.0 | published | SVK_SNITT_3 (ÖST>VÄST) (558.4); CL7 S3-4 (CT72_Gustafs) - CL22_S5-6 (283.4); FI_PTC_FI_EL_EXPORT (191.7); 15326_11  65% 420 Namsos-Ogndal + 300 Tunnsjødal-Verdal (123.0) |
| 2026-11-09 06:45 | 286.75/444.97 | 287.38/447.36 | [286.75, 288.00] | [444.97, 449.76] | 0.0/0.0 | published | CL7_S1-2 (TOVÅSEN_4_CT172) (956.0); CL3_S7 (ÅKER_4_CT30) (930.4); CL7_S3-4 (GUSTAFS_4_CT72) - CL22_S5-6 (209.4); FI_PTC_FI_EL_EXPORT (187.8) |
| 2026-12-08 00:00 | 28.65/47.83 | 29.32/45.45 | [28.65, 30.00] | [41.33, 49.56] | 0.0/-0.0 | published | SVK_HASLE (SE3>NO1) (176.3); ACLineSegment ENDK DK2 E_MSOS-SOS 1  F Terminal : F (119.1); PowerTransformer ENDK DK1 TJE KT51  2 Terminal : S (105.4); 16146_11  45% 420 Nea-Klæbu + 420 Namsos-Ogndal + 300 Tunnsjødal-Verdal (66.5) |
| 2026-12-04 12:45 | 376.22/585.26 | 377.06/587.63 | [376.13, 378.00] | [585.26, 590.00] | -0.0/-0.0 | published | CL7 S3-4 (CT72_Gustafs) - CL22_S5-6 (785.6); SVK_SNITT_3 (ÖST>VÄST) (428.4); FI_PTC_FI_EL_EXPORT (162.1); 15326_11  65% 420 Namsos-Ogndal + 300 Tunnsjødal-Verdal (74.0) |
| 2026-12-04 15:30 | 382.75/690.16 | 383.37/692.52 | [382.75, 384.00] | [690.04, 695.00] | 0.0/0.0 | published | SVK_SNITT_3 (ÖST>VÄST) (699.7); FI_PTC_FI_EL_EXPORT (266.1); 15326_11  65% 420 Namsos-Ogndal + 300 Tunnsjødal-Verdal (259.5); CL7 S1-2 (CT172_Tovåsen) (139.2) |
| 2026-11-10 10:00 | 279.12/430.17 | 279.56/432.52 | [279.12, 280.00] | [430.05, 435.00] | 0.0/0.0 | published | SVK_SWEPOL (SE4->PL) (1252.1); CL7_S3-4 (GUSTAFS_4_CT72) - CL22_S5-6 (883.9); CL3_S7 (ÅKER_4_CT30) (847.1); FI_PTC_FI_EL_EXPORT (296.8) |
| 2026-12-04 16:15 | 392.62/715.31 | 393.31/717.64 | [392.62, 394.00] | [715.28, 720.00] | 0.0/-0.0 | published | SVK_SNITT_3 (ÖST>VÄST) (739.4); 15326_11  65% 420 Namsos-Ogndal + 300 Tunnsjødal-Verdal (274.9); FI_PTC_FI_EL_EXPORT (170.1); CL7 S1-2 (CT172_Tovåsen) (69.8) |

### (ii) Step-5 facts: added SE4 MW 0..3000

**2026-12-04 15:45 UTC** — binding at 0: SVK_SNITT_3 (ÖST>VÄST) [PTC] (766.7); FI_PTC_FI_EL_EXPORT [PTC] (252.8); 15326_11  65% 420 Namsos-Ogndal + 300 Tunnsjødal-Verdal [CNE] (243.4); AC_Maximum_SE4_NB [AC] (108.1); CL7 S1-2 (CT172_Tovåsen) [CNE] (43.7); FL6 S5-6 (FT64_Hemsjö) - FL24_S1-2 [CNE] (20.0); FI_PTC_RAC_SE1-FI [PTC] (14.5); DK1_NL_IMP [PTC] (14.3). dNP_SE4/da (0->200 MW) = 0.95

| added SE4 MW | SE3 | SE4 | spread | NP SE3 | NP SE4 | absorbed (MW) |
|---|---|---|---|---|---|---|
| 0 | 408.75 | 747.90 | 339.15 | -4321 | -1987 |  |
| 200 | 415.00 | 744.66 | 329.66 | -4308 | -1797 | SE1 6; DK2 198 |
| 500 | 415.00 | 718.57 | 303.57 | -4303 | -1537 | SE1 8; NO2 6; DK2 259; SE4_BC 195 |
| 1000 | 430.00 | 670.00 | 240.00 | -4267 | -1114 | SE1 23; NO2 29; DK2 259; SE4_BC 615 |
| 1500 | 430.00 | 639.98 | 209.98 | -4265 | -665 | SE1 23; NO2 42; DK2 259; SE4_BC 615; SE4_NB 440 |
| 2000 | 435.00 | 634.67 | 199.67 | -4260 | -173 | SE1 25; NO2 57; DK2 259; SE4_BC 615; SE4_NB 921 |
| 3000 | 402.84 | 477.64 | 74.80 | -4340 | 579 | SE1 54; NO2 219; DK2 259; SE4_BC 615; SE4_NB 1400 |

**2026-11-09 16:15 UTC** — binding at 0: CL7_S3-4 (GUSTAFS_4_CT72) - CL22_S5-6 [CNE] (1514.9); CL3_S7 (ÅKER_4_CT30) [CNE] (1439.9); FI_PTC_FI_EL_EXPORT [PTC] (386.3); AC_Maximum_SE4_NB [AC] (111.3); L13704_183  70% 420 Namsos-Ogndal + 300 Tunnsjødal-Verdal [CNE] (62.2); DK1_NL_IMP [PTC] (47.0); AC_Maximum_SE3_SWL [AC] (22.2). dNP_SE4/da (0->200 MW) = 0.96

| added SE4 MW | SE3 | SE4 | spread | NP SE3 | NP SE4 | absorbed (MW) |
|---|---|---|---|---|---|---|
| 0 | 434.54 | 682.62 | 248.09 | -4040 | -2026 |  |
| 200 | 445.00 | 675.72 | 230.72 | -4013 | -1834 | DK2 217 |
| 500 | 456.52 | 674.11 | 217.59 | -3986 | -1542 | NO4 2; DK2 417; SE4_BC 119 |
| 1000 | 474.06 | 650.00 | 175.94 | -3946 | -1081 | NO4 3; DK2 695; SE4_BC 341 |
| 1500 | 476.51 | 641.16 | 164.65 | -3934 | -590 | NO4 4; DK2 695; SE4_BC 843 |
| 2000 | 450.00 | 602.98 | 152.98 | -4003 | -154 | NO4 1; DK2 695; SE4_BC 956; SE4_NB 257 |
| 3000 | 382.77 | 585.35 | 202.58 | -4175 | 822 | NO2 35; DK2 695; SE4_BC 956; SE4_NB 1026 |

**2026-11-10 07:30 UTC** — binding at 0: CL7_S3-4 (GUSTAFS_4_CT72) - CL22_S5-6 [CNE] (1295.0); CL3_S7 (ÅKER_4_CT30) [CNE] (1211.3); SVK_SWEPOL (PL->SE4) [PTC] (621.4); FI_PTC_FI_EL_EXPORT [PTC] (462.6); PowerTransformer ENDK DK1 ASR KT51  1 Terminal : P [CNE] (410.8); AC_Maximum_SE4_NB [AC] (162.0); L13704_183  70% 420 Namsos-Ogndal + 300 Tunnsjødal-Verdal [CNE] (85.0); DK2_VE_IMP [PTC] (71.2); 16146_11  65% 420 Klæbu-Surna + 300 Klæbu-Orkdal [CNE] (25.1); DK1_NL_IMP [PTC] (21.6); AC_Maximum_SE3_SWL [AC] (19.0). dNP_SE4/da (0->200 MW) = 0.76

| added SE4 MW | SE3 | SE4 | spread | NP SE3 | NP SE4 | absorbed (MW) |
|---|---|---|---|---|---|---|
| 0 | 385.00 | 597.18 | 212.18 | -4008 | -2051 |  |
| 200 | 385.00 | 568.58 | 183.58 | -4008 | -1899 | DK2 152 |
| 500 | 385.00 | 568.58 | 183.58 | -4008 | -1599 | DK2 452 |
| 1000 | 385.00 | 568.58 | 183.58 | -4008 | -1099 | DK2 952 |
| 1500 | 385.00 | 495.00 | 110.00 | -4008 | -714 | DK2 998; SE4_BC 340 |
| 2000 | 385.00 | 485.41 | 100.41 | -4008 | -227 | DK2 998; SE4_BC 341; SE4_NB 485 |
| 3000 | 366.00 | 462.97 | 96.97 | -4056 | 733 | NO2 7; DK2 998; SE4_BC 955; SE4_NB 776 |

## `15b-dr`: 15B curves + price-responsive demand (15B's proposed central)

### (v) Absorption-cap sensitivity (cap per absorber / external hub, MW)

100 sample QHs + the 3 fact QHs. Means over the sample (change vs added 0, EUR/MWh):

| cap | dNP_SE4/da 0->200 | dSE4 +1000 | dSE3 +1000 | dSE4 +2000 | dSE3 +2000 |
|---|---|---|---|---|---|
| inf | 0.88 | -30.8 | -0.9 | -93.5 | -9.9 |
| 1000 | 0.88 | -31.0 | -1.1 | -98.6 | -11.3 |
| 250 | 0.88 | -59.1 | -7.8 | -142.4 | -34.1 |
| 0 | 0.20 | -187.6 | -52.1 | -331.0 | -94.4 |

Fact QHs (SE3 / SE4 price at added SE4 0 / 1000 / 2000 MW):

| QH | cap | SE3 | SE4 |
|---|---|---|---|
| 2026-11-09 16:15 | 0 | 435 / 302 / 187 | 683 / 305 / 187 |
| 2026-11-09 16:15 | 250 | 435 / 494 / 382 | 683 / 613 / 382 |
| 2026-11-09 16:15 | 1000 | 435 / 510 / 455 | 683 / 640 / 604 |
| 2026-11-09 16:15 | inf | 435 / 510 / 455 | 683 / 640 / 604 |
| 2026-11-10 07:30 | 0 | 385 / 284 / 174 | 597 / 287 / 174 |
| 2026-11-10 07:30 | 250 | 385 / 385 / 356 | 597 / 497 / 356 |
| 2026-11-10 07:30 | 1000 | 385 / 385 / 385 | 597 / 569 / 485 |
| 2026-11-10 07:30 | inf | 385 / 385 / 385 | 597 / 569 / 485 |
| 2026-12-04 15:45 | 0 | 409 / 306 / 180 | 748 / 306 / 180 |
| 2026-12-04 15:45 | 250 | 409 / 426 / 294 | 748 / 505 / 345 |
| 2026-12-04 15:45 | 1000 | 409 / 450 / 461 | 748 / 640 / 620 |
| 2026-12-04 15:45 | inf | 409 / 450 / 463 | 748 / 640 / 632 |

## `15b-supply`: 15B curves, price-taking demand (demand_mw)

### (v) Absorption-cap sensitivity (cap per absorber / external hub, MW)

100 sample QHs + the 3 fact QHs. Means over the sample (change vs added 0, EUR/MWh):

| cap | dNP_SE4/da 0->200 | dSE4 +1000 | dSE3 +1000 | dSE4 +2000 | dSE3 +2000 |
|---|---|---|---|---|---|
| inf | 0.90 | -32.1 | -1.4 | -96.0 | -12.8 |
| 1000 | 0.90 | -32.2 | -1.5 | -102.1 | -15.2 |
| 250 | 0.90 | -64.5 | -11.7 | -155.8 | -48.2 |
| 0 | 0.29 | -232.8 | -88.1 | -357.8 | -111.4 |

Fact QHs (SE3 / SE4 price at added SE4 0 / 1000 / 2000 MW):

| QH | cap | SE3 | SE4 |
|---|---|---|---|
| 2026-11-09 16:15 | 0 | 435 / 178 / 8 | 683 / 180 / 8 |
| 2026-11-09 16:15 | 250 | 435 / 494 / 382 | 683 / 613 / 382 |
| 2026-11-09 16:15 | 1000 | 435 / 510 / 455 | 683 / 640 / 604 |
| 2026-11-09 16:15 | inf | 435 / 510 / 455 | 683 / 640 / 604 |
| 2026-11-10 07:30 | 0 | 385 / 156 / -2 | 597 / 158 / -2 |
| 2026-11-10 07:30 | 250 | 385 / 385 / 282 | 597 / 497 / 304 |
| 2026-11-10 07:30 | 1000 | 385 / 385 / 385 | 597 / 569 / 485 |
| 2026-11-10 07:30 | inf | 385 / 385 / 385 | 597 / 569 / 485 |
| 2026-12-04 15:45 | 0 | 409 / 162 / -2 | 748 / 162 / -2 |
| 2026-12-04 15:45 | 250 | 409 / 405 / 242 | 748 / 480 / 292 |
| 2026-12-04 15:45 | 1000 | 409 / 450 / 461 | 748 / 640 / 620 |
| 2026-12-04 15:45 | inf | 409 / 450 / 463 | 748 / 640 / 632 |

## `15b-dr-nr0`: 15B curves + DR, price-responsive neighbours k = 0

### (ii) Step-5 facts: added SE4 MW 0..3000

**2026-12-04 15:45 UTC** — binding at 0: SVK_SNITT_3 (ÖST>VÄST) [PTC] (784.8); FI_PTC_FI_EL_EXPORT [PTC] (252.9); 15326_11  65% 420 Namsos-Ogndal + 300 Tunnsjødal-Verdal [CNE] (220.0); AC_Maximum_SE4_NB [AC] (112.2); FL6 S5-6 (FT64_Hemsjö) - FL24_S1-2 [CNE] (18.9); FI_PTC_RAC_SE1-FI [PTC] (18.7); DK1_NL_IMP [PTC] (14.3). dNP_SE4/da (0->200 MW) = 0.98

| added SE4 MW | SE3 | SE4 | spread | NP SE3 | NP SE4 | absorbed (MW) |
|---|---|---|---|---|---|---|
| 0 | 408.75 | 747.76 | 339.01 | -4321 | -1987 |  |
| 200 | 420.00 | 744.32 | 324.32 | -4308 | -1792 | SE1 6; DK2 203 |
| 500 | 425.00 | 717.73 | 292.73 | -4301 | -1512 | SE1 9; NO2 8; DK2 259; SE4_BC 220 |
| 1000 | 450.00 | 639.86 | 189.86 | -4267 | -1076 | SE1 23; NO2 31; DK2 259; SE4_BC 615; SE4_NB 38 |
| 1500 | 455.00 | 639.83 | 184.83 | -4264 | -576 | SE1 24; NO2 44; DK2 259; SE4_BC 615; SE4_NB 527 |
| 2000 | 463.24 | 632.29 | 169.05 | -4253 | -80 | SE1 27; NO2 65; DK2 259; SE4_BC 615; SE4_NB 1010 |
| 3000 | 374.00 | 444.69 | 70.69 | -4411 | 684 | SE1 53; NO2 254; DK2 259; SE4_BC 615; SE4_NB 1400 |

**2026-11-09 16:15 UTC** — binding at 0: CL7_S3-4 (GUSTAFS_4_CT72) - CL22_S5-6 [CNE] (1508.7); CL3_S7 (ÅKER_4_CT30) [CNE] (1449.1); FI_PTC_FI_EL_EXPORT [PTC] (386.1); AC_Maximum_SE4_NB [AC] (111.5); L13704_183  70% 420 Namsos-Ogndal + 300 Tunnsjødal-Verdal [CNE] (57.8); DK1_NL_IMP [PTC] (47.0); AC_Maximum_SE3_SWL [AC] (21.9). dNP_SE4/da (0->200 MW) = 0.96

| added SE4 MW | SE3 | SE4 | spread | NP SE3 | NP SE4 | absorbed (MW) |
|---|---|---|---|---|---|---|
| 0 | 434.54 | 682.56 | 248.03 | -4040 | -2026 |  |
| 200 | 455.53 | 674.32 | 218.79 | -4013 | -1834 | DK2 218 |
| 500 | 460.00 | 673.62 | 213.62 | -4010 | -1534 | NO4 1; DK2 180; SE4_BC 341 |
| 1000 | 510.00 | 640.31 | 130.31 | -3946 | -1058 | NO4 3; DK2 695; SE4_BC 364 |
| 1500 | 520.00 | 640.07 | 120.07 | -3934 | -558 | NO4 4; DK2 695; SE4_BC 876 |
| 2000 | 455.00 | 604.07 | 149.07 | -4017 | -90 | DK2 695; SE4_BC 956; SE4_NB 307 |
| 3000 | 379.70 | 585.37 | 205.67 | -4136 | 898 | NO2 94; DK2 695; SE4_BC 956; SE4_NB 1083 |

**2026-11-10 07:30 UTC** — binding at 0: CL7_S3-4 (GUSTAFS_4_CT72) - CL22_S5-6 [CNE] (1295.0); CL3_S7 (ÅKER_4_CT30) [CNE] (1211.3); SVK_SWEPOL (PL->SE4) [PTC] (621.4); FI_PTC_FI_EL_EXPORT [PTC] (462.6); AC_Maximum_SE4_NB [AC] (162.0); L13704_183  70% 420 Namsos-Ogndal + 300 Tunnsjødal-Verdal [CNE] (85.0); DK2_VE_IMP [PTC] (71.2); DK1_NL_IMP [PTC] (49.4); 16146_11  65% 420 Klæbu-Surna + 300 Klæbu-Orkdal [CNE] (25.1); AC_Maximum_SE3_SWL [AC] (19.0). dNP_SE4/da (0->200 MW) = 0.87

| added SE4 MW | SE3 | SE4 | spread | NP SE3 | NP SE4 | absorbed (MW) |
|---|---|---|---|---|---|---|
| 0 | 384.50 | 597.32 | 212.82 | -4008 | -2051 |  |
| 200 | 384.50 | 568.58 | 184.08 | -4008 | -1877 | DK2 175 |
| 500 | 384.50 | 568.58 | 184.08 | -4008 | -1577 | DK2 475 |
| 1000 | 384.50 | 568.58 | 184.08 | -4008 | -1077 | DK2 975 |
| 1500 | 384.50 | 488.22 | 103.72 | -4008 | -694 | DK2 998; SE4_BC 340; SE4_NB 20 |
| 2000 | 384.50 | 485.41 | 100.91 | -4008 | -196 | DK2 998; SE4_BC 370; SE4_NB 488 |
| 3000 | 372.27 | 463.84 | 91.57 | -4072 | 769 | DK2 998; SE4_BC 955; SE4_NB 804 |

### (iii) Response on random QHs

300 QHs, added [0, 200, 250, 500, 750, 1000, 1250, 1500, 1750, 2000, 2250, 2500, 2750, 3000] MW, one zone at a time (failed solves: 0).

- added SE4: own-price increases 4 of 3900 steps (max 5.41e-06); cross-price increases 913 steps in 231 QHs (max 38.7, median 0.899 EUR/MWh per grid step)
- added SE3: own-price increases 4 of 3900 steps (max 6.89e-06); cross-price increases 673 steps in 196 QHs (max 44.3, median 3.14 EUR/MWh per grid step)
- SE3 change at added SE4 +1000 MW: rises > 1 EUR/MWh in 93 of 300 QHs, falls > 1 in 75; mean -0.6; peak QHs (SE4 > 300 at 0, n=45): mean 2.9, rises > 1 in 16
- SE3 change at added SE4 +2000 MW: rises > 1 EUR/MWh in 82 of 300 QHs, falls > 1 in 169; mean -9.5; peak QHs (SE4 > 300 at 0, n=45): mean -3.7, rises > 1 in 14

- dNP_SE4/da_SE4 at 0->200 MW (15B: observed 0.63–0.81 MW/MW, 0.74 overall): all 300 QHs mean 0.89, p10/50/90 0.62/0.99/1.00; QHs with SE4 > 200 EUR/MWh (168): mean 0.94, median 0.99

| added MW (zone) | SE4 near floor | SE4 <= 0 | SE3 near floor | SE3 <= 0 | SE4 spill > 1 MW |
|---|---|---|---|---|---|
| 500 (SE4) | 5.0% | 5.0% | 0.7% | 2.0% | 0.0% |
| 1000 (SE4) | 6.3% | 6.7% | 0.7% | 2.3% | 0.0% |
| 2000 (SE4) | 9.7% | 10.0% | 0.3% | 1.0% | 4.7% |
| 3000 (SE4) | 13.7% | 13.7% | 0.7% | 1.3% | 7.7% |
| 500 (SE3) | 0.0% | 0.0% | 5.0% | 5.3% | 0.0% |
| 1000 (SE3) | 0.0% | 0.0% | 7.0% | 7.7% | 0.0% |
| 2000 (SE3) | 0.0% | 0.3% | 14.3% | 15.0% | 0.0% |
| 3000 (SE3) | 0.7% | 1.0% | 18.7% | 19.3% | 0.0% |

### (iv) Added SE4 MW needed vs step 5 / step 14 (expensive QHs)

status: ok 300

| quantity | distribution (MW) |
|---|---|
| model_mw_to_se3_plus_1 | n=300 (finite 300), mean 3335, p10/25/50/75/90 488/1533/3350/4863/6318 |
| model_mw_to_spread_10 | n=300 (finite 300), mean 2506, p10/25/50/75/90 469/1094/2500/3574/5156 |
| headroom_mw | n=300 (finite 300), mean 814, p10/25/50/75/90 300/300/300/1252/2032 |
| export_headroom_fb_mw | n=300 (finite 300), mean 514, p10/25/50/75/90 0/0/0/952/1732 |
| beta14_to_spread_10_mw | n=300 (finite 300), mean 6272, p10/25/50/75/90 1535/3165/6423/8857/11049 |
| beta14_to_se3_mw | n=300 (finite 300), mean 7181, p10/25/50/75/90 2444/4074/7332/9766/11958 |

spread <= 10 reached with SE3 or SE4 near its curve floor: 2 QHs

finite & beta>0 (300 QHs): corr(model, beta-14) 0.19; median ratio model/beta-14 0.40; implied mean beta (spread-10)/MW = 0.0278 (median)

## `15b-dr-nrcal`: 15B curves + DR, price-responsive neighbours k = 3500

### (i) Baseline, added = 0

QHs: 6116; status: ok 6116; dual source: published 6116

| quantity | error distribution (model − observed) |
|---|---|
| SE3 price (EUR/MWh) | n=6116, mean(signed) 0.23, mean|.| 0.236, p50 0.23, p90 0.439, p99 0.5, max 2.45  |
| SE4 price (EUR/MWh) | n=6116, mean(signed) 0.324, mean|.| 0.33, p50 0.315, p90 0.516, p99 0.818, max 2.47  |
| NP SE3 (MW) | n=6116, mean(signed) 0.000496, mean|.| 0.000715, p50 0, p90 0, p99 1.36e-10, max 2.84  |
| NP SE4 (MW) | n=6116, mean(signed) -0.000496, mean|.| 0.000715, p50 0, p90 0, p99 7.73e-11, max 2.84  |
| hub NP SE4_BC (MW) | n=6116, mean(signed) 1.29e-14, mean|.| 1.61e-13, p50 0, p90 0, p99 0, max 1.89e-10  |
| hub NP SE4_NB (MW) | n=6116, mean(signed) -2.73e-14, mean|.| 4.84e-14, p50 0, p90 0, p99 0, max 5.86e-11  |
| hub NP SE4_SP (MW) | n=6116, mean(signed) 0, mean|.| 0, p50 0, p90 0, p99 0, max 0  |
| hub NP SE3_SWL (MW) | n=6116, mean(signed) -2.63e-13, mean|.| 7.2e-13, p50 0, p90 0, p99 0, max 6.92e-10  |
| hub NP SE3_KS (MW) | n=6116, mean(signed) 0, mean|.| 0, p50 0, p90 0, p99 0, max 0  |
| hub NP SE3_FS (MW) | n=6116, mean(signed) -1.57e-12, mean|.| 1.89e-12, p50 0, p90 0, p99 4.71e-11, max 5.17e-10  |
| hub NP DK2_KO (MW) | n=6116, mean(signed) 8.91e-14, mean|.| 2.03e-13, p50 0, p90 0, p99 0, max 2.36e-10  |
| sum abs(absorbed), all absorbers + external hubs (MW) | n=6116, mean(signed) 2.09e-12, mean|.| 2.09e-12, p50 0, p90 0, p99 5.4e-11, max 3.25e-10  |

- QHs with abs price error > 0.01 / 1 / 5 EUR/MWh: 6111 / 63 / 0; with any absorber/external moved > 1 MW: 0
- dual fit stage 1 (SE3+SE4 residual) > 1e-3: 0; max abs(mu - mu_published): n=6116, mean(signed) 0.0354, mean|.| 0.0354, p50 0.0102, p90 0.0544, p99 0.467, max 15.9 EUR/MWh
- dual: max other-Nordic price residual n=6116, mean(signed) 0.462, mean|.| 0.462, p50 0.00901, p90 0.738, p99 10.1, max 26.2 EUR/MWh
- dual: max internal-HVDC KKT violation (ATC-line rent / ramping; closes that direction) n=6116, mean(signed) 631, mean|.| 631, p50 65, p90 1.56e+03, p99 1.7e+03, max 1.7e+03 EUR/MWh
- runtime per QH (prepare + solve + 4 price solves): mean 0.205 s, p90 0.293 s

Worst 15 QHs by max abs price error:

| ts_utc | p_obs SE3/SE4 | model SE3/SE4 | range SE3 | range SE4 | NP err SE3/SE4 | dual | binding at NP0 (mu) |
|---|---|---|---|---|---|---|---|
| 2026-12-04 16:45 | 443.53/700.03 | 444.26/702.50 | [443.53, 445.00] | [700.00, 705.00] | 0.0/0.0 | published | CL7 S1-2 (CT172_Tovåsen) (1051.2); SVK_SNITT_3 (ÖST>VÄST) (542.7); 15326_11  65% 420 Namsos-Ogndal + 300 Tunnsjødal-Verdal (187.8); FI_PTC_FI_EL_EXPORT (170.6) |
| 2026-12-04 17:15 | 393.10/650.03 | 393.55/652.50 | [393.10, 394.00] | [650.00, 655.00] | 0.0/0.0 | published | CL7 S1-2 (CT172_Tovåsen) (664.7); SVK_SNITT_3 (ÖST>VÄST) (562.0); FI_PTC_FI_EL_EXPORT (203.0); 15326_11  65% 420 Namsos-Ogndal + 300 Tunnsjødal-Verdal (188.7) |
| 2026-12-04 14:15 | 400.05/677.54 | 402.50/678.77 | [400.00, 405.00] | [677.54, 680.00] | 0.0/0.0 | published | SVK_SNITT_3 (ÖST>VÄST) (602.2); CL7 S1-2 (CT172_Tovåsen) (529.5); FI_PTC_FI_EL_EXPORT (182.0); 15326_11  65% 420 Namsos-Ogndal + 300 Tunnsjødal-Verdal (131.8) |
| 2026-12-04 18:00 | 400.06/666.34 | 402.50/668.17 | [400.00, 405.00] | [666.34, 670.00] | 0.0/0.0 | published | CL7 S1-2 (CT172_Tovåsen) (607.8); SVK_SNITT_3 (ÖST>VÄST) (590.1); FI_PTC_FI_EL_EXPORT (232.6); 15326_11  65% 420 Namsos-Ogndal + 300 Tunnsjødal-Verdal (196.5) |
| 2026-11-10 17:30 | 430.08/489.18 | 432.50/489.59 | [430.01, 435.00] | [489.18, 490.00] | 0.0/0.0 | published | CL7_S3-4 (GUSTAFS_4_CT72) - CL22_S5-6 (1501.7); SVK_SWEPOL (SE4->PL) (1200.2); PowerTransformer ENDK DK1 ASR KT51  1 Terminal : P (411.0); FI_PTC_RAC_SE1-FI (234.2) |
| 2026-11-10 07:30 | 384.03/594.93 | 384.50/597.32 | [384.00, 385.00] | [594.93, 599.72] | 0.0/0.0 | published | CL7_S3-4 (GUSTAFS_4_CT72) - CL22_S5-6 (1295.0); CL3_S7 (ÅKER_4_CT30) (1211.3); SVK_SWEPOL (SE4->PL) (1078.6); FI_PTC_FI_EL_EXPORT (462.6) |
| 2026-12-04 12:00 | 348.77/600.11 | 348.88/602.50 | [348.77, 349.00] | [600.01, 605.00] | 0.0/0.0 | published | SVK_SNITT_3 (ÖST>VÄST) (558.4); CL7 S3-4 (CT72_Gustafs) - CL22_S5-6 (283.4); FI_PTC_FI_EL_EXPORT (191.7); 15326_11  65% 420 Namsos-Ogndal + 300 Tunnsjødal-Verdal (123.0) |
| 2026-12-04 15:30 | 382.75/690.16 | 382.86/692.51 | [382.73, 383.00] | [690.02, 695.00] | 0.0/0.0 | published | SVK_SNITT_3 (ÖST>VÄST) (699.7); FI_PTC_FI_EL_EXPORT (266.1); 15326_11  65% 420 Namsos-Ogndal + 300 Tunnsjødal-Verdal (259.5); CL7 S1-2 (CT172_Tovåsen) (139.2) |
| 2026-12-04 08:15 | 443.89/635.23 | 444.45/637.52 | [443.89, 445.00] | [635.04, 640.00] | 0.0/0.0 | published | CL7 S1-2 (CT172_Tovåsen) (1608.0); SVK_SNITT_3 (ÖST>VÄST) (361.3); FI_PTC_FI_EL_EXPORT (93.7); FI_PTC_RAC_SE1-FI (65.7) |
| 2026-12-04 07:00 | 473.10/669.85 | 474.05/672.12 | [473.10, 475.00] | [669.85, 674.40] | 0.0/0.0 | published | CL7 S3-4 (CT72_Gustafs) - CL22_S5-6 (1484.6); SVK_SNITT_3 (ÖST>VÄST) (360.0); FI_PTC_RAC_SE1-FI (195.1); DK2_SV_IMP (45.6) |
| 2026-12-04 12:45 | 376.22/585.26 | 376.53/587.53 | [376.06, 377.00] | [585.05, 590.00] | 0.0/0.0 | published | CL7 S3-4 (CT72_Gustafs) - CL22_S5-6 (785.6); SVK_SNITT_3 (ÖST>VÄST) (428.4); FI_PTC_FI_EL_EXPORT (162.1); 15326_11  65% 420 Namsos-Ogndal + 300 Tunnsjødal-Verdal (74.0) |
| 2026-12-04 16:15 | 392.62/715.31 | 393.25/717.54 | [392.50, 394.00] | [715.08, 720.00] | 0.0/0.0 | published | SVK_SNITT_3 (ÖST>VÄST) (739.4); 15326_11  65% 420 Namsos-Ogndal + 300 Tunnsjødal-Verdal (274.9); FI_PTC_FI_EL_EXPORT (170.1); CL7 S1-2 (CT172_Tovåsen) (69.8) |
| 2026-11-10 07:15 | 369.44/575.38 | 369.72/577.56 | [369.44, 370.00] | [575.12, 580.00] | 0.0/0.0 | published | CL7_S3-4 (GUSTAFS_4_CT72) - CL22_S5-6 (1259.8); CL3_S7 (ÅKER_4_CT30) (1176.8); SVK_SWEPOL (SE4->PL) (1099.1); FI_PTC_FI_EL_EXPORT (419.4) |
| 2026-11-10 16:00 | 445.46/533.42 | 447.64/533.88 | [445.27, 450.00] | [533.42, 534.33] | 0.0/0.0 | published | CL7_S1-2 (TOVÅSEN_4_CT172) (1789.5); SVK_SWEPOL (SE4->PL) (1150.7); PowerTransformer ENDK DK1 ASR KT51  1 Terminal : P (408.2); CL3_S7 (ÅKER_4_CT30) (305.2) |
| 2026-11-09 16:15 | 434.07/680.39 | 434.54/682.56 | [434.07, 435.00] | [680.12, 685.00] | 0.0/0.0 | published | CL7_S3-4 (GUSTAFS_4_CT72) - CL22_S5-6 (1517.5); CL3_S7 (ÅKER_4_CT30) (1409.9); FI_PTC_FI_EL_EXPORT (387.7); L13704_183  70% 420 Namsos-Ogndal + 300 Tunnsjødal-Verdal (84.3) |

### (ii) Step-5 facts: added SE4 MW 0..3000

**2026-12-04 15:45 UTC** — binding at 0: SVK_SNITT_3 (ÖST>VÄST) [PTC] (769.2); 15326_11  65% 420 Namsos-Ogndal + 300 Tunnsjødal-Verdal [CNE] (232.3); FI_PTC_FI_EL_EXPORT [PTC] (174.6); FL6 S5-6 (FT64_Hemsjö) - FL24_S1-2 [CNE] (18.4). dNP_SE4/da (0->200 MW) = 0.92

| added SE4 MW | SE3 | SE4 | spread | NP SE3 | NP SE4 | absorbed (MW) |
|---|---|---|---|---|---|---|
| 0 | 408.75 | 747.76 | 339.01 | -4321 | -1987 |  |
| 200 | 410.00 | 729.88 | 319.88 | -4320 | -1804 | DK2_KO 184 |
| 500 | 425.13 | 700.35 | 275.22 | -4298 | -1524 | SE2 11; NO2 2; SE4_BC 214; DK2_KO 250; DK1_DE 9 |
| 1000 | 450.00 | 590.00 | 140.00 | -4268 | -1114 | SE1 23; NO2 29; SE4_BC 615; DK2_KO 250; DK1_DE 9 |
| 1500 | 367.00 | 431.17 | 64.17 | -4449 | -833 | NO2 52; SE4_BC 615; SE4_NB 100; DK2_KO 250; DK1_DE 9 |
| 2000 | 322.00 | 352.95 | 30.95 | -4686 | -453 | NO1 45; NO2 100; SE4_BC 615; SE4_NB 150; DK2_KO 250; DK1_DE 9 |
| 3000 | 217.00 | 255.40 | 38.40 | -5307 | 360 | SE1 41; NO1 100; NO2 150; NO5 46; SE4_BC 615; SE4_NB 150; DK2_KO 250; DK1_DE 9 |

**2026-11-09 16:15 UTC** — binding at 0: CL7_S3-4 (GUSTAFS_4_CT72) - CL22_S5-6 [CNE] (1574.3); CL3_S7 (ÅKER_4_CT30) [CNE] (1431.5); FI_PTC_FI_EL_EXPORT [PTC] (308.2); AC_Maximum_SE3_SWL [AC] (24.0). dNP_SE4/da (0->200 MW) = 0.94

| added SE4 MW | SE3 | SE4 | spread | NP SE3 | NP SE4 | absorbed (MW) |
|---|---|---|---|---|---|---|
| 0 | 434.54 | 682.56 | 248.03 | -4040 | -2026 |  |
| 200 | 449.59 | 666.46 | 216.88 | -4025 | -1838 | SE4_BC 102; DK2_KO 100 |
| 500 | 465.00 | 656.77 | 191.77 | -4003 | -1546 | NO4 1; SE4_BC 266; DK2_KO 250 |
| 1000 | 494.46 | 616.87 | 122.41 | -3968 | -1078 | DK1 50; DK2 22; SE4_BC 400; DK2_KO 547 |
| 1500 | 505.00 | 589.23 | 84.23 | -3953 | -602 | DK1 50; DK2 50; SE4_BC 816; DK2_KO 547; DK1_CO 46 |
| 2000 | 450.00 | 450.00 | 0.00 | -4025 | -290 | DK1 50; DK2 50; SE4_BC 956; SE4_NB 100; DK2_KO 547; DK1_CO 46 |
| 3000 | 310.00 | 310.00 | 0.00 | -4503 | 487 | NO1 100; NO2 100; NO5 50; DK1 50; DK2 50; SE4_BC 956; SE4_NB 150; DK2_KO 547; DK1_CO 46 |

**2026-11-10 07:30 UTC** — binding at 0: CL7_S3-4 (GUSTAFS_4_CT72) - CL22_S5-6 [CNE] (1177.2); CL3_S7 (ÅKER_4_CT30) [CNE] (1170.9); SVK_SWEPOL (PL->SE4) [PTC] (617.9); 16146_11  65% 420 Klæbu-Surna + 300 Klæbu-Orkdal [CNE] (603.3); FI_PTC_FI_EL_EXPORT [PTC] (367.5); AC_Maximum_SE3_SWL [AC] (12.8). dNP_SE4/da (0->200 MW) = 0.43

| added SE4 MW | SE3 | SE4 | spread | NP SE3 | NP SE4 | absorbed (MW) |
|---|---|---|---|---|---|---|
| 0 | 384.50 | 597.32 | 212.82 | -4008 | -2051 |  |
| 200 | 384.50 | 507.78 | 123.28 | -4008 | -1966 | DK2 50; SE4_BC 36 |
| 500 | 384.50 | 495.63 | 111.13 | -4008 | -1682 | DK1 50; DK2 50; SE4_BC 222; DK1_DE 50 |
| 1000 | 384.50 | 480.37 | 95.87 | -4008 | -1204 | DK1 50; DK2 50; SE4_BC 340; DK2_KO 258; DK1_DE 150 |
| 1500 | 384.50 | 465.75 | 81.25 | -4008 | -726 | DK1 50; DK2 50; SE4_BC 340; DK2_KO 500; DK1_DE 382 |
| 2000 | 384.50 | 438.06 | 53.56 | -4008 | -268 | DK1 50; DK2 50; SE4_BC 786; DK2_KO 500; DK1_DE 393 |
| 3000 | 305.89 | 305.89 | 0.00 | -4428 | 521 | NO1 50; NO2 50; DK1 50; DK2 50; SE4_BC 955; SE4_NB 100; DK2_KO 500; DK1_DE 393 |

### (iii) Response on random QHs

300 QHs, added [0, 200, 250, 500, 750, 1000, 1250, 1500, 1750, 2000, 2250, 2500, 2750, 3000] MW, one zone at a time (failed solves: 0).

- added SE4: own-price increases 0 of 3900 steps (max 0); cross-price increases 386 steps in 127 QHs (max 27.3, median 0.681 EUR/MWh per grid step)
- added SE3: own-price increases 0 of 3900 steps (max 0); cross-price increases 356 steps in 129 QHs (max 20.6, median 1.11 EUR/MWh per grid step)
- SE3 change at added SE4 +1000 MW: rises > 1 EUR/MWh in 34 of 300 QHs, falls > 1 in 224; mean -18.1; peak QHs (SE4 > 300 at 0, n=45): mean -16.7, rises > 1 in 8
- SE3 change at added SE4 +2000 MW: rises > 1 EUR/MWh in 23 of 300 QHs, falls > 1 in 253; mean -45.7; peak QHs (SE4 > 300 at 0, n=45): mean -48.2, rises > 1 in 7

- dNP_SE4/da_SE4 at 0->200 MW (15B: observed 0.63–0.81 MW/MW, 0.74 overall): all 300 QHs mean 0.70, p10/50/90 0.29/0.81/0.91; QHs with SE4 > 200 EUR/MWh (168): mean 0.71, median 0.81

| added MW (zone) | SE4 near floor | SE4 <= 0 | SE3 near floor | SE3 <= 0 | SE4 spill > 1 MW |
|---|---|---|---|---|---|
| 500 (SE4) | 12.0% | 12.3% | 7.3% | 7.7% | 0.0% |
| 1000 (SE4) | 16.0% | 16.0% | 9.7% | 10.0% | 0.0% |
| 2000 (SE4) | 23.3% | 24.7% | 18.7% | 19.3% | 4.7% |
| 3000 (SE4) | 36.0% | 38.0% | 29.3% | 30.0% | 8.0% |
| 500 (SE3) | 0.7% | 1.0% | 10.3% | 10.3% | 0.0% |
| 1000 (SE3) | 0.7% | 1.0% | 18.0% | 18.3% | 0.0% |
| 2000 (SE3) | 0.7% | 1.0% | 39.3% | 40.0% | 0.0% |
| 3000 (SE3) | 0.7% | 1.0% | 63.0% | 63.0% | 0.0% |

### (iv) Added SE4 MW needed vs step 5 / step 14 (expensive QHs)

status: ok 300

| quantity | distribution (MW) |
|---|---|
| model_mw_to_se3_plus_1 | n=300 (finite 300), mean 2866, p10/25/50/75/90 195/820/2393/4971/6309 |
| model_mw_to_spread_10 | n=300 (finite 300), mean 1828, p10/25/50/75/90 68/312/1250/2754/4541 |
| headroom_mw | n=300 (finite 300), mean 814, p10/25/50/75/90 300/300/300/1252/2032 |
| export_headroom_fb_mw | n=300 (finite 300), mean 514, p10/25/50/75/90 0/0/0/952/1732 |
| beta14_to_spread_10_mw | n=300 (finite 300), mean 6272, p10/25/50/75/90 1535/3165/6423/8857/11049 |
| beta14_to_se3_mw | n=300 (finite 300), mean 7181, p10/25/50/75/90 2444/4074/7332/9766/11958 |

spread <= 10 reached with SE3 or SE4 near its curve floor: 67 QHs

finite & beta>0 (300 QHs): corr(model, beta-14) -0.01; median ratio model/beta-14 0.20; implied mean beta (spread-10)/MW = 0.0544 (median)

## `15b-dr-nrhalf`: 15B curves + DR, price-responsive neighbours k = 1750

### (ii) Step-5 facts: added SE4 MW 0..3000

**2026-12-04 15:45 UTC** — binding at 0: SVK_SNITT_3 (ÖST>VÄST) [PTC] (767.1); 15326_11  65% 420 Namsos-Ogndal + 300 Tunnsjødal-Verdal [CNE] (403.4); FI_PTC_FI_EL_EXPORT [PTC] (213.7); FL6 S5-6 (FT64_Hemsjö) - FL24_S1-2 [CNE] (17.2); FI_PTC_RAC_SE1-FI [PTC] (14.1). dNP_SE4/da (0->200 MW) = 0.96

| added SE4 MW | SE3 | SE4 | spread | NP SE3 | NP SE4 | absorbed (MW) |
|---|---|---|---|---|---|---|
| 0 | 408.75 | 747.76 | 339.01 | -4321 | -1987 |  |
| 200 | 415.00 | 735.48 | 320.48 | -4316 | -1796 | SE1 2; DK2_KO 194 |
| 500 | 425.00 | 709.05 | 284.05 | -4302 | -1520 | SE1 9; NO2 7; SE4_BC 212; DK2_KO 259 |
| 1000 | 450.00 | 611.01 | 161.01 | -4268 | -1096 | SE1 23; NO2 30; SE4_BC 615; SE4_NB 18; DK2_KO 259 |
| 1500 | 372.00 | 447.86 | 75.86 | -4421 | -810 | SE1 3; NO2 50; SE4_BC 615; SE4_NB 150; DK2_KO 259 |
| 2000 | 334.00 | 377.51 | 43.51 | -4622 | -413 | NO2 149; SE4_BC 615; SE4_NB 250; DK2_KO 259 |
| 3000 | 232.93 | 278.03 | 45.10 | -5211 | 410 | SE1 37; NO1 96; NO2 200; SE4_BC 615; SE4_NB 300; DK2_KO 259 |

**2026-11-09 16:15 UTC** — binding at 0: CL3_S7 (ÅKER_4_CT30) [CNE] (1639.4); CL7_S3-4 (GUSTAFS_4_CT72) - CL22_S5-6 [CNE] (790.9); FI_PTC_FI_EL_EXPORT [PTC] (190.9). dNP_SE4/da (0->200 MW) = 0.96

| added SE4 MW | SE3 | SE4 | spread | NP SE3 | NP SE4 | absorbed (MW) |
|---|---|---|---|---|---|---|
| 0 | 434.54 | 682.56 | 248.03 | -4040 | -2026 |  |
| 200 | 450.00 | 670.54 | 220.54 | -4024 | -1834 | SE4_BC 100; DK2_KO 107 |
| 500 | 464.93 | 664.96 | 200.03 | -4006 | -1542 | NO4 1; SE4_BC 300; DK2_KO 217 |
| 1000 | 505.00 | 628.76 | 123.76 | -3950 | -1070 | NO4 3; DK1 50; DK2 50; SE4_BC 395; DK2_KO 547 |
| 1500 | 500.00 | 613.35 | 113.35 | -3956 | -582 | DK1 50; DK2 50; SE4_BC 880; DK2_KO 547 |
| 2000 | 469.74 | 469.74 | 0.00 | -4000 | -265 | DK1 96; DK2 50; SE4_BC 956; SE4_NB 150; DK2_KO 547 |
| 3000 | 332.00 | 332.00 | 0.00 | -4391 | 526 | NO1 100; NO2 150; NO5 50; DK1 96; DK2 50; SE4_BC 956; SE4_NB 250; DK2_KO 547 |

**2026-11-10 07:30 UTC** — binding at 0: 16146_11  65% 420 Klæbu-Surna + 300 Klæbu-Orkdal [CNE] (1363.4); CL3_S7 (ÅKER_4_CT30) [CNE] (919.5); CL7_S3-4 (GUSTAFS_4_CT72) - CL22_S5-6 [CNE] (760.4); SVK_SWEPOL (PL->SE4) [PTC] (608.4); FI_PTC_FI_EL_EXPORT [PTC] (341.5); SVK_SNITT_4 (SE3->SE4) [PTC] (37.0). dNP_SE4/da (0->200 MW) = 0.50

| added SE4 MW | SE3 | SE4 | spread | NP SE3 | NP SE4 | absorbed (MW) |
|---|---|---|---|---|---|---|
| 0 | 384.50 | 597.32 | 212.82 | -4008 | -2051 |  |
| 200 | 384.50 | 515.54 | 131.04 | -4008 | -1952 | DK1 50; DK2 50 |
| 500 | 384.50 | 502.47 | 117.97 | -4008 | -1673 | DK1 50; DK2 50; SE4_BC 231; DK1_DE 50 |
| 1000 | 384.50 | 487.20 | 102.70 | -4008 | -1195 | DK1 50; DK2 100; SE4_BC 340; DK2_KO 319; DK1_DE 50 |
| 1500 | 384.50 | 475.00 | 90.50 | -4008 | -714 | DK1 50; DK2 100; SE4_BC 340; DK2_KO 550; DK1_DE 295 |
| 2000 | 384.50 | 460.08 | 75.58 | -4008 | -233 | DK1 50; DK2 100; SE4_BC 821; DK2_KO 550; DK1_DE 295 |
| 3000 | 320.00 | 320.12 | 0.12 | -4349 | 548 | NO1 50; NO2 100; NO5 6; DK1 50; DK2 100; SE4_BC 955; SE4_NB 150; DK2_KO 550; DK1_DE 295 |

### (iii) Response on random QHs

300 QHs, added [0, 200, 250, 500, 750, 1000, 1250, 1500, 1750, 2000, 2250, 2500, 2750, 3000] MW, one zone at a time (failed solves: 0).

- added SE4: own-price increases 0 of 3900 steps (max 0); cross-price increases 495 steps in 149 QHs (max 27.2, median 0.983 EUR/MWh per grid step)
- added SE3: own-price increases 0 of 3900 steps (max 0); cross-price increases 462 steps in 143 QHs (max 38, median 0.928 EUR/MWh per grid step)
- SE3 change at added SE4 +1000 MW: rises > 1 EUR/MWh in 45 of 300 QHs, falls > 1 in 195; mean -14.0; peak QHs (SE4 > 300 at 0, n=45): mean -10.5, rises > 1 in 10
- SE3 change at added SE4 +2000 MW: rises > 1 EUR/MWh in 31 of 300 QHs, falls > 1 in 243; mean -38.4; peak QHs (SE4 > 300 at 0, n=45): mean -38.9, rises > 1 in 8

- dNP_SE4/da_SE4 at 0->200 MW (15B: observed 0.63–0.81 MW/MW, 0.74 overall): all 300 QHs mean 0.75, p10/50/90 0.37/0.86/0.94; QHs with SE4 > 200 EUR/MWh (168): mean 0.76, median 0.87

| added MW (zone) | SE4 near floor | SE4 <= 0 | SE3 near floor | SE3 <= 0 | SE4 spill > 1 MW |
|---|---|---|---|---|---|
| 500 (SE4) | 10.0% | 10.0% | 6.0% | 6.3% | 0.0% |
| 1000 (SE4) | 14.7% | 15.0% | 9.0% | 9.3% | 0.0% |
| 2000 (SE4) | 21.7% | 23.3% | 16.7% | 17.3% | 4.7% |
| 3000 (SE4) | 33.7% | 35.3% | 24.7% | 26.0% | 7.7% |
| 500 (SE3) | 0.7% | 0.7% | 10.0% | 10.0% | 0.0% |
| 1000 (SE3) | 0.7% | 0.7% | 14.3% | 15.0% | 0.0% |
| 2000 (SE3) | 0.7% | 0.7% | 32.3% | 33.0% | 0.0% |
| 3000 (SE3) | 0.7% | 0.7% | 55.3% | 55.3% | 0.0% |

### (iv) Added SE4 MW needed vs step 5 / step 14 (expensive QHs)

status: ok 300

| quantity | distribution (MW) |
|---|---|
| model_mw_to_se3_plus_1 | n=300 (finite 300), mean 3085, p10/25/50/75/90 254/1006/2754/5137/6494 |
| model_mw_to_spread_10 | n=300 (finite 300), mean 2165, p10/25/50/75/90 107/469/1484/3525/5322 |
| headroom_mw | n=300 (finite 300), mean 814, p10/25/50/75/90 300/300/300/1252/2032 |
| export_headroom_fb_mw | n=300 (finite 300), mean 514, p10/25/50/75/90 0/0/0/952/1732 |
| beta14_to_spread_10_mw | n=300 (finite 300), mean 6272, p10/25/50/75/90 1535/3165/6423/8857/11049 |
| beta14_to_se3_mw | n=300 (finite 300), mean 7181, p10/25/50/75/90 2444/4074/7332/9766/11958 |

spread <= 10 reached with SE3 or SE4 near its curve floor: 68 QHs

finite & beta>0 (300 QHs): corr(model, beta-14) 0.04; median ratio model/beta-14 0.24; implied mean beta (spread-10)/MW = 0.0454 (median)

## `15b-dr-nrx2`: 15B curves + DR, price-responsive neighbours k = 7000

### (ii) Step-5 facts: added SE4 MW 0..3000

**2026-12-04 15:45 UTC** — binding at 0: SVK_SNITT_3 (ÖST>VÄST) [PTC] (764.6); 15326_11  65% 420 Namsos-Ogndal + 300 Tunnsjødal-Verdal [CNE] (604.4); FI_PTC_FI_EL_EXPORT [PTC] (96.2); FL6 S5-6 (FT64_Hemsjö) - FL24_S1-2 [CNE] (15.8); FI_PTC_RAC_SE1-FI [PTC] (11.3). dNP_SE4/da (0->200 MW) = 0.90

| added SE4 MW | SE3 | SE4 | spread | NP SE3 | NP SE4 | absorbed (MW) |
|---|---|---|---|---|---|---|
| 0 | 408.75 | 747.76 | 339.01 | -4321 | -1987 |  |
| 200 | 410.00 | 723.86 | 313.86 | -4320 | -1808 | DK2_KO 150; DK1_DE 29 |
| 500 | 425.00 | 685.00 | 260.00 | -4300 | -1538 | SE2 10; NO2 1; SE4_BC 200; DK2_KO 200; DK1_DE 58 |
| 1000 | 450.00 | 590.00 | 140.00 | -4268 | -1114 | SE1 23; NO2 29; SE4_BC 615; DK2_KO 200; DK1_DE 58 |
| 1500 | 363.00 | 418.88 | 55.88 | -4470 | -854 | NO1 10; NO2 50; SE4_BC 615; SE4_NB 50; DK2_KO 200; DK1_DE 58 |
| 2000 | 310.00 | 334.66 | 24.66 | -4751 | -484 | NO1 50; NO2 98; SE4_BC 615; SE4_NB 50; DK2_KO 200; DK1_DE 58 |
| 3000 | 202.00 | 235.40 | 33.40 | -5409 | 320 | NO1 100; NO2 100; NO4 1; NO5 44; SE4_BC 615; SE4_NB 100; DK2_KO 200; DK1_DE 58 |

**2026-11-09 16:15 UTC** — binding at 0: CL7_S3-4 (GUSTAFS_4_CT72) - CL22_S5-6 [CNE] (1574.3); CL3_S7 (ÅKER_4_CT30) [CNE] (1431.5); FI_PTC_FI_EL_EXPORT [PTC] (220.7); DK1_NL_IMP [PTC] (51.9); AC_Maximum_SE3_SWL [AC] (24.0). dNP_SE4/da (0->200 MW) = 0.92

| added SE4 MW | SE3 | SE4 | spread | NP SE3 | NP SE4 | absorbed (MW) |
|---|---|---|---|---|---|---|
| 0 | 434.54 | 682.56 | 248.03 | -4040 | -2026 |  |
| 200 | 448.51 | 664.21 | 215.70 | -4026 | -1842 | SE4_BC 100; DK2_KO 98 |
| 500 | 465.00 | 639.90 | 174.90 | -4003 | -1562 | NO4 1; SE4_BC 250; DK2_KO 250 |
| 1000 | 490.00 | 593.97 | 103.97 | -3971 | -1098 | DK1 50; SE4_BC 399; DK2_KO 547 |
| 1500 | 504.86 | 544.29 | 39.43 | -3954 | -655 | DK1 50; DK2 46; SE4_BC 762; DK2_KO 547; DK1_CO 50 |
| 2000 | 430.69 | 430.69 | 0.00 | -4045 | -320 | DK1 50; DK2 46; SE4_BC 956; SE4_NB 50; DK2_KO 547; DK1_CO 50 |
| 3000 | 290.00 | 290.00 | 0.00 | -4618 | 445 | NO1 50; NO2 50; NO5 50; DK1 50; DK2 46; SE4_BC 956; SE4_NB 93; DK2_KO 547; DK1_CO 50 |

**2026-11-10 07:30 UTC** — binding at 0: CL7_S3-4 (GUSTAFS_4_CT72) - CL22_S5-6 [CNE] (1323.5); CL3_S7 (ÅKER_4_CT30) [CNE] (1202.8); SVK_SWEPOL (PL->SE4) [PTC] (621.8); FI_PTC_FI_EL_EXPORT [PTC] (285.6); AC_Maximum_SE3_SWL [AC] (20.1). dNP_SE4/da (0->200 MW) = 0.40

| added SE4 MW | SE3 | SE4 | spread | NP SE3 | NP SE4 | absorbed (MW) |
|---|---|---|---|---|---|---|
| 0 | 384.50 | 597.32 | 212.82 | -4008 | -2051 |  |
| 200 | 384.50 | 503.10 | 118.59 | -4008 | -1972 | SE4_BC 50; DK1_DE 30 |
| 500 | 384.50 | 487.96 | 103.46 | -4008 | -1695 | SE4_BC 200; DK2_KO 59; DK1_DE 100 |
| 1000 | 384.50 | 467.24 | 82.74 | -4008 | -1224 | DK2 50; SE4_BC 340; DK2_KO 250; DK1_DE 188 |
| 1500 | 384.50 | 445.00 | 60.50 | -4008 | -757 | DK1 50; DK2 50; SE4_BC 340; DK2_KO 450; DK1_DE 350; DK1_CO 50 |
| 2000 | 384.50 | 397.04 | 12.54 | -4008 | -326 | DK1 50; DK2 50; SE4_BC 727; DK2_KO 450; DK1_DE 392; DK1_CO 50 |
| 3000 | 292.00 | 292.00 | 0.00 | -4503 | 496 | NO2 50; DK1 50; DK2 50; SE4_BC 955; SE4_NB 50; DK2_KO 450; DK1_DE 392; DK1_CO 50 |

### (iii) Response on random QHs

300 QHs, added [0, 200, 250, 500, 750, 1000, 1250, 1500, 1750, 2000, 2250, 2500, 2750, 3000] MW, one zone at a time (failed solves: 0).

- added SE4: own-price increases 0 of 3900 steps (max 0); cross-price increases 292 steps in 103 QHs (max 28.6, median 0.594 EUR/MWh per grid step)
- added SE3: own-price increases 0 of 3900 steps (max 0); cross-price increases 276 steps in 115 QHs (max 22.3, median 0.724 EUR/MWh per grid step)
- SE3 change at added SE4 +1000 MW: rises > 1 EUR/MWh in 24 of 300 QHs, falls > 1 in 240; mean -23.2; peak QHs (SE4 > 300 at 0, n=45): mean -22.6, rises > 1 in 8
- SE3 change at added SE4 +2000 MW: rises > 1 EUR/MWh in 9 of 300 QHs, falls > 1 in 265; mean -54.0; peak QHs (SE4 > 300 at 0, n=45): mean -61.0, rises > 1 in 3

- dNP_SE4/da_SE4 at 0->200 MW (15B: observed 0.63–0.81 MW/MW, 0.74 overall): all 300 QHs mean 0.63, p10/50/90 0.16/0.74/0.87; QHs with SE4 > 200 EUR/MWh (168): mean 0.63, median 0.73

| added MW (zone) | SE4 near floor | SE4 <= 0 | SE3 near floor | SE3 <= 0 | SE4 spill > 1 MW |
|---|---|---|---|---|---|
| 500 (SE4) | 12.3% | 12.3% | 7.3% | 7.7% | 0.0% |
| 1000 (SE4) | 18.0% | 18.3% | 10.7% | 11.0% | 0.0% |
| 2000 (SE4) | 24.7% | 25.3% | 21.0% | 21.3% | 4.7% |
| 3000 (SE4) | 40.7% | 44.0% | 37.7% | 38.0% | 8.3% |
| 500 (SE3) | 0.3% | 0.7% | 10.7% | 11.0% | 0.0% |
| 1000 (SE3) | 0.3% | 0.7% | 19.3% | 19.3% | 0.0% |
| 2000 (SE3) | 0.3% | 0.7% | 51.7% | 51.7% | 0.0% |
| 3000 (SE3) | 0.3% | 0.7% | 77.0% | 77.3% | 0.0% |

### (iv) Added SE4 MW needed vs step 5 / step 14 (expensive QHs)

status: ok 300

| quantity | distribution (MW) |
|---|---|
| model_mw_to_se3_plus_1 | n=300 (finite 300), mean 2490, p10/25/50/75/90 137/596/1885/4043/5742 |
| model_mw_to_spread_10 | n=300 (finite 300), mean 1596, p10/25/50/75/90 68/234/1025/2383/4082 |
| headroom_mw | n=300 (finite 300), mean 814, p10/25/50/75/90 300/300/300/1252/2032 |
| export_headroom_fb_mw | n=300 (finite 300), mean 514, p10/25/50/75/90 0/0/0/952/1732 |
| beta14_to_spread_10_mw | n=300 (finite 300), mean 6272, p10/25/50/75/90 1535/3165/6423/8857/11049 |
| beta14_to_se3_mw | n=300 (finite 300), mean 7181, p10/25/50/75/90 2444/4074/7332/9766/11958 |

spread <= 10 reached with SE3 or SE4 near its curve floor: 62 QHs

finite & beta>0 (300 QHs): corr(model, beta-14) -0.06; median ratio model/beta-14 0.15; implied mean beta (spread-10)/MW = 0.0712 (median)


---

# Round 1 (review-15c-1): responsive neighbours (central = calibration Dp)

## `15b-dr-resp`: 15B + DR, responsive neighbours (resp)

### (i) Baseline, added = 0

QHs: 6116; status: ok 6116; dual source: published 6116

| quantity | error distribution (model − observed) |
|---|---|
| SE3 price (EUR/MWh) | n=6116, mean(signed) 0.1, mean|.| 0.101, p50 0.0636, p90 0.251, p99 0.426, max 0.765  |
| SE4 price (EUR/MWh) | n=6116, mean(signed) 0.118, mean|.| 0.121, p50 0.072, p90 0.3, p99 0.501, max 0.655  |
| NP SE3 (MW) | n=6116, mean(signed) 0.000496, mean|.| 0.000716, p50 2.98e-11, p90 1.32e-10, p99 1.58e-10, max 2.84  |
| NP SE4 (MW) | n=6116, mean(signed) -0.000496, mean|.| 0.000715, p50 2.18e-11, p90 7.38e-11, p99 2e-10, max 2.84  |
| hub NP SE4_BC (MW) | n=6116, mean(signed) 8.52e-12, mean|.| 2.78e-11, p50 0, p90 4.18e-11, p99 5.91e-10, max 2.02e-09  |
| hub NP SE4_NB (MW) | n=6116, mean(signed) -4.2e-13, mean|.| 5.02e-13, p50 0, p90 0, p99 2.84e-11, max 5.73e-11  |
| hub NP SE4_SP (MW) | n=6116, mean(signed) 0, mean|.| 0, p50 0, p90 0, p99 0, max 0  |
| hub NP SE3_SWL (MW) | n=6116, mean(signed) -1.47e-12, mean|.| 4.46e-12, p50 0, p90 0, p99 1.19e-10, max 1.14e-09  |
| hub NP SE3_KS (MW) | n=6116, mean(signed) 0, mean|.| 0, p50 0, p90 0, p99 0, max 0  |
| hub NP SE3_FS (MW) | n=6116, mean(signed) -6.44e-12, mean|.| 7.61e-12, p50 0, p90 2.72e-11, p99 1.06e-10, max 9.35e-10  |
| hub NP DK2_KO (MW) | n=6116, mean(signed) -6.26e-12, mean|.| 2.25e-11, p50 0, p90 2.01e-11, p99 5.79e-10, max 2.07e-09  |
| sum abs(absorbed), all absorbers + external hubs (MW) | n=6116, mean(signed) 1.07e-07, mean|.| 1.07e-07, p50 3.16e-11, p90 2.94e-10, p99 1.39e-09, max 0.000656  |

- QHs with abs price error > 0.01 / 1 / 5 EUR/MWh: 6078 / 0 / 0; with any absorber/external moved > 1 MW: 0
- dual fit stage 1 (SE3+SE4 residual) > 1e-3: 0; max abs(mu - mu_published): n=6116, mean(signed) 0.0354, mean|.| 0.0354, p50 0.0102, p90 0.0544, p99 0.467, max 15.9 EUR/MWh
- dual: max other-Nordic price residual n=6116, mean(signed) 0.462, mean|.| 0.462, p50 0.00901, p90 0.738, p99 10.1, max 26.2 EUR/MWh
- dual: max internal-HVDC KKT violation (ATC-line rent / ramping; closes that direction) n=6116, mean(signed) 631, mean|.| 631, p50 65, p90 1.56e+03, p99 1.7e+03, max 1.7e+03 EUR/MWh
- HVDC/external gates per QH: closed mean 2.51 (QHs with any closure 6054), wedged mean 10.24; QHs with an FB row dual > 1e4: 0
- runtime per QH (prepare + solve + 4 price solves): mean 0.155 s, p90 0.195 s

Worst 15 QHs by max abs price error:

| ts_utc | p_obs SE3/SE4 | model SE3/SE4 | range SE3 | range SE4 | NP err SE3/SE4 | dual | binding at NP0 (mu) |
|---|---|---|---|---|---|---|---|
| 2026-10-27 19:00 | 0.01/92.50 | -0.76/92.58 | [-1.89, 0.38] | [92.16, 93.01] | 0.0/-0.0 | published | AC_Minimum_SE3_SWL (1630.8); DK1_NL_EXP (1551.9); FL1_S5 (HAGESKRUV_4_FT14) (706.2); AC_Minimum_SE4_NB (116.7) |
| 2026-10-31 21:15 | 132.70/252.01 | 132.85/252.67 | [132.70, 133.00] | [252.00, 253.33] | 0.0/0.0 | published | AC_Minimum_SE3_SWL (1464.3); SVK_SNITT_3 (SE3) (192.8); FI_PTC_FI_EL_EXPORT (127.9); FL1_S5 (HAGESKRUV_4_FT14) (121.6) |
| 2026-10-21 21:45 | 25.55/90.01 | 25.77/90.67 | [25.55, 26.00] | [90.00, 91.33] | 0.0/0.0 | published | AC_Minimum_SE3_SWL (1621.8); FL1_S5 (HAGESKRUV_4_FT14) (257.9); FL8_S2-4 (HALL_4_FT81) (131.8); L12697_103.270.443  100% 420 Klæbu-Surna + 420 Borgvik-Hasle + 420 Loviseholm-Halden (88.2) |
| 2026-10-15 02:00 | 54.38/152.02 | 54.67/152.67 | [54.38, 54.96] | [152.00, 153.33] | 0.0/0.0 | published | AC_Minimum_SE3_SWL (1534.9); FL8_S2-4 (HALL_4_FT81) (569.6); FI_PTC_FI_EL_EXPORT (163.7); L12697_103.270.443  100% 420 Klæbu-Surna + 420 Borgvik-Hasle + 420 Loviseholm-Halden (41.9) |
| 2026-11-22 03:45 | 52.06/80.01 | 52.50/80.65 | [52.03, 52.97] | [80.00, 81.30] | 0.0/0.0 | published | CL1 S4 (CT13_Kättbo) - CL26_S4-6 (439.2); RL6 S4 (CT34_Hamra) - HEDENL_A400_S2+FL8_S2-4+CL3_S7 (192.8); DK2_SV_IMP (99.8); 15351_11  55% S Kvilldal 420 En1 X (Side 2) + 420 Loviseholm-Halden + 420 Borgvik-Hasle (75.0) |
| 2026-10-17 03:30 | 62.42/144.03 | 62.71/144.67 | [62.42, 63.00] | [144.00, 145.33] | 0.0/-0.0 | published | AC_Minimum_SE3_SWL (1543.0); FL8_S2-4 (HALL_4_FT81) (503.7); FI_PTC_FI_EL_EXPORT (97.6); L12697_103.270.443  100% 420 Klæbu-Surna + 420 Borgvik-Hasle + 420 Loviseholm-Halden (50.8) |
| 2026-10-14 05:45 | 81.22/158.04 | 81.53/158.67 | [81.22, 81.84] | [158.00, 159.33] | 0.0/0.0 | published | AC_Minimum_SE3_SWL (1547.3); FL8_S2-4 (HALL_4_FT81) (291.6); FL1_S5 (HAGESKRUV_4_FT14) (215.4); ACLineSegment ENDK DK1 E_EDR-KAE 1  F Terminal : F (136.7) |
| 2026-10-29 17:30 | 199.17/441.02 | 199.55/441.65 | [199.17, 199.93] | [441.02, 442.27] | -0.0/0.0 | published | AC_Minimum_SE3_SWL (1307.8); DK1_NL_EXP (1231.3); FL5_S3-4 (TIMMERSDALA_4_FT52) - CL26_S8+ZL3_S1+ZL8_S1+OL6_S3 (357.9); SVK_SNITT_3 (SE3) (294.3) |
| 2026-10-17 01:45 | 61.43/142.02 | 61.66/142.64 | [61.43, 61.89] | [142.00, 143.29] | 0.0/0.0 | published | AC_Minimum_SE3_SWL (1545.3); FL8_S2-4 (HALL_4_FT81) (507.7); FI_PTC_FI_EL_EXPORT (110.1); L12697_103.270.443  100% 420 Klæbu-Surna + 420 Borgvik-Hasle + 420 Loviseholm-Halden (53.3) |
| 2026-10-29 16:15 | 206.76/521.08 | 206.88/521.70 | [206.76, 207.00] | [521.07, 522.33] | 0.0/0.0 | published | AC_Minimum_SE3_SWL (1239.9); DK1_NL_EXP (1121.7); FL1_S5 (HAGESKRUV_4_FT14) (637.2); CL26_S8 (SKOGSSÄTER_4_CT16) (378.5) |
| 2026-10-21 07:15 | 80.12/204.02 | 80.55/204.64 | [80.10, 81.00] | [204.00, 205.28] | 0.0/0.0 | published | AC_Minimum_SE3_SWL (1540.0); FL1_S5 (HAGESKRUV_4_FT14) (431.2); FL5_S3-4 (TIMMERSDALA_4_FT52) - CL26_S8+ZL3_S1+ZL8_S1+OL6_S3 (277.9); L16778_11  100% 420 Halden-Hasle + 100% 420 Borgvik-Hasle + 420 Klæbu-Surna (117.2) |
| 2026-11-15 08:15 | 42.05/68.02 | 42.36/68.63 | [42.02, 42.71] | [68.00, 69.27] | -0.0/0.0 | published | 13427_11  40% 420 Hasle-Langerud + Hasle    T6 Transformator P (92.5); 15351_11  55% S Ertsmyra 420 Pol1 X (Side 2) + 55% S Ertsmyra 420 Pol2 X (Side 2) + 420 Loviseholm-Halden + 420 Borgvik-Hasle (74.6); SVK_SNITT_3 (ÖST>VÄST) (65.2); L13461_11  55% 420 Nea-Klæbu + 420 Namsos-Ogndal + 300 Tunnsjødal-Verdal (54.9) |
| 2026-10-21 20:30 | 70.79/150.02 | 70.89/150.63 | [70.79, 71.00] | [150.00, 151.26] | 0.0/0.0 | published | AC_Minimum_SE3_SWL (1592.3); RL6_S2 (HALLSBERG_2_OT12) - FL5_S1-2 (1489.3); FL1_S5 (HAGESKRUV_4_FT14) (308.0); 15326_103  70% 420 Namsos-Ogndal + 300 Tunnsjødal-Verdal (67.8) |
| 2026-11-21 16:45 | 112.02/176.08 | 112.21/176.68 | [112.00, 112.42] | [176.03, 177.33] | 0.0/-0.0 | published | CL1 S4 (CT13_Kättbo) - CL26_S4-6 (531.9); SVK_SNITT_3 (ÖST>VÄST) (88.9); DK1_NL_EXP (44.7); DK2_SV_IMP (34.0) |
| 2026-10-22 20:30 | 98.39/190.02 | 98.70/190.61 | [98.39, 99.00] | [190.00, 191.23] | 0.0/0.0 | published | AC_Minimum_SE3_SWL (1533.8); RL6_S2 (HALLSBERG_2_OT12) - FL5_S1-2 (888.8); FL1_S5 (HAGESKRUV_4_FT14) (251.5); CL7_S3-4 (GUSTAFS_4_CT72) - CL26_S4-6 (195.3) |

### (ii) Step-5 facts: added SE4 MW 0..3000

**2026-12-04 15:45 UTC** — binding at 0: SVK_SNITT_3 (ÖST>VÄST) [PTC] (771.1); 15326_11  65% 420 Namsos-Ogndal + 300 Tunnsjødal-Verdal [CNE] (295.7); FI_PTC_FI_EL_EXPORT [PTC] (250.9); AC_Minimum_NO2_NK [AC] (104.8); CL7 S1-2 (CT172_Tovåsen) [CNE] (57.8); FI_PTC_RAC_SE1-FI [PTC] (24.4); FL6 S5-6 (FT64_Hemsjö) - FL24_S1-2 [CNE] (20.3); DK1_NL_IMP [PTC] (14.4). dNP_SE4/da (0->200 MW) = 0.98

| added SE4 MW | SE3 | SE4 | spread | NP SE3 | NP SE4 | absorbed (MW) |
|---|---|---|---|---|---|---|
| 0 | 407.61 | 745.80 | 338.19 | -4321 | -1987 |  |
| 200 | 404.56 | 743.06 | 338.50 | -4331 | -1792 | SE1 100; SE2 -22; NO1 39; NO2 50; NO3 -150; NO4 -40; DK2 100; DK2_KO 4; NO2_ND 103 |
| 500 | 395.21 | 721.71 | 326.50 | -4339 | -1508 | SE1 100; SE2 -137; NO1 50; NO2 38; NO4 3; DK2 150; SE4_BC 97; DK2_KO 109; NO2_ND 52 |
| 1000 | 395.04 | 721.07 | 326.03 | -4339 | -1008 | SE1 100; SE2 -150; NO1 50; NO2 50; NO4 9; DK1 50; DK2 150; SE4_BC 543; DK2_KO 109; DK1_DE -50; NO2_ND 101 |
| 1500 | 367.82 | 645.67 | 277.86 | -4447 | -568 | SE1 -250; SE2 -264; NO1 50; NO2 50; NO3 417; NO4 211; NO5 50; FI -5; DK1 50; DK2 150; SE4_BC 615; SE4_NB 64; DK2_KO 109; DK1_DE -50; NO2_ND 96 |
| 2000 | 358.53 | 621.41 | 262.88 | -4493 | -88 | SE1 -300; SE2 -238; NO1 88; NO2 100; NO3 381; NO4 219; NO5 50; FI -5; DK1 50; DK2 150; SE4_BC 615; SE4_NB 454; DK2_KO 109; DK1_DE -50; NO2_ND 104 |
| 3000 | 340.97 | 575.83 | 234.85 | -4589 | 876 | SE1 -350; SE2 -134; NO1 150; NO2 212; NO3 293; NO4 228; NO5 100; FI -100; DK1 50; DK2 159; SE4_BC 615; SE4_NB 1219; DK2_KO 100; DK1_DE -50; NO2_ND 104 |

**2026-11-09 16:15 UTC** — binding at 0: CL7_S3-4 (GUSTAFS_4_CT72) - CL22_S5-6 [CNE] (1517.6); CL3_S7 (ÅKER_4_CT30) [CNE] (1410.0); FI_PTC_FI_EL_EXPORT [PTC] (385.9); AC_Maximum_SE4_NB [AC] (107.5); L13704_183  70% 420 Namsos-Ogndal + 300 Tunnsjødal-Verdal [CNE] (84.7); DK1_NL_IMP [PTC] (47.0); AC_Maximum_SE3_SWL [AC] (22.6). dNP_SE4/da (0->200 MW) = 0.98

| added SE4 MW | SE3 | SE4 | spread | NP SE3 | NP SE4 | absorbed (MW) |
|---|---|---|---|---|---|---|
| 0 | 434.11 | 680.40 | 246.28 | -4040 | -2026 |  |
| 200 | 433.86 | 680.00 | 246.14 | -4045 | -1830 | SE2 -50; NO2 31; NO4 7; DK2_KO 150; NO2_ND 52 |
| 500 | 433.71 | 679.70 | 245.99 | -4045 | -1530 | SE1 -50; SE2 -50; NO1 50; NO2 50; NO3 -40; NO4 34; NO5 50; FI -50; DK2 50; DK2_KO 300; NO2_ND 146 |
| 1000 | 433.22 | 678.74 | 245.52 | -4045 | -1030 | SE1 -100; SE2 -115; NO1 100; NO2 100; NO3 -72; NO4 72; NO5 100; FI -100; DK2 50; DK2_KO 645; NO2_ND 310 |
| 1500 | 429.55 | 672.86 | 243.31 | -4052 | -534 | SE1 -100; SE2 -200; NO1 50; NO2 213; NO3 -166; NO4 88; NO5 100; FI -139; DK2 69; SE4_BC 267; DK2_KO 626; NO2_ND 671 |
| 2000 | 408.55 | 640.12 | 231.57 | -4078 | -58 | SE1 -94; SE2 -300; NO1 -377; NO2 693; NO3 -136; NO4 84; NO5 100; FI -100; DK2 100; SE4_BC 642; DK2_KO 595; NO2_ND 723 |
| 3000 | 362.67 | 572.39 | 209.72 | -4226 | 886 | SE1 -73; SE2 -900; NO1 -300; NO2 619; NO3 -151; NO4 522; NO5 438; FI -100; DK2 150; SE4_BC 956; SE4_NB 298; DK2_KO 545; NO2_ND 723 |

**2026-11-10 07:30 UTC** — binding at 0: CL7_S3-4 (GUSTAFS_4_CT72) - CL22_S5-6 [CNE] (1294.9); CL3_S7 (ÅKER_4_CT30) [CNE] (1211.2); SVK_SWEPOL (PL->SE4) [PTC] (621.5); FI_PTC_FI_EL_EXPORT [PTC] (460.7); PowerTransformer ENDK DK1 ASR KT51  1 Terminal : P [CNE] (410.8); AC_Maximum_SE4_NB [AC] (160.3); L13704_183  70% 420 Namsos-Ogndal + 300 Tunnsjødal-Verdal [CNE] (85.2); 16146_11  65% 420 Klæbu-Surna + 300 Klæbu-Orkdal [CNE] (24.1); DK1_NL_IMP [PTC] (21.6); AC_Maximum_SE3_SWL [AC] (19.0); AC_Minimum_NO2_NK [AC] (0.1). dNP_SE4/da (0->200 MW) = 0.98

| added SE4 MW | SE3 | SE4 | spread | NP SE3 | NP SE4 | absorbed (MW) |
|---|---|---|---|---|---|---|
| 0 | 384.06 | 594.96 | 210.90 | -4008 | -2051 |  |
| 200 | 382.84 | 593.01 | 210.17 | -4018 | -1855 | SE1 -11; NO2 51; NO3 -151; NO4 -11; NO5 50; DK2 50; NO2_ND 207 |
| 500 | 381.15 | 590.34 | 209.19 | -4025 | -1555 | SE1 -27; NO2 150; NO3 -335; NO4 -23; NO5 73; DK1 50; DK2 153; DK1_DE -27; NO2_ND 465 |
| 1000 | 375.22 | 581.12 | 205.90 | -4057 | -1063 | SE1 -50; NO1 -219; NO2 250; NO3 -316; NO4 -13; FI -44; DK1 200; DK2 533; DK1_DE -109; NO2_ND 707 |
| 1500 | 355.00 | 549.42 | 194.42 | -4165 | -605 | SE1 -81; NO1 -505; NO2 382; NO3 -297; NO4 -3; NO5 172; FI -100; DK1 219; DK2 900; DK1_DE -119; NO2_ND 723 |
| 2000 | 331.99 | 512.95 | 180.96 | -4290 | -158 | SE1 -200; SE2 -200; NO1 -450; NO2 344; NO3 -306; NO4 300; NO5 340; FI -201; DK1 219; DK2 900; SE4_BC 263; DK1_DE -119; NO2_ND 723 |
| 3000 | 293.55 | 460.00 | 166.45 | -4492 | 764 | SE1 -350; SE2 -350; NO1 -389; NO2 350; NO3 -315; NO4 618; NO5 500; FI -370; DK1 219; DK2 900; SE4_BC 955; DK1_DE -119; NO2_ND 684 |

### (iii) Response on random QHs

300 QHs, added [0, 200, 250, 500, 750, 1000, 1250, 1500, 1750, 2000, 2250, 2500, 2750, 3000] MW, one zone at a time (failed solves: 0).

- added SE4: own-price increases 0 of 3900 steps (max 0); cross-price increases 136 steps in 57 QHs (max 11.1, median 0.419 EUR/MWh per grid step)
- added SE3: own-price increases 0 of 3900 steps (max 0); cross-price increases 301 steps in 128 QHs (max 21.6, median 0.185 EUR/MWh per grid step)
- SE3 change at added SE4 +1000 MW: rises > 1 EUR/MWh in 6 of 300 QHs, falls > 1 in 243; mean -6.2; peak QHs (SE4 > 300 at 0, n=45): mean -7.7, rises > 1 in 0
- SE3 change at added SE4 +2000 MW: rises > 1 EUR/MWh in 7 of 300 QHs, falls > 1 in 278; mean -19.5; peak QHs (SE4 > 300 at 0, n=45): mean -19.4, rises > 1 in 0

- dNP_SE4/da_SE4 at 0->200 MW (15B: observed 0.63–0.81 MW/MW, 0.74 overall): all 300 QHs mean 0.98, p10/50/90 0.96/0.99/1.00; QHs with SE4 > 200 EUR/MWh (168): mean 0.98, median 0.98

- QHs x steps with an FB row dual > 1e4: 0 of 8400
| added MW (zone) | SE4 near floor | SE4 <= 0 | SE3 near floor | SE3 <= 0 | SE4 spill > 1 MW | added wind curtailed > 1 MW (share; mean MW) |
|---|---|---|---|---|---|---|
| 500 (SE4) | 0.0% | 0.3% | 0.7% | 2.0% | 0.0% | 0.0%; 0 |
| 1000 (SE4) | 0.7% | 1.3% | 2.0% | 3.0% | 0.0% | 0.7%; 2 |
| 2000 (SE4) | 2.0% | 3.0% | 1.7% | 3.7% | 0.0% | 1.3%; 12 |
| 3000 (SE4) | 6.0% | 7.7% | 2.0% | 4.3% | 0.0% | 3.0%; 34 |
| 500 (SE3) | 0.0% | 0.3% | 2.0% | 2.7% | 0.0% | 0.0%; 0 |
| 1000 (SE3) | 0.3% | 1.0% | 2.7% | 4.7% | 0.0% | 0.0%; 0 |
| 2000 (SE3) | 1.0% | 2.0% | 6.3% | 8.0% | 0.0% | 1.0%; 6 |
| 3000 (SE3) | 1.0% | 2.3% | 9.7% | 10.7% | 0.0% | 2.3%; 22 |

### (iv) Added SE4 MW needed vs step 5 / step 14 (expensive QHs)

status: ok 300

| quantity | distribution (MW) |
|---|---|
| model_mw_to_se3_plus_1 | n=300 (finite 300), mean 3772, p10/25/50/75/90 1660/2568/3740/4775/5928 |
| model_mw_to_spread_10 | n=300 (finite 300), mean 3273, p10/25/50/75/90 1309/2070/3281/4316/5322 |
| headroom_mw | n=300 (finite 300), mean 814, p10/25/50/75/90 300/300/300/1252/2032 |
| export_headroom_fb_mw | n=300 (finite 300), mean 514, p10/25/50/75/90 0/0/0/952/1732 |
| beta14_to_spread_10_mw | n=300 (finite 300), mean 6272, p10/25/50/75/90 1535/3165/6423/8857/11049 |
| beta14_to_se3_mw | n=300 (finite 300), mean 7181, p10/25/50/75/90 2444/4074/7332/9766/11958 |

spread <= 10 reached with SE3 or SE4 near its curve floor: 2 QHs

finite & beta>0 (300 QHs): corr(model, beta-14) 0.21; median ratio model/beta-14 0.51; implied mean beta (spread-10)/MW = 0.0216 (median)

## `15b-dr-resp-e0.5`: 15B + DR, responsive neighbours (resp-e0.5)

### (ii) Step-5 facts: added SE4 MW 0..3000

**2026-12-04 15:45 UTC** — binding at 0: SVK_SNITT_3 (ÖST>VÄST) [PTC] (771.1); 15326_11  65% 420 Namsos-Ogndal + 300 Tunnsjødal-Verdal [CNE] (294.8); FI_PTC_FI_EL_EXPORT [PTC] (249.0); CL7 S1-2 (CT172_Tovåsen) [CNE] (56.5); FI_PTC_RAC_SE1-FI [PTC] (24.4); FL6 S5-6 (FT64_Hemsjö) - FL24_S1-2 [CNE] (20.3); DK1_NL_IMP [PTC] (14.4). dNP_SE4/da (0->200 MW) = 0.98

| added SE4 MW | SE3 | SE4 | spread | NP SE3 | NP SE4 | absorbed (MW) |
|---|---|---|---|---|---|---|
| 0 | 407.72 | 745.81 | 338.09 | -4321 | -1987 |  |
| 200 | 404.35 | 742.80 | 338.44 | -4331 | -1792 | SE1 50; NO2 50; NO3 -100; NO4 -24; DK2 50; DK2_KO 85; NO2_ND 74 |
| 500 | 395.02 | 721.10 | 326.07 | -4339 | -1508 | SE1 50; SE2 -95; NO1 38; NO2 50; NO4 12; DK2 100; SE4_BC 96; DK2_KO 159; NO2_ND 52 |
| 1000 | 394.65 | 719.81 | 325.16 | -4339 | -1012 | SE1 39; SE2 -100; NO1 50; NO2 50; NO4 20; DK1 50; DK2 100; SE4_BC 539; DK2_KO 159; DK1_DE -50; NO2_ND 101 |
| 1500 | 367.10 | 641.30 | 274.21 | -4447 | -572 | SE1 -204; SE2 -300; NO1 50; NO2 50; NO3 407; NO4 202; NO5 100; FI -5; DK1 50; DK2 100; SE4_BC 615; SE4_NB 62; DK2_KO 159; DK1_DE -50; NO2_ND 53 |
| 2000 | 351.07 | 598.85 | 247.79 | -4532 | -108 | SE1 -300; SE2 -255; NO1 100; NO2 50; NO3 380; NO4 219; NO5 77; FI -5; DK1 50; DK2 100; SE4_BC 615; SE4_NB 425; DK2_KO 159; DK1_DE -50; NO2_ND 104 |
| 3000 | 322.02 | 526.04 | 204.02 | -4684 | 807 | SE1 -150; SE2 32; NO1 150; NO2 170; NO3 450; NO4 306; NO5 150; FI -661; DK1 50; DK2 100; SE4_BC 615; SE4_NB 1006; DK2_KO 159; DK1_DE -50; NO2_ND 104 |

**2026-11-09 16:15 UTC** — binding at 0: CL7_S3-4 (GUSTAFS_4_CT72) - CL22_S5-6 [CNE] (1517.2); CL3_S7 (ÅKER_4_CT30) [CNE] (1409.9); FI_PTC_FI_EL_EXPORT [PTC] (384.1); L13704_183  70% 420 Namsos-Ogndal + 300 Tunnsjødal-Verdal [CNE] (85.3); DK1_NL_IMP [PTC] (47.0); AC_Maximum_SE3_SWL [AC] (22.6). dNP_SE4/da (0->200 MW) = 0.98

| added SE4 MW | SE3 | SE4 | spread | NP SE3 | NP SE4 | absorbed (MW) |
|---|---|---|---|---|---|---|
| 0 | 434.16 | 680.40 | 246.24 | -4040 | -2026 |  |
| 200 | 433.65 | 679.61 | 245.96 | -4045 | -1830 | SE2 -50; NO2 31; NO4 7; DK2_KO 150; NO2_ND 52 |
| 500 | 433.35 | 679.02 | 245.67 | -4045 | -1530 | SE1 -50; SE2 -50; NO1 50; NO2 50; NO3 -40; NO4 34; NO5 50; FI -50; DK2 50; DK2_KO 300; NO2_ND 146 |
| 1000 | 432.36 | 677.09 | 244.73 | -4045 | -1030 | SE1 -100; SE2 -115; NO1 100; NO2 100; NO3 -72; NO4 72; NO5 100; FI -100; DK2 50; DK2_KO 645; NO2_ND 310 |
| 1500 | 428.62 | 670.95 | 242.33 | -4052 | -534 | SE1 -100; SE2 -200; NO1 100; NO2 200; NO3 -170; NO4 86; NO5 146; FI -128; DK2 85; SE4_BC 283; DK2_KO 610; NO2_ND 568 |
| 2000 | 407.31 | 637.59 | 230.29 | -4078 | -62 | SE1 -100; SE2 -271; NO1 -183; NO2 450; NO3 -150; NO4 83; NO5 100; FI -100; DK1 50; DK2 100; SE4_BC 678; DK2_KO 595; DK1_DE -50; NO2_ND 723 |
| 3000 | 352.37 | 555.13 | 202.75 | -4279 | 864 | SE1 -176; SE2 -750; NO1 -198; NO2 647; NO3 -155; NO4 553; NO5 300; FI -200; DK1 50; DK2 144; SE4_BC 956; SE4_NB 256; DK2_KO 551; DK1_DE -50; NO2_ND 723 |

**2026-11-10 07:30 UTC** — binding at 0: CL7_S3-4 (GUSTAFS_4_CT72) - CL22_S5-6 [CNE] (1294.3); CL3_S7 (ÅKER_4_CT30) [CNE] (1210.7); SVK_SWEPOL (PL->SE4) [PTC] (621.4); FI_PTC_FI_EL_EXPORT [PTC] (458.7); PowerTransformer ENDK DK1 ASR KT51  1 Terminal : P [CNE] (410.8); L13704_183  70% 420 Namsos-Ogndal + 300 Tunnsjødal-Verdal [CNE] (85.0); 16146_11  65% 420 Klæbu-Surna + 300 Klæbu-Orkdal [CNE] (25.0); DK1_NL_IMP [PTC] (21.5); AC_Maximum_SE3_SWL [AC] (19.0). dNP_SE4/da (0->200 MW) = 0.98

| added SE4 MW | SE3 | SE4 | spread | NP SE3 | NP SE4 | absorbed (MW) |
|---|---|---|---|---|---|---|
| 0 | 384.11 | 594.98 | 210.88 | -4008 | -2051 |  |
| 200 | 382.00 | 591.59 | 209.59 | -4020 | -1855 | SE1 -11; NO2 50; NO3 -150; NO4 -11; NO5 50; DK2 50; NO2_ND 206 |
| 500 | 379.41 | 587.53 | 208.11 | -4036 | -1559 | SE1 -26; NO1 13; NO2 150; NO3 -335; NO4 -24; NO5 100; DK1 50; DK2 150; DK1_DE -27; NO2_ND 413 |
| 1000 | 368.17 | 569.87 | 201.70 | -4093 | -1076 | SE1 -50; SE2 -3; NO1 -200; NO2 250; NO3 -318; NO4 -14; FI -50; DK1 200; DK2 499; DK1_DE -109; NO2_ND 686 |
| 1500 | 352.00 | 544.52 | 192.52 | -4179 | -613 | SE1 -50; SE2 -50; NO1 -389; NO2 319; NO3 -304; NO4 -16; NO5 100; FI -63; DK1 219; DK2 900; DK1_DE -119; NO2_ND 723 |
| 2000 | 331.97 | 512.54 | 180.58 | -4290 | -158 | SE1 -150; SE2 -150; NO1 -365; NO2 385; NO3 -308; NO4 200; NO5 151; FI -175; DK1 219; DK2 900; SE4_BC 303; DK1_DE -119; NO2_ND 723 |
| 3000 | 294.00 | 456.86 | 162.86 | -4490 | 760 | SE1 -300; SE2 -420; NO1 -225; NO2 350; NO3 -324; NO4 623; NO5 300; FI -350; DK1 250; DK2 885; SE4_BC 955; DK1_DE -136; NO2_ND 723 |

### (iii) Response on random QHs

300 QHs, added [0, 200, 250, 500, 750, 1000, 1250, 1500, 1750, 2000, 2250, 2500, 2750, 3000] MW, one zone at a time (failed solves: 0).

- added SE4: own-price increases 0 of 3900 steps (max 0); cross-price increases 134 steps in 53 QHs (max 10.1, median 0.593 EUR/MWh per grid step)
- added SE3: own-price increases 1 of 3900 steps (max 1.28e-06); cross-price increases 312 steps in 135 QHs (max 21.3, median 0.18 EUR/MWh per grid step)
- SE3 change at added SE4 +1000 MW: rises > 1 EUR/MWh in 8 of 300 QHs, falls > 1 in 273; mean -8.4; peak QHs (SE4 > 300 at 0, n=45): mean -11.4, rises > 1 in 0
- SE3 change at added SE4 +2000 MW: rises > 1 EUR/MWh in 7 of 300 QHs, falls > 1 in 281; mean -23.5; peak QHs (SE4 > 300 at 0, n=45): mean -26.7, rises > 1 in 0

- dNP_SE4/da_SE4 at 0->200 MW (15B: observed 0.63–0.81 MW/MW, 0.74 overall): all 300 QHs mean 0.97, p10/50/90 0.95/0.98/0.99; QHs with SE4 > 200 EUR/MWh (168): mean 0.97, median 0.98

- QHs x steps with an FB row dual > 1e4: 0 of 8400
| added MW (zone) | SE4 near floor | SE4 <= 0 | SE3 near floor | SE3 <= 0 | SE4 spill > 1 MW | added wind curtailed > 1 MW (share; mean MW) |
|---|---|---|---|---|---|---|
| 500 (SE4) | 0.7% | 1.3% | 1.3% | 2.7% | 0.0% | 0.0%; 0 |
| 1000 (SE4) | 0.7% | 2.0% | 2.7% | 3.7% | 0.0% | 0.0%; 0 |
| 2000 (SE4) | 2.0% | 4.0% | 3.3% | 5.3% | 0.0% | 1.0%; 3 |
| 3000 (SE4) | 7.0% | 8.7% | 2.7% | 5.3% | 0.0% | 2.3%; 20 |
| 500 (SE3) | 0.0% | 0.7% | 2.7% | 3.7% | 0.0% | 0.7%; 3 |
| 1000 (SE3) | 0.7% | 2.0% | 4.7% | 6.0% | 0.0% | 1.0%; 7 |
| 2000 (SE3) | 0.7% | 2.3% | 8.7% | 9.0% | 0.0% | 2.7%; 26 |
| 3000 (SE3) | 0.7% | 2.3% | 11.7% | 12.0% | 0.0% | 3.3%; 57 |

### (iv) Added SE4 MW needed vs step 5 / step 14 (expensive QHs)

status: ok 300

| quantity | distribution (MW) |
|---|---|
| model_mw_to_se3_plus_1 | n=300 (finite 300), mean 3624, p10/25/50/75/90 1455/2383/3662/4668/5918 |
| model_mw_to_spread_10 | n=300 (finite 300), mean 3135, p10/25/50/75/90 1270/1865/3154/4219/5195 |
| headroom_mw | n=300 (finite 300), mean 814, p10/25/50/75/90 300/300/300/1252/2032 |
| export_headroom_fb_mw | n=300 (finite 300), mean 514, p10/25/50/75/90 0/0/0/952/1732 |
| beta14_to_spread_10_mw | n=300 (finite 300), mean 6272, p10/25/50/75/90 1535/3165/6423/8857/11049 |
| beta14_to_se3_mw | n=300 (finite 300), mean 7181, p10/25/50/75/90 2444/4074/7332/9766/11958 |

spread <= 10 reached with SE3 or SE4 near its curve floor: 1 QHs

finite & beta>0 (300 QHs): corr(model, beta-14) 0.23; median ratio model/beta-14 0.49; implied mean beta (spread-10)/MW = 0.0226 (median)

## `15b-dr-resp-e2`: 15B + DR, responsive neighbours (resp-e2)

### (ii) Step-5 facts: added SE4 MW 0..3000

**2026-12-04 15:45 UTC** — binding at 0: SVK_SNITT_3 (ÖST>VÄST) [PTC] (771.2); 15326_11  65% 420 Namsos-Ogndal + 300 Tunnsjødal-Verdal [CNE] (295.6); FI_PTC_FI_EL_EXPORT [PTC] (251.9); CL7 S1-2 (CT172_Tovåsen) [CNE] (56.2); FI_PTC_RAC_SE1-FI [PTC] (24.2); FL6 S5-6 (FT64_Hemsjö) - FL24_S1-2 [CNE] (20.3); DK1_NL_IMP [PTC] (14.3). dNP_SE4/da (0->200 MW) = 0.98

| added SE4 MW | SE3 | SE4 | spread | NP SE3 | NP SE4 | absorbed (MW) |
|---|---|---|---|---|---|---|
| 0 | 407.56 | 745.80 | 338.25 | -4321 | -1987 |  |
| 200 | 405.82 | 744.25 | 338.43 | -4324 | -1792 | SE1 100; SE2 -17; NO1 33; NO2 50; NO3 -150; NO4 -40; DK2 111; NO2_ND 104 |
| 500 | 395.31 | 722.02 | 326.71 | -4339 | -1508 | SE1 200; SE2 -223; NO1 50; NO4 -13; NO5 40; DK2 250; SE4_BC 98; DK2_KO 9; NO2_ND 52 |
| 1000 | 395.22 | 721.70 | 326.48 | -4339 | -1008 | SE1 200; SE2 -250; NO1 50; NO2 45; NO3 16; NO4 -2; NO5 50; DK1 50; DK2 250; SE4_BC 542; DK2_KO 9; DK1_DE -50; NO2_ND 52 |
| 1500 | 368.13 | 647.83 | 279.70 | -4440 | -568 | SE1 -265; SE2 -250; NO1 50; NO2 86; NO3 427; NO4 214; FI -5; DK1 50; DK2 259; SE4_BC 615; SE4_NB 66; DK1_DE -50; NO2_ND 104 |
| 2000 | 363.49 | 635.69 | 272.20 | -4468 | -76 | SE1 -300; SE2 -228; NO1 100; NO2 142; NO3 386; NO4 219; FI -5; DK1 50; DK2 259; SE4_BC 615; SE4_NB 472; DK1_DE -50; NO2_ND 104 |
| 3000 | 354.21 | 611.40 | 257.19 | -4514 | 904 | SE1 -405; SE2 -150; NO1 163; NO2 250; NO3 298; NO4 236; NO5 50; FI -6; DK1 50; DK2 259; SE4_BC 615; SE4_NB 1283; DK1_DE -50; NO2_ND 104 |

**2026-11-09 16:15 UTC** — binding at 0: CL7_S3-4 (GUSTAFS_4_CT72) - CL22_S5-6 [CNE] (1517.4); CL3_S7 (ÅKER_4_CT30) [CNE] (1409.7); FI_PTC_FI_EL_EXPORT [PTC] (386.7); AC_Maximum_SE4_NB [AC] (104.7); L13704_183  70% 420 Namsos-Ogndal + 300 Tunnsjødal-Verdal [CNE] (84.3); DK1_NL_IMP [PTC] (47.0); AC_Maximum_SE3_SWL [AC] (22.6). dNP_SE4/da (0->200 MW) = 1.00

| added SE4 MW | SE3 | SE4 | spread | NP SE3 | NP SE4 | absorbed (MW) |
|---|---|---|---|---|---|---|
| 0 | 434.09 | 680.39 | 246.30 | -4040 | -2026 |  |
| 200 | 433.96 | 680.19 | 246.23 | -4045 | -1826 | SE2 -50; NO2 31; NO4 7; DK2_KO 155; NO2_ND 52 |
| 500 | 433.89 | 680.04 | 246.15 | -4045 | -1526 | SE1 -50; SE2 -50; NO1 50; NO2 50; NO3 -44; NO4 34; NO5 50; FI -50; DK2 50; DK2_KO 300; NO2_ND 154 |
| 1000 | 433.65 | 679.57 | 245.92 | -4045 | -1030 | SE1 -100; SE2 -115; NO1 100; NO2 100; NO3 -72; NO4 72; NO5 100; FI -100; DK2 50; DK2_KO 645; NO2_ND 310 |
| 1500 | 430.00 | 673.81 | 243.80 | -4045 | -534 | SE1 -100; SE2 -244; NO1 -61; NO2 300; NO3 -158; NO4 84; NO5 100; FI -100; DK2 98; SE4_BC 247; DK2_KO 597; NO2_ND 723 |
| 2000 | 409.22 | 641.39 | 232.17 | -4078 | -58 | SE2 -450; NO1 -490; NO2 662; NO3 -131; NO4 54; NO5 250; FI -15; DK2 100; SE4_BC 632; DK2_KO 595; NO2_ND 723 |
| 3000 | 367.34 | 580.35 | 213.02 | -4200 | 894 | SE1 150; SE2 -1250; NO1 -493; NO2 564; NO3 -143; NO4 457; NO5 700; FI 100; DK2 150; SE4_BC 956; SE4_NB 300; DK2_KO 545; NO2_ND 723 |

**2026-11-10 07:30 UTC** — binding at 0: CL7_S3-4 (GUSTAFS_4_CT72) - CL22_S5-6 [CNE] (1294.9); CL3_S7 (ÅKER_4_CT30) [CNE] (1211.2); SVK_SWEPOL (PL->SE4) [PTC] (621.5); FI_PTC_FI_EL_EXPORT [PTC] (461.6); PowerTransformer ENDK DK1 ASR KT51  1 Terminal : P [CNE] (410.8); AC_Maximum_SE4_NB [AC] (162.9); L13704_183  70% 420 Namsos-Ogndal + 300 Tunnsjødal-Verdal [CNE] (85.1); DK2_VE_IMP [PTC] (71.2); 16146_11  65% 420 Klæbu-Surna + 300 Klæbu-Orkdal [CNE] (24.6); DK1_NL_IMP [PTC] (21.6); AC_Maximum_SE3_SWL [AC] (19.0); AC_Minimum_NO2_NK [AC] (0.0). dNP_SE4/da (0->200 MW) = 0.98

| added SE4 MW | SE3 | SE4 | spread | NP SE3 | NP SE4 | absorbed (MW) |
|---|---|---|---|---|---|---|
| 0 | 384.04 | 594.94 | 210.91 | -4008 | -2051 |  |
| 200 | 383.43 | 593.95 | 210.52 | -4014 | -1855 | SE1 -10; NO2 57; NO3 -154; NO4 -11; NO5 50; DK2 50; NO2_ND 207 |
| 500 | 382.59 | 592.64 | 210.04 | -4018 | -1555 | SE1 -24; NO2 150; NO3 -335; NO4 -23; NO5 73; DK1 50; DK2 157; DK1_DE -27; NO2_ND 465 |
| 1000 | 379.47 | 587.78 | 208.31 | -4036 | -1059 | SE1 -50; NO1 -235; NO2 250; NO3 -315; NO4 -12; NO5 9; FI -38; DK1 200; DK2 550; DK1_DE -109; NO2_ND 715 |
| 1500 | 355.35 | 550.13 | 194.78 | -4163 | -601 | SE1 -100; SE2 11; NO1 -600; NO2 355; NO3 -292; NO4 1; NO5 299; FI -100; DK1 219; DK2 900; DK1_DE -119; NO2_ND 723 |
| 2000 | 332.07 | 513.24 | 181.17 | -4283 | -158 | SE1 -320; SE2 -250; NO1 -624; NO2 367; NO3 -302; NO4 558; NO5 750; FI -350; DK1 219; DK2 900; SE4_BC 171; DK1_DE -119; NO2_ND 620 |
| 3000 | 293.75 | 462.04 | 168.30 | -4492 | 768 | SE1 -400; SE2 -250; NO1 -700; NO2 400; NO3 -298; NO4 601; NO5 874; FI -409; DK1 219; DK2 900; SE4_BC 955; DK1_DE -119; NO2_ND 565 |

### (iii) Response on random QHs

300 QHs, added [0, 200, 250, 500, 750, 1000, 1250, 1500, 1750, 2000, 2250, 2500, 2750, 3000] MW, one zone at a time (failed solves: 0).

- added SE4: own-price increases 0 of 3900 steps (max 0); cross-price increases 142 steps in 55 QHs (max 13.8, median 0.217 EUR/MWh per grid step)
- added SE3: own-price increases 0 of 3900 steps (max 0); cross-price increases 304 steps in 129 QHs (max 22.5, median 0.16 EUR/MWh per grid step)
- SE3 change at added SE4 +1000 MW: rises > 1 EUR/MWh in 6 of 300 QHs, falls > 1 in 221; mean -4.7; peak QHs (SE4 > 300 at 0, n=45): mean -5.3, rises > 1 in 0
- SE3 change at added SE4 +2000 MW: rises > 1 EUR/MWh in 9 of 300 QHs, falls > 1 in 271; mean -16.5; peak QHs (SE4 > 300 at 0, n=45): mean -13.9, rises > 1 in 0

- dNP_SE4/da_SE4 at 0->200 MW (15B: observed 0.63–0.81 MW/MW, 0.74 overall): all 300 QHs mean 0.99, p10/50/90 0.97/0.99/1.00; QHs with SE4 > 200 EUR/MWh (168): mean 0.98, median 0.99

- QHs x steps with an FB row dual > 1e4: 0 of 8400
| added MW (zone) | SE4 near floor | SE4 <= 0 | SE3 near floor | SE3 <= 0 | SE4 spill > 1 MW | added wind curtailed > 1 MW (share; mean MW) |
|---|---|---|---|---|---|---|
| 500 (SE4) | 0.0% | 0.3% | 0.7% | 2.0% | 0.0% | 0.0%; 0 |
| 1000 (SE4) | 0.7% | 1.3% | 1.0% | 2.7% | 0.0% | 0.0%; 0 |
| 2000 (SE4) | 1.3% | 2.0% | 1.0% | 3.0% | 0.0% | 0.0%; 0 |
| 3000 (SE4) | 5.7% | 6.0% | 1.0% | 3.3% | 0.0% | 3.3%; 17 |
| 500 (SE3) | 0.0% | 0.3% | 1.3% | 2.3% | 0.0% | 0.3%; 1 |
| 1000 (SE3) | 0.0% | 0.7% | 2.3% | 3.0% | 0.0% | 0.7%; 4 |
| 2000 (SE3) | 0.3% | 1.0% | 4.0% | 5.7% | 0.0% | 0.7%; 11 |
| 3000 (SE3) | 1.0% | 2.0% | 8.0% | 8.7% | 0.0% | 2.0%; 24 |

### (iv) Added SE4 MW needed vs step 5 / step 14 (expensive QHs)

status: ok 300

| quantity | distribution (MW) |
|---|---|
| model_mw_to_se3_plus_1 | n=300 (finite 300), mean 3915, p10/25/50/75/90 1885/2822/3896/4912/6172 |
| model_mw_to_spread_10 | n=300 (finite 300), mean 3394, p10/25/50/75/90 1445/2334/3369/4375/5420 |
| headroom_mw | n=300 (finite 300), mean 814, p10/25/50/75/90 300/300/300/1252/2032 |
| export_headroom_fb_mw | n=300 (finite 300), mean 514, p10/25/50/75/90 0/0/0/952/1732 |
| beta14_to_spread_10_mw | n=300 (finite 300), mean 6272, p10/25/50/75/90 1535/3165/6423/8857/11049 |
| beta14_to_se3_mw | n=300 (finite 300), mean 7181, p10/25/50/75/90 2444/4074/7332/9766/11958 |

spread <= 10 reached with SE3 or SE4 near its curve floor: 2 QHs

finite & beta>0 (300 QHs): corr(model, beta-14) 0.21; median ratio model/beta-14 0.55; implied mean beta (spread-10)/MW = 0.0200 (median)

## `15b-dr-resp-cap`: 15B + DR, responsive neighbours (resp-cap)

### (ii) Step-5 facts: added SE4 MW 0..3000

**2026-12-04 15:45 UTC** — binding at 0: SVK_SNITT_3 (ÖST>VÄST) [PTC] (771.0); 15326_11  65% 420 Namsos-Ogndal + 300 Tunnsjødal-Verdal [CNE] (295.7); FI_PTC_FI_EL_EXPORT [PTC] (250.9); AC_Maximum_SE4_NB [AC] (106.9); CL7 S1-2 (CT172_Tovåsen) [CNE] (61.5); FI_PTC_RAC_SE1-FI [PTC] (24.3); FL6 S5-6 (FT64_Hemsjö) - FL24_S1-2 [CNE] (20.5); DK1_NL_IMP [PTC] (14.4). dNP_SE4/da (0->200 MW) = 0.98

| added SE4 MW | SE3 | SE4 | spread | NP SE3 | NP SE4 | absorbed (MW) |
|---|---|---|---|---|---|---|
| 0 | 407.86 | 746.08 | 338.22 | -4321 | -1987 |  |
| 200 | 404.64 | 743.06 | 338.42 | -4331 | -1792 | SE1 100; SE2 -50; NO1 50; NO2 50; NO3 -109; NO4 -29; NO5 50; DK2 100; DK2_KO 23 |
| 500 | 395.21 | 721.71 | 326.50 | -4339 | -1508 | SE1 100; SE2 -142; NO1 50; NO2 50; NO4 5; NO5 44; DK2 150; SE4_BC 96; DK2_KO 109 |
| 1000 | 394.97 | 721.03 | 326.07 | -4339 | -1008 | SE1 91; SE2 -150; NO1 56; NO2 100; NO4 14; NO5 50; DK1 50; DK2 150; SE4_BC 542; DK2_KO 109; DK1_DE -50 |
| 1500 | 367.72 | 645.61 | 277.89 | -4447 | -568 | SE1 -250; SE2 -261; NO1 100; NO2 63; NO3 400; NO4 211; NO5 98; FI -5; DK1 50; DK2 150; SE4_BC 615; SE4_NB 65; DK2_KO 109; DK1_DE -50 |
| 2000 | 358.42 | 621.34 | 262.92 | -4493 | -88 | SE1 -300; SE2 -236; NO1 104; NO2 150; NO3 368; NO4 219; NO5 100; FI -5; DK1 50; DK2 150; SE4_BC 615; SE4_NB 454; DK2_KO 109; DK1_DE -50 |
| 3000 | 340.91 | 575.78 | 234.88 | -4589 | 876 | SE1 -350; SE2 -133; NO1 200; NO2 250; NO3 280; NO4 228; NO5 127; FI -100; DK1 50; DK2 159; SE4_BC 615; SE4_NB 1220; DK2_KO 100; DK1_DE -50 |

**2026-11-09 16:15 UTC** — binding at 0: CL7_S3-4 (GUSTAFS_4_CT72) - CL22_S5-6 [CNE] (1517.6); CL3_S7 (ÅKER_4_CT30) [CNE] (1409.9); FI_PTC_FI_EL_EXPORT [PTC] (385.8); AC_Maximum_SE4_NB [AC] (107.6); L13704_183  70% 420 Namsos-Ogndal + 300 Tunnsjødal-Verdal [CNE] (84.3); DK1_NL_IMP [PTC] (46.5); AC_Maximum_SE3_SWL [AC] (22.6). dNP_SE4/da (0->200 MW) = 0.98

| added SE4 MW | SE3 | SE4 | spread | NP SE3 | NP SE4 | absorbed (MW) |
|---|---|---|---|---|---|---|
| 0 | 434.18 | 680.56 | 246.38 | -4040 | -2026 |  |
| 200 | 433.39 | 679.14 | 245.75 | -4045 | -1830 | SE1 -50; SE2 -50; NO1 65; NO2 100; NO3 -14; NO4 40; NO5 100; FI -50; DK2 50 |
| 500 | 432.26 | 677.14 | 244.88 | -4045 | -1530 | SE1 -100; SE2 -150; NO1 200; NO2 250; NO3 -50; NO4 88; NO5 212; FI -100; DK2 141 |
| 1000 | 430.37 | 674.17 | 243.79 | -4045 | -1034 | SE1 -100; SE2 -180; NO1 250; NO2 400; NO3 -185; NO4 82; NO5 316; FI -100; DK2 250; SE4_BC 254 |
| 1500 | 424.74 | 665.33 | 240.60 | -4058 | -538 | SE1 -100; SE2 -208; NO1 150; NO2 525; NO3 -177; NO4 80; NO5 300; FI -100; DK1 100; DK2 556; SE4_BC 341 |
| 2000 | 409.22 | 641.16 | 231.94 | -4078 | -58 | SE1 -50; SE2 -300; NO1 -193; NO2 950; NO3 -153; NO4 73; NO5 300; FI -98; DK1 100; DK2 593; SE4_BC 706 |
| 3000 | 362.61 | 572.57 | 209.95 | -4226 | 886 | SE1 -50; SE2 -907; NO1 -403; NO2 1381; NO3 -145; NO4 504; NO5 500; FI -100; DK1 100; DK2 593; SE4_BC 956; SE4_NB 295 |

**2026-11-10 07:30 UTC** — binding at 0: CL7_S3-4 (GUSTAFS_4_CT72) - CL22_S5-6 [CNE] (1294.9); CL3_S7 (ÅKER_4_CT30) [CNE] (1211.2); SVK_SWEPOL (PL->SE4) [PTC] (621.5); FI_PTC_FI_EL_EXPORT [PTC] (460.7); PowerTransformer ENDK DK1 ASR KT51  1 Terminal : P [CNE] (411.6); AC_Maximum_SE4_NB [AC] (163.9); L13704_183  70% 420 Namsos-Ogndal + 300 Tunnsjødal-Verdal [CNE] (85.2); DK2_VE_IMP [PTC] (71.3); 16146_11  65% 420 Klæbu-Surna + 300 Klæbu-Orkdal [CNE] (24.1); DK1_NL_IMP [PTC] (21.6); AC_Maximum_SE3_SWL [AC] (19.0). dNP_SE4/da (0->200 MW) = 0.98

| added SE4 MW | SE3 | SE4 | spread | NP SE3 | NP SE4 | absorbed (MW) |
|---|---|---|---|---|---|---|
| 0 | 384.17 | 595.24 | 211.07 | -4008 | -2051 |  |
| 200 | 382.84 | 592.97 | 210.13 | -4018 | -1855 | SE1 -1; NO1 50; NO2 100; NO3 -112; NO4 -10; NO5 50; DK1 50; DK2 86; DK1_DE -27 |
| 500 | 380.69 | 589.66 | 208.98 | -4029 | -1559 | NO1 105; NO2 262; NO3 -314; NO4 -27; NO5 200; DK1 100; DK2 200; DK1_DE -54 |
| 1000 | 374.43 | 579.85 | 205.42 | -4061 | -1067 | SE1 -46; NO1 -5; NO2 450; NO3 -337; NO4 -24; NO5 200; DK1 219; DK2 595; DK1_DE -119 |
| 1500 | 352.95 | 546.20 | 193.24 | -4177 | -607 | SE1 -79; NO1 -491; NO2 1050; NO3 -298; NO4 -4; NO5 200; FI -100; DK1 219; DK2 900; DK1_DE -119 |
| 2000 | 332.08 | 513.04 | 180.96 | -4283 | -158 | SE1 -215; SE2 -200; NO1 -538; NO2 1100; NO3 -301; NO4 350; NO5 431; FI -250; DK1 219; DK2 900; SE4_BC 244; DK1_DE -119 |
| 3000 | 293.35 | 460.06 | 166.71 | -4492 | 766 | SE1 -350; SE2 -350; NO1 -492; NO2 1070; NO3 -308; NO4 600; NO5 566; FI -354; DK1 219; DK2 900; SE4_BC 955; DK1_DE -119 |

### (iii) Response on random QHs

300 QHs, added [0, 200, 250, 500, 750, 1000, 1250, 1500, 1750, 2000, 2250, 2500, 2750, 3000] MW, one zone at a time (failed solves: 0).

- added SE4: own-price increases 0 of 3900 steps (max 0); cross-price increases 131 steps in 56 QHs (max 16.4, median 0.405 EUR/MWh per grid step)
- added SE3: own-price increases 0 of 3900 steps (max 0); cross-price increases 311 steps in 127 QHs (max 24.8, median 0.357 EUR/MWh per grid step)
- SE3 change at added SE4 +1000 MW: rises > 1 EUR/MWh in 11 of 300 QHs, falls > 1 in 256; mean -8.7; peak QHs (SE4 > 300 at 0, n=45): mean -8.6, rises > 1 in 0
- SE3 change at added SE4 +2000 MW: rises > 1 EUR/MWh in 9 of 300 QHs, falls > 1 in 274; mean -21.7; peak QHs (SE4 > 300 at 0, n=45): mean -20.0, rises > 1 in 0

- dNP_SE4/da_SE4 at 0->200 MW (15B: observed 0.63–0.81 MW/MW, 0.74 overall): all 300 QHs mean 0.95, p10/50/90 0.90/0.98/0.99; QHs with SE4 > 200 EUR/MWh (168): mean 0.97, median 0.98

- QHs x steps with an FB row dual > 1e4: 0 of 8400
| added MW (zone) | SE4 near floor | SE4 <= 0 | SE3 near floor | SE3 <= 0 | SE4 spill > 1 MW | added wind curtailed > 1 MW (share; mean MW) |
|---|---|---|---|---|---|---|
| 500 (SE4) | 0.7% | 1.0% | 0.3% | 2.0% | 0.0% | 0.0%; 0 |
| 1000 (SE4) | 0.7% | 1.3% | 0.7% | 2.0% | 0.0% | 0.3%; 2 |
| 2000 (SE4) | 3.0% | 4.0% | 1.3% | 4.3% | 0.0% | 1.3%; 11 |
| 3000 (SE4) | 6.3% | 8.0% | 2.7% | 5.3% | 0.0% | 3.7%; 34 |
| 500 (SE3) | 0.0% | 0.3% | 2.0% | 2.7% | 0.0% | 0.7%; 1 |
| 1000 (SE3) | 0.7% | 1.3% | 2.7% | 5.0% | 0.0% | 0.7%; 4 |
| 2000 (SE3) | 0.7% | 2.3% | 6.7% | 8.3% | 0.0% | 1.3%; 16 |
| 3000 (SE3) | 1.0% | 3.0% | 10.0% | 11.0% | 0.0% | 3.0%; 39 |

### (iv) Added SE4 MW needed vs step 5 / step 14 (expensive QHs)

status: ok 300

| quantity | distribution (MW) |
|---|---|
| model_mw_to_se3_plus_1 | n=300 (finite 300), mean 3599, p10/25/50/75/90 1309/2305/3545/4746/5898 |
| model_mw_to_spread_10 | n=300 (finite 300), mean 3098, p10/25/50/75/90 820/1807/3135/4277/5273 |
| headroom_mw | n=300 (finite 300), mean 814, p10/25/50/75/90 300/300/300/1252/2032 |
| export_headroom_fb_mw | n=300 (finite 300), mean 514, p10/25/50/75/90 0/0/0/952/1732 |
| beta14_to_spread_10_mw | n=300 (finite 300), mean 6272, p10/25/50/75/90 1535/3165/6423/8857/11049 |
| beta14_to_se3_mw | n=300 (finite 300), mean 7181, p10/25/50/75/90 2444/4074/7332/9766/11958 |

spread <= 10 reached with SE3 or SE4 near its curve floor: 2 QHs

finite & beta>0 (300 QHs): corr(model, beta-14) 0.21; median ratio model/beta-14 0.48; implied mean beta (spread-10)/MW = 0.0228 (median)

## `15b-dr-resp-B`: 15B + DR, responsive neighbours (resp-B)

### (i) Baseline, added = 0

QHs: 6116; status: ok 6116; dual source: published 6116

| quantity | error distribution (model − observed) |
|---|---|
| SE3 price (EUR/MWh) | n=6116, mean(signed) 0.0923, mean|.| 0.0931, p50 0.045, p90 0.236, p99 0.444, max 0.934  |
| SE4 price (EUR/MWh) | n=6116, mean(signed) 0.14, mean|.| 0.141, p50 0.0843, p90 0.355, p99 0.553, max 2.39  |
| NP SE3 (MW) | n=6116, mean(signed) 0.000245, mean|.| 0.000683, p50 4.18e-11, p90 1.31e-10, p99 1.59e-10, max 2.84  |
| NP SE4 (MW) | n=6116, mean(signed) -0.000245, mean|.| 0.000683, p50 2.07e-11, p90 7.28e-11, p99 1.62e-10, max 2.84  |
| hub NP SE4_BC (MW) | n=6116, mean(signed) 4.36e-12, mean|.| 2.1e-11, p50 0, p90 1.51e-11, p99 5.9e-10, max 1.99e-09  |
| hub NP SE4_NB (MW) | n=6116, mean(signed) -3.49e-14, mean|.| 3.49e-14, p50 0, p90 0, p99 0, max 2.14e-10  |
| hub NP SE4_SP (MW) | n=6116, mean(signed) 0, mean|.| 0, p50 0, p90 0, p99 0, max 0  |
| hub NP SE3_SWL (MW) | n=6116, mean(signed) -2e-12, mean|.| 4.76e-12, p50 0, p90 0, p99 1.47e-10, max 1.01e-09  |
| hub NP SE3_KS (MW) | n=6116, mean(signed) 0, mean|.| 0, p50 0, p90 0, p99 0, max 0  |
| hub NP SE3_FS (MW) | n=6116, mean(signed) -6.75e-12, mean|.| 8.81e-12, p50 0, p90 3.11e-11, p99 1.54e-10, max 8.8e-10  |
| hub NP DK2_KO (MW) | n=6116, mean(signed) -4.15e-12, mean|.| 1.75e-11, p50 0, p90 4.75e-12, p99 6.01e-10, max 2.04e-09  |
| sum abs(absorbed), all absorbers + external hubs (MW) | n=6116, mean(signed) 1.07e-07, mean|.| 1.07e-07, p50 3.52e-11, p90 2.92e-10, p99 1.41e-09, max 0.000653  |

- QHs with abs price error > 0.01 / 1 / 5 EUR/MWh: 6033 / 2 / 0; with any absorber/external moved > 1 MW: 0
- dual fit stage 1 (SE3+SE4 residual) > 1e-3: 0; max abs(mu - mu_published): n=6116, mean(signed) 0.0354, mean|.| 0.0354, p50 0.0102, p90 0.0544, p99 0.467, max 15.9 EUR/MWh
- dual: max other-Nordic price residual n=6116, mean(signed) 0.462, mean|.| 0.462, p50 0.00901, p90 0.738, p99 10.1, max 26.2 EUR/MWh
- dual: max internal-HVDC KKT violation (ATC-line rent / ramping; closes that direction) n=6116, mean(signed) 631, mean|.| 631, p50 65, p90 1.56e+03, p99 1.7e+03, max 1.7e+03 EUR/MWh
- HVDC/external gates per QH: closed mean 2.51 (QHs with any closure 6054), wedged mean 10.24; QHs with an FB row dual > 1e4: 0
- runtime per QH (prepare + solve + 4 price solves): mean 0.149 s, p90 0.187 s

Worst 15 QHs by max abs price error:

| ts_utc | p_obs SE3/SE4 | model SE3/SE4 | range SE3 | range SE4 | NP err SE3/SE4 | dual | binding at NP0 (mu) |
|---|---|---|---|---|---|---|---|
| 2026-11-10 07:30 | 384.03/594.93 | 384.09/597.32 | [384.00, 384.17] | [594.93, 599.72] | 0.0/0.0 | published | CL7_S3-4 (GUSTAFS_4_CT72) - CL22_S5-6 (1295.0); CL3_S7 (ÅKER_4_CT30) (1211.3); SVK_SWEPOL (SE4->PL) (1078.6); FI_PTC_FI_EL_EXPORT (462.6) |
| 2026-11-10 07:15 | 369.44/575.38 | 369.52/577.68 | [369.44, 369.59] | [575.35, 580.00] | 0.0/0.0 | published | CL7_S3-4 (GUSTAFS_4_CT72) - CL22_S5-6 (1259.8); CL3_S7 (ÅKER_4_CT30) (1176.8); SVK_SWEPOL (SE4->PL) (1099.1); FI_PTC_FI_EL_EXPORT (419.4) |
| 2026-10-27 20:45 | -1.97/90.70 | -1.04/90.78 | [-2.00, -0.07] | [90.32, 91.25] | 0.0/0.0 | published | AC_Minimum_SE3_SWL (1631.1); DK1_NL_EXP (1548.1); FL1_S5 (HAGESKRUV_4_FT14) (707.8); AC_Minimum_SE4_NB (109.2) |
| 2026-10-27 19:00 | 0.01/92.50 | -0.85/92.73 | [-2.00, 0.30] | [92.16, 93.30] | 0.0/0.0 | published | AC_Minimum_SE3_SWL (1630.8); DK1_NL_EXP (1551.9); FL1_S5 (HAGESKRUV_4_FT14) (706.2); AC_Minimum_SE4_NB (116.7) |
| 2026-12-04 09:30 | 392.60/632.92 | 392.79/633.62 | [392.47, 393.11] | [632.92, 634.32] | 0.0/-0.0 | published | CL7 S3-4 (CT72_Gustafs) - CL22_S5-6 (640.6); SVK_SNITT_3 (ÖST>VÄST) (512.6); FI_PTC_FI_EL_EXPORT (113.2); 15326_11  65% 420 Namsos-Ogndal + 300 Tunnsjødal-Verdal (99.1) |
| 2026-12-11 20:45 | 159.99/200.01 | 160.00/200.67 | [159.99, 160.00] | [200.00, 201.33] | 0.0/0.0 | published | 16146_11  45% 420 Nea-Klæbu + 420 Tunnsjødal-Namsos + 300 Tunnsjødal-Verdal (111.6); SVK_SNITT_3 (ÖST>VÄST) (98.6); FI_PTC_FI_EL_EXPORT (61.5); SVK_HASLE (SE3>NO1) (9.2) |
| 2026-11-18 09:30 | 174.99/180.01 | 175.00/180.67 | [174.99, 175.00] | [180.00, 181.33] | 0.0/0.0 | published | ACLineSegment ENDK DK1 E_AND-RIB 1  F Terminal : F (287.9); FI_PTC_RAC_SE1-FI (140.7); SVK_SNITT_2 (SE2>SE3) (108.0); L13461_11  55% 420 Nea-Klæbu + 420 Tunnsjødal-Namsos + 300 Tunnsjødal-Verdal (54.8) |
| 2026-10-31 21:15 | 132.70/252.01 | 132.85/252.67 | [132.70, 133.00] | [252.00, 253.33] | 0.0/0.0 | published | AC_Minimum_SE3_SWL (1464.3); SVK_SNITT_3 (SE3) (192.8); FI_PTC_FI_EL_EXPORT (127.9); FL1_S5 (HAGESKRUV_4_FT14) (121.6) |
| 2026-10-21 21:45 | 25.55/90.01 | 25.77/90.67 | [25.55, 26.00] | [90.00, 91.33] | 0.0/0.0 | published | AC_Minimum_SE3_SWL (1621.8); FL1_S5 (HAGESKRUV_4_FT14) (257.9); FL8_S2-4 (HALL_4_FT81) (131.8); L12697_103.270.443  100% 420 Klæbu-Surna + 420 Borgvik-Hasle + 420 Loviseholm-Halden (88.2) |
| 2026-10-29 17:30 | 199.17/441.02 | 199.58/441.67 | [199.17, 200.00] | [441.02, 442.33] | 0.0/0.0 | published | AC_Minimum_SE3_SWL (1307.8); DK1_NL_EXP (1231.3); FL5_S3-4 (TIMMERSDALA_4_FT52) - CL26_S8+ZL3_S1+ZL8_S1+OL6_S3 (357.9); SVK_SNITT_3 (SE3) (294.3) |
| 2026-10-22 20:30 | 98.39/190.02 | 98.69/190.67 | [98.39, 99.00] | [190.00, 191.33] | -0.0/-0.0 | published | AC_Minimum_SE3_SWL (1533.8); RL6_S2 (HALLSBERG_2_OT12) - FL5_S1-2 (888.8); FL1_S5 (HAGESKRUV_4_FT14) (251.5); CL7_S3-4 (GUSTAFS_4_CT72) - CL26_S4-6 (195.3) |
| 2026-10-21 07:15 | 80.12/204.02 | 80.55/204.67 | [80.10, 81.00] | [204.00, 205.33] | 0.0/0.0 | published | AC_Minimum_SE3_SWL (1540.0); FL1_S5 (HAGESKRUV_4_FT14) (431.2); FL5_S3-4 (TIMMERSDALA_4_FT52) - CL26_S8+ZL3_S1+ZL8_S1+OL6_S3 (277.9); L16778_11  100% 420 Halden-Hasle + 100% 420 Borgvik-Hasle + 420 Klæbu-Surna (117.2) |
| 2026-11-27 01:30 | 181.22/238.02 | 181.54/238.67 | [181.22, 181.85] | [238.00, 239.33] | 0.0/-0.0 | published | CL3 S8 (CT35_Hedenlunda) (325.9); L13461_11  55% 420 Nea-Klæbu + 420 Namsos-Ogndal + 300 Tunnsjødal-Verdal (322.1); CL7 S1-2 (CT172_Tovåsen) (85.2); SVK_SNITT_3 (ÖST>VÄST) (6.9) |
| 2026-10-30 20:45 | 137.04/214.02 | 137.52/214.67 | [137.04, 138.00] | [214.00, 215.33] | -0.0/0.0 | published | AC_Minimum_SE3_SWL (1502.8); FL1_S5 (HAGESKRUV_4_FT14) (189.9); 15326_103  70% 420 Namsos-Ogndal + 300 Tunnsjødal-Verdal (188.7); FL5_S3-4 (TIMMERSDALA_4_FT52) - CL26_S8+ZL3_S1+ZL8_S1+OL6_S3 (84.4) |
| 2026-10-17 01:45 | 61.43/142.02 | 61.63/142.67 | [61.43, 61.82] | [142.00, 143.33] | 0.0/0.0 | published | AC_Minimum_SE3_SWL (1545.3); FL8_S2-4 (HALL_4_FT81) (507.7); FI_PTC_FI_EL_EXPORT (110.1); L12697_103.270.443  100% 420 Klæbu-Surna + 420 Borgvik-Hasle + 420 Loviseholm-Halden (53.3) |

### (ii) Step-5 facts: added SE4 MW 0..3000

**2026-12-04 15:45 UTC** — binding at 0: SVK_SNITT_3 (ÖST>VÄST) [PTC] (771.3); 15326_11  65% 420 Namsos-Ogndal + 300 Tunnsjødal-Verdal [CNE] (295.8); DK1_NL_IMP [PTC] (107.0); CL7 S1-2 (CT172_Tovåsen) [CNE] (56.6); FI_PTC_RAC_SE1-FI [PTC] (24.3); FL6 S5-6 (FT64_Hemsjö) - FL24_S1-2 [CNE] (20.3). dNP_SE4/da (0->200 MW) = 0.86

| added SE4 MW | SE3 | SE4 | spread | NP SE3 | NP SE4 | absorbed (MW) |
|---|---|---|---|---|---|---|
| 0 | 407.70 | 745.97 | 338.28 | -4321 | -1987 |  |
| 200 | 392.22 | 711.92 | 319.70 | -4341 | -1816 | SE1 50; SE2 -356; NO2 -50; NO3 363; NO4 111; NO5 35; FI -3 |
| 500 | 389.43 | 704.51 | 315.08 | -4346 | -1524 | SE2 -419; NO1 119; NO2 100; NO3 378; NO4 165; NO5 100; FI -4 |
| 1000 | 355.97 | 616.18 | 260.21 | -4510 | -1092 | SE1 -417; SE2 -150; NO1 250; NO2 318; NO3 379; NO4 241; NO5 100; FI -6; SE4_BC 126; DK2_KO 259; DK1_DE -382; NO2_ND -395; DK1_CO 382 |
| 1500 | 349.70 | 600.00 | 250.30 | -4542 | -606 | SE1 -487; SE2 -100; NO1 400; NO2 550; NO3 335; NO4 253; NO5 228; FI -6; SE4_BC 615; DK2_KO 259; DK1_DE -859; NO2_ND -619; DK1_CO 599 |
| 2000 | 322.25 | 524.61 | 202.36 | -4684 | -199 | SE1 -1050; SE2 -296; NO1 296; NO2 300; NO3 1622; NO4 1094; NO5 150; FI -677; SE4_BC 615; DK2_KO 259; DK1_DE -859; NO2_ND -619; DK1_CO 599 |
| 3000 | 265.46 | 369.29 | 103.83 | -5011 | 576 | SE1 -1750; SE2 -832; NO1 250; NO2 86; NO3 2809; NO4 1917; NO5 100; FI -695; SE4_BC 615; DK2_KO 259; DK1_DE -859; NO2_ND -619; DK1_CO 599 |

**2026-11-09 16:15 UTC** — binding at 0: CL7_S3-4 (GUSTAFS_4_CT72) - CL22_S5-6 [CNE] (1517.6); CL3_S7 (ÅKER_4_CT30) [CNE] (1409.8); AC_Maximum_SE4_NB [AC] (745.6); DK1_NL_IMP [PTC] (217.3); L13704_183  70% 420 Namsos-Ogndal + 300 Tunnsjødal-Verdal [CNE] (84.2); AC_Maximum_SE3_SWL [AC] (22.6). dNP_SE4/da (0->200 MW) = 0.98

| added SE4 MW | SE3 | SE4 | spread | NP SE3 | NP SE4 | absorbed (MW) |
|---|---|---|---|---|---|---|
| 0 | 434.11 | 680.44 | 246.33 | -4040 | -2026 |  |
| 200 | 433.65 | 679.64 | 245.99 | -4045 | -1830 | SE1 -50; SE2 -100; NO1 100; NO2 145; NO3 -5; NO4 50; NO5 100; FI -50 |
| 500 | 432.59 | 677.88 | 245.28 | -4045 | -1530 | SE1 -100; SE2 -168; NO1 300; NO2 359; NO3 -183; NO4 83; NO5 300; FI -100 |
| 1000 | 381.00 | 598.55 | 217.55 | -4128 | -1094 | SE1 50; SE2 -1076; NO1 -626; NO2 1318; NO3 -135; NO4 463; NO5 800; FI 50 |
| 1500 | 309.87 | 504.92 | 195.05 | -4508 | -714 | SE1 750; SE2 -2564; NO1 -645; NO2 1263; NO3 -140; NO4 429; NO5 1050; FI 701; SE4_BC 52; DK2_KO -53 |
| 2000 | 246.00 | 421.92 | 175.92 | -4883 | -334 | SE1 1943; SE2 -4180; NO1 -580; NO2 1230; NO3 -149; NO4 366; NO5 1200; FI 1021; SE4_BC 52; DK2_KO -53 |
| 3000 | 232.39 | 404.54 | 172.15 | -4965 | 639 | SE1 2250; SE2 -4319; NO1 -862; NO2 2450; NO3 -131; NO4 233; NO5 1213; FI 943; SE4_BC 341; DK2_KO 626; DK1_DE -975 |

**2026-11-10 07:30 UTC** — binding at 0: CL7_S3-4 (GUSTAFS_4_CT72) - CL22_S5-6 [CNE] (1295.0); CL3_S7 (ÅKER_4_CT30) [CNE] (1211.4); AC_Maximum_SE4_NB [AC] (650.3); SVK_SWEPOL (PL->SE4) [PTC] (621.5); DK1_NL_IMP [PTC] (130.9); L13704_183  70% 420 Namsos-Ogndal + 300 Tunnsjødal-Verdal [CNE] (85.0); 16146_11  65% 420 Klæbu-Surna + 300 Klæbu-Orkdal [CNE] (25.4); AC_Maximum_SE3_SWL [AC] (19.0). dNP_SE4/da (0->200 MW) = 0.98

| added SE4 MW | SE3 | SE4 | spread | NP SE3 | NP SE4 | absorbed (MW) |
|---|---|---|---|---|---|---|
| 0 | 384.09 | 597.32 | 213.24 | -4008 | -2051 |  |
| 200 | 383.01 | 593.35 | 210.34 | -4014 | -1855 | SE2 9; NO1 93; NO2 200; NO3 -243; NO4 -20; NO5 150 |
| 500 | 368.00 | 569.82 | 201.82 | -4095 | -1576 | SE1 -50; NO1 -550; NO2 1147; NO3 -294; NO4 -4; NO5 216; FI -77 |
| 1000 | 324.00 | 502.46 | 178.46 | -4329 | -1173 | SE1 -400; SE2 -281; NO1 -738; NO2 978; NO3 -299; NO4 697; NO5 1000; FI -400 |
| 1500 | 245.52 | 397.62 | 152.11 | -4786 | -826 | SE1 -550; SE2 -288; NO1 -850; NO2 922; NO3 -296; NO4 845; NO5 1265; FI -600 |
| 2000 | 229.06 | 375.82 | 146.76 | -4884 | -359 | SE1 -600; SE2 -273; NO1 -1012; NO2 1427; NO3 -285; NO4 832; NO5 1350; FI -600; SE4_BC 310; DK1_DE -318 |
| 3000 | 211.31 | 352.73 | 141.42 | -4994 | 604 | SE1 -600; SE2 -197; NO1 -1323; NO2 2604; NO3 -262; NO4 698; NO5 1400; FI -600; SE4_BC 387; DK2_KO 900; DK1_DE -1039; NO2_NK -263 |

### (iii) Response on random QHs

300 QHs, added [0, 200, 250, 500, 750, 1000, 1250, 1500, 1750, 2000, 2250, 2500, 2750, 3000] MW, one zone at a time (failed solves: 0).

- added SE4: own-price increases 2 of 3900 steps (max 13.7); cross-price increases 158 steps in 69 QHs (max 13.9, median 1.05 EUR/MWh per grid step)
- added SE3: own-price increases 1 of 3900 steps (max 33); cross-price increases 381 steps in 124 QHs (max 57.6, median 3.52 EUR/MWh per grid step)
- SE3 change at added SE4 +1000 MW: rises > 1 EUR/MWh in 12 of 300 QHs, falls > 1 in 252; mean -16.7; peak QHs (SE4 > 300 at 0, n=45): mean -29.4, rises > 1 in 1
- SE3 change at added SE4 +2000 MW: rises > 1 EUR/MWh in 13 of 300 QHs, falls > 1 in 275; mean -36.0; peak QHs (SE4 > 300 at 0, n=45): mean -63.3, rises > 1 in 0

- dNP_SE4/da_SE4 at 0->200 MW (15B: observed 0.63–0.81 MW/MW, 0.74 overall): all 300 QHs mean 0.88, p10/50/90 0.66/0.95/0.99; QHs with SE4 > 200 EUR/MWh (168): mean 0.84, median 0.94

- QHs x steps with an FB row dual > 1e4: 40 of 8400
| added MW (zone) | SE4 near floor | SE4 <= 0 | SE3 near floor | SE3 <= 0 | SE4 spill > 1 MW | added wind curtailed > 1 MW (share; mean MW) |
|---|---|---|---|---|---|---|
| 500 (SE4) | 1.3% | 1.3% | 0.7% | 2.3% | 0.0% | 0.3%; 1 |
| 1000 (SE4) | 1.7% | 2.3% | 1.0% | 3.0% | 0.0% | 1.0%; 4 |
| 2000 (SE4) | 4.3% | 4.7% | 1.0% | 2.3% | 0.0% | 2.3%; 20 |
| 3000 (SE4) | 9.3% | 11.0% | 1.0% | 3.7% | 0.0% | 6.3%; 63 |
| 500 (SE3) | 0.7% | 0.7% | 1.3% | 2.7% | 0.0% | 0.0%; 0 |
| 1000 (SE3) | 1.0% | 1.7% | 3.7% | 4.7% | 0.0% | 0.3%; 0 |
| 2000 (SE3) | 1.7% | 2.3% | 9.7% | 11.0% | 0.0% | 2.7%; 18 |
| 3000 (SE3) | 2.7% | 3.3% | 15.3% | 15.7% | 0.0% | 5.0%; 55 |

### (iv) Added SE4 MW needed vs step 5 / step 14 (expensive QHs)

status: ok 300

| quantity | distribution (MW) |
|---|---|
| model_mw_to_se3_plus_1 | n=300 (finite 300), mean 3130, p10/25/50/75/90 1094/1855/3145/4287/5322 |
| model_mw_to_spread_10 | n=300 (finite 300), mean 2624, p10/25/50/75/90 820/1445/2686/3623/4414 |
| headroom_mw | n=300 (finite 300), mean 814, p10/25/50/75/90 300/300/300/1252/2032 |
| export_headroom_fb_mw | n=300 (finite 300), mean 514, p10/25/50/75/90 0/0/0/952/1732 |
| beta14_to_spread_10_mw | n=300 (finite 300), mean 6272, p10/25/50/75/90 1535/3165/6423/8857/11049 |
| beta14_to_se3_mw | n=300 (finite 300), mean 7181, p10/25/50/75/90 2444/4074/7332/9766/11958 |

spread <= 10 reached with SE3 or SE4 near its curve floor: 1 QHs

finite & beta>0 (300 QHs): corr(model, beta-14) 0.30; median ratio model/beta-14 0.39; implied mean beta (spread-10)/MW = 0.0283 (median)

## `15b-dr-resp-slope0.5`: 15B + DR, responsive neighbours (resp-slope0.5)

### (i) Baseline, added = 0

QHs: 6116; status: ok 6116; dual source: published 6116

| quantity | error distribution (model − observed) |
|---|---|
| SE3 price (EUR/MWh) | n=6116, mean(signed) 0.0972, mean|.| 0.0986, p50 0.0608, p90 0.245, p99 0.424, max 0.793  |
| SE4 price (EUR/MWh) | n=6116, mean(signed) 0.109, mean|.| 0.118, p50 0.0709, p90 0.295, p99 0.495, max 0.655  |
| NP SE3 (MW) | n=6116, mean(signed) -0.000329, mean|.| 0.000329, p50 2.46e-11, p90 1.37e-10, p99 1.59e-10, max 0.67  |
| NP SE4 (MW) | n=6116, mean(signed) 0.000329, mean|.| 0.000329, p50 1.68e-11, p90 7.94e-11, p99 1.63e-10, max 0.67  |
| hub NP SE4_BC (MW) | n=6116, mean(signed) 7.15e-12, mean|.| 2.38e-11, p50 0, p90 2.84e-11, p99 5.26e-10, max 1.68e-09  |
| hub NP SE4_NB (MW) | n=6116, mean(signed) -5.34e-13, mean|.| 6.17e-13, p50 0, p90 0, p99 2.7e-11, max 5.72e-11  |
| hub NP SE4_SP (MW) | n=6116, mean(signed) 0, mean|.| 0, p50 0, p90 0, p99 0, max 0  |
| hub NP SE3_SWL (MW) | n=6116, mean(signed) -1.87e-12, mean|.| 5.46e-12, p50 0, p90 0, p99 1.08e-10, max 1.55e-09  |
| hub NP SE3_KS (MW) | n=6116, mean(signed) 0, mean|.| 0, p50 0, p90 0, p99 0, max 0  |
| hub NP SE3_FS (MW) | n=6116, mean(signed) -5.39e-12, mean|.| 6.58e-12, p50 0, p90 2.12e-11, p99 9.22e-11, max 6.37e-10  |
| hub NP DK2_KO (MW) | n=6116, mean(signed) -4.48e-12, mean|.| 1.83e-11, p50 0, p90 1.72e-11, p99 4.97e-10, max 1.72e-09  |
| sum abs(absorbed), all absorbers + external hubs (MW) | n=6116, mean(signed) 1.07e-07, mean|.| 1.07e-07, p50 3.13e-11, p90 2.65e-10, p99 1.27e-09, max 0.000656  |

- QHs with abs price error > 0.01 / 1 / 5 EUR/MWh: 6039 / 0 / 0; with any absorber/external moved > 1 MW: 0
- dual fit stage 1 (SE3+SE4 residual) > 1e-3: 0; max abs(mu - mu_published): n=6116, mean(signed) 0.0354, mean|.| 0.0354, p50 0.0102, p90 0.0544, p99 0.467, max 15.9 EUR/MWh
- dual: max other-Nordic price residual n=6116, mean(signed) 0.462, mean|.| 0.462, p50 0.00901, p90 0.738, p99 10.1, max 26.2 EUR/MWh
- dual: max internal-HVDC KKT violation (ATC-line rent / ramping; closes that direction) n=6116, mean(signed) 631, mean|.| 631, p50 65, p90 1.56e+03, p99 1.7e+03, max 1.7e+03 EUR/MWh
- HVDC/external gates per QH: closed mean 2.51 (QHs with any closure 6054), wedged mean 10.24; QHs with an FB row dual > 1e4: 0
- runtime per QH (prepare + solve + 4 price solves): mean 0.160 s, p90 0.203 s

Worst 15 QHs by max abs price error:

| ts_utc | p_obs SE3/SE4 | model SE3/SE4 | range SE3 | range SE4 | NP err SE3/SE4 | dual | binding at NP0 (mu) |
|---|---|---|---|---|---|---|---|
| 2026-10-27 19:00 | 0.01/92.50 | -0.78/92.54 | [-1.95, 0.38] | [92.08, 93.01] | 0.0/-0.0 | published | AC_Minimum_SE3_SWL (1630.8); DK1_NL_EXP (1551.9); FL1_S5 (HAGESKRUV_4_FT14) (706.2); AC_Minimum_SE4_NB (116.7) |
| 2026-10-31 21:15 | 132.70/252.01 | 132.85/252.67 | [132.70, 133.00] | [252.00, 253.33] | 0.0/0.0 | published | AC_Minimum_SE3_SWL (1464.3); SVK_SNITT_3 (SE3) (192.8); FI_PTC_FI_EL_EXPORT (127.9); FL1_S5 (HAGESKRUV_4_FT14) (121.6) |
| 2026-10-21 21:45 | 25.55/90.01 | 25.77/90.67 | [25.55, 26.00] | [90.00, 91.33] | 0.0/0.0 | published | AC_Minimum_SE3_SWL (1621.8); FL1_S5 (HAGESKRUV_4_FT14) (257.9); FL8_S2-4 (HALL_4_FT81) (131.8); L12697_103.270.443  100% 420 Klæbu-Surna + 420 Borgvik-Hasle + 420 Loviseholm-Halden (88.2) |
| 2026-10-15 02:00 | 54.38/152.02 | 54.67/152.67 | [54.38, 54.96] | [152.00, 153.33] | 0.0/-0.0 | published | AC_Minimum_SE3_SWL (1534.9); FL8_S2-4 (HALL_4_FT81) (569.6); FI_PTC_FI_EL_EXPORT (163.7); L12697_103.270.443  100% 420 Klæbu-Surna + 420 Borgvik-Hasle + 420 Loviseholm-Halden (41.9) |
| 2026-11-22 03:45 | 52.06/80.01 | 52.49/80.65 | [52.01, 52.97] | [80.00, 81.30] | 0.0/0.0 | published | CL1 S4 (CT13_Kättbo) - CL26_S4-6 (439.2); RL6 S4 (CT34_Hamra) - HEDENL_A400_S2+FL8_S2-4+CL3_S7 (192.8); DK2_SV_IMP (99.8); 15351_11  55% S Kvilldal 420 En1 X (Side 2) + 420 Loviseholm-Halden + 420 Borgvik-Hasle (75.0) |
| 2026-10-17 03:30 | 62.42/144.03 | 62.71/144.67 | [62.42, 63.00] | [144.00, 145.33] | 0.0/-0.0 | published | AC_Minimum_SE3_SWL (1543.0); FL8_S2-4 (HALL_4_FT81) (503.7); FI_PTC_FI_EL_EXPORT (97.6); L12697_103.270.443  100% 420 Klæbu-Surna + 420 Borgvik-Hasle + 420 Loviseholm-Halden (50.8) |
| 2026-10-14 05:45 | 81.22/158.04 | 81.53/158.67 | [81.22, 81.84] | [158.00, 159.33] | 0.0/0.0 | published | AC_Minimum_SE3_SWL (1547.3); FL8_S2-4 (HALL_4_FT81) (291.6); FL1_S5 (HAGESKRUV_4_FT14) (215.4); ACLineSegment ENDK DK1 E_EDR-KAE 1  F Terminal : F (136.7) |
| 2026-10-17 01:45 | 61.43/142.02 | 61.66/142.64 | [61.43, 61.89] | [142.00, 143.29] | 0.0/-0.0 | published | AC_Minimum_SE3_SWL (1545.3); FL8_S2-4 (HALL_4_FT81) (507.7); FI_PTC_FI_EL_EXPORT (110.1); L12697_103.270.443  100% 420 Klæbu-Surna + 420 Borgvik-Hasle + 420 Loviseholm-Halden (53.3) |
| 2026-10-29 17:30 | 199.17/441.02 | 199.55/441.64 | [199.17, 199.93] | [441.01, 442.27] | 0.0/-0.0 | published | AC_Minimum_SE3_SWL (1307.8); DK1_NL_EXP (1231.3); FL5_S3-4 (TIMMERSDALA_4_FT52) - CL26_S8+ZL3_S1+ZL8_S1+OL6_S3 (357.9); SVK_SNITT_3 (SE3) (294.3) |
| 2026-10-21 07:15 | 80.12/204.02 | 80.53/204.64 | [80.05, 81.00] | [204.00, 205.28] | -0.0/0.0 | published | AC_Minimum_SE3_SWL (1540.0); FL1_S5 (HAGESKRUV_4_FT14) (431.2); FL5_S3-4 (TIMMERSDALA_4_FT52) - CL26_S8+ZL3_S1+ZL8_S1+OL6_S3 (277.9); L16778_11  100% 420 Halden-Hasle + 100% 420 Borgvik-Hasle + 420 Klæbu-Surna (117.2) |
| 2026-11-15 08:15 | 42.05/68.02 | 42.36/68.63 | [42.01, 42.71] | [68.00, 69.27] | 0.0/-0.0 | published | 13427_11  40% 420 Hasle-Langerud + Hasle    T6 Transformator P (92.5); 15351_11  55% S Ertsmyra 420 Pol1 X (Side 2) + 55% S Ertsmyra 420 Pol2 X (Side 2) + 420 Loviseholm-Halden + 420 Borgvik-Hasle (74.6); SVK_SNITT_3 (ÖST>VÄST) (65.2); L13461_11  55% 420 Nea-Klæbu + 420 Namsos-Ogndal + 300 Tunnsjødal-Verdal (54.9) |
| 2026-10-21 20:30 | 70.79/150.02 | 70.90/150.63 | [70.79, 71.00] | [150.00, 151.26] | 0.0/0.0 | published | AC_Minimum_SE3_SWL (1592.3); RL6_S2 (HALLSBERG_2_OT12) - FL5_S1-2 (1489.3); FL1_S5 (HAGESKRUV_4_FT14) (308.0); 15326_103  70% 420 Namsos-Ogndal + 300 Tunnsjødal-Verdal (67.8) |
| 2026-10-29 16:15 | 206.76/521.08 | 206.88/521.68 | [206.76, 207.00] | [521.03, 522.33] | 0.0/0.0 | published | AC_Minimum_SE3_SWL (1239.9); DK1_NL_EXP (1121.7); FL1_S5 (HAGESKRUV_4_FT14) (637.2); CL26_S8 (SKOGSSÄTER_4_CT16) (378.5) |
| 2026-11-21 16:45 | 112.02/176.08 | 112.21/176.68 | [112.00, 112.42] | [176.03, 177.33] | 0.0/0.0 | published | CL1 S4 (CT13_Kättbo) - CL26_S4-6 (531.9); SVK_SNITT_3 (ÖST>VÄST) (88.9); DK1_NL_EXP (44.7); DK2_SV_IMP (34.0) |
| 2026-10-22 20:30 | 98.39/190.02 | 98.70/190.61 | [98.39, 99.00] | [190.00, 191.23] | 0.0/0.0 | published | AC_Minimum_SE3_SWL (1533.8); RL6_S2 (HALLSBERG_2_OT12) - FL5_S1-2 (888.8); FL1_S5 (HAGESKRUV_4_FT14) (251.5); CL7_S3-4 (GUSTAFS_4_CT72) - CL26_S4-6 (195.3) |

### (ii) Step-5 facts: added SE4 MW 0..3000

**2026-12-04 15:45 UTC** — binding at 0: SVK_SNITT_3 (ÖST>VÄST) [PTC] (770.6); 15326_11  65% 420 Namsos-Ogndal + 300 Tunnsjødal-Verdal [CNE] (296.4); FI_PTC_FI_EL_EXPORT [PTC] (250.9); AC_Minimum_NO2_NK [AC] (104.8); CL7 S1-2 (CT172_Tovåsen) [CNE] (58.8); FI_PTC_RAC_SE1-FI [PTC] (24.1); FL6 S5-6 (FT64_Hemsjö) - FL24_S1-2 [CNE] (20.3); DK1_NL_IMP [PTC] (14.4). dNP_SE4/da (0->200 MW) = 0.99

| added SE4 MW | SE3 | SE4 | spread | NP SE3 | NP SE4 | absorbed (MW) |
|---|---|---|---|---|---|---|
| 0 | 407.61 | 745.78 | 338.17 | -4321 | -1987 |  |
| 200 | 404.56 | 743.06 | 338.50 | -4326 | -1790 | SE1 100; SE2 -19; NO1 35; NO2 50; NO3 -150; NO4 -40; DK2 100; DK2_KO 12; NO2_ND 103 |
| 500 | 395.21 | 721.71 | 326.50 | -4330 | -1498 | SE1 100; SE2 -133; NO1 50; NO2 42; NO4 3; DK2 150; SE4_BC 109; DK2_KO 109; NO2_ND 52 |
| 1000 | 394.99 | 721.00 | 326.02 | -4330 | -998 | SE1 100; SE2 -150; NO1 50; NO2 50; NO4 11; NO5 23; DK1 50; DK2 150; SE4_BC 555; DK2_KO 109; DK1_DE -50; NO2_ND 83 |
| 1500 | 366.64 | 642.62 | 275.98 | -4424 | -530 | SE1 -250; SE2 -252; NO1 59; NO2 50; NO3 411; NO4 211; NO5 50; FI -5; DK1 50; DK2 150; SE4_BC 615; SE4_NB 104; DK2_KO 109; DK1_DE -50; NO2_ND 104 |
| 2000 | 357.31 | 618.33 | 261.01 | -4466 | -40 | SE1 -300; SE2 -225; NO1 100; NO2 100; NO3 371; NO4 219; NO5 61; FI -5; DK1 50; DK2 150; SE4_BC 615; SE4_NB 503; DK2_KO 109; DK1_DE -50; NO2_ND 104 |
| 3000 | 339.70 | 572.79 | 233.09 | -4550 | 942 | SE1 -300; SE2 -100; NO1 154; NO2 250; NO3 279; NO4 219; NO5 100; FI -157; DK1 50; DK2 159; SE4_BC 615; SE4_NB 1278; DK2_KO 100; DK1_DE -50; NO2_ND 104 |

**2026-11-09 16:15 UTC** — binding at 0: CL7_S3-4 (GUSTAFS_4_CT72) - CL22_S5-6 [CNE] (1517.3); CL3_S7 (ÅKER_4_CT30) [CNE] (1409.8); FI_PTC_FI_EL_EXPORT [PTC] (385.9); L13704_183  70% 420 Namsos-Ogndal + 300 Tunnsjødal-Verdal [CNE] (84.9); DK1_NL_IMP [PTC] (47.0); AC_Maximum_SE3_SWL [AC] (22.6). dNP_SE4/da (0->200 MW) = 0.99

| added SE4 MW | SE3 | SE4 | spread | NP SE3 | NP SE4 | absorbed (MW) |
|---|---|---|---|---|---|---|
| 0 | 434.11 | 680.39 | 246.28 | -4040 | -2026 |  |
| 200 | 433.86 | 680.00 | 246.14 | -4043 | -1828 | SE2 -50; NO2 33; NO4 7; DK2_KO 154; NO2_ND 52 |
| 500 | 433.71 | 679.69 | 245.99 | -4043 | -1528 | SE1 -50; SE2 -50; NO1 50; NO2 50; NO3 -43; NO4 34; NO5 50; FI -50; DK2 50; DK2_KO 300; NO2_ND 154 |
| 1000 | 433.22 | 678.74 | 245.52 | -4043 | -1028 | SE1 -100; SE2 -130; NO1 100; NO2 100; NO3 -56; NO4 76; NO5 100; FI -100; DK2 50; DK2_KO 645; NO2_ND 310 |
| 1500 | 429.55 | 672.86 | 243.31 | -4046 | -530 | SE1 -100; SE2 -200; NO1 50; NO2 212; NO3 -166; NO4 88; NO5 100; FI -137; DK2 77; SE4_BC 275; DK2_KO 618; NO2_ND 671 |
| 2000 | 408.49 | 640.02 | 231.53 | -4059 | -42 | SE1 -86; SE2 -300; NO1 -378; NO2 693; NO3 -136; NO4 83; NO5 100; FI -100; DK2 100; SE4_BC 670; DK2_KO 595; NO2_ND 723 |
| 3000 | 360.00 | 568.98 | 208.98 | -4189 | 927 | SE1 -50; SE2 -950; NO1 -300; NO2 616; NO3 -151; NO4 521; NO5 449; FI -55; DK2 150; SE4_BC 956; SE4_NB 350; DK2_KO 545; NO2_ND 723 |

**2026-11-10 07:30 UTC** — binding at 0: CL7_S3-4 (GUSTAFS_4_CT72) - CL22_S5-6 [CNE] (1295.6); CL3_S7 (ÅKER_4_CT30) [CNE] (1211.6); SVK_SWEPOL (PL->SE4) [PTC] (621.5); FI_PTC_FI_EL_EXPORT [PTC] (460.9); PowerTransformer ENDK DK1 ASR KT51  1 Terminal : P [CNE] (410.8); AC_Maximum_SE4_NB [AC] (160.3); L13704_183  70% 420 Namsos-Ogndal + 300 Tunnsjødal-Verdal [CNE] (84.1); DK2_VE_IMP [PTC] (71.2); 16146_11  65% 420 Klæbu-Surna + 300 Klæbu-Orkdal [CNE] (25.3); AC_Maximum_SE3_SWL [AC] (19.0); AC_Minimum_NO2_NK [AC] (0.1); DK1_NL_IMP [PTC] (0.1). dNP_SE4/da (0->200 MW) = 0.99

| added SE4 MW | SE3 | SE4 | spread | NP SE3 | NP SE4 | absorbed (MW) |
|---|---|---|---|---|---|---|
| 0 | 384.06 | 594.96 | 210.90 | -4008 | -2051 |  |
| 200 | 382.84 | 592.97 | 210.14 | -4017 | -1853 | SE1 -11; NO2 57; NO3 -154; NO4 -11; NO5 50; DK2 50; NO2_ND 207 |
| 500 | 381.15 | 590.34 | 209.19 | -4022 | -1553 | SE1 -26; NO2 150; NO3 -335; NO4 -23; NO5 73; DK1 50; DK2 157; DK1_DE -27; NO2_ND 465 |
| 1000 | 375.22 | 581.12 | 205.90 | -4050 | -1057 | SE1 -50; NO1 -219; NO2 250; NO3 -316; NO4 -13; FI -42; DK1 200; DK2 544; DK1_DE -109; NO2_ND 707 |
| 1500 | 348.00 | 538.48 | 190.48 | -4178 | -597 | SE1 -86; NO1 -504; NO2 382; NO3 -297; NO4 -3; NO5 172; FI -100; DK1 219; DK2 900; DK1_DE -119; NO2_ND 723 |
| 2000 | 331.92 | 512.83 | 180.91 | -4255 | -124 | SE1 -200; SE2 -200; NO1 -450; NO2 342; NO3 -306; NO4 315; NO5 350; FI -207; DK1 219; DK2 900; SE4_BC 315; DK1_DE -119; NO2_ND 723 |
| 3000 | 287.53 | 452.00 | 164.47 | -4463 | 811 | SE1 -350; SE2 -350; NO1 -381; NO2 350; NO3 -316; NO4 626; NO5 500; FI -364; DK1 219; DK2 900; SE4_BC 955; SE4_NB 56; DK1_DE -119; NO2_ND 684 |

## `15b-dr-resp-slope2`: 15B + DR, responsive neighbours (resp-slope2)

### (i) Baseline, added = 0

QHs: 6116; status: ok 6116; dual source: published 6116

| quantity | error distribution (model − observed) |
|---|---|
| SE3 price (EUR/MWh) | n=6116, mean(signed) 0.101, mean|.| 0.102, p50 0.065, p90 0.254, p99 0.43, max 0.711  |
| SE4 price (EUR/MWh) | n=6116, mean(signed) 0.121, mean|.| 0.122, p50 0.0712, p90 0.306, p99 0.51, max 0.655  |
| NP SE3 (MW) | n=6116, mean(signed) -0.000329, mean|.| 0.000329, p50 3.37e-11, p90 1.3e-10, p99 1.59e-10, max 0.67  |
| NP SE4 (MW) | n=6116, mean(signed) 0.000329, mean|.| 0.000329, p50 2.36e-11, p90 7.64e-11, p99 1.9e-10, max 0.67  |
| hub NP SE4_BC (MW) | n=6116, mean(signed) 8.69e-12, mean|.| 2.86e-11, p50 0, p90 4.31e-11, p99 6.15e-10, max 1.96e-09  |
| hub NP SE4_NB (MW) | n=6116, mean(signed) -5.23e-13, mean|.| 5.51e-13, p50 0, p90 0, p99 2.87e-11, max 5.61e-11  |
| hub NP SE4_SP (MW) | n=6116, mean(signed) 0, mean|.| 0, p50 0, p90 0, p99 0, max 0  |
| hub NP SE3_SWL (MW) | n=6116, mean(signed) -1.46e-12, mean|.| 5.57e-12, p50 0, p90 0, p99 1.49e-10, max 1.46e-09  |
| hub NP SE3_KS (MW) | n=6116, mean(signed) 0, mean|.| 0, p50 0, p90 0, p99 0, max 0  |
| hub NP SE3_FS (MW) | n=6116, mean(signed) -6.25e-12, mean|.| 7.49e-12, p50 0, p90 2.83e-11, p99 1.07e-10, max 7.5e-10  |
| hub NP DK2_KO (MW) | n=6116, mean(signed) -6.87e-12, mean|.| 2.18e-11, p50 0, p90 1.97e-11, p99 5.82e-10, max 2.01e-09  |
| sum abs(absorbed), all absorbers + external hubs (MW) | n=6116, mean(signed) 1.07e-07, mean|.| 1.07e-07, p50 3.61e-11, p90 3.01e-10, p99 1.5e-09, max 0.000656  |

- QHs with abs price error > 0.01 / 1 / 5 EUR/MWh: 6081 / 0 / 0; with any absorber/external moved > 1 MW: 0
- dual fit stage 1 (SE3+SE4 residual) > 1e-3: 0; max abs(mu - mu_published): n=6116, mean(signed) 0.0354, mean|.| 0.0354, p50 0.0102, p90 0.0544, p99 0.467, max 15.9 EUR/MWh
- dual: max other-Nordic price residual n=6116, mean(signed) 0.462, mean|.| 0.462, p50 0.00901, p90 0.738, p99 10.1, max 26.2 EUR/MWh
- dual: max internal-HVDC KKT violation (ATC-line rent / ramping; closes that direction) n=6116, mean(signed) 631, mean|.| 631, p50 65, p90 1.56e+03, p99 1.7e+03, max 1.7e+03 EUR/MWh
- HVDC/external gates per QH: closed mean 2.51 (QHs with any closure 6054), wedged mean 10.24; QHs with an FB row dual > 1e4: 0
- runtime per QH (prepare + solve + 4 price solves): mean 0.145 s, p90 0.181 s

Worst 15 QHs by max abs price error:

| ts_utc | p_obs SE3/SE4 | model SE3/SE4 | range SE3 | range SE4 | NP err SE3/SE4 | dual | binding at NP0 (mu) |
|---|---|---|---|---|---|---|---|
| 2026-10-27 19:00 | 0.01/92.50 | -0.70/92.66 | [-1.78, 0.38] | [92.32, 93.01] | 0.0/-0.0 | published | AC_Minimum_SE3_SWL (1630.8); DK1_NL_EXP (1551.9); FL1_S5 (HAGESKRUV_4_FT14) (706.2); AC_Minimum_SE4_NB (116.7) |
| 2026-10-31 21:15 | 132.70/252.01 | 132.85/252.67 | [132.70, 133.00] | [252.00, 253.33] | 0.0/0.0 | published | AC_Minimum_SE3_SWL (1464.3); SVK_SNITT_3 (SE3) (192.8); FI_PTC_FI_EL_EXPORT (127.9); FL1_S5 (HAGESKRUV_4_FT14) (121.6) |
| 2026-10-21 21:45 | 25.55/90.01 | 25.77/90.67 | [25.55, 26.00] | [90.00, 91.33] | 0.0/-0.0 | published | AC_Minimum_SE3_SWL (1621.8); FL1_S5 (HAGESKRUV_4_FT14) (257.9); FL8_S2-4 (HALL_4_FT81) (131.8); L12697_103.270.443  100% 420 Klæbu-Surna + 420 Borgvik-Hasle + 420 Loviseholm-Halden (88.2) |
| 2026-10-15 02:00 | 54.38/152.02 | 54.67/152.67 | [54.38, 54.96] | [152.00, 153.33] | 0.0/-0.0 | published | AC_Minimum_SE3_SWL (1534.9); FL8_S2-4 (HALL_4_FT81) (569.6); FI_PTC_FI_EL_EXPORT (163.7); L12697_103.270.443  100% 420 Klæbu-Surna + 420 Borgvik-Hasle + 420 Loviseholm-Halden (41.9) |
| 2026-11-22 03:45 | 52.06/80.01 | 52.51/80.65 | [52.05, 52.97] | [80.00, 81.30] | 0.0/0.0 | published | CL1 S4 (CT13_Kättbo) - CL26_S4-6 (439.2); RL6 S4 (CT34_Hamra) - HEDENL_A400_S2+FL8_S2-4+CL3_S7 (192.8); DK2_SV_IMP (99.8); 15351_11  55% S Kvilldal 420 En1 X (Side 2) + 420 Loviseholm-Halden + 420 Borgvik-Hasle (75.0) |
| 2026-10-17 03:30 | 62.42/144.03 | 62.71/144.67 | [62.42, 63.00] | [144.00, 145.33] | 0.0/-0.0 | published | AC_Minimum_SE3_SWL (1543.0); FL8_S2-4 (HALL_4_FT81) (503.7); FI_PTC_FI_EL_EXPORT (97.6); L12697_103.270.443  100% 420 Klæbu-Surna + 420 Borgvik-Hasle + 420 Loviseholm-Halden (50.8) |
| 2026-10-14 05:45 | 81.22/158.04 | 81.53/158.67 | [81.22, 81.84] | [158.00, 159.33] | 0.0/0.0 | published | AC_Minimum_SE3_SWL (1547.3); FL8_S2-4 (HALL_4_FT81) (291.6); FL1_S5 (HAGESKRUV_4_FT14) (215.4); ACLineSegment ENDK DK1 E_EDR-KAE 1  F Terminal : F (136.7) |
| 2026-10-29 17:30 | 199.17/441.02 | 199.55/441.65 | [199.17, 199.93] | [441.02, 442.27] | 0.0/0.0 | published | AC_Minimum_SE3_SWL (1307.8); DK1_NL_EXP (1231.3); FL5_S3-4 (TIMMERSDALA_4_FT52) - CL26_S8+ZL3_S1+ZL8_S1+OL6_S3 (357.9); SVK_SNITT_3 (SE3) (294.3) |
| 2026-10-29 16:15 | 206.76/521.08 | 206.88/521.71 | [206.76, 207.00] | [521.08, 522.33] | 0.0/0.0 | published | AC_Minimum_SE3_SWL (1239.9); DK1_NL_EXP (1121.7); FL1_S5 (HAGESKRUV_4_FT14) (637.2); CL26_S8 (SKOGSSÄTER_4_CT16) (378.5) |
| 2026-10-17 01:45 | 61.43/142.02 | 61.66/142.64 | [61.43, 61.89] | [142.00, 143.29] | 0.0/0.0 | published | AC_Minimum_SE3_SWL (1545.3); FL8_S2-4 (HALL_4_FT81) (507.7); FI_PTC_FI_EL_EXPORT (110.1); L12697_103.270.443  100% 420 Klæbu-Surna + 420 Borgvik-Hasle + 420 Loviseholm-Halden (53.3) |
| 2026-10-21 07:15 | 80.12/204.02 | 80.56/204.64 | [80.12, 81.00] | [204.00, 205.28] | 0.0/-0.0 | published | AC_Minimum_SE3_SWL (1540.0); FL1_S5 (HAGESKRUV_4_FT14) (431.2); FL5_S3-4 (TIMMERSDALA_4_FT52) - CL26_S8+ZL3_S1+ZL8_S1+OL6_S3 (277.9); L16778_11  100% 420 Halden-Hasle + 100% 420 Borgvik-Hasle + 420 Klæbu-Surna (117.2) |
| 2026-11-15 08:15 | 42.05/68.02 | 42.37/68.63 | [42.04, 42.71] | [68.00, 69.27] | -0.0/0.0 | published | 13427_11  40% 420 Hasle-Langerud + Hasle    T6 Transformator P (92.5); 15351_11  55% S Ertsmyra 420 Pol1 X (Side 2) + 55% S Ertsmyra 420 Pol2 X (Side 2) + 420 Loviseholm-Halden + 420 Borgvik-Hasle (74.6); SVK_SNITT_3 (ÖST>VÄST) (65.2); L13461_11  55% 420 Nea-Klæbu + 420 Namsos-Ogndal + 300 Tunnsjødal-Verdal (54.9) |
| 2026-10-21 20:30 | 70.79/150.02 | 70.89/150.63 | [70.79, 71.00] | [150.00, 151.26] | 0.0/0.0 | published | AC_Minimum_SE3_SWL (1592.3); RL6_S2 (HALLSBERG_2_OT12) - FL5_S1-2 (1489.3); FL1_S5 (HAGESKRUV_4_FT14) (308.0); 15326_103  70% 420 Namsos-Ogndal + 300 Tunnsjødal-Verdal (67.8) |
| 2026-11-21 16:45 | 112.02/176.08 | 112.21/176.68 | [112.01, 112.42] | [176.04, 177.33] | 0.0/-0.0 | published | CL1 S4 (CT13_Kättbo) - CL26_S4-6 (531.9); SVK_SNITT_3 (ÖST>VÄST) (88.9); DK1_NL_EXP (44.7); DK2_SV_IMP (34.0) |
| 2026-10-20 18:30 | 89.99/190.09 | 89.99/190.69 | [89.99, 90.00] | [190.05, 191.33] | 0.0/0.0 | published | AC_Minimum_SE3_SWL (1529.4); FL1_S5 (HAGESKRUV_4_FT14) (452.6); CL7_S3-4 (GUSTAFS_4_CT72) - CL26_S4-6 (237.7); FL8_S2-4 (HALL_4_FT81) (121.7) |

### (ii) Step-5 facts: added SE4 MW 0..3000

**2026-12-04 15:45 UTC** — binding at 0: SVK_SNITT_3 (ÖST>VÄST) [PTC] (771.3); 15326_11  65% 420 Namsos-Ogndal + 300 Tunnsjødal-Verdal [CNE] (295.5); FI_PTC_FI_EL_EXPORT [PTC] (250.9); AC_Minimum_NO2_NK [AC] (104.6); CL7 S1-2 (CT172_Tovåsen) [CNE] (55.6); FI_PTC_RAC_SE1-FI [PTC] (24.2); FL6 S5-6 (FT64_Hemsjö) - FL24_S1-2 [CNE] (20.2); DK1_NL_IMP [PTC] (14.4). dNP_SE4/da (0->200 MW) = 0.95

| added SE4 MW | SE3 | SE4 | spread | NP SE3 | NP SE4 | absorbed (MW) |
|---|---|---|---|---|---|---|
| 0 | 407.61 | 745.83 | 338.22 | -4321 | -1987 |  |
| 200 | 404.83 | 743.29 | 338.47 | -4340 | -1797 | SE1 100; SE2 -47; NO1 10; NO2 50; NO3 -114; NO4 -32; DK2 100; NO2_ND 103 |
| 500 | 395.24 | 721.79 | 326.55 | -4356 | -1529 | SE1 100; SE2 -143; NO1 50; NO2 31; NO4 2; DK2 130; SE4_BC 73; DK2_KO 129; NO2_ND 52 |
| 1000 | 395.05 | 721.07 | 326.02 | -4356 | -1029 | SE1 92; SE2 -150; NO1 50; NO2 50; NO4 10; DK1 50; DK2 150; SE4_BC 520; DK2_KO 109; DK1_DE -50; NO2_ND 94 |
| 1500 | 371.34 | 655.00 | 283.66 | -4474 | -634 | SE1 -222; SE2 -300; NO1 50; NO2 50; NO3 425; NO4 206; NO5 50; FI -5; DK1 50; DK2 150; SE4_BC 615; DK2_KO 109; DK1_DE -50; NO2_ND 72 |
| 2000 | 360.92 | 627.46 | 266.54 | -4544 | -181 | SE1 -300; SE2 -263; NO1 100; NO2 52; NO3 393; NO4 219; NO5 50; FI -5; DK1 50; DK2 150; SE4_BC 615; SE4_NB 360; DK2_KO 109; DK1_DE -50; NO2_ND 104 |
| 3000 | 343.63 | 581.96 | 238.34 | -4659 | 747 | SE1 -400; SE2 -223; NO1 150; NO2 178; NO3 329; NO4 236; NO5 50; FI -6; DK1 50; DK2 159; SE4_BC 615; SE4_NB 1105; DK2_KO 100; DK1_DE -50; NO2_ND 104 |

**2026-11-09 16:15 UTC** — binding at 0: CL7_S3-4 (GUSTAFS_4_CT72) - CL22_S5-6 [CNE] (1517.3); CL3_S7 (ÅKER_4_CT30) [CNE] (1409.8); FI_PTC_FI_EL_EXPORT [PTC] (385.9); AC_Maximum_SE4_NB [AC] (107.4); L13704_183  70% 420 Namsos-Ogndal + 300 Tunnsjødal-Verdal [CNE] (84.9); DK1_NL_IMP [PTC] (47.0); AC_Maximum_SE3_SWL [AC] (22.6). dNP_SE4/da (0->200 MW) = 0.96

| added SE4 MW | SE3 | SE4 | spread | NP SE3 | NP SE4 | absorbed (MW) |
|---|---|---|---|---|---|---|
| 0 | 434.11 | 680.41 | 246.29 | -4040 | -2026 |  |
| 200 | 433.86 | 680.00 | 246.14 | -4051 | -1834 | SE2 -45; NO2 19; NO4 5; DK2_KO 150; NO2_ND 52 |
| 500 | 433.71 | 679.70 | 245.99 | -4051 | -1534 | SE1 -50; SE2 -50; NO1 50; NO2 50; NO3 -33; NO4 34; NO5 50; FI -50; DK2 50; DK2_KO 300; NO2_ND 130 |
| 1000 | 433.22 | 678.76 | 245.53 | -4051 | -1034 | SE1 -100; SE2 -100; NO1 91; NO2 100; NO3 -83; NO4 68; NO5 100; FI -100; DK2 50; DK2_KO 645; NO2_ND 310 |
| 1500 | 429.55 | 672.86 | 243.31 | -4064 | -542 | SE1 -100; SE2 -200; NO1 50; NO2 213; NO3 -166; NO4 88; NO5 100; FI -143; DK2 52; SE4_BC 251; DK2_KO 643; NO2_ND 671 |
| 2000 | 408.62 | 640.22 | 231.60 | -4116 | -90 | SE1 -100; SE2 -307; NO1 -376; NO2 693; NO3 -136; NO4 83; NO5 100; FI -100; DK2 100; SE4_BC 585; DK2_KO 595; NO2_ND 723 |
| 3000 | 367.03 | 578.15 | 211.12 | -4289 | 806 | SE1 -100; SE2 -892; NO1 -300; NO2 622; NO3 -150; NO4 512; NO5 421; FI -100; DK2 150; SE4_BC 956; SE4_NB 195; DK2_KO 545; NO2_ND 723 |

**2026-11-10 07:30 UTC** — binding at 0: CL7_S3-4 (GUSTAFS_4_CT72) - CL22_S5-6 [CNE] (1294.8); CL3_S7 (ÅKER_4_CT30) [CNE] (1211.0); SVK_SWEPOL (PL->SE4) [PTC] (621.4); FI_PTC_FI_EL_EXPORT [PTC] (460.7); PowerTransformer ENDK DK1 ASR KT51  1 Terminal : P [CNE] (410.9); L13704_183  70% 420 Namsos-Ogndal + 300 Tunnsjødal-Verdal [CNE] (85.2); DK2_VE_IMP [PTC] (71.2); 16146_11  65% 420 Klæbu-Surna + 300 Klæbu-Orkdal [CNE] (24.2); DK1_NL_IMP [PTC] (21.6); AC_Maximum_SE3_SWL [AC] (19.0); AC_Minimum_NO2_NK [AC] (0.1). dNP_SE4/da (0->200 MW) = 0.96

| added SE4 MW | SE3 | SE4 | spread | NP SE3 | NP SE4 | absorbed (MW) |
|---|---|---|---|---|---|---|
| 0 | 384.06 | 594.96 | 210.90 | -4008 | -2051 |  |
| 200 | 383.13 | 593.43 | 210.30 | -4017 | -1859 | SE1 -10; NO2 50; NO3 -148; NO4 -10; NO5 50; DK2 50; NO2_ND 201 |
| 500 | 381.69 | 591.17 | 209.49 | -4030 | -1559 | SE1 -25; NO1 6; NO2 150; NO3 -336; NO4 -24; NO5 100; DK1 50; DK2 150; DK1_DE -27; NO2_ND 426 |
| 1000 | 375.22 | 581.12 | 205.90 | -4070 | -1075 | SE1 -50; NO1 -218; NO2 250; NO3 -316; NO4 -13; FI -48; DK1 200; DK2 512; DK1_DE -109; NO2_ND 708 |
| 1500 | 362.44 | 561.11 | 198.68 | -4153 | -614 | SE1 -76; NO1 -500; NO2 379; NO3 -297; NO4 -3; NO5 169; FI -100; DK1 219; DK2 900; DK1_DE -119; NO2_ND 723 |
| 2000 | 332.19 | 513.26 | 181.07 | -4351 | -226 | SE1 -200; SE2 -200; NO1 -450; NO2 344; NO3 -306; NO4 300; NO5 343; FI -224; DK1 219; DK2 900; SE4_BC 155; DK1_DE -119; NO2_ND 723 |
| 3000 | 313.96 | 487.12 | 173.16 | -4479 | 717 | SE1 -350; SE2 -362; NO1 -350; NO2 350; NO3 -317; NO4 617; NO5 450; FI -350; DK1 219; DK2 900; SE4_BC 917; DK1_DE -119; NO2_ND 694 |


---

# Round 2 (review-15c-2): central = ModelParams() defaults (KS/SP free, ext "stuck", realised link caps/outages, depth-scaled e, e_dk/e_cont from flows)

## `15b-dr-r2`: 15B + DR, round-2 model (r2)

### (i) Baseline, added = 0

QHs: 6116; status: ok 6116; dual source: published 6116

| quantity | error distribution (model − observed) |
|---|---|
| SE3 price (EUR/MWh) | n=6116, mean(signed) 0.116, mean|.| 0.118, p50 0.0797, p90 0.285, p99 0.473, max 0.839  |
| SE4 price (EUR/MWh) | n=6116, mean(signed) 0.158, mean|.| 0.16, p50 0.127, p90 0.35, p99 0.54, max 0.773  |
| NP SE3 (MW) | n=6116, mean(signed) 0.000496, mean|.| 0.000715, p50 3.27e-11, p90 1.29e-10, p99 1.58e-10, max 2.84  |
| NP SE4 (MW) | n=6116, mean(signed) -0.000496, mean|.| 0.000715, p50 1.91e-11, p90 6.91e-11, p99 1.76e-10, max 2.84  |
| hub NP SE4_BC (MW) | n=6116, mean(signed) 9.59e-13, mean|.| 5.89e-12, p50 0, p90 0, p99 1.95e-10, max 8.55e-10  |
| hub NP SE4_NB (MW) | n=6116, mean(signed) -2.18e-14, mean|.| 2.18e-14, p50 0, p90 0, p99 0, max 1.01e-10  |
| hub NP SE4_SP (MW) | n=6116, mean(signed) -1.88e-14, mean|.| 2.97e-13, p50 0, p90 0, p99 9.95e-12, max 1.53e-10  |
| hub NP SE3_SWL (MW) | n=6116, mean(signed) -2.06e-12, mean|.| 5.09e-12, p50 0, p90 0, p99 1.69e-10, max 9.9e-10  |
| hub NP SE3_KS (MW) | n=6116, mean(signed) -3.59e-13, mean|.| 3.65e-13, p50 0, p90 0, p99 0, max 3.77e-10  |
| hub NP SE3_FS (MW) | n=6116, mean(signed) -6.6e-12, mean|.| 8.92e-12, p50 0, p90 3.11e-11, p99 1.58e-10, max 7.14e-10  |
| hub NP DK2_KO (MW) | n=6116, mean(signed) -1.14e-12, mean|.| 5.07e-12, p50 0, p90 0, p99 1.45e-10, max 8.95e-10  |
| sum abs(absorbed), all absorbers + external hubs (MW) | n=6116, mean(signed) 6.63e-11, mean|.| 6.63e-11, p50 2.64e-11, p90 1.65e-10, p99 6.49e-10, max 2.07e-09  |

- QHs with abs price error > 0.01 / 1 / 5 EUR/MWh: 6083 / 0 / 0; with any absorber/external moved > 1 MW: 0
- dual fit stage 1 (SE3+SE4 residual) > 1e-3: 0; max abs(mu - mu_published): n=6116, mean(signed) 0.0354, mean|.| 0.0354, p50 0.0102, p90 0.0544, p99 0.467, max 15.9 EUR/MWh
- dual: max other-Nordic price residual n=6116, mean(signed) 0.462, mean|.| 0.462, p50 0.00901, p90 0.738, p99 10.1, max 26.2 EUR/MWh
- dual: max internal-HVDC KKT violation (ATC-line rent / ramping; closes that direction) n=6116, mean(signed) 631, mean|.| 631, p50 65, p90 1.56e+03, p99 1.7e+03, max 1.7e+03 EUR/MWh
- HVDC/external gates per QH: closed mean 6.08 (QHs with any closure 6115), wedged mean 7.73; QHs with an FB row dual > 1e4: 0
- runtime per QH (prepare + solve + 4 price solves): mean 0.176 s, p90 0.222 s

Worst 15 QHs by max abs price error:

| ts_utc | p_obs SE3/SE4 | model SE3/SE4 | range SE3 | range SE4 | NP err SE3/SE4 | dual | binding at NP0 (mu) |
|---|---|---|---|---|---|---|---|
| 2026-10-27 19:00 | 0.01/92.50 | -0.83/92.61 | [-1.95, 0.30] | [92.16, 93.06] | 0.0/-0.0 | published | AC_Minimum_SE3_SWL (1630.8); DK1_NL_EXP (1551.9); FL1_S5 (HAGESKRUV_4_FT14) (706.2); AC_Minimum_SE4_NB (116.7) |
| 2026-12-04 07:00 | 473.10/669.85 | 473.88/670.41 | [473.10, 474.67] | [669.85, 670.98] | 0.0/0.0 | published | CL7 S3-4 (CT72_Gustafs) - CL22_S5-6 (1484.6); SVK_SNITT_3 (ÖST>VÄST) (360.0); FI_PTC_RAC_SE1-FI (195.1); DK2_SV_IMP (45.6) |
| 2026-11-10 07:15 | 369.44/575.38 | 369.60/576.15 | [369.44, 369.76] | [575.35, 576.95] | 0.0/0.0 | published | CL7_S3-4 (GUSTAFS_4_CT72) - CL22_S5-6 (1259.8); CL3_S7 (ÅKER_4_CT30) (1176.8); SVK_SWEPOL (SE4->PL) (1099.1); FI_PTC_FI_EL_EXPORT (419.4) |
| 2026-11-10 07:30 | 384.03/594.93 | 384.16/595.67 | [384.00, 384.32] | [594.93, 596.42] | 0.0/0.0 | published | CL7_S3-4 (GUSTAFS_4_CT72) - CL22_S5-6 (1295.0); CL3_S7 (ÅKER_4_CT30) (1211.3); SVK_SWEPOL (SE4->PL) (1078.6); FI_PTC_FI_EL_EXPORT (462.6) |
| 2026-12-04 17:30 | 402.32/671.90 | 403.06/672.49 | [402.32, 403.80] | [671.90, 673.09] | -0.0/0.0 | published | CL7 S1-2 (CT172_Tovåsen) (620.1); SVK_SNITT_3 (ÖST>VÄST) (593.1); 15326_11  65% 420 Namsos-Ogndal + 300 Tunnsjødal-Verdal (203.6); FI_PTC_FI_EL_EXPORT (194.9) |
| 2026-12-04 08:00 | 456.29/647.61 | 457.02/648.07 | [456.29, 457.76] | [647.61, 648.54] | 0.0/0.0 | published | CL7 S1-2 (CT172_Tovåsen) (1682.7); SVK_SNITT_3 (ÖST>VÄST) (362.4); FI_PTC_FI_EL_EXPORT (83.5); FI_PTC_RAC_SE1-FI (74.3) |
| 2026-12-04 15:45 | 407.50/745.80 | 408.23/746.36 | [407.50, 408.96] | [745.71, 747.01] | 0.0/-0.0 | published | SVK_SNITT_3 (ÖST>VÄST) (771.1); 15326_11  65% 420 Namsos-Ogndal + 300 Tunnsjødal-Verdal (295.7); FI_PTC_FI_EL_EXPORT (252.8); CL7 S1-2 (CT172_Tovåsen) (56.8) |
| 2026-12-04 18:00 | 400.06/666.34 | 400.77/666.93 | [400.00, 401.53] | [666.34, 667.53] | 0.0/-0.0 | published | CL7 S1-2 (CT172_Tovåsen) (607.8); SVK_SNITT_3 (ÖST>VÄST) (590.1); FI_PTC_FI_EL_EXPORT (232.6); 15326_11  65% 420 Namsos-Ogndal + 300 Tunnsjødal-Verdal (196.5) |
| 2026-12-04 14:45 | 401.51/721.92 | 402.19/722.46 | [401.51, 402.87] | [721.92, 723.00] | 0.0/0.0 | published | SVK_SNITT_3 (ÖST>VÄST) (720.7); 15326_11  65% 420 Namsos-Ogndal + 300 Tunnsjødal-Verdal (180.2); FI_PTC_FI_EL_EXPORT (178.0); CL7 S1-2 (CT172_Tovåsen) (143.5) |
| 2026-12-04 15:00 | 450.49/715.51 | 451.17/716.04 | [450.38, 451.95] | [715.36, 716.72] | 0.0/0.0 | published | CL7 S1-2 (CT172_Tovåsen) (1076.4); SVK_SNITT_3 (ÖST>VÄST) (548.9); FI_PTC_FI_EL_EXPORT (225.1); 15326_11  65% 420 Namsos-Ogndal + 300 Tunnsjødal-Verdal (193.5) |
| 2026-11-05 10:15 | 100.00/210.01 | 100.00/210.67 | [100.00, 100.00] | [210.00, 211.33] | 0.0/0.0 | published | RL6_S2 (HALLSBERG_2_OT12) - FL5_S1-2 (2166.7); AC_Minimum_SE3_SWL (1538.9); FL1_S5 (HAGESKRUV_4_FT14) (275.5); CL3_S7 (ÅKER_4_CT30) (225.0) |
| 2026-10-21 21:45 | 25.55/90.01 | 25.77/90.67 | [25.55, 26.00] | [90.00, 91.33] | 0.0/0.0 | published | AC_Minimum_SE3_SWL (1621.8); FL1_S5 (HAGESKRUV_4_FT14) (257.9); FL8_S2-4 (HALL_4_FT81) (131.8); L12697_103.270.443  100% 420 Klæbu-Surna + 420 Borgvik-Hasle + 420 Loviseholm-Halden (88.2) |
| 2026-11-22 03:45 | 52.06/80.01 | 52.48/80.66 | [52.03, 52.94] | [80.00, 81.32] | 0.0/0.0 | published | CL1 S4 (CT13_Kättbo) - CL26_S4-6 (439.2); RL6 S4 (CT34_Hamra) - HEDENL_A400_S2+FL8_S2-4+CL3_S7 (192.8); DK2_SV_IMP (99.8); 15351_11  55% S Kvilldal 420 En1 X (Side 2) + 420 Loviseholm-Halden + 420 Borgvik-Hasle (75.0) |
| 2026-10-22 20:30 | 98.39/190.02 | 98.70/190.67 | [98.39, 99.00] | [190.00, 191.33] | 0.0/0.0 | published | AC_Minimum_SE3_SWL (1533.8); RL6_S2 (HALLSBERG_2_OT12) - FL5_S1-2 (888.8); FL1_S5 (HAGESKRUV_4_FT14) (251.5); CL7_S3-4 (GUSTAFS_4_CT72) - CL26_S4-6 (195.3) |
| 2026-11-20 19:45 | 119.16/172.02 | 119.37/172.67 | [119.16, 119.59] | [172.00, 173.33] | 0.0/0.0 | published | CL1 S4 (CT13_Kättbo) - CL26_S4-6 (506.3); FI_PTC_FI_EL_EXPORT (128.8); SVK_SNITT_3 (ÖST>VÄST) (69.7); DK2_SV_IMP (38.3) |

### (ii) Step-5 facts: added SE4 MW 0..3000

**2026-12-04 15:45 UTC** — binding at 0: SVK_SNITT_3 (ÖST>VÄST) [PTC] (769.7); 15326_11  65% 420 Namsos-Ogndal + 300 Tunnsjødal-Verdal [CNE] (296.7); CL7 S1-2 (CT172_Tovåsen) [CNE] (67.0); FI_PTC_RAC_SE1-FI [PTC] (23.7); FL6 S5-6 (FT64_Hemsjö) - FL24_S1-2 [CNE] (20.6). dNP_SE4/da (0->200 MW) = 0.98

| added SE4 MW | SE3 | SE4 | spread | NP SE3 | NP SE4 | absorbed (MW) |
|---|---|---|---|---|---|---|
| 0 | 408.23 | 746.36 | 338.13 | -4321 | -1987 |  |
| 200 | 404.64 | 743.01 | 338.36 | -4331 | -1792 | SE1 47; NO1 50; NO2 73; NO3 -100; NO4 -23; DK2 50; DK2_KO 88 |
| 500 | 395.19 | 721.57 | 326.38 | -4339 | -1508 | SE1 49; SE2 -100; NO1 50; NO2 50; NO4 15; NO5 45; DK2 50; SE4_BC 95; DK2_KO 209 |
| 1000 | 392.61 | 713.51 | 320.90 | -4341 | -1016 | SE2 -140; NO1 50; NO2 50; NO3 100; NO4 55; NO5 40; FI -1; DK2 50; SE4_BC 431; SE4_SP 109; DK2_KO 209 |
| 1500 | 389.77 | 704.37 | 314.60 | -4346 | -524 | SE1 -50; SE2 -200; NO1 118; NO2 100; NO3 179; NO4 104; NO5 50; FI -3; DK2 50; SE4_BC 431; SE4_SP 450; DK2_KO 209 |
| 2000 | 387.03 | 696.23 | 309.20 | -4349 | -28 | SE1 -71; SE2 -286; NO1 178; NO2 150; NO3 250; NO4 150; NO5 100; FI -4; DK2 50; SE4_BC 431; SE4_SP 774; DK2_KO 209 |
| 3000 | 322.41 | 525.75 | 203.34 | -4684 | 806 | SE1 -150; SE2 -50; NO1 238; NO2 200; NO3 555; NO4 352; NO5 50; FI -662; DK2 50; SE4_BC 431; SE4_NB 400; SE4_SP 806; DK2_KO 209 |

**2026-11-09 16:15 UTC** — binding at 0: CL7_S3-4 (GUSTAFS_4_CT72) - CL22_S5-6 [CNE] (1518.8); CL3_S7 (ÅKER_4_CT30) [CNE] (1410.7); AC_Maximum_SE3_SWL [AC] (706.3); L13704_183  70% 420 Namsos-Ogndal + 300 Tunnsjødal-Verdal [CNE] (83.4). dNP_SE4/da (0->200 MW) = 0.98

| added SE4 MW | SE3 | SE4 | spread | NP SE3 | NP SE4 | absorbed (MW) |
|---|---|---|---|---|---|---|
| 0 | 434.17 | 680.56 | 246.38 | -4040 | -2026 |  |
| 200 | 433.14 | 678.75 | 245.61 | -4045 | -1830 | SE2 -50; NO1 150; NO2 150; NO3 -26; NO4 50; NO5 50; FI -138; DK2 4 |
| 500 | 431.16 | 675.50 | 244.33 | -4045 | -1530 | SE1 -43; SE2 -100; NO1 300; NO2 397; NO3 -117; NO4 100; NO5 150; FI -246; DK2 50 |
| 1000 | 428.72 | 671.62 | 242.90 | -4052 | -1034 | SE1 -50; SE2 -100; NO1 300; NO2 492; NO3 -185; NO4 95; NO5 185; FI -247; DK2 150; SE4_BC 341 |
| 1500 | 419.83 | 657.73 | 237.90 | -4065 | -546 | SE1 -50; SE2 -150; NO1 63; NO2 750; NO3 -169; NO4 94; NO5 200; FI -239; DK1 261; DK2 350; SE4_BC 341 |
| 2000 | 409.51 | 641.59 | 232.07 | -4078 | -58 | SE1 -50; SE2 -200; NO1 -200; NO2 1100; NO3 -150; NO4 93; NO5 177; FI -229; DK1 339; DK2 350; SE4_BC 694 |
| 3000 | 380.62 | 596.07 | 215.45 | -4130 | 906 | SE1 -50; SE2 -400; NO1 -383; NO2 1424; NO3 -141; NO4 362; NO5 300; FI -386; DK1 339; DK2 350; SE4_BC 772; SE4_SP 650 |

**2026-11-10 07:30 UTC** — binding at 0: CL7_S3-4 (GUSTAFS_4_CT72) - CL22_S5-6 [CNE] (1295.0); CL3_S7 (ÅKER_4_CT30) [CNE] (1211.2); PowerTransformer ENDK DK1 ASR KT51  1 Terminal : P [CNE] (410.8); SVK_SWEPOL (PL->SE4) [PTC] (133.8); L13704_183  70% 420 Namsos-Ogndal + 300 Tunnsjødal-Verdal [CNE] (84.2); 16146_11  65% 420 Klæbu-Surna + 300 Klæbu-Orkdal [CNE] (25.8); AC_Maximum_SE3_SWL [AC] (19.0). dNP_SE4/da (0->200 MW) = 0.98

| added SE4 MW | SE3 | SE4 | spread | NP SE3 | NP SE4 | absorbed (MW) |
|---|---|---|---|---|---|---|
| 0 | 384.16 | 595.67 | 211.51 | -4008 | -2051 |  |
| 200 | 382.03 | 591.82 | 209.79 | -4018 | -1855 | NO1 79; NO2 150; NO3 -154; NO4 -14; NO5 50; FI 2; DK1 50; DK2 50; DK1_DE -27 |
| 500 | 378.00 | 585.63 | 207.63 | -4041 | -1559 | NO1 100; NO2 400; NO3 -345; NO4 -29; NO5 147; FI -9; DK1 100; DK2 150; DK1_DE -54 |
| 1000 | 368.25 | 570.19 | 201.95 | -4093 | -1071 | NO1 -150; NO2 700; NO3 -324; NO4 -18; NO5 124; FI -98; DK1 231; DK2 370; DK1_DE 58 |
| 1500 | 354.00 | 547.87 | 193.87 | -4171 | -607 | NO1 -550; NO2 1122; NO3 -293; NO4 -4; NO5 182; FI -199; DK1 300; DK2 700; DK1_DE 20 |
| 2000 | 332.00 | 513.14 | 181.14 | -4290 | -158 | SE1 -50; SE2 -50; NO1 -500; NO2 1137; NO3 -300; NO4 242; NO5 258; FI -450; DK1 400; DK2 821; SE4_BC 132; DK1_DE -34 |
| 3000 | 285.34 | 448.72 | 163.38 | -4541 | 747 | SE1 -100; SE2 -184; NO1 -421; NO2 1105; NO3 -310; NO4 558; NO5 400; FI -750; DK1 400; DK2 821; SE4_BC 771; SE4_NB 4; DK1_DE -34 |

### (iii) Response on random QHs

300 QHs, added [0, 200, 250, 500, 750, 1000, 1250, 1500, 1750, 2000, 2250, 2500, 2750, 3000] MW, one zone at a time (failed solves: 0).

- added SE4: own-price increases 0 of 3900 steps (max 0); cross-price increases 168 steps in 66 QHs (max 11.6, median 0.35 EUR/MWh per grid step)
- added SE3: own-price increases 0 of 3900 steps (max 0); cross-price increases 346 steps in 133 QHs (max 30.8, median 0.399 EUR/MWh per grid step)
- SE3 change at added SE4 +1000 MW: rises > 1 EUR/MWh in 8 of 300 QHs, falls > 1 in 262; mean -10.5; peak QHs (SE4 > 300 at 0, n=45): mean -12.5, rises > 1 in 0
- SE3 change at added SE4 +2000 MW: rises > 1 EUR/MWh in 10 of 300 QHs, falls > 1 in 280; mean -24.6; peak QHs (SE4 > 300 at 0, n=45): mean -28.4, rises > 1 in 1

- dNP_SE4/da_SE4 at 0->200 MW (15B: observed 0.63–0.81 MW/MW, 0.74 overall): all 300 QHs mean 0.94, p10/50/90 0.86/0.97/0.99; QHs with SE4 > 200 EUR/MWh (168): mean 0.96, median 0.97

- QHs x steps with an FB row dual > 1e4: 0 of 8400
- M5: SE4 rises > 1 EUR/MWh when +2000 MW SE3 is added on top of +1000 MW SE4: 5.3% of 300 QHs (> 5: 3.7%; mean change -25.6)
- M5: SE4 rises > 1 EUR/MWh when +4000 MW SE3 is added on top of +1000 MW SE4: 4.3% of 300 QHs (> 5: 3.7%; mean change -51.2)
- M5: SE4 rises > 1 EUR/MWh when +2000 MW SE3 is added on top of +2000 MW SE4: 2.3% of 300 QHs (> 5: 1.7%; mean change -32.4)
- M5: SE4 rises > 1 EUR/MWh when +4000 MW SE3 is added on top of +2000 MW SE4: 2.7% of 300 QHs (> 5: 2.0%; mean change -57.2)
| added MW (zone) | SE4 near floor | SE4 <= 0 | SE3 near floor | SE3 <= 0 | SE4 spill > 1 MW | added wind curtailed > 1 MW (share; mean MW) |
|---|---|---|---|---|---|---|
| 500 (SE4) | 0.7% | 1.0% | 0.7% | 2.0% | 0.0% | 0.0%; 0 |
| 1000 (SE4) | 1.7% | 2.3% | 1.3% | 4.0% | 0.0% | 0.0%; 0 |
| 2000 (SE4) | 3.3% | 4.0% | 1.7% | 4.0% | 0.0% | 0.7%; 2 |
| 3000 (SE4) | 7.3% | 10.0% | 3.3% | 6.0% | 0.0% | 2.3%; 17 |
| 500 (SE3) | 0.7% | 1.0% | 2.3% | 4.0% | 0.0% | 0.0%; 0 |
| 1000 (SE3) | 1.0% | 1.7% | 4.0% | 5.3% | 0.0% | 0.0%; 0 |
| 2000 (SE3) | 1.7% | 2.3% | 8.0% | 8.7% | 0.0% | 0.0%; 0 |
| 3000 (SE3) | 1.7% | 3.3% | 11.3% | 11.7% | 0.0% | 0.0%; 0 |

### (iv) Added SE4 MW needed vs step 5 / step 14 (expensive QHs)

status: ok 300

| quantity | distribution (MW) |
|---|---|
| model_mw_to_se3_plus_1 | n=300 (finite 300), mean 3704, p10/25/50/75/90 1240/2266/3652/5195/6299 |
| model_mw_to_spread_10 | n=300 (finite 300), mean 3228, p10/25/50/75/90 859/1758/3271/4609/5449 |
| headroom_mw | n=300 (finite 300), mean 814, p10/25/50/75/90 300/300/300/1252/2032 |
| export_headroom_fb_mw | n=300 (finite 300), mean 514, p10/25/50/75/90 0/0/0/952/1732 |
| beta14_to_spread_10_mw | n=300 (finite 300), mean 6272, p10/25/50/75/90 1535/3165/6423/8857/11049 |
| beta14_to_se3_mw | n=300 (finite 300), mean 7181, p10/25/50/75/90 2444/4074/7332/9766/11958 |

15D headline metrics (expensive QHs, added SE4 only):

| added SE4 | mean dSE4 (EUR/MWh) | mean dSE3 | share with spread <= 10 (removed) |
|---|---|---|---|
| +500 MW | -15.3 | -6.3 | 5.0% |
| +1000 MW | -30.7 | -12.2 | 13.3% |
| +2000 MW | -65.0 | -27.2 | 27.7% |
| +3000 MW | -102.0 | -45.2 | 46.3% |

spread <= 10 reached with SE3 or SE4 near its curve floor: 0 QHs

finite & beta>0 (300 QHs): corr(model, beta-14) 0.19; median ratio model/beta-14 0.49; implied mean beta (spread-10)/MW = 0.0224 (median)

## `15b-dr-r2-ksfixed`: 15B + DR, round-2 model (r2-ksfixed)

### (ii) Step-5 facts: added SE4 MW 0..3000

**2026-12-04 15:45 UTC** — binding at 0: SVK_SNITT_3 (ÖST>VÄST) [PTC] (769.7); 15326_11  65% 420 Namsos-Ogndal + 300 Tunnsjødal-Verdal [CNE] (296.7); CL7 S1-2 (CT172_Tovåsen) [CNE] (67.0); FI_PTC_RAC_SE1-FI [PTC] (23.7); FL6 S5-6 (FT64_Hemsjö) - FL24_S1-2 [CNE] (20.6). dNP_SE4/da (0->200 MW) = 0.98

| added SE4 MW | SE3 | SE4 | spread | NP SE3 | NP SE4 | absorbed (MW) |
|---|---|---|---|---|---|---|
| 0 | 408.23 | 746.36 | 338.13 | -4321 | -1987 |  |
| 200 | 404.64 | 743.01 | 338.36 | -4331 | -1792 | SE1 47; NO1 50; NO2 73; NO3 -100; NO4 -23; DK2 50; DK2_KO 88 |
| 500 | 395.19 | 721.57 | 326.38 | -4339 | -1508 | SE1 49; SE2 -100; NO1 50; NO2 50; NO4 15; NO5 45; DK2 50; SE4_BC 95; DK2_KO 209 |
| 1000 | 389.84 | 704.74 | 314.90 | -4346 | -1024 | SE1 -50; SE2 -200; NO1 98; NO2 50; NO3 200; NO4 103; NO5 50; FI -3; DK2 50; SE4_BC 431; DK2_KO 209 |
| 1500 | 350.42 | 597.28 | 246.86 | -4536 | -608 | SE1 -200; SE2 -343; NO1 112; NO2 100; NO3 405; NO4 201; NO5 50; FI -5; DK2 50; SE4_BC 431; SE4_NB 154; DK2_KO 209 |
| 2000 | 328.00 | 542.21 | 214.21 | -4655 | -171 | SE1 -89; SE2 50; NO1 183; NO2 200; NO3 450; NO4 258; NO5 50; FI -660; DK2 50; SE4_BC 431; SE4_NB 350; DK2_KO 209 |
| 3000 | 284.00 | 411.49 | 127.49 | -4899 | 637 | SE1 -550; SE2 -769; NO1 50; NO2 -100; NO3 1600; NO4 980; NO5 21; FI -675; DK2 50; SE4_BC 431; SE4_NB 800; DK2_KO 209 |

**2026-11-09 16:15 UTC** — binding at 0: CL7_S3-4 (GUSTAFS_4_CT72) - CL22_S5-6 [CNE] (1518.1); CL3_S7 (ÅKER_4_CT30) [CNE] (1410.0); AC_Maximum_SE3_SWL [AC] (705.9); L13704_183  70% 420 Namsos-Ogndal + 300 Tunnsjødal-Verdal [CNE] (83.4). dNP_SE4/da (0->200 MW) = 0.98

| added SE4 MW | SE3 | SE4 | spread | NP SE3 | NP SE4 | absorbed (MW) |
|---|---|---|---|---|---|---|
| 0 | 434.17 | 680.56 | 246.38 | -4040 | -2026 |  |
| 200 | 433.14 | 678.75 | 245.61 | -4045 | -1830 | SE2 -50; NO1 150; NO2 150; NO3 -26; NO4 50; NO5 50; FI -138; DK2 4 |
| 500 | 431.16 | 675.50 | 244.33 | -4045 | -1530 | SE1 -43; SE2 -100; NO1 300; NO2 397; NO3 -117; NO4 100; NO5 150; FI -246; DK2 50 |
| 1000 | 428.72 | 671.62 | 242.90 | -4052 | -1034 | SE1 -50; SE2 -100; NO1 300; NO2 492; NO3 -185; NO4 95; NO5 185; FI -247; DK2 150; SE4_BC 341 |
| 1500 | 419.83 | 657.73 | 237.90 | -4065 | -546 | SE1 -50; SE2 -150; NO1 63; NO2 750; NO3 -169; NO4 94; NO5 200; FI -239; DK1 261; DK2 350; SE4_BC 341 |
| 2000 | 409.51 | 641.59 | 232.07 | -4078 | -58 | SE1 -50; SE2 -200; NO1 -200; NO2 1100; NO3 -150; NO4 93; NO5 177; FI -229; DK1 339; DK2 350; SE4_BC 694 |
| 3000 | 322.49 | 517.18 | 194.69 | -4438 | 806 | SE1 -19; SE2 -900; NO1 -286; NO2 1401; NO3 -151; NO4 573; NO5 400; FI -300; DK1 300; DK2 389; SE4_BC 772; SE4_NB 250 |

**2026-11-10 07:30 UTC** — binding at 0: CL7_S3-4 (GUSTAFS_4_CT72) - CL22_S5-6 [CNE] (1295.3); CL3_S7 (ÅKER_4_CT30) [CNE] (1211.3); SVK_SWEPOL (PL->SE4) [PTC] (621.5); PowerTransformer ENDK DK1 ASR KT51  1 Terminal : P [CNE] (411.5); L13704_183  70% 420 Namsos-Ogndal + 300 Tunnsjødal-Verdal [CNE] (84.5); DK2_VE_IMP [PTC] (71.3); 16146_11  65% 420 Klæbu-Surna + 300 Klæbu-Orkdal [CNE] (24.6); AC_Maximum_SE3_SWL [AC] (19.0). dNP_SE4/da (0->200 MW) = 0.98

| added SE4 MW | SE3 | SE4 | spread | NP SE3 | NP SE4 | absorbed (MW) |
|---|---|---|---|---|---|---|
| 0 | 384.16 | 595.67 | 211.51 | -4008 | -2051 |  |
| 200 | 382.03 | 591.82 | 209.79 | -4018 | -1855 | NO1 79; NO2 150; NO3 -154; NO4 -14; NO5 50; FI 2; DK1 50; DK2 50; DK1_DE -27 |
| 500 | 378.00 | 585.63 | 207.63 | -4041 | -1559 | NO1 100; NO2 400; NO3 -345; NO4 -29; NO5 147; FI -9; DK1 100; DK2 150; DK1_DE -54 |
| 1000 | 364.04 | 563.58 | 199.54 | -4114 | -1084 | NO1 -272; NO2 850; NO3 -315; NO4 -15; NO5 150; FI -108; DK1 219; DK2 474; DK1_DE -119 |
| 1500 | 349.41 | 540.80 | 191.39 | -4195 | -615 | NO1 -576; NO2 1149; NO3 -292; NO4 -4; NO5 209; FI -195; DK1 350; DK2 800; DK1_DE -191 |
| 2000 | 332.02 | 513.21 | 181.19 | -4283 | -158 | SE1 -50; SE2 -50; NO1 -500; NO2 1129; NO3 -301; NO4 250; NO5 296; FI -438; DK1 400; DK2 816; SE4_BC 285; DK1_DE -218 |
| 3000 | 275.79 | 435.26 | 159.47 | -4602 | 730 | SE1 -100; SE2 -200; NO1 -357; NO2 1093; NO3 -317; NO4 688; NO5 450; FI -890; DK1 400; DK2 816; SE4_BC 771; SE4_NB 50; DK1_DE -218 |

### (iii) Response on random QHs

300 QHs, added [0, 200, 250, 500, 750, 1000, 1250, 1500, 1750, 2000, 2250, 2500, 2750, 3000] MW, one zone at a time (failed solves: 0).

- added SE4: own-price increases 0 of 3900 steps (max 0); cross-price increases 144 steps in 55 QHs (max 13.7, median 0.557 EUR/MWh per grid step)
- added SE3: own-price increases 0 of 3900 steps (max 0); cross-price increases 331 steps in 142 QHs (max 30.8, median 0.519 EUR/MWh per grid step)
- SE3 change at added SE4 +1000 MW: rises > 1 EUR/MWh in 10 of 300 QHs, falls > 1 in 263; mean -13.6; peak QHs (SE4 > 300 at 0, n=45): mean -15.2, rises > 1 in 0
- SE3 change at added SE4 +2000 MW: rises > 1 EUR/MWh in 11 of 300 QHs, falls > 1 in 277; mean -31.0; peak QHs (SE4 > 300 at 0, n=45): mean -35.1, rises > 1 in 1

- dNP_SE4/da_SE4 at 0->200 MW (15B: observed 0.63–0.81 MW/MW, 0.74 overall): all 300 QHs mean 0.92, p10/50/90 0.75/0.97/0.99; QHs with SE4 > 200 EUR/MWh (168): mean 0.95, median 0.97

- QHs x steps with an FB row dual > 1e4: 0 of 8400
- M5: SE4 rises > 1 EUR/MWh when +2000 MW SE3 is added on top of +1000 MW SE4: 3.3% of 300 QHs (> 5: 1.7%; mean change -31.7)
- M5: SE4 rises > 1 EUR/MWh when +4000 MW SE3 is added on top of +1000 MW SE4: 3.3% of 300 QHs (> 5: 2.3%; mean change -64.0)
- M5: SE4 rises > 1 EUR/MWh when +2000 MW SE3 is added on top of +2000 MW SE4: 1.3% of 300 QHs (> 5: 1.0%; mean change -39.1)
- M5: SE4 rises > 1 EUR/MWh when +4000 MW SE3 is added on top of +2000 MW SE4: 1.3% of 300 QHs (> 5: 1.3%; mean change -69.0)
| added MW (zone) | SE4 near floor | SE4 <= 0 | SE3 near floor | SE3 <= 0 | SE4 spill > 1 MW | added wind curtailed > 1 MW (share; mean MW) |
|---|---|---|---|---|---|---|
| 500 (SE4) | 0.7% | 1.0% | 0.7% | 2.0% | 0.0% | 0.0%; 0 |
| 1000 (SE4) | 1.7% | 2.3% | 1.0% | 3.7% | 0.0% | 0.0%; 0 |
| 2000 (SE4) | 3.7% | 4.3% | 1.7% | 4.3% | 0.0% | 0.7%; 2 |
| 3000 (SE4) | 9.0% | 11.3% | 2.3% | 5.3% | 0.0% | 2.3%; 17 |
| 500 (SE3) | 0.7% | 1.0% | 2.7% | 4.0% | 0.0% | 0.0%; 0 |
| 1000 (SE3) | 1.0% | 1.7% | 4.0% | 5.3% | 0.0% | 0.0%; 0 |
| 2000 (SE3) | 1.7% | 2.3% | 8.0% | 9.0% | 0.0% | 0.0%; 0 |
| 3000 (SE3) | 2.0% | 4.0% | 12.3% | 12.3% | 0.0% | 0.0%; 0 |

### (iv) Added SE4 MW needed vs step 5 / step 14 (expensive QHs)

status: ok 300

| quantity | distribution (MW) |
|---|---|
| model_mw_to_se3_plus_1 | n=300 (finite 300), mean 3208, p10/25/50/75/90 1074/1895/3154/4268/5635 |
| model_mw_to_spread_10 | n=300 (finite 300), mean 2716, p10/25/50/75/90 654/1406/2754/3770/4736 |
| headroom_mw | n=300 (finite 300), mean 814, p10/25/50/75/90 300/300/300/1252/2032 |
| export_headroom_fb_mw | n=300 (finite 300), mean 514, p10/25/50/75/90 0/0/0/952/1732 |
| beta14_to_spread_10_mw | n=300 (finite 300), mean 6272, p10/25/50/75/90 1535/3165/6423/8857/11049 |
| beta14_to_se3_mw | n=300 (finite 300), mean 7181, p10/25/50/75/90 2444/4074/7332/9766/11958 |

15D headline metrics (expensive QHs, added SE4 only):

| added SE4 | mean dSE4 (EUR/MWh) | mean dSE3 | share with spread <= 10 (removed) |
|---|---|---|---|
| +500 MW | -18.5 | -6.7 | 6.0% |
| +1000 MW | -38.5 | -14.5 | 16.3% |
| +2000 MW | -76.3 | -32.0 | 36.0% |
| +3000 MW | -120.4 | -54.3 | 55.3% |

spread <= 10 reached with SE3 or SE4 near its curve floor: 1 QHs

finite & beta>0 (300 QHs): corr(model, beta-14) 0.21; median ratio model/beta-14 0.41; implied mean beta (spread-10)/MW = 0.0266 (median)

## `15b-dr-r2-e0.25`: 15B + DR, round-2 model (r2-e0.25)

### (ii) Step-5 facts: added SE4 MW 0..3000

**2026-12-04 15:45 UTC** — binding at 0: SVK_SNITT_3 (ÖST>VÄST) [PTC] (771.4); 15326_11  65% 420 Namsos-Ogndal + 300 Tunnsjødal-Verdal [CNE] (294.7); CL7 S1-2 (CT172_Tovåsen) [CNE] (51.9); FI_PTC_RAC_SE1-FI [PTC] (23.4); FL6 S5-6 (FT64_Hemsjö) - FL24_S1-2 [CNE] (20.1). dNP_SE4/da (0->200 MW) = 0.98

| added SE4 MW | SE3 | SE4 | spread | NP SE3 | NP SE4 | absorbed (MW) |
|---|---|---|---|---|---|---|
| 0 | 408.75 | 747.05 | 338.30 | -4321 | -1987 |  |
| 200 | 403.56 | 742.14 | 338.58 | -4331 | -1792 | NO2 17; NO3 -12; NO4 -1; DK2_KO 182 |
| 500 | 394.99 | 720.00 | 325.01 | -4339 | -1511 | SE2 -50; NO1 50; NO2 52; NO3 -15; NO4 20; NO5 50; SE4_BC 93; DK2_KO 259 |
| 1000 | 389.57 | 703.04 | 313.47 | -4346 | -1024 | SE1 -13; SE2 -100; NO1 67; NO2 50; NO3 50; NO4 45; NO5 50; FI -1; DK2 30; SE4_BC 431; SE4_SP 100; DK2_KO 229 |
| 1500 | 383.22 | 683.00 | 299.78 | -4362 | -540 | SE1 -50; SE2 -156; NO1 200; NO2 159; NO3 50; NO4 87; NO5 100; FI -2; DK2 50; SE4_BC 431; SE4_SP 329; DK2_KO 209 |
| 2000 | 369.93 | 643.95 | 274.02 | -4436 | -72 | SE1 -100; SE2 -226; NO1 197; NO2 150; NO3 150; NO4 126; NO5 100; FI -3; DK2 50; SE4_BC 431; SE4_SP 717; DK2_KO 209 |
| 3000 | 282.08 | 411.26 | 129.17 | -4905 | 637 | SE1 -100; SE2 -112; NO1 200; NO2 122; NO3 500; NO4 295; NO5 100; FI -661; DK2 50; SE4_BC 431; SE4_NB 200; SE4_SP 806; DK2_KO 209 |

**2026-11-09 16:15 UTC** — binding at 0: CL7_S3-4 (GUSTAFS_4_CT72) - CL22_S5-6 [CNE] (1517.8); CL3_S7 (ÅKER_4_CT30) [CNE] (1409.3); AC_Maximum_SE3_SWL [AC] (705.9); AC_Maximum_SE4_NB [AC] (141.4); L13704_183  70% 420 Namsos-Ogndal + 300 Tunnsjødal-Verdal [CNE] (82.0). dNP_SE4/da (0->200 MW) = 0.96

| added SE4 MW | SE3 | SE4 | spread | NP SE3 | NP SE4 | absorbed (MW) |
|---|---|---|---|---|---|---|
| 0 | 434.48 | 681.05 | 246.57 | -4040 | -2026 |  |
| 200 | 430.77 | 674.51 | 243.74 | -4045 | -1834 | SE2 -50; NO1 100; NO2 102; NO4 42; NO5 50; FI -106; SE4_BC 49 |
| 500 | 429.95 | 673.20 | 243.25 | -4052 | -1534 | SE2 -50; NO1 150; NO2 150; NO3 -27; NO4 50; NO5 50; FI -144; DK2 50; SE4_BC 251 |
| 1000 | 420.14 | 657.27 | 237.12 | -4058 | -1046 | SE1 -50; SE2 -100; NO1 350; NO2 401; NO3 -184; NO4 94; NO5 200; FI -241; DK1 50; DK2 100; SE4_BC 341 |
| 1500 | 408.78 | 639.14 | 230.35 | -4078 | -562 | SE1 -50; SE2 -100; NO1 271; NO2 500; NO3 -184; NO4 96; NO5 200; FI -267; DK1 200; DK2 150; SE4_BC 606 |
| 2000 | 394.61 | 617.11 | 222.50 | -4092 | -78 | SE1 -50; SE2 -138; NO1 180; NO2 600; NO3 -177; NO4 92; NO5 200; FI -250; DK1 350; DK2 250; SE4_BC 772; DK1_CO 60 |
| 3000 | 355.83 | 555.13 | 199.30 | -4264 | 864 | SE1 -50; SE2 -250; NO1 9; NO2 1000; NO3 -166; NO4 300; NO5 200; FI -468; DK1 350; DK2 250; SE4_BC 772; SE4_NB 50; SE4_SP 575; DK1_CO 87 |

**2026-11-10 07:30 UTC** — binding at 0: CL7_S3-4 (GUSTAFS_4_CT72) - CL22_S5-6 [CNE] (1295.5); CL3_S7 (ÅKER_4_CT30) [CNE] (1210.8); PowerTransformer ENDK DK1 ASR KT51  1 Terminal : P [CNE] (411.7); AC_Maximum_SE4_NB [AC] (197.8); SVK_SWEPOL (PL->SE4) [PTC] (135.7); L13704_183  70% 420 Namsos-Ogndal + 300 Tunnsjødal-Verdal [CNE] (83.2); 16146_11  65% 420 Klæbu-Surna + 300 Klæbu-Orkdal [CNE] (23.0); AC_Maximum_SE3_SWL [AC] (19.0); DK2_VE_IMP [PTC] (0.1). dNP_SE4/da (0->200 MW) = 0.96

| added SE4 MW | SE3 | SE4 | spread | NP SE3 | NP SE4 | absorbed (MW) |
|---|---|---|---|---|---|---|
| 0 | 384.46 | 597.32 | 212.86 | -4008 | -2051 |  |
| 200 | 378.15 | 585.57 | 207.42 | -4040 | -1859 | NO1 50; NO2 150; NO3 -134; NO4 -11; NO5 50; FI -9; DK1 34; DK2 50; DK1_DE -19 |
| 500 | 368.94 | 571.11 | 202.17 | -4093 | -1571 | NO1 150; NO2 350; NO3 -330; NO4 -28; NO5 100; FI -28; DK1 50; DK2 100; DK1_DE 30 |
| 1000 | 342.50 | 529.37 | 186.88 | -4230 | -1135 | NO1 -1; NO2 550; NO3 -335; NO4 -23; NO5 100; FI -125; DK1 200; DK2 250; DK1_DE 75 |
| 1500 | 334.01 | 515.92 | 181.91 | -4273 | -652 | SE2 -42; NO1 -88; NO2 600; NO3 -329; NO5 150; FI -150; DK1 200; DK2 300; DK2_KO 402; DK1_DE 89 |
| 2000 | 328.90 | 507.77 | 178.86 | -4305 | -166 | SE1 -26; SE2 -50; NO1 -100; NO2 650; NO3 -328; NO4 50; NO5 140; FI -200; DK1 200; DK2 300; SE4_BC 262; DK2_KO 600; DK1_DE 89 |
| 3000 | 284.29 | 435.75 | 151.46 | -4545 | 730 | SE1 -67; SE2 -250; NO1 -230; NO2 1100; NO3 -321; NO4 550; NO5 200; FI -700; DK1 231; DK2 300; SE4_BC 771; DK2_KO 600; DK1_DE 58 |

### (iii) Response on random QHs

300 QHs, added [0, 200, 250, 500, 750, 1000, 1250, 1500, 1750, 2000, 2250, 2500, 2750, 3000] MW, one zone at a time (failed solves: 0).

- added SE4: own-price increases 0 of 3900 steps (max 0); cross-price increases 144 steps in 66 QHs (max 14, median 0.875 EUR/MWh per grid step)
- added SE3: own-price increases 0 of 3900 steps (max 0); cross-price increases 337 steps in 135 QHs (max 19.8, median 0.61 EUR/MWh per grid step)
- SE3 change at added SE4 +1000 MW: rises > 1 EUR/MWh in 9 of 300 QHs, falls > 1 in 279; mean -15.4; peak QHs (SE4 > 300 at 0, n=45): mean -21.6, rises > 1 in 0
- SE3 change at added SE4 +2000 MW: rises > 1 EUR/MWh in 3 of 300 QHs, falls > 1 in 290; mean -32.4; peak QHs (SE4 > 300 at 0, n=45): mean -41.0, rises > 1 in 0

- dNP_SE4/da_SE4 at 0->200 MW (15B: observed 0.63–0.81 MW/MW, 0.74 overall): all 300 QHs mean 0.90, p10/50/90 0.75/0.95/0.98; QHs with SE4 > 200 EUR/MWh (168): mean 0.92, median 0.95

- QHs x steps with an FB row dual > 1e4: 0 of 8400
- M5: SE4 rises > 1 EUR/MWh when +2000 MW SE3 is added on top of +1000 MW SE4: 5.3% of 300 QHs (> 5: 3.7%; mean change -29.4)
- M5: SE4 rises > 1 EUR/MWh when +4000 MW SE3 is added on top of +1000 MW SE4: 3.3% of 300 QHs (> 5: 2.7%; mean change -56.4)
- M5: SE4 rises > 1 EUR/MWh when +2000 MW SE3 is added on top of +2000 MW SE4: 3.7% of 300 QHs (> 5: 1.7%; mean change -32.7)
- M5: SE4 rises > 1 EUR/MWh when +4000 MW SE3 is added on top of +2000 MW SE4: 2.3% of 300 QHs (> 5: 1.0%; mean change -57.7)
| added MW (zone) | SE4 near floor | SE4 <= 0 | SE3 near floor | SE3 <= 0 | SE4 spill > 1 MW | added wind curtailed > 1 MW (share; mean MW) |
|---|---|---|---|---|---|---|
| 500 (SE4) | 1.0% | 2.0% | 2.3% | 3.3% | 0.0% | 0.0%; 0 |
| 1000 (SE4) | 2.3% | 4.0% | 3.3% | 4.3% | 0.0% | 0.0%; 0 |
| 2000 (SE4) | 5.3% | 8.7% | 5.0% | 7.0% | 0.0% | 0.7%; 2 |
| 3000 (SE4) | 12.7% | 16.3% | 7.7% | 10.0% | 0.0% | 4.0%; 23 |
| 500 (SE3) | 0.7% | 1.7% | 4.3% | 6.0% | 0.0% | 0.0%; 0 |
| 1000 (SE3) | 1.0% | 3.0% | 8.0% | 8.0% | 0.0% | 0.0%; 0 |
| 2000 (SE3) | 1.0% | 3.3% | 12.3% | 12.3% | 0.0% | 0.0%; 0 |
| 3000 (SE3) | 3.0% | 5.3% | 19.3% | 21.3% | 0.0% | 0.0%; 0 |

### (iv) Added SE4 MW needed vs step 5 / step 14 (expensive QHs)

status: ok 300

| quantity | distribution (MW) |
|---|---|
| model_mw_to_se3_plus_1 | n=300 (finite 300), mean 3410, p10/25/50/75/90 811/1885/3340/4873/6016 |
| model_mw_to_spread_10 | n=300 (finite 300), mean 2914, p10/25/50/75/90 635/1465/2891/4160/5254 |
| headroom_mw | n=300 (finite 300), mean 814, p10/25/50/75/90 300/300/300/1252/2032 |
| export_headroom_fb_mw | n=300 (finite 300), mean 514, p10/25/50/75/90 0/0/0/952/1732 |
| beta14_to_spread_10_mw | n=300 (finite 300), mean 6272, p10/25/50/75/90 1535/3165/6423/8857/11049 |
| beta14_to_se3_mw | n=300 (finite 300), mean 7181, p10/25/50/75/90 2444/4074/7332/9766/11958 |

15D headline metrics (expensive QHs, added SE4 only):

| added SE4 | mean dSE4 (EUR/MWh) | mean dSE3 | share with spread <= 10 (removed) |
|---|---|---|---|
| +500 MW | -23.1 | -9.7 | 8.0% |
| +1000 MW | -40.5 | -17.1 | 15.3% |
| +2000 MW | -78.5 | -35.3 | 33.7% |
| +3000 MW | -117.6 | -53.9 | 52.0% |

spread <= 10 reached with SE3 or SE4 near its curve floor: 4 QHs

finite & beta>0 (300 QHs): corr(model, beta-14) 0.20; median ratio model/beta-14 0.43; implied mean beta (spread-10)/MW = 0.0256 (median)

## `15b-dr-r2-e4`: 15B + DR, round-2 model (r2-e4)

### (ii) Step-5 facts: added SE4 MW 0..3000

**2026-12-04 15:45 UTC** — binding at 0: SVK_SNITT_3 (ÖST>VÄST) [PTC] (771.1); 15326_11  65% 420 Namsos-Ogndal + 300 Tunnsjødal-Verdal [CNE] (295.6); CL7 S1-2 (CT172_Tovåsen) [CNE] (56.5); FI_PTC_RAC_SE1-FI [PTC] (24.1); FL6 S5-6 (FT64_Hemsjö) - FL24_S1-2 [CNE] (20.3). dNP_SE4/da (0->200 MW) = 0.98

| added SE4 MW | SE3 | SE4 | spread | NP SE3 | NP SE4 | absorbed (MW) |
|---|---|---|---|---|---|---|
| 0 | 407.69 | 745.94 | 338.26 | -4321 | -1987 |  |
| 200 | 405.47 | 743.85 | 338.38 | -4324 | -1792 | SE1 100; SE2 -8; NO1 58; NO2 150; NO3 -170; NO4 -43; FI 1; DK2 105 |
| 500 | 395.26 | 721.97 | 326.71 | -4339 | -1508 | SE1 150; SE2 -216; NO1 50; NO2 50; NO3 50; NO4 9; NO5 19; DK2 200; SE4_BC 91; DK2_KO 59 |
| 1000 | 393.57 | 716.55 | 322.98 | -4341 | -1012 | SE1 87; SE2 -350; NO1 50; NO3 300; NO4 91; NO5 2; FI -2; DK2 200; SE4_BC 431; SE4_SP 88; DK2_KO 59 |
| 1500 | 392.20 | 711.76 | 319.56 | -4341 | -516 | SE1 43; SE2 -450; NO1 41; NO2 -100; NO3 500; NO4 151; FI -4; DK2 200; SE4_BC 431; SE4_SP 580; DK2_KO 59 |
| 2000 | 389.38 | 704.47 | 315.09 | -4346 | -24 | SE2 -419; NO1 171; NO2 100; NO3 379; NO4 165; NO5 50; FI -4; DK2 200; SE4_BC 431; SE4_SP 806; DK2_KO 59 |
| 3000 | 349.65 | 598.97 | 249.32 | -4542 | 892 | SE1 -350; SE2 -214; NO1 192; NO2 400; NO3 342; NO4 227; NO5 -100; FI -5; DK2 200; SE4_BC 431; SE4_NB 670; SE4_SP 806; DK2_KO 59 |

**2026-11-09 16:15 UTC** — binding at 0: CL7_S3-4 (GUSTAFS_4_CT72) - CL22_S5-6 [CNE] (1517.9); CL3_S7 (ÅKER_4_CT30) [CNE] (1410.1); AC_Maximum_SE3_SWL [AC] (706.0); L13704_183  70% 420 Namsos-Ogndal + 300 Tunnsjødal-Verdal [CNE] (84.1). dNP_SE4/da (0->200 MW) = 0.98

| added SE4 MW | SE3 | SE4 | spread | NP SE3 | NP SE4 | absorbed (MW) |
|---|---|---|---|---|---|---|
| 0 | 434.10 | 680.43 | 246.33 | -4040 | -2026 |  |
| 200 | 433.84 | 679.98 | 246.14 | -4045 | -1830 | SE2 -50; NO1 150; NO2 150; NO3 -26; NO4 50; NO5 50; FI -138; DK2 4 |
| 500 | 433.34 | 679.16 | 245.82 | -4045 | -1530 | SE1 -43; SE2 -100; NO1 300; NO2 397; NO3 -117; NO4 100; NO5 150; FI -246; DK2 50 |
| 1000 | 430.50 | 674.71 | 244.21 | -4045 | -1034 | SE1 -50; SE2 -150; NO1 74; NO2 750; NO3 -170; NO4 93; NO5 200; FI -222; DK2 350; SE4_BC 111 |
| 1500 | 428.08 | 670.91 | 242.84 | -4052 | -534 | SE1 -50; SE2 -200; NO1 -176; NO2 1050; NO3 -152; NO4 92; NO5 200; FI -209; DK2 584; SE4_BC 341 |
| 2000 | 409.78 | 642.29 | 232.51 | -4078 | -58 | SE2 -473; NO1 -687; NO2 1395; NO3 -121; NO4 53; NO5 450; DK2 695; SE4_BC 619 |
| 3000 | 388.13 | 608.40 | 220.27 | -4100 | 914 | SE1 50; SE2 -837; NO1 -857; NO2 1321; NO3 -118; NO4 104; NO5 800; FI 250; DK2 695; SE4_BC 772; SE4_SP 700 |

**2026-11-10 07:30 UTC** — binding at 0: CL7_S3-4 (GUSTAFS_4_CT72) - CL22_S5-6 [CNE] (1294.9); CL3_S7 (ÅKER_4_CT30) [CNE] (1211.3); PowerTransformer ENDK DK1 ASR KT51  1 Terminal : P [CNE] (410.8); AC_Maximum_SE4_NB [AC] (164.3); SVK_SWEPOL (PL->SE4) [PTC] (133.2); L13704_183  70% 420 Namsos-Ogndal + 300 Tunnsjødal-Verdal [CNE] (85.3); 16146_11  65% 420 Klæbu-Surna + 300 Klæbu-Orkdal [CNE] (24.8); AC_Maximum_SE3_SWL [AC] (19.0). dNP_SE4/da (0->200 MW) = 0.98

| added SE4 MW | SE3 | SE4 | spread | NP SE3 | NP SE4 | absorbed (MW) |
|---|---|---|---|---|---|---|
| 0 | 384.05 | 595.12 | 211.06 | -4008 | -2051 |  |
| 200 | 383.52 | 594.14 | 210.62 | -4014 | -1855 | NO1 100; NO2 184; NO3 -184; NO4 -17; NO5 50; FI 6; DK2 50 |
| 500 | 382.20 | 592.05 | 209.85 | -4018 | -1555 | NO1 57; NO2 450; NO3 -341; NO4 -27; NO5 150; FI -8; DK1 100; DK2 160; DK1_DE -54 |
| 1000 | 378.49 | 586.27 | 207.77 | -4040 | -1059 | NO1 -350; NO2 943; NO3 -309; NO4 -12; NO5 150; FI -94; DK1 219; DK2 534; DK1_DE -119 |
| 1500 | 368.86 | 571.19 | 202.33 | -4093 | -571 | SE1 -33; SE2 50; NO1 -659; NO2 1130; NO3 -287; NO4 8; NO5 300; FI -200; DK1 224; DK2 900; DK1_DE -39 |
| 2000 | 331.55 | 513.27 | 181.73 | -4290 | -158 | SE1 -100; SE2 50; NO1 -986; NO2 970; NO3 -279; NO4 468; NO5 1050; FI -791; DK1 231; DK2 900; SE4_BC 37; DK1_DE 58 |
| 3000 | 288.13 | 455.43 | 167.30 | -4521 | 760 | SE1 -100; SE2 100; NO1 -1100; NO2 930; NO3 -274; NO4 527; NO5 1239; FI -1007; DK1 231; DK2 900; SE4_BC 771; SE4_NB 19; DK1_DE 58 |

### (iii) Response on random QHs

300 QHs, added [0, 200, 250, 500, 750, 1000, 1250, 1500, 1750, 2000, 2250, 2500, 2750, 3000] MW, one zone at a time (failed solves: 0).

- added SE4: own-price increases 0 of 3900 steps (max 0); cross-price increases 175 steps in 64 QHs (max 13.2, median 0.275 EUR/MWh per grid step)
- added SE3: own-price increases 0 of 3900 steps (max 0); cross-price increases 380 steps in 147 QHs (max 19.9, median 0.125 EUR/MWh per grid step)
- SE3 change at added SE4 +1000 MW: rises > 1 EUR/MWh in 9 of 300 QHs, falls > 1 in 220; mean -6.6; peak QHs (SE4 > 300 at 0, n=45): mean -5.9, rises > 1 in 0
- SE3 change at added SE4 +2000 MW: rises > 1 EUR/MWh in 12 of 300 QHs, falls > 1 in 265; mean -17.9; peak QHs (SE4 > 300 at 0, n=45): mean -16.3, rises > 1 in 0

- dNP_SE4/da_SE4 at 0->200 MW (15B: observed 0.63–0.81 MW/MW, 0.74 overall): all 300 QHs mean 0.96, p10/50/90 0.91/0.98/1.00; QHs with SE4 > 200 EUR/MWh (168): mean 0.98, median 0.98

- QHs x steps with an FB row dual > 1e4: 0 of 8400
- M5: SE4 rises > 1 EUR/MWh when +2000 MW SE3 is added on top of +1000 MW SE4: 4.0% of 300 QHs (> 5: 3.3%; mean change -20.7)
- M5: SE4 rises > 1 EUR/MWh when +4000 MW SE3 is added on top of +1000 MW SE4: 4.7% of 300 QHs (> 5: 3.7%; mean change -44.6)
- M5: SE4 rises > 1 EUR/MWh when +2000 MW SE3 is added on top of +2000 MW SE4: 2.0% of 300 QHs (> 5: 1.3%; mean change -30.5)
- M5: SE4 rises > 1 EUR/MWh when +4000 MW SE3 is added on top of +2000 MW SE4: 3.7% of 300 QHs (> 5: 2.3%; mean change -56.0)
| added MW (zone) | SE4 near floor | SE4 <= 0 | SE3 near floor | SE3 <= 0 | SE4 spill > 1 MW | added wind curtailed > 1 MW (share; mean MW) |
|---|---|---|---|---|---|---|
| 500 (SE4) | 0.7% | 0.7% | 0.3% | 1.7% | 0.0% | 0.0%; 0 |
| 1000 (SE4) | 0.7% | 0.7% | 0.7% | 2.3% | 0.0% | 0.0%; 0 |
| 2000 (SE4) | 2.0% | 2.7% | 0.7% | 2.7% | 0.0% | 0.7%; 1 |
| 3000 (SE4) | 5.3% | 6.0% | 1.0% | 3.7% | 0.0% | 2.0%; 11 |
| 500 (SE3) | 0.3% | 0.3% | 0.7% | 2.0% | 0.0% | 0.0%; 0 |
| 1000 (SE3) | 0.7% | 0.7% | 2.0% | 3.3% | 0.0% | 0.0%; 0 |
| 2000 (SE3) | 1.3% | 2.0% | 4.0% | 6.0% | 0.0% | 0.0%; 0 |
| 3000 (SE3) | 1.7% | 2.3% | 6.7% | 8.0% | 0.0% | 0.0%; 0 |

### (iv) Added SE4 MW needed vs step 5 / step 14 (expensive QHs)

status: ok 300

| quantity | distribution (MW) |
|---|---|
| model_mw_to_se3_plus_1 | n=300 (finite 300), mean 4089, p10/25/50/75/90 1660/2686/4131/5547/6562 |
| model_mw_to_spread_10 | n=300 (finite 300), mean 3550, p10/25/50/75/90 1016/2148/3438/4893/5869 |
| headroom_mw | n=300 (finite 300), mean 814, p10/25/50/75/90 300/300/300/1252/2032 |
| export_headroom_fb_mw | n=300 (finite 300), mean 514, p10/25/50/75/90 0/0/0/952/1732 |
| beta14_to_spread_10_mw | n=300 (finite 300), mean 6272, p10/25/50/75/90 1535/3165/6423/8857/11049 |
| beta14_to_se3_mw | n=300 (finite 300), mean 7181, p10/25/50/75/90 2444/4074/7332/9766/11958 |

15D headline metrics (expensive QHs, added SE4 only):

| added SE4 | mean dSE4 (EUR/MWh) | mean dSE3 | share with spread <= 10 (removed) |
|---|---|---|---|
| +500 MW | -9.6 | -3.5 | 3.7% |
| +1000 MW | -23.1 | -8.4 | 10.0% |
| +2000 MW | -50.8 | -19.7 | 22.0% |
| +3000 MW | -86.6 | -36.7 | 40.7% |

spread <= 10 reached with SE3 or SE4 near its curve floor: 0 QHs

finite & beta>0 (300 QHs): corr(model, beta-14) 0.19; median ratio model/beta-14 0.54; implied mean beta (spread-10)/MW = 0.0202 (median)

## `15b-dr-r2-e0.5`: 15B + DR, round-2 model (r2-e0.5)

### (ii) Step-5 facts: added SE4 MW 0..3000

**2026-12-04 15:45 UTC** — binding at 0: SVK_SNITT_3 (ÖST>VÄST) [PTC] (771.2); 15326_11  65% 420 Namsos-Ogndal + 300 Tunnsjødal-Verdal [CNE] (295.2); CL7 S1-2 (CT172_Tovåsen) [CNE] (54.4); FI_PTC_RAC_SE1-FI [PTC] (23.7); FL6 S5-6 (FT64_Hemsjö) - FL24_S1-2 [CNE] (20.2). dNP_SE4/da (0->200 MW) = 0.98

| added SE4 MW | SE3 | SE4 | spread | NP SE3 | NP SE4 | absorbed (MW) |
|---|---|---|---|---|---|---|
| 0 | 408.75 | 746.79 | 338.04 | -4321 | -1987 |  |
| 200 | 403.93 | 742.68 | 338.76 | -4331 | -1792 | SE1 21; NO1 13; NO2 50; NO3 -50; NO4 -11; DK2 13; DK2_KO 150 |
| 500 | 395.17 | 721.12 | 325.95 | -4339 | -1508 | SE2 -60; NO1 50; NO2 50; NO4 24; NO5 45; DK2 50; SE4_BC 94; DK2_KO 209 |
| 1000 | 391.71 | 709.96 | 318.26 | -4344 | -1020 | SE1 -9; SE2 -100; NO1 62; NO2 50; NO3 50; NO4 44; NO5 50; FI -1; DK2 50; SE4_BC 431; SE4_SP 110; DK2_KO 209 |
| 1500 | 388.14 | 699.15 | 311.01 | -4346 | -528 | SE1 -50; SE2 -185; NO1 200; NO2 150; NO3 100; NO4 101; NO5 92; FI -2; DK2 50; SE4_BC 431; SE4_SP 339; DK2_KO 209 |
| 2000 | 380.66 | 677.19 | 296.53 | -4377 | -44 | SE1 -100; SE2 -250; NO1 185; NO2 150; NO3 217; NO4 146; NO5 100; FI -4; DK2 50; SE4_BC 431; SE4_SP 754; DK2_KO 209 |
| 3000 | 304.24 | 473.87 | 169.63 | -4780 | 727 | SE1 -150; SE2 -122; NO1 200; NO2 150; NO3 600; NO4 368; NO5 75; FI -662; DK2 50; SE4_BC 431; SE4_NB 300; SE4_SP 806; DK2_KO 209 |

**2026-11-09 16:15 UTC** — binding at 0: CL7_S3-4 (GUSTAFS_4_CT72) - CL22_S5-6 [CNE] (1517.0); CL3_S7 (ÅKER_4_CT30) [CNE] (1410.0); AC_Maximum_SE3_SWL [AC] (706.0); L13704_183  70% 420 Namsos-Ogndal + 300 Tunnsjødal-Verdal [CNE] (86.0). dNP_SE4/da (0->200 MW) = 0.98

| added SE4 MW | SE3 | SE4 | spread | NP SE3 | NP SE4 | absorbed (MW) |
|---|---|---|---|---|---|---|
| 0 | 434.27 | 680.72 | 246.45 | -4040 | -2026 |  |
| 200 | 432.21 | 677.12 | 244.91 | -4045 | -1830 | SE2 -50; NO1 150; NO2 150; NO3 -26; NO4 50; NO5 50; FI -138; DK2 4 |
| 500 | 430.66 | 674.41 | 243.75 | -4045 | -1534 | SE1 -15; SE2 -100; NO1 250; NO2 250; NO3 -50; NO4 81; NO5 100; FI -200; DK2 50; SE4_BC 120 |
| 1000 | 425.00 | 665.54 | 240.54 | -4053 | -1038 | SE1 -50; SE2 -100; NO1 320; NO2 450; NO3 -187; NO4 94; NO5 200; FI -244; DK1 50; DK2 100; SE4_BC 341 |
| 1500 | 410.81 | 643.27 | 232.46 | -4071 | -558 | SE1 -50; SE2 -150; NO1 144; NO2 650; NO3 -175; NO4 91; NO5 200; FI -230; DK1 310; DK2 300; SE4_BC 341 |
| 2000 | 408.34 | 639.40 | 231.06 | -4078 | -62 | SE1 -50; SE2 -150; NO1 100; NO2 700; NO3 -171; NO4 92; NO5 199; FI -243; DK1 370; DK2 300; SE4_BC 772 |
| 3000 | 371.82 | 581.60 | 209.78 | -4179 | 894 | SE1 -50; SE2 -350; NO1 -250; NO2 1350; NO3 -148; NO4 366; NO5 219; FI -450; DK1 388; DK2 300; SE4_BC 772; SE4_SP 628 |

**2026-11-10 07:30 UTC** — binding at 0: CL7_S3-4 (GUSTAFS_4_CT72) - CL22_S5-6 [CNE] (1294.3); CL3_S7 (ÅKER_4_CT30) [CNE] (1211.3); PowerTransformer ENDK DK1 ASR KT51  1 Terminal : P [CNE] (411.8); AC_Maximum_SE4_NB [AC] (180.0); SVK_SWEPOL (PL->SE4) [PTC] (134.5); L13704_183  70% 420 Namsos-Ogndal + 300 Tunnsjødal-Verdal [CNE] (86.8); DK2_VE_IMP [PTC] (71.3); 16146_11  65% 420 Klæbu-Surna + 300 Klæbu-Orkdal [CNE] (25.1); AC_Maximum_SE3_SWL [AC] (19.0). dNP_SE4/da (0->200 MW) = 0.98

| added SE4 MW | SE3 | SE4 | spread | NP SE3 | NP SE4 | absorbed (MW) |
|---|---|---|---|---|---|---|
| 0 | 384.31 | 596.41 | 212.11 | -4008 | -2051 |  |
| 200 | 380.94 | 590.01 | 209.07 | -4029 | -1855 | NO1 61; NO2 150; NO3 -142; NO4 -12; NO5 50; FI -4; DK1 50; DK2 50; DK1_DE -27 |
| 500 | 373.59 | 578.51 | 204.92 | -4067 | -1567 | NO1 145; NO2 400; NO3 -347; NO4 -30; NO5 100; FI -15; DK1 100; DK2 127; DK1_DE -54 |
| 1000 | 356.78 | 552.06 | 195.28 | -4156 | -1099 | NO1 -100; NO2 650; NO3 -328; NO4 -20; NO5 117; FI -113; DK1 231; DK2 306; DK1_DE 58 |
| 1500 | 335.72 | 519.01 | 183.29 | -4269 | -649 | SE1 -50; SE2 -35; NO1 -384; NO2 1000; NO3 -306; NO4 50; NO5 150; FI -200; DK1 300; DK2 591; DK1_DE 20 |
| 2000 | 331.47 | 512.10 | 180.63 | -4290 | -158 | SE1 -50; SE2 -50; NO1 -400; NO2 1075; NO3 -305; NO4 150; NO5 150; FI -329; DK1 350; DK2 600; SE4_BC 178; DK2_KO 244; DK1_DE -7 |
| 3000 | 285.16 | 444.60 | 159.44 | -4541 | 740 | SE1 -100; SE2 -200; NO1 -301; NO2 1136; NO3 -316; NO4 568; NO5 250; FI -741; DK1 350; DK2 600; SE4_BC 771; DK2_KO 244; DK1_DE -7 |

### (iii) Response on random QHs

300 QHs, added [0, 200, 250, 500, 750, 1000, 1250, 1500, 1750, 2000, 2250, 2500, 2750, 3000] MW, one zone at a time (failed solves: 0).

- added SE4: own-price increases 0 of 3900 steps (max 0); cross-price increases 168 steps in 68 QHs (max 13.1, median 0.564 EUR/MWh per grid step)
- added SE3: own-price increases 0 of 3900 steps (max 0); cross-price increases 337 steps in 130 QHs (max 19.3, median 0.563 EUR/MWh per grid step)
- SE3 change at added SE4 +1000 MW: rises > 1 EUR/MWh in 10 of 300 QHs, falls > 1 in 274; mean -12.9; peak QHs (SE4 > 300 at 0, n=45): mean -16.8, rises > 1 in 0
- SE3 change at added SE4 +2000 MW: rises > 1 EUR/MWh in 6 of 300 QHs, falls > 1 in 284; mean -28.3; peak QHs (SE4 > 300 at 0, n=45): mean -34.6, rises > 1 in 0

- dNP_SE4/da_SE4 at 0->200 MW (15B: observed 0.63–0.81 MW/MW, 0.74 overall): all 300 QHs mean 0.92, p10/50/90 0.81/0.96/0.99; QHs with SE4 > 200 EUR/MWh (168): mean 0.94, median 0.96

- QHs x steps with an FB row dual > 1e4: 0 of 8400
- M5: SE4 rises > 1 EUR/MWh when +2000 MW SE3 is added on top of +1000 MW SE4: 5.0% of 300 QHs (> 5: 4.3%; mean change -27.2)
- M5: SE4 rises > 1 EUR/MWh when +4000 MW SE3 is added on top of +1000 MW SE4: 3.3% of 300 QHs (> 5: 3.0%; mean change -54.0)
- M5: SE4 rises > 1 EUR/MWh when +2000 MW SE3 is added on top of +2000 MW SE4: 1.7% of 300 QHs (> 5: 1.3%; mean change -33.0)
- M5: SE4 rises > 1 EUR/MWh when +4000 MW SE3 is added on top of +2000 MW SE4: 1.3% of 300 QHs (> 5: 1.3%; mean change -57.3)
| added MW (zone) | SE4 near floor | SE4 <= 0 | SE3 near floor | SE3 <= 0 | SE4 spill > 1 MW | added wind curtailed > 1 MW (share; mean MW) |
|---|---|---|---|---|---|---|
| 500 (SE4) | 1.0% | 1.7% | 1.0% | 2.7% | 0.0% | 0.0%; 0 |
| 1000 (SE4) | 1.7% | 3.0% | 2.3% | 4.7% | 0.0% | 0.0%; 0 |
| 2000 (SE4) | 4.3% | 6.0% | 3.3% | 5.3% | 0.0% | 0.7%; 2 |
| 3000 (SE4) | 9.3% | 13.0% | 5.3% | 9.0% | 0.0% | 3.3%; 19 |
| 500 (SE3) | 0.7% | 1.3% | 2.7% | 4.7% | 0.0% | 0.0%; 0 |
| 1000 (SE3) | 1.0% | 2.0% | 5.7% | 6.7% | 0.0% | 0.0%; 0 |
| 2000 (SE3) | 1.0% | 3.0% | 10.7% | 10.7% | 0.0% | 0.0%; 0 |
| 3000 (SE3) | 1.7% | 4.0% | 13.7% | 15.3% | 0.0% | 0.0%; 0 |

### (iv) Added SE4 MW needed vs step 5 / step 14 (expensive QHs)

status: ok 300

| quantity | distribution (MW) |
|---|---|
| model_mw_to_se3_plus_1 | n=300 (finite 300), mean 3532, p10/25/50/75/90 1055/2041/3457/5020/6123 |
| model_mw_to_spread_10 | n=300 (finite 300), mean 3060, p10/25/50/75/90 723/1562/3066/4346/5264 |
| headroom_mw | n=300 (finite 300), mean 814, p10/25/50/75/90 300/300/300/1252/2032 |
| export_headroom_fb_mw | n=300 (finite 300), mean 514, p10/25/50/75/90 0/0/0/952/1732 |
| beta14_to_spread_10_mw | n=300 (finite 300), mean 6272, p10/25/50/75/90 1535/3165/6423/8857/11049 |
| beta14_to_se3_mw | n=300 (finite 300), mean 7181, p10/25/50/75/90 2444/4074/7332/9766/11958 |

15D headline metrics (expensive QHs, added SE4 only):

| added SE4 | mean dSE4 (EUR/MWh) | mean dSE3 | share with spread <= 10 (removed) |
|---|---|---|---|
| +500 MW | -19.1 | -8.0 | 5.3% |
| +1000 MW | -35.5 | -14.5 | 13.7% |
| +2000 MW | -71.5 | -31.1 | 30.7% |
| +3000 MW | -109.9 | -49.5 | 49.3% |

spread <= 10 reached with SE3 or SE4 near its curve floor: 0 QHs

finite & beta>0 (300 QHs): corr(model, beta-14) 0.18; median ratio model/beta-14 0.45; implied mean beta (spread-10)/MW = 0.0243 (median)

## `15b-dr-r2-e2`: 15B + DR, round-2 model (r2-e2)

### (ii) Step-5 facts: added SE4 MW 0..3000

**2026-12-04 15:45 UTC** — binding at 0: SVK_SNITT_3 (ÖST>VÄST) [PTC] (770.4); 15326_11  65% 420 Namsos-Ogndal + 300 Tunnsjødal-Verdal [CNE] (296.2); CL7 S1-2 (CT172_Tovåsen) [CNE] (61.9); FI_PTC_RAC_SE1-FI [PTC] (23.9); FL6 S5-6 (FT64_Hemsjö) - FL24_S1-2 [CNE] (20.5). dNP_SE4/da (0->200 MW) = 0.98

| added SE4 MW | SE3 | SE4 | spread | NP SE3 | NP SE4 | absorbed (MW) |
|---|---|---|---|---|---|---|
| 0 | 407.87 | 746.08 | 338.21 | -4321 | -1987 |  |
| 200 | 404.55 | 743.09 | 338.54 | -4331 | -1792 | SE1 81; NO1 100; NO2 100; NO3 -167; NO4 -38; NO5 3; DK2 100; DK2_KO 6 |
| 500 | 395.22 | 721.86 | 326.63 | -4339 | -1508 | SE1 70; SE2 -150; NO1 50; NO2 50; NO3 50; NO4 23; NO5 20; DK2 100; SE4_BC 90; DK2_KO 159 |
| 1000 | 393.18 | 715.30 | 322.12 | -4341 | -1012 | SE1 28; SE2 -200; NO1 50; NO2 19; NO3 150; NO4 64; NO5 50; FI -2; DK2 100; SE4_BC 431; SE4_SP 106; DK2_KO 159 |
| 1500 | 391.03 | 708.24 | 317.21 | -4344 | -520 | SE2 -300; NO1 50; NO2 -37; NO3 336; NO4 115; FI -3; DK2 100; SE4_BC 431; SE4_SP 594; DK2_KO 159 |
| 2000 | 389.88 | 704.73 | 314.85 | -4346 | -24 | SE1 -50; SE2 -377; NO1 150; NO2 100; NO3 377; NO4 174; NO5 72; FI -4; DK2 100; SE4_BC 431; SE4_SP 806; DK2_KO 159 |
| 3000 | 338.44 | 570.54 | 232.10 | -4599 | 872 | SE1 -150; SE2 100; NO1 250; NO2 367; NO3 283; NO4 197; FI -508; DK2 100; SE4_BC 431; SE4_NB 545; SE4_SP 806; DK2_KO 159 |

**2026-11-09 16:15 UTC** — binding at 0: CL7_S3-4 (GUSTAFS_4_CT72) - CL22_S5-6 [CNE] (1517.8); CL3_S7 (ÅKER_4_CT30) [CNE] (1410.0); AC_Maximum_SE3_SWL [AC] (705.9); AC_Maximum_SE4_NB [AC] (110.1); L13704_183  70% 420 Namsos-Ogndal + 300 Tunnsjødal-Verdal [CNE] (83.9). dNP_SE4/da (0->200 MW) = 0.98

| added SE4 MW | SE3 | SE4 | spread | NP SE3 | NP SE4 | absorbed (MW) |
|---|---|---|---|---|---|---|
| 0 | 434.12 | 680.47 | 246.35 | -4040 | -2026 |  |
| 200 | 433.61 | 679.57 | 245.97 | -4045 | -1830 | SE2 -50; NO1 150; NO2 150; NO3 -26; NO4 50; NO5 50; FI -138; DK2 4 |
| 500 | 432.62 | 677.94 | 245.33 | -4045 | -1530 | SE1 -43; SE2 -100; NO1 300; NO2 397; NO3 -117; NO4 100; NO5 150; FI -246; DK2 50 |
| 1000 | 430.48 | 674.56 | 244.08 | -4045 | -1034 | SE1 -50; SE2 -100; NO1 250; NO2 550; NO3 -182; NO4 97; NO5 187; FI -253; DK2 200; SE4_BC 288 |
| 1500 | 424.53 | 665.32 | 240.79 | -4058 | -538 | SE1 -50; SE2 -153; NO1 -50; NO2 900; NO3 -161; NO4 97; NO5 193; FI -250; DK1 150; DK2 450; SE4_BC 341 |
| 2000 | 409.73 | 642.08 | 232.35 | -4078 | -58 | SE2 -300; NO1 -537; NO2 1437; NO3 -128; NO4 83; NO5 250; FI -201; DK1 200; DK2 491; SE4_BC 631 |
| 3000 | 385.75 | 604.48 | 218.73 | -4105 | 910 | SE2 -550; NO1 -550; NO2 1391; NO3 -132; NO4 251; NO5 461; FI -150; DK1 200; DK2 491; SE4_BC 772; SE4_SP 684 |

**2026-11-10 07:30 UTC** — binding at 0: CL7_S3-4 (GUSTAFS_4_CT72) - CL22_S5-6 [CNE] (1295.1); CL3_S7 (ÅKER_4_CT30) [CNE] (1211.4); PowerTransformer ENDK DK1 ASR KT51  1 Terminal : P [CNE] (411.4); SVK_SWEPOL (PL->SE4) [PTC] (133.5); L13704_183  70% 420 Namsos-Ogndal + 300 Tunnsjødal-Verdal [CNE] (84.6); DK2_VE_IMP [PTC] (71.3); 16146_11  65% 420 Klæbu-Surna + 300 Klæbu-Orkdal [CNE] (25.3); AC_Maximum_SE3_SWL [AC] (19.0). dNP_SE4/da (0->200 MW) = 0.98

| added SE4 MW | SE3 | SE4 | spread | NP SE3 | NP SE4 | absorbed (MW) |
|---|---|---|---|---|---|---|
| 0 | 384.09 | 595.30 | 211.21 | -4008 | -2051 |  |
| 200 | 383.03 | 593.37 | 210.34 | -4014 | -1855 | NO1 85; NO2 150; NO3 -159; NO4 -14; NO5 50; FI 5; DK1 50; DK2 50; DK1_DE -27 |
| 500 | 380.50 | 589.39 | 208.89 | -4029 | -1559 | NO1 71; NO2 450; NO3 -342; NO4 -28; NO5 135; FI -11; DK1 100; DK2 150; DK1_DE -54 |
| 1000 | 372.98 | 577.60 | 204.63 | -4071 | -1067 | NO1 -350; NO2 945; NO3 -309; NO4 -12; NO5 150; FI -105; DK1 219; DK2 503; DK1_DE -119 |
| 1500 | 366.64 | 567.69 | 201.06 | -4103 | -577 | NO1 -603; NO2 1148; NO3 -290; NO4 -2; NO5 213; FI -182; DK1 231; DK2 802; DK1_DE 58 |
| 2000 | 331.96 | 513.24 | 181.27 | -4290 | -158 | SE1 -50; SE2 -50; NO1 -634; NO2 1075; NO3 -296; NO4 400; NO5 550; FI -647; DK1 231; DK2 900; SE4_BC 72; DK1_DE 58 |
| 3000 | 287.16 | 453.23 | 166.07 | -4529 | 754 | SE1 -100; SE2 -76; NO1 -650; NO2 1046; NO3 -298; NO4 550; NO5 683; FI -849; DK1 231; DK2 900; SE4_BC 771; SE4_NB 15; DK1_DE 58 |

### (iii) Response on random QHs

300 QHs, added [0, 200, 250, 500, 750, 1000, 1250, 1500, 1750, 2000, 2250, 2500, 2750, 3000] MW, one zone at a time (failed solves: 0).

- added SE4: own-price increases 0 of 3900 steps (max 0); cross-price increases 170 steps in 67 QHs (max 12.2, median 0.279 EUR/MWh per grid step)
- added SE3: own-price increases 0 of 3900 steps (max 0); cross-price increases 363 steps in 138 QHs (max 22.5, median 0.226 EUR/MWh per grid step)
- SE3 change at added SE4 +1000 MW: rises > 1 EUR/MWh in 8 of 300 QHs, falls > 1 in 242; mean -8.4; peak QHs (SE4 > 300 at 0, n=45): mean -8.7, rises > 1 in 0
- SE3 change at added SE4 +2000 MW: rises > 1 EUR/MWh in 10 of 300 QHs, falls > 1 in 271; mean -21.1; peak QHs (SE4 > 300 at 0, n=45): mean -22.4, rises > 1 in 0

- dNP_SE4/da_SE4 at 0->200 MW (15B: observed 0.63–0.81 MW/MW, 0.74 overall): all 300 QHs mean 0.95, p10/50/90 0.89/0.98/0.99; QHs with SE4 > 200 EUR/MWh (168): mean 0.97, median 0.98

- QHs x steps with an FB row dual > 1e4: 0 of 8400
- M5: SE4 rises > 1 EUR/MWh when +2000 MW SE3 is added on top of +1000 MW SE4: 4.7% of 300 QHs (> 5: 2.7%; mean change -23.1)
- M5: SE4 rises > 1 EUR/MWh when +4000 MW SE3 is added on top of +1000 MW SE4: 4.7% of 300 QHs (> 5: 3.7%; mean change -47.3)
- M5: SE4 rises > 1 EUR/MWh when +2000 MW SE3 is added on top of +2000 MW SE4: 1.7% of 300 QHs (> 5: 1.7%; mean change -31.1)
- M5: SE4 rises > 1 EUR/MWh when +4000 MW SE3 is added on top of +2000 MW SE4: 2.3% of 300 QHs (> 5: 2.0%; mean change -56.5)
| added MW (zone) | SE4 near floor | SE4 <= 0 | SE3 near floor | SE3 <= 0 | SE4 spill > 1 MW | added wind curtailed > 1 MW (share; mean MW) |
|---|---|---|---|---|---|---|
| 500 (SE4) | 0.7% | 0.7% | 0.3% | 2.0% | 0.0% | 0.0%; 0 |
| 1000 (SE4) | 1.0% | 1.7% | 0.7% | 3.0% | 0.0% | 0.0%; 0 |
| 2000 (SE4) | 2.3% | 3.0% | 0.7% | 3.0% | 0.0% | 0.7%; 1 |
| 3000 (SE4) | 6.0% | 7.3% | 2.0% | 4.3% | 0.0% | 2.3%; 14 |
| 500 (SE3) | 0.7% | 0.7% | 1.7% | 3.0% | 0.0% | 0.0%; 0 |
| 1000 (SE3) | 0.7% | 1.3% | 2.7% | 4.7% | 0.0% | 0.0%; 0 |
| 2000 (SE3) | 1.3% | 2.3% | 5.7% | 7.0% | 0.0% | 0.0%; 0 |
| 3000 (SE3) | 1.7% | 3.0% | 8.0% | 9.0% | 0.0% | 0.0%; 0 |

### (iv) Added SE4 MW needed vs step 5 / step 14 (expensive QHs)

status: ok 300

| quantity | distribution (MW) |
|---|---|
| model_mw_to_se3_plus_1 | n=300 (finite 300), mean 3900, p10/25/50/75/90 1426/2432/3877/5400/6514 |
| model_mw_to_spread_10 | n=300 (finite 300), mean 3407, p10/25/50/75/90 977/1924/3398/4775/5674 |
| headroom_mw | n=300 (finite 300), mean 814, p10/25/50/75/90 300/300/300/1252/2032 |
| export_headroom_fb_mw | n=300 (finite 300), mean 514, p10/25/50/75/90 0/0/0/952/1732 |
| beta14_to_spread_10_mw | n=300 (finite 300), mean 6272, p10/25/50/75/90 1535/3165/6423/8857/11049 |
| beta14_to_se3_mw | n=300 (finite 300), mean 7181, p10/25/50/75/90 2444/4074/7332/9766/11958 |

15D headline metrics (expensive QHs, added SE4 only):

| added SE4 | mean dSE4 (EUR/MWh) | mean dSE3 | share with spread <= 10 (removed) |
|---|---|---|---|
| +500 MW | -12.1 | -4.8 | 4.3% |
| +1000 MW | -26.6 | -10.2 | 11.0% |
| +2000 MW | -57.9 | -23.4 | 25.7% |
| +3000 MW | -93.9 | -40.8 | 44.0% |

spread <= 10 reached with SE3 or SE4 near its curve floor: 0 QHs

finite & beta>0 (300 QHs): corr(model, beta-14) 0.19; median ratio model/beta-14 0.52; implied mean beta (spread-10)/MW = 0.0212 (median)

## `15b-dr-r2-extcap`: 15B + DR, round-2 model (r2-extcap)

### (ii) Step-5 facts: added SE4 MW 0..3000

**2026-12-04 15:45 UTC** — binding at 0: SVK_SNITT_3 (ÖST>VÄST) [PTC] (769.7); 15326_11  65% 420 Namsos-Ogndal + 300 Tunnsjødal-Verdal [CNE] (296.7); CL7 S1-2 (CT172_Tovåsen) [CNE] (67.0); FI_PTC_RAC_SE1-FI [PTC] (23.7); FL6 S5-6 (FT64_Hemsjö) - FL24_S1-2 [CNE] (20.6). dNP_SE4/da (0->200 MW) = 0.98

| added SE4 MW | SE3 | SE4 | spread | NP SE3 | NP SE4 | absorbed (MW) |
|---|---|---|---|---|---|---|
| 0 | 408.23 | 746.36 | 338.13 | -4321 | -1987 |  |
| 200 | 404.64 | 743.01 | 338.36 | -4331 | -1792 | SE1 47; NO1 50; NO2 73; NO3 -100; NO4 -23; DK2 50; DK2_KO 88 |
| 500 | 395.19 | 721.57 | 326.38 | -4339 | -1508 | SE1 49; SE2 -100; NO1 50; NO2 50; NO4 15; NO5 45; DK2 50; SE4_BC 95; DK2_KO 209 |
| 1000 | 392.61 | 713.51 | 320.90 | -4341 | -1016 | SE2 -140; NO1 50; NO2 50; NO3 100; NO4 55; NO5 40; FI -1; DK2 50; SE4_BC 431; SE4_SP 109; DK2_KO 209 |
| 1500 | 389.77 | 704.37 | 314.60 | -4346 | -524 | SE1 -50; SE2 -200; NO1 118; NO2 100; NO3 179; NO4 104; NO5 50; FI -3; DK2 50; SE4_BC 431; SE4_SP 450; DK2_KO 209 |
| 2000 | 387.03 | 696.23 | 309.20 | -4349 | -28 | SE1 -71; SE2 -286; NO1 178; NO2 150; NO3 250; NO4 150; NO5 100; FI -4; DK2 50; SE4_BC 431; SE4_SP 774; DK2_KO 209 |
| 3000 | 322.41 | 525.75 | 203.34 | -4684 | 806 | SE1 -150; SE2 -50; NO1 238; NO2 200; NO3 555; NO4 352; NO5 50; FI -662; DK2 50; SE4_BC 431; SE4_NB 400; SE4_SP 806; DK2_KO 209 |

**2026-11-09 16:15 UTC** — binding at 0: CL7_S3-4 (GUSTAFS_4_CT72) - CL22_S5-6 [CNE] (1518.8); CL3_S7 (ÅKER_4_CT30) [CNE] (1410.7); AC_Maximum_SE3_SWL [AC] (706.3); L13704_183  70% 420 Namsos-Ogndal + 300 Tunnsjødal-Verdal [CNE] (83.4). dNP_SE4/da (0->200 MW) = 0.98

| added SE4 MW | SE3 | SE4 | spread | NP SE3 | NP SE4 | absorbed (MW) |
|---|---|---|---|---|---|---|
| 0 | 434.17 | 680.56 | 246.38 | -4040 | -2026 |  |
| 200 | 433.14 | 678.75 | 245.61 | -4045 | -1830 | SE2 -50; NO1 150; NO2 150; NO3 -26; NO4 50; NO5 50; FI -138; DK2 4 |
| 500 | 431.16 | 675.50 | 244.33 | -4045 | -1530 | SE1 -43; SE2 -100; NO1 300; NO2 397; NO3 -117; NO4 100; NO5 150; FI -246; DK2 50 |
| 1000 | 428.72 | 671.62 | 242.90 | -4052 | -1034 | SE1 -50; SE2 -100; NO1 300; NO2 492; NO3 -185; NO4 95; NO5 185; FI -247; DK2 150; SE4_BC 341 |
| 1500 | 419.83 | 657.73 | 237.90 | -4065 | -546 | SE1 -50; SE2 -150; NO1 63; NO2 750; NO3 -169; NO4 94; NO5 200; FI -239; DK1 261; DK2 350; SE4_BC 341 |
| 2000 | 409.51 | 641.59 | 232.07 | -4078 | -58 | SE1 -50; SE2 -200; NO1 -200; NO2 1100; NO3 -150; NO4 93; NO5 177; FI -229; DK1 339; DK2 350; SE4_BC 694 |
| 3000 | 380.62 | 596.07 | 215.45 | -4130 | 906 | SE1 -50; SE2 -400; NO1 -383; NO2 1424; NO3 -141; NO4 362; NO5 300; FI -386; DK1 339; DK2 350; SE4_BC 772; SE4_SP 650 |

**2026-11-10 07:30 UTC** — binding at 0: CL7_S3-4 (GUSTAFS_4_CT72) - CL22_S5-6 [CNE] (1295.3); CL3_S7 (ÅKER_4_CT30) [CNE] (1211.3); PowerTransformer ENDK DK1 ASR KT51  1 Terminal : P [CNE] (411.5); SVK_SWEPOL (PL->SE4) [PTC] (133.8); L13704_183  70% 420 Namsos-Ogndal + 300 Tunnsjødal-Verdal [CNE] (84.5); DK2_VE_IMP [PTC] (71.3); 16146_11  65% 420 Klæbu-Surna + 300 Klæbu-Orkdal [CNE] (24.6); AC_Maximum_SE3_SWL [AC] (19.0). dNP_SE4/da (0->200 MW) = 0.98

| added SE4 MW | SE3 | SE4 | spread | NP SE3 | NP SE4 | absorbed (MW) |
|---|---|---|---|---|---|---|
| 0 | 384.16 | 595.67 | 211.51 | -4008 | -2051 |  |
| 200 | 382.03 | 591.82 | 209.79 | -4018 | -1855 | NO1 79; NO2 150; NO3 -154; NO4 -14; NO5 50; FI 2; DK1 50; DK2 50; DK1_DE -27 |
| 500 | 378.00 | 585.63 | 207.63 | -4041 | -1559 | NO1 100; NO2 400; NO3 -345; NO4 -29; NO5 147; FI -9; DK1 100; DK2 150; DK1_DE -54 |
| 1000 | 368.25 | 570.19 | 201.95 | -4093 | -1071 | NO1 -150; NO2 700; NO3 -324; NO4 -18; NO5 124; FI -98; DK1 231; DK2 370; DK1_DE 58 |
| 1500 | 354.00 | 547.87 | 193.87 | -4171 | -607 | NO1 -550; NO2 1122; NO3 -293; NO4 -4; NO5 182; FI -199; DK1 300; DK2 700; DK1_DE 20 |
| 2000 | 332.00 | 513.14 | 181.14 | -4290 | -158 | SE1 -50; SE2 -50; NO1 -500; NO2 1137; NO3 -300; NO4 242; NO5 258; FI -450; DK1 400; DK2 821; SE4_BC 132; DK1_DE -34 |
| 3000 | 285.34 | 448.72 | 163.38 | -4541 | 747 | SE1 -100; SE2 -184; NO1 -421; NO2 1105; NO3 -310; NO4 558; NO5 400; FI -750; DK1 400; DK2 821; SE4_BC 771; SE4_NB 4; DK1_DE -34 |

### (iii) Response on random QHs

300 QHs, added [0, 200, 250, 500, 750, 1000, 1250, 1500, 1750, 2000, 2250, 2500, 2750, 3000] MW, one zone at a time (failed solves: 0).

- added SE4: own-price increases 0 of 3900 steps (max 0); cross-price increases 170 steps in 68 QHs (max 11.6, median 0.317 EUR/MWh per grid step)
- added SE3: own-price increases 0 of 3900 steps (max 0); cross-price increases 345 steps in 138 QHs (max 30.8, median 0.474 EUR/MWh per grid step)
- SE3 change at added SE4 +1000 MW: rises > 1 EUR/MWh in 9 of 300 QHs, falls > 1 in 264; mean -10.8; peak QHs (SE4 > 300 at 0, n=45): mean -12.5, rises > 1 in 0
- SE3 change at added SE4 +2000 MW: rises > 1 EUR/MWh in 10 of 300 QHs, falls > 1 in 279; mean -25.2; peak QHs (SE4 > 300 at 0, n=45): mean -28.4, rises > 1 in 1

- dNP_SE4/da_SE4 at 0->200 MW (15B: observed 0.63–0.81 MW/MW, 0.74 overall): all 300 QHs mean 0.94, p10/50/90 0.85/0.97/0.99; QHs with SE4 > 200 EUR/MWh (168): mean 0.95, median 0.97

- QHs x steps with an FB row dual > 1e4: 0 of 8400
- M5: SE4 rises > 1 EUR/MWh when +2000 MW SE3 is added on top of +1000 MW SE4: 5.0% of 300 QHs (> 5: 3.0%; mean change -26.3)
- M5: SE4 rises > 1 EUR/MWh when +4000 MW SE3 is added on top of +1000 MW SE4: 4.3% of 300 QHs (> 5: 3.0%; mean change -51.8)
- M5: SE4 rises > 1 EUR/MWh when +2000 MW SE3 is added on top of +2000 MW SE4: 2.7% of 300 QHs (> 5: 2.0%; mean change -32.3)
- M5: SE4 rises > 1 EUR/MWh when +4000 MW SE3 is added on top of +2000 MW SE4: 2.7% of 300 QHs (> 5: 2.3%; mean change -57.2)
| added MW (zone) | SE4 near floor | SE4 <= 0 | SE3 near floor | SE3 <= 0 | SE4 spill > 1 MW | added wind curtailed > 1 MW (share; mean MW) |
|---|---|---|---|---|---|---|
| 500 (SE4) | 0.7% | 1.0% | 0.3% | 1.7% | 0.0% | 0.0%; 0 |
| 1000 (SE4) | 1.7% | 2.3% | 1.0% | 3.7% | 0.0% | 0.0%; 0 |
| 2000 (SE4) | 3.3% | 4.3% | 1.3% | 3.7% | 0.0% | 0.7%; 2 |
| 3000 (SE4) | 7.7% | 10.0% | 3.0% | 5.7% | 0.0% | 2.3%; 17 |
| 500 (SE3) | 0.7% | 1.0% | 2.7% | 4.0% | 0.0% | 0.0%; 0 |
| 1000 (SE3) | 1.0% | 1.7% | 4.0% | 5.3% | 0.0% | 0.0%; 0 |
| 2000 (SE3) | 1.7% | 2.3% | 8.0% | 9.0% | 0.0% | 0.0%; 0 |
| 3000 (SE3) | 2.0% | 3.7% | 11.3% | 11.7% | 0.0% | 0.0%; 0 |

### (iv) Added SE4 MW needed vs step 5 / step 14 (expensive QHs)

status: ok 300

| quantity | distribution (MW) |
|---|---|
| model_mw_to_se3_plus_1 | n=300 (finite 300), mean 3670, p10/25/50/75/90 1172/2236/3652/5195/6270 |
| model_mw_to_spread_10 | n=300 (finite 300), mean 3194, p10/25/50/75/90 781/1758/3242/4609/5449 |
| headroom_mw | n=300 (finite 300), mean 814, p10/25/50/75/90 300/300/300/1252/2032 |
| export_headroom_fb_mw | n=300 (finite 300), mean 514, p10/25/50/75/90 0/0/0/952/1732 |
| beta14_to_spread_10_mw | n=300 (finite 300), mean 6272, p10/25/50/75/90 1535/3165/6423/8857/11049 |
| beta14_to_se3_mw | n=300 (finite 300), mean 7181, p10/25/50/75/90 2444/4074/7332/9766/11958 |

15D headline metrics (expensive QHs, added SE4 only):

| added SE4 | mean dSE4 (EUR/MWh) | mean dSE3 | share with spread <= 10 (removed) |
|---|---|---|---|
| +500 MW | -16.7 | -6.5 | 6.3% |
| +1000 MW | -32.2 | -12.4 | 15.0% |
| +2000 MW | -66.2 | -27.8 | 28.0% |
| +3000 MW | -102.4 | -45.4 | 46.3% |

spread <= 10 reached with SE3 or SE4 near its curve floor: 0 QHs

finite & beta>0 (300 QHs): corr(model, beta-14) 0.19; median ratio model/beta-14 0.49; implied mean beta (spread-10)/MW = 0.0224 (median)

## `15b-dr-r2-extwedge`: 15B + DR, round-2 model (r2-extwedge)

### (ii) Step-5 facts: added SE4 MW 0..3000

**2026-12-04 15:45 UTC** — binding at 0: SVK_SNITT_3 (ÖST>VÄST) [PTC] (770.2); 15326_11  65% 420 Namsos-Ogndal + 300 Tunnsjødal-Verdal [CNE] (296.9); FI_PTC_FI_EL_EXPORT [PTC] (239.3); AC_Minimum_NO2_NK [AC] (104.8); CL7 S1-2 (CT172_Tovåsen) [CNE] (59.9); FI_PTC_RAC_SE1-FI [PTC] (24.0); FL6 S5-6 (FT64_Hemsjö) - FL24_S1-2 [CNE] (20.4); DK1_NL_IMP [PTC] (14.4). dNP_SE4/da (0->200 MW) = 0.98

| added SE4 MW | SE3 | SE4 | spread | NP SE3 | NP SE4 | absorbed (MW) |
|---|---|---|---|---|---|---|
| 0 | 407.67 | 745.77 | 338.10 | -4321 | -1987 |  |
| 200 | 404.50 | 743.01 | 338.50 | -4331 | -1792 | SE1 50; NO1 25; NO2 50; NO3 -103; NO4 -24; DK2 50; DK2_KO 85; NO2_ND 52 |
| 500 | 395.17 | 721.60 | 326.42 | -4339 | -1508 | SE1 50; SE2 -96; NO1 50; NO2 50; NO4 12; DK2 50; SE4_BC 96; DK2_KO 209; NO2_ND 41 |
| 1000 | 395.04 | 721.15 | 326.11 | -4339 | -1008 | SE1 31; SE2 -100; NO1 55; NO2 50; NO4 25; NO5 50; DK1 50; DK2 50; SE4_BC 541; DK2_KO 209; DK1_DE -50; NO2_ND 52 |
| 1500 | 389.96 | 705.00 | 315.04 | -4346 | -523 | SE1 -50; SE2 -174; NO1 50; NO3 200; NO4 92; NO5 50; FI -2; DK1 50; DK2 50; SE4_BC 615; SE4_SP 400; DK2_KO 209; DK1_DE -50 |
| 2000 | 388.36 | 699.90 | 311.53 | -4346 | -28 | SE1 -53; SE2 -250; NO1 150; NO2 115; NO3 200; NO4 127; NO5 50; FI -3; DK1 50; DK2 50; SE4_BC 615; SE4_SP 621; DK2_KO 209; DK1_DE -50; NO2_ND 103 |
| 3000 | 336.99 | 566.79 | 229.80 | -4610 | 865 | SE1 -50; SE2 100; NO1 200; NO2 221; NO3 296; NO4 181; NO5 50; FI -598; DK1 50; DK2 50; SE4_BC 615; SE4_NB 269; SE4_SP 916; DK2_KO 209; DK1_DE -50; NO2_ND 104 |

**2026-11-09 16:15 UTC** — binding at 0: CL7_S3-4 (GUSTAFS_4_CT72) - CL22_S5-6 [CNE] (1517.1); CL3_S7 (ÅKER_4_CT30) [CNE] (1409.8); FI_PTC_FI_EL_EXPORT [PTC] (374.2); L13704_183  70% 420 Namsos-Ogndal + 300 Tunnsjødal-Verdal [CNE] (85.2); AC_Maximum_SE3_SWL [AC] (22.6). dNP_SE4/da (0->200 MW) = 1.00

| added SE4 MW | SE3 | SE4 | spread | NP SE3 | NP SE4 | absorbed (MW) |
|---|---|---|---|---|---|---|
| 0 | 434.09 | 680.40 | 246.30 | -4040 | -2026 |  |
| 200 | 433.88 | 680.06 | 246.18 | -4045 | -1826 | NO4 2; FI -13; DK2_KO 206 |
| 500 | 433.69 | 679.69 | 246.00 | -4045 | -1530 | SE2 -35; NO1 50; NO2 50; NO4 17; FI -50; DK2_KO 458 |
| 1000 | 432.73 | 678.00 | 245.27 | -4045 | -1030 | SE1 -45; SE2 -100; NO1 151; NO2 200; NO3 -50; NO4 85; NO5 100; FI -200; DK2_KO 695; NO2_ND 155 |
| 1500 | 429.80 | 673.30 | 243.50 | -4052 | -534 | SE1 -50; SE2 -100; NO1 200; NO2 350; NO3 -177; NO4 100; NO5 129; FI -282; SE4_BC 306; DK2_KO 695; NO2_ND 310 |
| 2000 | 409.02 | 640.77 | 231.75 | -4078 | -58 | SE1 -50; SE2 -200; NO1 -382; NO2 750; NO3 -136; NO4 101; NO5 100; FI -263; DK2 50; SE4_BC 645; DK2_KO 645; NO2_ND 670 |
| 3000 | 382.91 | 599.79 | 216.88 | -4120 | 906 | SE1 -50; SE2 -350; NO1 -350; NO2 779; NO3 -141; NO4 250; NO5 211; FI -298; DK2 50; SE4_BC 956; SE4_SP 530; DK2_KO 645; NO2_ND 620 |

**2026-11-10 07:30 UTC** — binding at 0: CL7_S3-4 (GUSTAFS_4_CT72) - CL22_S5-6 [CNE] (1294.9); CL3_S7 (ÅKER_4_CT30) [CNE] (1211.3); FI_PTC_FI_EL_EXPORT [PTC] (449.1); PowerTransformer ENDK DK1 ASR KT51  1 Terminal : P [CNE] (410.8); SVK_SWEPOL (PL->SE4) [PTC] (133.8); L13704_183  70% 420 Namsos-Ogndal + 300 Tunnsjødal-Verdal [CNE] (85.7); 16146_11  65% 420 Klæbu-Surna + 300 Klæbu-Orkdal [CNE] (24.0); AC_Maximum_SE3_SWL [AC] (19.0); AC_Minimum_NO2_NK [AC] (0.1). dNP_SE4/da (0->200 MW) = 0.98

| added SE4 MW | SE3 | SE4 | spread | NP SE3 | NP SE4 | absorbed (MW) |
|---|---|---|---|---|---|---|
| 0 | 384.04 | 594.95 | 210.91 | -4008 | -2051 |  |
| 200 | 382.40 | 592.34 | 209.94 | -4018 | -1855 | NO1 50; NO2 115; NO3 -166; NO4 -14; NO5 50; FI -3; DK2 50; NO2_ND 103 |
| 500 | 378.79 | 586.70 | 207.91 | -4040 | -1559 | NO1 20; NO2 300; NO3 -337; NO4 -25; NO5 100; FI -25; DK1 100; DK2 125; DK1_DE -54; NO2_ND 258 |
| 1000 | 368.49 | 570.53 | 202.05 | -4093 | -1071 | NO1 -350; NO2 550; NO3 -307; NO4 -10; NO5 72; FI -131; DK1 228; DK2 350; DK1_DE 19; NO2_ND 472 |
| 1500 | 354.00 | 547.87 | 193.87 | -4169 | -607 | NO1 -546; NO2 601; NO3 -294; NO4 -4; NO5 185; FI -199; DK1 300; DK2 700; DK1_DE 20; NO2_ND 517 |
| 2000 | 331.96 | 513.14 | 181.19 | -4290 | -158 | SE1 -50; SE2 -50; NO1 -486; NO2 641; NO3 -300; NO4 202; NO5 250; FI -400; DK1 400; DK2 821; SE4_BC 149; DK1_DE -34; NO2_ND 465 |
| 3000 | 313.04 | 485.84 | 172.81 | -4386 | 804 | SE1 -66; SE2 -150; NO1 -386; NO2 618; NO3 -312; NO4 512; NO5 350; FI -700; DK1 400; DK2 821; SE4_BC 955; DK1_DE -34; NO2_ND 465 |

### (iii) Response on random QHs

300 QHs, added [0, 200, 250, 500, 750, 1000, 1250, 1500, 1750, 2000, 2250, 2500, 2750, 3000] MW, one zone at a time (failed solves: 0).

- added SE4: own-price increases 0 of 3900 steps (max 0); cross-price increases 165 steps in 73 QHs (max 13, median 0.35 EUR/MWh per grid step)
- added SE3: own-price increases 0 of 3900 steps (max 0); cross-price increases 297 steps in 121 QHs (max 18.9, median 0.281 EUR/MWh per grid step)
- SE3 change at added SE4 +1000 MW: rises > 1 EUR/MWh in 4 of 300 QHs, falls > 1 in 244; mean -6.6; peak QHs (SE4 > 300 at 0, n=45): mean -9.4, rises > 1 in 0
- SE3 change at added SE4 +2000 MW: rises > 1 EUR/MWh in 6 of 300 QHs, falls > 1 in 278; mean -17.5; peak QHs (SE4 > 300 at 0, n=45): mean -23.4, rises > 1 in 1

- dNP_SE4/da_SE4 at 0->200 MW (15B: observed 0.63–0.81 MW/MW, 0.74 overall): all 300 QHs mean 0.98, p10/50/90 0.96/0.98/1.00; QHs with SE4 > 200 EUR/MWh (168): mean 0.97, median 0.98

- QHs x steps with an FB row dual > 1e4: 0 of 8400
- M5: SE4 rises > 1 EUR/MWh when +2000 MW SE3 is added on top of +1000 MW SE4: 0.7% of 300 QHs (> 5: 0.3%; mean change -20.8)
- M5: SE4 rises > 1 EUR/MWh when +4000 MW SE3 is added on top of +1000 MW SE4: 0.3% of 300 QHs (> 5: 0.3%; mean change -46.3)
- M5: SE4 rises > 1 EUR/MWh when +2000 MW SE3 is added on top of +2000 MW SE4: 4.0% of 300 QHs (> 5: 3.3%; mean change -28.7)
- M5: SE4 rises > 1 EUR/MWh when +4000 MW SE3 is added on top of +2000 MW SE4: 5.7% of 300 QHs (> 5: 5.0%; mean change -54.5)
| added MW (zone) | SE4 near floor | SE4 <= 0 | SE3 near floor | SE3 <= 0 | SE4 spill > 1 MW | added wind curtailed > 1 MW (share; mean MW) |
|---|---|---|---|---|---|---|
| 500 (SE4) | 0.0% | 0.3% | 1.0% | 2.0% | 0.0% | 0.0%; 0 |
| 1000 (SE4) | 0.7% | 1.3% | 2.0% | 3.3% | 0.0% | 0.0%; 0 |
| 2000 (SE4) | 2.0% | 2.7% | 2.7% | 6.0% | 0.0% | 0.0%; 0 |
| 3000 (SE4) | 5.0% | 6.0% | 3.0% | 6.3% | 0.0% | 1.0%; 3 |
| 500 (SE3) | 0.0% | 0.3% | 2.0% | 3.0% | 0.0% | 0.0%; 0 |
| 1000 (SE3) | 0.0% | 0.7% | 3.3% | 4.3% | 0.0% | 0.0%; 0 |
| 2000 (SE3) | 0.0% | 1.3% | 6.7% | 8.0% | 0.0% | 0.0%; 0 |
| 3000 (SE3) | 0.3% | 2.3% | 11.0% | 11.3% | 0.0% | 0.0%; 0 |

### (iv) Added SE4 MW needed vs step 5 / step 14 (expensive QHs)

status: ok 300

| quantity | distribution (MW) |
|---|---|
| model_mw_to_se3_plus_1 | n=300 (finite 300), mean 4256, p10/25/50/75/90 1973/2812/4170/5566/6709 |
| model_mw_to_spread_10 | n=300 (finite 300), mean 3793, p10/25/50/75/90 1660/2520/3828/5059/5820 |
| headroom_mw | n=300 (finite 300), mean 814, p10/25/50/75/90 300/300/300/1252/2032 |
| export_headroom_fb_mw | n=300 (finite 300), mean 514, p10/25/50/75/90 0/0/0/952/1732 |
| beta14_to_spread_10_mw | n=300 (finite 300), mean 6272, p10/25/50/75/90 1535/3165/6423/8857/11049 |
| beta14_to_se3_mw | n=300 (finite 300), mean 7181, p10/25/50/75/90 2444/4074/7332/9766/11958 |

15D headline metrics (expensive QHs, added SE4 only):

| added SE4 | mean dSE4 (EUR/MWh) | mean dSE3 | share with spread <= 10 (removed) |
|---|---|---|---|
| +500 MW | -5.5 | -3.3 | 0.3% |
| +1000 MW | -14.3 | -7.6 | 1.7% |
| +2000 MW | -44.5 | -19.6 | 16.0% |
| +3000 MW | -82.6 | -36.5 | 35.7% |

spread <= 10 reached with SE3 or SE4 near its curve floor: 2 QHs

finite & beta>0 (300 QHs): corr(model, beta-14) 0.18; median ratio model/beta-14 0.59; implied mean beta (spread-10)/MW = 0.0186 (median)


---

# Round 3 (review-15c-3): central = ModelParams() defaults (PL in cont, LT/EE floor 14, hour-level gate KS/FS/SP per net direction, +-7-day link caps, gap-tested outages)

## `15b-dr-r3`: 15B + DR, round-3 model (r3)

### (i) Baseline, added = 0

QHs: 6116; status: ok 6116; dual source: published 6116

| quantity | error distribution (model − observed) |
|---|---|
| SE3 price (EUR/MWh) | n=6116, mean(signed) 0.0958, mean|.| 0.0972, p50 0.0635, p90 0.238, p99 0.429, max 0.839  |
| SE4 price (EUR/MWh) | n=6116, mean(signed) 0.127, mean|.| 0.129, p50 0.0877, p90 0.315, p99 0.494, max 0.773  |
| NP SE3 (MW) | n=6116, mean(signed) 0.000245, mean|.| 0.000683, p50 4.82e-11, p90 1.34e-10, p99 1.59e-10, max 2.84  |
| NP SE4 (MW) | n=6116, mean(signed) -0.000245, mean|.| 0.000683, p50 2.16e-11, p90 7.05e-11, p99 1.77e-10, max 2.84  |
| hub NP SE4_BC (MW) | n=6116, mean(signed) 1.84e-12, mean|.| 4.48e-12, p50 0, p90 0, p99 1.13e-10, max 8.87e-10  |
| hub NP SE4_NB (MW) | n=6116, mean(signed) -8.57e-13, mean|.| 8.95e-13, p50 0, p90 0, p99 3.42e-11, max 1.86e-10  |
| hub NP SE4_SP (MW) | n=6116, mean(signed) 6.22e-13, mean|.| 1.67e-12, p50 0, p90 0, p99 5.1e-11, max 5.73e-10  |
| hub NP SE3_SWL (MW) | n=6116, mean(signed) -1.56e-12, mean|.| 4.5e-12, p50 0, p90 0, p99 1.05e-10, max 2.4e-09  |
| hub NP SE3_KS (MW) | n=6116, mean(signed) -2.48e-12, mean|.| 3.8e-12, p50 0, p90 0, p99 1.04e-10, max 8.11e-10  |
| hub NP SE3_FS (MW) | n=6116, mean(signed) -1.08e-11, mean|.| 1.65e-11, p50 0, p90 5.01e-11, p99 1.85e-10, max 7.84e-10  |
| hub NP DK2_KO (MW) | n=6116, mean(signed) -9.6e-13, mean|.| 5.4e-12, p50 0, p90 0, p99 1.58e-10, max 7.39e-10  |
| sum abs(absorbed), all absorbers + external hubs (MW) | n=6116, mean(signed) 7.37e-11, mean|.| 7.37e-11, p50 3.1e-11, p90 1.84e-10, p99 6.86e-10, max 2.27e-09  |

- QHs with abs price error > 0.01 / 1 / 5 EUR/MWh: 6049 / 0 / 0; with any absorber/external moved > 1 MW: 0
- dual fit stage 1 (SE3+SE4 residual) > 1e-3: 0; max abs(mu - mu_published): n=6116, mean(signed) 0.0354, mean|.| 0.0354, p50 0.0102, p90 0.0544, p99 0.467, max 15.9 EUR/MWh
- dual: max other-Nordic price residual n=6116, mean(signed) 0.462, mean|.| 0.462, p50 0.00901, p90 0.738, p99 10.1, max 26.2 EUR/MWh
- dual: max internal-HVDC KKT violation (ATC-line rent / ramping; closes that direction) n=6116, mean(signed) 631, mean|.| 631, p50 65, p90 1.56e+03, p99 1.7e+03, max 1.7e+03 EUR/MWh
- HVDC/external gates per QH: closed mean 4.65 (QHs with any closure 6072), wedged mean 6.81; QHs with an FB row dual > 1e4: 0
- runtime per QH (prepare + solve + 4 price solves): mean 0.173 s, p90 0.224 s

Worst 15 QHs by max abs price error:

| ts_utc | p_obs SE3/SE4 | model SE3/SE4 | range SE3 | range SE4 | NP err SE3/SE4 | dual | binding at NP0 (mu) |
|---|---|---|---|---|---|---|---|
| 2026-10-27 19:00 | 0.01/92.50 | -0.83/92.61 | [-1.95, 0.30] | [92.16, 93.06] | 0.0/0.0 | published | AC_Minimum_SE3_SWL (1630.8); DK1_NL_EXP (1551.9); FL1_S5 (HAGESKRUV_4_FT14) (706.2); AC_Minimum_SE4_NB (116.7) |
| 2026-12-04 07:00 | 473.10/669.85 | 473.88/670.41 | [473.10, 474.67] | [669.85, 670.98] | 0.0/-0.0 | published | CL7 S3-4 (CT72_Gustafs) - CL22_S5-6 (1484.6); SVK_SNITT_3 (ÖST>VÄST) (360.0); FI_PTC_RAC_SE1-FI (195.1); DK2_SV_IMP (45.6) |
| 2026-11-10 07:15 | 369.44/575.38 | 369.60/576.15 | [369.44, 369.76] | [575.35, 576.95] | 0.0/0.0 | published | CL7_S3-4 (GUSTAFS_4_CT72) - CL22_S5-6 (1259.8); CL3_S7 (ÅKER_4_CT30) (1176.8); SVK_SWEPOL (SE4->PL) (1099.1); FI_PTC_FI_EL_EXPORT (419.4) |
| 2026-11-10 07:30 | 384.03/594.93 | 384.05/595.67 | [384.00, 384.09] | [594.93, 596.40] | 0.0/-0.0 | published | CL7_S3-4 (GUSTAFS_4_CT72) - CL22_S5-6 (1295.0); CL3_S7 (ÅKER_4_CT30) (1211.3); SVK_SWEPOL (SE4->PL) (1078.6); FI_PTC_FI_EL_EXPORT (462.6) |
| 2026-10-21 21:45 | 25.55/90.01 | 25.77/90.67 | [25.55, 26.00] | [90.00, 91.33] | -0.0/-0.0 | published | AC_Minimum_SE3_SWL (1621.8); FL1_S5 (HAGESKRUV_4_FT14) (257.9); FL8_S2-4 (HALL_4_FT81) (131.8); L12697_103.270.443  100% 420 Klæbu-Surna + 420 Borgvik-Hasle + 420 Loviseholm-Halden (88.2) |
| 2026-10-22 01:45 | 24.42/70.01 | 24.71/70.67 | [24.42, 25.00] | [70.00, 71.33] | 0.0/-0.0 | published | AC_Minimum_SE3_SWL (1637.2); FL1_S5 (HAGESKRUV_4_FT14) (179.5); FL8_S2-4 (HALL_4_FT81) (101.8); L12697_103.270.443  100% 420 Klæbu-Surna + 420 Borgvik-Hasle + 420 Loviseholm-Halden (37.2) |
| 2026-12-13 04:45 | 117.01/134.03 | 117.09/134.67 | [117.01, 117.16] | [134.00, 135.33] | 0.0/-0.0 | published | 16146_11  45% 420 Nea-Klæbu + 420 Namsos-Ogndal + 300 Tunnsjødal-Verdal (231.5); 14311_11  95% Sauda    T2 Transformator P + Sauda    T3 Transformator P (177.4); FI_PTC_FI_EL_EXPORT (78.2); ACLineSegment ENDK DK2 E_MSOS-SOS 1  N Terminal : N (46.3) |
| 2026-10-17 03:30 | 62.42/144.03 | 62.71/144.67 | [62.42, 63.00] | [144.00, 145.33] | 0.0/-0.0 | published | AC_Minimum_SE3_SWL (1543.0); FL8_S2-4 (HALL_4_FT81) (503.7); FI_PTC_FI_EL_EXPORT (97.6); L12697_103.270.443  100% 420 Klæbu-Surna + 420 Borgvik-Hasle + 420 Loviseholm-Halden (50.8) |
| 2026-10-14 05:45 | 81.22/158.04 | 81.53/158.67 | [81.22, 81.84] | [158.00, 159.33] | 0.0/0.0 | published | AC_Minimum_SE3_SWL (1547.3); FL8_S2-4 (HALL_4_FT81) (291.6); FL1_S5 (HAGESKRUV_4_FT14) (215.4); ACLineSegment ENDK DK1 E_EDR-KAE 1  F Terminal : F (136.7) |
| 2026-10-29 17:30 | 199.17/441.02 | 199.53/441.64 | [199.17, 199.88] | [441.02, 442.27] | -0.0/0.0 | published | AC_Minimum_SE3_SWL (1307.8); DK1_NL_EXP (1231.3); FL5_S3-4 (TIMMERSDALA_4_FT52) - CL26_S8+ZL3_S1+ZL8_S1+OL6_S3 (357.9); SVK_SNITT_3 (SE3) (294.3) |
| 2026-10-21 07:15 | 80.12/204.02 | 80.55/204.63 | [80.10, 81.00] | [204.00, 205.25] | 0.0/0.0 | published | AC_Minimum_SE3_SWL (1540.0); FL1_S5 (HAGESKRUV_4_FT14) (431.2); FL5_S3-4 (TIMMERSDALA_4_FT52) - CL26_S8+ZL3_S1+ZL8_S1+OL6_S3 (277.9); L16778_11  100% 420 Halden-Hasle + 100% 420 Borgvik-Hasle + 420 Klæbu-Surna (117.2) |
| 2026-10-27 21:00 | -0.01/100.01 | -0.17/100.61 | [-1.33, 1.00] | [100.00, 101.23] | 0.0/-0.0 | published | AC_Minimum_SE3_SWL (1616.9); DK1_NL_EXP (1545.6); FL1_S5 (HAGESKRUV_4_FT14) (646.2); FL8_S2-4 (HALL_4_FT81) (92.8) |
| 2026-11-21 16:45 | 112.02/176.08 | 112.22/176.67 | [112.00, 112.45] | [176.01, 177.33] | 0.0/0.0 | published | CL1 S4 (CT13_Kättbo) - CL26_S4-6 (531.9); SVK_SNITT_3 (ÖST>VÄST) (88.9); DK1_NL_EXP (44.7); DK2_SV_IMP (34.0) |
| 2026-10-21 11:00 | 77.66/92.10 | 77.83/92.69 | [77.66, 78.00] | [92.04, 93.33] | 0.0/0.0 | published | AC_Minimum_SE3_SWL (1612.3); PowerTransformer ENDK DK1 TRI KT51  1 Terminal : P (403.6); 15326_103  70% 420 Namsos-Ogndal + 300 Tunnsjødal-Verdal (114.8); DK2_SV_IMP (111.3) |
| 2026-10-22 20:30 | 98.39/190.02 | 98.70/190.60 | [98.39, 99.00] | [190.00, 191.21] | 0.0/-0.0 | published | AC_Minimum_SE3_SWL (1533.8); RL6_S2 (HALLSBERG_2_OT12) - FL5_S1-2 (888.8); FL1_S5 (HAGESKRUV_4_FT14) (251.5); CL7_S3-4 (GUSTAFS_4_CT72) - CL26_S4-6 (195.3) |

### (ii) Step-5 facts: added SE4 MW 0..3000

**2026-12-04 15:45 UTC** — binding at 0: SVK_SNITT_3 (ÖST>VÄST) [PTC] (770.5); 15326_11  65% 420 Namsos-Ogndal + 300 Tunnsjødal-Verdal [CNE] (297.0); FI_PTC_FI_EL_EXPORT [PTC] (251.1); CL7 S1-2 (CT172_Tovåsen) [CNE] (58.2); FI_PTC_RAC_SE1-FI [PTC] (23.9); FL6 S5-6 (FT64_Hemsjö) - FL24_S1-2 [CNE] (20.3). dNP_SE4/da (0->200 MW) = 0.98

| added SE4 MW | SE3 | SE4 | spread | NP SE3 | NP SE4 | absorbed (MW) |
|---|---|---|---|---|---|---|
| 0 | 407.71 | 745.81 | 338.10 | -4321 | -1987 |  |
| 200 | 405.84 | 743.01 | 337.16 | -4324 | -1792 | SE2 -57; NO1 50; NO2 100; NO3 -69; FI 62; DK2 50; DK2_KO 54 |
| 500 | 395.29 | 721.62 | 326.33 | -4339 | -1508 | SE2 -100; NO1 50; NO2 50; NO3 -34; NO4 12; NO5 44; FI 68; DK2 50; SE4_BC 112; DK2_KO 209 |
| 1000 | 393.66 | 716.67 | 323.01 | -4341 | -1012 | SE2 -107; NO1 61; NO2 50; NO3 50; NO4 42; NO5 50; FI -1; DK2 50; SE4_BC 431; SE4_SP 120; DK2_KO 209 |
| 1500 | 392.75 | 713.31 | 320.56 | -4341 | -516 | SE2 -133; NO1 50; NO2 50; NO3 100; NO4 51; NO5 18; FI -1; DK2 50; SE4_BC 431; SE4_SP 626; DK2_KO 209 |
| 2000 | 389.67 | 704.02 | 314.35 | -4346 | -24 | SE1 -50; SE2 -250; NO1 188; NO2 150; NO3 181; NO4 126; NO5 100; FI -3; DK2 50; SE4_BC 431; SE4_SP 806; DK2_KO 209 |
| 3000 | 357.00 | 615.60 | 258.60 | -4501 | 908 | SE1 -200; SE2 -311; NO1 247; NO2 200; NO3 288; NO4 199; NO5 100; FI -5; DK2 50; SE4_BC 431; SE4_NB 700; SE4_SP 806; DK2_KO 209 |

**2026-11-09 16:15 UTC** — binding at 0: CL7_S3-4 (GUSTAFS_4_CT72) - CL22_S5-6 [CNE] (1518.2); CL3_S7 (ÅKER_4_CT30) [CNE] (1410.2); AC_Maximum_SE3_SWL [AC] (706.2); FI_PTC_FI_EL_EXPORT [PTC] (385.9); L13704_183  70% 420 Namsos-Ogndal + 300 Tunnsjødal-Verdal [CNE] (83.8). dNP_SE4/da (0->200 MW) = 0.98

| added SE4 MW | SE3 | SE4 | spread | NP SE3 | NP SE4 | absorbed (MW) |
|---|---|---|---|---|---|---|
| 0 | 434.17 | 680.56 | 246.38 | -4040 | -2026 |  |
| 200 | 433.14 | 678.75 | 245.61 | -4045 | -1830 | SE2 -50; NO1 150; NO2 150; NO3 -26; NO4 50; NO5 50; FI -138; DK2 4 |
| 500 | 431.16 | 675.50 | 244.33 | -4045 | -1530 | SE1 -43; SE2 -100; NO1 300; NO2 397; NO3 -117; NO4 100; NO5 150; FI -246; DK2 50 |
| 1000 | 428.72 | 671.62 | 242.90 | -4052 | -1034 | SE1 -50; SE2 -100; NO1 300; NO2 492; NO3 -185; NO4 95; NO5 185; FI -247; DK2 150; SE4_BC 341 |
| 1500 | 419.83 | 657.73 | 237.90 | -4065 | -546 | SE1 -50; SE2 -150; NO1 63; NO2 750; NO3 -169; NO4 94; NO5 200; FI -239; DK1 261; DK2 350; SE4_BC 341 |
| 2000 | 409.60 | 641.72 | 232.12 | -4078 | -58 | SE1 -50; SE2 -200; NO1 -200; NO2 1092; NO3 -150; NO4 93; NO5 183; FI -229; DK1 339; DK2 350; SE4_BC 694 |
| 3000 | 385.48 | 603.90 | 218.42 | -4105 | 910 | SE2 -346; NO1 -454; NO2 1436; NO3 -134; NO4 173; NO5 250; FI -250; DK1 339; DK2 350; SE4_BC 772; SE4_SP 730 |

**2026-11-10 07:30 UTC** — binding at 0: CL7_S3-4 (GUSTAFS_4_CT72) - CL22_S5-6 [CNE] (1294.7); CL3_S7 (ÅKER_4_CT30) [CNE] (1211.3); FI_PTC_FI_EL_EXPORT [PTC] (460.8); PowerTransformer ENDK DK1 ASR KT51  1 Terminal : P [CNE] (410.8); AC_Maximum_SE4_NB [AC] (163.5); SVK_SWEPOL (PL->SE4) [PTC] (133.1); L13704_183  70% 420 Namsos-Ogndal + 300 Tunnsjødal-Verdal [CNE] (86.2); 16146_11  65% 420 Klæbu-Surna + 300 Klæbu-Orkdal [CNE] (23.9); AC_Maximum_SE3_SWL [AC] (19.0). dNP_SE4/da (0->200 MW) = 0.98

| added SE4 MW | SE3 | SE4 | spread | NP SE3 | NP SE4 | absorbed (MW) |
|---|---|---|---|---|---|---|
| 0 | 384.05 | 595.67 | 211.62 | -4008 | -2051 |  |
| 200 | 382.03 | 591.82 | 209.79 | -4018 | -1855 | NO1 79; NO2 150; NO3 -154; NO4 -14; NO5 50; FI 2; DK1 50; DK2 50; DK1_DE -27 |
| 500 | 378.00 | 585.63 | 207.63 | -4041 | -1559 | NO1 100; NO2 400; NO3 -345; NO4 -29; NO5 147; FI -9; DK1 100; DK2 150; DK1_DE -54 |
| 1000 | 368.25 | 570.19 | 201.95 | -4093 | -1071 | NO1 -150; NO2 700; NO3 -324; NO4 -18; NO5 124; FI -98; DK1 231; DK2 370; DK1_DE 58 |
| 1500 | 354.00 | 547.87 | 193.87 | -4171 | -607 | NO1 -550; NO2 1122; NO3 -293; NO4 -4; NO5 182; FI -199; DK1 300; DK2 700; DK1_DE 20 |
| 2000 | 332.01 | 513.17 | 181.16 | -4283 | -158 | SE1 -50; SE2 -50; NO1 -500; NO2 1137; NO3 -300; NO4 244; NO5 259; FI -450; DK1 400; DK2 821; SE4_BC 136; DK1_DE -34 |
| 3000 | 289.87 | 454.76 | 164.90 | -4517 | 755 | SE1 -100; SE2 -173; NO1 -421; NO2 1105; NO3 -310; NO4 558; NO5 400; FI -750; DK1 400; DK2 821; SE4_BC 771; SE4_NB 26; DK1_DE -34 |

### (iv) Added SE4 MW needed vs step 5 / step 14 (expensive QHs)

status: ok 300

| quantity | distribution (MW) |
|---|---|
| model_mw_to_se3_plus_1 | n=300 (finite 300), mean 4022, p10/25/50/75/90 1396/2539/4072/5537/6543 |
| model_mw_to_spread_10 | n=300 (finite 300), mean 3546, p10/25/50/75/90 869/2090/3516/4971/5996 |
| headroom_mw | n=300 (finite 300), mean 814, p10/25/50/75/90 300/300/300/1252/2032 |
| export_headroom_fb_mw | n=300 (finite 300), mean 514, p10/25/50/75/90 0/0/0/952/1732 |
| beta14_to_spread_10_mw | n=300 (finite 300), mean 6272, p10/25/50/75/90 1535/3165/6423/8857/11049 |
| beta14_to_se3_mw | n=300 (finite 300), mean 7181, p10/25/50/75/90 2444/4074/7332/9766/11958 |

15D headline metrics (expensive QHs, added SE4 only):

| added SE4 | mean dSE4 (EUR/MWh) | mean dSE3 | share with spread <= 10 (removed) |
|---|---|---|---|
| +500 MW | -11.3 | -4.0 | 3.7% |
| +1000 MW | -25.5 | -9.2 | 12.7% |
| +2000 MW | -52.4 | -20.7 | 24.0% |
| +3000 MW | -86.8 | -36.7 | 40.0% |

spread <= 10 reached with SE3 or SE4 near its curve floor: 0 QHs

finite & beta>0 (300 QHs): corr(model, beta-14) 0.16; median ratio model/beta-14 0.54; implied mean beta (spread-10)/MW = 0.0202 (median)

## `15b-dr-r3-s0.25`: 15B + DR, round-3 model (r3-s0.25)

### (iv) Added SE4 MW needed vs step 5 / step 14 (expensive QHs)

status: ok 300

| quantity | distribution (MW) |
|---|---|
| model_mw_to_se3_plus_1 | n=300 (finite 300), mean 3742, p10/25/50/75/90 967/2148/3672/5342/6445 |
| model_mw_to_spread_10 | n=300 (finite 300), mean 3231, p10/25/50/75/90 703/1621/3252/4717/5596 |
| headroom_mw | n=300 (finite 300), mean 814, p10/25/50/75/90 300/300/300/1252/2032 |
| export_headroom_fb_mw | n=300 (finite 300), mean 514, p10/25/50/75/90 0/0/0/952/1732 |
| beta14_to_spread_10_mw | n=300 (finite 300), mean 6272, p10/25/50/75/90 1535/3165/6423/8857/11049 |
| beta14_to_se3_mw | n=300 (finite 300), mean 7181, p10/25/50/75/90 2444/4074/7332/9766/11958 |

15D headline metrics (expensive QHs, added SE4 only):

| added SE4 | mean dSE4 (EUR/MWh) | mean dSE3 | share with spread <= 10 (removed) |
|---|---|---|---|
| +500 MW | -18.0 | -7.1 | 4.7% |
| +1000 MW | -34.8 | -13.6 | 15.3% |
| +2000 MW | -67.9 | -28.7 | 28.3% |
| +3000 MW | -103.0 | -45.8 | 47.7% |

spread <= 10 reached with SE3 or SE4 near its curve floor: 2 QHs

finite & beta>0 (300 QHs): corr(model, beta-14) 0.21; median ratio model/beta-14 0.48; implied mean beta (spread-10)/MW = 0.0228 (median)

## `15b-dr-r3-s4`: 15B + DR, round-3 model (r3-s4)

### (iv) Added SE4 MW needed vs step 5 / step 14 (expensive QHs)

status: ok 300

| quantity | distribution (MW) |
|---|---|
| model_mw_to_se3_plus_1 | n=300 (finite 300), mean 4252, p10/25/50/75/90 2080/2861/4297/5576/6631 |
| model_mw_to_spread_10 | n=300 (finite 300), mean 3731, p10/25/50/75/90 1094/2451/3750/5039/6172 |
| headroom_mw | n=300 (finite 300), mean 814, p10/25/50/75/90 300/300/300/1252/2032 |
| export_headroom_fb_mw | n=300 (finite 300), mean 514, p10/25/50/75/90 0/0/0/952/1732 |
| beta14_to_spread_10_mw | n=300 (finite 300), mean 6272, p10/25/50/75/90 1535/3165/6423/8857/11049 |
| beta14_to_se3_mw | n=300 (finite 300), mean 7181, p10/25/50/75/90 2444/4074/7332/9766/11958 |

15D headline metrics (expensive QHs, added SE4 only):

| added SE4 | mean dSE4 (EUR/MWh) | mean dSE3 | share with spread <= 10 (removed) |
|---|---|---|---|
| +500 MW | -7.3 | -2.2 | 2.3% |
| +1000 MW | -19.4 | -6.2 | 8.7% |
| +2000 MW | -43.3 | -16.0 | 18.3% |
| +3000 MW | -78.0 | -31.6 | 36.0% |

spread <= 10 reached with SE3 or SE4 near its curve floor: 0 QHs

finite & beta>0 (300 QHs): corr(model, beta-14) 0.16; median ratio model/beta-14 0.57; implied mean beta (spread-10)/MW = 0.0194 (median)

## `15b-dr-r3-s0.5`: 15B + DR, round-3 model (r3-s0.5)

### (iv) Added SE4 MW needed vs step 5 / step 14 (expensive QHs)

status: ok 300

| quantity | distribution (MW) |
|---|---|
| model_mw_to_se3_plus_1 | n=300 (finite 300), mean 3888, p10/25/50/75/90 1143/2275/3848/5498/6553 |
| model_mw_to_spread_10 | n=300 (finite 300), mean 3407, p10/25/50/75/90 742/1807/3359/4854/5850 |
| headroom_mw | n=300 (finite 300), mean 814, p10/25/50/75/90 300/300/300/1252/2032 |
| export_headroom_fb_mw | n=300 (finite 300), mean 514, p10/25/50/75/90 0/0/0/952/1732 |
| beta14_to_spread_10_mw | n=300 (finite 300), mean 6272, p10/25/50/75/90 1535/3165/6423/8857/11049 |
| beta14_to_se3_mw | n=300 (finite 300), mean 7181, p10/25/50/75/90 2444/4074/7332/9766/11958 |

15D headline metrics (expensive QHs, added SE4 only):

| added SE4 | mean dSE4 (EUR/MWh) | mean dSE3 | share with spread <= 10 (removed) |
|---|---|---|---|
| +500 MW | -14.3 | -5.4 | 4.0% |
| +1000 MW | -29.9 | -11.3 | 14.0% |
| +2000 MW | -59.5 | -24.4 | 27.0% |
| +3000 MW | -93.6 | -40.5 | 43.7% |

spread <= 10 reached with SE3 or SE4 near its curve floor: 0 QHs

finite & beta>0 (300 QHs): corr(model, beta-14) 0.18; median ratio model/beta-14 0.52; implied mean beta (spread-10)/MW = 0.0212 (median)

## `15b-dr-r3-s2`: 15B + DR, round-3 model (r3-s2)

### (iv) Added SE4 MW needed vs step 5 / step 14 (expensive QHs)

status: ok 300

| quantity | distribution (MW) |
|---|---|
| model_mw_to_se3_plus_1 | n=300 (finite 300), mean 4142, p10/25/50/75/90 1611/2773/4219/5576/6621 |
| model_mw_to_spread_10 | n=300 (finite 300), mean 3652, p10/25/50/75/90 986/2275/3633/5029/6182 |
| headroom_mw | n=300 (finite 300), mean 814, p10/25/50/75/90 300/300/300/1252/2032 |
| export_headroom_fb_mw | n=300 (finite 300), mean 514, p10/25/50/75/90 0/0/0/952/1732 |
| beta14_to_spread_10_mw | n=300 (finite 300), mean 6272, p10/25/50/75/90 1535/3165/6423/8857/11049 |
| beta14_to_se3_mw | n=300 (finite 300), mean 7181, p10/25/50/75/90 2444/4074/7332/9766/11958 |

15D headline metrics (expensive QHs, added SE4 only):

| added SE4 | mean dSE4 (EUR/MWh) | mean dSE3 | share with spread <= 10 (removed) |
|---|---|---|---|
| +500 MW | -9.0 | -3.0 | 3.0% |
| +1000 MW | -22.1 | -7.5 | 10.3% |
| +2000 MW | -47.2 | -18.0 | 20.7% |
| +3000 MW | -81.8 | -33.9 | 37.7% |

spread <= 10 reached with SE3 or SE4 near its curve floor: 0 QHs

finite & beta>0 (300 QHs): corr(model, beta-14) 0.15; median ratio model/beta-14 0.56; implied mean beta (spread-10)/MW = 0.0196 (median)

## `15b-dr-r3-ksfixed`: 15B + DR, round-3 model (r3-ksfixed)

### (iv) Added SE4 MW needed vs step 5 / step 14 (expensive QHs)

status: ok 300

| quantity | distribution (MW) |
|---|---|
| model_mw_to_se3_plus_1 | n=300 (finite 300), mean 3446, p10/25/50/75/90 1172/2090/3438/4648/5713 |
| model_mw_to_spread_10 | n=300 (finite 300), mean 2935, p10/25/50/75/90 742/1689/3027/4092/5088 |
| headroom_mw | n=300 (finite 300), mean 814, p10/25/50/75/90 300/300/300/1252/2032 |
| export_headroom_fb_mw | n=300 (finite 300), mean 514, p10/25/50/75/90 0/0/0/952/1732 |
| beta14_to_spread_10_mw | n=300 (finite 300), mean 6272, p10/25/50/75/90 1535/3165/6423/8857/11049 |
| beta14_to_se3_mw | n=300 (finite 300), mean 7181, p10/25/50/75/90 2444/4074/7332/9766/11958 |

15D headline metrics (expensive QHs, added SE4 only):

| added SE4 | mean dSE4 (EUR/MWh) | mean dSE3 | share with spread <= 10 (removed) |
|---|---|---|---|
| +500 MW | -15.9 | -4.7 | 5.3% |
| +1000 MW | -32.6 | -11.5 | 15.0% |
| +2000 MW | -66.2 | -25.9 | 32.0% |
| +3000 MW | -105.8 | -46.2 | 49.7% |

spread <= 10 reached with SE3 or SE4 near its curve floor: 1 QHs

finite & beta>0 (300 QHs): corr(model, beta-14) 0.18; median ratio model/beta-14 0.46; implied mean beta (spread-10)/MW = 0.0240 (median)

## `15b-dr-r3-extcap`: 15B + DR, round-3 model (r3-extcap)

### (iv) Added SE4 MW needed vs step 5 / step 14 (expensive QHs)

status: ok 300

| quantity | distribution (MW) |
|---|---|
| model_mw_to_se3_plus_1 | n=300 (finite 300), mean 3999, p10/25/50/75/90 1396/2520/4043/5537/6543 |
| model_mw_to_spread_10 | n=300 (finite 300), mean 3524, p10/25/50/75/90 859/2080/3516/4971/5996 |
| headroom_mw | n=300 (finite 300), mean 814, p10/25/50/75/90 300/300/300/1252/2032 |
| export_headroom_fb_mw | n=300 (finite 300), mean 514, p10/25/50/75/90 0/0/0/952/1732 |
| beta14_to_spread_10_mw | n=300 (finite 300), mean 6272, p10/25/50/75/90 1535/3165/6423/8857/11049 |
| beta14_to_se3_mw | n=300 (finite 300), mean 7181, p10/25/50/75/90 2444/4074/7332/9766/11958 |

15D headline metrics (expensive QHs, added SE4 only):

| added SE4 | mean dSE4 (EUR/MWh) | mean dSE3 | share with spread <= 10 (removed) |
|---|---|---|---|
| +500 MW | -12.5 | -4.2 | 5.0% |
| +1000 MW | -26.3 | -9.4 | 13.0% |
| +2000 MW | -53.1 | -21.1 | 24.7% |
| +3000 MW | -87.2 | -37.0 | 40.3% |

spread <= 10 reached with SE3 or SE4 near its curve floor: 0 QHs

finite & beta>0 (300 QHs): corr(model, beta-14) 0.16; median ratio model/beta-14 0.54; implied mean beta (spread-10)/MW = 0.0202 (median)

## `15b-dr-r3-qhgate`: 15B + DR, round-3 model (r3-qhgate)

### (iv) Added SE4 MW needed vs step 5 / step 14 (expensive QHs)

status: ok 300

| quantity | distribution (MW) |
|---|---|
| model_mw_to_se3_plus_1 | n=300 (finite 300), mean 3896, p10/25/50/75/90 1387/2422/3887/5439/6475 |
| model_mw_to_spread_10 | n=300 (finite 300), mean 3417, p10/25/50/75/90 859/2051/3428/4834/5801 |
| headroom_mw | n=300 (finite 300), mean 814, p10/25/50/75/90 300/300/300/1252/2032 |
| export_headroom_fb_mw | n=300 (finite 300), mean 514, p10/25/50/75/90 0/0/0/952/1732 |
| beta14_to_spread_10_mw | n=300 (finite 300), mean 6272, p10/25/50/75/90 1535/3165/6423/8857/11049 |
| beta14_to_se3_mw | n=300 (finite 300), mean 7181, p10/25/50/75/90 2444/4074/7332/9766/11958 |

15D headline metrics (expensive QHs, added SE4 only):

| added SE4 | mean dSE4 (EUR/MWh) | mean dSE3 | share with spread <= 10 (removed) |
|---|---|---|---|
| +500 MW | -12.4 | -4.6 | 4.0% |
| +1000 MW | -27.1 | -10.0 | 13.3% |
| +2000 MW | -55.3 | -21.9 | 24.7% |
| +3000 MW | -91.4 | -39.0 | 43.0% |

spread <= 10 reached with SE3 or SE4 near its curve floor: 0 QHs

finite & beta>0 (300 QHs): corr(model, beta-14) 0.15; median ratio model/beta-14 0.54; implied mean beta (spread-10)/MW = 0.0205 (median)

## `15b-dr-r3-periodcaps`: 15B + DR, round-3 model (r3-periodcaps)

### (iv) Added SE4 MW needed vs step 5 / step 14 (expensive QHs)

status: ok 300

| quantity | distribution (MW) |
|---|---|
| model_mw_to_se3_plus_1 | n=300 (finite 300), mean 4082, p10/25/50/75/90 1396/2646/4111/5684/6621 |
| model_mw_to_spread_10 | n=300 (finite 300), mean 3604, p10/25/50/75/90 889/2109/3535/5000/6162 |
| headroom_mw | n=300 (finite 300), mean 814, p10/25/50/75/90 300/300/300/1252/2032 |
| export_headroom_fb_mw | n=300 (finite 300), mean 514, p10/25/50/75/90 0/0/0/952/1732 |
| beta14_to_spread_10_mw | n=300 (finite 300), mean 6272, p10/25/50/75/90 1535/3165/6423/8857/11049 |
| beta14_to_se3_mw | n=300 (finite 300), mean 7181, p10/25/50/75/90 2444/4074/7332/9766/11958 |

15D headline metrics (expensive QHs, added SE4 only):

| added SE4 | mean dSE4 (EUR/MWh) | mean dSE3 | share with spread <= 10 (removed) |
|---|---|---|---|
| +500 MW | -11.1 | -4.0 | 3.7% |
| +1000 MW | -24.9 | -9.1 | 12.0% |
| +2000 MW | -50.7 | -20.1 | 24.0% |
| +3000 MW | -83.7 | -35.7 | 38.3% |

spread <= 10 reached with SE3 or SE4 near its curve floor: 0 QHs

finite & beta>0 (300 QHs): corr(model, beta-14) 0.17; median ratio model/beta-14 0.55; implied mean beta (spread-10)/MW = 0.0200 (median)

