"""Run the eval set against the local demo-api and save answers + traces. Usage: run.py LABEL [ids...]"""
import json, os, sys, time, pathlib
from ask import ask
# point this at the demo-api trace file (QURI_TRACE=1)
TRACES = pathlib.Path(os.environ.get("TRACES", "../open-quri/apps/demo-api/data/traces.jsonl"))
label, only = sys.argv[1], set(sys.argv[2:])
qs = [json.loads(l) for l in open("questions.jsonl")]
out = pathlib.Path(f"runs/{label}.jsonl"); out.parent.mkdir(exist_ok=True)
done = {json.loads(l)["id"] for l in out.open()} if out.exists() else set()
for q in qs:
    if (only and q["id"] not in only) or q["id"] in done: continue
    n_before = len(TRACES.read_text().splitlines()) if TRACES.exists() else 0
    for attempt in range(4):
        try:
            r = ask(q["q"]); break
        except Exception as e:
            print(q["id"], "error", type(e).__name__, str(e)[:120]); time.sleep(30)
    else:
        continue
    time.sleep(1.5)
    lines = TRACES.read_text().splitlines()[n_before:]
    tr = next((json.loads(l) for l in reversed(lines) if json.loads(l)["question"] == q["q"]), None)
    rec = {"id": q["id"], "q": q["q"], "answer": r["streamed"], "wall_s": r["wall_s"], "trace": tr}
    with out.open("a") as f: f.write(json.dumps(rec, ensure_ascii=False) + "\n")
    u = (tr or {}).get("usage", {})
    print(q["id"], (tr or {}).get("elapsed_s"), u.get("input_tokens"), u.get("output_tokens"), (tr or {}).get("answer_basis", {}).get("answer_type"), (tr or {}).get("versions", {}).get("system_prompt_sha256"), flush=True)
    time.sleep(2)
