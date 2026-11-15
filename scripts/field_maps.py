#!/usr/bin/env python3
"""Field observations from the FieldMaps app — gardens, fires, tracks, events.

A different dataset from the clan boundaries and kept apart from them. These
are things people saw and recorded as they worked: a new cocoa garden, a
bush fire a week old, a meeting, a vanilla vine drying up. They are points,
short lines and small areas, not boundaries, and nothing here feeds the
boundary pipeline or moves any clan figure.

The drops arrive in Google Drive under `_reports/field_maps/<date>/`, the
same content as GeoJSON and KML. The GeoJSON is the copy of record and is
kept under `data/raw/field_maps/<date>/`, unedited like any raw data.

Two things this reports and does not fix:

  * App testing mixed in with real observations. The app was taught at
    Afore Station, so dozens of records sit on the guesthouse with notes
    reading "Testing", "Training app", "Practical test two". They are
    marked, not deleted — only the person who recorded one can say it was
    a test.

  * Clan names that are not the forum's. The app's clan picker offers
    names that do not match the Kiara Combined Forum's list, and one of
    the stewards says so in her own note. Each mismatch is reported
    against the roster, by zone. None is corrected here.

Usage:
    python3.13 scripts/field_maps.py                    # the latest drop
    python3.13 scripts/field_maps.py --drop 2026-11-16
    python3.13 scripts/field_maps.py --map output/field_maps.png
"""

from __future__ import annotations

import argparse
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import dataio  # noqa: E402

DROPS = dataio.REPO_ROOT / "data" / "raw" / "field_maps"

# Afore Station: the guesthouse and the ground immediately around it, where
# the app was taught. A record here is not automatically a test, but a test
# is almost always here.
STATION = (148.3874, -9.1390)
STATION_M = 400.0

# Words a steward uses when they are trying the app rather than recording
# something. "yesting" is in the data as typed.
TEST_WORDS = ("test", "testing", "yesting", "training", "practical",
              "practice", "trial")


def drops() -> list:
    return sorted(p for p in DROPS.glob("*") if p.is_dir()) if DROPS.exists() \
        else []


def load(drop: Path) -> list:
    """Every feature in a drop, flattened to what matters here."""
    found = []
    for path in sorted(drop.glob("*.geojson")):
        book = json.loads(path.read_text(encoding="utf-8"))
        for feature in book.get("features", []):
            props = dict(feature.get("properties") or {})
            props["_geometry"] = (feature.get("geometry") or {}).get("type")
            props["_where"] = _first_point(feature.get("geometry") or {})
            props["_file"] = path.name
            found.append(props)
    return found


def _first_point(geometry: dict):
    """One coordinate per feature, enough to place it on a map."""
    coords = geometry.get("coordinates")
    while isinstance(coords, list) and coords and isinstance(coords[0], list):
        coords = coords[0]
    if isinstance(coords, list) and len(coords) >= 2:
        return float(coords[0]), float(coords[1])
    return None


def _metres(a, b) -> float:
    """Rough ground distance. Good enough to tell 40 m from 40 km."""
    if not a or not b:
        return float("inf")
    import math
    lon1, lat1 = a
    lon2, lat2 = b
    x = (lon2 - lon1) * 111_320 * math.cos(math.radians((lat1 + lat2) / 2))
    y = (lat2 - lat1) * 110_540
    return math.hypot(x, y)


def at_station(row) -> bool:
    return _metres(row.get("_where"), STATION) <= STATION_M


def says_test(row) -> bool:
    text = f"{row.get('title','')} {row.get('notes','')}".lower()
    return any(word in text for word in TEST_WORDS)


def looks_like_practice(row) -> bool:
    """Marked, never deleted. The recorder is the one who knows.

    Only what the record says about itself counts. Being at Afore Station
    is reported separately and is not evidence on its own: the app was
    taught there, but people also live and garden there, and Joseph Ena
    Mumua's 333 m2 cocoa garden -- mapped at a landowner's request, 230 m
    from the guesthouse -- is not a test.
    """
    return says_test(row)


def roster_names() -> dict:
    """Clan names the forum settled, by zone."""
    where = dataio.REFERENCE_DIR / "clan_roster.json"
    try:
        book = json.loads(where.read_text(encoding="utf-8"))
    except Exception:
        return {}
    by_zone = defaultdict(set)
    for entry in book.get("entries", []):
        by_zone[entry["zone"]].add(entry["clan"])
    return dict(by_zone)


def zone_of(row) -> str:
    """"Z07A — Zone 7A" is how the app writes it; the roster says "Zone 7A"."""
    zone = str(row.get("zone") or "").strip()
    if "—" in zone:
        zone = zone.split("—", 1)[1].strip()
    return zone


def clan_check(rows: list) -> list:
    """Clan names in the drop set against the forum's list, by zone.

    Reported, never corrected. A name that is not on the list may be a
    spelling, a sub-clan, a place that is not a clan at all, or a zone
    recorded wrongly — and only the zone staff can say which.
    """
    by_zone = roster_names()
    seen = Counter()
    for row in rows:
        clan = str(row.get("clan") or "").strip()
        if clan:
            seen[(zone_of(row), clan)] += 1
    out = []
    for (zone, clan), count in sorted(seen.items()):
        on_list = clan in by_zone.get(zone, set())
        elsewhere = sorted(z for z, names in by_zone.items() if clan in names)
        out.append({"zone": zone, "clan": clan, "records": count,
                    "on_the_list_here": on_list, "on_the_list_in": elsewhere})
    return out


def outside_mca(rows: list) -> list:
    """Records that fall outside the conservation area boundary.

    Not an error in itself -- staff travel, and a meeting can be held
    anywhere -- but a record 40 km out with a zone on it is worth a look
    before anyone counts it as being in that zone.
    """
    mca = dataio.load_boundary()
    if mca is None:
        return []
    import geopandas as gpd
    from shapely.geometry import Point
    shape = gpd.GeoSeries([mca], crs=dataio.METRIC_CRS).to_crs(4326).iloc[0]
    out = []
    for row in rows:
        where = row.get("_where")
        if where and not shape.covers(Point(where)):
            out.append(row)
    return out


def report(rows: list) -> str:
    lines = []
    practice = [r for r in rows if looks_like_practice(r)]
    real = [r for r in rows if not looks_like_practice(r)]
    station = [r for r in rows if at_station(r)]
    lines.append(f"{len(rows)} records: {len(real)} observations, "
                 f"{len(practice)} that say they are tests or training")
    lines.append(f"{len(station)} of the {len(rows)} sit within "
                 f"{STATION_M:.0f} m of Afore Station, where the app was "
                 f"taught. That is context, not a verdict.")
    lines.append("")

    lines.append("By steward")
    by_steward = Counter((r.get("steward") or "(unnamed)") for r in rows)
    for steward, count in by_steward.most_common():
        kept = sum(1 for r in rows
                   if (r.get("steward") or "(unnamed)") == steward
                   and not looks_like_practice(r))
        lines.append(f"  {steward:24} {count:3} records, {kept:3} observations")
    lines.append("")

    lines.append("By category")
    for category, count in Counter((r.get("category") or "(none)")
                                   for r in real).most_common():
        lines.append(f"  {category:24} {count:3}")
    lines.append("")

    lines.append("By zone, as the app recorded it")
    for zone, count in Counter(zone_of(r) or "(none)"
                               for r in rows).most_common():
        lines.append(f"  {zone:24} {count:3}")
    lines.append("")

    dates = sorted(str(r.get("date") or "") for r in rows if r.get("date"))
    if dates:
        lines.append(f"Dates: {dates[0]} to {dates[-1]}")
        lines.append("")

    away = outside_mca(rows)
    if away:
        lines.append("Recorded outside the conservation area")
        for row in away:
            where = row.get("_where")
            lines.append(f"  {str(row.get('steward') or ''):20} "
                         f"{zone_of(row) or '(no zone)':10} "
                         f"{str(row.get('title') or '')[:38]:40} "
                         f"{where[0]:.3f}, {where[1]:.3f}")
        lines.append("")

    lines.append("Clan names against the forum's list")
    for row in clan_check(rows):
        if row["on_the_list_here"]:
            mark = "on the list"
        elif row["on_the_list_in"]:
            mark = "on the list in " + ", ".join(row["on_the_list_in"])
        else:
            mark = "NOT on the list"
        lines.append(f"  {row['zone'] or '(no zone)':10} "
                     f"{row['clan']:16} {row['records']:3}  {mark}")
    return "\n".join(lines)


def draw(rows: list, out_path: Path) -> Path:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.lines import Line2D

    figure, axis = plt.subplots(figsize=(11, 10), dpi=170)
    mca = dataio.load_boundary()
    if mca is not None:
        import geopandas as gpd
        gpd.GeoSeries([mca], crs=dataio.METRIC_CRS).to_crs(4326) \
            .boundary.plot(ax=axis, color="#475569", linewidth=1.2, zorder=1)

    paint = {"Cash-crop garden": "#15803d", "Forest fire": "#dc2626",
             "Track / path": "#6b5b95", "Road / track": "#6b5b95",
             "Plant problem": "#f59e0b", "Non-compliance": "#be123c",
             "Hazard / event": "#be123c", "Infrastructure": "#0284c7",
             "Other": "#64748b"}
    for row in rows:
        where = row.get("_where")
        if not where:
            continue
        practice = looks_like_practice(row)
        axis.plot(where[0], where[1], "o",
                  color=paint.get(row.get("category"), "#64748b"),
                  markersize=4 if practice else 8,
                  alpha=0.35 if practice else 0.95,
                  markeredgecolor="white", markeredgewidth=0.6,
                  zorder=4 if practice else 6)

    keys = [Line2D([], [], marker="o", linestyle="", color=colour,
                   markersize=8, label=name)
            for name, colour in paint.items()
            if any(r.get("category") == name for r in rows)]
    keys.append(Line2D([], [], marker="o", linestyle="", color="#94a3b8",
                       markersize=4, alpha=0.5,
                       label="faded: says it is a test or training"))
    axis.legend(handles=keys, loc="lower left", fontsize=8, framealpha=0.95)
    station = sum(1 for r in rows if at_station(r))
    axis.set_title("MCA field observations — where they were recorded\n"
                   f"{station} of {len(rows)} sit on Afore Station, where "
                   "the app was taught, and overlap each other there",
                   fontsize=12)
    axis.set_xlabel("Longitude")
    axis.set_ylabel("Latitude")
    axis.set_aspect("equal", adjustable="datalim")
    out_path.parent.mkdir(parents=True, exist_ok=True)
    figure.savefig(out_path, bbox_inches="tight")
    return out_path


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description=__doc__,
        formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--drop", help="the dated drop, e.g. 2026-11-16")
    parser.add_argument("--map", dest="map_to", type=Path,
                        help="write a map of where the records sit")
    args = parser.parse_args(argv)

    available = drops()
    if not available:
        print(f"No drops under {DROPS}.")
        return 1
    drop = (DROPS / args.drop) if args.drop else available[-1]
    if not drop.exists():
        print(f"No drop {drop.name}. Have: "
              f"{', '.join(p.name for p in available)}")
        return 1

    rows = load(drop)
    print(f"{drop.name}\n")
    print(report(rows))
    if args.map_to:
        print(f"\nWrote {draw(rows, args.map_to)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
