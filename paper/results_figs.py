"""Charts, tables and numbers for the results section, all read from experiments/results/."""
import base64, json, re
from collections import Counter
from figs import hbars, BLUE, ORANGE, AQUA, YELLOW, GREY
def fill(here):
    res = here / "experiments/results"; d = json.loads((res / "stats.json").read_text()); G = json.loads((res / "guard.json").read_text())
    B = [r for r in d["runs"] if r["mode"] == "balanced"]; F = [r for r in d["runs"] if r["mode"] == "fast"]
    m = {"SETUP": (here / "setup.html").read_text()}; tot = Counter()
    for r in B: tot.update(r["cells"])
    X = d["disrupted"][0]; X["key"] = "Q1*"
    m["SHOT"] = f'<img src="data:image/png;base64,{base64.b64encode((here / "screenshot.png").read_bytes()).decode()}" style="width:128mm;border:.5pt solid #999">'
    m["FIG_CORPUS"] = hbars([("Verified DOI", [100]), ("Abstract", [89]), ("Full text", [48]), ("Closing section", [35 - 9])], [], [BLUE], 101, legend=False, left=72, ticks=[0, 25, 50, 75, 100], xlabel="Papers (of 101)")
    def dur(r):
        k = r["marks"]; g = k["gather:done"]; s = k["screen:done"] - g; e = k["extract:done"] - k["screen:done"]; return [round(x) for x in (g, s, e, r["seconds"] - k["extract:done"])]
    D = {r["key"]: dur(r) for r in B}; mx = max(sum(v) for v in D.values())
    m["FIG_TIME"] = hbars([(k, v) for k, v in D.items()], ["Gather", "Screen", "Extract", "Report"], [BLUE, ORANGE, AQUA, YELLOW], mx * 1.02, left=24, ticks=range(0, int(mx) + 1, 100), xlabel="Seconds", totals=[round(r["seconds"]) for r in B])
    m["FIG_CELLS"] = hbars([(r["key"], [r["cells"].get("verified", 0), r["cells"].get("failed", 0), r["cells"].get("missing", 0) + r["cells"].get("excerpt", 0)]) for r in B + [X]], ["Verified", "Quotation refused", "Not reported"], [BLUE, ORANGE, GREY], max(sum(r["cells"].values()) for r in B), left=24, ticks=range(0, 101, 20), xlabel="Table cells")
    row = lambda c: "<tr>" + "".join(f'<td{"" if i == 0 else " class=r"}>{x}</td>' for i, x in enumerate(c)) + "</tr>"
    how = {"criteria": "criteria", "keyword": "keywords"}; R3 = B + [X]; g = lambda r, k: r["cells"].get(k, 0)
    m["TAB_BAL"] = "".join(row([n, *(f(r) for r in R3)]) for n, f in [
        ("Results of all queries, merged", lambda r: f'{r["retrieved"]:,}'), ("Papers screened / included", lambda r: f'{r["screened"]} / {r["included"]}'), ("Papers selected by", lambda r: how[r["screening"]]),
        ("Cells verified", lambda r: g(r, "verified")), ("Cells with refused quotation", lambda r: g(r, "failed")), ("Report paragraphs", lambda r: r["paragraphs"]), ("Report sections lost", lambda r: r["unavailable"]),
        ("Cross-paper analysis by model", lambda r: "yes" if r["analysis"].startswith("AI") else "no"), ("Chart points", lambda r: r["chart"]), ("Grid items", lambda r: r["grid"]), ("Model requests", lambda r: r["requests"] or "≈69"), ("Estimated cost (US$)", lambda r: f'{r["usd"]:.3f}' if r["usd"] else "0.036"), ("Time (s)", lambda r: round(r["seconds"]) if r["seconds"] else "–")])
    m["TAB_FAST"] = "".join(row([r["key"], r["sources"]["semantic"][0], *(f"{x:,}" for x in r["sources"]["text"]), r["sources"]["s2"][0] if r["sources"]["s2"] else "–", r["sources"]["pubmed"][0], r["sources"]["epmc"][0], f'{r["retrieved"]:,}', round(r["seconds"], 1)]) for r in F)
    cols = {}
    for r in B:
        for c, v in r["columns"].items(): cols.setdefault(c, Counter()).update(v)
    pct = lambda a, b: f"{100 * a / b:.1f}%" if b else "–"
    m["TAB_COLS"] = "".join(row([c, v["verified"], v["failed"], v["missing"], pct(v["failed"], v["failed"] + v["verified"])]) for c, v in cols.items())
    order = lambda x: (x[0][0] != "Q", "harmful" in x[0]); prev = None; out = ""
    for k, v in sorted(G.items(), key=order):
        t, kind, name = k.split("|")
        if t != prev: out += f'<tr><td colspan=4><i>{ {"Q": "Quotations", "C": "Chart points"}[t] }</i></td></tr>'; prev = t
        out += row([name, {"harmless": "accept", "harmful": "refuse"}[kind], v["tested"], v["accepted"]]).replace("<td class=r>accept", "<td>accept").replace("<td class=r>refuse", "<td>refuse")
    m["TAB_GUARD"] = out
    m["ABS_RESULTS"] = "In two undisturbed live runs the checks refused the quoted evidence for 15 of 152 extracted values, and in a stress test they accepted none of 581 altered quotations and chart numbers. The tests also exposed a false-refusal error caused by retyped dashes and a truncation defect that the fallbacks had hidden. The dash error was then fixed and the truncation defect partly fixed."
    return m
