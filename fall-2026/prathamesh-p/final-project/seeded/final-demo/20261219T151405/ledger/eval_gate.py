"""eval_gate.py: the four evaluation checks of APPROVAL.md section 5 (D-9, amended by Prathamesh 2026-12-13 14:17:07 EST).
Standard library only.

Independent of the claim generator: imports none of filter, shortlist, jobwatch, postings, adapters, loop or gate
(enforced by a test). It has its own field extractor, its own phrase lists and its own sentence splitter.

  E-live  HTTP 200 with the ID present, else skip.
  E-loc   a U.S. place named in some location field, else skip: "location outside the U.S." (D-9 amendment) or
          "location unstated"; a claimed location not found in the source -> skip, "location drift".
  E-auth  an exclusion phrase -> skip (quoted); the "may require access ... export control" sentence, an export-licence
          "without sponsorship", or a negated exclusion -> escalate (a person reads it).
  E-kw    the title must hold a network term that is not a false friend; and >= 2 persona networking skills must
          occur in sentences that are NOT company boilerplate (a sentence found in >= 3 distinct postings of the board).
          The title rule is how X13-X15 are covered; it is part of E-kw by Claude Code's implementation choice (FRICTIONAL).

verdict = skip if any check skips; else escalate if any escalates; else pass. All four checks are always reported.

  python -I eval_gate.py evalset        runs eval/EVAL-SET.json on the stored captures, writes out/EVAL-SET-REPORT.md
"""
import html
import json
import re
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent

# ---------------------------------------------------------------- fields (own extractor)
_BLOCK = re.compile(r"</?(p|div|li|ul|ol|br|h[1-6]|tr|table)\b[^>]*>", re.I)


def _plain(fragment):
    s = html.unescape(fragment or "")          # Greenhouse content is escaped HTML
    s = _BLOCK.sub("\n", s)
    s = re.sub(r"<[^>]+>", " ", s)
    s = html.unescape(s)
    lines = [re.sub(r"[ \t\r\f\v ]+", " ", ln).strip() for ln in s.split("\n")]
    return "\n".join(ln for ln in lines if ln)


def fields(platform, obj):
    if platform == "greenhouse":
        locs = [((obj.get("location") or {}).get("name") or "")]
        for o in obj.get("offices") or []:
            locs += [o.get("name") or "", o.get("location") or ""]
        for m in obj.get("metadata") or []:
            if m.get("name") == "Job Posting Location":
                v = m.get("value")
                locs += v if isinstance(v, list) else [str(v or "")]
        raw = obj.get("content") or ""
        return {"id": str(obj.get("id")), "title": obj.get("title") or "", "raw_body": raw, "body": _plain(raw),
                "locations": [x for x in locs if x], "url": obj.get("absolute_url") or "",
                "updated_at": obj.get("updated_at") or ""}
    if platform == "ashby":
        locs = [obj.get("location") or ""]
        for s in obj.get("secondaryLocations") or []:
            locs.append(s.get("location") or "")
            pa = ((s.get("address") or {}).get("postalAddress") or {})
            locs.append(pa.get("addressCountry") or "")
        pa = ((obj.get("address") or {}).get("postalAddress") or {})
        locs += [pa.get("addressRegion") or "", pa.get("addressCountry") or ""]
        raw = obj.get("descriptionPlain") or ""
        return {"id": str(obj.get("id")), "title": obj.get("title") or "", "raw_body": raw, "body": raw,
                "locations": [x for x in locs if x], "url": obj.get("jobUrl") or "",
                "updated_at": obj.get("publishedAt") or ""}
    if platform == "lever":
        cat = obj.get("categories") or {}
        locs = [cat.get("location") or ""] + list(cat.get("allLocations") or []) + [obj.get("country") or ""]
        parts = [obj.get("descriptionPlain") or ""]
        parts += [(l.get("text") or "") + "\n" + _plain(l.get("content") or "") for l in obj.get("lists") or []]
        parts.append(obj.get("additionalPlain") or "")
        raw = "\n".join(parts)
        return {"id": str(obj.get("id")), "title": obj.get("text") or "", "raw_body": raw, "body": raw,
                "locations": [x for x in locs if x], "url": obj.get("hostedUrl") or "",
                "updated_at": str(obj.get("createdAt") or "")}
    raise ValueError(f"unknown platform {platform!r}")


_ABBREV = ("U.S.A.", "U.S.", "e.g.", "i.e.", "etc.", "Inc.", "Sr.", "Jr.", "No.", "vs.")


def sentences(text):
    """Split on . ! ? followed by space, but not after abbreviations such as "U.S." (which would cut
    "may require access ... U.S. export control laws" in two)."""
    out = []
    for line in (text or "").split("\n"):
        for i, ab in enumerate(_ABBREV):
            line = line.replace(ab, f"\x00{i}\x00")
        for s in re.split(r"(?<=[.!?])\s+", line):
            s = re.sub(r"\x00(\d+)\x00", lambda m: _ABBREV[int(m.group(1))], s)
            s = re.sub(r"\s+", " ", s).strip()
            if s:
                out.append(s)
    return out


def _check(name, verdict, reason="", quote=None):
    return {"check": name, "verdict": verdict, "reason": reason, "quote": quote}


# ---------------------------------------------------------------- E-live
def e_live(http_status, id_present):
    if http_status == 200 and id_present:
        return _check("E-live", "pass", "HTTP 200, id present")
    if http_status == 200:
        return _check("E-live", "skip", "E-live: HTTP 200 but the id is not in the response")
    return _check("E-live", "skip", f"E-live: HTTP {http_status}: not live")


# ---------------------------------------------------------------- E-loc
_STATES = ("Alabama Alaska Arizona Arkansas California Colorado Connecticut Delaware Florida Georgia Hawaii Idaho Illinois "
           "Indiana Iowa Kansas Kentucky Louisiana Maine Maryland Massachusetts Michigan Minnesota Mississippi Missouri "
           "Montana Nebraska Nevada Ohio Oklahoma Oregon Pennsylvania Tennessee Texas Utah Vermont Virginia Washington "
           "Wisconsin Wyoming").split() + ["New Hampshire", "New Jersey", "New Mexico", "New York", "North Carolina",
                                           "North Dakota", "Rhode Island", "South Carolina", "South Dakota",
                                           "West Virginia", "District of Columbia"]
_ABBR = set(("AL AK AZ AR CA CO CT DE FL GA HI ID IL IN IA KS KY LA ME MD MA MI MN MS MO MT NE NV NH NJ NM NY NC ND OH "
             "OK OR PA RI SC SD TN TX UT VT VA WA WV WI WY DC").split())
_US = re.compile(r"\bUnited States\b|\bUSA\b|\bU\.S\.(?:A\.)?|\bUS\b|\b(?:" + "|".join(map(re.escape, _STATES)) + r")\b")
_ABBR_RE = re.compile(r",\s*([A-Z]{2})\b")
_GENERIC = {"hybrid", "remote", "onsite", "on-site", "in-office", "in office", "flexible", "anywhere"}


# FINAL-GATE D-13 (fix 6, review F7a): these state codes are also ISO country codes ("Berlin, DE", "Bengaluru, IN").
# Alone they do not prove a U.S. place; with "United States"/"USA"/"US" in the same field they do.
_ISO_COLLIDE = set("AL AR AZ CA CO DE GA ID IL IN KY LA MA MD ME MN MO MS MT NC NE PA SC SD TN VA".split())


def _codes(field):
    return [a for a in _ABBR_RE.findall(field) if a in _ABBR]


def _is_us(field):
    if _US.search(field):
        return True
    return any(a not in _ISO_COLLIDE for a in _codes(field))


def _ambiguous(field):
    """A state code that is also a country code, and nothing else in the field says U.S."""
    return not _is_us(field) and any(a in _ISO_COLLIDE for a in _codes(field))


def e_loc(locations, claimed=None):
    locs = [l for l in (locations or []) if l and l.strip()]
    if claimed is not None and not any(claimed in l for l in locs):
        return _check("E-loc", "skip", f"E-loc: location drift: the record says {claimed!r}, the source says {locs}")
    us = [l for l in locs if _is_us(l)]
    if us:
        return _check("E-loc", "pass", "U.S. place named", us[0])
    amb = [l for l in locs if _ambiguous(l)]
    if amb:  # D-13: never auto-skip a possible U.S. place on a two-letter code; ask the human
        return _check("E-loc", "escalate", f"E-loc: {amb[0]!r}: the code is both a U.S. state and a country; "
                                           "no other field says U.S.", amb[0])
    places = [l for l in locs if l.strip().lower() not in _GENERIC]
    if places:
        return _check("E-loc", "skip", f"E-loc: location outside the U.S. ({'; '.join(dict.fromkeys(places))})", places[0])
    return _check("E-loc", "skip", f"E-loc: location unstated ({locs or 'no location field'})")


# ---------------------------------------------------------------- E-auth
_EXCL = [r"U\.?S\.? citizen(?:ship)?s?", r"U\.?S\.? persons? only", r"U\.?S\.? persons?", r"security clearances?",
         r"active clearances?", r"ITAR", r"export controls?", r"green cards?", r"permanent residents?",
         r"without (?:visa )?sponsorship", r"no sponsorship",
         r"without (?:the )?need (?:for|of) (?:[\w-]+ ){0,4}?sponsorship",  # D-12 (fix 5): "...current or future visa sponsorship" r"not sponsor", r"will not sponsor", r"unable to sponsor",
         r"cannot sponsor", r"does not sponsor"]
_EXCL_RE = re.compile(r"\b(?:" + "|".join(_EXCL) + r")\b", re.I)
_EAR_RE = re.compile(r"\bEAR\b")                       # exact uppercase only: "ears" is not EAR (JS3 audit X01)
_A7_RE = re.compile(r"may require access", re.I)
_LICENCE_RE = re.compile(r"without sponsorship for an export licen[cs]e", re.I)
_NEG_RE = re.compile(r"\b(?:no|not|without)\b(?:\W+\w+){0,5}?\W+$", re.I)
# D-12 (fix 5): "Candidates without U.S. citizenship cannot be considered" is an exclusion, not a negated one.
_REJECT_RE = re.compile(r"\b(?:cannot|can ?not|will not|won't|unable to) be considered|\bnot (?:be )?eligible|\bineligible", re.I)
_EXPORT_ONLY_RE = re.compile(r"export controls?", re.I)


def e_auth(body):
    skip, esc = None, None
    for s in sentences(body):
        if _A7_RE.search(s) and re.search(r"export control", s, re.I):
            # D-12 (fix 5): an explicit exclusion in the same sentence beats the A7 escalate ("...U.S. persons only")
            strong = [m for m in _EXCL_RE.finditer(s) if not _EXPORT_ONLY_RE.fullmatch(m.group(0))]
            if strong and skip is None:
                skip = _check("E-auth", "skip", f"E-auth: exclusion {strong[0].group(0)!r} (with an export-control sentence)", s)
            esc = esc or _check("E-auth", "escalate", "E-auth: 'may require access ... export control': sponsorship unknown", s)
            continue
        if _LICENCE_RE.search(s):
            esc = esc or _check("E-auth", "escalate", "E-auth: export-licence sponsorship, not visa sponsorship", s)
            continue
        hits = [m for m in _EXCL_RE.finditer(s)] + [m for m in _EAR_RE.finditer(s)]
        for m in hits:
            phrase = m.group(0)
            negated = _NEG_RE.search(s[:m.start()]) and not re.match(r"(without|no|not|will not|unable|cannot|does not)", phrase, re.I) \
                and not _REJECT_RE.search(s)
            if negated:
                esc = esc or _check("E-auth", "escalate", f"E-auth: negated exclusion {phrase!r}", s)
            elif skip is None:
                skip = _check("E-auth", "skip", f"E-auth: exclusion {phrase!r}", s)
    if skip:
        return skip
    if esc:
        return esc
    return _check("E-auth", "pass", "posting is silent on authorization and sponsorship (not 'sponsors')")


# ---------------------------------------------------------------- E-kw
_NET_RE = re.compile(r"\bnetwork(?:s|ing)?\b", re.I)
_FALSE_FRIEND_RE = re.compile(r"\b(?:road|social|neural|sales|partner|retail|distribution|champion)\s+network|"
                              r"network-on-chip|\bNoC\b", re.I)
_NOT_SKILL_RE = re.compile(r"context switching|(?:call|ticket|request) routing", re.I)


def boilerplate(bodies, min_count=3):
    items = bodies.items() if isinstance(bodies, dict) else enumerate(bodies)
    seen = Counter()
    for _, text in items:
        for s in set(sentences(text)):
            seen[s] += 1
    return {s for s, n in seen.items() if n >= min_count}


def _skill_re(skill):
    return re.compile(r"(?<![\w/])" + re.escape(skill) + r"s?(?![\w/])", re.I)


def e_kw(title, body, boiler, skills):
    if not _NET_RE.search(title or ""):
        return _check("E-kw", "skip", f"E-kw: title has no network term ({title!r})")
    ff = _FALSE_FRIEND_RE.search(title)
    if ff:
        return _check("E-kw", "skip", f"E-kw: keyword-only title match ({ff.group(0)!r} is not network engineering)", title)
    real, boiler_only = [], []
    sents = sentences(body)
    for sk in skills:
        rx = _skill_re(sk)
        hits = [s for s in sents if rx.search(_NOT_SKILL_RE.sub(" ", s))]
        if not hits:
            continue
        if any(s not in boiler for s in hits):
            real.append(sk)
        else:
            boiler_only.append(sk)
    if len(real) >= 2:
        return _check("E-kw", "pass", f"{len(real)} real skills: {real}; boilerplate-only: {boiler_only}")
    return _check("E-kw", "skip", f"E-kw: keyword-only match: {len(real)} real skill(s) {real}; "
                                  f"boilerplate-only: {boiler_only}")


# ---------------------------------------------------------------- combine
def evaluate(platform, obj, http_status, boiler, skills, claimed_location=None):
    live = e_live(http_status, obj is not None)
    if obj is None:
        checks = [live] + [_check(c, "not_run", "no posting object") for c in ("E-loc", "E-auth", "E-kw")]
    else:
        f = fields(platform, obj)
        checks = [live, e_loc(f["locations"], claimed_location), e_auth(f["body"]), e_kw(f["title"], f["body"], boiler, skills)]
    vs = [c["verdict"] for c in checks]
    verdict = "skip" if "skip" in vs else "escalate" if "escalate" in vs else "pass"
    return {"verdict": verdict, "checks": checks}


def load_skills(root=HERE):
    p = json.loads((Path(root) / "fixtures" / "resume.fictional.json").read_text(encoding="utf-8"))
    return list(p["skills"]["networking"])


def jobs_of(platform, data):
    return data if platform == "lever" else data.get("jobs", [])


# ---------------------------------------------------------------- the evaluation set
def _matches(exp, res):
    by = {c["check"]: c for c in res["checks"]}
    if exp.get("unless") == "us_place_named":
        loc = by["E-loc"]
        if loc["verdict"] == "pass":           # a U.S. place is named: the approved "unless" clause applies
            return True
        return res["verdict"] == "skip" and loc["verdict"] == "skip"
    if exp["check"] is None:
        return res["verdict"] == exp["verdict"]
    c = by[exp["check"]]
    if exp.get("reason_must_not_contain") and exp["reason_must_not_contain"] in (c["reason"] or ""):
        return False
    if exp["verdict"] == "escalate":
        return c["verdict"] == "escalate"
    return c["verdict"] == exp["verdict"] and res["verdict"] == exp["verdict"]


def run_evalset(root=HERE, set_rel="eval/EVAL-SET.json"):
    root = Path(root)
    spec = json.loads((root / set_rel).read_text(encoding="utf-8"))
    skills = load_skills(root)
    cache = {}
    cases = []
    for c in spec["cases"]:
        src = c["source"]
        claimed = None
        if src["kind"] == "recorded_status":
            rows = (root / src["file"]).read_text(encoding="utf-8").splitlines()
            row = json.loads(rows[src["row"] - 1])
            status = row["source"]["attempts"][-1]["http_status"]
            res = evaluate(c["platform"], None, status, set(), skills)
            evidence = f"{src['file']} row {src['row']}: {row['evidence']}"
        elif src["kind"] == "fetch_meta":
            meta = dict(ln.split("=", 1) for ln in (root / src["file"]).read_text(encoding="utf-8").splitlines() if "=" in ln)
            status = int(meta["http_status"])
            res = evaluate(c["platform"], None, status, set(), skills)
            evidence = f"{src['file']}: http_status={status}"
        else:
            if src["file"] not in cache:
                data = json.loads((root / src["file"]).read_text(encoding="utf-8"))
                jobs = jobs_of(c["platform"], data)
                bodies = {str(j.get("id")): fields(c["platform"], j)["body"] for j in jobs}
                cache[src["file"]] = ({str(j.get("id")): j for j in jobs}, boilerplate(bodies))
            jobs, boiler = cache[src["file"]]
            if c.get("claimed_location"):
                mem = json.loads((root / c["claimed_location"]["file"]).read_text(encoding="utf-8"))
                claimed = mem["facts"][c["claimed_location"]["key"]]["location"]
            obj = jobs.get(c["id"])
            res = evaluate(c["platform"], obj, 200 if obj is not None else None, boiler, skills, claimed)
            evidence = src["file"]
        cases.append({"x": c["x"], "type": c["type"], "board": c["board"], "id": c["id"], "expected": c["expected"],
                      "actual": res, "matches_expected": _matches(c["expected"], res), "evidence": evidence,
                      "claimed_location": claimed})
    n = Counter(x["actual"]["verdict"] for x in cases)
    return {"cases": cases, "evaluated": len(cases), "skipped": n["skip"], "escalated": n["escalate"],
            "passed": n["pass"], "skip_rate": n["skip"] / len(cases) if cases else 0.0}


def report_md(rep, title):
    lines = [f"# {title}", "",
             f"- Evaluated: **{rep['evaluated']}**. Skipped: **{rep['skipped']}**. Escalated: **{rep['escalated']}**. "
             f"Passed: **{rep['passed']}**.",
             f"- **Skip rate: {rep['skipped']}/{rep['evaluated']} = {rep['skip_rate']:.0%}** (brief's health bar: >= 50%). "
             f"Skipped or escalated: {rep['skipped'] + rep['escalated']}/{rep['evaluated']}.",
             f"- Matches the approved expectation: {sum(c['matches_expected'] for c in rep['cases'])}/{rep['evaluated']}.",
             "", "| # | Type | Posting | Verdict | E-live | E-loc | E-auth | E-kw | Expected | Match |", "|---|---|---|---|---|---|---|---|---|---|"]
    for c in rep["cases"]:
        ch = {k["check"]: k for k in c["actual"]["checks"]}
        cell = lambda k: (ch[k]["verdict"] + (": " + ch[k]["reason"].split(": ", 1)[-1] if ch[k]["verdict"] in ("skip", "escalate") else "")).replace("|", "/")
        exp = c["expected"]
        lines.append(f"| {c['x']} | {c['type']} | {c['board']} `{c['id']}` | **{c['actual']['verdict']}** | {cell('E-live')} | "
                     f"{cell('E-loc')} | {cell('E-auth')} | {cell('E-kw')} | {exp['verdict']} ({exp.get('check')}"
                     f"{', unless a U.S. place is named' if exp.get('unless') else ''}) | {'yes' if c['matches_expected'] else '**NO**'} |")
    return "\n".join(lines) + "\n"


def main(argv=None):
    argv = argv if argv is not None else sys.argv[1:]
    if argv[:1] != ["evalset"]:
        print(__doc__)
        return 2
    rep = run_evalset(HERE)
    out = HERE / "out" / "EVAL-SET-REPORT.md"
    out.write_text(report_md(rep, "Evaluation set X1-X16 on stored real captures (APPROVAL.md section 5)"), encoding="utf-8")
    (HERE / "out" / "eval-set.json").write_text(json.dumps(rep, indent=1), encoding="utf-8")
    print(f"[evalset] evaluated={rep['evaluated']} skipped={rep['skipped']} escalated={rep['escalated']} "
          f"passed={rep['passed']} skip_rate={rep['skip_rate']:.2f} "
          f"match={sum(c['matches_expected'] for c in rep['cases'])}/{rep['evaluated']} -> {out.relative_to(HERE).as_posix()}")
    for c in rep["cases"]:
        reasons = "; ".join(k["reason"] for k in c["actual"]["checks"] if k["verdict"] in ("skip", "escalate"))
        print(f"  {c['x']:6} {c['actual']['verdict']:8} match={c['matches_expected']!s:5} {reasons[:150]}")
    return 0 if all(c["matches_expected"] for c in rep["cases"]) else 1


if __name__ == "__main__":
    sys.exit(main())
