"""Find the closed loopholes in a Norwegian statute by their dates.

    python3 tools/fingerprints.py --fetch DIR      # download every chapter of skatteloven into DIR
    python3 tools/fingerprints.py DIR              # list the off-calendar effect dates

Ordinary tax changes take effect from 1 January, or "from the income year".
When the government closes a planning arrangement it usually makes the change
count from the day it was announced (budget day in early October, the revised
budget in May, or the day of a press release), so nobody can rush through the
door once it is public. Lovdata prints every amendment with its effect date in
the section's own note. An amendment dated to some ordinary day in the middle
of a year is therefore a fingerprint: the government saying "this was being
used, and it stops today".

The fingerprint finds candidates, not conclusions. Each date has to be matched
to the proposition that made it before the catalogue calls it a closure.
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
MONTHS = "jan feb mars april mai juni juli aug sep okt nov des".split()
# "med virkning fra 6 okt 2022", "ikr. 7 okt 2015", "(med virkning f o m 5 sep 2000)"
DATED = re.compile(r"(?:med virkning (?:fra|f o m)|ikr\.|i kraft)\s+(\d{1,2})\s+(" + "|".join(MONTHS + ["sept"]) + r")\.?\s+(\d{4})")
LAW_REF = re.compile(r"(\d{1,2} \w+ \d{4} nr\. \d+)[^,;]*?$")


def get(url):
    with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=40) as r:
        return r.read().decode("utf-8")


def fetch(out):
    os.makedirs(out, exist_ok=True)
    toc = get(BASE)
    chapters = sorted(set(re.findall(rf'href="/dokument/NL/lov/{LAW}/(KAPITTEL_[^"#]*)', toc)))
    for i, ch in enumerate(chapters):
        path = os.path.join(out, ch + ".html")
        if os.path.exists(path):
            continue
        time.sleep(1.5)
        open(path, "w", encoding="utf-8").write(get(f"{BASE}/{ch}"))
        print(f"{i + 1}/{len(chapters)} {ch}", file=sys.stderr)


def sections(page):
    for m in re.finditer(r'data-id="PARAGRAF_([\d\-a-z]+)"', page):
        sec = m.group(1)
        end = page.find('data-id="PARAGRAF_', m.end())
        chunk = page[m.start(): end if end > 0 else len(page)].split("Del paragraf")[0]
        text = html.unescape(re.sub(r"<[^>]+>", " ", chunk))
        text = re.sub(r"\s+", " ", text)
        title = re.search(r"§ " + re.escape(sec) + r"\.\s*(.{0,90}?)(?:\(1\)|$)", text)
        note = re.search(r"((?:Tilføyd|Endret) ved lov.*)$", text)
        yield sec, (title.group(1).strip() if title else ""), (note.group(1) if note else "")


def scan(d):
    seen, hits = set(), []
    for fn in sorted(os.listdir(d)):
        for sec, title, note in sections(open(os.path.join(d, fn), encoding="utf-8").read()):
            if sec in seen:
                continue
            seen.add(sec)
            for piece in re.split(r"\),\s*|;\s*", note):
                for day, mon, year in DATED.findall(piece):
                    if (day, mon) == ("1", "jan"):
                        continue
                    ref = re.search(r"(\d{1,2} \w+ \d{4} nr\. \d+)", piece)
                    hits.append((int(year), MONTHS.index(mon.replace("sept", "sep")) + 1, int(day),
                                 sec, title, ref.group(1) if ref else "?"))
    return len(seen), sorted(set(hits))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("dir")
    ap.add_argument("--fetch", action="store_true")
    a = ap.parse_args()
    if a.fetch:
        fetch(a.dir)
        return
    n, hits = scan(a.dir)
    by_date = collections.defaultdict(list)
    for y, m, dday, sec, title, ref in hits:
        by_date[(y, m, dday)].append((sec, title, ref))
    print(f"{n} sections read; {len(hits)} off-calendar effect dates on {len(by_date)} days\n")
    for (y, m, dday), rows in sorted(by_date.items()):
        print(f"{y}-{m:02d}-{dday:02d}  ({len(rows)} section{'s' if len(rows) > 1 else ''})")
        for sec, title, ref in rows:
            print(f"    § {sec:<8} {title[:70]:<70}  [{ref}]")


if __name__ == "__main__":
    sys.exit(main())
