#!/usr/bin/env python3
"""Do the references exist, and does the .bib entry say the same as the publisher's record?

    python check_refs.py <ref_thesis.bib>

Looks every DOI up at Crossref (only DOIs and titles leave the computer; no name or email is sent).
ERROR = wrong or missing DOI, other title, year or first author, retracted.  WARN = look at it by hand.
Entries without a DOI are searched by title and the best match is suggested. Books: check by hand.
"""
import concurrent.futures, difflib, html, json, re, sys, time, unicodedata, urllib.error, urllib.parse, urllib.request

API = "https://api.crossref.org/works"


def entries(s):
    """[(type, key, {field: value})]; understands nested braces."""
    out = []
    for m in re.finditer(r"^\s*@(\w+)\s*\{\s*([^,\s]+)\s*,", s, re.M):
        if m[1].lower() in ("comment", "string", "preamble"):
            continue
        i, depth = m.end(), 1
        while i < len(s) and depth:
            depth += {"{": 1, "}": -1}.get(s[i], 0)
            i += 1
        body, f, j = s[m.end():i - 1], {}, 0
        for n in re.finditer(r"(\w+)\s*=\s*", body):
            if n.start() < j:
                continue
            k = n.end()
            if body[k:k + 1] == "{":
                e, dep = k + 1, 1
                while e < len(body) and dep:
                    dep += {"{": 1, "}": -1}.get(body[e], 0)
                    e += 1
                f[n[1].lower()], j = body[k + 1:e - 1], e
            elif body[k:k + 1] == '"':
                e = body.find('"', k + 1)
                f[n[1].lower()], j = body[k + 1:e], e + 1
            else:
                v = re.match(r"[^,\s]*", body[k:])[0]
                f[n[1].lower()], j = v, k + len(v)
        out.append((m[1].lower(), m[2], f))
    return out


def norm(s):
    s = html.unescape(re.sub(r"<[^>]+>", "", s))
    s = re.sub(r"\\[a-zA-Z]+\s*|\\.", "", s).replace("đ", "d").replace("Đ", "D")
    s = "".join(c for c in unicodedata.normalize("NFD", s) if not unicodedata.combining(c)).lower()
    return " ".join(re.findall(r"[a-z0-9]+", s))


def call(url):
    rq = urllib.request.Request(url, headers={"User-Agent": "check-refs/1.0"})
    for wait in (2, 5, 10, None):
        try:
            with urllib.request.urlopen(rq, timeout=25) as r:
                return json.load(r)["message"]
        except urllib.error.HTTPError as x:
            if x.code not in (429, 503) or wait is None:
                raise
            time.sleep(wait)                     # Crossref limits the request rate


def doi(f):
    for v in (f.get("doi", ""), f.get("note", ""), f.get("url", "")):
        m = re.search(r"10\.\d{4,9}/[^\s{}\"]+", v.replace("\\_", "_"))
        if m:
            return m[0].rstrip(".,;)")


def access(w):
    lic = " ".join(x.get("URL", "") for x in w.get("license", []))
    if "creativecommons.org" in lic:
        return "open access"
    p = w.get("publisher", "")
    if re.search(r"IEEE|Institute of Electrical|Elsevier|Springer|Wiley", p):
        return f"{p}: PDF probably needs the university account"
    return f"{p}: check by hand that the PDF can be downloaded"


def check(e):
    kind, key, f = e
    err, warn = [], []
    title = norm(f.get("title", ""))
    try:
        d = doi(f)
        if not d:
            if kind in ("book", "manual", "phdthesis", "mastersthesis"):
                return key, [], ["no DOI: check title, edition and year in a library catalogue"], "-"
            hit = call(f"{API}?" + urllib.parse.urlencode({"query.bibliographic": title, "rows": 1, "select": "DOI,title"}))["items"]
            if hit and difflib.SequenceMatcher(None, title, norm((hit[0].get("title") or [""])[0])).ratio() > .9:
                return key, [], [f"no DOI in the entry; Crossref has one: {hit[0]['DOI']}"], "-"
            return key, [], ["no DOI and no match at Crossref: make sure that this work exists"], "-"
        w = call(f"{API}/{urllib.parse.quote(d)}")
    except urllib.error.HTTPError as x:
        if x.code == 404:
            return key, [f"DOI {d} is not registered at Crossref (wrong, or registered elsewhere: open https://doi.org/{d})"], [], "-"
        return key, [], [f"not checked: Crossref answered {x.code}"], "-"
    except Exception as x:
        return key, [], [f"not checked: {type(x).__name__}"], "-"
    real = norm(" ".join((w.get("title") or [""])[:1] + (w.get("subtitle") or [])[:1]))
    short = norm((w.get("title") or [""])[0])
    if max(difflib.SequenceMatcher(None, title, t).ratio() for t in (real, short)) < .85:
        err.append(f"title differs; DOI {d} is: {(w.get('title') or ['?'])[0]}")
    years = {str(w[k]["date-parts"][0][0]) for k in ("published-print", "published-online", "issued", "published") if w.get(k, {}).get("date-parts", [[None]])[0][0]}
    if years and f.get("year", "").strip("{} ") not in years:
        err.append(f"year {f.get('year')}; Crossref: {'/'.join(sorted(years))}")
    au = [a for a in w.get("author", []) if a.get("family") or a.get("name")]
    if au:
        fam, first = norm(au[0].get("family") or au[0]["name"]), norm(re.split(r"\s+and\s+", f.get("author", ""))[0])
        if fam not in first and not set(fam.split()) & set(first.split()):
            later = any(set(norm(a.get("family") or a["name"]).split()) & set(first.split()) for a in au)
            (warn if later or not au[0].get("given") else err).append(
                f"first author differs; Crossref: {au[0].get('given', '')} {au[0].get('family') or au[0].get('name')}".replace("  ", " "))
        names = re.split(r"\s+and\s+", f.get("author", ""))
        if "others" not in names and len(names) != len(au):
            warn.append(f"{len(names)} authors; Crossref has {len(au)}")
    for k in ("volume",):
        if f.get(k) and w.get(k) and f[k].strip("{}") != w[k]:
            warn.append(f"{k} {f[k]}; Crossref: {w[k]}")
    if any("retract" in (u.get("type") or "").lower() for u in w.get("updated-by", [])):
        err.append("this paper was RETRACTED")
    return key, err, warn, access(w)


def main():
    if len(sys.argv) != 2 or sys.argv[1].startswith("-"):
        sys.exit(__doc__)
    es = entries(open(sys.argv[1], encoding="utf-8").read())
    if not es:
        sys.exit("ERROR: no entries found")
    with concurrent.futures.ThreadPoolExecutor(2) as ex:
        res = list(ex.map(check, es))
    for (kind, key, f), (_, err, warn, acc) in zip(es, res):
        # BibTeX cuts given names to one BYTE, which breaks initials such as Đ or Á
        for a in re.split(r"\s+and\s+", f.get("author", "")):
            given = a.split(",")[-1].split() if "," in a else a.split()[:-1]
            if not a.startswith("{") and any(ord(g[0]) > 127 for g in given):
                err.append(f"author '{a}': write it in braces {{{a.replace(', ', ' ')}}}, BibTeX breaks an accented initial")
        print(("ERROR" if err else "WARN " if warn else "OK   "), key, f"({acc})")
        for x in err + warn:
            print("       -", x)
    n = sum(bool(r[1]) for r in res)
    print(f"{len(es)} references, {n} with errors, {sum(bool(r[2]) for r in res)} with warnings")
    sys.exit(bool(n))


if __name__ == "__main__":
    main()
