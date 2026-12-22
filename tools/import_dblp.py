"""Write the programme files of the CVPR atlas from dblp.

CVPR is the IEEE/CVF Conference on Computer Vision and Pattern Recognition. The first one was held in 1983;
there was none in 1984, 1987, 1990, 1995 and 2002, so CVPR 2010 was the 23rd and CVPR 2026 is the 39th.

The papers are not copied by hand: they come from dblp, which lists every paper with its authors and
gives every author a *dblp person id* ("pid"). Two people with the same name have different pids
(dblp prints them "Wei Zhang 0015", "Wei Zhang 0001"), so the pid tells people apart better than the name.

Input files (made once; they are not kept in this repository, except the second one):
  --dblp   one line per dblp record (https://dblp.org/xml/), TAB-separated: year, dblp key, dblp type, title,
           authors, pages, link, crossref (the dblp key of the book). Authors are "Name#pid" joined by ";".
           Records of conf/cvpr/ (https://dblp.org/db/conf/cvpr/).
  data/sources/extra-cvpr.tsv   the same columns: works that dblp lacks, found by comparing every year with
           Crossref (https://api.crossref.org/, 2026-12-22). Most of them are the Findings Track of 2026. An author
           is joined to a dblp person when dblp lists the same paper (for example its arXiv version), or when
           only one dblp person has this name, or only one of them wrote with a co-author of the paper;
           otherwise the pid is empty and the name is shown as printed.

Which books are CVPR itself: conf/cvpr/<year> (the proceedings) and conf/cvpr/2026f (the name used here for the
Findings Track of 2026). The books conf/cvpr/<year>w hold the workshops held with CVPR; the workshops are atlases
of their own (tools/import_workshops.py). The proceedings of 2007 hold the workshop papers too: the records are
in the order of the programme, and the workshops begin after record 383347.

Kinds: short demonstrations and videos are printed at the end of the proceedings of 1998 (pages 962-966), 2000
(pages 2776-2795) and 2005 (pages 1178-1210); they are counted as demonstrations. Some show a paper of the same
conference under the same title: then "(demonstration)" is added. Withdrawn papers (dblp keeps them without
authors) and front matter are left out.

Run:  python3 tools/import_dblp.py --dblp dblp-cvpr-all.tsv
It writes data/programs/cvpr<year>.txt and the dblp ids of all people at the end of data/people.yaml.

How a person is written in a programme file: "Wei Zhang {Wei Zhang Dblpgcxccffyfb}".
The page shows the name as dblp prints it, without the number ("Wei Zhang").
The part in braces is the person's id: the name plus the dblp pid written in letters
(digits 0-9 -> a-j, "/" -> x, "-" -> y). So every dblp person is exactly one circle.
"""
import argparse
import collections
import html
import pathlib
import re

from atlas_lib import DATA, PROGRAMS, config, name_key, title_key

MARK = "# dblp ids, written by tools/import_dblp.py (do not edit by hand below this line)"
CONF = config()["id"]
SUFFIX = re.compile(r"\s+\d{4}$")          # dblp homonym number: "Wei Zhang 0015"
BOOK = re.compile(r"^conf/cvpr/(\d{4})(f?)$")
LAST_2007 = 383347                         # the last record of 2007 that is CVPR itself
FRONT = re.compile(r"^(foreword|preface|front ?matter|message from|(video|demo) proceedings welcome|"
                   r"organizing committee|program committee|conference organization|(additional )?reviewers|"
                   r"author index)", re.I)
DEMOS = {1998: (962, 966), 2000: (2776, 2795), 2005: (1178, 1210)}
DEMO_NAME = {1998: "Demonstrations", 2000: "Demonstrations", 2005: "Videos and demonstrations"}
EXTRA = DATA / "sources" / "extra-cvpr.tsv"
READ = "2026-12-22"


def code(pid):
    """a dblp person id in letters: "67/2499-3" -> "Dblpghxcejjyd" """
    table = {"/": "x", "-": "y", **{str(i): "abcdefghij"[i] for i in range(10)}}
    return "Dblp" + "".join(c if c.isalpha() else table.get(c, "y") for c in pid.lower())


def clean_title(t):
    t = re.sub(r"<[^>]+>", "", html.unescape(t)).strip().replace("|", "/")
    t = re.sub(r"\s+", " ", t)
    if t.endswith(".") and not t.endswith(".."):
        t = t[:-1]
    if t[:1] in ("@", "#"):
        t = "\u200b" + t     # a title may not start like a command or a comment
    return t


def pages_of(pages):
    """(volume, first page, number of pages) of "12-15", "I:156-161" or "3"."""
    m = re.match(r"(?:([IVX]+):)?(\d+)(?:\s*-\s*(?:[IVX]+:)?(\d+))?", (pages or "").strip())
    if not m:
        return "", 10 ** 6, 99
    a = int(m.group(2))
    return m.group(1) or "", a, int(m.group(3)) - a + 1 if m.group(3) else 1


def record(f):
    """the record number at the end of the DOI ("10.1109/CVPR.2007.383348" -> 383348)"""
    m = re.search(r"\.(\d+)$", f[6])
    return int(m.group(1)) if m else 10 ** 9


def read_tsv(path):
    return [(ln.split("\t") + [""] * 8)[:8] for ln in pathlib.Path(path).read_text(encoding="utf-8").splitlines() if ln.strip()]


def is_demo(year, f):
    vol, first, n = pages_of(f[5])
    lo, hi = DEMOS.get(year, (1, 0))
    # in 2005 both volumes reach these pages: the short texts (1-2 pages) are the demonstrations
    return lo <= first <= hi and n <= 2


class People:
    """Writes the authors of a record as "Name {Main Name Dblp...}" and remembers their dblp ids."""

    def __init__(self, lines):
        spell = collections.defaultdict(collections.Counter)
        for f in lines:
            for a in html.unescape(f[4]).split(";"):
                name, _, pid = a.rpartition("#")
                if pid:
                    spell[pid][SUFFIX.sub("", name).strip()] += 1
        self.main = {pid: min(c, key=lambda n: (-c[n], n)) for pid, c in spell.items()}
        self.pid_of = {}

    def write(self, authors):
        out = []
        for a in html.unescape(authors).split(";"):
            name, _, pid = a.rpartition("#")
            shown = SUFFIX.sub("", name).strip()
            if pid:
                full = f"{self.main[pid]} {code(pid)}"
                self.pid_of[name_key(full)] = pid
                shown = f"{shown} {{{full}}}"
            if shown and shown not in out:
                out.append(shown)
        return out


def write_ids(path, pid_of, mark=MARK):
    """the dblp id of every person, after the decisions made by hand"""
    head = path.read_text(encoding="utf-8").split(mark)[0].rstrip() if path.exists() else ""
    if not re.search(r"(?m)^info:", head):
        head += "\n\ninfo:"
    body = [f'  - {{id: {k}, dblp: "{pid_of[k]}"}}' for k in sorted(pid_of)]
    path.write_text(head.lstrip() + "\n" + mark + "\n" + "\n".join(body) + "\n", encoding="utf-8")
    print(f"{path}: {len(body)} dblp ids")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dblp", required=True)
    args = ap.parse_args()
    lines = [f for f in read_tsv(args.dblp) + read_tsv(EXTRA) if BOOK.match(f[7])]
    who = People(lines)
    by_year = collections.defaultdict(list)
    for f in lines:
        by_year[int(BOOK.match(f[7]).group(1))].append(f)
    for year, recs in sorted(by_year.items()):
        extra = sum(1 for f in recs if f[1].startswith("doi:"))
        findings = sum(1 for f in recs if f[7].endswith("f"))
        head = [f"# CVPR {year}",
                f"# source: https://dblp.org/db/conf/cvpr/ (conf/cvpr/{year}; dblp XML dump https://dblp.org/xml/, read {READ})"]
        if extra:
            head.append(f"# source: Crossref https://api.crossref.org/ (read {READ}): {extra} works that dblp lacks"
                        " (data/sources/extra-cvpr.tsv)")
        head += ["# All papers of the proceedings, in the order of the proceedings.",
                 "# GAP: no sessions or session chairs (the proceedings list the papers only)."]
        parts, left, seen = {"": [], "demo": [], "findings": []}, [], set()
        order = (lambda f: (record(f),)) if year == 2007 else (lambda f: (pages_of(f[5]), f[1]))
        for f in sorted(recs, key=lambda f: (f[7].endswith("f"),) + order(f)):
            title = clean_title(f[3])
            if f[2] == "proceedings" or year == 2007 and record(f) > LAST_2007:
                continue
            people = who.write(f[4])
            if FRONT.search(title) or not people:
                left.append(f"# {'front matter' if FRONT.search(title) else 'withdrawn paper'}, left out: {title}")
                continue
            demo = is_demo(year, f)
            if demo and title_key(title) in seen:
                title += " (demonstration)"
            if title_key(title) in seen:
                left.append(f"# listed twice, kept once: {title}")
                continue
            seen.add(title_key(title))
            parts["demo" if demo else "findings" if f[7].endswith("f") else ""].append(f"{title} | {'; '.join(people)}")
        body = list(parts[""])
        if parts["demo"]:
            body += [f"@session {DEMO_NAME[year]} |"] + ["@demo " + x for x in parts["demo"]]
        if findings:
            body += ["@track paper Findings Track", "@session Findings Track |"] + parts["findings"] + ["@track"]
        (PROGRAMS / f"{CONF}{year}.txt").write_text("\n".join(head + left + body) + "\n", encoding="utf-8")
        print(f"{CONF}{year}.txt: {len(parts[''])} papers, {len(parts['demo'])} demonstrations,"
              f" {len(parts['findings'])} findings, {len(left)} left out")
    write_ids(DATA / "people.yaml", who.pid_of)


if __name__ == "__main__":
    main()
