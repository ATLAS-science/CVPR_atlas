# CVPR Authors Atlas

**Open the atlas: https://atlas-science.github.io/CVPR_atlas/**

A map of the people of **CVPR, the IEEE/CVF Conference on Computer Vision and Pattern Recognition**: the largest
yearly meeting on computer vision, that is, on how a computer can understand photos and videos (find a face, read
a road sign, build a 3D model of a room from a few pictures).

- Every circle is a person who wrote a paper at CVPR.
- A line joins two people who wrote a paper together. A thicker line means more joint papers.
- People linked by a chain of co-authors (a co-author of a co-author, and so on) form a *group*.
  The colours show the largest groups.

Click a circle to see the person's CVPR papers and co-authors.
Type a name or a word of a title in the search box.

## What is inside

The papers of every CVPR from 1988 to 2026. The exact numbers of the current build are in
[`data/stats.json`](data/stats.json).

- **Papers**: the papers of the proceedings; in 2026 also the papers of the new *Findings Track* (good papers that
  did not get into the main programme), which carry the name of the track.
- **Demos**: the demonstrations printed in the proceedings of 1998, 2000 and 2005 are shown with a label and
  counted apart from the papers.
- **Programmes** of 2016-2019 and 2023-2026: the oral sessions with their chairs (2017-2019) or without (2024-2026),
  keynotes, panels and tutorials with their organizers. Papers shown only as posters stay without a session.
- **Workshops**: 184 workshops that were held only together with CVPR (2003-2026) are atlases of their own, because
  they have their own organizers and programme committees. Each has a folder here with its data and a page of its
  own: see the list in [WORKSHOPS.md](WORKSHOPS.md). Their papers are not counted as CVPR papers.
  Workshops that were also held with other conferences are in
  [CV-Workshops_atlas](https://github.com/ATLAS-science/CV-Workshops_atlas).

The first CVPR was in 1983. There was no CVPR in 1984, 1987, 1990, 1995 and 2002, so CVPR 2026 is the 39th.

## Where the data come from

- [dblp](https://dblp.org/db/conf/cvpr/), the computer science bibliography (dump of 2026-12-21, licence CC0).
  dblp gives every author an id of their own, so two people with the same name stay two circles.
- [Crossref](https://www.crossref.org/), the register of the publishers' records: every year was compared with it
  on 2026-12-22, and the papers dblp lacks were added (`data/sources/extra-cvpr.tsv`: the Findings Track of 2026
  and three single papers of 1997 and 2000).

- The programmes: the printed guides of [2017](https://cvpr2017.thecvf.com/), [2018](https://cvpr2018.thecvf.com/) and
  [2019](https://cvpr2019.thecvf.com/), and the online programmes of 2023-2026 (https://cvpr.thecvf.com/virtual/2026/).
- The [open archive of the Computer Vision Foundation](https://openaccess.thecvf.com/): which paper belongs to which
  workshop (2013-2026), and the workshop papers of 2026. The books of 2003-2012 do not name the workshop of a paper:
  there the papers are told apart by their order, pages and topics.

## What is missing

- The papers of 1983, 1985 and 1986: they are in no open database.
- The programmes (sessions, session chairs, keynotes, tutorials) of the years before 2016 and of 2020-2022; the oral
  sessions of 2016 and 2023; the live demonstrations of all years after 2005.
- The programmes of the workshops (sessions, chairs, invited talks).
- Seven workshop papers of 2004-2011 whose workshop is not known yet.
- Eight papers that were withdrawn after the conference are left out: their records no longer name the authors.
- About 650 author names of the Findings Track fit no single person in dblp and are written as printed.

Do you know something that is missing or wrong? Press "Suggestions & corrections" on the page, or open an
[issue](https://github.com/ATLAS-science/CVPR_atlas/issues).

## Files

| File | What it is |
|---|---|
| `docs/` | the web page; `docs/parts/`: its data in small parts, loaded when you come closer or choose a person (`tools/atlas_parts.py`) |
| `data/programs/cvpr<year>.txt` | the papers of one conference, one line each ([format](data/programs/README.md)) |
| `data/workshops.yaml` | the list of conferences: number, dates, place |
| `data/sources/extra-cvpr.tsv` | the papers dblp lacks |
| `data/sources/workshop-*.tsv`, `extra-workshops.tsv` | the workshops, their papers and pages |
| `<workshop>/data/`, `docs/<workshop>/` | the data and the page of one workshop |
| `tools/import_dblp.py` | writes the programme files |
| `data/programme/`, `tools/add_programme.py` | the programmes, and the tool that adds them to the programme files |
| `tools/import_workshops.py`, `tools/build_workshops.sh` | write and build the workshops |
| `tools/build_atlas.py`, `tools/check_atlas.py` | build and check the atlas (the same in all [conference atlases](CONFERENCE-ATLAS.md)) |

To rebuild: `pip install -r requirements.txt`, then `python3 tools/check_atlas.py && python3 tools/build_atlas.py`.
