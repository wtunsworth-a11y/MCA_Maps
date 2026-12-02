#!/usr/bin/env python3
"""Write the stored boundaries out, one file per clan, to be shared.

The stored boundary is the line as the reviewer settled it, segment by
segment, in `data/boundaries/`. This writes each one out twice:

  * GPX, for the handheld or phone the boundary was walked with. Every
    segment is its own track, named with what it is — walked, implied,
    or still to walk — so a steward can see on the screen which stretches
    nobody has been down, and go and walk them.
  * KML, for Google Earth, coloured the same way the clan maps are:
    walked dark, implied amber, still-to-walk pink.

Nothing here is a measurement and nothing is recomputed. The segments
are written exactly as stored.

Sacred sites never enter this. The stored boundaries are outer clan
boundaries built from the published layer, which has them taken out,
and no file written here carries a site's location.

Usage:
    python3.13 scripts/export_boundaries.py
    python3.13 scripts/export_boundaries.py --out-dir output/for_drive
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from xml.sax.saxutils import escape

import geopandas as gpd
from shapely import wkt as shapely_wkt
from shapely.geometry import LineString

sys.path.insert(0, str(Path(__file__).resolve().parent))
import dataio  # noqa: E402

BOUNDARY_DIR = dataio.REPO_ROOT / "data" / "boundaries"

# The clan maps' own colours, as KML's aabbggrr.
KML_COLOUR = {"walked": "ff37281f", "implied": "ff0b9ef5", "drawn": "ff7727db"}
SAYS = {"walked": "walked", "implied": "implied",
        "drawn": "STILL TO WALK"}


def as_wgs84(line: LineString) -> list:
    """Stored geometry is metric; GPS and Google Earth want degrees."""
    series = gpd.GeoSeries([line], crs=dataio.METRIC_CRS).to_crs(4326)
    return list(series.iloc[0].coords)


def gpx_for(book: dict) -> str:
    unit = book.get("unit", "boundary")
    out = ['<?xml version="1.0" encoding="UTF-8"?>',
           '<gpx version="1.1" creator="MCA_Maps" '
           'xmlns="http://www.topografix.com/GPX/1/1">',
           f"  <metadata><name>{escape(unit)}</name>"
           f"<desc>{escape(note(book))}</desc></metadata>"]
    for seg in book.get("segments", []):
        coords = as_wgs84(shapely_wkt.loads(seg["wkt"]))
        name = f"{seg['id']} — {SAYS.get(seg['kind'], seg['kind'])} " \
               f"— {seg['length_m']:.0f} m"
        out.append("  <trk>")
        out.append(f"    <name>{escape(name)}</name>")
        out.append(f"    <type>{escape(seg['kind'])}</type>")
        out.append("    <trkseg>")
        for lon, lat in coords:
            out.append(f'      <trkpt lat="{lat:.7f}" lon="{lon:.7f}"/>')
        out.append("    </trkseg>")
        out.append("  </trk>")
    out.append("</gpx>")
    return "\n".join(out)


def kml_for(book: dict) -> str:
    unit = book.get("unit", "boundary")
    out = ['<?xml version="1.0" encoding="UTF-8"?>',
           '<kml xmlns="http://www.opengis.net/kml/2.2"><Document>',
           f"<name>{escape(unit)}</name>",
           f"<description>{escape(note(book))}</description>"]
    for kind, colour in KML_COLOUR.items():
        out.append(f'<Style id="{kind}"><LineStyle><color>{colour}</color>'
                   f"<width>3</width></LineStyle></Style>")
    for seg in book.get("segments", []):
        coords = as_wgs84(shapely_wkt.loads(seg["wkt"]))
        name = f"{seg['id']} — {SAYS.get(seg['kind'], seg['kind'])} " \
               f"— {seg['length_m']:.0f} m"
        line = " ".join(f"{lon:.7f},{lat:.7f},0" for lon, lat in coords)
        out.append("<Placemark>")
        out.append(f"<name>{escape(name)}</name>")
        out.append(f'<styleUrl>#{seg["kind"]}</styleUrl>')
        out.append(f"<LineString><tessellate>1</tessellate>"
                   f"<coordinates>{line}</coordinates></LineString>")
        out.append("</Placemark>")
    out.append("</Document></kml>")
    return "\n".join(out)


def note(book: dict) -> str:
    segs = book.get("segments", [])
    def total(kind):
        return sum(s["length_m"] for s in segs if s["kind"] == kind) / 1000
    return (f"{len(segs)} segments. Walked {total('walked'):.2f} km, "
            f"implied {total('implied'):.2f} km, "
            f"still to walk {total('drawn'):.2f} km. "
            f"Settled {book.get('solved', 'unknown')}. "
            "Not final: the clan corrects it or walks the gaps.")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description=__doc__,
        formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--out-dir", type=Path,
                        default=dataio.OUT_DIR / "boundaries_export")
    args = parser.parse_args(argv)
    args.out_dir.mkdir(parents=True, exist_ok=True)

    written = []
    for path in sorted(BOUNDARY_DIR.glob("*.json")):
        book = json.loads(path.read_text(encoding="utf-8"))
        if not book.get("segments"):
            continue
        stem = dataio.safe_name(book.get("unit") or path.stem)
        for suffix, text in ((".gpx", gpx_for(book)),
                             (".kml", kml_for(book))):
            out = args.out_dir / f"{stem}{suffix}"
            out.write_text(text, encoding="utf-8")
            written.append(out)
        print(f"  {book.get('unit')}  ->  {stem}.gpx, {stem}.kml")
    print(f"\n{len(written)} file(s) in {args.out_dir}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
