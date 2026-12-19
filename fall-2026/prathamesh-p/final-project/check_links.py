"""check_links.py: validates every relative link in the packet documents. Standard library only.

  - a relative link must resolve (from the linking file's folder) to an existing file or folder;
  - a "#anchor" must match a heading in the target (GitHub-style slug);
  - in PACKET.md, each row's quoted text (between « and ») must appear in the linked file, so the link says what
    the packet claims it says. (Prathamesh still opens every target: a quote match is not a reading.)
  http(s) links are not fetched.

  python -I check_links.py [files...]      default: PACKET.md and every *.md at the top of this folder; exit 0 if clean
"""
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
LINK = re.compile(r"\[([^\]]*)\]\(([^)\s]+)\)")
QUOTE = re.compile(r"«(.+?)»")


def slug(heading):
    s = heading.strip().lower()
    s = re.sub(r"[^\w\- ]", "", s)
    return s.replace(" ", "-")


def anchors(text):
    return {slug(m.group(1)) for m in re.finditer(r"^#{1,6}\s+(.+?)\s*#*\s*$", text, re.M)}


def packet_rows(text):
    rows = []
    for line in text.splitlines():
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) >= 4 and cells[0].isdigit():
            m = LINK.search(cells[2])
            q = QUOTE.search(cells[3])
            rows.append((cells[0], cells[1], m.group(2) if m else None, q.group(1) if q else None))
    return rows


def _resolve(base, target):
    path, _, anchor = target.partition("#")
    return (base / path).resolve() if path else None, anchor


def check(root, files):
    root = Path(root)
    problems = []
    for rel in files:
        f = root / rel
        text = f.read_text(encoding="utf-8")
        for m in LINK.finditer(text):
            target = m.group(2)
            if target.startswith(("http://", "https://", "mailto:")):
                continue
            p, anchor = _resolve(f.parent, target)
            if p is None:
                p = f
            if not p.exists():
                problems.append(f"{rel}: link [{m.group(1)}]({target}) -> file not found")
                continue
            if anchor and p.is_file() and anchor not in anchors(p.read_text(encoding="utf-8", errors="replace")):
                problems.append(f"{rel}: link [{m.group(1)}]({target}) -> no heading #{anchor} in {p.name}")
        if f.name == "PACKET.md":
            for n, name, link, quote in packet_rows(text):
                if not link or not quote:
                    problems.append(f"{rel}: packet row {n} ({name}) needs a link and a «quote»")
                    continue
                p, _ = _resolve(f.parent, link)
                if p.exists() and p.is_file() and quote not in p.read_text(encoding="utf-8", errors="replace"):
                    problems.append(f"{rel}: packet row {n} ({name}): «{quote}» is not in {link}")
    return problems


def main(argv=None):
    argv = argv if argv is not None else sys.argv[1:]
    files = argv or sorted(p.name for p in HERE.glob("*.md"))
    probs = check(HERE, files)
    n_links = sum(len(LINK.findall((HERE / f).read_text(encoding="utf-8"))) for f in files)
    for p in probs:
        print(f"  PROBLEM {p}")
    print(f"[check_links] files={len(files)} links={n_links} problems={len(probs)} -> {'PASS' if not probs else 'FAIL'}")
    return 0 if not probs else 1


if __name__ == "__main__":
    sys.exit(main())
