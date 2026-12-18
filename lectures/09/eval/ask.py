"""Send questions to the local open-quri demo-api, one new thread each. Usage: ask.py questions.jsonl out.jsonl"""
import json, os, sys, time, uuid, httpx
API = "http://localhost:8001/v1/chat"
def ask(q):
    body = {"message": q, "request_token": str(uuid.uuid4())}
    if os.environ.get("NO_SCOPE") != "1": body["scope"] = {"type": "course", "course_slug": "aie-2026"}
    text, events, t0 = [], [], time.time()
    with httpx.stream("POST", API, json=body, timeout=180) as r:
        r.raise_for_status()
        ev = None
        for line in r.iter_lines():
            if line.startswith("event:"): ev = line[6:].strip()
            elif line.startswith("data:"):
                events.append(ev)
                try: d = json.loads(line[5:])
                except ValueError: continue
                if ev in ("text_delta", "delta", "content_delta", "message_delta") or (isinstance(d, dict) and "delta" in d):
                    text.append(d.get("delta") or d.get("text") or "")
                last = (ev, d)
    return {"wall_s": round(time.time() - t0, 2), "events": sorted(set(e for e in events if e)), "streamed": "".join(text), "last": last}
if __name__ == "__main__":
    print(json.dumps(ask(sys.argv[1]), ensure_ascii=False)[:3000])
