"""Turns raw sessions into results/stats.json. Usage: python3 analyse.py <raw-output-dir>
Quotes are re-checked here with independent code that reads only title, abstract, conclusion and full text."""
import json, re, sys
from collections import Counter
from pathlib import Path
RAW, OUT = Path(sys.argv[1]), Path(__file__).parent / "results"
norm = lambda s: re.sub(r"\s+", " ", (s or "").replace("\u2019", "'").replace("\u201c", '"').replace("\u201d", '"')).strip().lower()
NUM = re.compile(r"(?<![\w.])\d+(?:,\d{3})+(?:\.\d+)?|(?<![\w.])\d+(?:\.\d+)?")
nums = lambda s: {n.replace(",", "") for n in NUM.findall(s or "")}
text = lambda p: norm(" ".join(p.get(k) or "" for k in ("title", "abstractText", "conclusionText", "fullText")))
def key(p): return next((x for x in (p.get("citeKey"), p.get("doi")) if x), "")

def one(path):
    d = json.loads(path.read_text()); m, s = d["meta"], d["session"]; r = {k: m.get(k) for k in ("key", "field", "mode", "seconds", "marks", "requests", "usd")}
    r.update(phase=s["phase"], retrieved=s["candidatesRetrieved"], screened=s["sourcesScreened"], included=len(s["sources"]), queries=len(s["queries"]), summary=s["retrievalSummary"][:1500])
    r["sources"] = {n: [int(x) for x in re.findall(p, s["retrievalSummary"])] for n, p in dict(semantic=r"semantic search: (\d+)", text=r"scanned (\d+) candidates", s2=r"Semantic Scholar: (\d+)", pubmed=r"PubMed: (\d+)", epmc=r"Europe PMC: (\d+)").items()}
    r["s2_unavailable"] = "Semantic Scholar unavailable" in s["retrievalSummary"]
    if m["mode"] == "fast": return r
    c, modes = Counter(), Counter(); rec = tot = vn = vq = vt = 0; bycol = {}; failed = []
    for p in s["sources"]:
        modes[re.sub(r" \(.*", "", p["extractionMode"])] += 1; T = text(p)
        r["fulltexts"] = r.get("fulltexts", 0) + bool(p.get("fullText"))
        for i in p["insights"]:
            v, e = i["value"], i["evidence"]
            k = "failed" if "failed verification" in v or v.startswith("No verifiable") else "excerpt" if v.startswith("Source excerpt") else "missing" if not e else "verified"
            c[k] += 1
            col = i["field"] if i["field"] in ("Abstract Focus", "Conclusion", "Key Contributions (with metrics)", "Drawbacks / Gaps", "Future Work") else "Question-specific"
            bycol.setdefault(col, Counter())[k] += 1
            if e: tot += 1; rec += norm(e) in T
            if k == "verified" and nums(v): vn += 1; vq += nums(v) <= nums(e); vt += nums(v) <= nums(T)
    r.update(cells=c, columns=bycol, column_names=[x["name"] for x in s["columns"]], modes=modes, quotes=tot, quotes_reconfirmed=rec, num_cells=vn, num_in_quote=vq, num_in_paper=vt)
    r["screening"] = "criteria" if s["criteria"] else "keyword" if "keyword screening only" in s["retrievalSummary"] else "single call"; r["screening_reason"] = (re.findall(r"criteria screening unavailable: ([^\n]{0,120})", s["retrievalSummary"]) or [""])[0]
    r["criteria"] = [x["name"] + ": " + x["question"] for x in s["criteria"]]
    r["excluded"] = Counter(x["excludedBy"] or "included" for x in s["decisions"]); r["verdicts"] = Counter(v for x in s["decisions"] for v in x["verdicts"])
    rep = s.get("report"); r["report"] = bool(rep)
    if rep:
        refs = {x["number"]: x["doi"] for x in rep["references"]}; by = {}
        for p in s["sources"]: by[(p.get("doi") or "").lower()] = p; by[key(p).lower()] = p
        blocks = [rep["headline"], *rep["abstractBlocks"], *(b for x in rep["sections"] for b in x["blocks"])]
        prose = [b for b in blocks if b["text"] and b["cites"] and not b["rows"]]; used = {n for b in blocks for n in [*b["cites"], *(q for w in b["rows"] for q in w["cites"])]}
        n_all = n_ok = 0; bad = []; years = {p.get('year') for p in s['sources']}  # study labels such as 'Radovic et al., 2017' are not findings
        for b in prose:
            pool = set()
            for n in b["cites"]: pool |= nums(text(by[refs[n].lower()])) if refs[n].lower() in by else set()
            for x in nums(b["text"]) - years: n_all += 1; n_ok += x in pool; bad += [] if x in pool else [(x, b["text"][:200])]
        r.update(sections=[x["heading"] for x in rep["sections"]], paragraphs=len(prose), prose_words=sum(len(b["text"].split()) for b in prose), refs=len(refs), prose_refs=len({n for b in prose for n in b["cites"]}), cites_per_paragraph=[len(b['cites']) for b in prose], prose_numbers=n_all, prose_numbers_supported=n_ok, unsupported=bad[:12], unavailable_reasons=[b['text'][:160] for x in rep['sections'] if x['heading'] == 'Section unavailable' for b in x['blocks']], unavailable=sum(x["heading"] == "Section unavailable" for x in rep["sections"]))
    a = s.get("analysis"); r.update(chart=len(s["chart"] or []), grid=len(s["grid"]["items"]) if s.get("grid") else 0, analysis=a["note"][:80] if a else "", points=sum(len(v) for v in a.values() if isinstance(v, list)) if a else 0)
    return r

res = [one(f) for f in sorted(RAW.glob("Q*.json"))]
dis = [one(f) for f in sorted((RAW / "disrupted").glob("Q*.json"))]
OUT.mkdir(exist_ok=True); (OUT / "stats.json").write_text(json.dumps({"runs": res, "disrupted": dis}, indent=1, ensure_ascii=False))
for r in res + dis:
    print({k: v for k, v in r.items() if k not in ("summary", "criteria", "column_names", "unsupported", "sources", "marks")})
