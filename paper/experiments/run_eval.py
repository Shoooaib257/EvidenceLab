"""Runs the evaluation questions through a running EvidenceLab and records what each run did.
Usage: python3 run_eval.py <base-url> <raw-output-dir>   (the app must be started from the project root)"""
import json, sys, time, urllib.request, uuid
from pathlib import Path

BASE, RAW = sys.argv[1], Path(sys.argv[2])
RAW.mkdir(parents=True, exist_ok=True)
ROOT = Path(__file__).resolve().parents[2]
QUESTIONS = [
    ("Q1", "Medicine", "Does exercise reduce depressive symptoms in adolescents?"),
    ("Q2", "Nutrition", "Is intermittent fasting better than calorie restriction for weight loss in adults?"),
    ("Q3", "Machine learning", "Does federated learning preserve diagnostic accuracy on medical imaging data?"),
    ("Q4", "Environment", "What human health outcomes are linked to microplastics exposure?"),
    ("Q5", "Education", "Does spaced retrieval practice improve long-term retention in university students?"),
    ("Q6", "Energy materials", "What limits the operational stability of perovskite solar cells?"),
]

def get(path):
    return json.load(urllib.request.urlopen(BASE + path, timeout=60))

def ask(question, mode):
    b = uuid.uuid4().hex
    body = "".join(f'--{b}\r\nContent-Disposition: form-data; name="{k}"\r\n\r\n{v}\r\n' for k, v in (("question", question), ("mode", mode))) + f"--{b}--\r\n"
    r = urllib.request.Request(BASE + "/api/agent/ask", body.encode(), {"Content-Type": "multipart/form-data; boundary=" + b})
    return json.load(urllib.request.urlopen(r, timeout=60))["id"]

def usage():
    f = ROOT / "data/ai-usage.json"
    return json.loads(f.read_text()) if f.exists() else {"requestsToday": 0, "spentUsdThisMonth": 0}

for mode in ("fast", "balanced"):  # keep the computer awake: sleep stalls connections and spoils timings
    for key, field, question in QUESTIONS:
        out = RAW / f"{key}-{mode}.json"
        if out.exists():
            continue
        before, t0, marks = usage(), time.monotonic(), {}
        sid = ask(question, mode)
        while True:
            s = get("/api/agent/sessions/" + sid)
            for step in s["steps"]:
                if step["status"] != "pending":
                    marks.setdefault(step["key"] + ":" + step["status"], round(time.monotonic() - t0, 1))
            if s["phase"] in ("complete", "failed") or time.monotonic() - t0 > 2400:
                break
            time.sleep(0.5)
        after = usage()
        meta = {"key": key, "field": field, "mode": mode, "seconds": round(time.monotonic() - t0, 1), "marks": marks,
                "requests": after["requestsToday"] - before["requestsToday"], "usd": after["spentUsdThisMonth"] - before["spentUsdThisMonth"]}
        out.write_text(json.dumps({"meta": meta, "session": s}))
        print(json.dumps(meta), s["phase"], len(s["sources"]), s.get("dataPoints"), flush=True)
