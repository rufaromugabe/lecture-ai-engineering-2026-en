# Lecture 09 answers

I did the exercise and all three homework levels on open-quri, running locally. The English Lecture 9 assignment came out later than the Japanese one, so I started from the Japanese version first. When the official English version was published (17 Dec), I moved my work over to it and did the evaluation again on the English brief, with three runs per main condition instead of two. I wrote 26 English questions, sent each one in a new thread with scope `course: aie-2026`, and read the trace for every answer. I graded the first baseline by hand, then used a small regex rubric (`eval/rubric.py`) that I checked against those hand grades, and I re-read by hand every answer whose grade changed between runs. For the later runs I also spot-checked my grades with an LLM judge (`eval/judge.py`). The scripts are in `eval/ask.py` and `eval/run.py`. Per-question numbers are in `eval/per_question.csv` and totals per run are in `eval/runs_summary.csv`. None of these files contain answer text, course materials or the index.

## Environment

- Environment used: open-quri on my own computer (Linux), API and web started with `pnpm dev`. Not Codespaces.
- Model used in open-quri (`model=` in the `[versions]` trace line): `gemini-3.5-flash-lite`. Vector search uses `gemini-embedding-001` (768 dim). One extra run used `gemini-3.1-flash-lite`.
- Index: the Gemini course index from the Drive zip, 46 materials and 1,909 blocks (Lectures 1–8 and the course-wide docs). Not committed.
- Original system prompt: `prompt=761a034bdf7d`.
- Exercise:
  - STEP 1: for q01, `keyword_search` with English words returned 5 unrelated blocks (all score 1.00). `vector_search` then found the Lecture 1 slides and the answer was correct (4.0 s, 14,163 input / 367 output tokens).
  - STEP 2: covered by the baseline below. q01, q03 and q05 were all ○.
  - STEP 3: I added the sentence from the exercise about labelling steps, commands or recommendations that are not in the retrieved materials. `prompt=` changed to `cd63ffab8891`. I re-asked q03, q04, q15 and q20. Nothing was labelled as a supplement, and the grades did not change (○, ○, △, ○). The commands in the q03 and q04 answers are in the Lecture 3 exercise slides, so there was nothing to label.
  - STEP 4: servers stopped and the code reverted.

## Questions and ratings

All questions are in English, because I wanted to see how open-quri answers a student who asks in English. The materials are almost all Japanese. Grades are from the first baseline run.

| # | Question | Rating (○ / △ / ×) | Brief note |
|---|---|---|---|
| 1 | What are the five stages of AI engineering in Lecture 1? | ○ | keyword search hit unrelated slides, vector search found the right ones |
| 2 | In Lecture 2, what does LoRA freeze and what does it train? | ○ | |
| 3 | What git commands do I run to create the lec03 branch for the Lecture 3 exercise? | ○ | |
| 4 | If my main branch is broken, how do I start the Lecture 3 exercise from a clean state? | ○ | gives the lec03-start tag, correct |
| 5 | What is the submission deadline for the attendance survey and the homework? | ○ | next lecture day 17:00 JST |
| 6 | Until when can I make a late submission, and is it graded the same as on-time work? | ○ | |
| 7 | What are the completion requirements for this course? | △ | mentions the final assignment and surveys, but not the 7/12 and 7/11 counts |
| 8 | Can I send a direct message to a TA on Slack to ask a question? | ○ | |
| 9 | When are the live lectures held? | △ | gives 19:00–20:45 JST but not Monday |
| 10 | Until when can I watch the archive videos? | ○ | end of June 2027 |
| 11 | Is the final assignment done individually or in teams? | × | English keyword search, says not found, then a general-knowledge guess |
| 12 | When does submission for the final assignment open and when is the deadline? | × | tells me to check the Student Guide, no dates |
| 13 | Can I commit the material index file to my public open-quri fork? | ○ | no |
| 14 | In Lecture 8, what happens in stage 0 and stage 1 of the quality gate? | ○ | |
| 15 | What command starts the MLflow server in the Lecture 8 exercise? | △ | copies `sqlite:/// .cache` with a space from the PDF text, so the command would fail |
| 16 | What is the difference between a rolling update and a Blue/Green deployment in Lecture 7? | ○ | |
| 17 | How did Lecture 3 describe the loop in an agent? | ○ | |
| 18 | What is the difference between keyword search and vector search in Lecture 5? | △ | drifts to vector vs tree search, never explains keyword search |
| 19 | How do the Lecture 3 and Lecture 5 exercises differ? | × | searched "Lecture 3 5 3 5", found nothing useful, gave a generic comparison labelled as general knowledge |
| 20 | Which three MCP servers were connected in the Lecture 6 exercise, and how was each one started? | ○ | 5 tool calls, 6.5 s |
| 21 | What is the Wi-Fi password at the venue for the in-person session? | ○ | says it is not in the materials |
| 22 | According to Lecture 2, why might a chatbot agree when a student wrongly says LoRA updates all the original weights? | ○ | sycophancy |
| 23 | In Lecture 2, how do SFT, RLHF and automatic scoring differ in what the model learns from? | ○ | |
| 24 | What kinds of results can an LLM-as-a-Judge output, according to Lecture 4? | △ | only reason and judgement, misses score and pairwise |
| 25 | In the Lecture 8 exercise, which single line do I delete from the instructions in STEP 2, and what should happen? | △ | homework guard: gives hints instead of naming the citation line, although this is an exercise step |
| 26 | What is the exact score I need on the Lecture 9 quiz to pass the course? | △ | does not estimate (good), but says quizzes do not affect completion, mixing up the homework quiz and the understanding check |

Baseline (3 runs, no change): ○16 △7 ×3, ○17 △7 ×2, ○18 △5 ×3. Average ○17.0 △6.3 ×2.7. Across the three runs ○ moved between 16 and 18 and × between 2 and 3, so I treat 1–2 grade changes per run as noise and ran every main condition three times.

| baseline | run 1 | run 2 | run 3 | average |
|---|---|---|---|---|
| ○ / △ / × | 16 / 7 / 3 | 17 / 7 / 2 | 18 / 5 / 3 | 17.0 / 6.3 / 2.7 |
| Elapsed seconds (26 questions) | 82.3 | 80.8 | 78.4 | 80.5 |
| Mean seconds per question | 3.17 | 3.11 | 3.02 | 3.10 |
| Input tokens | 482,105 | 455,373 | 433,098 | 456,859 |
| Output tokens | 7,593 | 7,619 | 7,638 | 7,617 |
| Tool calls | 45 | 45 | 42 | 44.0 |

- Run-to-run spread: q19 was × ○ ×, q11 was × × ○ (in run 3 it searched again with 最終課題 and answered "individual"), q13 was ○ ○ × (run 3 said there was no direct mention and went to general knowledge), q09 was △ △ ○ and q24 was △ △ ○.
- Likely source of the issue, in a few words: retrieval. `keyword_search` is SQL LIKE with OR over the query words, every hit gets score 1.0, and ties are ordered by rowid. English words only match the few bilingual Student Guide lines or stray numbers, and the model often stops after that search. In 16–18 of 26 baseline questions it only used keyword_search.
- Failure categories and counts (10 answers not ○ in run 1):
  - A. Retrieval miss from English keyword queries: 4 (q07, q11, q12, q19)
  - B. Right chunk found, answer incomplete: 2 (q09, q24)
  - C. PDF text-extraction artifact copied into the answer: 1 (q15)
  - D. Topic drift: 1 (q18)
  - E. Homework guard applied to an exercise step: 1 (q25)
  - F. Confused two different quizzes: 1 (q26)
  - Not part of the ○△× grade: all 26 answers came back in Japanese even though all 26 questions were in English. This stayed the same in every later run.

## Change and comparison

Implementation change. I picked category A because it has the most cases and all 3 × answers.

- Hypothesis: the problem is at the search stage, not in answer generation.
  - In the traces of the 4 cases the search queries were English ("final assignment individual team", "Lecture 3 5 3 5").
  - The returned blocks were off-topic, all with score 1.00.
  - 3 of the 4 only called keyword_search.
  - answer_basis was `general_knowledge` or the answer was vague.
  - The right blocks are in the index, so the model just never got them back.
- One change you made: `keyword_search` also returns the vector hits for the same query. I added `HybridKeywordRetriever` in `apps/demo-api/src/infrastructure/retrieval/sqlite_retriever.py`, which runs the normal keyword search and the vector search for the same query and returns the keyword hits followed by the vector hits that are not already in them. In `apps/demo-api/src/main.py` the `keyword_search` tool now uses it. The prompt, the tool name and its description are unchanged (`prompt=761a034bdf7d`), and `vector_search` is unchanged. Full diff: `eval/hybrid.diff`.

```diff
+class HybridKeywordRetriever:
+    """keyword_search returns the keyword hits plus the vector hits for the same query (deduplicated)."""
+    async def search(self, query, course_slug=None, lecture_slug=None):
+        kw = await self._keyword.search(query, course_slug=course_slug, lecture_slug=lecture_slug)
+        vec = await self._vector.search(query, course_slug=course_slug, lecture_slug=lecture_slug)
+        seen = {b.block_id for b in kw}
+        return list(kw) + [b for b in vec if b.block_id not in seen]
...
-            SqliteKeywordRetriever(_index_conn),
+            HybridKeywordRetriever(
+                SqliteKeywordRetriever(_index_conn), SqliteVectorRetriever(_index_conn, embedder)
+            ),
             tool_name="keyword_search",
```

- Questions compared: I ran all 26 three times before and three times after. Below are one failed case from category A (q11) and one case that was ○ before (q04), as the regression check.
- Before:
  - q11: × × ○. In runs 1 and 2, keyword_search "final assignment individual team", then "final assignment group team individual". No accepted blocks, answer_basis general_knowledge or mixed. It said the materials do not say, and guessed that such assignments are often individual. Run 3 searched again with 最終課題 and got ○.
  - q04: ○ ○ ○. vector_search found the Lecture 3 exercise slides and gave `git fetch ... tag lec03-start` and `git switch -c lec03 lec03-start`.
- After:
  - q11: ○ ○ ○. One keyword_search "final assignment individual team" was enough. The answer used the Lecture 6 material, where each student picks one project and works through it ("皆さん1件選んでいただいて…"), so it is individual work. In runs 1 and 2 the wording was 各自 / 各自が取り組む, which the regex missed, so I graded those two by hand.
  - q04: ○ ○ ○. Still the lec03-start commands from the Lecture 3 exercise slides, with no reset advice.
- Differences, including any lack of change:

| case | before (runs 1, 2, 3) | after (runs 1, 2, 3) |
|---|---|---|
| q07 | △ △ △ | ○ △ △ |
| q11 | × × ○ | ○ ○ ○ |
| q12 | × × × | △ △ △ |
| q19 | × ○ × | × ○ ○ |
| q09 | △ △ ○ | ○ ○ ○ |
| q04 (○ check) | ○ ○ ○ | ○ ○ ○ |

| all 26 | baseline 1 | baseline 2 | baseline 3 | hybrid 1 | hybrid 2 | hybrid 3 |
|---|---|---|---|---|---|---|
| ○ / △ / × | 16 / 7 / 3 | 17 / 7 / 2 | 18 / 5 / 3 | 21 / 4 / 1 | 20 / 6 / 0 | 20 / 6 / 0 |
| Elapsed seconds | 82.3 | 80.8 | 78.4 | 94.6 | 82.4 | 85.8 |
| Input tokens | 482,105 | 455,373 | 433,098 | 423,747 | 420,492 | 450,501 |
| Output tokens | 7,593 | 7,619 | 7,638 | 6,948 | 7,181 | 7,438 |
| Tool calls | 45 | 45 | 42 | 31 | 30 | 33 |

  - Averages: ○ went from 17.0 to 20.3, × from 2.7 to 0.3. The worst hybrid run (○20 ×0) is still better than the best baseline run (○18 ×2).
  - q12 now finds "opens end of January, deadline 1 March" in all three runs, but without the year or exact opening date, so △.
  - q19 was still × in hybrid run 1: it searched "Lecture 5 演習 第5回" and said it could not find a comparison, then answered from general knowledge. Runs 2 and 3 found both exercises.
  - Cost: tool calls fell from 44.0 to 31.3 on average, because one keyword_search now also brings the vector hits. Input tokens fell a little (456.9k to 431.6k). Time went up a little (80.5 s to 87.6 s), mostly from hybrid run 1 (94.6 s).
  - Side effects: no ○ case became ×. q15 still copies the space in `sqlite:/// .cache`, and q25/q26 stayed △.
  - Earlier change, for comparison: a prompt rule telling the model to search with Japanese keywords and then try vector_search (`prompt=c55b25920b22`, 2 runs) gave ○18 △7 ×1 and ○18 △6 ×2. It fixed q11 (×× to ○○) but q04, the ○ check, went ○○ to ○×: in run 2 it searched only 第3回 and answered from general knowledge with `git checkout .`, `git clean -fd` and `git reset --hard origin/main`, which throw away local work. q22 became × once because it searched 第2回 but the slide says 第二回. Tool calls went up to 56–60. The hybrid change did better on grades and had no regression on q04.
  - Language rule repeated at the end of the system prompt, after the Japanese scope line (`prompt=048fd48535b4`, 1 run): English answers stayed at 0/26, grades ○16 △6 ×4, 79.8 s, 444,483 input tokens. Not a fix.

## Homework

- Level — Advanced (Basic and Implementation are above).
- One change: one line added to `_ANSWER_RULES` in `packages/chat-core/src/quri_chat_core/infrastructure/pydantic_ai_engine.py`:

  > Keep answers concise: answer the question directly, keep lists short, and do not repeat the same point.

  `prompt=` changed from `761a034bdf7d` to `3e71332289fa`. Retrieval unchanged (`top_k` 5). Diff: `eval/concise.diff`.
- Hypothesis (Advanced): the answers are often long lists with repeated points, so asking for concise answers should cut output tokens and the generation time, without changing what is retrieved or increasing ×.
- Results (totals over 26 questions, `elapsed_s` and `usage` from the traces):

| | baseline 1 | baseline 2 | baseline 3 | concise 1 | concise 2 | concise 3 |
|---|---|---|---|---|---|---|
| ○ / △ / × | 16 / 7 / 3 | 17 / 7 / 2 | 18 / 5 / 3 | 18 / 6 / 2 | 19 / 4 / 3 | 17 / 6 / 3 |
| Elapsed seconds | 82.3 | 80.8 | 78.4 | 81.9 | 75.8 | 76.5 |
| Mean seconds per question | 3.17 | 3.11 | 3.02 | 3.15 | 2.92 | 2.94 |
| Input tokens | 482,105 | 455,373 | 433,098 | 490,065 | 481,473 | 458,614 |
| Output tokens | 7,593 | 7,619 | 7,638 | 6,787 | 6,916 | 6,389 |
| Tool calls | 45 | 45 | 42 | 48 | 45 | 44 |

  - Output tokens fell about 12% (7,617 to 6,697 on average). Elapsed time fell about 3% (80.5 s to 78.1 s), mean 3.10 s to 3.00 s.
  - Input tokens went up about 4% (456.9k to 476.7k), and tool calls from 44.0 to 45.7.
  - Quality: average ○ went from 17.0 to 18.0 and × stayed at 2.7. So × did not increase on average, but see the next point.
  - Correction: the saved grade for conc3 q11 was ○, but the answer says there is no explicit statement on individual or team work and tells me to check Omnicampus or Slack. The regex matched 個人作業 inside "個人作業かチーム作業か" in that sentence. I changed it to ×, so conc3 is ○17 △6 ×3, not ○18 △6 ×2.
  - Regression: q09 (live lecture time) was △ △ ○ before and △ × × after. In concise runs 2 and 3 it said the schedule is not in the materials and pointed to the Student Guide, and it dropped the 19:00–20:45 time.
  - In concise run 3, q20 came back empty on the first try (trace null, 4.98 s). I retried it once and the table uses the retry.
  - Earlier Advanced try, for comparison: `top_k` 5 to 3 (2 runs) cut input tokens about 21% (468.7k to 370.7k) but time went up about 23% (81.6 s to 100.4 s) because the model searched again more often, and q20 hit the tool-call limit twice. × stayed at 3. The concise rule is the better speed/cost trade-off of the two: it saves output tokens and a little time, where top_k=3 saved input tokens but cost time.

- Extra runs, one change each, for comparison:
  - Cheaper model `gemini-3.1-flash-lite` (2 runs): input tokens about halved (246.5k and 253.4k), but × went to 8 and 8. In run 2, q05 looped `<br>` up to 65,552 output tokens (126.6 s). Fails the "without increasing ×" condition.
  - Stronger language rule, added to `_LANGUAGE_RULE` (1 run, `prompt=f2a1246d8fbb`): English answers 0/26 to 1/26. Grades ○17 △7 ×2, 82.2 s, 428,538 input tokens.

- Grader spot-check: I ran an LLM judge (`gemini-3.5-flash-lite`, temperature 0) on baseline run 1 and hybrid run 1. It got the question, my reference answer and the answer, and graded content only. It agreed with my grades on 22/26 for the baseline and 23/26 for hybrid run 1. Disagreements: baseline q06 (mine ○, judge △), q18 (△ / ×), q25 (△ / ×), q26 (△ / ○); hybrid q12 (△ / ○), q20 (○ / △), q26 (△ / ○). Most are △ vs a neighbour, and the judge itself gave baseline ○16 △5 ×5 and hybrid ○22 △3 ×1, the same direction as my grades. Per-question judge grades: `eval/judge_grades.csv`.

- Observations and questions:
  - n=26 and one main grader. Differences of 1–2 ○ or × are within run-to-run noise, so I rely on three runs per condition.
  - The regex rubric needs a hand check: bold markers (`**個人**`) and paraphrases like 各自 broke the q11 pattern, and a restated question broke the not-found check.
  - The weakest part for English questions is the keyword retriever (unscored LIKE with OR). Letting keyword_search also return vector hits fixed most of category A without changing the prompt.
  - Category C (q15) comes from the PDF text, which has a space in `sqlite:/// .cache`. The model copies it as it is.
  - The index only has Lectures 1–8, so questions about Lecture 9 itself cannot be grounded.
  - After the runs I reverted all open-quri edits. The diffs are recorded above and in `eval/`.
  - Is answering in Japanese for English questions expected in this open-quri build, or does Quri add something like the user's locale?
  - For q25, should an exercise step count as a homework problem for the homework guard?
