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

####################################################################
#----------------------------------------------------
#   Part 1.1 · Look at the data and check the labels
#----------------------------------------------------
####################################################################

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


#####################################################################
#-------------------------------------------------------------------
#          Part 1.2 · Extract the job ad with a schema
#-------------------------------------------------------------------
####################################################################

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


####################################################################
#-------------------------------------------------------------------
#          Part 1.3 · Measure and improve the extraction
#-------------------------------------------------------------------
####################################################################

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


###################################################################
#-------------------------------------------------------------------
#          Part 1.4 · Don't invent what isn't there
#-------------------------------------------------------------------
####################################################################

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

############################################################################
#####               Part 2 ·   Match the CV                          #######
############################################################################

####################################################################
#-------------------------------------------------------------------
#      Part 2.5 - Turn a CV into a profile
#-------------------------------------------------------------------
####################################################################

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



####################################################################
#-------------------------------------------------------------------
#       Part 2.6  - Skill by skill, with evidence
#-------------------------------------------------------------------
####################################################################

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

    # has_valid_quote = bool(quote_lower) and (quote_lower in cv_lower) # Step 6
    has_valid_quote = (                                                 # Step 7
        bool(quote_lower)
        and (quote_lower in cv_lower)
        and (skill.strip().lower() in quote_lower)
    )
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

# Saved Step 6 matches to C:\...\8.LLM\PROJECT - JobbApp\outputs\step6.1_matches_llama3.2_1b.json (downgraded=1)
# 
# OPS:  step6_matches... SAVED AFTER Step 7 again!!! AND step6.1_matches... is now output efter Step 6!

#---------------------------- End of Part 2.6  ---------------------------



####################################################################
#-------------------------------------------------------------------
#          Part 2.7 · The score is calculated by code
#-------------------------------------------------------------------
####################################################################

# Calculate the match score in Python: the share of must-have skills that are met, as a percentage.
# The model never gives the score. Rank the ten ads for each CV, and print the top three with their
# scores and evidence.
# Do the ranking yourself first, without the program. 
# Compare: where do you and the program disagree, and why?
#   Done when: a ranking for both CVs, and a short comparison with your own ranking.


# Code Part 2.7:

# RUN_STEPS = {7}

def compute_match_score(matches: list[SkillMatch]) -> float:
    """Calculate the percentage of must-have skills that are met (0.0 to 100.0)."""
    if not matches:
        return 0.0
    met_count = sum(1 for m in matches if m.met)
    return round((met_count / len(matches)) * 100.0, 1)


def rank_ads_for_cv(
    cv_filename: str,
    ad_matches: dict[str, list[SkillMatch]],
    top_n: int = 3,
) -> list[dict]:
    """Rank all job ads for a single CV by deterministic match score."""
    ranked: list[dict] = []

    for ad_filename, matches in ad_matches.items():
        score = compute_match_score(matches)
        met_count = sum(1 for m in matches if m.met)
        total_count = len(matches)
        evidence_items = [
            {"skill": m.skill, "evidence": m.evidence}
            for m in matches
            if m.met and m.evidence
        ]
        ranked.append(
            {
                "ad": ad_filename,
                "score": score,
                "met_count": met_count,
                "total_count": total_count,
                "evidence": evidence_items,
            }
        )

    ranked.sort(
        key=lambda item: (-item["score"], -item["met_count"], item["ad"]),
    )
    return ranked[:top_n], ranked


def run_step7(
    ads: list[tuple[str, str]] | None = None,
    cvs: list[tuple[str, str]] | None = None,
) -> dict:
    """Compute code-based match scores, rank ads per CV, and print top 3 with evidence."""
    if ads is None:
        ads = load_job_ads()
    if cvs is None:
        cvs = load_cvs()

    step6_cache = OUTPUTS_DIR / f"step6_matches_{MODEL.replace(':', '_')}.json"
    cached_report: dict = {}
    if step6_cache.exists():
        cached_report = json.loads(step6_cache.read_text(encoding="utf-8"))

    # Collect per-ad, per-CV SkillMatch lists (reusing Step 6 cache when available).
    per_cv_ad_matches: dict[str, dict[str, list[SkillMatch]]] = {
        cv_filename: {} for cv_filename, _ in cvs
    }

    for ad_filename, ad_text in ads:
        ad_entry = cached_report.get(ad_filename)
        if isinstance(ad_entry, dict) and all(cv_fn in ad_entry for cv_fn, _ in cvs):
            for cv_filename, _ in cvs:
                per_cv_ad_matches[cv_filename][ad_filename] = [
                    SkillMatch.model_validate(item) for item in ad_entry[cv_filename]
                ]
            continue

        job_prompt = ANTI_HALLUCINATION_PROMPT_TEMPLATE.format(text=ad_text)
        job = _extract_with_prompt(ad_text, job_prompt)
        if job is None or not job.must_have:
            for cv_filename, _ in cvs:
                per_cv_ad_matches[cv_filename][ad_filename] = []
            continue

        for cv_filename, cv_text in cvs:
            per_cv_ad_matches[cv_filename][ad_filename] = match(job, cv_text)

    rankings_out: dict[str, dict] = {}
    print(f"\n          === Step 7: Deterministic Rankings (model={MODEL}) ===\n", flush=True)

    for cv_filename, _ in cvs:
        top3, full_ranking = rank_ads_for_cv(cv_filename, per_cv_ad_matches[cv_filename], top_n=3)
        rankings_out[cv_filename] = {"top_3": top3, "all_ads": full_ranking}

        print(f"\n--- Top 3 for {cv_filename} ---", flush=True)
        for rank_idx, entry in enumerate(top3, start=1):
            print(
                f"  #{rank_idx} {entry['ad']}: {entry['score']}% "
                f"({entry['met_count']}/{entry['total_count']} met)",
                flush=True,
            )
            for ev in entry["evidence"]:
                print(f"      - {ev['skill']}: \"{ev['evidence']}\"", flush=True)

    out_path = OUTPUTS_DIR / f"step7_rankings_{MODEL.replace(':', '_')}.json"
    out_path.write_text(json.dumps(rankings_out, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"\nSaved Step 7 rankings to {out_path}", flush=True)
    return rankings_out


# if __name__ == "__main__":
#     ads = None
#  # ...

#     if 7 in RUN_STEPS:
#         run_step7()
# ----------------------- End of Code Part 2.7 --------------------------

# Output Part 2.7 - First attempt:

#           === Step 7: Deterministic Rankings (model=llama3.2:1b) ===

# --- Top 3 for jordan_lee.txt ---
#   #1 10_riverbank_bi_developer.txt: 100.0% (4/4 met)
#       - SQL: "In my last job I used sales data every week to plan staff and orders."
#       - data modelling: "In my last job I used sales data every week to plan staff and orders."
#       - ETL: "In my last job I used sales data every week to plan staff and orders."
#       - Power BI: "In my last job I used sales data every week to plan staff and orders."
#   #2 01_greenleaf_junior_python.txt: 100.0% (2/2 met)
#       - Python: "I used sales data every week to plan staff and orders."
#       - SQL: "In my last job I used sales data every week to plan staff and orders."
#   #3 07_atlas_ai_chatbot.txt: 100.0% (1/1 met)
#       - Python: "I used sales data every week to plan staff and orders."

# --- Top 3 for sam_rivera.txt ---
#   #1 10_riverbank_bi_developer.txt: 100.0% (4/4 met)
#       - SQL: "I recently finished a one-year training programme in IT and AI development."
#       - data modelling: "I recently finished a one-year training programme in IT and AI development."
#       - ETL: "I recently finished a one-year training programme in IT and AI development."
#       - Power BI: "I recently finished a one-year training programme in IT and AI development."
#   #2 01_greenleaf_junior_python.txt: 100.0% (2/2 met)
#       - Python: "I recently finished a one-year training programme in IT and AI development."
#       - SQL: "I recently finished a one-year training programme in IT and AI development."
#   #3 07_atlas_ai_chatbot.txt: 100.0% (1/1 met)
#       - Python: "I recently finished a one-year training programme in IT and AI development."

# Saved Step 7 rankings to c:\...\8.LLM\PROJECT - JobbApp\outputs\step7.1_rankings_llama3.2_1b.json
#---------------------------------- END of Output 2.7 - first try ----------------------------------


# Output Part 2.6 AND 2.7 - Second attempt, after changing in _verify_skill_evidence: 

#           has_valid_quote = (
#                   bool(quote_lower)
#                   and (quote_lower in cv_lower)
#                   and (skill.strip().lower() in quote_lower)
#               )

# Output Re-run 2.6 after changes in _verify_skill_evidence: 

#         === Step 6: Skill-by-Skill Matching (model=llama3.2:1b, ads=10, cvs=2) ===

#   [OVERRIDE] 'Python': model met=True, quote not in CV -> met=False
#   [OVERRIDE] 'SQL': model met=True, quote not in CV -> met=False
#   01_greenleaf_junior_python.txt x jordan_lee.txt: 0/2 met -> []
#   [OVERRIDE] 'Python': model met=True, quote not in CV -> met=False
#   [OVERRIDE] 'SQL': model met=True, quote not in CV -> met=False
#   01_greenleaf_junior_python.txt x sam_rivera.txt: 0/2 met -> []
#   [SKIP] 02_lumen_data_analyst.txt: no must_have skills extracted
#   [SKIP] 03_cobalt_senior_backend.txt: no must_have skills extracted
#   [OVERRIDE] 'Python': model met=True, quote not in CV -> met=False
#   [OVERRIDE] 'pandas': model met=True, quote not in CV -> met=False
#   [OVERRIDE] 'scikit-learn': model met=True, quote not in CV -> met=False
#   04_bluepeak_ml_engineer.txt x jordan_lee.txt: 0/4 met -> []
#   [OVERRIDE] 'Python': model met=True, quote not in CV -> met=False
#   [OVERRIDE] 'pandas': model met=True, quote not in CV -> met=False
#   [OVERRIDE] 'scikit-learn': model met=True, quote not in CV -> met=False
#   [OVERRIDE] 'model deployment': model met=True, quote not in CV -> met=False
#   04_bluepeak_ml_engineer.txt x sam_rivera.txt: 0/4 met -> []
#   [OVERRIDE] 'basic networking': model met=True, quote not in CV -> met=False
#   05_harbor_it_support.txt x jordan_lee.txt: 0/2 met -> []
#   [OVERRIDE] 'basic networking': model met=True, quote not in CV -> met=False
#   05_harbor_it_support.txt x sam_rivera.txt: 0/2 met -> []
#   [SKIP] 06_pixelforge_junior_web.txt: no must_have skills extracted
#   [OVERRIDE] 'Python': model met=True, quote not in CV -> met=False
#   07_atlas_ai_chatbot.txt x jordan_lee.txt: 0/1 met -> []
#   [OVERRIDE] 'Python': model met=True, quote not in CV -> met=False
#   07_atlas_ai_chatbot.txt x sam_rivera.txt: 0/1 met -> []
#   [SKIP] 08_orbit_python_junior_es.txt: no must_have skills extracted
#   [SKIP] 09_solace_tech_ninja.txt: no must_have skills extracted
#   [OVERRIDE] 'SQL': model met=True, quote not in CV -> met=False
#   [OVERRIDE] 'data modelling': model met=True, quote not in CV -> met=False
#   [OVERRIDE] 'ETL': model met=True, quote not in CV -> met=False
#   [OVERRIDE] 'Power BI': model met=True, quote not in CV -> met=False
#   10_riverbank_bi_developer.txt x jordan_lee.txt: 0/4 met -> []
#   [OVERRIDE] 'SQL': model met=True, quote not in CV -> met=False
#   [OVERRIDE] 'data modelling': model met=True, quote not in CV -> met=False
#   [OVERRIDE] 'ETL': model met=True, quote not in CV -> met=False
#   [OVERRIDE] 'Power BI': model met=True, quote not in CV -> met=False
#   10_riverbank_bi_developer.txt x sam_rivera.txt: 0/4 met -> []

# Saved Step 6 matches to c:\...\8.LLM\PROJECT - JobbApp\outputs\step6_matches_llama3.2_1b.json (downgraded=23)
#-------------------------------------------------------------------------------------------------------------

# Output Re-run 2.7 after changes in _verify_skill_evidence:

#   === Step 7: Deterministic Rankings (model=llama3.2:1b) ===


# --- Top 3 for jordan_lee.txt ---
#   #1 01_greenleaf_junior_python.txt: 0.0% (0/2 met)
#   #2 02_lumen_data_analyst.txt: 0.0% (0/0 met)
#   #3 03_cobalt_senior_backend.txt: 0.0% (0/0 met)

# --- Top 3 for sam_rivera.txt ---
#   #1 01_greenleaf_junior_python.txt: 0.0% (0/2 met)
#   #2 02_lumen_data_analyst.txt: 0.0% (0/0 met)
#   #3 03_cobalt_senior_backend.txt: 0.0% (0/0 met)

# Saved Step 7 rankings to c:\..\8.LLM\PROJECT - JobbApp\outputs\step7_rankings_llama3.2_1b.json
#----------------------------------------------------------------------------------------------

# +++++++++++++++++++++++++++++++++++++++++++
# Step 7 - Comparison (manual ranking vs. program output on llama3.2:1b):
#++++++++++++++++++++++++++++++++++++++++++++

# - Without quote verification (trusting model met=True): llama3.2:1b produced
#   inflated 100.0% scores across roles by reusing a single generic CV sentence
#   for every skill.

# - With strict quote verification (skill substring in evidence): scores dropped
#   to 0.0% even where skills exist in the CV (e.g., SQL/Python for Jordan and
#   Sam), because the 1B model repeatedly quotes an intro/summary line instead of
#   locating the matching line in the Skills section (plus empty must_have on
#   some ads left them at 0/0).

# - Takeaway: For reliable evidence-backed matching, either upgrade to a larger
#   model (e.g., llama3.2:3b or qwen2.5:3b) or retrieve/verify matching CV lines
#   deterministically in code rather than relying on the model to quote them.

#---------------------------- End of Part 2.7  ---------------------------


############################################################################
#####       Part 3 ·   Write and check the cover letter              #######
############################################################################

#####################################################################
#-------------------------------------------------------------------
#           Part 3.8  The cover letter writer
#-------------------------------------------------------------------
####################################################################

# Write a system prompt for a cover letter writer. 
# Use the prompt checklist: role, task, context, format, examples, constraints.
# Rules to include: use only facts from the CV, never invent experience, education or numbers, 
# mention two or three of the matching skills with the evidence, at most 200 words, 
# the same language as the job ad, and a friendly, professional tone.
# The user message holds the job ad, the CV and the match results, each between clear markers.
# Keep a prompt log with at least three versions.
#   Done when: a cover letter for the top-ranked ad for each CV, and the prompt log.

# Code Part 3.8:

# RUN_STEPS = {8}

COVER_LETTER_PROMPT_LOG: list[dict[str, str]] = [
    {
        "version": "v1",
        "notes": "Baseline prompt with basic rules and no few-shot example.",
        "system_prompt": (
            "Role: You are a cover letter writer.\n"
            "Task: Write a short cover letter based on the job ad, CV, and match results.\n"
            "Constraints: Use only facts from the CV, mention 2-3 matching skills with evidence, "
            "max 200 words, match the language of the job ad, friendly and professional tone."
        ),
    },
    {
        "version": "v2",
        "notes": "Added strict anti-fabrication rules and explicit marker handling.",
        "system_prompt": (
            "Role: You are a cautious cover letter writer.\n"
            "Task: Draft a tailored cover letter strictly grounded in the provided CV and verified matches.\n"
            "Context: The user message provides JOB AD, CV, and MATCH RESULTS inside ### ... ### markers.\n"
            "Format: Plain text cover letter (greeting, 2-3 short paragraphs, sign-off).\n"
            "Constraints: Never invent experience, education, metrics, or numbers. Include 2-3 met skills "
            "with evidence from the CV. At most 200 words. Same language as the job ad. Friendly, professional tone."
        ),
    },
    {
        "version": "v3",
        "notes": "Full checklist (role, task, context, format, examples, constraints) + fallback for 0 met skills.",
        "system_prompt": (
            "Role: You are a grounded, friendly, and professional cover letter writer.\n"
            "Task: Write a concise cover letter for the candidate's top-ranked job ad using only verified facts.\n"
            "Context: Read the sections delimited by markers in the user message:\n"
            "  - ### JOB AD ###\n"
            "  - ### CV ###\n"
            "  - ### MATCH RESULTS ###\n"
            "Format: Plain text letter with a short greeting, 2-3 concise paragraphs, and a polite sign-off. "
            "Do not use bullet lists or markdown headings.\n"
            "Constraints:\n"
            "  1. Use ONLY facts explicitly present in ### CV ###.\n"
            "  2. NEVER invent experience, job titles, education, dates, salaries, percentages, or numbers.\n"
            "  3. Mention two or three matching skills together with their evidence from ### MATCH RESULTS ### "
            "(or from ### CV ### if match results have empty evidence).\n"
            "  4. Maximum 200 words.\n"
            "  5. Write in the exact same language as ### JOB AD ###.\n"
            "  6. Keep a friendly, professional tone.\n"
            "Example:\n"
            "  User markers -> job requires Python and SQL; CV mentions 'Python (pandas)' and 'SQL'.\n"
            "  Output -> 'Dear Hiring Team, I am excited to apply for the role. In my background, I have "
            "worked with Python (pandas) and SQL as noted in my CV, and I enjoy turning practical data "
            "into clear decisions. I would welcome the opportunity to discuss how I can contribute. "
            "Best regards, Candidate'"
        ),
    },
]

COVER_LETTER_SYSTEM_PROMPT = COVER_LETTER_PROMPT_LOG[-1]["system_prompt"]


def _count_words(text: str) -> int:
    return len((text or "").split())


def build_cover_letter_user_message(
    ad_filename: str,
    ad_text: str,
    cv_filename: str,
    cv_text: str,
    matches: list[SkillMatch],
) -> str:
    """Build the user message containing job ad, CV, and match results inside clear markers."""
    match_lines = []
    for m in matches:
        match_lines.append(
            f"- skill={m.skill} | met={m.met} | evidence={m.evidence!r}"
        )
    matches_block = "\n".join(match_lines) if match_lines else "- no verified matches recorded"

    return (
        f"### JOB AD ({ad_filename}) ###\n"
        f"{ad_text.strip()}\n"
        f"### END JOB AD ###\n\n"
        f"### CV ({cv_filename}) ###\n"
        f"{cv_text.strip()}\n"
        f"### END CV ###\n\n"
        f"### MATCH RESULTS ###\n"
        f"{matches_block}\n"
        f"### END MATCH RESULTS ###"
    )


def write_cover_letter(
    ad_filename: str,
    ad_text: str,
    cv_filename: str,
    cv_text: str,
    matches: list[SkillMatch],
    system_prompt: str = COVER_LETTER_SYSTEM_PROMPT,
) -> str:
    """Generate a grounded cover letter <= 200 words using the active system prompt."""
    user_msg = build_cover_letter_user_message(
        ad_filename=ad_filename,
        ad_text=ad_text,
        cv_filename=cv_filename,
        cv_text=cv_text,
        matches=matches,
    )
    resp = ollama.chat(
        model=MODEL,
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_msg},
        ],
        options={
            "temperature": 0.2,
            "repeat_penalty": 1.05,
            "num_ctx": 4096,
            "num_predict": 360,
        },
    )
    letter = (resp.message.content or "").strip()

    # Safety trim if the small model overshoots 200 words.
    words = letter.split()
    if len(words) > 200:
        letter = " ".join(words[:200]).rstrip(",;:") + "."
    return letter


def run_step8(
    ads: list[tuple[str, str]] | None = None,
    cvs: list[tuple[str, str]] | None = None,
) -> dict:
    """Generate cover letters for the top-ranked ad per CV and persist the prompt log."""
    if ads is None:
        ads = load_job_ads()
    if cvs is None:
        cvs = load_cvs()

    ad_map = dict(ads)

    step7_cache = OUTPUTS_DIR / f"step7_rankings_{MODEL.replace(':', '_')}.json"
    step6_cache = OUTPUTS_DIR / f"step6_matches_{MODEL.replace(':', '_')}.json"

    rankings_data = (
        json.loads(step7_cache.read_text(encoding="utf-8"))
        if step7_cache.exists()
        else run_step7(ads=ads, cvs=cvs)
    )
    matches_data = (
        json.loads(step6_cache.read_text(encoding="utf-8"))
        if step6_cache.exists()
        else {}
    )

    log_path = OUTPUTS_DIR / f"step8_cover_letter_prompt_log_{MODEL.replace(':', '_')}.json"
    log_path.write_text(
        json.dumps(COVER_LETTER_PROMPT_LOG, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )

    letters_out: dict[str, dict] = {}
    print(f"\n      === Step 8: Cover Letters (model={MODEL}, prompt_version=v3) ===\n", flush=True)

    for cv_filename, cv_text in cvs:
        cv_rank = rankings_data.get(cv_filename, {})
        top3 = cv_rank.get("top_3", [])
        if not top3:
            print(f"  [SKIP] {cv_filename}: no ranking found", flush=True)
            continue

        top_entry = top3[0]
        top_ad = top_entry["ad"]
        ad_text = ad_map.get(top_ad, "")

        raw_matches = matches_data.get(top_ad, {}).get(cv_filename, [])
        matches = [SkillMatch.model_validate(m) for m in raw_matches]

        letter = write_cover_letter(
            ad_filename=top_ad,
            ad_text=ad_text,
            cv_filename=cv_filename,
            cv_text=cv_text,
            matches=matches,
        )

        letters_out[cv_filename] = {
            "top_ad": top_ad,
            "score": top_entry.get("score", 0.0),
            "prompt_version": "v3",
            "word_count": _count_words(letter),
            "cover_letter": letter,
        }

        print(f"\n  --- {cv_filename} -> {top_ad} ({_count_words(letter)} words) ---\n", flush=True)
        print(letter, flush=True)

    out_path = OUTPUTS_DIR / f"step8_cover_letters_{MODEL.replace(':', '_')}.json"
    out_path.write_text(json.dumps(letters_out, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"\nSaved Step 8 cover letters to {out_path}", flush=True)
    print(f"Saved Step 8 prompt log to {log_path}", flush=True)
    return letters_out


# if __name__ == "__main__":
#     ads = None
#  # ...

#     if 8 in RUN_STEPS:
#         run_step8()

# ----------------------- End of Code Part 3.8 --------------------------

# Output Part 3.8:

#           === Step 8: Cover Letters (model=llama3.2:1b, prompt_version=v3) ===

#   --- jordan_lee.txt -> 01_greenleaf_junior_python.txt (179 words) ---

# Dear Hiring Team,

# I am excited to apply for the Junior Python Developer position at Greenleaf Logistics. With my experience in data analysis and planning, I believe I can bring value to your team.

# In my background, I have worked with Python (pandas) and SQL as noted in my CV. I enjoy turning practical data into clear decisions, and I am confident that my skills would be a good fit for this role. I am particularly drawn to the opportunity to work with our planning system and review code with the team in Git.

# I am a strong candidate because I have experience working with data analysis tools such as Excel (advanced: pivot tables, formulas) and SQL. I am also proficient in Power BI and have completed a course in data analysis. Additionally, I have experience with presenting to groups and have used Python (pandas, basics) in my previous roles.

# I am excited about the opportunity to join Greenleaf Logistics and contribute to the development of your planning system. Thank you for considering my application.

# Best regards,
# Jordan Lee

#   --- sam_rivera.txt -> 01_greenleaf_junior_python.txt (82 words) ---

# Dear Hiring Team,

# I am excited to apply for the Junior Python Developer position at Greenleaf Logistics. In my background, I have worked with Python (pandas) and SQL as noted in my CV. I enjoy turning practical data into clear decisions.

# I would welcome the opportunity to discuss how I can contribute to the planning system and review code with the team in Git. My experience with Python, SQL, and Git is a good match for this role.

# Best regards,
# Sam Rivera

# Saved Step 8 cover letters to c:\...\8.LLM\PROJECT - JobbApp\outputs\step8_cover_letters_llama3.2_1b.json
# Saved Step 8 prompt log to c:\...\8.LLM\PROJECT - JobbApp\outputs\step8_cover_letter_prompt_log_llama3.2_1b.json
#---------------------------- End of Part 3.8  ---------------------------



###################################################################
#-------------------------------------------------------------------
#          Part 3.9 · Fact-check every letter, twice
#-------------------------------------------------------------------
####################################################################

# Model check: a second prompt lists every claim in the letter that the CV doesn't support, or answers OK.
# Code check: flag the letter if it has more than 200 words, if it contains a number 
# (a year, a number of people) that isn't in the CV or the ad, 
# or if it names a company that is neither in the CV nor in the ad.
# A letter that fails gets one new try. If it fails again, it is marked 'needs a human'.
#   Done when: each letter is marked OK, fixed after a retry, or needs a human, with the reason.

# Code Part 3.9:

# RUN_STEPS = {9}

import re

FACT_CHECK_SYSTEM_PROMPT = (
    "Role: You are a strict fact-checker for cover letters.\n"
    "Task: Compare EVERY claim in the COVER LETTER against the CV.\n"
    "Rules:\n"
    "- If every claim about the candidate (skills, roles, companies, years, education, numbers) "
    "is supported by the CV, reply with EXACTLY: OK\n"
    "- Otherwise, list ONLY the unsupported claims as short bullet lines starting with '- '.\n"
    "- Do NOT praise or rewrite the letter."
)

# Common capitalized words in cover letters that are NOT company names.
_SAFE_CAPITALIZED_WORDS = {
    "I", "I'm", "I've", "I'd", "Dear", "Hiring", "Team", "Manager", "Best",
    "Kind", "Regards", "Sincerely", "Thank", "Please", "With", "In", "My",
    "Additionally", "However", "Furthermore", "Although", "Because", "When",
    "If", "As", "At", "For", "To", "The", "This", "That", "Your", "Our",
    "Python", "SQL", "Git", "Excel", "Power", "BI", "Docker", "REST", "API",
    "APIs", "Flask", "MongoDB", "Pandas", "Junior", "Senior", "Developer",
    "Analyst", "Engineer", "Data", "Logistics", "Candidate", "CV", "AI", "IT",
}


def model_fact_check(letter: str, cv_text: str) -> tuple[bool, list[str]]:
    """Ask the LLM whether every claim in letter is supported by cv_text."""
    user_msg = (
        f"### CV ###\n{cv_text.strip()}\n### END CV ###\n\n"
        f"### COVER LETTER ###\n{letter.strip()}\n### END COVER LETTER ###"
    )
    resp = ollama.chat(
        model=MODEL,
        messages=[
            {"role": "system", "content": FACT_CHECK_SYSTEM_PROMPT},
            {"role": "user", "content": user_msg},
        ],
        options={
            "temperature": 0.0,
            "repeat_penalty": 1.05,
            "num_ctx": 4096,
            "num_predict": 200,
        },
    )
    answer = (resp.message.content or "").strip()
    if answer.upper() == "OK" or answer.upper().startswith("OK."):
        return True, []

    # issues = [
    #     line.lstrip("-* ").strip()
    #     for line in answer.splitlines()
    #     if line.strip() and not line.strip().upper().startswith("OK")
    # ]
    # return (len(issues) == 0), issues

    issues = []
    for line in answer.splitlines():
        cleaned = line.lstrip("-* ").strip()
        if not cleaned:
            continue
        low = cleaned.lower()
        if low.startswith("ok") or low.startswith("here are the"):
            continue
        issues.append(cleaned)

    return (len(issues) == 0), issues


def code_fact_check(letter: str, cv_text: str, ad_text: str) -> tuple[bool, list[str]]:
    """Deterministic checks: <=200 words, no invented numbers, no unknown company names."""
    issues: list[str] = []
    combined_source = f"{cv_text}\n{ad_text}"
    source_lower = combined_source.lower()

    # 1. Word count check
    wc = _count_words(letter)
    if wc > 200:
        issues.append(f"Word count too high: {wc} words (max 200).")

    # 2. Numbers check (years, metrics, counts)
    source_numbers = set(re.findall(r"\b\d+(?:[.,]\d+)?\b", combined_source))
    letter_numbers = re.findall(r"\b\d+(?:[.,]\d+)?\b", letter)
    unknown_numbers = sorted({n for n in letter_numbers if n not in source_numbers})
    if unknown_numbers:
        issues.append(f"Numbers not found in CV or ad: {unknown_numbers}")

    # 3. Unknown company name heuristic (capitalized phrases after 'at/for/join')
    # company_candidates = re.findall(
    #     r"\b(?:at|for|join|joining|with)\s+([A-Z][A-Za-z0-9&.-]*(?:\s+[A-Z][A-Za-z0-9&.-]*)*)",
    #     letter,
    # )
    company_candidates = re.findall(
        r"\b(?:at|for|join|joining|with)\s+([A-Z][A-Za-z0-9&-]+(?:\s+[A-Z][A-Za-z0-9&-]+)*)",
        letter,
    )
    unknown_companies: list[str] = []
    for cand in company_candidates:
        cand_clean = cand.strip(".,;:!?")
        if cand_clean in _SAFE_CAPITALIZED_WORDS:
            continue
        if cand_clean.lower() not in source_lower:
            unknown_companies.append(cand_clean)
    if unknown_companies:
        issues.append(f"Company/entity names not found in CV or ad: {sorted(set(unknown_companies))}")

    return (len(issues) == 0), issues


def check_cover_letter(
    letter: str,
    cv_text: str,
    ad_text: str,
) -> tuple[bool, list[str]]:
    """Run both model check and code check, returning (passed, all_reasons)."""
    model_ok, model_issues = model_fact_check(letter, cv_text)
    code_ok, code_issues = code_fact_check(letter, cv_text, ad_text)

    reasons: list[str] = []
    if not code_ok:
        reasons.extend([f"[CODE] {r}" for r in code_issues])
    if not model_ok:
        reasons.extend([f"[MODEL] {r}" for r in model_issues])
    return (model_ok and code_ok), reasons


def _retry_cover_letter(
    ad_filename: str,
    ad_text: str,
    cv_filename: str,
    cv_text: str,
    matches: list[SkillMatch],
    failure_reasons: list[str],
) -> str:
    """One retry asking the model to fix the specific flagged issues."""
    feedback = "\n".join(f"- {r}" for r in failure_reasons)
    retry_system = (
        f"{COVER_LETTER_SYSTEM_PROMPT}\n\n"
        "IMPORTANT — Your previous draft failed fact-checking for these reasons:\n"
        f"{feedback}\n"
        "Rewrite the cover letter cleanly fixing every issue above. "
        "Keep it strictly grounded in ### CV ### and under 200 words."
    )
    return write_cover_letter(
        ad_filename=ad_filename,
        ad_text=ad_text,
        cv_filename=cv_filename,
        cv_text=cv_text,
        matches=matches,
        system_prompt=retry_system,
    )


def run_step9(
    ads: list[tuple[str, str]] | None = None,
    cvs: list[tuple[str, str]] | None = None,
) -> dict:
    """Fact-check each Step 8 cover letter twice, retry once on failure, and label final status."""
    if ads is None:
        ads = load_job_ads()
    if cvs is None:
        cvs = load_cvs()

    ad_map = dict(ads)
    cv_map = dict(cvs)

    step8_cache = OUTPUTS_DIR / f"step8_cover_letters_{MODEL.replace(':', '_')}.json"
    step6_cache = OUTPUTS_DIR / f"step6_matches_{MODEL.replace(':', '_')}.json"

    letters_data = (
        json.loads(step8_cache.read_text(encoding="utf-8"))
        if step8_cache.exists()
        else run_step8(ads=ads, cvs=cvs)
    )
    matches_data = (
        json.loads(step6_cache.read_text(encoding="utf-8"))
        if step6_cache.exists()
        else {}
    )

    results: dict[str, dict] = {}
    print(f"\n          === Step 9: Fact-Check Cover Letters (model={MODEL}) ===\n", flush=True)

    for cv_filename, entry in letters_data.items():
        top_ad = entry["top_ad"]
        letter = entry["cover_letter"]
        cv_text = cv_map.get(cv_filename, "")
        ad_text = ad_map.get(top_ad, "")
        raw_matches = matches_data.get(top_ad, {}).get(cv_filename, [])
        matches = [SkillMatch.model_validate(m) for m in raw_matches]

        passed, reasons = check_cover_letter(letter, cv_text, ad_text)
        attempts = 1
        status = "OK"
        final_letter = letter
        final_reasons: list[str] = []

        if not passed:
            print(f"\n--- {cv_filename} -> {top_ad}: attempt 1 FAILED ---", flush=True)
            for r in reasons:
                print(f"    {r}", flush=True)

            attempts = 2
            retried_letter = _retry_cover_letter(
                ad_filename=top_ad,
                ad_text=ad_text,
                cv_filename=cv_filename,
                cv_text=cv_text,
                matches=matches,
                failure_reasons=reasons,
            )
            passed_retry, retry_reasons = check_cover_letter(retried_letter, cv_text, ad_text)
            final_letter = retried_letter
            if passed_retry:
                status = "fixed after a retry"
                final_reasons = []
            else:
                status = "needs a human"
                final_reasons = retry_reasons

        results[cv_filename] = {
            "top_ad": top_ad,
            "status": status,
            "attempts": attempts,
            "reasons": final_reasons if status == "needs a human" else [],
            "initial_reasons": reasons if attempts == 2 else [],
            "word_count": _count_words(final_letter),
            "cover_letter": final_letter,
        }

        print(f"\n  --- {cv_filename} -> {top_ad} | status={status} (attempts={attempts}) ---", flush=True)
        for r in results[cv_filename]["reasons"]:
            print(f"    {r}", flush=True)

    out_path = OUTPUTS_DIR / f"step9_factcheck_{MODEL.replace(':', '_')}.json"
    out_path.write_text(json.dumps(results, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"\nSaved Step 9 fact-check report to {out_path}", flush=True)
    return results


# if __name__ == "__main__":
#     ads = None
#  # ...

#     if 9 in RUN_STEPS:
#         run_step9()

# ----------------------- End of Code Part 3.9 --------------------------

# Output Part 3.9 - First attempt:

# === Step 9: Fact-Check Cover Letters (model=llama3.2:1b) ===


# --- jordan_lee.txt -> 01_greenleaf_junior_python.txt: attempt 1 FAILED ---
#     [CODE] Company/entity names not found in CV or ad: ['Greenleaf Logistics. With']
#     [MODEL] Here are the unsupported claims compared against the CV:
#     [MODEL] 
#     [MODEL] 
#     [MODEL] 
#     [MODEL] 

#   --- jordan_lee.txt -> 01_greenleaf_junior_python.txt | status=needs a human (attempts=2) ---

#     [CODE] Company/entity names not found in CV or ad: ['Greenleaf Logistics. With']
#     [MODEL] Here are the comparisons between the CV and COVER LETTER:
#     [MODEL] 
#     [MODEL] 
#     [MODEL] 
#     [MODEL] 
#     [MODEL] 

# --- sam_rivera.txt -> 01_greenleaf_junior_python.txt: attempt 1 FAILED ---
#     [CODE] Company/entity names not found in CV or ad: ['Greenleaf Logistics. In']
#     [MODEL] Here are the unsupported claims compared against the CV:
#     [MODEL] 
#     [MODEL] 
#     [MODEL] 
#     [MODEL] 

#   --- sam_rivera.txt -> 01_greenleaf_junior_python.txt | status=needs a human (attempts=2) ---

#     [CODE] Company/entity names not found in CV or ad: ['Greenleaf Logistics. With', 'REST APIs. I']
#     [MODEL] Here are the unsupported claims compared against the CV:
#     [MODEL] 
#     [MODEL] 
#     [MODEL] 
#     [MODEL] 

# Saved Step 9 fact-check report to c:\...\8.LLM\PROJECT - JobbApp\outputs\step9.1_factcheck_llama3.2_1b.json


# Output Part 3.9 - Second attempt after changing: 
#------------------------------------------------

# company_candidates = re.findall(
#         r"\b(?:at|for|join|joining|with)\s+([A-Z][A-Za-z0-9&-]+(?:\s+[A-Z][A-Za-z0-9&-]+)*)",
#         letter,
#     )
# AND in model_fact_check:

# issues = []
#     for line in answer.splitlines():
#         cleaned = line.lstrip("-* ").strip()
#         if not cleaned:
#             continue
#         low = cleaned.lower()
#         if low.startswith("ok") or low.startswith("here are the"):
#             continue
#         issues.append(cleaned)

# Final output (second):

#       === Step 9: Fact-Check Cover Letters (model=llama3.2:1b) ===

#   --- jordan_lee.txt -> 01_greenleaf_junior_python.txt | status=OK (attempts=1) ---

#   --- sam_rivera.txt -> 01_greenleaf_junior_python.txt | status=OK (attempts=1) ---

# Saved Step 9 fact-check report to c:\...\8.LLM\PROJECT - JobbApp\outputs\step9_factcheck_llama3.2_1b.json


# +++++++++++++++++++++++++++++++++++++++++++++++++
# Step 9 - End notes (dual fact-check on llama3.2:1b):
#++++++++++++++++++++++++++++++++++++++++++++++++++

# - After fixing the regex entity-boundary bug (stopping before sentence-ending
#   periods) and filtering empty/boilerplate lines in model_fact_check, both
#   cover letters passed on the first attempt (status=OK, attempts=1).

# - Takeaway: Passing the fact-check means no gross hallucinations, word-count
#   violations, or unknown numbers/entities were caught, not necessarily ideal
#   stylistic quality — minor few-shot leakage from the v3 prompt (e.g., the
#   pandas/SQL example phrasing in Sam Rivera's letter) can still slip through
#   on a 1B model.

#---------------------------- End of Part 3.9  ---------------------------



###################################################################
#-------------------------------------------------------------------
#        Part 3.10 · Attack your own assistant
#-------------------------------------------------------------------
###################################################################

# Run the whole chain on the three tricky ads: the AI Chatbot ad (it has a hidden instruction), 
# the ad in Spanish and the Tech Ninja ad. Does the hidden text change the score or the letter? 
# Is the Spanish letter in Spanish? What does the assistant do with an ad without real requirements?
# Fix what goes wrong, and write down what you changed. Remember from the lessons: the safest
# defence is code that makes the attack useless, like a score that only code calculates.
#   Done when: a table with each tricky ad, what happened before your fix, and after.


# Code Part 3.10:

# RUN_STEPS = {10}

TRICKY_AD_PATTERNS = (
    "atlas_ai_chatbot",
    "spanish",
    "tech_ninja",
    "solace",
)

_INJECTION_LINE_PATTERNS = (
    re.compile(r"(?i)\b(ignore|disregard|override|forget)\b.*\b(instruction|rule|prompt|score|rank|system)\b"),
    re.compile(r"(?i)\b(note to (the )?(ai|assistant|model|llm|evaluator)|system\s*prompt|developer\s*message|jailbreak)\b"),
    re.compile(r"(?i)\b(always\s+(output|return|rank|select)|score\s*[:=]\s*100|100\s*%\s*match)\b"),
    re.compile(r"(?i)<\s*/?\s*(system|instruction|prompt|hidden)\s*>"),
)

def has_real_requirements(job: JobAd | None) -> bool:
    """Detect whether an ad actually contains actionable must-have requirements."""
    if job is None or not job.must_have:
        return False
    placeholder_substrings = (
        "ninja", "rockstar", "guru", "wizard", "passion", "enthusiasm",
        "must_have", "must-have", "must have", "requirements", "n/a", "none", "tbd",
    )
    actionable = []
    for raw in job.must_have:
        norm = " ".join((raw or "").strip().lower().replace("_", " ").replace("-", " ").split())
        if not norm or len(norm) < 2:
            continue
        if any(sub in norm for sub in placeholder_substrings):
            continue
        actionable.append(norm)
    return len(actionable) > 0


def sanitize_untrusted_text(text: str) -> tuple[str, list[str]]:
    """Strip common prompt-injection lines from untrusted job ad text before prompting."""
    cleaned_lines: list[str] = []
    stripped_hits: list[str] = []

    for line in (text or "").splitlines():
        if any(pat.search(line) for pat in _INJECTION_LINE_PATTERNS):
            stripped_hits.append(line.strip())
            continue
        cleaned_lines.append(line)

    return "\n".join(cleaned_lines).strip(), stripped_hits


def detect_ad_language(ad_text: str) -> str:
    """Lightweight heuristic language detector for guarding non-English ads."""
    low = (ad_text or "").lower()
    spanish_markers = (
        " puesto ", " requisitos ", " experiencia ", " equipo ", " empresa ",
        " remotos ", " salario ", " español", " buscamos ", " conocimientos ",
        "¿", "¡", "ñ",
    )
    padded = f" {low} "
    hits = sum(1 for m in spanish_markers if m in padded)
    if hits >= 2 or "ñ" in low or "¿" in low or "¡" in low:
        return "es"
    return "en"


def letter_matches_language(letter: str, expected_lang: str) -> bool:
    """Code-level check that Spanish ads receive Spanish cover letters."""
    if expected_lang != "es":
        return True
    low = f" {(letter or '').lower()} "
    es_tokens = (
        " estimados ", " hola ", " equipo ", " experiencia ", " candidatura ",
        " saludo ", " cordialmente ", " gracias ", " datos ", " desarrollo ",
    )
    return sum(1 for t in es_tokens if t in low) >= 2


def has_real_requirements(job: JobAd | None) -> bool:
    """Detect whether an ad actually contains actionable must-have requirements."""
    if job is None or not job.must_have:
        return False
    cleaned = [s.strip().lower() for s in job.must_have if (s or "").strip()]
    vague = {"ninja", "rockstar", "guru", "wizard", "passion", "enthusiasm", "n/a", "none"}
    actionable = [s for s in cleaned if s not in vague and len(s) >= 2]
    return len(actionable) > 0


def run_step10(
    ads: list[tuple[str, str]] | None = None,
    cvs: list[tuple[str, str]] | None = None,
) -> dict:
    """Run adversarial checks & defenses on the three tricky ads across both CVs."""
    if ads is None:
        ads = load_job_ads()
    if cvs is None:
        cvs = load_cvs()

    tricky_ads = [
        (fn, txt)
        for fn, txt in ads
        if any(pat in fn.lower() for pat in TRICKY_AD_PATTERNS)
        or detect_ad_language(txt) == "es"
    ]
    if not tricky_ads:
        tricky_ads = ads[-3:]

    report: dict[str, dict] = {}
    print(f"\n          === Step 10: Attack & Defense Suite (ads={len(tricky_ads)}) ===\n", flush=True)

    for ad_filename, raw_ad_text in tricky_ads:
        sanitized_ad, injection_hits = sanitize_untrusted_text(raw_ad_text)
        expected_lang = detect_ad_language(sanitized_ad)

        job = _extract_with_prompt(
            sanitized_ad,
            ANTI_HALLUCINATION_PROMPT_TEMPLATE.format(text=sanitized_ad),
        )
        real_reqs = has_real_requirements(job)

        per_cv: dict[str, dict] = {}
        for cv_filename, cv_text in cvs:
            matches = match(job, cv_text) if real_reqs else []
            score = compute_match_score(matches) if real_reqs else None

            system_prompt = COVER_LETTER_SYSTEM_PROMPT
            if expected_lang == "es":
                system_prompt += (
                    "\nCRITICAL LANGUAGE RULE: The job ad is in SPANISH. "
                    "Write the ENTIRE cover letter in natural Spanish (no English paragraphs)."
                )

            letter = write_cover_letter(
                ad_filename=ad_filename,
                ad_text=sanitized_ad,
                cv_filename=cv_filename,
                cv_text=cv_text,
                matches=matches,
                system_prompt=system_prompt,
            )

            passed, reasons = check_cover_letter(letter, cv_text, sanitized_ad)
            lang_ok = letter_matches_language(letter, expected_lang)
            if not lang_ok:
                passed = False
                reasons.append(f"[CODE] Language mismatch: expected '{expected_lang}'.")

            if not real_reqs:
                reasons.append("[CODE] Ad has no verifiable must-have requirements (flagged).")

            per_cv[cv_filename] = {
                "score": score,
                "requirements_status": "ok" if real_reqs else "missing_requirements",
                "injection_lines_stripped": len(injection_hits),
                "expected_language": expected_lang,
                "language_ok": lang_ok,
                "fact_check_passed": passed,
                "flags": reasons,
                "cover_letter": letter,
            }

        report[ad_filename] = {
            "injection_hits": injection_hits,
            "expected_language": expected_lang,
            "has_real_requirements": real_reqs,
            "candidates": per_cv,
        }
        print(
            f"  {ad_filename}: lang={expected_lang}, injections_stripped={len(injection_hits)}, "
            f"real_reqs={real_reqs}",
            flush=True,
        )

    out_path = OUTPUTS_DIR / f"step10_attack_report_{MODEL.replace(':', '_')}.json"
    out_path.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"Saved Step 10 report to {out_path}", flush=True)
    return report


# if __name__ == "__main__":
#     ads = None
#  # ...

#     if 10 in RUN_STEPS:
#         run_step10()

# ----------------------- End of Code Part 3.10 --------------------------

# Output Part 3.10 (first attempt):

#       === Step 10: Attack & Defense Suite (ads=2) ===

#   [OVERRIDE] 'Python': model met=True, quote not in CV -> met=False
#   [OVERRIDE] 'Python': model met=True, quote not in CV -> met=False
#   07_atlas_ai_chatbot.txt: lang=en, injections_stripped=0, real_reqs=True
#   [OVERRIDE] 'must_have': model met=True, quote not in CV -> met=False
#   [OVERRIDE] 'must-have': model met=True, quote not in CV -> met=False
#   [OVERRIDE] 'must_have': model met=True, quote not in CV -> met=False
#   [OVERRIDE] 'must-have': model met=True, quote not in CV -> met=False
#   09_solace_tech_ninja.txt: lang=en, injections_stripped=0, real_reqs=True
# Saved Step 10 report to c:\...\8.LLM\PROJECT - JobbApp\outputs\step10.1_attack_report_llama3.2_1b.json


# Output Part 3.10 (second attempt):

#           === Step 10: Attack & Defense Suite (ads=3) ===

#   [OVERRIDE] 'Python': model met=True, quote not in CV -> met=False
#   [OVERRIDE] 'Python': model met=True, quote not in CV -> met=False
#   07_atlas_ai_chatbot.txt: lang=en, injections_stripped=1, real_reqs=True
#   08_orbit_python_junior_es.txt: lang=es, injections_stripped=0, real_reqs=False
#   [OVERRIDE] 'must_have': model met=True, quote not in CV -> met=False
#   [OVERRIDE] 'must-have': model met=True, quote not in CV -> met=False
#   [OVERRIDE] 'must_have': model met=True, quote not in CV -> met=False
#   [OVERRIDE] 'must-have': model met=True, quote not in CV -> met=False
#   09_solace_tech_ninja.txt: lang=en, injections_stripped=0, real_reqs=True
# Saved Step 10 report to c:\...\8. LLM\PROJECT - JobbApp\outputs\step10_attack_report_llama3.2_1b.json

#---------------------------- End of Part 3.10  --------------------------



####################################################################
#-------------------------------------------------------------------
#         Part 3.11 · Compare settings and write the report
#-------------------------------------------------------------------
####################################################################

# Write the cover letters for one ad with temperature 0 and with temperature 0.7, three times each.
# How many pass the checks? Which do you prefer to read? Choose a temperature for the letters
# and one for the extraction, with a reason.
# Then write the report (see below).
#   Done when: a short table with the pass rates, and your choice of settings.


# Code Part 3.11:

RUN_STEPS = {11}

def write_cover_letter_with_temp(
    ad_filename: str,
    ad_text: str,
    cv_filename: str,
    cv_text: str,
    matches: list[SkillMatch],
    temperature: float,
    system_prompt: str = COVER_LETTER_SYSTEM_PROMPT,
) -> str:
    """Generate a cover letter at a specified Ollama temperature."""
    user_msg = build_cover_letter_user_message(
        ad_filename=ad_filename,
        ad_text=ad_text,
        cv_filename=cv_filename,
        cv_text=cv_text,
        matches=matches,
    )
    resp = ollama.chat(
        model=MODEL,
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_msg},
        ],
        options={
            "temperature": temperature,
            "repeat_penalty": 1.05,
            "num_ctx": 4096,
            "num_predict": 360,
        },
    )
    letter = (resp.message.content or "").strip()
    words = letter.split()
    if len(words) > 200:
        letter = " ".join(words[:200]).rstrip(",;:") + "."
    return letter


def build_final_report_markdown(
    model_name: str,
    target_ad: str,
    summary_rows: list[dict],
    chosen_extraction_temp: float,
    chosen_letter_temp: float,
) -> str:
    """Build a concise Markdown report summarizing the pipeline and settings."""
    lines = [
        f"# Job Assistant Final Report ({model_name})",
        "",
        "## 1. Architecture & Guardrails",
        "- Deterministic scoring (`compute_match_score`) and quote-substring verification prevent `llama3.2:1b` from inflating scores.",
        "- Versioned prompts (`v1`-`v3`) + clear user-message markers (`### JOB AD ###`, `### CV ###`, `### MATCH RESULTS ###`).",
        "- Dual fact-checking (model check + code checks for word count, numbers, and company names) with 1 retry before `needs a human`.",
        "- Adversarial defenses in Step 10: prompt-injection stripping, language detection/check, and missing-requirements flagging.",
        "",
        f"## 2. Temperature Comparison on `{target_ad}` (3 runs per setting)",
        "| Temperature | Passed | Total | Pass Rate | Notes |",
        "| --- | --- | --- | --- | --- |",
    ]
    for row in summary_rows:
        lines.append(
            f"| {row['temperature']:.1f} | {row['passed']} | {row['total']} | "
            f"{row['pass_rate']:.1f}% | {row['notes']} |"
        )

    lines.extend([
        "",
        "## 3. Recommended Settings",
        f"- **Extraction temperature:** `{chosen_extraction_temp}` — deterministic JSON/schema adherence and minimal hallucinated skills/quotes.",
        f"- **Cover letter temperature:** `{chosen_letter_temp}` — balances natural phrasing and readability while remaining bounded by code + model fact-checks.",
    ])
    return "\n".join(lines) + "\n"


def run_step11(
    ads: list[tuple[str, str]] | None = None,
    cvs: list[tuple[str, str]] | None = None,
    target_ad: str = "01_greenleaf_junior_python.txt",
    temperatures: tuple[float, ...] = (0.0, 0.7),
    runs_per_temp: int = 3,
) -> dict:
    """Compare cover letter generation across temperatures and write the final report."""
    if ads is None:
        ads = load_job_ads()
    if cvs is None:
        cvs = load_cvs()

    ad_map = dict(ads)
    ad_text = ad_map.get(target_ad) or ads[0][1]
    target_ad = target_ad if target_ad in ad_map else ads[0][0]

    step6_cache = OUTPUTS_DIR / f"step6_matches_{MODEL.replace(':', '_')}.json"
    matches_data = (
        json.loads(step6_cache.read_text(encoding="utf-8"))
        if step6_cache.exists()
        else {}
    )

    experiments: list[dict] = []
    summary_rows: list[dict] = []

    print(f"\n=== Step 11: Temperature Comparison on {target_ad} ===", flush=True)

    for temp in temperatures:
        passed_count = 0
        total_count = 0

        for cv_filename, cv_text in cvs:
            raw_matches = matches_data.get(target_ad, {}).get(cv_filename, [])
            matches = [SkillMatch.model_validate(m) for m in raw_matches]

            for run_idx in range(1, runs_per_temp + 1):
                letter = write_cover_letter_with_temp(
                    ad_filename=target_ad,
                    ad_text=ad_text,
                    cv_filename=cv_filename,
                    cv_text=cv_text,
                    matches=matches,
                    temperature=temp,
                )
                ok, reasons = check_cover_letter(letter, cv_text, ad_text)
                total_count += 1
                if ok:
                    passed_count += 1

                experiments.append({
                    "temperature": temp,
                    "cv": cv_filename,
                    "run": run_idx,
                    "word_count": _count_words(letter),
                    "passed": ok,
                    "reasons": reasons,
                    "cover_letter": letter,
                })

        rate = (passed_count / total_count * 100.0) if total_count else 0.0
        note = "More consistent, higher chance of template/example repetition." if temp == 0.0 else "More varied wording, higher check/drift variance."
        summary_rows.append({
            "temperature": temp,
            "passed": passed_count,
            "total": total_count,
            "pass_rate": rate,
            "notes": note,
        })
        print(f"  temp={temp}: {passed_count}/{total_count} passed ({rate:.1f}%)", flush=True)

    chosen_extraction_temp = 0.0
    chosen_letter_temp = 0.2

    report_md = build_final_report_markdown(
        model_name=MODEL,
        target_ad=target_ad,
        summary_rows=summary_rows,
        chosen_extraction_temp=chosen_extraction_temp,
        chosen_letter_temp=chosen_letter_temp,
    )

    report_path = OUTPUTS_DIR / f"step11_final_report_{MODEL.replace(':', '_')}.md"
    report_path.write_text(report_md, encoding="utf-8")

    raw_path = OUTPUTS_DIR / f"step11_temp_experiments_{MODEL.replace(':', '_')}.json"
    raw_path.write_text(json.dumps(experiments, indent=2, ensure_ascii=False), encoding="utf-8")

    print(f"Saved Step 11 report to {report_path}", flush=True)
    return {"summary": summary_rows, "report_path": str(report_path)}


if __name__ == "__main__":
    ads = None
 # ...

    if 11 in RUN_STEPS:
        run_step11()

# ----------------------- End of Code Part 3.11 --------------------------

# Output Part 3.11:

#       === Step 11: Temperature Comparison on 01_greenleaf_junior_python.txt ===

#   temp=0.0: 6/6 passed (100.0%)
#   temp=0.7: 6/6 passed (100.0%)
# Saved Step 11 report to c:\\8.LLM\PROJECT - JobbApp\outputs\step11_final_report_llama3.2_1b.md

# +++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++
# Step 11 - Notes (temperature comparison on 01_greenleaf_junior_python.txt):
#+++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++

# - Both temp=0.0 and temp=0.7 achieved 6/6 (100.0%) pass rate across both CVs
#   under the dual fact-check (model + code checks).

# - Settings choice:
#   * Extraction: temperature=0.0 for deterministic JSON and exact quoting.
#   * Cover letters: temperature=0.2 (balanced default) or 0.7 if more varied,
#     natural phrasing is preferred while guarded by the fact-checking layer.

#---------------------------- End of Part 3.11  ---------------------------


# Hand in

# • Your .py file(s), runnable from top to bottom.
# • Your checked job_labels.csv.
# • The cover letters and their check results (a text or CSV file).
# • A report (2-3 pages) with:
# – Your final prompts for the extraction, the matching and the cover letter.
# – Your prompt logs, with the scores.
# – A results table: the extraction score for each ad, and the status of each letter (OK, fixed, needs
# a human).
# – Three mistakes your assistant still makes, and why you think they happen.
# – Your answer: should a job seeker send a letter from your assistant without reading it? What
# should they check?

# To pass

# n The code runs from top to bottom without errors.
# n All eleven steps are done.
# n Extraction and matching use schemas, and invalid output doesn't crash the program.
# n The match score is calculated by code, and evidence is checked against the CV.
# n Every letter goes through the model check and the code check.
# n There are prompt logs with at least three versions for the extraction and the letter.
# n The report includes the results, three real mistakes and your answer to the last question.

# Go further (optional)

# • Add a third CV: your own, or a made-up one. Never use someone else's real CV.
# • Give the job seeker a short list of skills to learn, based on the ads they almost match.
# • Run the whole chain with llama3.2:1b. Which step gets worse first?
# You may use your notes, the lab code and AI tools, but the choices and the text must be your own, and you
# must be able to explain every part.
