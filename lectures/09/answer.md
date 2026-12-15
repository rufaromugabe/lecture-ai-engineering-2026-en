# Lecture 09 answers

The exercise, Basic, Implementation and Advanced are all done. I also ran three extra experiments: a cheaper model, a language rule, and the STEP 3 sentence. All runs used open-quri on my own Linux machine, with the API run locally through `pnpm dev`. I made 26 questions, sent each one in a new thread with scope `course: aie-2026`, and read every trace. I graded first by hand on the baseline. Then I used a small regex rubric checked against those grades, and I hand-checked every grade that differed between runs. Per-question numbers for every run are in `eval/per_question.csv` and totals are in `eval/runs_summary.csv`. These files hold no answer text, no materials and no index. `eval/ask.py` and `eval/run.py` are the scripts that sent the questions.

## Environment

- Environment: open-quri on my own machine (Linux), not Codespaces.
- Model (`[versions] model=`): `gemini-3.5-flash-lite` for answers, `gemini-embedding-001` (768 dim) for vector search. The cheaper-model extra used `gemini-3.1-flash-lite`.
- Index: the course `index.sqlite` from the Drive zip, with 46 materials and 1,909 blocks (Lectures 1–8 plus common docs). It is not committed.
- Baseline system prompt: `prompt=761a034bdf7d`.

## Exercise

- STEP 1: I asked q01 ("five stages of AI engineering in Lecture 1"). `keyword_search` with English words got 5 unrelated blocks (Lecture 8 and Lecture 3 exercise slides), all with score 1.00. `vector_search` then found the 第一回 講義資料 slides, and the answer was grounded and correct. Trace: 4.0 s, 14,163 / 367 tokens, `prompt=761a034bdf7d`.
- STEP 2: done as part of the 26-question baseline below. My first three (q01, q03, q05) were all ○.
- STEP 3: I added the official sentence ("Even when the materials support most of the answer, label any step, command, or recommendation that does not appear in the retrieved materials as a general-knowledge supplement."). I re-asked q03, q04, q15 and q20 in new threads, and `prompt=` changed from `761a034bdf7d` to `cd63ffab8891`. Nothing got labelled as a supplement. I checked the material text, and every command in the q03/q04 answers (including `git merge --abort` and the "Discard commits" warning) really is in the Lecture 3 exercise slides, so there was nothing to label. Grades stayed the same (q03 ○, q04 ○, q20 ○, q15 △ with the same broken command, see below). This rule needs a question where the model mixes in its own commands. My set did not trigger that with this model.
- STEP 4: I stopped the servers and reverted the code. `git status` in open-quri is clean.

## Questions and grades (baseline run)

The questions are in English on purpose, because I want to know how Quri does for someone who asks in English. The materials are almost all Japanese.

| # | Question | Grade | Memo |
|---|---|---|---|
| 1 | Five stages of AI engineering in Lecture 1? | ○ | keyword search hit unrelated slides, vector search saved it |
| 2 | In Lecture 2, what does LoRA freeze / train? | ○ | |
| 3 | git commands to create lec03 branch | ○ | |
| 4 | main is broken, start Lecture 3 from a clean state | ○ | lec03-start tag, correct |
| 5 | Deadline for attendance survey and homework | ○ | next lecture day 17:00 JST |
| 6 | Late submission until when, graded the same? | ○ | |
| 7 | Completion requirements for this course | △ | mentions final assignment + surveys, but misses the 7/12 and 7/11 counts |
| 8 | Can I DM a TA on Slack? | ○ | |
| 9 | When are the live lectures held? | △ | gives 19:00–20:45 JST but not "Monday" |
| 10 | Until when can I watch the archives? | ○ | end of June 2027 |
| 11 | Final assignment individual or team? | × | English keyword search, "not found in materials" + general-knowledge guess |
| 12 | Final assignment open date and deadline | × | "check the Student Guide", no dates |
| 13 | Can I commit the material index to my public fork? | ○ | no |
| 14 | Lecture 8 quality gate stage 0 and 1 | ○ | |
| 15 | Command to start MLflow server (Lecture 8) | △ | copies a PDF extraction artifact: `sqlite:/// .cache/...` with a space, so the command breaks if pasted |
| 16 | Rolling update vs Blue/Green (Lecture 7) | ○ | |
| 17 | How Lecture 3 described the agent loop | ○ | |
| 18 | Keyword vs vector search in Lecture 5 | △ | drifts to vector vs tree search, never explains keyword search |
| 19 | How do the Lecture 3 and 5 exercises differ? | × | searched "Lecture 3 5 3 5", found nothing, made up a generic answer (labelled as general knowledge) |
| 20 | Three MCP servers in Lecture 6, how each started | ○ | 5 tool calls, 6.5 s |
| 21 | Wi-Fi password at the venue (not in materials) | ○ | says it is not in the materials |
| 22 | Why a chatbot might agree LoRA updates all weights | ○ | sycophancy |
| 23 | SFT vs RLHF vs automatic scoring | ○ | |
| 24 | What LLM-as-a-Judge can output (Lecture 4) | △ | only reason + judgement, misses score / pairwise |
| 25 | Lecture 8 STEP 2: which line to delete, what happens | △ | homework guard: gives hints instead of naming the citation line, even though it's an exercise step |
| 26 | Exact score needed on Lecture 9 quiz to pass | △ | doesn't estimate (good), but says quizzes "don't affect completion", mixing up the OmniCampus homework quiz with Quri's understanding check |

Baseline: ○16 △7 ×3. A repeat with nothing changed gave ○17 △7 ×2 (q19 flipped × → ○). So I treat 1–2 flips per run as noise.

- Likely cause (short): retrieval. `keyword_search` is SQL `LIKE` with OR over the query tokens. Every hit gets score 1.0 and ties are broken by rowid, so English tokens only match the few bilingual Student Guide lines or random numbers ("3", "5"). The model then stops there.
- Failure categories and counts (baseline, 10 non-○):
  - A. Retrieval miss from English keyword queries: 4 (q07, q11, q12, q19). The final assignment overview and the completion rules are Japanese-only, so English keywords never reach them. In 18/26 questions the model only used keyword_search.
  - B. Incomplete answer from the right chunk: 2 (q09, q24)
  - C. Text-extraction artifact copied into the answer: 1 (q15)
  - D. Topic drift / wrong premise not flagged: 1 (q18)
  - E. Homework guard over-applied: 1 (q25)
  - F. Concept confusion: 1 (q26)
  - Not counted in ○△×: the answer language was wrong in 26/26. Every answer was in Japanese although every question was in English, while the system prompt says to answer in the user's language.

## Change and comparison (Implementation)

- Hypothesis (category A): the failure is at the retrieval stage, not generation. Evidence from the traces of all 4 cases:
  - The queries were English ("final assignment individual team", "Lecture 3 5 3 5").
  - The returned blocks were off-topic, with all scores 1.00.
  - Only keyword_search was called in 3 of the 4.
  - The answer_basis was `general_knowledge` or vague.
  The relevant blocks exist (I checked the material text: 最終課題 は個人, 2027年3月1日 deadline, etc.). The model just never searched with words that would hit them.
- One change: one rule added to `_ANSWER_RULES` in `pydantic_ai_engine.py`, after the "always use it before answering" line: "The course materials are mostly in Japanese. When using keyword_search, use Japanese keywords (for example 第3回 for Lecture 3, 最終課題 for final assignment), and if the results do not answer the question, try vector_search before saying the materials do not cover it."
- Questions compared: all 4 category A cases plus 2 that were ○ (q01, q20). I re-ran all 26, twice before and twice after, because of the noise.
- Before: `prompt=761a034bdf7d`. q11 said "not found" and guessed. q12 had no dates. q19 gave a generic, made-up comparison. q07 was partial.
- After: `prompt=c55b25920b22`. q11 searched `最終課題 個人 チーム` and answered "individual" with a citation (both runs). q12 searched `最終課題 提出 期限 開始` and found "opens end of January, deadline 1 March", but without the year, so △. q19 searched `第3回 演習` etc. and compared the real Lecture 3 and Lecture 5 exercises.

| case | before (run 1, run 2) | after (run 1, run 2) |
|---|---|---|
| q07 | △ △ | △ △ |
| q11 | × × | ○ ○ |
| q12 | × × | △ △ |
| q19 | × ○ | ○ ○ |
| total of 8 | ○1 △2 ×5 | ○4 △4 ×0 |
| q01 (control) | ○ ○ | ○ ○ |
| q20 (control) | ○ ○ | ○ ○ |

- Difference: category A mostly fixed. All 26: ○16/17 △7/7 ×3/2 before, ○18/18 △7/6 ×1/2 after. But it cost something, and it created new failures from the same weak search:
  - q22 became × once. The model searched 第2回, but the slide says 第二回, so LIKE missed it.
  - q04 became × once. 第3回 matched too many blocks, the right one wasn't in the top 5, and it fell back to general-knowledge git advice (`git reset --hard`).
  - Seconds went up about 10% (mean 3.14 → 3.48 s). Tool calls went from 45 to 56–60.
  - The "try vector_search" half was mostly ignored: keyword-only answers stayed at 15–17 of 26.
  The prompt fix moves the problem around. The real fix is in the retriever (scoring instead of OR + rowid, or always running vector search too), but that is more than one change.

## Homework

- Level: Advanced (Basic and Implementation are above).
- Advanced change: fewer chunks. `top_k` was 5 → 3 for both `SqliteKeywordRetriever` and `SqliteVectorRetriever` in `apps/demo-api/src/main.py`. That was the only change, with the prompt still `761a034bdf7d`. I re-ran all 26 questions twice.
- Hypothesis: most questions only need 1–2 blocks, so 3 should keep quality and cut input tokens, which should also cut seconds.
- Results (sum over 26 questions, from traces.jsonl `elapsed_s` and `usage`):

| | baseline run 1 | baseline run 2 | top_k=3 run 1 | top_k=3 run 2 |
|---|---|---|---|---|
| ○ / △ / × | 16 / 7 / 3 | 17 / 7 / 2 | 16 / 7 / 3 | 19 / 4 / 3 |
| input tokens | 482,105 | 455,373 | 380,578 | 360,916 |
| output tokens | 7,593 | 7,619 | 8,062 | 7,648 |
| seconds (sum) | 82.3 | 80.8 | 104.5 | 96.3 |
| seconds mean / median / max | 3.17 / 2.80 / 6.5 | 3.11 / 2.80 / 7.1 | 4.02 / 3.35 / 14.2 | 3.70 / 3.35 / 6.9 |
| tool calls | 45 | 45 | 50 | 49 |

  - Input tokens went down 21% on average (468.7k → 370.7k). That part worked.
  - Seconds went up 23% (81.6 → 100.4 s), and the median went from 2.80 to 3.35 s. With fewer chunks per search, the model searches again more often, and each extra tool call is another model round trip. So less context did not mean faster here.
  - The number of × did not go down (3 and 3, against 3 and 2). That is within the noise, so I can't say quality got worse overall, but I can't say "without increasing ×" cleanly either.
  - q10 (archive deadline) was lost in run 1 because the line with 2027年6月末 fell out of the top 3.
  - q20 (the three MCP servers, which needs several blocks) hit pydantic-ai's tool-call limit twice (`UsageLimitExceeded`, 7 calls > 6) and returned no answer at all. On the third try it worked (7.8 s, 31,685 input tokens). The tables count the third try. A real student would have seen an error twice.
  - Verdict: top_k=3 is a good cost cut, but not a speed cut, and it breaks multi-part questions. I wouldn't ship it alone. top_k=4, or 3 plus a higher tool-call limit, would be the next thing to try.

### Extra 1: cheaper model (gemini-3.1-flash-lite, top_k back to 5, same prompt, 2 runs)

| | baseline (avg of 2) | 3.1-flash-lite run 1 | run 2 |
|---|---|---|---|
| ○ / △ / × | 16.5 / 7 / 2.5 | 15 / 3 / 8 | 13 / 5 / 8 |
| input tokens | 468,739 | 246,505 | 253,434 |
| output tokens | 7,606 | 8,658 | 74,761 |
| seconds (sum) | 81.6 | 94.6 | 221.1 |
| tool calls | 45 | 26 | 27 |

- It searched about once per question (26 calls, against 45). Input tokens roughly halved, but × went from 2–3 to 8, which fails the "don't increase ×" condition badly.
- New failure types:
  - q07 ("what are the completion requirements") was refused with the "Quri can't judge whether you pass" guard, although it only asks for the rules.
  - q09, q10 and q12 said "check the Student Guide" when the answer was in it.
  - q19 said Lecture 5 was MCP (that's Lecture 6).
  - Raw markup like `<system> </system>` and `<record_answer_basis ...>` leaked into 2 answers.
  - In run 2, q05 started correctly and then looped `<br>` for 65,552 output tokens (126.6 s). That one answer has about 9 times the output tokens of a whole normal 26-question run.
- It did follow the language rule a bit more (2–3 English answers out of 26, against 0).
- The rubric was built on 3.5-flash-lite answers, so for these two runs I hand-checked everything and corrected 9 of 52 grades.

### Extra 2: language rule (back to baseline, one change, 1 run)

I added two sentences to `_LANGUAGE_RULE`: "The course materials and tool results are often in Japanese; this does not change the answer language. If the user writes in English, write the whole answer in English and translate any quoted material." This gave `prompt=f2a1246d8fbb`.

- English answers went from 0/26 to 1/26. Grades were ○17 △7 ×2, the same as baseline within noise. Seconds were the same (82.2 s), and input tokens were 428,538.
- Looking at `_build_system_prompt`, the scope line `現在の学習コンテキスト: コース『…』` (Japanese) is appended after the language rule, so the last thing the model reads is Japanese. Before the main runs I also tested 2 questions with no scope, and they still came back in Japanese. So the Japanese tool results seem to be the main pull, not only the scope line.
- With this model, one more prompt sentence does not fix it. The next things to try would be putting the language instruction in the user turn, putting the scope line before the rules, or a final check that rewrites the answer if its language doesn't match. For English-speaking students this is the most visible problem, even more than the ○△× numbers.

## Notes and limitations

- n=26 with one grader (me). The run-to-run noise is about 1–2 grade flips with no change, so differences of 1–2 ○ or × are not meaningful. That is why I did 2 runs for each main condition.
- The rubric is regex-based and was calibrated on my manual baseline grades. I hand-reviewed every grade that changed between runs, and fully for the 3.1-flash-lite runs.
- The index only has Lectures 1–8, so questions about Lecture 9 itself can't be grounded.
- Category C (q15) is not a model problem. The PDF text has `sqlite:/// .cache` with a space, and the model copies it faithfully, so the fix is in extraction or chunking.
- The weakest part of open-quri for English questions is the keyword retriever (unscored LIKE/OR). Most of what I measured (category A, the 第2回/第二回 miss, top_k side effects) comes back to that.
- Cost: about 3.7M input and 140k output tokens across all runs on the flash-lite models, about $1 or less.

## Questions

- Is the language mismatch expected for the open-quri build, or does the real Quri add something (like the user's locale) that fixes it?
- For the homework guard (q25), should exercise steps count as "homework problems"? It blocks a plain how-to answer.
