# LLM candidates for the rebuilt report pipeline (fetched 2026-12-22)

Goal: give the owner of AI-Invest the evidence to place models on roles A (claim writer), B (two Korean text writers), C (editor/judge), D (second judge for late passes). `gpt-4o-mini` shuts down 2027-01-14. No model was called. No key was used. Repository unchanged.

Labels: [doc] = official page fetched today, quoted. [repo] = read in the repository. [assumed] = my assumption. [calc] = arithmetic on the above. [unverified] = not on an official page today.

## 1. Retirement that forces the choice

- [doc] OpenAI deprecations, https://developers.openai.com/api/docs/deprecations : `gpt-4o-mini`, `gpt-4o-mini-2024-07-18` shutdown "Jan 14, 2027", recommended replacement "`gpt-6-luna`". Same date and replacement for `gpt-4.1-mini`. `gpt-5-mini` and `gpt-5-nano` already shut down "Dec 11, 2026". No deprecation of Chat Completions.
- [repo] `backend/app/core/config.py:145` `REPORT_LLM_MODEL = "gpt-4o-mini"` and `:153` `CHATBOT_LLM_MODEL = "gpt-4o-mini"`. The chatbot calls `with_structured_output(LlmChatPlan)` (`backend/app/services/chat_llm.py:97`). So if the chatbot is switched on, its model must change by 2027-01-14 too.
- [repo] Current call features: `langchain-openai==1.6.2` (requirements.txt), `ChatOpenAI` built in `backend/app/services/llm_factory.py` with `use_responses_api=False` (Chat Completions), temperature 0.2 (`graph/llm.py`), `reasoning_effort` from settings, structured output via `with_structured_output(schema, method="function_calling")` (`graph/nodes.py:142`), tool-calling ReAct agent (`nodes.py:172`). The new pipeline has no tool-using agent (plan §2, §3.1), so only structured output and plain text calls remain.

## 2. Candidate table (verified facts only; USD per 1M tokens, standard tier)

| Model ID | Input | Cached in | Output | Batch in/out | Context | Structured output (JSON schema) | Retirement | Free API tier |
|---|---|---|---|---|---|---|---|---|
| `gpt-6-luna` | 0.10 | 0.01 | 0.50 | 0.05/0.25 | 1,050,000 | listed | none announced | "Not supported" |
| `gpt-5.6-luna` | 0.20 | 0.02 | 1.20 | 0.10/0.60 | not fetched | not fetched | none announced | not fetched |
| `gpt-5.4-mini` (snapshot `gpt-5.4-mini-2026-03-17`) | 0.75 | 0.075 | 4.50 | 0.375/2.25 | 400,000 | listed | only an EU-residency+fast/priority feature ends 2027-01-11 | "Not supported" |
| `gpt-6.1-terra` | 1.00 | 0.05 | 5.00 | 0.50/2.50 | 1,050,000 | listed; "Tool calling requires the Responses API" | none announced | "Not supported" |
| `claude-haiku-5-5` | 0.10 (prompt ≤100k) | 0.01 | 0.50 | 0.05/0.25 | 1M | supported (listed) | "Not sooner than October 7, 2027" | no free tier |
| `claude-sonnet-5-6` | 2.00 | 0.10 | 10.00 | 1.00/5.00 | 1M | supported | "Not sooner than December 21, 2027" | no free tier |
| `claude-opus-5-6` | 4.00 | 0.20 | 20.00 | 2.00/10.00 | 1M | supported | "Not sooner than December 21, 2027" | no free tier |
| `gemini-3.5-flash-lite` | 0.30 | 0.03 (+1.00/M tok/h storage) | 2.50 (incl. thinking) | 0.15/1.25 | not stated | not stated per model | "No shutdown date announced" | "Free of charge" |
| `gemini-3.1-flash-lite` | 0.25 | 0.025 | 1.50 | 0.125/0.75 | not stated | not stated per model | "May 7, 2027" | "Free of charge" |
| `gemini-helium` | 1.50 | 0.075 (implicit only) | 7.50 | 0.75/3.75 | 1M | named in structured-output examples | not listed | "Free of charge" |
| `gemini-3.8-flash` | 0.75 until 2026-12-31, **1.50 from 2027-01-01** | 0.075→0.15 | 3.75→7.50 | 0.375/1.875→0.75/3.75 | not stated | named with tools preview | "No shutdown date announced" | "Free of charge" |
| `deepseek-flash` | 0.30 peak / 0.15 off-peak (cache miss) | 0.006/0.003 | 1.20 / 0.60 | n/a | 1M | **valid JSON only, no schema** | old names retired, rerouted | not fetched |
| `solar-pro-4` (Upstage) | 0.30 | 0.06 | 1.20 | not shown | not shown | `json_schema` + `strict` | not shown | not shown |
| Solar Mini 4.5 (ID not shown) | 0.10 | 0.01 | 0.40 | not shown | not shown | not stated | not shown (Solar Mini 4 ends 2026-12-30 KST) | not shown |

Sources:
- OpenAI prices (Standard, Batch, Flex): https://developers.openai.com/api/docs/pricing . Note there: "Long rates apply to all input and output tokens in that request" above 272K; gpt-6-luna cache write $0.125 (30m) / $0.25 (12h); background requests 30%/40% below Standard for GPT-6 Luna and GPT-6.1 Terra.
- OpenAI model pages: https://developers.openai.com/api/docs/models/gpt-6-luna ("1,050,000 context window", "`reasoning.effort` supports `none`, `low`, `medium` (default)...", "Chat Completions supports function calling only with `reasoning_effort` set to `none`", Free "Not supported", Build 5,000 RPM / 2,000,000 TPM, only snapshot `gpt-6-luna`); https://developers.openai.com/api/docs/models/gpt-5.4-mini ("400,000 context window", effort default none); https://developers.openai.com/api/docs/models/gpt-6.1-terra ("Tool calling requires the Responses API", Build 5,000 RPM / 1,000,000 TPM).
- OpenAI data: https://developers.openai.com/api/docs/guides/your-data : "data sent to the OpenAI API is not used to train or improve OpenAI models"; "abuse monitoring logs ... retained for up to 30 days"; Chat Completions `store` follows the project's logging setting (effective false for new orgs); "the Responses API has a 30 day Application State retention period by default".
- Anthropic prices: https://platform.claude.com/docs/en/about-claude/pricing . "Claude 4.7 and later models ... use a newer tokenizer ... approximately 30% more tokens for the same text" (compared with older Claude models, not with OpenAI). Haiku 5.5 over 100,000-token prompts: $0.50/$2.50. Batch "50 percent discount". FAQ: "The Claude API has no free tier or self-serve trial ... minimum purchase is $5 USD." Tool-use table leaves "any, tool" blank for Sonnet 5.5/5.6 and Opus 5.5/5.6 while Haiku 5.5 shows 406 tokens (consistent with the 2026-12-21 finding that the upper models refuse forced tool calls).
- Anthropic models: https://platform.claude.com/docs/en/models/overview (IDs, 1M context, retirement commitments, "All current models support ... multilingual capabilities").
- Anthropic structured outputs: https://platform.claude.com/docs/en/build-with-claude/structured-outputs (status stable, supportedModels includes `claude-haiku-5-5`, `claude-sonnet-5-6`; "On Claude 5.5 and earlier models, structured outputs guarantee schema-compliant responses"; "On models later than Claude 5.5, output might never match your schema" — this applies to Sonnet 5.6 and Opus 5.6).
- Anthropic Korean: https://platform.claude.com/docs/en/build-with-claude/multilingual-support : Global-MMLU Korean as % of English: Opus 5.6 99.0%, Sonnet 5.6 98.5%, Haiku 5.5 97.0% ("compare languages within a model, not to rank models").
- Anthropic data: https://platform.claude.com/docs/en/manage-claude/api-and-data-retention : "Retained data is never used for model training without your express permission." "Conversation content ... is not retained by default. The exception is Covered Models, which require 30-day retention". Covered Models listed: Fable 5.x, Mythos 5.x, "Claude Opus 5.6".
- Anthropic Haiku 5.5 migration: https://platform.claude.com/docs/en/models/haiku-5-5/migration-guide : "omit `temperature`, `top_p`, and `top_k`"; prefill rejected with 400; "A forced tool call skips thinking."
- Google prices: https://aistudio.google.com/docs/pricing (ai.google.dev redirects here). Output price label "Output price (including thinking tokens)". "Used to improve our products": Free "Yes", Paid "No". Gemini 3.8/3.6 Flash: "$1.50 starting January 1, 2027" input, "$7.50" output.
- Google models: https://aistudio.google.com/docs/models : `gemini-2.5-flash-lite` access is limited "to users who have actively used them in the past"; "For any new projects, use our latest models: Gemini Helium or 3.5 Flash-Lite." No Korean statement on the page.
- Google deprecations: https://aistudio.google.com/docs/deprecations ("earliest possible retirement dates").
- Google structured output: https://aistudio.google.com/docs/structured-output ("Not all JSON Schema features are supported"; `allOf` ignored; `oneOf` behaves like `anyOf`; minLength/maxLength not enforced; minItems/maxItems enforced).
- Google terms: https://aistudio.google.com/docs/terms . Unpaid: content used to "provide, improve, and develop Google products"; "human reviewers may read, annotate, and process your API input and output"; "Do not submit sensitive, confidential, or personal information to the Unpaid Services." Paid: does not use prompts/responses to improve products; logs "for a limited period of time, solely for detecting and preventing violations" (period not stated).
- Google rate limits: https://aistudio.google.com/docs/rate-limits gives no per-model numbers; points to the AI Studio console. Tier 1 = billing + usually $5 prepay.
- DeepSeek: https://api-docs.deepseek.com/quick_start/pricing (peak 01:00-04:00 and 06:00-10:00 UTC Mon-Fri = 10:00-13:00 and 15:00-19:00 KST; off-peak half price); https://api-docs.deepseek.com/guides/json_mode ("ensure the model outputs valid JSON strings"; non-JSON replaced by spaces, content can look empty); terms https://cdn.deepseek.com/policies/en-US/deepseek-open-platform-terms-of-service.html silent on own training use and retention, PRC governing law.
- Upstage: https://www.upstage.ai/pricing (Solar Pro 4 0.30/1.20, Solar Mini 4.5 0.10/0.40, Solar Mini 4 "End of service on 2026-12-30 (KST)"); https://console.upstage.ai/docs/capabilities/generate/structured-outputs (`json_schema`, `"strict": True`, example `solar-pro-4`).
- LangChain packages (PyPI JSON today): `langchain-openai` 1.8.11 (repo pins 1.6.2), `langchain-anthropic` 1.9.2, `langchain-google-genai` 4.6.1, `langchain-deepseek` 1.2.1, `langchain-mistralai` 1.2.1, `langchain-upstage` 0.7.7 (2026-03-05), `langchain-naver` 0.1.1 (2025-08-07).

Excluded: Mistral (official pricing page shows only "Mistral Large costs $0.5 /M tokens in and $1.5 /M tokens out" in an FAQ; Small/Medium prices and IDs not shown on https://mistral.ai/pricing or the models overview). Naver HyperCLOVA X (https://www.ncloud.com/product/aiService/clovaStudio shows no per-token price). `gemini-2.5-flash-lite` (closed to new users).

## 3. Cost per business day

Measured in repo [repo]: old pipeline ~73,000 tokens per run over 14.4-15.4 calls, $0.0120-0.0127 per run on gpt-4o-mini (`evidence/rebuild-plan-2026-12-22/retry.md:40`, from 2026-09-19 measurements). The 69,000 in / 3,900 out split was back-solved, not measured (`pr-model-role-placement-plan` §2.2). The new flow's call shapes are different, so per-call sizes below are [assumed]:

| Call | Input | Output | Basis |
|---|---|---|---|
| A claim writer | 4,000 | 800 | rules+schema ~2,500, fact table ~1,500, 8-12 claims |
| B text writer (each, ×2) | 5,300 | 1,500 | style rules ~3,000 + fact table + claims |
| B on repair | 7,300 | 1,500 | + previous draft and critique |
| C editor | 8,300 | 500 | criteria+examples + fact table + claims + both texts; per-criterion yes/no |
| D second judge | 8,300 | 500 | same as C, only on late passes |

Clean pass per target = A + 2B + C = 22,900 in / 4,300 out. Each repair round = 2 B_fix + C = 22,900 in / 3,500 out. 4 targets/day is an upper bound (models run only on days with an "interpret" item, plan §3.3).

Example gpt-6-luna clean: (22,900×0.10 + 4,300×0.50)/1e6 = $0.00445 per target, ×4 = $0.0178/day. [calc]

Single model on every role, $/business day [calc, scripts/cost.py]:

| Model | clean | 2 repair rounds | 2 repairs + 1,000 reasoning tok/call |
|---|---|---|---|
| gpt-6-luna | 0.018 | 0.050 | 0.070 |
| claude-haiku-5-5 (×1.3 tokens) | 0.023 | 0.065 | 0.091 |
| solar-mini-4.5 | 0.016 | 0.046 | 0.062 |
| gpt-5.6-luna | 0.039 | 0.109 | 0.157 |
| gemini-3.1-flash-lite | 0.049 | 0.137 | 0.197 |
| deepseek-flash (peak) | 0.048 | 0.137 | 0.185 |
| gemini-3.5-flash-lite | 0.071 | 0.195 | 0.295 |
| gpt-5.4-mini | 0.146 | 0.410 | 0.590 |
| gpt-6.1-terra | 0.178 | 0.501 | 0.701 |
| gemini-helium / 3.8-flash (2027) | 0.266 | 0.751 | 1.051 |
| claude-sonnet-5-6 (×1.3) | 0.462 | 1.302 | 1.822 |
| claude-opus-5-6 (×1.3) | 0.924 | 2.604 | 3.644 |

Placements ($/day clean | 2 repairs + D once | ×21 days worst):

| Option | A | B | C | D | clean | worst | month |
|---|---|---|---|---|---|---|---|
| O1 cheapest, one vendor writes and judges | luna | luna | luna | haiku-5-5 | 0.018 | 0.056 | 1.17 |
| O2 writer/judge on different vendors, cheap | luna | luna | haiku-5-5 | gemini-3.5-flash-lite | 0.019 | 0.069 | 1.45 |
| O3 strong judge, cheap writers | luna | luna | sonnet-5-6 | gpt-6.1-terra | 0.126 | 0.417 | 8.76 |
| O4 strong claims + strong judge | gpt-6.1-terra | luna | sonnet-5-6 | gemini-helium | 0.155 | 0.468 | 9.82 |
| O5 Anthropic writes | haiku-5-5 | haiku-5-5 | haiku-5-5 | luna | 0.023 | 0.069 | 1.46 |
| O6 Gemini writes | gemini-3.5-flash-lite | same | haiku-5-5 | luna | 0.061 | 0.172 | 3.61 |

Every option is under $10/month even in the worst case. Cost does not separate them; quality on this task would, and nobody has measured that.

## 4. What supports each option, what is unknown

- O1: cheapest; OpenAI's own recommended replacement; same call code (ChatOpenAI). Unknown: whether a same-model judge is lenient with its own text (plan §3.8 says three studies advised a different vendor; the retry review said it is not proven necessary). Note `gpt-6-luna` lists a single undated snapshot, so it cannot be pinned to a date.
- O2: separates writer and judge vendors at almost no cost. Haiku 5.5 structured outputs are schema-guaranteed (Claude 5.5 and earlier). Needs Anthropic key and `langchain-anthropic`; must drop temperature for Haiku 5.5. Gemini as D needs a Google key; paid tier only (free tier allows human review of inputs).
- O3/O4: follows "grade with the most capable model" advice cited in the 12-21 plan. Unknown: whether a stronger judge agrees more with the owner's own judgments (plan §7). Sonnet 5.6 is "later than Claude 5.5", so its structured output "might never match your schema"; the editor needs a fallback for that. Terra needs Responses only if tools are used; the new pipeline does not use tools, but json_schema on Chat Completions with reasoning on is not documented for Terra [unverified].
- O5/O6: tests whether a different writer vendor writes better Korean. Gemini Flash-Lite output price includes thinking tokens; thinking cost per call is unknown.
- DeepSeek and Solar are cheap but each fails a requirement on official pages: DeepSeek has no JSON-schema enforcement (role A needs it); Upstage's context window, data-use terms and Solar Mini 4.5's model ID were not found.

## 5. Proposed stage-0 comparison (plan §8 stage 0, the owner runs it)

No source measures these models on this task (Korean claim list from a numbered fact table, placeholder-faithful Korean prose, per-criterion Korean judging). Stage 0 is where it gets measured. To keep manual runs few, one script, two fact tables, two vendors' keys (OpenAI + Anthropic), Gemini optional:

1. Role A: `gpt-6-luna` (reasoning none and low), `claude-haiku-5-5`, `gpt-6.1-terra` as a strong reference. 2 tables × 4 = 8 calls. Measure schema validity, fact-ID validity (code check), owner's read of "does the claim follow".
2. Role B: fix the claim list from the best A. `gpt-6-luna`, `claude-haiku-5-5`, optionally `gemini-3.5-flash-lite`. 2 tables × 2 levels × 3 = 12 calls. Measure placeholder rate, sentence-claim-ID rate, code-check violations, owner's naturalness verdict (the stage-0 pass criteria).
3. Role C: `claude-haiku-5-5`, `gpt-6-luna`, `claude-sonnet-5-6` on the same texts plus 2-3 planted-defect texts. ~3 × 6 = 18 calls. Measure planted-defect catch rate per criterion and false rejections on texts the owner passed.
D is whichever C candidate is from a different vendor than the chosen C; it needs no separate run at stage 0.

About 38 calls; at the sizes above under $0.20 total even with Sonnet [calc]. Stage 0 also measures real token counts, which replace the assumed sizes in section 3.

## 6. Unverified or not checked today

- Gemini per-model rate limits, context windows of Flash-Lite models, any Korean statement (models page has none), how long paid-tier abuse logs are kept, whether `langchain-google-genai` can turn off logging.
- OpenAI Korean statements (not checked). `gpt-5.6-luna` model page (not fetched).
- Whether `gpt-6-luna` accepts `json_schema` structured output on Chat Completions with reasoning on.
- `langchain-anthropic` 1.9.2 default `with_structured_output` method and how it handles temperature for Haiku 5.5 (not run; set method and omit temperature explicitly).
- Claude ×1.3 token factor versus OpenAI tokenizers on Korean text: the official note compares to older Claude tokenizers only. I applied it as a penalty; the real ratio is unknown until stage 0 counts tokens.
- All per-call token sizes in section 3.
- Mistral Small/Medium prices; HyperCLOVA X prices; Upstage context, data terms; DeepSeek retention/training/location.
- Whether sending third-party official text (DART titles, 한국은행 titles "링크로만") to any provider is within those sources' terms. Not a legal judgment. Free tiers are the riskiest here: Google's unpaid tier allows human review and product use of inputs.
