"""Triage a Norwegian statute's amendment notes for unusual application boundaries.

    python3 -I taxpaths/countries/no/tools/fingerprints.py --fetch DIR       # download every chapter of skatteloven (HTML)
    python3 -I taxpaths/countries/no/tools/fingerprints.py SOURCE            # SOURCE: that DIR, or a plain-text dump

Ordinary tax changes apply from 1 January or "from the income year". When the
government closes a planning arrangement it often makes the change count from
the day it was announced, so nobody can rush through once it is public. Lovdata
prints every amending act with its dates in the section's note.

What this finds is an unusual application boundary, nothing more (Sophie's
audit, 2 Dec 2026). Whether a boundary closed a planning arrangement has to
come from the amending act and its proposition. Rate rises dated to budget day
(forestalling) are a different thing from closures and are labelled apart by
whoever reads the proposition, not by this script.

Each amending act owns the clauses that follow it in the note, so a date is
never credited to the wrong act. Every date is labelled:
  enactment    the amending act's own signing date
  commencement after "ikr." / "i kraft"
  application  after "virkning", "f o m", "fra og med", "for uttak",
               "som skjer", "realiseres", or a bare date inside a clause
Strength, for triage:
  strong   application/commencement on a mid-month day that is not the signing date
  weak     the first of a month, or equal to the signing date
1 January dates are skipped, which means this cannot see closures dated to
1 January (e.g. § 13-2 itself). A control list of those is kept by hand.
"""
import argparse
import collections
import html
import os
import re
import sys
import time
import urllib.request

LAW = "1999-03-26-14"
BASE = f"https://lovdata.no/dokument/NL/lov/{LAW}"
UA = {"User-Agent": "tax-paths/0 (open-source research)"}
MONTHS = ["jan", "feb", "mars", "april", "mai", "juni", "juli", "aug", "sep", "okt", "nov", "des"]
MONTH_ALIASES = {"januar": "jan", "februar": "feb", "mar": "mars", "apr": "april", "jun": "juni",
                 "jul": "juli", "august": "aug", "sept": "sep", "september": "sep", "oktober": "okt",
                 "november": "nov", "desember": "des"}
MONTH_RE = "|".join(sorted(set(MONTHS) | set(MONTH_ALIASES), key=len, reverse=True))
DATE = re.compile(rf"(\d{{1,2}})\.?\s+({MONTH_RE})\.?\s+(\d{{4}})", re.I)
ACT = re.compile(rf"(\d{{1,2}})\.?\s+({MONTH_RE})\.?\s+(\d{{4}})\s+nr\.?\s*(\d+)", re.I)
COMMENCE = re.compile(r"(ikr\.|i kraft)\s*$", re.I)
APPLY = re.compile(r"(virkning(?: fra| for| f o m)?|f o m|fra og med|for uttak(?: f o m)?|som skjer|"
                   r"realiseres(?: fra og med)?|etter|fra)\s*$", re.I)
NOTE = re.compile(r"((?:Tilføyd|Endret|Opphevet) ved lov.*)$", re.S)


def month_no(m):
    m = m.lower()
    return MONTHS.index(MONTH_ALIASES.get(m, m)) + 1


def get(url):
    with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=40) as r:
        return r.read().decode("utf-8")


def fetch(out):
    os.makedirs(out, exist_ok=True)
    toc = get(BASE)
    chapters = sorted(set(re.findall(rf'href="/dokument/NL/lov/{LAW}/(KAPITTEL_[^"#]*)', toc)))
    for i, ch in enumerate(chapters):
        path = os.path.join(out, ch + ".html")
        if not os.path.exists(path):
            time.sleep(1.5)
            text = get(f"{BASE}/{ch}")             # fetched first: a failed download leaves no file behind
            with open(path + ".tmp", "w", encoding="utf-8") as f:
                f.write(text)
            os.replace(path + ".tmp", path)
        print(f"{i + 1}/{len(chapters)} {ch}", file=sys.stderr)


def sections_from_html(d):
    for fn in sorted(os.listdir(d)):
        page = open(os.path.join(d, fn), encoding="utf-8").read()
        for m in re.finditer(r'data-id="PARAGRAF_([\d\-a-z]+)"', page):
            end = page.find('data-id="PARAGRAF_', m.end())
            chunk = page[m.start(): end if end > 0 else len(page)].split("Del paragraf")[0]
            text = re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", chunk)))
            yield m.group(1), text


def sections_from_text(path):
    raw = open(path, encoding="utf-8").read()
    for block in re.split(r"^===== § ", raw, flags=re.M)[1:]:
        sec, _, body = block.partition("\n")
        yield sec.strip().split()[0], re.sub(r"\s+", " ", body)


def title_of(sec, text):
    t = re.search(r"§ " + re.escape(sec) + r"\.\s*(.{0,90}?)(?:\(1\)|\s{2}|$)", text)
    return t.group(1).strip() if t else ""


def parse_note(note):
    """Split a note into (act, clause) pieces: each act owns the text until the next act."""
    acts = list(ACT.finditer(note))
    for i, a in enumerate(acts):
        clause = note[a.end(): acts[i + 1].start() if i + 1 < len(acts) else len(note)]
        yield a, clause


def classify(note):
    rows = []
    for act, clause in parse_note(note):
        signing = (int(act.group(1)), month_no(act.group(2)), int(act.group(3)))
        act_ref = f"{act.group(1)} {act.group(2)} {act.group(3)} nr. {act.group(4)}"
        for d in DATE.finditer(clause):
            day, mon, year = int(d.group(1)), month_no(d.group(2)), int(d.group(3))
            if (day, mon) == (1, 1):
                continue
            before = clause[max(0, d.start() - 40): d.start()]
            if COMMENCE.search(before):
                kind = "commencement"
            elif APPLY.search(before):
                kind = "application"
            else:
                kind = "application?"
            same_as_signing = (day, mon, year) == signing
            strength = "weak" if (day == 1 or same_as_signing) else "strong"
            rows.append(((year, mon, day), kind, strength, act_ref, clause.strip(" ,;()")[:160]))
    return rows


def scan(source):
    gen = sections_from_html(source) if os.path.isdir(source) else sections_from_text(source)
    seen, hits = set(), []
    for sec, text in gen:
        if sec in seen:
            continue
        seen.add(sec)
        note = NOTE.search(text)
        if not note:
            continue
        for date, kind, strength, act_ref, clause in classify(note.group(1)):
            hits.append((date, sec, title_of(sec, text), kind, strength, act_ref, clause))
    return len(seen), sorted(set(hits))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("source")
    ap.add_argument("--fetch", action="store_true")
    ap.add_argument("--strong", action="store_true", help="only strong signals")
    a = ap.parse_args()
    if a.fetch:
        fetch(a.source)
        return
    n, hits = scan(a.source)
    if a.strong:
        hits = [h for h in hits if h[4] == "strong"]
    by_date = collections.defaultdict(list)
    for h in hits:
        by_date[h[0]].append(h)
    strong = sum(1 for h in hits if h[4] == "strong")
    print(f"{n} sections read; {len(hits)} dated boundaries ({strong} strong) on {len(by_date)} days\n")
    for (y, m, d), rows in sorted(by_date.items()):
        print(f"{y}-{m:02d}-{d:02d}")
        for _, sec, title, kind, strength, act_ref, clause in rows:
            print(f"    § {sec:<7} {strength:<6} {kind:<13} [{act_ref}] {title[:60]}")
            print(f"              «{clause}»")


if __name__ == "__main__":
    sys.exit(main())
