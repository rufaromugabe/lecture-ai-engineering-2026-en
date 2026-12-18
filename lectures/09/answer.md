# Lecture 09 answers

I did the exercise and all three homework levels on open-quri, running locally. I wrote 26 English questions, sent each one in a new thread with scope `course: aie-2026`, and read the trace for every answer. I graded the baseline by hand, then used a small regex rubric (`eval/rubric.py`) that I checked against those hand grades, and I re-read by hand every answer whose grade changed between runs. The scripts are in `eval/ask.py` and `eval/run.py`. Per-question numbers are in `eval/per_question.csv` and totals per run are in `eval/runs_summary.csv`. None of these files contain answer text, course materials or the index.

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

Baseline: ○16 △7 ×3. A repeat run with no change gave ○17 △7 ×2 (q19 went from × to ○), so I count 1–2 flips per run as noise, and I ran each main condition twice.

- Likely source of the issue, in a few words: retrieval. `keyword_search` is SQL LIKE with OR over the query words, every hit gets score 1.0, and ties are ordered by rowid. English words only match the few bilingual Student Guide lines or stray numbers, and the model often stops after that search. In 18 of 26 baseline questions it only used keyword_search.
- Failure categories and counts (10 answers not ○):
  - A. Retrieval miss from English keyword queries: 4 (q07, q11, q12, q19)
  - B. Right chunk found, answer incomplete: 2 (q09, q24)
  - C. PDF text-extraction artifact copied into the answer: 1 (q15)
  - D. Topic drift: 1 (q18)
  - E. Homework guard applied to an exercise step: 1 (q25)
  - F. Confused two different quizzes: 1 (q26)
  - Not part of the ○△× grade: all 26 answers came back in Japanese even though all 26 questions were in English.

## Change and comparison

Implementation change. I picked category A because it has the most cases and all 3 × answers.

- Hypothesis: the problem is at the search stage, not in answer generation.
  - In the traces of the 4 cases the search queries were English ("final assignment individual team", "Lecture 3 5 3 5").
  - The returned blocks were off-topic, all with score 1.00.
  - 3 of the 4 only called keyword_search.
  - answer_basis was `general_knowledge` or the answer was vague.
  - The right blocks are in the index, so the model just never searched with words that match them.
- One change you made: one rule added to `_ANSWER_RULES` in `packages/chat-core/src/quri_chat_core/infrastructure/pydantic_ai_engine.py`, after the "always use it before answering" line:

  > The course materials are mostly in Japanese. When using keyword_search, use Japanese keywords (for example 第3回 for Lecture 3, 最終課題 for final assignment), and if the results do not answer the question, try vector_search before saying the materials do not cover it.

- Questions compared: I re-ran all 26 twice. Below are one failed case from category A (q11) and one case that was ○ before (q04), as the regression check.
- Before — `prompt=761a034bdf7d`:
  - q11: keyword_search "final assignment individual team", then "final assignment group team individual". No accepted blocks, answer_basis general_knowledge. It said the materials do not say, and guessed that such assignments are often individual.
  - q04: vector_search found the Lecture 3 exercise slides and gave `git fetch ... tag lec03-start` and `git switch -c lec03 lec03-start`. ○ in both baseline runs.
- After — `prompt=c55b25920b22`:
  - q11: keyword_search `最終課題 個人 チーム`. Answered "individual" with a citation to the final assignment overview. ○ in both runs.
  - q04: ○ in run 1 (searched 第3回 演習 clean branch 課題, then vector_search, cited the Lecture 3 exercise slides). × in run 2: it searched only 第3回 and 第3回 演習, the right block was not in the results, and it answered from general knowledge with `git checkout .`, `git clean -fd` and `git reset --hard origin/main`. That advice is risky: `git reset --hard` and `git clean -fd` throw away local work, and it is not what the course slides say.
- Differences, including any lack of change:

| case | before (run 1, run 2) | after (run 1, run 2) |
|---|---|---|
| q07 | △ △ | △ △ |
| q11 | × × | ○ ○ |
| q12 | × × | △ △ |
| q19 | × ○ | ○ ○ |
| q04 (○ check) | ○ ○ | ○ × |

  - q12 found "opens end of January, deadline 1 March" but without the year, so △. q19 compared the real Lecture 3 and Lecture 5 exercises.
  - All 26: before ○16/17 △7/7 ×3/2, after ○18/18 △7/6 ×1/2. Category A mostly fixed, and the × answers went down a bit.
  - Side effects: q22 became × once because it searched 第2回 but the slide title is 第二回, so LIKE missed it. q04 became × once as above. Tool calls went from 45 to 56–60, and mean time from 3.14 s to 3.48 s.
  - The "try vector_search" part was mostly ignored: 15–17 of 26 answers still used only keyword_search.

## Homework

- Level — Advanced (Basic and Implementation are above).
- One change: fewer retrieved chunks. `top_k` from 5 to 3 for both `SqliteKeywordRetriever` and `SqliteVectorRetriever` in `apps/demo-api/src/main.py`. Prompt unchanged (`761a034bdf7d`).

```diff
-            SqliteKeywordRetriever(_index_conn),
+            SqliteKeywordRetriever(_index_conn, top_k=3),
-            SqliteVectorRetriever(_index_conn, embedder),
+            SqliteVectorRetriever(_index_conn, embedder, top_k=3),
```

- Hypothesis (Advanced): most answers use only 1–2 blocks, so 3 chunks per search should keep the grades and cut input tokens, and fewer tokens should make answers a bit faster.
- Results (totals over 26 questions from `traces.jsonl`, `elapsed_s` and `usage`):

| | baseline run 1 | baseline run 2 | top_k=3 run 1 | top_k=3 run 2 |
|---|---|---|---|---|
| Questions | 26 | 26 | 26 | 26 |
| ○ / △ / × | 16 / 7 / 3 | 17 / 7 / 2 | 16 / 7 / 3 | 19 / 4 / 3 |
| Elapsed seconds | 82.3 | 80.8 | 104.5 | 96.3 |
| Input tokens | 482,105 | 455,373 | 380,578 | 360,916 |
| Output tokens | 7,593 | 7,619 | 8,062 | 7,648 |
| Tool calls | 45 | 45 | 50 | 49 |

  - Input tokens fell about 21% on average (468.7k to 370.7k). Output tokens stayed about the same.
  - Elapsed seconds went up about 23% (81.6 s to 100.4 s), median 2.80 s to 3.35 s. With fewer chunks per search the model searched again more often, and every extra tool call is another model round trip.
  - × stayed at 3 in both top_k=3 runs, against 3 and 2 before, so × did not clearly increase, but it did not go down either.
  - q10 was lost in run 1 because the line with the end of June 2027 date was not in the top 3.
  - q20 (three MCP servers, needs several blocks) hit the tool-call limit twice (`UsageLimitExceeded`, 7 calls > 6) and gave no answer. The third try worked, and the table counts that try.
  - So top_k=3 lowers cost but not time, and it is weaker on questions that need several blocks.

- Extra runs, one change each, for comparison:
  - Cheaper model `gemini-3.1-flash-lite` (2 runs): input tokens about halved (246.5k and 253.4k), but × went to 8 and 8. In run 2, q05 looped `<br>` up to 65,552 output tokens (126.6 s). Fails the "without increasing ×" condition. I re-read all 52 answers by hand because the rubric was tuned on 3.5-flash-lite answers.
  - Stronger language rule, added to `_LANGUAGE_RULE` (1 run, `prompt=f2a1246d8fbb`): English answers 0/26 to 1/26. Grades ○17 △7 ×2, 82.2 s, 428,538 input tokens.
  - Language rule repeated at the very end of the system prompt (1 run, `prompt=048fd48535b4`): in `_build_system_prompt` the Japanese scope line `現在の学習コンテキスト: コース『…』` is added after the language rule, so I repeated `_LANGUAGE_RULE` after that line, making it the last thing in the prompt. English answers stayed at 0/26. Grades ○16 △6 ×4 (q09 △ to ○, q10 ○ to ×, q19 ×; q07 gave 8 of 13 instead of 7 of 12 / 7 of 11). 79.8 s, 444,483 input / 7,299 output tokens. Moving the rule to the end did not fix the language, so the Japanese tool results seem to pull harder than the position of the rule.

- Observations and questions:
  - n=26 and one grader. Differences of 1–2 ○ or × are within run-to-run noise.
  - The weakest part for English questions is the keyword retriever (unscored LIKE with OR). Category A, the 第2回 / 第二回 miss and the top_k side effects all come back to it. Scoring the keyword hits, or always running vector search as well, looks like the real fix, but that is more than one change.
  - Category C (q15) comes from the PDF text, which has a space in `sqlite:/// .cache`. The model copies it as it is.
  - The index only has Lectures 1–8, so questions about Lecture 9 itself cannot be grounded.
  - After the runs I reverted all open-quri edits. The diffs are recorded above and in the notes.
  - Is answering in Japanese for English questions expected in this open-quri build, or does Quri add something like the user's locale?
  - For q25, should an exercise step count as a homework problem for the homework guard?
