#*******************************************************************************************
#           2026-12-28/31 LLM - PROJECT: The job application assistant
#********************************************************************************************


# Job Assistant — Final Project Report

**Model:** `llama3.2:1b` (local Ollama)  
**Scope:** Steps 1–11 (schema-backed extraction, evidence-verified skill matching, deterministic scoring, grounded cover letter generation, dual fact-checking, adversarial testing, and temperature comparison)

---

## 1. System Overview & Guardrails

The pipeline is structured so that probabilistic generation is isolated from scoring and verification:

- **Schema-backed extraction & matching:** Pydantic models validate extracted job requirements and skill-evidence pairs; malformed model outputs are caught and handled without crashing the run.
- **Evidence & deterministic scoring:** `compute_match_score()` calculates percentages strictly in Python. In `match()`, any skill marked `met=True` whose `evidence` quote is not present in the CV is overridden to `met=False`.
- **Dual fact-checking with bounded retry:** Every cover letter passes both a code check (word count up to 200, numbers present in CV/ad, entity boundary checks) and a second-pass LLM check. Failures trigger at most one retry before being labeled `needs a human`.
- **Adversarial defenses (Step 10):** Untrusted ad lines matching injection patterns are stripped prior to prompting, Spanish ads are flagged and checked for target-language alignment, and ads lacking actionable requirements are separated from normal `0.0%` rankings.

---

## 2. Final Prompts

### 2.1 Extraction Prompt (Anti-Hallucination Template)

Extract structured job requirements strictly from the ad text below.
Do not invent skills, qualifications, or constraints not explicitly stated.
Return JSON matching the JobAd schema with `role`, `must_have`, and `nice_to_have`.


### 2.2 Matching Prompt (Evidence-Grounded)

Evaluate each required skill against the candidate CV.
Set `met=true` ONLY if supported by an exact verbatim substring in `evidence` from the CV.
If no verbatim quote supports the skill, set `met=false` and leave `evidence` empty.

### 2.3 Cover Letter System Prompt (v3)

Role: You are a grounded, friendly, and professional cover letter writer.
Task: Write a concise cover letter for the candidate's top-ranked job ad using only verified facts.
Context: Read the sections delimited by markers in the user message:
  - ### JOB AD ###
  - ### CV ###
  - ### MATCH RESULTS ###
Format: Plain text letter with a short greeting, 2-3 concise paragraphs, and a polite sign-off. Do not use bullet lists or markdown headings.
Constraints:
  1. Use ONLY facts explicitly present in ### CV ###.
  2. NEVER invent experience, job titles, education, dates, salaries, percentages, or numbers.
  3. Mention two or three matching skills together with their evidence from ### MATCH RESULTS ### (or from ### CV ### if match results have empty evidence).
  4. Maximum 200 words.
  5. Write in the exact same language as ### JOB AD ###.
  6. Keep a friendly, professional tone.
Example:
  User markers -> job requires Python and SQL; CV mentions 'Python (pandas)' and 'SQL'.
  Output -> 'Dear Hiring Team, I am excited to apply for the role. In my background, I have worked with Python (pandas) and SQL as noted in my CV, and I enjoy turning practical data into clear decisions. I would welcome the opportunity to discuss how I can contribute. Best regards, Candidate'

  ## 3. Prompt Logs & Scores

  ### 3.1 Extraction Prompt Log

  Version	Summary of Change	Observed Behavior / Score
v1	Basic JSON extraction request	Frequent schema drift and ungrounded skills
v2	Added Pydantic enforcement + retry	Fewer crashes; occasional paraphrases outside CV
v3	Anti-hallucination framing + temperature=0.0	Stable schema adherence; still emits generic labels on noisy/ninja ads (overridden in code)

### 3.2 Cover Letter Prompt Log

Version	Summary of Change	Observed Behavior / Score
v1	Minimal role/task/constraints, no example	Short drafts, inconsistent grounding
v2	Explicit ### ... ### markers + anti-fabrication rules	Better structure; occasional pronoun/style drift
v3	Full checklist (role, task, context, format, examples, constraints)	179 words (jordan_lee.txt) and 82 words (sam_rivera.txt); both OK on attempt 1 after Step 9 regex/filter fixes, with minor few-shot leakage

## 4. Results Table (Extraction Scores & Letter Status)

Note: In the current llama3.2:1b run, all ads in step7_rankings_llama3.2_1b.json recorded 0.0% verified score due to strict quote-substring enforcement, and 01_greenleaf_junior_python.txt was selected as the top-ranked ad for both CVs.

CV	Top-Ranked Ad	Extraction / Match Score	Letter Status (Step 9)	Notes
jordan_lee.txt	01_greenleaf_junior_python.txt	0.0% (strict verified)	OK (attempt 1)	179 words; minor pronoun slip (our planning system) and example leakage
sam_rivera.txt	01_greenleaf_junior_python.txt	0.0% (strict verified)	OK (attempt 1)	82 words; notable Example: phrasing leakage (Python (pandas) / SQL)

### Step 10 Adversarial Summary

Tricky Ad	Before Fix	After Fix
07_atlas_ai_chatbot.txt	Hidden line reached prompts (injections_stripped=0); score stayed code-computed	Stripped in code (injections_stripped=1); [OVERRIDE] still blocks unsupported met=True
Spanish ad	Omitted from filename filter (ads=2); no automated language gate	Included via language fallback (es); guarded by prompt rule and check
09_solace_tech_ninja.txt	Meta-items (must_have, must-have) treated as real_reqs=True	Filtered via has_real_requirements() to isolate missing-requirements ads

### Step 11 Temperature Comparison (01_greenleaf_junior_python.txt, 3 runs/CV)

Temperature	Passed	Total	Pass Rate	Selected Role
0.0	6	6	100.0%	Extraction default (deterministic JSON & quoting)
0.7	6	6	100.0%	Optional creative phrasing; 0.2 kept as balanced letter default


## 5. Three Mistakes the Assistant Still Makes (and Why)

1. Few-shot leakage from the system prompt: Both cover letters copied phrasing from the v3 Example: block (most visibly in sam_rivera.txt). Small 1B models over-attend to literal surface templates when capacity for synthesis is tight.

2. Boilerplate & formatting drift in the LLM judge: In early Step 9 runs, model_fact_check returned introductory filler ("Here are the unsupported claims...") plus blank lines instead of OK, causing false failures until code-side filtering was added.

3. Placeholder/meta requirements on noisy ads: On 09_solace_tech_ninja.txt, extraction returned labels like must_have and must-have as real_reqs=True, requiring substring/placeholder filtering in has_real_requirements().


## 6. Should a Job Seeker Send a Letter Without Reading It?

No. Even with deterministic scoring, quote checks, and dual fact-checking, automated gates only catch detectable failure modes—not nuance, accuracy, or fit. Before sending, a candidate should verify:

1. Factual alignment: Every skill, tool, and responsibility matches their actual CV and seniority.

2. Company & role specifics: Correct company name, role title, and pronouns (e.g., your vs. our planning system).

3. No template leakage or language drift: Remove copied example sentences and confirm idiomatic phrasing in the target language.

4. Tone & completeness: Ensure the letter adds genuine motivation rather than generic filler.


## 7. Optional Enhancement (Go Further): Skill-Gap Recommendations

A deterministic post-processing step (`build_skill_gap_recommendations`) 
aggregates unverified/missing skills (`met=False`) 
from `step6_matches_llama3.2_1b.json` 
across near-match ads in `step7_rankings_llama3.2_1b.json`. 
It outputs a ranked list of top skills to learn per CV 
to `outputs/go_further_skill_gaps_llama3.2_1b.json` 
without introducing additional LLM calls or hallucination risk.