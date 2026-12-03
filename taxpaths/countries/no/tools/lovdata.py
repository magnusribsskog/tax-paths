"""Print the verbatim text of sections of a Norwegian statute from lovdata.no.

    python3 -I taxpaths/countries/no/tools/lovdata.py 5-22 10-11            # skatteloven by default
    python3 -I taxpaths/countries/no/tools/lovdata.py --law 2000-11-24-81 2-3

The catalogue cites the law, not a summary of it: this fetches the public
consolidated text (lovdata.no is free and needs no login) and prints each
section's paragraphs, with the page's own amendment notes. Standard library
only. Fetches one chapter page per section, politely, with a pause.
"""
import argparse
import html
import re
import sys
import time
import urllib.parse
import urllib.request

SKATTELOVEN = "1999-03-26-14"


def fetch(law, section):
    url = f"https://lovdata.no/dokument/NL/lov/{law}/" + urllib.parse.quote(f"§{section}")
    req = urllib.request.Request(url, headers={"User-Agent": "tax-paths/0 (open-source research)"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.geturl(), r.read().decode("utf-8")


def section_text(page, section):
    start = page.find(f'data-id="PARAGRAF_{section}"')
    if start < 0:
        return None
    nxt = page.find('data-id="PARAGRAF_', start + 20)
    chunk = page[start: nxt if nxt > 0 else len(page)]
    chunk = chunk.split("Del paragraf")[0]
    chunk = re.sub(r"<(br|/p|/li|/h4|/div)[^>]*>", "\n", chunk)
    text = html.unescape(re.sub(r"<[^>]+>", "", chunk))
    text = text.split(">", 1)[-1]
    lines = [re.sub(r"[ \t]+", " ", ln).strip() for ln in text.splitlines()]
    text = "\n".join(ln for ln in lines if ln)
    text = re.sub(r"(?<=[.:;])\s*(\(\d+\)) ", r"\n\1 ", text)          # one paragraph (ledd) per line
    text = re.sub(r"\s*\d?(Tilføyd ved lov|Endret ved lov|Endret ved lover)", r"\n  [\1", text, count=1)
    return text.rstrip("🔗 ") + ("]" if "  [" in text else "")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("sections", nargs="+")
    ap.add_argument("--law", default=SKATTELOVEN)
    a = ap.parse_args()
    for i, s in enumerate(a.sections):
        if i:
            time.sleep(1.5)
        url, page = fetch(a.law, s)
        t = section_text(page, s)
        print(f"===== § {s}  ({url})")
        print(t if t else "  NOT FOUND on the page")
        print()


if __name__ == "__main__":
    sys.exit(main())
