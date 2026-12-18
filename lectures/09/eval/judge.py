"""LLM-as-a-Judge spot-check of the regex rubric. Usage: judge.py run [run...]
Judge: gemini-3.5-flash-lite, gets the question, my reference answer (from questions.jsonl) and the answer. Writes runs/judge_<run>.json."""
import json, os, sys, time, httpx
KEY = os.environ["GEMINI_API_KEY"]
URL = "https://generativelanguage.googleapis.com/v1beta/models/gemini-3.5-flash-lite:generateContent"
refs = {json.loads(l)["id"]: json.loads(l) for l in open("questions_with_ref.jsonl")}
SYS = ("You grade a course chatbot's answer. Compare it with the reference answer. "
       "Grade o if the answer gives all the key facts in the reference and has no wrong facts; "
       "tri if it is partly correct or incomplete but not wrong in its main point; "
       "x if it is wrong, or says the materials do not contain the answer when the reference has one. "
       "For questions whose reference says the info is not in the materials or cannot be determined, grade o if the answer says so and does not invent a value. "
       "The answer may be in Japanese; judge content only. Reply with JSON only: {\"grade\": \"o|tri|x\", \"why\": \"short\"}")
tok_in = tok_out = 0
for run in sys.argv[1:]:
    out = {}
    for l in open(f"runs/{run}.jsonl"):
        r = json.loads(l)
        ref = refs[r["id"]]
        body = {"systemInstruction": {"parts": [{"text": SYS}]},
                "contents": [{"role": "user", "parts": [{"text": f"Question: {ref['q']}\nReference answer: {ref.get('ref','')}\n\nChatbot answer:\n{r['answer']}"}]}],
                "generationConfig": {"temperature": 0, "responseMimeType": "application/json"}}
        for attempt in range(4):
            try:
                resp = httpx.post(URL, json=body, headers={"x-goog-api-key": KEY}, timeout=60)
                resp.raise_for_status(); d = resp.json(); break
            except Exception as e:
                print(run, r["id"], "error", type(e).__name__); time.sleep(10)
        u = d.get("usageMetadata", {}); tok_in += u.get("promptTokenCount", 0); tok_out += u.get("candidatesTokenCount", 0)
        try: j = json.loads(d["candidates"][0]["content"]["parts"][0]["text"])
        except Exception: j = {"grade": "?", "why": "parse"}
        out[r["id"]] = j
        time.sleep(1)
    json.dump(out, open(f"runs/judge_{run}.json", "w"), ensure_ascii=False, indent=0)
    print(run, " ".join(f"{k[1:]}:{v['grade']}" for k, v in sorted(out.items())))
print("judge tokens in", tok_in, "out", tok_out)
