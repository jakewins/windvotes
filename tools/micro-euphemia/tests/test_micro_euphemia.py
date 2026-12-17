"""Run: UV_CACHE_DIR=$TMPDIR/uv-cache uv run --package micro-euphemia --with pytest \
        pytest tools/micro-euphemia/tests -q"""

from datetime import datetime

import numpy as np
import pytest

from micro_euphemia import clear_qh, prepare
from micro_euphemia.curves import ZoneCurve
from micro_euphemia.dualfit import DualFit
from micro_euphemia.fbdata import (AREA_MASK, EXTERNAL, HUB_IDX, HUBS, INTERNAL_LOSS,
                                   INTERNAL_PAIRS, QH, UTC, load_qh)
from micro_euphemia.model import ModelParams, QHModel, build_lp

QHS = [datetime(2026, 12, 4, 15, 45, tzinfo=UTC), datetime(2026, 11, 9, 16, 15, tzinfo=UTC),
       datetime(2026, 11, 10, 7, 30, tzinfo=UTC), datetime(2026, 12, 12, 8, 0, tzinfo=UTC),
       datetime(2026, 10, 20, 6, 45, tzinfo=UTC)]


@pytest.mark.parametrize("ts", QHS)
def test_np0_feasible_and_area_balanced(ts):
    q = load_qh(ts)
    assert q is not None
    assert q.margin.min() > -1e-3
    for area, m in AREA_MASK.items():
        assert abs(q.np0[m].sum()) < 1e-3, area


def test_missing_netpos_qh_is_no_fb_data():
    """2026-11-06 (CET): 32 QH (spanning backup) published without net positions."""
    from datetime import date
    from micro_euphemia.fbdata import load_day
    d = load_day(date(2026, 11, 6))
    t0 = datetime(2026, 11, 5, 23, 0, tzinfo=UTC).timestamp()
    absent = sorted({t0 + 900 * i for i in range(96)} - {t.timestamp() for t in d})
    assert len(absent) == 32
    r = clear_qh(datetime.fromtimestamp(absent[0], UTC), {}, curves="standin")
    assert r["status"] == "no_fb_data"


@pytest.mark.parametrize("ts", QHS)
def test_baseline_reproduces_observed_standin(ts):
    r = clear_qh(ts, {}, curves="standin")
    assert r["status"] == "ok"
    for z in ("se3", "se4"):
        assert abs(r[f"price_{z}"] - r[f"p_obs_{z}"]) < 0.05, (z, r[f"price_{z}"], r[f"p_obs_{z}"])
        assert abs(r[f"net_position_{z}"] - r[f"np0_{z}"]) < 13.0  # within the observed 25 MW step


@pytest.mark.parametrize("ts", QHS[:4])
def test_sign_conventions_added_se4(ts):
    """Adding SE4 MW never raises SE4's net import (NP never falls) nor its price."""
    prev_np, prev_p = -np.inf, np.inf
    for a in range(0, 3001, 500):
        r = clear_qh(ts, {"SE4": a}, curves="standin")
        assert r["status"] == "ok"
        assert r["net_position_se4"] >= prev_np - 1e-6
        assert r["price_se4"] <= prev_p + 1e-6
        prev_np, prev_p = r["net_position_se4"], r["price_se4"]


@pytest.mark.parametrize("ts", QHS[:4])
@pytest.mark.parametrize("added", [{"SE4": 1500.0}, {"SE3": 2000.0}, {"SE3": 500.0, "SE4": 2500.0}])
def test_balance_pairs_absorb_only(ts, added):
    p = prepare(ts, curves="standin")
    sol = p.model.solve({"SE3": added.get("SE3", 0.0), "SE4": added.get("SE4", 0.0)})
    assert sol.status == "ok"
    lp, x = p.lp, sol.x
    np_new = p.qh.np0 + x[lp.delta_cols]
    # per-area balance
    for area, m in AREA_MASK.items():
        assert abs(np_new[m].sum()) < 1e-4, area
    # pair bookkeeping with losses
    for a, b, n in INTERNAL_PAIRS:
        gp_ab, gm_ab, gp_ba, gm_ba = lp.pair_cols[n]
        f0ab, f0ba = lp.f0[n]
        fab = f0ab + x[gp_ab] - x[gm_ab]
        fba = f0ba + x[gp_ba] - x[gm_ba]
        ell = INTERNAL_LOSS[n]
        assert fab >= -1e-6 and fba >= -1e-6
        assert abs(np_new[HUB_IDX[a]] - (-fab + (1 - ell) * fba)) < 1e-4
        assert abs(np_new[HUB_IDX[b]] - ((1 - ell) * fab - fba)) < 1e-4
    # absorb-only: every non-free zone and external hub only lowers its NP
    r = clear_qh(ts, added, curves="standin")
    for h, v in r["absorbed_mw"].items():
        assert v >= -1e-6, (h, v)
    # FB rows hold
    viol = p.qh.ptdf @ np_new - p.qh.ram
    assert viol.max() < 1e-3


@pytest.mark.parametrize("ts", QHS[:4])
def test_external_gate_and_cap(ts):
    p = prepare(ts, curves="standin")
    for h in EXTERNAL:
        v = p.lp.values[h]
        rc, ec = p.lp.ext_cols[h]
        if v["p_ext"] is None:  # no far-side price: hub held fixed
            assert p.lp.col_hi[ec] == 0.0 and p.lp.col_hi[rc] == 0.0
            continue
        if not v["gate_open"]:
            assert p.lp.col_hi[ec] == 0.0
        # values never exceed the hub's implied price (no arbitrage at the observed point)
        assert v["v_export"] <= v["P_hat"] + 1e-9
        assert v["v_import_reduction"] <= v["P_hat"] + 1e-9
    # hourly blocks are fixed in the central case
    r = clear_qh(ts, {"SE4": 2000}, curves="standin")
    assert abs(r["absorbed_mw"]["SE4_SP"]) < 1e-6
    assert abs(r["hub_delta"]["SE3_KS"]) < 1e-6
    # cap = 0: no absorber or external hub moves
    r0 = clear_qh(ts, {"SE4": 2000}, curves="standin", cap=0.0)
    assert r0["status"] == "ok"
    assert max(abs(v) for v in r0["absorbed_mw"].values()) < 1e-6


def _toy_qh():
    """Two rows NP_SE4 <= 0 and -NP_SE4 <= 0: SE4 islanded (otherwise SE3 and SE4 trade
    freely through the unconstrained AC grid)."""
    ptdf = np.zeros((2, 31))
    ptdf[0, HUB_IDX["SE4"]] = 1.0
    ptdf[1, HUB_IDX["SE4"]] = -1.0
    return QH(datetime(2026, 1, 1, tzinfo=UTC), ["max", "min"], ["AC", "AC"], ["", ""],
              ["x", "y"], ptdf, np.array([0.0, 0.0]), np.zeros(31))


def test_price_midpoint_rule_on_toy_lp():
    """SE4 alone (cap 0, all HVDC fixed): steps 100 MW @ 10 and 100 MW @ 20, demand 100 MW
    -> the observed point is the kink; the price range is [10, 20] and the midpoint 15."""
    qh = _toy_qh()
    cv = {"SE4": ZoneCurve("SE4", np.array([10.0, 20.0]), np.array([100.0, 100.0]), 100.0,
                           np.zeros(0), np.zeros(0), 0.0, 15.0, "toy"),
          "SE3": ZoneCurve("SE3", np.array([5.0, 7.0]), np.array([100.0, 100.0]), 50.0,
                           np.zeros(0), np.zeros(0), 0.0, 5.0, "toy")}
    P = np.full(31, 15.0)
    fit = DualFit(P, {"NORDIC": 15.0, "DK1": 15.0}, np.zeros(2), np.zeros(2, bool), {}, {},
                  0.0, 0.0, "ok", "fit")
    prm = ModelParams(cap_mw=0.0, fix_internal_hvdc=True)
    lp = build_lp(qh, cv, {}, fit, prm)
    m = QHModel(lp, prm)
    s = m.solve({})
    pz = m.prices({}, s.obj)
    assert pz["SE4"]["left"] == pytest.approx(20.0)
    assert pz["SE4"]["right"] == pytest.approx(10.0)
    assert pz["SE4"]["price"] == pytest.approx(15.0)
    # inside a step: unique price
    s = m.solve({"SE4": 50.0})
    pz = m.prices({"SE4": 50.0}, s.obj)
    assert pz["SE4"]["price"] == pytest.approx(10.0)
    assert pz["SE3"]["price"] == pytest.approx(5.0)


@pytest.mark.parametrize("ts", QHS[:3])
def test_linear_neighbours_k0_equals_fixed_and_k_lowers_export(ts):
    lin0 = ModelParams(neighbour_response="linear", nr_k=0.0)
    link = ModelParams(neighbour_response="linear", nr_k=3500.0)
    for a in (0.0, 500.0, 1500.0):
        rf = clear_qh(ts, {"SE4": a}, curves="standin")
        r0 = clear_qh(ts, {"SE4": a}, curves="standin", prm=lin0)
        rk = clear_qh(ts, {"SE4": a}, curves="standin", prm=link)
        assert abs(rf["price_se4"] - r0["price_se4"]) < 1e-6
        assert abs(rf["net_position_se4"] - r0["net_position_se4"]) < 1e-6
        # declining neighbour values: no more export, no higher SE4 price than fixed
        assert rk["net_position_se4"] <= rf["net_position_se4"] + 1e-6
        assert rk["price_se4"] <= rf["price_se4"] + 1e-6
        for v in rk["absorbed_mw"].values():
            assert v >= -1e-6
    # baseline unchanged by k
    rb = clear_qh(ts, {}, curves="standin", prm=link)
    assert abs(rb["price_se4"] - rb["p_obs_se4"]) < 0.05


def test_linear_segments_decline():
    ts = QHS[0]
    p = prepare(ts, curves="standin", prm=ModelParams(neighbour_response="linear", nr_k=1000.0))
    assert p.lp.seg_cols
    for h, cols in p.lp.seg_cols.items():
        vals = [-p.lp.c[j] for j in cols]
        assert all(b <= a + 1e-9 for a, b in zip(vals, vals[1:])), h  # concave value
        assert vals[0] <= p.lp.values[h].get("v", max(p.lp.values[h].get("v_import_reduction", -1e9),
                                                       p.lp.values[h].get("v_export", -1e9)))
