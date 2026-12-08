# Lecture 08 answers

I ran everything on my own Linux machine with `uv` instead of Codespaces (same commands, MLflow on a local SQLite store). Runs are named as below so they can be found in experiment `lec08-gate`.

## Exercise

- STEP 1–3 decisions (pass / fail): STEP 1 pass (on the 2nd try, see notes), STEP 2 fail (exit 1), STEP 3 pass (exit 0).

| run | instructions_sha | pass_rate | citation_rate | req/question | latency mean / median / max (s) | input / output tokens |
|---|---|---|---|---|---|---|
| step1-reference | 28311a20723b | 0.67 | 0.67 | 2.33 | 2.16 / 2.14 / 2.67 | 10152 / 601 |
| step1-reference-2 | 28311a20723b | 1.00 | 1.00 | 2.33 | 2.32 / 2.06 / 3.28 | 10018 / 644 |
| no-citations (STEP 2) | 189ff346c6ad | 0.00 | 0.00 | 2.33 | 2.03 / 1.85 / 2.62 | 9682 / 543 |
| restored (STEP 3) | 28311a20723b | 1.00 | 1.00 | 2.33 | 2.17 / 1.96 / 2.97 | 9992 / 693 |

All runs: model and model_version `gemini-3.5-flash-lite`, tools_sha `e67806e80b63`, index_sha `2cb6cb94c02c`, eval_set_sha `842df824d9ab`. Stage 0 said "Changed since baseline: none" for STEP 1/3 and "Instructions" for STEP 2. `pytest -q` passed (30 passed) with the line removed.

- Why STEP 2 failed, based on the runs and traces: the only fingerprint value that changed was `instructions_sha` (28311a20723b → 189ff346c6ad). All 3 cases still called `search_materials`, had no search error and got pages back (e.g. lec02 retrieved (2,51), (2,52), (2,54), (2,60), (2,61)), and requests per question stayed 2.33. But none of the answers had a lecture + page citation, so Citation and Expected lecture failed on all 3. The answers just said "According to Lecture 02, ...". So retrieval was fine and the failure is in answer generation. The unit tests can't see this because they use a fixed fake model.
- Trace check: in the `restored` run, the lec02 trace is `Agent.run_sync → Agent.run → GoogleModel.request → search_materials → GoogleModel.request`. The `search_materials` span (query "LoRA freeze train Lecture 02") returned 5 hits with `lecture`, `page` and `citation`, e.g. `lec02-main-p052`, lecture 2, page 52, citation `Lecture 2 · Japanese source p.52 · corresponding translated PDF p.75`.
- Notes or questions: my first STEP 1 run failed lec02. The model wrote "(slide 52)" and "(Lecture 2, pp. 51–52)". That is a real citation, but the CITATION regex only took `p`/`page`, not `pp.`, so the gate blocked a correct answer. I fixed this in the Implementation part (see below). Replaying that stored answer through the new code, it passes.

## Homework

- Level (Basic / Implementation / Advanced): Advanced. I also did Basic and Implementation.

### Basic: fallback model

`AIE_MODEL=gemini-3.1-flash-lite ... --repeat 3 --name backup-model`. Stage 0 showed "Changed since baseline: Model" only. To keep the comparison fair (9 vs 9 questions) I also ran the main model with `--repeat 3` (`main-model-x3`), and ran the backup twice to see if its misses repeat (`backup-model-2`).

| run | model_version | pass_rate | citation_rate | req/q | searches/q | latency mean / median / max (s) | input / output tokens | est. cost (USD) |
|---|---|---|---|---|---|---|---|---|
| step1-reference-2 (n=3) | gemini-3.5-flash-lite | 1.00 | 1.00 | 2.33 | 1.33 | 2.32 / 2.06 / 3.28 | 10018 / 644 | 0.0046 |
| main-model-x3 (n=9) | gemini-3.5-flash-lite | 1.00 ± 0.00 | 1.00 ± 0.00 | 2.33 | 1.33 | 2.09 / 1.77 / 3.31 | 29524 / 2199 | 0.0144 |
| backup-model (n=9) | gemini-3.1-flash-lite | 0.78 ± 0.38 | 0.78 ± 0.38 | 2.00 | 1.00 | 2.03 / 2.08 / 2.52 | 19751 / 1919 | 0.0078 |
| backup-model-2 (n=9) | gemini-3.1-flash-lite | 0.78 ± 0.38 | 0.78 ± 0.38 | 2.00 | 1.00 | 2.22 / 2.05 / 3.98 | 19886 / 2008 | 0.0080 |

(± is the std across the 3 rounds.)

What I see:
- Speed is about the same. Mean and median are within ~0.3 s. The max is where single slow calls show up (3.98 s in backup-model-2 pulls its mean up while the median stays at 2.05), so I look at the median more than the mean.
- The backup is cheaper: ~33% fewer input tokens and about half the estimated cost. That's mostly because it does 1 search per question. On lec03 the main model searches twice (3 requests), the backup searches only once.
- Quality is the problem. Both backup runs failed 2 of 9, in both cases lec02 and lec03. It did search and it did mention pages, but in loose forms the gate can't check: "page 52 of the Lecture 2 materials", "(pages 20)", "Source: Lecture 2, "LoRA and QLoRA..." (p. 52)". Search errors were 0 for both models.

Decision: not OK as a drop-in fallback with the current instructions. 4/18 answers had no checkable citation, and the citation rule is the point of this gate. I'd only use it as an emergency fallback (main model rate limited or down) after tightening the citation format in the instructions for it and re-running the gate with `--repeat 3` until it gets 1.00. Cost and latency are not the issue.

### Implementation: `cited_pages_retrieved`

Changes in `app/gate.py`:
- New `cited_pages(answer)` returns every (lecture, page) cited. It starts from each `CITATION` match and then keeps reading lists right after it: `p.51, p.52`, `p.51 and 52`, `; p.53`, and short ranges `p.51–53` (only expanded up to 10 pages, so a page range or year can't add 80 fake pages).
- `check_answer` adds `cited_pages_retrieved = bool(pages) and pages <= retrieved`. Every cited page has to be in the (lecture, displayed page) pairs that search returned. No citation means False. Registered as "Cited pages retrieved" in `CHECK_NAMES`.
- `CITATION` now also takes `pp.` and `pages` (the STEP 1 false fail above).
- `retrieved` is unchanged: it already uses the displayed page from the hit's primary `citation`. For `Lecture 2 · Japanese source p.52 · corresponding translated PDF p.75` only p.52 counts, and the linked translated page isn't read as a second citation.

Checks:
- The two given examples: p.52 → `cited_pages_retrieved: True`, p.99 → `False` (other 4 rules True in both).
- 4 new tests in `tests/test_gate.py`: the 2 examples; lists, `pp.` ranges, `and`, two lectures in one answer, linked translation, a long range not expanded, page with no lecture; one invented page in a list fails, right page with the wrong lecture fails, no citation fails; and through `run_case` with a fake model, where search returns canonical page 52 shown as `translated PDF p.75`: citing p.75 passes, citing the internal p.52 fails.
- `pytest -q`: 34 passed (30 old + 4 new).
- Full gate `--name new-rule`: pass, 1.00, all 5 rules ✓ on all 3 cases. `--repeat 3 --name new-rule-x3`: 9/9 pass, 1.00 ± 0.00.
- I also replayed all 42 stored answers from my MLflow runs through the new `check_answer`. No answer cited a page that wasn't retrieved, so the new rule added no false fails, and the `pp.` fix turned the one wrong STEP 1 fail into a pass.

### Advanced: gate in GitHub Actions

- Workflow: copied `lectures/08/gate.yml` to `.github/workflows/gate.yml` on `lec08`. The Actions secret `GEMINI_API_KEY` is set on my fork (separate from my local key, not in any file).
- Trial (same line removed as STEP 2, on `lec08-gate-test`, trial PR #10 into `lec08`, closed without merging):
  - line removed: [failed](https://github.com/rufaromugabe/lecture-ai-engineering-2026-en/actions/runs/48029570738/job/147350783084). Stage 0 passed (34 tests, "Changed since baseline: Instructions"), stage 1 failed 3/3, exit 1.
  - after `git revert`: [passed](https://github.com/rufaromugabe/lecture-ai-engineering-2026-en/actions/runs/48029741933/job/147351380827). 3/3 cases passed all 5 rules on the first try.
- The gate also ran on PR #9 (lec08 → main) and [passed](https://github.com/rufaromugabe/lecture-ai-engineering-2026-en/actions/runs/48029532486/job/147350655577), 3/3.

Failing log excerpt (stage 1, line removed):
```
[config] model gemini-3.5-flash-lite / instructions 189ff346c6ad / ...
  lec01-5steps   Citation ✗  Search ✓  No search error ✓  Expected lecture ✗  Cited pages retrieved ✗  → fail
  lec02-lora     Citation ✗  Search ✓  No search error ✓  Expected lecture ✗  Cited pages retrieved ✗  → fail
  lec03-loop     Citation ✗  Search ✓  No search error ✓  Expected lecture ✗  Cited pages retrieved ✗  → fail
[decision] 3 regression cases failed. The gate stopped this change.
```

Locally, before CI was set up, I ran the same workflow steps on a clean clone:
- line removed: same result, stage 0 passed, stage 1 failed 3/3.
- after `git revert`: the first try failed lec03 (main model answered without a citation once), the retry passed 3/3.

Failure and recovery: the PR passes every unit test, so without the gate it would look safe. Stage 1 is what catches it, because it calls the real model and checks the answers. The revert restores `instructions_sha` 28311a20723b and the check goes green again.

The flaky lec03 fail after the revert matters for CI. With n=3 and one try per case, a good PR can go red now and then (I saw 1 real miss in 39 main-model answers across all my runs). In a real repo I'd retry only the failed case once, or run `--repeat 3` and require pass_rate ≥ a threshold, instead of trusting a single run.

Protecting the gate itself: someone could also "pass" by editing the rules, the regression cases or the workflow. So:
- I added `.github/CODEOWNERS` making me owner of `/app/gate.py`, `/tests/test_gate.py`, `/data/eval/`, `/.github/workflows/` and CODEOWNERS itself.
- Branch protection (ruleset) I'd turn on for `main`: require a pull request, at least 1 approval, require review from Code Owners, dismiss stale approvals on new commits, require the `Quality gate / gate` status check to pass and the branch to be up to date, block force pushes and deletion, and include administrators. CODEOWNERS only blocks anything when "require review from Code Owners" is on. I didn't change the fork's actual settings.
- Also: `pull_request` from other forks doesn't get the secret, so outside PRs only run stage 0. Don't switch to `pull_request_target` to "fix" that, because it would run untrusted code with the key.

- Notes or questions:
  - Limits: n is small (3 or 9 per run), and pass rates swing between runs (the restored code gave 1.00 in most runs but 0.67 once in the local CI dry run). The rules only check the citation format and that the pages were retrieved. A cited page can still not support the sentence, and they don't judge meaning (that's the Lecture 04 judge).
  - The regex only knows the "Lecture N ... p.N" shape. Correct but loose wording like "page 52 of the Lecture 2 materials" still fails, which is what hurt the backup model.
