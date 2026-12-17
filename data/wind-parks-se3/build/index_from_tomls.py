#!/usr/bin/env python3
"""Regenerate the main table and the totals of data/wind-parks-se3/INDEX.md from the TOMLs.

The TOMLs (data/wind-parks-se3/*.toml) are the source of truth. This script reads them with
tomllib and writes two generated blocks into INDEX.md, between marker comments:

    <!-- BEGIN TABLE --> ... <!-- END TABLE -->
    <!-- BEGIN TOTALS --> ... <!-- END TOTALS -->

Everything outside the markers is hand-written prose and is left alone.

Per-row data NOT in the TOMLs comes from index_notes.json (next to this script): the
pre-TOML INDEX "SE3 / refusal confidence" note per slug and the finer offshore kind
(offshore-eez, offshore-territorial, offshore-eez+territorial, lake). Edit that file to change
a note; slugs missing from it get an empty note and the TOML kind.

Rules applied:
- in scope = TOML `in_scope` (default true); out-of-scope rows stay in the table, marked, with
  the first sentence(s) of `lead_decision`, and are left out of every in-scope total.
- counted = in scope AND overlap.counted (default true).
- MW = capacity.nameplate_mw ("est" when capacity.is_estimate); turbines = capacity.turbine_count
  ("?" when absent, adds 0).
- Order: offshore + lake by MW (largest first), then onshore by län (fixed order) and decision date.

Usage (from the repo root):
    python3 -I <scratch>/15a/scripts/index_from_tomls.py            # print both blocks
    python3 -I <scratch>/15a/scripts/index_from_tomls.py --write    # splice into INDEX.md
"""
import argparse
import glob
import json
import os
import re
import sys
import tomllib

HERE = os.path.dirname(os.path.abspath(__file__))
DEFAULT_REPO = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", ".."))

LAN_ORDER = ["Västra Götaland", "Halland", "Värmland", "Örebro", "Västmanland", "Dalarna", "Gävleborg",
             "Uppsala", "Stockholm", "Södermanland", "Östergötland", "Jönköping", "Kalmar", "Gotland"]

# research/13b-se3-refused-capacity.md (aggregate-based estimate, before the index existed)
R13B = {"onshore": (4.6, 7.3, 11.0), "offshore": (13.2, 17.5, 25.3)}


def fmt_num(x):
    if x is None:
        return "?"
    if abs(x - round(x)) < 1e-9:
        s = f"{int(round(x)):,}"
    else:
        s = f"{x:,.1f}"
    return s.replace(",", " ")


def short_reason(text, minlen=120):
    """First sentence of a lead_decision after the 'lieutenant:' prefix (two if the first is short)."""
    t = re.sub(r"^\s*\d{4}-\d{2}-\d{2}\s+15A lieutenant:\s*", "", text)
    parts = re.split(r"(?<=[.])\s+(?=[A-Z'(])", t)
    out = parts[0]
    if len(out) < minlen and len(parts) > 1:
        out += " " + parts[1]
    return out.strip()


def esc(s):
    return str(s).replace("|", "/").replace("\n", " ")


def load(repo):
    notes = json.load(open(os.path.join(HERE, "index_notes.json"), encoding="utf-8"))
    rows = []
    for f in sorted(glob.glob(os.path.join(repo, "data/wind-parks-se3/*.toml"))):
        d = tomllib.load(open(f, "rb"))
        cap, rej, ov, loc = d["capacity"], d["rejection"], d.get("overlap", {}), d["location"]
        n = notes.get(d["slug"], {})
        kind = d["kind"]
        fine = n.get("kind", kind)
        if kind == "onshore":
            fine = "onshore"
        elif not (fine.startswith("offshore") or fine == "lake"):
            fine = "offshore"
        in_scope = d.get("in_scope", True)
        counted = bool(in_scope and ov.get("counted", True))
        src = d["sources"][0] if d.get("sources") else {}
        rows.append(dict(
            slug=d["slug"], name=d["name"], kind=kind, fine=fine, kommun=d["municipality"], lan=d["county"],
            lat=loc["lat"], lon=loc["lon"], turb=cap.get("turbine_count"), mw=float(cap["nameplate_mw"]),
            est=bool(cap.get("is_estimate")), by=rej["decided_by"], date=str(rej["decision_date"]),
            stage=rej["stage"], final=rej.get("final", True), grounds=rej.get("grounds"),
            in_scope=in_scope, counted=counted, group=ov.get("site_group"),
            lead=d.get("lead_decision"), reviewed=("review" in d), note=n.get("note", ""),
            src_url=src.get("url", ""), src_quote=src.get("quote", ""),
        ))
    return rows


def order(rows):
    off = sorted([r for r in rows if r["kind"] != "onshore"], key=lambda r: (-r["mw"], r["slug"]))
    on = sorted([r for r in rows if r["kind"] == "onshore"],
                key=lambda r: (LAN_ORDER.index(r["lan"]) if r["lan"] in LAN_ORDER else 99, r["date"], r["slug"]))
    return off + on


def table(rows):
    out = []
    n_in = sum(r["in_scope"] for r in rows)
    out.append(f"Generated from {len(rows)} TOMLs by `index_from_tomls.py`; do not edit by hand (edit the TOML, "
               f"or `index_notes.json` for the notes column, and re-run). {n_in} rows in scope, "
               f"{len(rows) - n_in} out of scope (lead decisions), {sum(r['counted'] for r in rows)} counted.")
    out.append("")
    out.append("| # | slug | name | kind | kommun | län | lat, lon | turbines | MW (as applied) | refused by | year | stage "
               "| in scope / counted | site_group | SE3 / refusal confidence; notes | primary source |")
    out.append("|" + "---|" * 16)
    for i, r in enumerate(order(rows), 1):
        mw = fmt_num(r["mw"]) + (" est" if r["est"] else "")
        if not r["in_scope"]:
            sc = "**no** / –"
        else:
            sc = "yes / " + ("yes" if r["counted"] else "no")
        note = r["note"]
        if not r["final"] and "final: no" not in note and r["stage"] in ("application", "appeal"):
            note += "; **final: no**"
        if r["lead"]:
            tag = "OUT (lead)" if not r["in_scope"] else "lead"
            note += f"; **{tag}:** {short_reason(r['lead'])}"
        if not r["reviewed"]:
            note += "; *TOML review pending*"
        q = r["src_quote"]
        if len(q) > 90:
            q = q[:87].rstrip() + "…"
        src = r["src_url"] + (f' "{q}"' if q else "")
        out.append("| " + " | ".join(esc(x) for x in [
            i, f"`{r['slug']}`", r["name"], r["fine"], r["kommun"], r["lan"], f"{r['lat']}, {r['lon']}",
            fmt_num(r["turb"]), mw, r["by"], r["date"][:4], r["stage"], sc,
            f"`{r['group']}`" if r["group"] else "–", note, src]) + " |")
    return "\n".join(out)


def agg(rs):
    return len(rs), sum(r["turb"] or 0 for r in rs), sum(r["mw"] for r in rs), sum(r["turb"] is None for r in rs)


def cell(rs):
    n, t, m, unk = agg(rs)
    return f"{n} / {fmt_num(t)}{' (+' + str(unk) + ' ?)' if unk else ''} / {fmt_num(round(m))}"


def totals(rows):
    L = []
    ins = [r for r in rows if r["in_scope"]]
    cnt = [r for r in rows if r["counted"]]
    outs = [r for r in rows if not r["in_scope"]]
    on_c = [r for r in cnt if r["kind"] == "onshore"]
    off_c = [r for r in cnt if r["kind"] != "onshore"]
    n, t, m, _ = agg(on_c)
    n2, t2, m2, _ = agg(off_c)
    L.append(f"Generated by `index_from_tomls.py` from {len(rows)} TOMLs. Turbines are as applied (`capacity.turbine_count`); "
             f"rows with an unknown count add 0 and are flagged \"(+N ?)\". MW is `capacity.nameplate_mw` (stated or estimated). "
             f"\"Gross\" = every in-scope row; \"counted\" = in scope and `overlap.counted` (one per site_group). "
             f"Out-of-scope rows (lead decisions) are in no total except the out-of-scope list.")
    L.append("")
    L.append(f"**Headline (counted):** onshore **{n} rows / {fmt_num(t)} turbines / {fmt_num(round(m))} MW**; "
             f"offshore + lake **{n2} rows / {fmt_num(t2)} turbines / {fmt_num(round(m2))} MW**; "
             f"total {n + n2} rows / {fmt_num(t + t2)} turbines / {fmt_num(round(m + m2))} MW.")
    L.append("")
    L.append("**By kind** (rows / turbines / MW)")
    L.append("")
    L.append("| kind | in scope, gross | in scope, counted | out of scope (lead decisions) |")
    L.append("|---|---|---|---|")
    kinds = ["onshore", "offshore-territorial", "offshore-eez", "offshore-eez+territorial", "lake"]
    for k in kinds + sorted({r["fine"] for r in rows} - set(kinds)):
        a = [r for r in rows if r["fine"] == k]
        if not a:
            continue
        L.append(f"| {k} | {cell([r for r in a if r['in_scope']])} | {cell([r for r in a if r['counted']])} | "
                 f"{cell([r for r in a if not r['in_scope']])} |")
    for lab, pred in [("offshore + lake", lambda r: r["kind"] != "onshore")]:
        a = [r for r in rows if pred(r)]
        L.append(f"| *{lab}* | *{cell([r for r in a if r['in_scope']])}* | *{cell([r for r in a if r['counted']])}* | "
                 f"*{cell([r for r in a if not r['in_scope']])}* |")
    L.append(f"| **total** | **{cell(ins)}** | **{cell(cnt)}** | **{cell(outs)}** |")
    L.append("")
    L.append("**By refuser (`rejection.decided_by`; rows / turbines / MW, gross → counted)**")
    L.append("")
    L.append("| decided_by | onshore | offshore + lake |")
    L.append("|---|---|---|")
    for by in ["municipality", "county_board", "court", "government"] + sorted({r["by"] for r in ins} - {"municipality", "county_board", "court", "government"}):
        cells = []
        for on in (True, False):
            g = [r for r in ins if r["by"] == by and (r["kind"] == "onshore") == on]
            c = [r for r in g if r["counted"]]
            if not g:
                cells.append("–")
            elif agg(g) == agg(c):
                cells.append(f"{cell(g)} (all counted)")
            else:
                cells.append(f"{cell(g)} → {cell(c)}")
        L.append(f"| {by} | {cells[0]} | {cells[1]} |")
    L.append("")
    lan_parts = []
    for lan in LAN_ORDER:
        a = [r for r in on_c if r["lan"] == lan]
        if a:
            lan_parts.append((agg(a)[2], f"{lan} {cell(a)}"))
    L.append("**Counted onshore by län (rows / turbines / MW):** " + "; ".join(p for _, p in sorted(lan_parts, key=lambda x: -x[0])) + ".")
    L.append("")
    est = sum(r["mw"] for r in on_c if r["est"])
    L.append(f"**Estimated MW:** {fmt_num(round(est))} of {fmt_num(round(m))} counted onshore MW "
             f"({100 * est / m:.0f} %) is an estimate (`is_estimate = true`, turbines × the RULES.md band); "
             f"offshore + lake: {fmt_num(round(sum(r['mw'] for r in off_c if r['est'])))} of {fmt_num(round(m2))} MW.")
    def weak(note):
        levels = re.findall(r"\b(?:zone|refusal) (medium-high|medium|low|high)\b", note.split(":")[0] + ":")
        return any(lv in ("medium", "low") for lv in levels)
    med = [r for r in on_c if weak(r["note"])]
    L.append(f"**Confidence (from the notes column, pre-TOML ratings):** {len(med)} counted onshore rows, "
             f"{fmt_num(round(sum(r['mw'] for r in med)))} MW ({100 * sum(r['mw'] for r in med) / m:.0f} % of counted onshore MW), "
             f"carry a zone or refusal confidence of \"medium\" or lower: " + ", ".join(f"`{r['slug']}`" for r in med) + ".")
    L.append("")
    L.append("**Out of scope (in the table, not in any total):**")
    L.append("")
    L.append("| slug | kind | turbines | MW | lead decision (short) |")
    L.append("|---|---|---|---|---|")
    for r in sorted(outs, key=lambda r: -r["mw"]):
        L.append(f"| `{r['slug']}` | {r['fine']} | {fmt_num(r['turb'])} | {fmt_num(r['mw'])}{' est' if r['est'] else ''} | "
                 f"{esc(short_reason(r['lead'] or 'no lead_decision recorded'))} |")
    no_, to_, mo_, _ = agg(outs)
    on_o = [r for r in outs if r["kind"] == "onshore"]
    L.append(f"| **total** | | {fmt_num(to_)} | {fmt_num(round(mo_))} | onshore {cell(on_o)}; offshore {cell([r for r in outs if r['kind'] != 'onshore'])} |")
    L.append("")
    lo, ce, hi = R13B["onshore"]
    olo, oce, ohi = R13B["offshore"]
    gw, gw2 = m / 1000, m2 / 1000
    on_g = agg([r for r in ins if r["kind"] == "onshore"])
    L.append("**Compared with research/13b** (aggregate-based estimate made before this index).")
    L.append("")
    L.append("| | this index, counted | 13b low | 13b central | 13b high | index / central |")
    L.append("|---|---|---|---|---|---|")
    L.append(f"| onshore | {gw:.2f} GW ({fmt_num(t)} turbines) | {lo} GW (≈1 050) | {ce} GW (≈1 410) | {hi} GW (≈1 850) | "
             f"{100 * gw / ce:.0f} % (turbines {100 * t / 1410:.0f} %) |")
    L.append(f"| offshore + lake | {gw2:.2f} GW | {olo} GW | {oce} GW | {ohi} GW | {100 * gw2 / oce:.0f} % |")
    L.append("")
    L.append(f"Onshore counted is {100 * gw / lo:.0f} % of 13b's low and {100 * gw / hi:.0f} % of its high; in-scope gross onshore is "
             f"{on_g[2] / 1000:.2f} GW. Putting the onshore out-of-scope rows back would add {fmt_num(round(agg(on_o)[2]))} MW "
             f"(not all of it counted: Ekesbo shares a counted site; Ingarp and Gunnilstorp share one site, now with no counted member).")
    return "\n".join(L)


def splice(text, name, block):
    # markers must stand on their own line (so prose that mentions them is never matched)
    b, e = f"\n<!-- BEGIN {name} -->\n", f"\n<!-- END {name} -->\n"
    if text.count(b) != 1 or text.count(e) != 1:
        sys.exit(f"expected exactly one BEGIN/END {name} marker line in INDEX.md")
    pre, rest = text.split(b, 1)
    _, post = rest.split(e, 1) if not rest.startswith(e[1:]) else ("", rest[len(e) - 1:])
    return f"{pre}{b}{block}{e}{post}"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", default=DEFAULT_REPO)
    ap.add_argument("--write", action="store_true", help="splice the blocks into INDEX.md")
    a = ap.parse_args()
    rows = load(a.repo)
    tb, to = table(rows), totals(rows)
    if a.write:
        p = os.path.join(a.repo, "data/wind-parks-se3/INDEX.md")
        txt = open(p, encoding="utf-8").read()
        txt = splice(splice(txt, "TABLE", tb), "TOTALS", to)
        open(p, "w", encoding="utf-8").write(txt)
        print(f"wrote {p}: {len(rows)} rows")
    else:
        print(tb)
        print()
        print(to)


if __name__ == "__main__":
    main()
