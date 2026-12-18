"""Batch engine (micro_euphemia.batch) vs direct clear_qh."""

from datetime import datetime

import numpy as np
import polars as pl
import pytest

from micro_euphemia import clear_qh, prepare
from micro_euphemia.batch import HUBS_OF_INTEREST, OUT_BOOL, OUT_FLOAT, QHEngine, clear_points, main
from micro_euphemia.fbdata import UTC
from micro_euphemia.model import ModelParams

QHS = [datetime(2026, 12, 4, 15, 45, tzinfo=UTC), datetime(2026, 11, 9, 16, 15, tzinfo=UTC)]
PRICE_TOL = 1e-3      # EUR/MWh: ~1e-10 relative solver noise in C, / delta = 1 MW
OBJ_TOL = 1e-6        # EUR/h


def _points(seed, n=60):
    rng = np.random.default_rng(seed)
    cap3, cap4 = rng.dirichlet(np.ones(30)) * 6000, rng.dirichlet(np.ones(20)) * 4000
    a3, a4 = [0.0], [0.0]
    for _ in range(4):
        o3, o4 = rng.permutation(cap3), rng.permutation(cap4)
        for p in (0.2, 0.5, 0.8, 1.0):
            a3.append(o3[: int(p * 30)].sum() * 0.7)
            a4.append(o4[: int(p * 20)].sum() * 0.7)
    a3 += list(rng.uniform(0, 6000, n)) + [1000.0, 1000.0]
    a4 += list(rng.uniform(0, 4000, n)) + [500.0, 500.0]
    return np.array(a3), np.array(a4)


@pytest.mark.parametrize("ts", QHS)
@pytest.mark.parametrize("spec", [{}, {"cap": 250.0}, {"curves": "standin"},
                                  {"prm": ModelParams(neighbour_response="linear", nr_k=20.0)},
                                  {"prm": ModelParams(neighbour_response="responsive")},
                                  {"prm": ModelParams(add_bid_eur_mwh=None)},
                                  {"prm": ModelParams(extra_supply="SE4:1200:-2")},
                                  {"prm": ModelParams(extra_supply="SE4:1200:-2;SE3:1733:-2",
                                                      extra_supply_ptdf="SE3:SVK_SNITT_3 (ÖST>VÄST)@SE4;"
                                                                        "SE3:SVK_SNITT_3 (SE3)@SE4")}],
                         ids=["default", "cap250", "standin", "linear", "responsive", "mustrun",
                              "barseback", "both_plants_placed"])
def test_batch_matches_clear_qh(ts, spec):
    a3, a4 = _points(hash((ts, str(spec))) % 1000)
    r = clear_points(ts, a3, a4, **spec)
    for c in OUT_FLOAT + OUT_BOOL + ["status"]:
        assert len(r[c]) == len(a3)
    p = prepare(ts, curves=spec.get("curves", "auto"),
                prm=spec.get("prm") or ModelParams(cap_mw=spec.get("cap", np.inf)))
    for i in range(0, len(a3), 3):
        d = clear_qh(ts, {"SE3": a3[i], "SE4": a4[i]}, **spec)
        assert r["status"][i] == d["status"] == "ok"
        for z in ("se3", "se4"):
            assert abs(d[f"price_{z}"] - r[f"price_{z}_eur_mwh"][i]) < PRICE_TOL
            assert abs(d[f"price_range_{z}"][0] - r[f"price_left_{z}_eur_mwh"][i]) < PRICE_TOL
            assert abs(d[f"price_range_{z}"][1] - r[f"price_right_{z}_eur_mwh"][i]) < PRICE_TOL
            for c in ("curtailed_mw", "displaced_floor_supply_mw"):
                assert abs(d[f"{c}_{z}"] - r[f"{c}_{z}"][i]) < 1e-3, c
        dev = max([abs(d[f"net_position_{z}"] - r[f"net_position_{z}_mw"][i]) for z in ("se3", "se4")]
                  + [abs(d["hub_np"][h] - r[f"np_{h.lower()}_mw"][i]) for h in HUBS_OF_INTEREST])
        if dev > 1e-3:
            s = p.model.solve({"SE3": a3[i], "SE4": a4[i]})
            C, _ = QHEngine(p).evaluate(np.array([[a3[i], a4[i]]]))
            assert abs(s.obj - C[0, 0]) < OBJ_TOL
    assert r["price_se4_eur_mwh"][-1] == r["price_se4_eur_mwh"][-2]


def test_region_cost_equals_lp_optimum():
    ts = QHS[0]
    p = prepare(ts)
    eng = QHEngine(p)
    rng = np.random.default_rng(1)
    A = np.column_stack([rng.uniform(0, 6000, 150), rng.uniform(0, 4000, 150)])
    C, X = eng.evaluate(A)
    assert eng.stats.n_regions > 0 and eng.stats.n_self == 0
    for k in range(0, 150, 10):
        s = p.model.solve({"SE3": A[k, 0], "SE4": A[k, 1]})
        assert abs(s.obj - C[k, 0]) < OBJ_TOL * max(1.0, abs(s.obj))
    n = eng.stats.n_solves
    eng.evaluate(A[:20])
    assert eng.stats.n_solves == n


def test_no_fb_data_status():
    r = clear_points(datetime(2026, 11, 5, 23, 0, tzinfo=UTC), [0.0, 10.0], [0.0, 0.0])
    if r["status"][0] != "ok":
        assert set(r["status"]) == {r["status"][0]}
        assert np.isnan(r["price_se4_eur_mwh"]).all()


@pytest.mark.parametrize("workers", [1, 2])
def test_cli_roundtrip(tmp_path, workers):
    a3, a4 = _points(7, n=10)
    rows = []
    for ts in QHS:
        for k, (x, y) in enumerate(zip(a3, a4)):
            rows.append((ts, k, 10 * (k % 10), x, y))
    df = pl.DataFrame(rows, schema=["ts_utc", "draw", "pct", "added_mw_se3", "added_mw_se4"],
                      orient="row")
    inp, out = tmp_path / "in.pqt", tmp_path / "out.pqt"
    df.write_parquet(inp)
    main([str(inp), str(out), "-j", str(workers)])
    o = pl.read_parquet(out)
    assert o.height == df.height
    assert set(df.columns) <= set(o.columns)
    assert {"price_se3_eur_mwh", "price_se4_eur_mwh", "net_position_se4_mw", "np_se4_bc_mw",
            "near_floor_se4", "status"} <= set(o.columns)
    assert (o["status"] == "ok").all()
    j = o.filter(pl.col("draw") == 3).sort("ts_utc").row(0, named=True)
    d = clear_qh(j["ts_utc"].replace(tzinfo=UTC) if j["ts_utc"].tzinfo is None else j["ts_utc"],
                 {"SE3": j["added_mw_se3"], "SE4": j["added_mw_se4"]})
    assert abs(d["price_se4"] - j["price_se4_eur_mwh"]) < PRICE_TOL


def _curtailable(p):
    from dataclasses import replace

    from scipy.sparse import coo_matrix

    from micro_euphemia.model import QHModel

    lp = p.lp
    m, n = lp.A.shape
    A = lp.A.tocoo()
    rows = list(A.row) + [lp.bal_rows["SE3"], lp.bal_rows["SE4"]]
    cols = list(A.col) + [n, n + 1]
    vals = list(A.data) + [1.0, 1.0]
    lp2 = replace(lp, A=coo_matrix((vals, (rows, cols)), shape=(m, n + 2)),
                  c=np.concatenate([lp.c, [-2.0, -2.0]]),
                  col_lo=np.concatenate([lp.col_lo, [0.0, 0.0]]),
                  col_hi=np.concatenate([lp.col_hi, [0.0, 0.0]]),
                  col_names=lp.col_names + ["w[SE3]", "w[SE4]"])
    lp2.param_bounds = [("col", n, "SE3", 0.0, 1.0), ("col", n + 1, "SE4", 0.0, 1.0)]

    class Model(QHModel):
        def _set_added(self, added):
            for k, z in enumerate(("SE3", "SE4")):
                for r in (self.lp.bal_rows[z],):
                    self.h.changeRowBounds(r, self.lp.bal_base[z], self.lp.bal_base[z])
                self.h.changeColBounds(n + k, 0.0, max(0.0, float(added.get(z, 0.0))))

    return replace(p, lp=lp2, model=Model(lp2, p.model.prm))


def test_column_bound_parametrisation():
    ts = QHS[0]
    p2 = _curtailable(prepare(ts))
    eng = QHEngine(p2)
    a3, a4 = _points(3, n=40)
    A = np.column_stack([a3, a4])
    A = np.vstack([[[0.0, 500.0], [0.0, 0.0]], A])
    C, X = eng.evaluate(A)
    assert eng.stats.n_regions > 0 and eng.stats.n_self == 0
    d = p2.model.prm.delta_mw
    for k in range(0, len(A), 2):
        s = p2.model.solve({"SE3": A[k, 0], "SE4": A[k, 1]})
        assert abs(s.obj - C[k, 0]) < OBJ_TOL * max(1.0, abs(s.obj))
        pz = p2.model.prices({"SE3": A[k, 0], "SE4": A[k, 1]}, s.obj)
        assert abs(pz["SE4"]["price"] - (C[k, 3] - C[k, 4]) / (2 * d)) < PRICE_TOL
        assert abs(pz["SE3"]["price"] - (C[k, 1] - C[k, 2]) / (2 * d)) < PRICE_TOL
