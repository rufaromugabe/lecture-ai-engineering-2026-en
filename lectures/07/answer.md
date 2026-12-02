# Lecture 07 answers

Account IDs, emails, the CloudFront domain, the API ID and the Cognito pool ID are masked everywhere below (`<ACCOUNT_ID>`, `<EMAIL>`, `<CF_DOMAIN>`, `<API_ID>`). Times in logs are UTC; my local time is UTC+2. Everything ran on 2 Dec 2026 from a Linux box (not Codespaces) with Terraform 1.17.3, AWS CLI v2 and Node 24, region us-east-1.

## Summary

- Deployed simplechat (36 resources) with Terraform. Only the page is public; the API returns 401 without a Cognito token; sign-up is off.
- Real tokens: 11 in / 199 out for one-off questions, but chat input grows ~527 tokens a turn and 4/5 turns were cut at 512. Monthly estimate: about $1.3–5.5 at 20,000 calls, mostly Bedrock.
- Implementation: a 150-word system prompt cut turn-5 input 2120 → 378 tokens and stopped truncation, at the cost of detail. Rolled back to the exact original hash.
- Advanced 1: Gemini via a Secrets Manager key (never in Terraform or state). Two real failures (silent MAX_TOKENS, then a 400 from the 4000-char history check) were fixed. About 10× Nova Lite's cost. Restored.
- Advanced 2: canary to Nova Micro (26/4), switch, rollback in 13.3 s, drift reconciled. 2-2 with an agent and 3 approvals: Green (system prompt) passed all criteria (10/30 samples, 0 errors, 0.65× latency, 45% output) and is live. Everything destroyed afterwards, including the secret.

## Files

- Screenshots (email masked, no URL bar): [01 sign-in page before login](screenshots/01-public-url-before-login.png), [02 signed-in answer](screenshots/02-signed-in-answer.png), [03 Implementation answer](screenshots/03-impl-after-system-prompt.png), [04 Gemini answer](screenshots/04-adv1-gemini-ui.png), [05 Bedrock restored](screenshots/05-adv1-restored-bedrock.png), [06 Green live after 2-2](screenshots/06-a2-2-2-green-live.png)
- Diffs that were rolled back: [impl.diff](impl.diff) (system prompt), [adv1-gemini.diff](adv1-gemini.diff) (Gemini + Secrets Manager, with both fixes)
- Code left in the branch = Advanced 2 final state: `publish = true`, `lambda_alias.tf`, alias variables/output, API Gateway → alias, and the Green system prompt in `index.py`

## Exercise

STEP 1: my own Bedrock returned `ThrottlingException: Too many tokens per day` on the test call, so Lambda uses the course's shared Bedrock role (see `Switching` below).

- STEP 3 final plan line: `Plan: 36 to add, 0 to change, 0 to destroy.`
- STEP 3 block (redacted with the STEP 3 sed command):

```text
  # aws_lambda_function.chat will be created
  + resource "aws_lambda_function" "chat" {
      + architectures                  = (known after apply)
      + arn                            = (known after apply)
      + code_sha256                    = (known after apply)
      + filename                       = "./.build/chat_lambda.zip"
      + function_name                  = "simplechat-chat"
      + handler                        = "index.lambda_handler"
      + id                             = (known after apply)
      + invoke_arn                     = (known after apply)
      + last_modified                  = (known after apply)
      + memory_size                    = 128
      + package_type                   = "Zip"
      + publish                        = false
      + qualified_arn                  = (known after apply)
      + qualified_invoke_arn           = (known after apply)
      + region                         = "us-east-1"
      + reserved_concurrent_executions = -1
      + response_streaming_invoke_arn  = (known after apply)
      + role                           = (known after apply)
      + runtime                        = "python3.14"
      + signing_job_arn                = (known after apply)
      + signing_profile_version_arn    = (known after apply)
      + skip_destroy                   = false
      + source_code_hash               = "brxEawySDbKyPxuBaYHMWxOTTst568fAsfmeVyulcu0="
      + source_code_size               = (known after apply)
      + tags_all                       = {
          + "Environment" = "Dev"
          + "ManagedBy"   = "Terraform"
          + "Project"     = "simplechat"
        }
      + timeout                        = 30
      + version                        = (known after apply)

      + environment {
          + variables = {
              + "MODEL_ID"                = "us.amazon.nova-lite-v1:0"
              + "SHARED_BEDROCK_ROLE_ARN" = "arn:aws:iam::<ACCOUNT_ID>:role/simplechat-shared-bedrock"
            }
        }

      + ephemeral_storage (known after apply)

      + logging_config (known after apply)

      + tracing_config (known after apply)
    }
```

Checked the plan: `simplechat-chat`, runtime `python3.14`, `MODEL_ID = us.amazon.nova-lite-v1:0`, `SHARED_BEDROCK_ROLE_ARN` set, timeout 30. `aws_iam_role_policy.chat_lambda_bedrock` allows `bedrock:InvokeModel`, `bedrock:InvokeModelWithResponseStream` (on `*`) and `sts:AssumeRole` on the shared role only. No deletes or replacements.

- STEP 4 final apply line: `Apply complete! Resources: 36 added, 0 changed, 0 destroyed.` (3 min 5 s, mostly CloudFront)
- STEP 4 `cloudfront_distribution_id`: `E32DAUCUTM4BNK`
- STEP 5 unauthenticated API result (first curl line): `HTTP/2 401` (`x-amzn-errortype: UnauthorizedException`, body `{"message":"Unauthorized"}`)
- STEP 5 Lambda logs (exercise filter, plus `?Switching`):

```text
2026-12-02T17:38:45 Using model: us.amazon.nova-lite-v1:0
2026-12-02T17:38:48 Switching to the shared Bedrock role (temporary, for lecture 7): arn:aws:iam::<ACCOUNT_ID>:role/simplechat-shared-bedrock
2026-12-02T17:38:49 Bedrock response: {"output": {"message": {"content": [{"text": "Amazon CloudFront is a fast content delivery network (CDN) service that securely delivers data, videos, applications, and APIs to customers globally with low latency and high transfer speeds. It works by distributing content across a network of edge locations to ensure efficient and reliable content delivery to end-users."}], "role": "assistant"}}, "stopReason": "end_turn", "usage": {"inputTokens": 11, "outputTokens": 60, "totalTokens": 71, "cacheReadInputTokenCount": 0, "cacheWriteInputTokenCount": 0}}
2026-12-02T17:38:49 REPORT RequestId: d3b223af-60bc-470a-8972-5103a9e00dc4	Duration: 6260.06 ms	Billed Duration: 6634 ms	Memory Size: 128 MB	Max Memory Used: 92 MB	Init Duration: 373.25 ms
```

The 401 curl was at 17:38:34 UTC; the first Lambda `START` is 17:38:43 (the signed-in call). The authorizer rejected the 401; Lambda never ran.

- Observations and questions
  - First call 6.26 s cold. About 3 s of that is the throttled retry on my account before the shared-role switch (17:38:45 → 17:38:48). Warm calls after that were 0.5–2.6 s.
  - Lambda logs the full user message and request payload. Fine for class; for real users that is chat content in CloudWatch for 7 days.
  - Bedrock permission is `Resource = "*"`. It could be narrowed to the Nova inference profile ARNs.

## Homework

- Progress: Basic, Implementation, Advanced 1, Advanced 2 (2-1 and 2-2) all done. Cleanup done.
- Work performed: deployed, signed in through the real UI, tested the access rules, measured tokens and latency for 15 calls, estimated monthly cost, made one change (system prompt), compared, rolled back. Switched the LLM to Gemini with the key in Secrets Manager, hit two real failures, fixed them, restored Bedrock. Added a `live` alias, ran a 10% canary to Nova Micro, switched, rolled back (timed), and made and reconciled drift. 2-2 repeated the canary and switch with an agent under three approvals.

### Basic results

**Operation (from logs).** 17:38:49 UTC, model `us.amazon.nova-lite-v1:0`, `inputTokens 11 / outputTokens 60`, `stopReason end_turn`, `Duration 6260 ms` (cold, `Init Duration 373 ms`), 92 of 128 MB.

15 more signed-in API calls (10 one-off + one 5-turn chat), numbers from logs:

| Set | Calls | Mean input tok | Mean output tok | Mean Lambda ms (median) | Client round trip |
|---|---|---|---|---|---|
| Single questions | 10 | 11.0 | 198.5 | 1544 (1462) | 0.55–2.66 s |
| 5-turn conversation | 5 | 1067.6 (18 → 541 → 1066 → 1593 → 2120) | 435.6 | 3246 (3325) | 2.15–4.31 s |

Input grows ~527 tokens a turn because the whole history is resent. 4 of 5 turns stopped on `max_tokens` (512) mid-sentence (turn 1 ends "Travel Pillow and Eye Mask – For comfort during"). The user sees no warning.

**Who can access what (tested):**

| Who / what | Result | Evidence |
|---|---|---|
| Anyone opens the CloudFront URL | Sees the sign-in page (HTML, JS, CSS, `config.js`) | `200 text/html`; screenshot 01 |
| `config.js` | Public. Contains the API URL, pool ID and client ID | Not secrets, but anyone can find the API endpoint |
| S3 bucket directly | Blocked | `403` (only CloudFront through OAC can read) |
| API with no token | Blocked at API Gateway | `401 Unauthorized`, no Lambda log |
| API with a fake JWT | Blocked | `401 {"message":"Unauthorized"}` |
| API OPTIONS (CORS preflight) | Open, no auth | `204`, mock integration, no Lambda |
| Self sign-up | Not possible | `NotAuthorizedException: SignUp is not permitted for this user pool` |
| Signed-in user in `allowed_emails` | Can chat | `200` + answer; screenshot 02 |

Only the static page is public. Calling the model needs a Cognito ID token, and only users Terraform created from `allowed_emails` can get one. Anyone with a valid token can spend my Bedrock tokens. There is no per-user rate limit, only the 4000-character message cap and the 20-message history cap in the code.

**Architecture (`terraform state list`, 36 managed + 8 data sources):**

| Role | Resources |
|---|---|
| CDN | `aws_cloudfront_distribution.website`, `aws_cloudfront_origin_access_control.website` |
| Static files | `aws_s3_bucket.website` + `_policy`, `_public_access_block`, `_cors_configuration`, `aws_s3_object.index_html`, `.config_js`, `.frontend["assets/…css"]`, `.frontend["assets/…js"]` |
| Sign-in | `aws_cognito_user_pool.chatbot`, `aws_cognito_user_pool_client.chatbot`, `aws_cognito_user.allowed[0]` |
| API entry | `aws_api_gateway_rest_api.chatbot`, `_resource.chat`, `_method.chat_post`, `_integration.chat_post`, `_authorizer.cognito`, `_deployment.chatbot`, `_stage.prod`, OPTIONS method/integration/responses ×2 each, `_gateway_response.cors` ×2 |
| Request handling | `aws_lambda_function.chat`, `aws_lambda_permission.api_gateway`, `aws_iam_role.chat_lambda`, `aws_iam_role_policy_attachment.chat_lambda_basic` |
| Answers (Bedrock) | `aws_iam_role_policy.chat_lambda_bedrock` + `MODEL_ID` env on the function (Bedrock itself is not a resource) |
| Logs | `aws_cloudwatch_log_group.chat_lambda` (7-day retention) |

**Monthly estimate** (100 users × 10 questions × 20 days = 20,000 calls, `terraform output model_id` = Nova Lite, us-east-1 on-demand $0.06 / 1M input, $0.24 / 1M output, checked 2 Dec 2026):

| Usage pattern (tokens from my logs) | Per call | Per month |
|---|---|---|
| One-off questions (11 in / 198.5 out) | $0.0000483 | **$0.97** |
| 5-turn chats (1067.6 in / 435.6 out) | $0.0001686 | **$3.37** |
| 10-turn chats (projected, ~2390 in / ~460 out) | $0.0002538 | **$5.08** |

Other services for the same 20,000 calls, before free tier: API Gateway REST $0.07 ($3.50/M); Lambda $0.004 requests + about $0.07–0.14 compute (128 MB × 1.5–3.2 s); CloudFront about $0.05 (2,000 page loads × ~250 KB gzip = 0.5 GB); CloudWatch Logs about $0.04 (~3.7 KB/call → ~75 MB); Cognito $0 (100 MAU is under the free 10,000); S3 under $0.01. **Total roughly $1.3 (one-off questions) to $5.5 (long chats) per month.** The model is the biggest line, and conversation length matters more than user count because history grows every turn.

- Where I used AI: an AI agent (Grok Bot) ran the commands and drafted this file. In 2-2 it worked under my approvals. What I checked myself: plan counts and the Lambda block, that nothing is replaced, 401 vs 200, log times vs request times, and screenshots for leaks.
- Observations and questions: Is there a way to put a per-user quota in front of Bedrock without an API-key usage plan (which would put a key in the frontend)?

### Implementation

- **Change and reason.** Basic showed 4/5 conversation turns cut at 512 tokens, plus history growing by ~527 tokens per turn. One change in `simplechat/lambda/index.py`: add a system prompt `"Answer in at most 150 words. Use short bullet points for lists."` (`"system"` field of the Nova request). Expected: no truncation, and less history to resend, so cheaper.
- **Plan differences.** `Plan: 0 to add, 1 to change, 0 to destroy.` The only change is `aws_lambda_function.chat` in place: `~ source_code_hash = "brxEaw…u0=" -> "mNGCYk…Fm0="`. No bucket or distribution change.
- **Before/after, same questions** (before = Basic run, after = 17:42 UTC run, from logs):

| Question | Before in/out tok, stop | After in/out tok, stop |
|---|---|---|
| list vs tuple | 13 / 360 end_turn | 30 / 118 end_turn |
| bytes in a kilobyte | 16 / 426 end_turn | 33 / 179 end_turn |
| HTTP 401 | 10 / 367 end_turn | 27 / 93 end_turn |
| Trip chat, turns 1–5 input | 18, 541, 1066, 1593, 2120 | 35, 152, 208, 311, 378 |
| Trip chat, turns 1–5 output | 512, 512, 512, 512, 130 (4× **max_tokens**) | 107, 44, 89, 53, 67 (all end_turn) |
| Trip chat mean Lambda duration | 3246 ms | 1011 ms |

Cost per conversation turn went from $0.000169 to $0.000030 (about 5.6× cheaper). The system prompt adds about 17 input tokens per call, which is nothing next to the history saving. The answers kept the key facts (mutable vs immutable, 1000 vs 1024 bytes, 401 = authentication) but lost the detail and examples. For a study helper that may be too short; 250 words might be the better setting. The first call after deploy was a cold start again (5.8 s, including the throttle → shared-role switch). Screenshot 03 shows the shorter answer in the UI.

- **Rollback.** `git diff` → `git restore simplechat/lambda/index.py`, then plan: `Plan: 0 to add, 1 to change, 0 to destroy.` with `source_code_hash "mNGCYk…" -> "brxEaw…"` (exactly the original hash). Apply: `Apply complete! Resources: 0 added, 1 changed, 0 destroyed.` A follow-up `terraform plan -detailed-exitcode` returned 0 (No changes), and the 401 question gave a long answer again.

### Advanced 1

- **Provider and model.** Google Gemini API, `gemini-3.5-flash-lite` (`modelVersion` in the response is the same), paid tier.
- **API details.** `POST https://generativelanguage.googleapis.com/v1beta/models/gemini-3.5-flash-lite:generateContent`, auth with the `x-goog-api-key` header (Bedrock uses the Lambda IAM role and SigV4 instead). Request: `contents[{role, parts[{text}]}]` + `generationConfig{maxOutputTokens, temperature, topP}`. Response: text at `candidates[0].content.parts[].text`, stop reason at `candidates[0].finishReason`, tokens at `usageMetadata.promptTokenCount / candidatesTokenCount`. In `index.py` I added `invoke_gemini()`, which converts only when sending (`assistant` → `model`, `content` → `parts`, `maxTokens` → `maxOutputTokens`) and keeps the frontend contract (`message`, `conversationHistory`, `response`) unchanged. It uses `urllib.request`, so no new package. The timeout is 25 s, under API Gateway's 29 s. The model is chosen with `model_id = "gemini-3.5-flash-lite"` in tfvars, and the code takes the Gemini path when `MODEL_ID` starts with `gemini`.
- **Minimal request first** (from the box, same Momotaro prompt as problem.md): HTTP 200 in 0.97 s, `finishReason STOP`, `promptTokenCount 13 / candidatesTokenCount 97`.
- **How the key was provided.** Created by hand with `aws secretsmanager create-secret --name simplechat/gemini-api-key --secret-string file://<tmp file, umask 077, shredded right after>`. It was never in Terraform variables, code, Git or logs. `lambda.tf` reads only metadata with `data "aws_secretsmanager_secret" "gemini"` and passes its ARN as `GEMINI_SECRET_ARN`. A separate `aws_iam_role_policy.chat_lambda_gemini_secret` allows `secretsmanager:GetSecretValue` on that one ARN only. `index.py` reads the value once per warm instance and caches it. Plan: `Plan: 1 to add, 1 to change, 0 to destroy.` (the new policy; Lambda in place with `MODEL_ID` → gemini, `+ GEMINI_SECRET_ARN`, new `source_code_hash`). After apply I grepped `terraform state pull` for the key: not there.
- **Observed failure 1: silent truncation.** The first Gemini run (same 8 questions as Implementation, 20:44 UTC) returned HTTP 200 every time, but 5 of 8 logs showed `"finishReason": "MAX_TOKENS"` with `candidatesTokenCount 508` (limit 512). The text ended mid-sentence, for example "…You can rent heavy yellow raincoats at the entrance to the". The cause was the Bedrock config: `maxTokens 512` was copied straight to `maxOutputTokens`. Gemini writes longer markdown answers than Nova for the same question (mean 415 output tokens, 4 of 5 chat turns hit the limit). Nothing errors, so only the logs show it. Fix: Gemini gets `maxOutputTokens 1024`, and if `finishReason != STOP` the Lambda logs `WARNING: Gemini finishReason …` and adds a visible line to the answer: "[Answer cut off at the length limit. Ask me to continue.]". Plan `0 / 1 / 0` (code hash only).
- **Observed failure 2, caused by fix 1.** Rerun at 20:46 UTC: the first 4 calls were fine, then every follow-up in the chat got **HTTP 400** `conversationHistory has an invalid message` in 0.06 s (log: `Bad request: conversationHistory has an invalid message`). Turn 1's answer was now 4,065 characters. `parse_request()` rejects any history entry over `MAX_MESSAGE_CHARS = 4000`, so the model's own answer, sent back as history, broke every later turn. In the UI the chat would be stuck until "Clear conversation". Fix: history entries get their own limit, `MAX_HISTORY_CHARS = 8000` (the user's new message is still capped at 4000). The trade-off is a higher worst-case input per call (20 × 8000 chars). Plan `0 / 1 / 0`.
- **Results after both fixes** (20:47 UTC, same 8 questions, from the logs): 8/8 HTTP 200, 7 `STOP` + 1 `MAX_TOKENS` at 1020 tokens (the packing list, now flagged to the user), all 5 chat turns work, warm median 1913 ms (Nova Lite on the same set: 2641 ms), one cold start of 4453 ms (`Init Duration 346 ms`).

| Same 8 questions | Mean in / out tokens | Truncated | Warm median | Per call | 20k calls/month |
|---|---|---|---|---|---|
| Nova Lite (Basic run) | 672 / 416 | 4 of 8 (`max_tokens`) | 2641 ms | $0.00014 | $2.81 |
| Gemini, 512 limit | 642 / 415 | 5 of 8 (`MAX_TOKENS`) | 1810 ms | $0.00123 | $24.61 |
| Gemini, 1024 limit (fixed) | 945 / 524 | 1 of 8 (flagged) | 1913 ms | $0.00159 | $31.89 |

Prices: Gemini 3.5 Flash-Lite paid tier $0.30 / 1M input, $2.50 / 1M output; Nova Lite $0.06 / $0.24. Gemini was faster here, but about 10× the price per call. That is mostly the output price (10.4×), which longer answers make worse. Other allowed users would spend my Gemini quota too.

- **Restoration before Advanced 2.** I kept the Gemini diff (`adv1.diff`), then ran `git restore` on `index.py`, `lambda.tf`, `variables.tf` and set `model_id = "us.amazon.nova-lite-v1:0"` back by hand. Plan: `Plan: 0 to add, 1 to change, 1 to destroy.` The destroy is `aws_iam_role_policy.chat_lambda_gemini_secret`. The change is the Lambda: `MODEL_ID` back to Nova Lite, `- GEMINI_SECRET_ARN`, and `source_code_hash` back to the original `brxEaw…u0=`. Apply: `Apply complete! Resources: 0 added, 1 changed, 1 destroyed.` A follow-up plan showed `No changes`. The browser answer came back and the log shows `Using model: us.amazon.nova-lite-v1:0` (20:49:08 UTC, with the shared-role `Switching` line after the cold start). The secret itself stays until final cleanup.

### Advanced 2

Start check: `git status` showed no edits under `simplechat/`, `model_id` was Nova Lite, and `terraform plan` said `No changes`.

**2-1 (done by hand)**

- **Alias set-up.** `publish = true`, `lambda_alias.tf` as given, the 2 variables and the output, the integration `uri` → `aws_lambda_alias.live.invoke_arn`, and `qualifier = aws_lambda_alias.live.name` on the permission. Plan: `Plan: 3 to add, 3 to change, 2 to destroy.` (as expected; the replacements are `aws_lambda_permission.api_gateway` (`qualifier` forces it) and `aws_api_gateway_deployment.chatbot`; bucket and distribution untouched). Apply `3 added, 3 changed, 2 destroyed`, `chat_lambda_latest_version = "1"`. The first two API calls straight after apply returned **500 in 0.07 s with no Lambda log** (the new permission was not live yet). The call 26 s later returned 200, and its log shows `START … Version: 1`.
- **Criteria set before Green** (written to a file at 20:51:35 UTC, before the Green apply): (1) zero errors on Green; (2) Green warm median `REPORT Duration` ≤ 2× Blue, cold starts excluded; (3) answers complete and relevant: `stopReason end_turn`, plus one factual probe (HTTP 401) answered correctly; (4) `Using model` is Nova Micro on every Green call and Nova Lite on every Blue call. I need at least 3 Green samples. With fewer, I run another 30-call batch (max 3 batches), and if there are still fewer than 3, I don't switch.
- **Green change.** Only `model_id = "us.amazon.nova-micro-v1:0"`, `stable_version = "1"`, `canary_weight = 0.1`. Plan: `Plan: 0 to add, 2 to change, 0 to destroy.` (Lambda `MODEL_ID` in place → publishes version 2; alias gets `routing_config`). After apply the alias was `FunctionVersion 1` + `AdditionalVersionWeights {"2": 0.1}`.
- **Canary counts and differences** (30 × `aws lambda invoke …:live`, plus one direct probe per version, from logs by log-stream version):

| Version | Calls via alias | Model in log | Errors | stopReason | Warm median / max (ms) | Mean output tokens |
|---|---|---|---|---|---|---|
| 1 (Blue, Nova Lite) | 26 | nova-lite | 0 | end_turn ×27 | 790 / 2051 | 68.9 |
| 2 (Green, Nova Micro) | 4 | nova-micro | 0 | end_turn ×5 | 486 / 516 | 30.6 |

Green's first call was a cold start (6437 ms incl. `Init Duration 333 ms` and the shared-role switch), so it is excluded from latency as planned. 4 Green samples is ≥ 3, so one batch was enough. Probe "What does HTTP status 401 mean?": Blue "means 'Unauthorized,' indicating that the client must authenticate…"; Green "the client's request lacks valid authentication credentials…". Both are correct. Micro gives shorter greetings (31 vs 69 tokens).
- **Decision: switch.** All 4 criteria passed. Green latency was 0.6× Blue (limit 2×), and Micro is about 42% cheaper per token. Plan for the switch (`stable_version = "2"`, `canary_weight = 0`): `Plan: 0 to add, 1 to change, 0 to destroy.` with `function_version "1" -> "2"` and `- routing_config { "2" = 0.1 }`. After apply, 20 of 20 invokes went to version 2.
- **Rollback time** (`stable_version = "1"`): plan `0 / 1 / 0`, `function_version "2" -> "1"`. Timed from editing tfvars: plan 5.7 s + reading it 1.8 s + apply 4.5 s + first confirmed version-1 call 1.3 s = **13.3 s**. Then 10 of 10 invokes ran on version 1, and a call through API Gateway logged `START … Version: 1`, `Using model: us.amazon.nova-lite-v1:0`. Version 1 still had Nova Lite even though tfvars said Micro at that point, because versions are immutable.
- **Drift.** Emergency change outside Terraform at 20:54:51 UTC: `aws lambda update-alias --function-name simplechat-chat --name live --function-version 2`. The next `terraform plan` showed `~ function_version = "2" -> "1"`, `Plan: 0 to add, 1 to change, 0 to destroy.` Terraform would silently undo the emergency fix on the next apply. Decision: the deployed state was the intended one (the emergency switch), so I made the code match: `stable_version = "2"` in tfvars, then `No changes. Your infrastructure matches the configuration.` Lesson: after any hand change, update tfvars straight away or the next unrelated apply reverts it.
- **Back to baseline for 2-2.** `model_id` Nova Lite, `stable_version = null`, `canary_weight = 0`. Plan `0 / 2 / 0`, which published version 3 (Nova Lite, same code hash as version 1). The alias moved to 3, and the next plan showed `No changes`.

**2-2 (AI agent with approvals)**

- **AI used and prompt.** The AI agent (Grok Bot, the same assistant that ran the commands above) in ask-before-acting mode: it may edit and plan, but every apply waits for my explicit OK. The prompt is the problem.md example adapted with a different Green change and criteria:

```text
Green change: add a system prompt to the Bedrock request in lambda/index.py:
"Answer in at most 150 words. Use short bullet points for lists." Model stays Nova Lite.
Acceptance criteria: zero errors on Green; Green warm median duration at most 2x Blue
(cold starts excluded); no truncation on Green (stopReason is not max_tokens); Green mean
output tokens on the canary question at most 60% of Blue's; at least 3 Green samples,
otherwise another 30-call batch (max 3) and roll back if still fewer.
Canary: canary_weight = 0.2, stable_version = "3". Canary question: "What is the difference
between a list and a tuple in Python?"
Stop and report before applying Green, after measuring the canary, and before applying a
switch or rollback. Wait for my explicit approval each time. Apply only the plan file I
approved. Keep -auto-approve off. No terraform destroy, state commands, force-unlock or AWS
settings changes. Edit only terraform.tfvars and the files needed for Green. No account IDs,
emails or tokens in reports.
```

- **Deployment report (checkpoint 1).** Target: the Student SSO role in my course account (ID hidden), us-east-1. Edits: one line in `index.py` (the system prompt) and `stable_version = "3"`, `canary_weight = 0.2` in tfvars. Saved plan `day7.tfplan`: `Plan: 0 to add, 2 to change, 0 to destroy.` `aws_lambda_function.chat` changes in place (`source_code_hash brxEaw… -> mNGCYk…`, which will publish version 4). `aws_lambda_alias.live` changes in place (`+ routing_config { additional_version_weights = (known after apply) }`, `function_version` unchanged at 3). No replacements, no deletes, nothing on S3/CloudFront/Cognito/API Gateway.
  - Decision: I approved at 23:04 CAT (21:04 UTC) after checking the counts, the two in-place changes and that nothing is replaced. The agent applied that exact saved file (same sha256 as the reviewed one) at 23:05:36 CAT: `Apply complete! Resources: 0 added, 2 changed, 0 destroyed.`, `chat_lambda_latest_version = "4"`, alias `FunctionVersion 3` + `AdditionalVersionWeights {"4": 0.2}`. Version 4 has Nova Lite and the new code hash (`mNGCYk…`); version 3 still has `brxEaw…`.
- **Canary report (checkpoint 2).** 30 × `aws lambda invoke …:live` with the list-vs-tuple question, all `StatusCode 200`, no `FunctionError`. Numbers from logs, grouped by log-stream version:

| Version | Calls | Errors | stopReason | Warm median / mean / max (ms) | Cold start | Output tokens mean (min–max) | Input tokens |
|---|---|---|---|---|---|---|---|
| 3 (Blue) | 20 | 0 | end_turn 16, **max_tokens 4** | 2221 / 2327 / 3500 | 6628 ms (1) | 381.5 (213–512) | 13 |
| 4 (Green) | 10 | 0 | end_turn 10 | 1444 / 1459 / 1962 | 5048 ms (1) | 170.4 (114–211) | 30 |

  Against the criteria: errors 0 ✔; latency 0.65× Blue (limit 2×) ✔; no truncation on Green ✔ (Blue itself got cut 4 times); output 44.7% of Blue (limit 60%) ✔; 10 Green samples ≥ 3 ✔. 10 of 30 is more than the 6 you would expect at 20%, but with 30 calls that is still normal random spread. I read the text myself: Green still covers mutability, syntax, use cases and performance, just as bullets. The extra 17 input tokens are the system prompt. Agent's recommendation: switch (`stable_version = "4"`, `canary_weight = 0`), with the plan saved and shown to me before apply.
  - Decision: I approved the switch to Green at 23:17 CAT (21:17 UTC).
- 2-2 canary report and decision: see checkpoint 2 above.
- **Switch report (checkpoint 3).** The agent set `stable_version = "4"`, `canary_weight = 0` and saved `day7.tfplan` without applying it. Saved plan: `Plan: 0 to add, 1 to change, 0 to destroy.` The only resource is `aws_lambda_alias.live`, changed in place: `~ function_version = "3" -> "4"` and `- routing_config { additional_version_weights = { "4" = 0.2 } } -> null`. No Lambda code change, no replacements, nothing on S3/CloudFront/Cognito/API Gateway. The plan also confirms there was no drift since the canary (it starts from 3 + 20% to 4).
  - Decision: I approved applying the switch at 23:19 CAT (21:19 UTC). The agent checked that the plan file's sha256 matched the one it showed me (`f3993fc0…`) and applied it at 23:20:12 CAT: `Apply complete! Resources: 0 added, 1 changed, 0 destroyed.` The alias read back as `FunctionVersion 4` with `RoutingConfig null`. Then 20 of 20 invokes ran `ExecutedVersion 4`, a browser question logged `Version: 4`, `Using model: us.amazon.nova-lite-v1:0`, `end_turn`, and a fresh `terraform plan` said `No changes`. Screenshot 06 shows the bullet-style Green answer in the UI.
- 2-2 switch report and decision: see checkpoint 3 above.
- **2-2 AI mistakes or rule violations.**
  - No apply ran without my OK, `-auto-approve` was never used, the only edits were `index.py` and `terraform.tfvars`, and there were no destroy or state commands during 2-2. The agent showed the plan's sha256 before and after each approval, so I could check that it applied the file I had read.
  - Mistake carried over from 2-1: its first redaction script only masked account IDs, emails, the CloudFront domain and the pool ID. Three saved 2-1 plan excerpts still had the API Gateway ID and the Cognito client ID inside ARNs. It found this in its own leak check before anything was shared, rewrote the redaction to replace every literal ID from the Terraform outputs, and re-redacted all evidence files.
  - It earlier parsed Lambda logs wrongly: auto-pagination returned duplicate events, so some tokens were paired with the wrong request. It noticed when the row count didn't match the calls (4 of 8), deduplicated by event ID and re-checked the earlier tables. The Basic and Implementation numbers were unchanged.
  - The run was stopped twice by the AI tool's usage limit (once just before the Green deploy, once after the switch). Each time it resumed by first reading the real AWS state (alias version and routing) instead of trusting its notes.
  - Things I had to catch or decide myself: the acceptance thresholds, the 20% weight, and reading the answer text (not just the counts) at the canary step.
- **Differences from 2-1.** In 2-1 I typed every command and the decisions happened in my head. In 2-2 the agent did the edits, plans, canary and stats, and I only saw three reports, so the reports had to include the raw lines I needed (plan line, which resources, which versions, `stopReason`, latency table). The agent was also stricter than I was in 2-1: it applied saved plan files by hash and grouped canary stats by log-stream version automatically. 2-2 was slower: about 15 minutes from Green deploy to switch (approval waits plus one tool stop), against about 3 minutes in 2-1. But it left a clearer paper trail. 2-2 checked a behaviour change (a system prompt, shorter answers), not a model swap, so the length/truncation criterion mattered more than latency. Green also won on latency (1444 vs 2221 ms), because shorter answers finish sooner.

## Cleanup

- Cleanup status: **done**, 2 Dec 2026, 23:22–23:27 CAT.
- Final `terraform destroy` line: I ran `terraform plan -destroy -out=destroy.tfplan`, checked `Plan: 0 to add, 0 to change, 37 to destroy.` (36 base resources + the `live` alias; every one was mine), then applied that file: `Apply complete! Resources: 0 added, 0 changed, 37 destroyed.` (3 min 7 s, mostly CloudFront). Applying a saved destroy plan prints "Apply complete … destroyed" instead of "Destroy complete!". After that, `terraform state list` was empty.
- Final state bucket deletion line: `Deleted bucket simplechat-tfstate-<ACCOUNT_ID>-us-east-1.` (the script first confirmed "State contains no managed resources", then deleted 55 object versions and 38 delete markers)
- Gemini secret deletion: `aws secretsmanager delete-secret --secret-id simplechat/gemini-api-key --force-delete-without-recovery` at 23:26:19 CAT. `describe-secret` now returns ResourceNotFound.
- Checked afterwards with the CLI (21:26 UTC) in us-east-1: 0 S3 buckets, 0 CloudFront distributions, 0 origin access controls, 0 Lambda functions, 0 REST APIs, 0 Cognito user pools, 0 `/aws/lambda/simplechat*` log groups, 0 `simplechat*` IAM roles, 0 secrets (including pending deletion).
