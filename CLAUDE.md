# Working on MCA_Maps

## Where the data lives

**`data/raw/` in this repository.** Nine zip archives, by zone and date,
72 source layers between them. Every figure in the report comes from
those. They were in place before this work began and nothing has been
fetched from anywhere since.

When asked whether new data has arrived, look in `data/raw/` and say what
is there. If a drop is expected and is not there, ask where it is. Do not
go searching other places and offer what turns up as the answer.

The owner's Google Drive holds other projects: field observations from
the MCA_Stewards app, steward track records, biomass sheets. **That is
not this project's work.** Finding something there is not an answer to a
question about clan boundary data.

An earlier version of this file said the opposite — "Google Drive, one
place, look there first" — generalised from a single field-observations
file that had nothing to do with clan boundaries. It was wrong.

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
