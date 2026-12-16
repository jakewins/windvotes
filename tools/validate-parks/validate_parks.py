"""Validate data/wind-parks/*.toml (SE4) and data/wind-parks-se3/*.toml (SE3) against the
schema in TASK.md. The expected zone of a file follows from its folder.

Usage: validate-parks [--require-review] [--zone SE3] [files...]
       (default: all parks of --zone, SE4 if not given)
Exit code 1 if any file has errors.
"""

import datetime as dt
import sys
import tomllib
from collections import defaultdict
from pathlib import Path

PARKS_DIR = Path(__file__).resolve().parents[2] / "data" / "wind-parks"
PARKS_DIRS = {"SE4": PARKS_DIR, "SE3": PARKS_DIR.parent / "wind-parks-se3"}
# (lat range, lon range, wording) per zone. SE3 includes Gotland and the Baltic east to ~20.5 E.
BOUNDS = {"SE4": ((54.5, 58.0), (11.0, 18.5), "southern Sweden"),
          "SE3": ((55.9, 61.6), (10.5, 21.0), "SE3 (55.9-61.6 N, 10.5-21.0 E)")}

ENUMS = {
    "kind": {"onshore", "offshore"},
    "rejection.decided_by": {"municipality", "county_board", "court", "government"},
    "rejection.stage": {"early_dialogue", "consultation", "application", "appeal", "withdrawn"},
    "rejection.grounds": {"municipal_veto", "defence", "nature", "aviation", "other"},
    "review.verdict": {"ok", "ok_with_caveats", "disputed"},
}
REQUIRED = [
    "schema_version", "slug", "name", "kind", "bidding_zone", "bidding_zone_basis",
    "county", "municipality",
    "location.lat", "location.lon", "location.precision_km", "location.basis",
    "capacity.nameplate_mw", "capacity.basis", "capacity.is_estimate",
    "rejection.decided_by", "rejection.decision_body", "rejection.decision_date",
    "rejection.stage", "rejection.grounds", "rejection.final",
]
# Claims that must be backed by at least one source's `supports` list.
MUST_BE_SOURCED = [
    "rejection.decided_by", "rejection.decision_date", "bidding_zone", "location.lat",
]
SOURCE_KEYS = {"url", "title", "publisher", "accessed", "supports"}


def get(d, dotted):
    for part in dotted.split("."):
        if not isinstance(d, dict) or part not in d:
            return None
        d = d[part]
    return d


def zone_of(path: Path) -> str:
    return "SE3" if path.resolve().parent.name == PARKS_DIRS["SE3"].name else "SE4"


def check(path: Path, require_review: bool) -> list[str]:
    try:
        park = tomllib.loads(path.read_text())
    except tomllib.TOMLDecodeError as e:
        return [f"TOML parse error: {e}"]
    errs = []
    zone = zone_of(path)
    if park.get("schema_version") != 1:
        errs.append("schema_version must be 1")
    if park.get("slug") != path.stem:
        errs.append(f"slug {park.get('slug')!r} != filename {path.stem!r}")
    for key in REQUIRED:
        if get(park, key) is None:
            errs.append(f"missing {key}")
    for key, allowed in ENUMS.items():
        v = get(park, key)
        if v is not None and v not in allowed:
            errs.append(f"{key}={v!r} not in {sorted(allowed)}")
    if park.get("bidding_zone") not in (None, zone):
        errs.append(f"bidding_zone is {park['bidding_zone']!r}; only {zone} parks belong here")
    if zone != "SE4" and path.stem in {p.stem for p in PARKS_DIRS["SE4"].glob("*.toml")}:
        errs.append(f"slug {path.stem!r} is also an SE4 park (data/wind-parks/); slugs must be unique")

    lat, lon = get(park, "location.lat"), get(park, "location.lon")
    (lat0, lat1), (lon0, lon1), region = BOUNDS[zone]
    if isinstance(lat, (int, float)) and not lat0 <= lat <= lat1:
        errs.append(f"location.lat {lat} outside {region}")
    if isinstance(lon, (int, float)) and not lon0 <= lon <= lon1:
        errs.append(f"location.lon {lon} outside {region}")
    mw = get(park, "capacity.nameplate_mw")
    if mw is not None and not (isinstance(mw, (int, float)) and 0 < mw < 10000):
        errs.append(f"capacity.nameplate_mw {mw!r} implausible")
    n, tmw = get(park, "capacity.turbine_count"), get(park, "capacity.turbine_mw")
    if isinstance(n, int) and isinstance(tmw, (int, float)) and isinstance(mw, (int, float)):
        if mw > n * tmw * 1.05:
            errs.append(f"nameplate {mw} MW > turbine_count {n} x turbine_mw {tmw}")
    date = get(park, "rejection.decision_date")
    if date is not None and not (isinstance(date, dt.date) and dt.date(2014, 1, 1) <= date <= dt.date.today()):
        errs.append(f"rejection.decision_date {date!r} not a TOML date in 2014..today")

    sources = park.get("sources") or []
    if not sources:
        errs.append("no [[sources]]")
    supported = set()
    for i, s in enumerate(sources):
        missing = SOURCE_KEYS - s.keys()
        if missing:
            errs.append(f"sources[{i}] missing {sorted(missing)}")
        if not str(s.get("url", "")).startswith(("http://", "https://")):
            errs.append(f"sources[{i}].url is not a URL")
        supported.update(s.get("supports", []))
    must = MUST_BE_SOURCED + ([] if get(park, "capacity.is_estimate") else ["capacity.nameplate_mw"])
    for key in must:
        # a source supporting "rejection" covers every "rejection.*" field
        if not any(key == sup or key.startswith(sup + ".") for sup in supported):
            errs.append(f"{key} not listed in any source's `supports`")

    if "in_scope" in park and not isinstance(park["in_scope"], bool):
        errs.append("in_scope must be a bool")
    if park.get("in_scope") is False and not park.get("lead_decision"):
        errs.append("in_scope = false needs a lead_decision explaining why")
    ov = park.get("overlap")
    if ov is not None and not {"site_group", "counted", "reason"} <= ov.keys():
        errs.append("[overlap] needs site_group, counted, reason")
    if require_review:
        if get(park, "review.verdict") is None:
            errs.append("missing [review]")
    return errs


def main() -> None:
    args = sys.argv[1:]
    require_review = "--require-review" in args
    zone = "SE4"
    if "--zone" in args:
        i = args.index("--zone")
        zone = args[i + 1] if i + 1 < len(args) else ""
        if zone not in PARKS_DIRS:
            sys.exit(f"--zone must be one of {sorted(PARKS_DIRS)}")
        del args[i:i + 2]
    paths = [Path(a) for a in args if not a.startswith("--")] or sorted(PARKS_DIRS[zone].glob("*.toml"))
    bad = 0
    groups = defaultdict(list)
    for p in paths:
        errs = check(p, require_review)
        if errs:
            bad += 1
            print(f"FAIL {p.name}")
            for e in errs:
                print(f"  - {e}")
        try:
            park = tomllib.loads(p.read_text())
            ov = park.get("overlap")
            if ov and park.get("in_scope", True):
                groups[ov.get("site_group")].append((p.stem, ov.get("counted")))
        except tomllib.TOMLDecodeError:
            pass
    for g, members in groups.items():
        n = sum(1 for _, c in members if c)
        if n != 1:
            bad += 1
            print(f"FAIL site_group {g!r}: {n} counted members {members} (need exactly 1)")
    print(f"{len(paths)} files checked, {bad} problems")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
