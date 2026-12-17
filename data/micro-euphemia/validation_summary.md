# micro-Euphemia validation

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

