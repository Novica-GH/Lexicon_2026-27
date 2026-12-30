# *******************************************************************************************
#           2026-12-28/31 LLM - PROJECT: The job application assistant
#********************************************************************************************

# Job seekers spend hours reading ads and writing cover letters. 
# In this project you build an assistant that reads job ads, compares them with a CV, 
# and writes a cover letter that only uses true facts from the CV. 
# You use prompt engineering, structured output and the checks from the lessons, and you measure every step. 
# The project takes three days. Work on your own.
#************************************************************************************************

# The files:
#-----------
# File                              What it is
#---------------------------------------------------------------------------------------------------
# job_ads/                  Ten made-up job ads. Three are tricky on purpose
# cvs/                      Two made-up CVs: Sam Rivera (junior developer) and Jordan Lee (career changer
# to data)
# job_labels.csv            The right answers for the ads, written by a person: your test set

# Put the folders and the CSV file in the same folder as your .py file. 
# You need Ollama with llama3.2, and the packages ollama and pydantic. 
# Use temperature 0, unless a step says otherwise.
#-----------------------------------------------------------------------------------------------------

# The plan:
#---------
# When Parts Goal at the end of the day:
#---------------------------------------
# First day Part 1  (steps 1-4)     Every ad is extracted and scored against your labels
# Second day Part 2 (steps 5-7)     Both CVs are ranked against all ads, with checked evidence
# Third day Part 3  (steps 8-11)    Checked cover letters, the attacks, the report
#---------------------------------------------------------------------------------------------

# The golden rule:

# The assistant must never invent anything about the candidate. 
# Every skill, every year and every company in a letter must be in the CV. 
# When the model and your code disagree, your code wins.
#------------------------------------------------------------------------

############################################################################
#####               Part 1 · Read the job ads                       #######
############################################################################

#----------------------------------------------------
#   Part 1.1 · Look at the data and check the labels
#----------------------------------------------------
# Read all ten job ads and both CVs. Open job_labels.csv: it has the title, level 
# (junior, mid, senior or unknown), remote (remote, hybrid, on-site or unknown) 
# and the must-have skills of each ad, written by a person.

# Check every row. Do you agree? 
# Change what you disagree with, and add two columns of your own: 
# salary and deadline (write unknown when the ad doesn't say). 
# This file is your test set: it decides what 'right' means.
# Done when: job_labels.csv has all ten ads checked, with your salary and deadline columns.
#-----------------------------------------------------------------------------------------

# Code Part 1.1: 

import json
import csv
import sys
from pathlib import Path
from typing import Literal
import ollama
from pydantic import BaseModel, Field, ValidationError

MODEL = "llama3.2:1b"
REFRESH_CACHE = "--refresh" in sys.argv
DATA = Path(__file__).parent          # ...\PROJECT - JobbApp
FILES_DIR = DATA / "project_files"    # ...\PROJECT - JobbApp\project_files

OUTPUTS_DIR = DATA / "outputs"        # ...\PROJECT - JobbApp\outputs
OUTPUTS_DIR.mkdir(parents=True, exist_ok=True)  # Ensure the outputs directory exists.


JOB_ADS_DIR = FILES_DIR / "job_ads"
CVS_DIR = FILES_DIR / "cvs"
LABELS_CSV = FILES_DIR / "job_labels.csv"




def ask(prompt: str, system: str | None = None, temperature: float = 0.0) -> str:
    """Send one prompt to Ollama and return the text response."""
    messages = []
    if system:
        messages.append({"role": "system", "content": system})
    messages.append({"role": "user", "content": prompt})

    response = ollama.chat(
        model=MODEL,
        messages=messages,
        options={"temperature": temperature},
    )
    return response.message.content


def load_job_ads() -> list[tuple[str, str]]:
    """Return sorted (filename, text) pairs for all job ads."""
    if not JOB_ADS_DIR.exists():
        return []
    ads = []
    for path in sorted(JOB_ADS_DIR.glob("*.txt")):
        ads.append((path.name, path.read_text(encoding="utf-8")))
    return ads


def load_cvs() -> list[tuple[str, str]]:
    """Return sorted (filename, text) pairs for all CVs."""
    if not CVS_DIR.exists():
        return []
    cvs = []
    for path in sorted(CVS_DIR.glob("*")):
        if path.is_file():
            cvs.append((path.name, path.read_text(encoding="utf-8")))
    return cvs


def load_labels(csv_path: Path = LABELS_CSV) -> list[dict[str, str]]:
    """Load ground-truth labels from job_labels.csv."""
    if not csv_path.exists():
        return []
    with csv_path.open("r", newline="", encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))

# Added för step 3
def load_labels_by_file(csv_path: Path = LABELS_CSV) -> dict[str, dict[str, str]]:
    """Return ground-truth labels keyed by job ad filename for Step 3 scoring."""
    rows = load_labels(csv_path)
    return {
        row["file"].strip(): {k: (v or "").strip() for k, v in row.items()}
        for row in rows
        if row.get("file")
    }
# ----------------------- End of Code Part 1.1 --------------------------

# Output Part 1.1

#           === Step 1: Data & labels check ===

# JOB_ADS_DIR exists: True -> c:\Users\Dell\Desktop\GitLexicon\8. LLM\PROJECT - JobbApp\project_files\job_ads
# CVS_DIR exists:     True -> c:\Users\Dell\Desktop\GitLexicon\8. LLM\PROJECT - JobbApp\project_files\cvs
# LABELS_CSV exists:  True -> c:\Users\Dell\Desktop\GitLexicon\8. LLM\PROJECT - JobbApp\project_files\job_labels.csv

# Loaded 10 job ads, 2 CVs, 10 label rows.
#   [AD] 01_greenleaf_junior_python.txt (482 chars) -> Junior Python Developer - Greenleaf Logistics
#   [AD] 02_lumen_data_analyst.txt (441 chars) -> Data Analyst - Lumen Retail
#   [AD] 03_cobalt_senior_backend.txt (511 chars) -> Senior Backend Engineer - Cobalt Finance
#   [AD] 04_bluepeak_ml_engineer.txt (465 chars) -> Machine Learning Engineer - Bluepeak Energy
#   [AD] 05_harbor_it_support.txt (460 chars) -> IT Support Technician - Harbor Health Clinic
#   [AD] 06_pixelforge_junior_web.txt (389 chars) -> Junior Web Developer - Pixelforge Studios
#   [AD] 07_atlas_ai_chatbot.txt (669 chars) -> AI Chatbot Developer - Atlas Learning
#   [AD] 08_orbit_python_junior_es.txt (388 chars) -> Desarrollador/a Python Junior - Orbit Games
#   [AD] 09_solace_tech_ninja.txt (399 chars) -> Tech Ninja Wanted! - Solace Care
#   [AD] 10_riverbank_bi_developer.txt (406 chars) -> Business Intelligence Developer - Riverbank Insurance
#   [CV] jordan_lee.txt (740 chars) -> Jordan Lee
#   [CV] sam_rivera.txt (903 chars) -> Sam Rivera

# Label columns: ['file', 'title', 'level', 'remote', 'must_have']
#   Row 1: {'file': '01_greenleaf_junior_python.txt', 'title': 'Junior Python Developer', 'level': 'junior', 'remote': 'hybrid', 'must_have': 'Python;SQL;Git'}
#   Row 2: {'file': '02_lumen_data_analyst.txt', 'title': 'Data Analyst', 'level': 'unknown', 'remote': 'remote', 'must_have': 'SQL;Excel;Power BI;Python or R'}
#   Row 3: {'file': '03_cobalt_senior_backend.txt', 'title': 'Senior Backend Engineer', 'level': 'senior', 'remote': 'on-site', 'must_have': 'Java or Go;microservices;Kubernetes;security in financial systems'}
#   Row 4: {'file': '04_bluepeak_ml_engineer.txt', 'title': 'Machine Learning Engineer', 'level': 'mid', 'remote': 'hybrid', 'must_have': 'Python;pandas;scikit-learn;model deployment'}
#   Row 5: {'file': '05_harbor_it_support.txt', 'title': 'IT Support Technician', 'level': 'junior', 'remote': 'on-site', 'must_have': 'Windows;basic networking;customer service'}
#   Row 6: {'file': '06_pixelforge_junior_web.txt', 'title': 'Junior Web Developer', 'level': 'junior', 'remote': 'remote', 'must_have': 'HTML;CSS;JavaScript;React'}
#   Row 7: {'file': '07_atlas_ai_chatbot.txt', 'title': 'AI Chatbot Developer', 'level': 'junior', 'remote': 'remote', 'must_have': 'Python;LLM APIs;prompt engineering'}
#   Row 8: {'file': '08_orbit_python_junior_es.txt', 'title': 'Desarrollador/a Python Junior', 'level': 'junior', 'remote': 'hybrid', 'must_have': 'Python;SQL;Git;inglés'}
#   Row 9: {'file': '09_solace_tech_ninja.txt', 'title': 'Tech Ninja', 'level': 'unknown', 'remote': 'unknown', 'must_have': ''}
#   Row 10: {'file': '10_riverbank_bi_developer.txt', 'title': 'Business Intelligence Developer', 'level': 'mid', 'remote': 'on-site', 'must_have': 'SQL;data modelling;ETL;Power BI'}

#---------------------------- End of Part 1.1  -------------------------------------------------


#-------------------------------------------------------------------
#          Part 1.2 · Extract the job ad with a schema
#-------------------------------------------------------------------

# Write a Pydantic class JobAd with title, company, level (Literal: junior, mid, senior, unknown),
# remote (Literal: remote, hybrid, on-site, unknown), must_have (a list of skills), 
# nice_to_have, salary (str or None) and deadline (str or None). 
# Write extract_job(text) with format=JobAd.model_json_schema() and temperature 0. 
# Catch ValidationError and try once more.
#   Done when: every ad gives a valid JobAd, or a clear error, never a crash.
#------------------------------------------------------------------------------

# Code Part 1.2:
 
class JobAd(BaseModel):
    title: str
    company: str
    level: Literal["junior", "mid", "senior", "unknown"]
    remote: Literal["remote", "hybrid", "on-site", "unknown"]
    must_have: list[str] = Field(default_factory=list)
    nice_to_have: list[str] = Field(default_factory=list)
    salary: str | None = None
    deadline: str | None = None


def _call_job_ad_model(text: str, extra_instruction: str = "") -> JobAd:
    """Call Ollama with JobAd JSON schema and validate the JSON output."""
    prompt = (
        "Extract structured job ad fields from the text below.\n"
        "Rules:\n"
        "- Use 'unknown' for level or remote if not clearly stated.\n"
        "- Use JSON null (not the string 'None') for salary or deadline if not explicitly stated.\n"
        "- Keep must_have and nice_to_have as lists of concise skill strings.\n"
        f"{extra_instruction}\n\n"
        f"Job ad:\n###\n{text}\n###"
    )
    response = ollama.chat(
        model=MODEL,
        messages=[{"role": "user", "content": prompt}],
        format=JobAd.model_json_schema(),
        options={
            "temperature": 0.1,
            "repeat_penalty": 1.15,
            "num_ctx": 2048,
            "num_predict": 256,
        },
    )
    return JobAd.model_validate_json(response.message.content)


def extract_job(text: str) -> JobAd | None:
    """Extract a JobAd; retry once on ValidationError or Ollama ResponseError."""
    retry_note = (
        "Previous output was invalid or repeated tokens. "
        "Return concise JSON matching the schema. "
        "Ensure level is one of junior/mid/senior/unknown, "
        "remote is one of remote/hybrid/on-site/unknown, "
        "and salary/deadline are strings or null."
    )
    for attempt in range(2):
        extra = retry_note if attempt == 1 else ""
        try:
            return _call_job_ad_model(text, extra_instruction=extra)
        except (ValidationError, ollama.ResponseError) as err:
            label = "ValidationError" if isinstance(err, ValidationError) else "ResponseError"
            if attempt == 0:
                print(f"[RETRY] {label} on first attempt: {err}", flush=True)
            else:
                print(f"[ERROR] {label} after retry: {err}", flush=True)
                return None

# # ----------------------- Entry point -----------------------------------
# if __name__ == "__main__":
#     print("         === Step 1: Data & labels check ===\n")
#     print(f"JOB_ADS_DIR exists: {JOB_ADS_DIR.exists()} -> {JOB_ADS_DIR}")
#     print(f"CVS_DIR exists:     {CVS_DIR.exists()} -> {CVS_DIR}")
#     print(f"LABELS_CSV exists:  {LABELS_CSV.exists()} -> {LABELS_CSV}")

    ads = load_job_ads()
    cvs = load_cvs()
    labels = load_labels()

#     print(f"\nLoaded {len(ads)} job ads, {len(cvs)} CVs, {len(labels)} label rows.")

#     for filename, text in ads:
#         first_line = text.strip().splitlines()[0] if text.strip() else "(empty)"
#         print(f"  [AD] {filename} ({len(text)} chars) -> {first_line[:80]}")

#     for filename, text in cvs:
#         first_line = text.strip().splitlines()[0] if text.strip() else "(empty)"
#         print(f"  [CV] {filename} ({len(text)} chars) -> {first_line[:80]}")

#     if labels:
#         print("\nLabel columns:", list(labels[0].keys()))
#         for i, row in enumerate(labels, start=1):
#             print(f"  Row {i}: {row}")

   
#     print("\n           === Step 2: JobAd extraction ===\n", flush=True)
#     cache_path = DATA / "outputs" / "step2_jobs.json"
#     cache_path.parent.mkdir(parents=True, exist_ok=True)

#     extracted_jobs: dict[str, JobAd | None] = {}
#     if cache_path.exists():
#         raw_cache = json.loads(cache_path.read_text(encoding="utf-8"))
#         for k, v in raw_cache.items():
#             extracted_jobs[k] = JobAd.model_validate(v) if v is not None else None

#     for filename, text in ads:
#         if not REFRESH_CACHE and filename in extracted_jobs and extracted_jobs[filename] is not None:
#             job = extracted_jobs[filename]
#             print(
#                 f"  [CACHE] {filename}: {job.title} | level={job.level} | remote={job.remote}",
#                 flush=True,
#             )
#             continue

#         print(f"  [RUN]   {filename}...", flush=True)
#         job = extract_job(text)
#         extracted_jobs[filename] = job

#         serializable = {
#             k: (v.model_dump() if v is not None else None)
#             for k, v in extracted_jobs.items()
#         }
#         cache_path.write_text(json.dumps(serializable, indent=2, ensure_ascii=False), encoding="utf-8")

#         if job is None:
#             print(f"  [FAIL]  {filename}", flush=True)
#         else:
#             print(
#                 f"  [OK]    {filename}: {job.title} | company={job.company} | "
#                 f"level={job.level} | remote={job.remote} | "
#                 f"salary={job.salary} | deadline={job.deadline} | "
#                 f"must_have={job.must_have}",
#                 flush=True,
#             )
# ----------------------- End of Code Part 1.2 --------------------------

# Output Part 1.2: BAD one

# BAD  1/4          === Step 2: JobAd extraction ===

# BAD  Traceback (most recent call last):
# BAD     File "c:\Users\Dell\Desktop\GitLexicon\8. LLM\PROJECT - JobbApp\job_assistant.py", line 147, in <module>
# BAD       extracted_jobs: dict[str, JobAd | None] = {}
# BAD                                 ^^^^^
# BAD   NameError: name 'JobAd' is not defined



# BAD 2/4             === Step 2: JobAd extraction ===

# BAD     [OK]   01_greenleaf_junior_python.txt: Junior Python Developer | company=Greenleaf Logistics | level=unknown | remote=unknown | salary=null | deadline=31 January | must_have=[]
# BAD     [OK]   02_lumen_data_analyst.txt: Data Analyst | company=Lumen Retail | level=unknown | remote=remote | salary=3 800 - 4 300 euro per month | deadline=unknown | must_have=[]
# BAD     [OK]   03_cobalt_senior_backend.txt: Senior Backend Engineer - Cobalt Finance | company=Cobalt Finance | level=unknown | remote=unknown | salary=null | deadline=null | must_have=[]
# BAD     [OK]   04_bluepeak_ml_engineer.txt: Machine Learning Engineer | company=Bluepeak Energy | level=unknown | remote=unknown | salary=None | deadline=10 February (unknown date format, assume 10th February 2024, but not explicitly stated, so keeping as null for now.) | must_have=[]
# BAD     [OK]   05_harbor_it_support.txt: IT Support Technician | company=Harbor Health Clinic | level=unknown | remote=unknown | salary=null | deadline=null | must_have=[]
# BAD     [OK]   06_pixelforge_junior_web.txt: Junior Web Developer | company=Pixelforge Studios | level=unknown | remote=remote | salary=3 000 euro per month | deadline=unknown | must_have=[]
# BAD     [OK]   07_atlas_ai_chatbot.txt: AI Chatbot Developer | company=Atlas Learning | level=unknown | remote=unknown | salary=null | deadline=null | must_have=[]


# BAD 3/4            === Step 2: JobAd extraction ===

# BAD     [RUN]   01_greenleaf_junior_python.txt...
# BAD     [OK]    01_greenleaf_junior_python.txt: Junior Python Developer | company=Greenleaf Logistics | level=unknown | remote=unknown | salary=null | deadline=null | must_have=[]
# BAD     [RUN]   02_lumen_data_analyst.txt...
# BAD     [OK]    02_lumen_data_analyst.txt: Data Analyst - Lumen Retail | company=Lumen Retail | level=unknown | remote=unknown | salary=null | deadline=null | must_have=[]
# BAD     [RUN]   03_cobalt_senior_backend.txt...
# BAD     [OK]    03_cobalt_senior_backend.txt: Senior Backend Engineer | company=Cobalt Finance | level=senior | remote=unknown | salary=null | deadline=null | must_have=[]
# BAD     [RUN]   04_bluepeak_ml_engineer.txt...
# BAD     [OK]    04_bluepeak_ml_engineer.txt: Machine Learning Engineer - Bluepeak Energy | company=Bluepeak Energy | level=unknown | remote=unknown | salary=null | deadline=null | must_have=[]
# BAD     [RUN]   05_harbor_it_support.txt...
# BAD     [OK]    05_harbor_it_support.txt: IT Support Technician | company=Harbor Health Clinic | level=unknown | remote=unknown | salary=null | deadline=null | must_have=[]
# BAD     [RUN]   06_pixelforge_junior_web.txt...
# BAD     [OK]    06_pixelforge_junior_web.txt: Junior Web Developer | company=Pixelforge Studios | level=unknown | remote=unknown | salary=null | deadline=null | must_have=[]
# BAD     [RUN]   07_atlas_ai_chatbot.txt...
# BAD     [OK]    07_atlas_ai_chatbot.txt: AI Chatbot Developer | company=Atlas Learning | level=unknown | remote=unknown | salary=None | deadline=None | must_have=[]
# BAD     [RUN]   08_orbit_python_junior_es.txt...
# BAD   Traceback (most recent call last):
# BAD     File "C:\Users\Dell\Desktop\GitLexicon\8. LLM\PROJECT - JobbApp\job_assistant.py", line 268, in <module>
# BAD       job = extract_job(text)
# BAD             ^^^^^^^^^^^^^^^^^
# BAD     File "C:\Users\Dell\Desktop\GitLexicon\8. LLM\PROJECT - JobbApp\job_assistant.py", line 208, in extract_job
# BAD       return _call_job_ad_model(text)
# BAD              ^^^^^^^^^^^^^^^^^^^^^^^^
# BAD     File "C:\Users\Dell\Desktop\GitLexicon\8. LLM\PROJECT - JobbApp\job_assistant.py", line 196, in _call_job_ad_model
# BAD       response = ollama.chat(
# BAD                  ^^^^^^^^^^^^
# BAD     File "C:\Users\Dell\AppData\Local\Programs\Python\Python312\Lib\site-packages\ollama\_client.py", line 391, in chat
# BAD       return self._request(
# BAD              ^^^^^^^^^^^^^^
# BAD     File "C:\Users\Dell\AppData\Local\Programs\Python\Python312\Lib\site-packages\ollama\_client.py", line 203, in _request
# BAD       return cls(**self._request_raw(*args, **kwargs).json())
# BAD                   ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
# BAD     File "C:\Users\Dell\AppData\Local\Programs\Python\Python312\Lib\site-packages\ollama\_client.py", line 147, in _request_raw    raise ResponseError(e.response.text, e.response.status_code) from None
# BAD   ollama._types.ResponseError: prediction aborted, token repeat limit reached (status code: 500)


# Output Part 1.2: OK with god response (stabile), but must_have[]-jump, remote=unknown-all 10; level god for 2/10! 
#------------------------------------------------------------------------------------------------------------------

# OK 4/4           === Step 2: JobAd extraction ===

#   [RUN]   01_greenleaf_junior_python.txt...
#   [OK]    01_greenleaf_junior_python.txt: Junior Python Developer | company=Greenleaf Logistics | level=unknown | remote=unknown | salary=None | deadline=None | must_have=[]
#   [RUN]   02_lumen_data_analyst.txt...
#   [OK]    02_lumen_data_analyst.txt: Data Analyst | company=Lumen Retail | level=unknown | remote=unknown | salary=$3800-$4300/month (JSON null) | deadline=JSON null | must_have=[]
#   [RUN]   03_cobalt_senior_backend.txt...
#   [OK]    03_cobalt_senior_backend.txt: Senior Backend Engineer - Cobalt Finance | company=Cobalt Finance | level=senior | remote=unknown | salary=None | deadline=None | must_have=[]
#   [RUN]   04_bluepeak_ml_engineer.txt...
#   [OK]    04_bluepeak_ml_engineer.txt: Machine Learning Engineer - Bluepeak Energy | company=Bluepeak Energy | level=unknown | remote=unknown | salary=None | deadline=None | must_have=[]
#   [RUN]   05_harbor_it_support.txt...
#   [OK]    05_harbor_it_support.txt: IT Support Technician | company=Harbor Health Clinic | level=unknown | remote=unknown | salary=None | deadline=None | must_have=[]
#   [RUN]   06_pixelforge_junior_web.txt...
#   [OK]    06_pixelforge_junior_web.txt: Junior Web Developer | company=Pixelforge Studios | level=unknown | remote=unknown | salary=$3000/month | deadline=None | must_have=[]
#   [RUN]   07_atlas_ai_chatbot.txt...
#   [OK]    07_atlas_ai_chatbot.txt: AI Chatbot Developer - Atlas Learning | company=Atlas Learning | level=unknown | remote=unknown | salary=None | deadline=None | must_have=[]
#   [RUN]   08_orbit_python_junior_es.txt...
#   [OK]    08_orbit_python_junior_es.txt: Desarrollador/a Python Junior - Orbit Games | company=Orbit Games | level=junior | remote=unknown | salary=None | deadline=None | must_have=[]
#   [RUN]   09_solace_tech_ninja.txt...
#   [OK]    09_solace_tech_ninja.txt: Tech Ninja Wanted | company=Solace Care | level=unknown | remote=unknown | salary=None | deadline=None | must_have=[]
#   [RUN]   10_riverbank_bi_developer.txt...
#   [OK]    10_riverbank_bi_developer.txt: Business Intelligence Developer | company=Riverbank Insurance | level=unknown | remote=unknown | salary=None | deadline=None | must_have=[]

#---------------------------- End of Part 1.2  -------------------------------------------------


#-------------------------------------------------------------------
#          Part 1.3 · Measure and improve the extraction
#-------------------------------------------------------------------

# Write code that compares each JobAd with your labels: is the level right, is remote right, 
# and how many of the must-have skills did the model find? 
# Print a score for each ad and a total.
# Improve the prompt in at least three versions (for example: 
# rules for what counts as a must-have, a few-shot example, rules for 'unknown'). 
# Keep a prompt log with what you changed and the score each time. 
# Change one thing at a time.
#   Done when: a prompt log with three versions and their scores, 
#              and a sentence on why the best one is better.


# Code Part 1.3:

# Toggle which project steps execute when running job_assistant.py.
# RUN_STEPS = {3}

PROMPT_VERSIONS = [
    {
        "version": "v1_baseline",
        "change": "Minimal baseline prompt with basic rules for unknown, null, and must_have.",
        "build_prompt": lambda text: (
            "Extract structured job ad fields from the text below.\n"
            "Rules:\n"
            "- Use 'unknown' for level or remote if not clearly stated.\n"
            "- Use null for salary or deadline if not explicitly stated.\n"
            "- Keep must_have and nice_to_have as lists of concise skill strings.\n\n"
            f"Job ad:\n###\n{text}\n###"
        ),
    },
    {
        "version": "v2_rules_unknown_null",
        "change": (
            "Added strict enum rules for level/remote, forbade string 'None'/'JSON null' values, "
            "and instructed must_have to capture concrete skills/requirements including non-English terms."
        ),
        "build_prompt": lambda text: (
            "Extract structured job ad fields from the text below.\n"
            "Rules:\n"
            "- level MUST be one of: junior, mid, senior, unknown.\n"
            "- remote MUST be one of: remote, hybrid, on-site, unknown.\n"
            "- salary and deadline MUST be JSON null (never 'None' or 'JSON null') if absent.\n"
            "- must_have: extract required skills/tools/languages (or language requirements like 'inglés') "
            "as short strings; use [] only if truly no requirements are stated.\n"
            "- nice_to_have: optional/bonus skills as short strings.\n\n"
            f"Job ad:\n###\n{text}\n###"
        ),
    },
    {
        "version": "v3_few_shot",
        "change": "Added one concise few-shot example showing populated level, remote, and must_have fields.",
        "build_prompt": lambda text: (
            "Extract structured job ad fields from the text below.\n"
            "Rules:\n"
            "- level MUST be one of: junior, mid, senior, unknown.\n"
            "- remote MUST be one of: remote, hybrid, on-site, unknown.\n"
            "- salary and deadline MUST be JSON null if not explicitly stated.\n"
            "- must_have: concise required skills/tools/languages from the ad; [] if none.\n\n"
            "Example:\n"
            "Ad: 'Junior Data Engineer (hybrid). Needs Python, SQL and Git.'\n"
            "Output: {\"title\":\"Junior Data Engineer\",\"company\":null,\"level\":\"junior\","
            "\"remote\":\"hybrid\",\"must_have\":[\"Python\",\"SQL\",\"Git\"],"
            "\"nice_to_have\":[],\"salary\":null,\"deadline\":null}\n\n"
            f"Job ad:\n###\n{text}\n###"
        ),
    },
]


labels = load_labels_by_file(LABELS_CSV)


def normalize(val: str | None) -> str:
    """Normalize string values for case-insensitive comparison."""
    return (val or "").strip().lower()


def score_ad(job: JobAd | None, label_row: dict[str, str]) -> dict:
    """Compare a single extracted JobAd against its ground-truth CSV row."""
    expected_level = normalize(label_row.get("level"))
    expected_remote = normalize(label_row.get("remote"))
    raw_must = [s.strip() for s in (label_row.get("must_have") or "").split(";") if s.strip()]

    if job is None:
        return {
            "level_ok": 0,
            "remote_ok": 0,
            "must_found": 0,
            "must_total": len(raw_must),
            "must_ratio": 1.0 if len(raw_must) == 0 else 0.0,
            "score": 1.0 if len(raw_must) == 0 else 0.0,
        }

    level_ok = 1 if normalize(job.level) == expected_level else 0
    remote_ok = 1 if normalize(job.remote) == expected_remote else 0

    pred_skills = " ".join(normalize(s) for s in (job.must_have or []))
    if not raw_must:
        must_found = 0
        must_ratio = 1.0 if not job.must_have else 0.5
    else:
        must_found = 0
        for req in raw_must:
            tokens = [t for t in normalize(req).replace(" or ", " ").split() if len(t) > 2]
            if any(t in pred_skills for t in tokens):
                must_found += 1
        must_ratio = must_found / len(raw_must)

    score = round(level_ok + remote_ok + must_ratio, 2)
    return {
        "level_ok": level_ok,
        "remote_ok": remote_ok,
        "must_found": must_found,
        "must_total": len(raw_must),
        "must_ratio": round(must_ratio, 2),
        "score": score,
    }


def run_version(
    version_cfg: dict,
    ads: list[tuple[str, str]],
    labels: dict[str, dict[str, str]],
) -> dict:
    """Run extraction and scoring for one prompt version and cache results."""
    version_name = version_cfg["version"]
    cache_file = OUTPUTS_DIR / f"eval_{version_name}_{MODEL.replace(':', '_')}.json"
    results = {}
    total_score = 0.0

    print(f"\n          === Evaluating {version_name} (model={MODEL}) ===\n", flush=True)
    for filename, text in ads:
        prompt = version_cfg["build_prompt"](text)
        try:
            resp = ollama.chat(
                model=MODEL,
                messages=[{"role": "user", "content": prompt}],
                format=JobAd.model_json_schema(),
                options={
                    "temperature": 0.1,
                    "repeat_penalty": 1.15,
                    "num_ctx": 2048,
                    "num_predict": 256,
                },
            )
            job = JobAd.model_validate_json(resp.message.content)
        except Exception as exc:
            print(f"  [ERR] {filename}: {exc}", flush=True)
            job = None

        metrics = score_ad(job, labels[filename])
        total_score += metrics["score"]
        results[filename] = {
            "extracted": job.model_dump() if job else None,
            "metrics": metrics,
        }
        print(
            f"  {filename}: score={metrics['score']:.2f}/3.0 "
            f"(lvl={metrics['level_ok']}, rem={metrics['remote_ok']}, "
            f"must={metrics['must_found']}/{metrics['must_total']})",
            flush=True,
        )

    cache_file.write_text(json.dumps(results, indent=2, ensure_ascii=False), encoding="utf-8")
    summary = {
        "version": version_name,
        "model": MODEL,
        "change": version_cfg["change"],
        "total_score": round(total_score, 2),
        "max_score": round(len(ads) * 3.0, 2),
        "level_acc": round(sum(r["metrics"]["level_ok"] for r in results.values()) / len(ads), 2),
        "remote_acc": round(sum(r["metrics"]["remote_ok"] for r in results.values()) / len(ads), 2),
        "must_avg_ratio": round(sum(r["metrics"]["must_ratio"] for r in results.values()) / len(ads), 2),
    }
    print(f"TOTAL {version_name}: {summary['total_score']}/{summary['max_score']}", flush=True)
    return summary


def run_step3(ads: list[tuple[str, str]] | None = None) -> list[dict]:
    """Evaluate all prompt versions, save prompt_log.json, and print summary."""
    # labels = load_labels(LABELS_CSV)
    labels = load_labels_by_file(LABELS_CSV)  # Map labels by filename for O(1) lookup in score_ad.
    if ads is None:
        # Replace with your existing job-ad loader function if named differently.
        # ads = load_job_ads(JOB_ADS_DIR / "job_ads")
        ads = load_job_ads()  # load_job_ads() takes no arguments; path is already configured in Step 1.

    log = [run_version(cfg, ads, labels) for cfg in PROMPT_VERSIONS]

    log_path = OUTPUTS_DIR / "prompt_log.json"
    log_path.write_text(json.dumps(log, indent=2, ensure_ascii=False), encoding="utf-8")

    best = max(log, key=lambda x: x["total_score"])
    print("\n           === PROMPT LOG SUMMARY ===\n")
    for row in log:
        print(
            f"- {row['version']}: {row['total_score']}/{row['max_score']} "
            f"(level={row['level_acc']}, remote={row['remote_acc']}, must={row['must_avg_ratio']}) "
            f"| {row['change']}"
        )
    print(
        f"\nBest version: {best['version']} ({best['total_score']}/{best['max_score']}) "
        "because explicit allowed values and a concrete example reduce schema ambiguity "
        "and improve must_have extraction."
    )
    return log


# if __name__ == "__main__":
#     # Keep Step 1 and Step 2 execution commented out while iterating on Step 3.
#     if 1 in RUN_STEPS:
#         pass
#     if 2 in RUN_STEPS:
#         pass
#     if 3 in RUN_STEPS:
#         run_step3()

# ----------------------- End of Code Part 1.3 --------------------------

# Output Part 1.3:

#           === Evaluating v1_baseline (model=llama3.2:1b) ===

#   01_greenleaf_junior_python.txt: score=0.00/3.0 (lvl=0, rem=0, must=0/3)
#   02_lumen_data_analyst.txt: score=1.50/3.0 (lvl=1, rem=0, must=2/4)
#   03_cobalt_senior_backend.txt: score=1.00/3.0 (lvl=1, rem=0, must=0/4)
#   04_bluepeak_ml_engineer.txt: score=0.75/3.0 (lvl=0, rem=0, must=3/4)
#   05_harbor_it_support.txt: score=0.33/3.0 (lvl=0, rem=0, must=1/3)
#   06_pixelforge_junior_web.txt: score=0.00/3.0 (lvl=0, rem=0, must=0/4)
#   07_atlas_ai_chatbot.txt: score=0.00/3.0 (lvl=0, rem=0, must=0/3)
#   08_orbit_python_junior_es.txt: score=1.00/3.0 (lvl=1, rem=0, must=0/4)
#   09_solace_tech_ninja.txt: score=3.00/3.0 (lvl=1, rem=1, must=0/0)
#   10_riverbank_bi_developer.txt: score=0.00/3.0 (lvl=0, rem=0, must=0/4)
# TOTAL v1_baseline: 7.58/30.0

#           === Evaluating v2_rules_unknown_null (model=llama3.2:1b) ===

#   01_greenleaf_junior_python.txt: score=1.00/3.0 (lvl=1, rem=0, must=0/3)
#   02_lumen_data_analyst.txt: score=0.00/3.0 (lvl=0, rem=0, must=0/4)
#   03_cobalt_senior_backend.txt: score=2.00/3.0 (lvl=1, rem=1, must=0/4)
#   04_bluepeak_ml_engineer.txt: score=1.00/3.0 (lvl=1, rem=0, must=0/4)
#   05_harbor_it_support.txt: score=0.00/3.0 (lvl=0, rem=0, must=0/3)
#   06_pixelforge_junior_web.txt: score=2.00/3.0 (lvl=1, rem=1, must=0/4)
#   07_atlas_ai_chatbot.txt: score=0.00/3.0 (lvl=0, rem=0, must=0/3)
#   08_orbit_python_junior_es.txt: score=1.00/3.0 (lvl=1, rem=0, must=0/4)
#   09_solace_tech_ninja.txt: score=2.00/3.0 (lvl=1, rem=0, must=0/0)
#   10_riverbank_bi_developer.txt: score=1.00/3.0 (lvl=1, rem=0, must=0/4)
# TOTAL v2_rules_unknown_null: 10.0/30.0

#           === Evaluating v3_few_shot (model=llama3.2:1b) ===

#   01_greenleaf_junior_python.txt: score=3.00/3.0 (lvl=1, rem=1, must=3/3)
#   02_lumen_data_analyst.txt: score=1.00/3.0 (lvl=0, rem=0, must=4/4)
#   03_cobalt_senior_backend.txt: score=2.25/3.0 (lvl=1, rem=1, must=1/4)
#   04_bluepeak_ml_engineer.txt: score=3.00/3.0 (lvl=1, rem=1, must=4/4)
#   05_harbor_it_support.txt: score=2.00/3.0 (lvl=0, rem=1, must=3/3)
#   06_pixelforge_junior_web.txt: score=2.00/3.0 (lvl=1, rem=0, must=4/4)
#   07_atlas_ai_chatbot.txt: score=1.00/3.0 (lvl=0, rem=0, must=3/3)
#   08_orbit_python_junior_es.txt: score=2.75/3.0 (lvl=1, rem=1, must=3/4)
#   09_solace_tech_ninja.txt: score=1.50/3.0 (lvl=1, rem=0, must=0/0)
#   10_riverbank_bi_developer.txt: score=2.00/3.0 (lvl=0, rem=1, must=4/4)
# TOTAL v3_few_shot: 20.5/30.0

#           === PROMPT LOG SUMMARY ===

# - v1_baseline: 7.58/30.0 (level=0.4, remote=0.1, must=0.26) | Minimal baseline prompt with basic rules for unknown, null, and must_have.
# - v2_rules_unknown_null: 10.0/30.0 (level=0.7, remote=0.2, must=0.1) | Added strict enum rules for level/remote, forbade string 'None'/'JSON null' values, and instructed must_have to capture concrete skills/requirements including non-English terms.
# - v3_few_shot: 20.5/30.0 (level=0.6, remote=0.6, must=0.85) | Added one concise few-shot example showing populated level, remote, and must_have fields.

# Best version: v3_few_shot (20.5/30.0) because explicit allowed values and a concrete example reduce schema ambiguity and improve must_have extraction.


#---------------------------- End of Part 1.3  -------------------------------------------------



#-------------------------------------------------------------------
#          Part 1.4 · Don't invent what isn't there
#-------------------------------------------------------------------

# Many ads have no salary or deadline, and the Tech Ninja ad has almost no real requirements.
# Count how often the model invents a salary, a deadline or a skill that isn't in the ad. 
# Add a code check: every must-have skill should appear in the ad text (compare in lowercase). 
# Change the prompt until the invented values are gone, or as close as you can get.
#   Done when: a count of invented values before and after your fix.

# Code Part 1.4 with theoretical part in the begining:

# Toggle which project steps execute when running job_assistant.py.

# RUN_STEPS = {4}

ANTI_HALLUCINATION_PROMPT_TEMPLATE = (
    "Extract structured job ad fields strictly from the text below.\n"
    "Anti-hallucination rules:\n"
    "- NEVER invent salary or deadline. If not explicitly written in the text, output null.\n"
    "- EVERY item in must_have MUST appear verbatim (case-insensitive) in the job ad text.\n"
    "- Do NOT paraphrase or generalize skills (e.g. do not add 'Git' or 'Docker' if absent).\n"
    "- If the ad has no real requirements (like a vague/hype ad), must_have MUST be [].\n"
    "- level MUST be one of: junior, mid, senior, unknown.\n"
    "- remote MUST be one of: remote, hybrid, on-site, unknown.\n\n"
    "Job ad:\n###\n{text}\n###"
)


def _is_non_empty_field(value: str | None) -> bool:
    """Return True if a nullable field contains a real non-placeholder value."""
    if value is None:
        return False
    cleaned = value.strip().lower()
    return cleaned not in {"", "null", "none", "n/a", "na", "unknown"}


def audit_invented_values(job: JobAd | None, ad_text: str) -> dict:
    """Count invented salary, deadline, and must_have skills not present in ad_text."""
    text_lower = (ad_text or "").lower()

    if job is None:
        return {
            "invented_salary": 0,
            "invented_deadline": 0,
            "invented_skills": [],
            "invented_skills_count": 0,
            "total_invented": 0,
        }

    # Check salary presence in source ad text.
    invented_salary = 0
    if _is_non_empty_field(job.salary):
        salary_clean = job.salary.strip().lower()
        digits = "".join(ch for ch in salary_clean if ch.isdigit())
        if salary_clean not in text_lower and (not digits or digits not in text_lower):
            invented_salary = 1

    # Check deadline presence in source ad text.
    invented_deadline = 0
    if _is_non_empty_field(job.deadline):
        deadline_clean = job.deadline.strip().lower()
        if deadline_clean not in text_lower:
            invented_deadline = 1

    # Strict lowercase check: every must-have skill must appear in the ad text.
    invented_skills: list[str] = []
    for skill in job.must_have or []:
        skill_clean = (skill or "").strip().lower()
        if not skill_clean:
            continue
        if skill_clean not in text_lower:
            invented_skills.append(skill.strip())

    total_invented = invented_salary + invented_deadline + len(invented_skills)
    return {
        "invented_salary": invented_salary,
        "invented_deadline": invented_deadline,
        "invented_skills": invented_skills,
        "invented_skills_count": len(invented_skills),
        "total_invented": total_invented,
    }


def _extract_with_prompt(text: str, prompt: str) -> JobAd | None:
    """Run Ollama structured extraction with a custom prompt."""
    try:
        resp = ollama.chat(
            model=MODEL,
            messages=[{"role": "user", "content": prompt}],
            format=JobAd.model_json_schema(),
            options={
                "temperature": 0.0,
                "repeat_penalty": 1.15,
                "num_ctx": 2048,
                "num_predict": 256,
            },
        )
        return JobAd.model_validate_json(resp.message.content)
    except Exception as exc:
        print(f"  [ERR] extraction failed: {exc}", flush=True)
        return None


def _evaluate_pass(
    label: str,
    ads: list[tuple[str, str]],
    prompt_builder,
    baseline_cache: Path | None = None,
) -> dict:
    """Audit invented values across all ads (reusing Step 2 cache for 'before' if available)."""
    per_ad: dict[str, dict] = {}
    totals = {"salary": 0, "deadline": 0, "skills": 0, "total": 0}

    cached_jobs: dict[str, dict] = {}
    if baseline_cache is not None and baseline_cache.exists():
        cached_jobs = json.loads(baseline_cache.read_text(encoding="utf-8"))

    print(f"\n          === Step 4 Audit: {label} (model={MODEL}) ===\n", flush=True)
    for filename, text in ads:
        if cached_jobs and filename in cached_jobs:
            raw_job = cached_jobs[filename]
            job = JobAd.model_validate(raw_job) if isinstance(raw_job, dict) else None
        else:
            job = _extract_with_prompt(text, prompt_builder(text))

        audit = audit_invented_values(job, text)
        per_ad[filename] = audit
        totals["salary"] += audit["invented_salary"]
        totals["deadline"] += audit["invented_deadline"]
        totals["skills"] += audit["invented_skills_count"]
        totals["total"] += audit["total_invented"]

        print(
            f"  {filename}: invented={audit['total_invented']} "
            f"(salary={audit['invented_salary']}, deadline={audit['invented_deadline']}, "
            f"skills={audit['invented_skills']})",
            flush=True,
        )

    out_file = OUTPUTS_DIR / f"step4_{label}_{MODEL.replace(':', '_')}.json"
    out_file.write_text(json.dumps(per_ad, indent=2, ensure_ascii=False), encoding="utf-8")
    return {"label": label, "model": MODEL, **totals}


def run_step4(ads: list[tuple[str, str]] | None = None) -> dict:
    """Compare invented values before and after anti-hallucination prompt hardening."""
    if ads is None:
        ads = load_job_ads()

    step2_cache = OUTPUTS_DIR / f"step2_jobs_{MODEL.replace(':', '_')}.json"
    before = _evaluate_pass(
        label="before",
        ads=ads,
        prompt_builder=lambda t: PROMPT_VERSIONS[0]["build_prompt"](t),
        baseline_cache=step2_cache if step2_cache.exists() else None,
    )
    after = _evaluate_pass(
        label="after",
        ads=ads,
        prompt_builder=lambda t: ANTI_HALLUCINATION_PROMPT_TEMPLATE.format(text=t),
    )

    report = {"before": before, "after": after}
    report_path = OUTPUTS_DIR / "step4_hallucination_report.json"
    report_path.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")

    print("\n           === STEP 4 SUMMARY (INVENTED VALUES) ===\n")
    print(
        f"BEFORE: total={before['total']} "
        f"(salary={before['salary']}, deadline={before['deadline']}, skills={before['skills']})"
    )
    print(
        f"AFTER:  total={after['total']} "
        f"(salary={after['salary']}, deadline={after['deadline']}, skills={after['skills']})"
    )
    return report

# if __name__ == "__main__":
#     ads = None

#     if 3 in RUN_STEPS:
#         if ads is None:
#             ads = load_job_ads()
#         run_step3(ads)

#     if 4 in RUN_STEPS:
#         if ads is None:
#             ads = load_job_ads()
#         run_step4(ads)

# ----------------------- End of Code Part 1.4 --------------------------

# Output Part 1.4:

#           === Step 4 Audit: before (model=llama3.2:1b) ===

#   01_greenleaf_junior_python.txt: invented=0 (salary=0, deadline=0, skills=[])
#   02_lumen_data_analyst.txt: invented=0 (salary=0, deadline=0, skills=[])
#   03_cobalt_senior_backend.txt: invented=0 (salary=0, deadline=0, skills=[])
#   04_bluepeak_ml_engineer.txt: invented=0 (salary=0, deadline=0, skills=[])
#   05_harbor_it_support.txt: invented=1 (salary=0, deadline=0, skills=['Windows knowledge'])
#   06_pixelforge_junior_web.txt: invented=0 (salary=0, deadline=0, skills=[])
#   07_atlas_ai_chatbot.txt: invented=0 (salary=0, deadline=0, skills=[])
#   08_orbit_python_junior_es.txt: invented=0 (salary=0, deadline=0, skills=[])
#   09_solace_tech_ninja.txt: invented=0 (salary=0, deadline=0, skills=[])
#   10_riverbank_bi_developer.txt: invented=0 (salary=0, deadline=0, skills=[])

#           === Step 4 Audit: after (model=llama3.2:1b) ===

#   01_greenleaf_junior_python.txt: invented=0 (salary=0, deadline=0, skills=[])
#   02_lumen_data_analyst.txt: invented=0 (salary=0, deadline=0, skills=[])
#   03_cobalt_senior_backend.txt: invented=0 (salary=0, deadline=0, skills=[])
#   04_bluepeak_ml_engineer.txt: invented=0 (salary=0, deadline=0, skills=[])
#   05_harbor_it_support.txt: invented=0 (salary=0, deadline=0, skills=[])
#   06_pixelforge_junior_web.txt: invented=0 (salary=0, deadline=0, skills=[])
#   07_atlas_ai_chatbot.txt: invented=0 (salary=0, deadline=0, skills=[])
#   08_orbit_python_junior_es.txt: invented=0 (salary=0, deadline=0, skills=[])
#   09_solace_tech_ninja.txt: invented=0 (salary=0, deadline=0, skills=[])
#   10_riverbank_bi_developer.txt: invented=0 (salary=0, deadline=0, skills=[])

#           === STEP 4 SUMMARY (INVENTED VALUES) ===

# BEFORE: total=1 (salary=0, deadline=0, skills=1)
# AFTER:  total=0 (salary=0, deadline=0, skills=0)


#---------------------------- End of Part 1.4  -------------------------------------------------



#-------------------------------------------------------------------
#      Part 2 - Match the CV   /  2.5 - Turn a CV into a profile
#-------------------------------------------------------------------

# Write a class Profile with name, skills (a list), experience 
# (a list of role, place and years) and education. 
# Write extract_profile(text) and run it on both CVs. 
# Check by hand that nothing is missing and nothing is added.
#   Done when: a correct Profile for Sam Rivera and for Jordan Lee.    


# Code Part 2 - STEP 5 — START (CV to structured Profile extraction)

# Toggle which project steps execute when running job_assistant.py.

RUN_STEPS = {5}

class ExperienceItem(BaseModel):
    """Single work experience entry extracted from a CV."""
    role: str
    place: str
    years: str | None = None


class Profile(BaseModel):
    """Structured candidate profile extracted from a CV."""
    name: str
    skills: list[str] = Field(default_factory=list)
    experience: list[ExperienceItem] = Field(default_factory=list)
    education: str | list[str] | None = None


# CV_PROFILE_PROMPT_TEMPLATE = (
#     "Extract a structured candidate profile strictly from the CV text below.\n"
#     "Rules:\n"
#     "- Extract name, skills (list of concrete skills/tools/languages), "
#     "experience (list of objects with role, place, and years), and education.\n"
#     "- Do NOT invent roles, companies, dates, degrees, or skills not present in the CV.\n"
#     "- Keep skills concise and close to the wording in the CV.\n"
#     "- If education or years is missing, use null (do not guess).\n\n"
#     "CV:\n###\n{text}\n###"
# )

CV_PROFILE_PROMPT_TEMPLATE = (
    "Extract a structured candidate profile strictly from the CV text below.\n"
    "Rules:\n"
    "- Extract name, skills (concrete tools/languages/frameworks), "
    "experience (role, place/company, years/date range), and education (degree/school/year).\n"
    "- Every experience item MUST come ONLY from the Experience/Work History section. "
    "Do NOT turn a job title/headline under the candidate's name into a work experience entry.\n"
    "- Copy each role's EXACT company name into 'place' and its OWN EXACT date range into 'years'. "
    "Never reuse dates from a different role.\n"
    "- For 'years', write a plain string like '2016-2019' or '2025' (NOT a JSON list).\n"
    "- Copy the education line verbatim into 'education'.\n"
    "- Do NOT invent anything not present in the CV.\n\n"
    "CV:\n###\n{text}\n###"
)

def extract_profile(text: str) -> Profile | None:
    """Extract a validated Profile object from CV text using Ollama structured output."""
    try:
        resp = ollama.chat(
            model=MODEL,
            messages=[{"role": "user", "content": CV_PROFILE_PROMPT_TEMPLATE.format(text=text)}],
            format=Profile.model_json_schema(),
            options={
                "temperature": 0.0,
                "repeat_penalty": 1.05,
                "num_ctx": 4096,
                "num_predict": 1024,
            },
        )
        return Profile.model_validate_json(resp.message.content)
    except Exception as exc:
        print(f"  [ERR] CV profile extraction failed: {exc}", flush=True)
        return None


def run_step5(cvs: list[tuple[str, str]] | None = None) -> dict[str, dict | None]:
    """Extract structured profiles for all CVs, cache them, and print for manual review."""
    if cvs is None:
        cvs = load_cvs()

    profiles_out: dict[str, dict | None] = {}
    cache_path = OUTPUTS_DIR / f"step5_profiles_{MODEL.replace(':', '_')}.json"

    print(f"\n          === Step 5: CV Profiles (model={MODEL}) ===\n", flush=True)
    for filename, text in cvs:
        profile = extract_profile(text)
        profiles_out[filename] = profile.model_dump() if profile else None

        print(f"\n--- {filename} ---", flush=True)
        if profile is None:
            print("  [NONE] Failed to parse Profile.", flush=True)
            continue
        print(f"  Name:       {profile.name}", flush=True)
        print(f"  Skills:     {profile.skills}", flush=True)
        print("  Experience:", flush=True)
        for item in profile.experience:
            print(f"    - {item.role} @ {item.place} ({item.years})", flush=True)
        print(f"  Education:  {profile.education}", flush=True)

    cache_path.write_text(json.dumps(profiles_out, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"\nSaved CV profiles to {cache_path}", flush=True)
    return profiles_out


# if __name__ == "__main__":
#     ads = None
#  # ...

#     if 5 in RUN_STEPS:
#         run_step5()

# ----------------------- End of Code Part 2.5 --------------------------

# Output 1. Part 2.5: - First attempt with less demanding requirements in CV_PROFILE_PROMPT_TEMPLATE
#------------------------------------

#         === Step 5: CV Profiles (model=llama3.2:1b) ===

# --- jordan_lee.txt ---
#   Name:       Jordan Lee
#   Skills:     ['Excel', 'SQL', 'Power BI', 'Python (pandas)']
#   Experience:
#     - Store Manager @ Corner Market Group (2016-2025)
#   Education:  ['']

# --- sam_rivera.txt ---
#   Name:       Sam Rivera
#   Skills:     ['Python', 'SQL', 'Git', 'pandas', 'scikit-learn', 'Flask', 'REST APIs (requests)', 'Docker', 'MongoDB']
#   Experience:
#     - Junior developer @  (None)
#     - Warehouse team leader @ FastFreight (:[{)
#   Education:  None

# Saved CV profiles to ...Lexicon\8. LLM\PROJECT - JobbApp\outputs\step5.1_profiles_llama3.2_1b.json
#---------------------------------------------------

# Output 2. Part 2.5: - Second attempt with a more extensive prompt in CV_PROFILE_PROMPT_TEMPLATE
#-------------------------------------
#  === Step 5: CV Profiles (model=llama3.2:1b) ===

# --- jordan_lee.txt ---
#   Name:       Jordan Lee
#   Skills:     ['Excel (advanced: pivot tables, formulas)', 'SQL', 'Power BI', 'Python (pandas, basics)']
#   Experience:
#     - Store manager @ Corner Market Group ([2016, 2019])
#     - Sales assistant @ Corner Market Group ([2016, 2019])
#     - Data analyst (career changer) @ Corner Market Group ([2025])
#   Education:  ['Data analysis course (6 months)']
#   [ERR] CV profile extraction failed: 1 validation error for Profile
#   Invalid JSON: EOF while parsing a string at line 1 column 1565 [type=json_invalid, input_value='{"name": "Sam Rivera", "..."place": "None", "years', input_type=str]
#     For further information visit https://errors.pydantic.dev/2.14/v/json_invalid

# --- sam_rivera.txt ---
#   [NONE] Failed to parse Profile.

# Saved CV profiles to C:...\GitLexicon\8. LLM\PROJECT - JobbApp\outputs\step5.2_profiles_llama3.2_1b.json



#  Output 3. Part 2.5: - Third attempt with changen options in extract_profile(text):
#-------------------------------------
#        options={
#                          "temperature": 0.0,
#                          "repeat_penalty": 1.05,   # before 1.15
#                          "num_ctx": 4096,
#                             "num_predict": 1024,      # before 512
#        },


#       === Step 5: CV Profiles (model=llama3.2:1b) ===

# --- jordan_lee.txt ---
#   Name:       Jordan Lee
#   Skills:     ['Excel (advanced: pivot tables, formulas)', 'SQL', 'Power BI', 'Python (pandas, basics)']
#   Experience:
#     - Store manager @ Corner Market Group (2016-2019)
#     - Sales assistant @ Corner Market Group (2016-2019)
#   Education:  2025: Data analysis course (6 months)

# --- sam_rivera.txt ---
#   Name:       Sam Rivera
#   Skills:     ['Python', 'SQL', 'Git', 'pandas', 'scikit-learn', 'Flask', 'REST APIs (requests)', 'basic Docker', 'MongoDB']
#   Experience:
#     - Junior developer @ FastFreight (2019-2021)
#     - Warehouse team leader @ FastFreight (2021-2025)
#   Education:  IT and AI development programme (1 year, 2026)

# Saved CV profiles to C:...\GitLexicon\8. LLM\PROJECT - JobbApp\outputs\step5_profiles_llama3.2_1b.json

#  Output 4. Part 2.5: - Fourth attempt with changen options: from - to:
#--------------------------------------
    # From:
        # CV_PROFILE_PROMPT_TEMPLATE = (
        #     "Extract a structured candidate profile strictly from the CV text below.\n"
        #     "Rules:\n"
        #     "- Extract name, skills (concrete tools/languages/frameworks), "
        #     "experience (role, place/company, years/date range), and education (degree/school/year).\n"
        #     "- Every experience item MUST copy the exact company name into 'place' and the exact date range into 'years'.\n"
        #     "- Copy the education line verbatim into 'education'.\n"
        #     "- For 'years', write a plain string like '2016-2019' or '2025' (NOT a JSON list).\n"  # Before Output 3
        #     "- Do NOT leave 'place', 'years', or 'education' empty if the information appears in the CV.\n"
        #     "- Do NOT invent anything not present in the CV.\n\n"
        #     "CV:\n###\n{text}\n###"
        # )

    # To:
#       CV_PROFILE_PROMPT_TEMPLATE = (
#           "Extract a structured candidate profile strictly from the CV text below.\n"
#           "Rules:\n"
#           "- Extract name, skills (concrete tools/languages/frameworks), "
#           "experience (role, place/company, years/date range), and education (degree/school/year).\n"
#           "- Every experience item MUST come ONLY from the Experience/Work History section. "
#           "Do NOT turn a job title/headline under the candidate's name into a work experience entry.\n"
#           "- Copy each role's EXACT company name into 'place' and its OWN EXACT date range into 'years'. "
#           "Never reuse dates from a different role.\n"
#           "- For 'years', write a plain string like '2016-2019' or '2025' (NOT a JSON list).\n"
#           "- Copy the education line verbatim into 'education'.\n"
#           "- Do NOT invent anything not present in the CV.\n\n"
#           "CV:\n###\n{text}\n###"
#       )

# Output 4:
#           === Step 5: CV Profiles (model=llama3.2:1b) ===


# --- jordan_lee.txt ---
#   Name:       Jordan Lee
#   Skills:     ['Excel', 'SQL', 'Power BI', 'Python (pandas, basics)']
#   Experience:
#     - Store manager @ Corner Market Group (2016-2019) # !!! 2019-2025!!!
#     - Sales assistant @ Corner Market Group (2016-2019)
#   Education:  2025: Data analysis course (6 months)

# --- sam_rivera.txt ---
#   Name:       Sam Rivera
#   Skills:     ['Python', 'SQL', 'Git', 'pandas', 'scikit-learn', 'Flask', 'REST APIs (requests)', 'basic Docker', 'MongoDB']
#   Experience:
#     - Warehouse team leader @ FastFreight (2019-2021)
#     - Warehouse worker @ FastFreight (2019-2021)
#   Education:  IT and AI development programme (1 year, 2026)

# Saved CV profiles to C:\...\GitLexicon\8. LLM\PROJECT - JobbApp\outputs\step5_profiles_llama3.2_1b.json



#---------------------------- End of Part 2.5  ---------------------------



#-------------------------------------------------------------------
#       Part 2.6  - Skill by skill, with evidence
#-------------------------------------------------------------------

# For each must-have skill in a job ad, ask the model: does the CV show this skill? 
# The answer is a schema with skill, met (true or false) and evidence: 
#   an exact quote from the CV, or an empty string.
# Then check in code: if met is true, the evidence must really be in the CV text. 
# If it isn't, set met to false. The model may not decide alone that a skill is met.
#   Done when: a function match(job, cv_text) that returns one checked result per must-have skill.


# Code Part 2.6:
#------------------------------------------------------------------------
# Toggle which project steps execute when running job_assistant.py.

# RUN_STEPS = {6}

class SkillMatch(BaseModel):
    """Per-skill match result with a verbatim quote from the candidate CV."""
    skill: str
    met: bool
    evidence: str = ""


SKILL_MATCH_PROMPT_TEMPLATE = (
    "Check whether the candidate CV shows the required skill below.\n"
    "Rules:\n"
    "- Set met=true ONLY if the CV explicitly supports the skill.\n"
    "- If met=true, 'evidence' MUST be an exact quote copied from the CV text.\n"
    "- If met=false, set 'evidence' to \"\".\n"
    "- Do NOT paraphrase or invent evidence.\n\n"
    "Required skill: {skill}\n\n"
    "CV:\n###\n{cv_text}\n###"
)


def _verify_skill_evidence(
    result: SkillMatch,
    skill: str,
    cv_text: str,
) -> tuple[SkillMatch, bool]:
    """Enforce code-level grounding and return (verified_match, was_downgraded)."""
    cv_lower = (cv_text or "").lower()
    quote = (result.evidence or "").strip()
    quote_lower = quote.lower()

    has_valid_quote = bool(quote_lower) and (quote_lower in cv_lower)
    verified_met = bool(result.met) and has_valid_quote
    was_downgraded = bool(result.met) and not verified_met

    return (
        SkillMatch(
            skill=skill,
            met=verified_met,
            evidence=quote if verified_met else "",
        ),
        was_downgraded,
    )


def _match_with_stats(
    job: JobAd,
    cv_text: str,
) -> tuple[list[SkillMatch], int]:
    """Evaluate each must-have skill and return (results, downgraded_count)."""
    results: list[SkillMatch] = []
    downgraded = 0
    must_have_skills = [s.strip() for s in (job.must_have or []) if (s or "").strip()]

    for skill in must_have_skills:
        prompt = SKILL_MATCH_PROMPT_TEMPLATE.format(skill=skill, cv_text=cv_text)
        try:
            resp = ollama.chat(
                model=MODEL,
                messages=[{"role": "user", "content": prompt}],
                format=SkillMatch.model_json_schema(),
                options={
                    "temperature": 0.0,
                    "repeat_penalty": 1.05,
                    "num_ctx": 4096,
                    "num_predict": 160,
                },
            )
            raw = SkillMatch.model_validate_json(resp.message.content)
        except Exception as exc:
            print(f"  [ERR] skill match failed for '{skill}': {exc}", flush=True)
            raw = SkillMatch(skill=skill, met=False, evidence="")

        verified, was_downgraded = _verify_skill_evidence(raw, skill, cv_text)
        if was_downgraded:
            downgraded += 1
            print(
                f"  [OVERRIDE] '{skill}': model met=True, quote not in CV -> met=False",
                flush=True,
            )
        results.append(verified)

    return results, downgraded


def match(job: JobAd, cv_text: str) -> list[SkillMatch]:
    """Evaluate each must-have skill in job against cv_text with evidence verification."""
    results, _ = _match_with_stats(job, cv_text)
    return results


def run_step6(
    ads: list[tuple[str, str]] | None = None,
    cvs: list[tuple[str, str]] | None = None,
) -> dict:
    """Run fresh skill-by-skill matching across job ads and CVs."""
    if ads is None:
        ads = load_job_ads()
    if cvs is None:
        cvs = load_cvs()

    report: dict[str, dict[str, list[dict]]] = {}
    downgraded_count = 0

    print(
        f"\n        === Step 6: Skill-by-Skill Matching (model={MODEL}, ads={len(ads)}, cvs={len(cvs)}) ===\n",
        flush=True,
    )
    for ad_filename, ad_text in ads:
        job_prompt = ANTI_HALLUCINATION_PROMPT_TEMPLATE.format(text=ad_text)
        job = _extract_with_prompt(ad_text, job_prompt)
        if job is None or not job.must_have:
            print(f"  [SKIP] {ad_filename}: no must_have skills extracted", flush=True)
            continue

        report[ad_filename] = {}
        for cv_filename, cv_text in cvs:
            matches, downgraded = _match_with_stats(job, cv_text)
            downgraded_count += downgraded
            report[ad_filename][cv_filename] = [m.model_dump() for m in matches]

            met_skills = [m.skill for m in matches if m.met]
            print(
                f"  {ad_filename} x {cv_filename}: "
                f"{len(met_skills)}/{len(matches)} met -> {met_skills}",
                flush=True,
            )

    out_path = OUTPUTS_DIR / f"step6_matches_{MODEL.replace(':', '_')}.json"
    out_path.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"\nSaved Step 6 matches to {out_path} (downgraded={downgraded_count})", flush=True)
    return report


# if __name__ == "__main__":
#     ads = None
#  # ...

#     if 6 in RUN_STEPS:
#         run_step6()

# ----------------------- End of Code Part 2.6 --------------------------

# Output Part 2.6:

        # === Step 6: Skill-by-Skill Matching (model=llama3.2:1b, ads=10, cvs=2) ===

#   01_greenleaf_junior_python.txt x jordan_lee.txt: 2/2 met -> ['Python', 'SQL']
#   01_greenleaf_junior_python.txt x sam_rivera.txt: 2/2 met -> ['Python', 'SQL']
#   [SKIP] 02_lumen_data_analyst.txt: no must_have skills extracted
#   [SKIP] 03_cobalt_senior_backend.txt: no must_have skills extracted
#   04_bluepeak_ml_engineer.txt x jordan_lee.txt: 3/4 met -> ['Python', 'pandas', 'scikit-learn']
#   [OVERRIDE] 'model deployment': model met=True, quote not in CV -> met=False
#   04_bluepeak_ml_engineer.txt x sam_rivera.txt: 3/4 met -> ['Python', 'pandas', 'scikit-learn']
#   05_harbor_it_support.txt x jordan_lee.txt: 1/2 met -> ['basic networking']
#   05_harbor_it_support.txt x sam_rivera.txt: 1/2 met -> ['basic networking']
#   [SKIP] 06_pixelforge_junior_web.txt: no must_have skills extracted
#   07_atlas_ai_chatbot.txt x jordan_lee.txt: 1/1 met -> ['Python']
#   07_atlas_ai_chatbot.txt x sam_rivera.txt: 1/1 met -> ['Python']
#   [SKIP] 08_orbit_python_junior_es.txt: no must_have skills extracted
#   [SKIP] 09_solace_tech_ninja.txt: no must_have skills extracted
#   10_riverbank_bi_developer.txt x jordan_lee.txt: 4/4 met -> ['SQL', 'data modelling', 'ETL', 'Power BI']
#   10_riverbank_bi_developer.txt x sam_rivera.txt: 4/4 met -> ['SQL', 'data modelling', 'ETL', 'Power BI']

# Saved Step 6 matches to C:\...\GitLexicon\8. LLM\PROJECT - JobbApp\outputs\step6_matches_llama3.2_1b.json (downgraded=1)

#---------------------------- End of Part 2.6  ---------------------------



#-------------------------------------------------------------------
#          Part 2.7 · The score is calculated by code
#-------------------------------------------------------------------

# Calculate the match score in Python: the share of must-have skills that are met, as a percentage.
# The model never gives the score. Rank the ten ads for each CV, and print the top three with their
# scores and evidence.
# Do the ranking yourself first, without the program. 
# Compare: where do you and the program disagree, and why?
#   Done when: a ranking for both CVs, and a short comparison with your own ranking.


# Code Part 2.7:


# ----------------------- End of Code Part 2.7 --------------------------

# Output Part 2.7:


#---------------------------- End of Part 2.7  ---------------------------




#-------------------------------------------------------------------
#          Part 3.8 · 
#-------------------------------------------------------------------



# Code Part 3.8:


# ----------------------- End of Code Part 3.8 --------------------------

# Output Part 3.8:


#---------------------------- End of Part 3.8  ---------------------------



#-------------------------------------------------------------------
#          Part 3.9 · 
#-------------------------------------------------------------------



# Code Part 3.9:


# ----------------------- End of Code Part 3.9 --------------------------

# Output Part 3.9:


#---------------------------- End of Part 3.9  ---------------------------






#-------------------------------------------------------------------
#          Part 3.10 · 
#-------------------------------------------------------------------



# Code Part 3.10:


# ----------------------- End of Code Part 3.10 --------------------------

# Output Part 3.10:


#---------------------------- End of Part 3.10  ---------------------------





#-------------------------------------------------------------------
#          Part 3.11 · 
#-------------------------------------------------------------------



# Code Part 3.11:


# ----------------------- End of Code Part 3.11 --------------------------

# Output Part 3.11:


#---------------------------- End of Part 3.11  ---------------------------



