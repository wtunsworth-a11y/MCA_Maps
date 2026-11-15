# Working on MCA_Maps

## Where the data lives

**Google Drive. One place. Look there first.**

When asked whether data has arrived, or when new data is needed, go to
Drive before anything else. Not `data/raw`, not GitHub, not the session's
uploads — those are copies and they lag. The Drive folders are:

    My Drive / Claude / MCA_Stewards / _reports / field_maps / <YYYY-MM-DD>/
    My Drive / Claude / MCA_Stewards / _reports / uploads    / <YYYY-MM-DD>/

Folder ids, which survive a rename or a move:

    MCA_Stewards   1FQRI9SEKHLk6T83D_iEw2GagMDbKIWx8
    _reports       1ehyzKllHYr1MM4mnVilMnTQ_ddmbLlv9
    field_maps     1IOfnPfiNsMmGuQMeAAmtA7bFG847yINe
    uploads        1uuThylEv3GnmX-mCqZMwWI7FtAWYxeYi

A drop is a dated folder. The same content usually arrives twice, once as
`.geojson` and once as `.kml`.

Use `list_recent_files` or `search_files` on the Drive connector. Checking
the repository and answering "no new data" is wrong even when the
repository really has not changed, because the repository is not where the
data arrives.

Clan boundary archives have so far come in as zips under `data/raw/`, but
do not assume that is where the next ones appear — check Drive and ask.

## What this project is

Clan land boundary surveys in the Managalas Conservation Area, Oro
Province, Papua New Guinea, mapped by Clan Stewards at the request of
clan elders. The research interest is **the overlap between clans**: the
PNG Incorporated Land Group system rests on undisputed single-clan
ownership, and this dataset shows that is not the case.

## Rules that do not bend

- The raw data is never edited.
- Clans are never merged. Different stewards of one clan are joined into
  one survey; two clans never are.
- Nothing antagonistic. The clans read these documents.
- Real gaps need real data. A gap is walked, not inferred, unless the
  reviewer says otherwise for that clan.
- Each clan is a case. No sweeps, no fix applied across clans without the
  reviewer seeing each one.
- What was remains, and what is fixed stays fixed.
- Vocabulary: **walked**, **implied**, **stated**. Not "surveyed" — these
  are not surveyors.
- Sacred sites are reported to the landowners and the reviewer, by area
  only. No locations, in any file that leaves the project.
- Nothing is final. "Approved" is the wrong word: the data is cleaned
  enough to be read in a report, so the clan can correct it or remap.

## Figures and naming

- Never issue Mungaikol's 338 ha or Madukol's 1.45 ha.
- The standard spelling is the Kiara Combined Forum's list of 30-31
  October 2026, held verbatim in `data/reference/clan_roster.json`.
  Pairings between a recorded spelling and a list name are written one at
  a time in `clan_spellings.json` (joins the data) or `roster_links.json`
  (counts it against the clan, moves nothing).
- Versioned documents are built by `scripts/build_reports.py`. Bump
  `docs/VERSION` rather than rebuilding an issued version.

## Python

`python3` is 3.11 and has no geopandas. Use **`python3.13`**.
