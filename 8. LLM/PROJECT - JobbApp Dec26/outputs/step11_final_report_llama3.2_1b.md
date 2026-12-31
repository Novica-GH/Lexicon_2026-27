# Job Assistant Final Report (llama3.2:1b)

## 1. Architecture & Guardrails
- Deterministic scoring (`compute_match_score`) and quote-substring verification prevent `llama3.2:1b` from inflating scores.
- Versioned prompts (`v1`-`v3`) + clear user-message markers (`### JOB AD ###`, `### CV ###`, `### MATCH RESULTS ###`).
- Dual fact-checking (model check + code checks for word count, numbers, and company names) with 1 retry before `needs a human`.
- Adversarial defenses in Step 10: prompt-injection stripping, language detection/check, and missing-requirements flagging.

## 2. Temperature Comparison on `01_greenleaf_junior_python.txt` (3 runs per setting)
| Temperature | Passed | Total | Pass Rate | Notes |
| --- | --- | --- | --- | --- |
| 0.0 | 6 | 6 | 100.0% | More consistent, higher chance of template/example repetition. |
| 0.7 | 6 | 6 | 100.0% | More varied wording, higher check/drift variance. |

## 3. Recommended Settings
- **Extraction temperature:** `0.0` — deterministic JSON/schema adherence and minimal hallucinated skills/quotes.
- **Cover letter temperature:** `0.2` — balances natural phrasing and readability while remaining bounded by code + model fact-checks.
