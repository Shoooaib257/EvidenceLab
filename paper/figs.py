"""Vector figures for the paper. Sizes are in points: 251 wide for one column, 514 for two."""
from html import escape
BLUE, ORANGE, AQUA, YELLOW, GREY, INK, SUB = "#257de0", "#f47230", "#00b894", "#f2a600", "#c9ccd1", "#111", "#555"

def svg(w, h, body):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}pt" height="{h}pt" viewBox="0 0 {w} {h}" font-family="Times New Roman,serif">'
            '<defs><marker id="a" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M0 0.8L7.5 4L0 7.2z" fill="#222"/></marker></defs>' + body + '</svg>')
def t(x, y, s, size=8, anchor="middle", weight="", style="", fill=INK):
    return f'<text x="{x}" y="{y}" font-size="{size}" text-anchor="{anchor}" fill="{fill}"{f" font-weight={chr(34)}{weight}{chr(34)}" if weight else ""}{f" font-style={chr(34)}{style}{chr(34)}" if style else ""}>{escape(s)}</text>'
def box(x, y, w, h, lines, fill="#fff", size=8, bold=True, dash=False, r=2.5):
    n = len(lines); lh = size * 1.18; y0 = y + h / 2 - (n - 1) * lh / 2 + size * .33
    out = f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{fill}" stroke="#333" stroke-width=".7"{" stroke-dasharray=" + chr(34) + "3 2" + chr(34) if dash else ""}/>'
    return out + "".join(t(x + w / 2, y0 + i * lh, s, size if i == 0 else size - .7, weight="bold" if bold and i == 0 else "") for i, s in enumerate(lines))
def line(pts, dash=False, arrow=True, both=False):
    return f'<polyline points="{" ".join(f"{x},{y}" for x, y in pts)}" fill="none" stroke="#222" stroke-width=".8"{" stroke-dasharray=" + chr(34) + "3 2" + chr(34) if dash else ""}{" marker-end=" + chr(34) + "url(#a)" + chr(34) if arrow else ""}{" marker-start=" + chr(34) + "url(#a)" + chr(34) if both else ""}/>'

def architecture():
    b, W = "", 514
    rows = [("Interface", "#eef4fc", [["Marketing pages"], ["Search, library,", "reviews, routines"], ["Agent, report,", "review, pharma"], ["Import and", "ingest pages"], ["JSON API and", "downloads"]]),
            ("Orchestration", "#fdf1ea", [["WorkspaceService", "state, sessions, routines"], ["ResearchRun", "one worker, four steps"], ["CorpusImportService", "four workers"]]),
            ("Services", "#e9f8f4", [["Retrieval", "search, merge, rank"], ["Screening"], ["Extraction"], ["ReportWriter"], ["Gap, grid,", "chart builders"], ["PDF, DOI,", "BibTeX"]]),
            ("Trust", "#fff7e0", [["Citations", "identifier and quote checks"], ["ChartData.verify", "number-in-quote check"], ["AiProvider", "retry, schema, fallback"], ["AiUsageGuard", "daily and monthly caps"]]),
            ("Data", "#f2f2f4", [["workspace.json", "library and sessions"], ["PDF files"], ["agent-runs", "sources, rejected answers"], ["ai-usage.json"]])]
    y = 2
    for name, fill, items in rows:
        b += f'<rect x="1" y="{y}" width="404" height="40" fill="{fill}" stroke="#999" stroke-width=".5"/>' + t(30, y + 23, name, 8.5, style="italic")
        w = (340 - 5 * (len(items) - 1)) / len(items)
        for i, it in enumerate(items): b += box(60 + i * (w + 5), y + 6, w, 28, it, size=7.4)
        if y > 2: b += line([(230, y - 8), (230, y - .5)])
        y += 48
    b += f'<rect x="424" y="2" width="89" height="232" fill="#fff" stroke="#999" stroke-width=".5" stroke-dasharray="3 2"/>' + t(468.5, 14, "External services", 8.5, style="italic")
    ext = [["OpenAlex", "semantic + text"], ["Semantic Scholar"], ["PubMed"], ["Europe PMC"], ["Crossref, doi.org"], ["ClinicalTrials.gov"], ["LLM provider", "hosted or local"]]
    for i, e in enumerate(ext): b += box(430, 21 + i * 30, 77, 24 if i < 6 else 26, e, size=7.4)
    b += line([(405, 118), (424, 118)], both=True) + line([(405, 166), (424, 166)], both=True)
    return svg(W, 236, b)

def pipeline():
    b = ""
    steps = [["Question", "mode, kind"], ["1 Plan", "up to 3", "extra queries"], ["2 Gather", "6 sources,", "merge by ID"], ["3 Rank", "keywords,", "top 50 / 80"], ["4 Screen", "4–6 yes/no", "criteria"], ["5 Extract", "value + quote", "per column"], ["6 Write", "claims with", "source IDs"], ["Report", "table, charts,", "references"]]
    ai = {1, 4, 5, 6}; w, g = 53.5, 11.5
    for i, s in enumerate(steps):
        x = 1 + i * (w + g); b += box(x, 16, w, 40, s, fill="#fdf1ea" if i in ai else "#fff", size=8)
        if i: b += line([(x - g, 36), (x - .5, 36)])
    gates = {1: ["Keep question", "as query"], 2: ["Skip failed", "source, report it"], 4: ["Missing verdict", "= “maybe”"], 5: ["Quote must be", "in the paper"], 6: ["IDs must be in", "the source set"], 7: ["Numbers must be", "in the quote"]}
    for i, s in gates.items():
        x = 1 + i * (w + g); b += box(x - 2, 78, w + 4, 27, s, fill="#fff7e0", size=7.2, bold=False) + line([(x + w / 2, 56), (x + w / 2, 77.5)])
    falls = {1: ["raw question"], 4: ["single-call or", "keyword screen"], 5: ["per-paper or", "source excerpts"], 6: ["cited brief, then", "excerpt brief"], 7: ["regular expression", "on abstracts"]}
    for i, s in falls.items():
        x = 1 + i * (w + g); b += box(x - 2, 127, w + 4, 25, s, size=7.2, bold=False, dash=True) + line([(x + w / 2, 105), (x + w / 2, 126.5)], dash=True)
    b += t(1, 8, "Shaded steps call the language model", 7.5, "start", style="italic") + t(1, 90, "Checks in", 8, "start", style="italic") + t(1, 99, "code", 8, "start", style="italic") + t(1, 138, "Fallbacks", 8, "start", style="italic")
    return svg(514, 154, b)

def sequence():
    names = ["Browser", "Controller", "ResearchRun", "Search", "Model client", "Checks", "Workspace"]; xs = [32 + i * 75 for i in range(7)]; b = ""
    msgs = [(0, 1, "ask(question, mode, kind)", 0), (1, 2, "start: queue session", 0), (1, 0, "session id", 1), (2, 4, "plan: search queries", 0), (2, 3, "search each query", 0), (3, 2, "merged, ranked papers", 1), (2, 6, "save candidates", 0),
            (2, 4, "write criteria; judge batches of 20", 0), (2, 6, "save every decision", 0), (2, 4, "extract batches of up to 4 papers", 0), (4, 5, "value + quote", 0), (5, 2, "verified, or marked failed", 1), (2, 4, "write report parts", 0), (4, 5, "text + IDs", 0), (5, 2, "claims with known IDs only", 1), (2, 6, "save report, phase = complete", 0), (0, 1, "poll every 2.5 s", 0), (1, 0, "steps, sources, report", 1)]
    H = 34 + len(msgs) * 12.6
    for x, n in zip(xs, names): b += f'<line x1="{x}" x2="{x}" y1="18" y2="{H}" stroke="#999" stroke-width=".6" stroke-dasharray="2 2"/>' + box(x - 31, 2, 62, 16, [n], fill="#eef4fc", size=8)
    for i, (f, to, s, ret) in enumerate(msgs):
        y = 34 + i * 12.6; b += line([(xs[f], y), (xs[to], y)], dash=bool(ret)); m = (xs[f] + xs[to]) / 2; wd = len(s) * 3.3 + 4
        b += f'<rect x="{m - wd / 2}" y="{y - 8.6}" width="{wd}" height="7.4" fill="#fff"/>' + t(m, y - 2.6, s, 7.4)
    return svg(514, H + 2, b)

def states():
    b = box(4, 10, 56, 20, ["queued"]) + box(98, 10, 56, 20, ["searching"]) + box(191, 10, 56, 20, ["reading"]) + box(191, 62, 56, 20, ["drafting"]) + box(98, 62, 56, 20, ["complete"], fill="#e9f8f4") + box(4, 62, 56, 20, ["failed"], fill="#fdf1ea")
    b += line([(60, 20), (97.5, 20)]) + line([(154, 20), (190.5, 20)]) + line([(219, 30), (219, 61.5)]) + line([(191, 72), (154.5, 72)]) + line([(98, 26), (46, 61.5)], dash=True)
    b += t(171, 16, "papers", 7) + t(222, 48, "", 7) + t(215, 48, "sources kept", 7, "end") + t(172.5, 68, "report", 7) + t(60, 48, "exception", 7, "end", style="italic")
    b += line([(126, 30), (126, 61.5)]) + t(130, 48, "fast mode", 7, "start")
    b += box(98, 100, 56, 20, ["gap finding"], fill="#fff7e0") + line([(119, 82), (119, 99.5)]) + line([(133, 100), (133, 82.5)]) + t(115, 94, "on request", 7, "end") + t(137, 94, "done or failed", 7, "start")
    return svg(251, 122, b)

def hbars(rows, segs, colors, maxv, unit="", left=62, h=11, gap=6, total=True, ticks=None, legend=True, xlabel="", w=251, totals=None):
    """rows: [(label, [values])]. Stacked horizontal bars with a legend, white gaps and end totals."""
    y0 = 15 if legend else 4; b = ""; pw = w - left - 28; sx = pw / maxv
    if legend:
        x = 2
        for s, c in zip(segs, colors):
            b += f'<rect x="{x}" y="2" width="7" height="7" fill="{c}" stroke="#333" stroke-width=".3"/>' + t(x + 9.5, 8.4, s, 7.4, "start"); x += 9.5 + len(s) * 3.45 + 9
    end = y0 + len(rows) * (h + gap)
    for k in ticks or []:
        b += f'<line x1="{left + k * sx}" x2="{left + k * sx}" y1="{y0 - 2}" y2="{end - 2}" stroke="#ddd" stroke-width=".5"/>' + t(left + k * sx, end + 6, f"{k:g}{unit}", 7, fill=SUB)
    for i, (lab, vals) in enumerate(rows):
        y = y0 + i * (h + gap); x = left; b += t(left - 4, y + h * .72, lab, 7.8, "end")
        for v, c in zip(vals, colors):
            if v <= 0: continue
            ww = v * sx; b += f'<rect x="{x:.2f}" y="{y}" width="{max(ww - .8, .5):.2f}" height="{h}" fill="{c}"/>'; x += ww
        if total: b += t(x + 3, y + h * .72, f"{totals[i] if totals else sum(vals):g}", 7.6, "start")
    b += f'<line x1="{left}" x2="{left}" y1="{y0 - 2}" y2="{end - 2}" stroke="#333" stroke-width=".7"/>'
    if xlabel: b += t(left + pw / 2, end + 15, xlabel, 7.6)
    return svg(w, end + (18 if xlabel else 9), b)
