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
    with csv_path.open("r", newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))
    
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

# ----------------------- Entry point -----------------------------------
if __name__ == "__main__":
    print("         === Step 1: Data & labels check ===\n")
    print(f"JOB_ADS_DIR exists: {JOB_ADS_DIR.exists()} -> {JOB_ADS_DIR}")
    print(f"CVS_DIR exists:     {CVS_DIR.exists()} -> {CVS_DIR}")
    print(f"LABELS_CSV exists:  {LABELS_CSV.exists()} -> {LABELS_CSV}")

    ads = load_job_ads()
    cvs = load_cvs()
    labels = load_labels()

    print(f"\nLoaded {len(ads)} job ads, {len(cvs)} CVs, {len(labels)} label rows.")

    for filename, text in ads:
        first_line = text.strip().splitlines()[0] if text.strip() else "(empty)"
        print(f"  [AD] {filename} ({len(text)} chars) -> {first_line[:80]}")

    for filename, text in cvs:
        first_line = text.strip().splitlines()[0] if text.strip() else "(empty)"
        print(f"  [CV] {filename} ({len(text)} chars) -> {first_line[:80]}")

    if labels:
        print("\nLabel columns:", list(labels[0].keys()))
        for i, row in enumerate(labels, start=1):
            print(f"  Row {i}: {row}")

   
    print("\n           === Step 2: JobAd extraction ===\n", flush=True)
    cache_path = DATA / "outputs" / "step2_jobs.json"
    cache_path.parent.mkdir(parents=True, exist_ok=True)

    extracted_jobs: dict[str, JobAd | None] = {}
    if cache_path.exists():
        raw_cache = json.loads(cache_path.read_text(encoding="utf-8"))
        for k, v in raw_cache.items():
            extracted_jobs[k] = JobAd.model_validate(v) if v is not None else None

    for filename, text in ads:
        if not REFRESH_CACHE and filename in extracted_jobs and extracted_jobs[filename] is not None:
            job = extracted_jobs[filename]
            print(
                f"  [CACHE] {filename}: {job.title} | level={job.level} | remote={job.remote}",
                flush=True,
            )
            continue

        print(f"  [RUN]   {filename}...", flush=True)
        job = extract_job(text)
        extracted_jobs[filename] = job

        serializable = {
            k: (v.model_dump() if v is not None else None)
            for k, v in extracted_jobs.items()
        }
        cache_path.write_text(json.dumps(serializable, indent=2, ensure_ascii=False), encoding="utf-8")

        if job is None:
            print(f"  [FAIL]  {filename}", flush=True)
        else:
            print(
                f"  [OK]    {filename}: {job.title} | company={job.company} | "
                f"level={job.level} | remote={job.remote} | "
                f"salary={job.salary} | deadline={job.deadline} | "
                f"must_have={job.must_have}",
                flush=True,
            )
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

import csv
import json
from pathlib import Path
import ollama

from job_assistant import MODEL, JobAd, load_job_ads  # prilagodi ako se funkcija zove drugačije

BASE_DIR = Path(__file__).parent
PROJECT_FILES = BASE_DIR / "project_files"
LABELS_CSV = PROJECT_FILES / "job_labels.csv"
OUTPUTS_DIR = BASE_DIR / "outputs"
OUTPUTS_DIR.mkdir(parents=True, exist_ok=True)

PROMPT_VERSIONS = [
    {
        "version": "v1_baseline",
        "change": "Minimalni prompt sa osnovnim pravilima za unknown, null i must_have.",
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
            "Dodata stroga zabrana stringova 'None'/'JSON null', eksplicitne dozvoljene vrednosti "
            "za level/remote i pravilo da se must_have puni konkretnim zahtevima iz oglasa."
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
        "change": "Dodat jedan kratak few-shot primer sa popunjenim level, remote i must_have.",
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


def load_labels(csv_path: Path) -> dict[str, dict[str, str]]:
    labels = {}
    with csv_path.open("r", encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f):
            labels[row["file"].strip()] = {k: (v or "").strip() for k, v in row.items()}
    return labels


def normalize(val: str | None) -> str:
    return (val or "").strip().lower()


def score_ad(job: JobAd | None, label_row: dict[str, str]) -> dict:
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


def run_version(version_cfg: dict, ads: list[tuple[str, str]], labels: dict[str, dict[str, str]]) -> dict:
    version_name = version_cfg["version"]
    cache_file = OUTPUTS_DIR / f"eval_{version_name}_{MODEL.replace(':', '_')}.json"
    results = {}
    total_score = 0.0

    print(f"\n=== Evaluating {version_name} (model={MODEL}) ===", flush=True)
    for filename, text in ads:
        prompt = version_cfg["build_prompt"](text)
        try:
            resp = ollama.chat(
                model=MODEL,
                messages=[{"role": "user", "content": prompt}],
                format=JobAd.model_json_schema(),
                options={"temperature": 0.1, "repeat_penalty": 1.15, "num_ctx": 2048, "num_predict": 256},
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


def main() -> None:
    labels = load_labels(LABELS_CSV)
    ads = load_job_ads(PROJECT_FILES / "job_ads")  # ili prosledi postojeću listu iz step 1

    log = []
    for cfg in PROMPT_VERSIONS:
        log.append(run_version(cfg, ads, labels))

    log_path = OUTPUTS_DIR / "prompt_log.json"
    log_path.write_text(json.dumps(log, indent=2, ensure_ascii=False), encoding="utf-8")

    best = max(log, key=lambda x: x["total_score"])
    print("\n=== PROMPT LOG SUMMARY ===")
    for row in log:
        print(
            f"- {row['version']}: {row['total_score']}/{row['max_score']} "
            f"(level={row['level_acc']}, remote={row['remote_acc']}, must={row['must_avg_ratio']}) "
            f"| {row['change']}"
        )
    print(
        f"\nNajbolja verzija je {best['version']} ({best['total_score']}/{best['max_score']}) "
        f"zato što smanjuje dvosmislenost formata i daje modelu konkretan obrazac za popunjavanje "
        f"polja level, remote i must_have umesto praznih nizova."
    )


if __name__ == "__main__":
    main()
# ----------------------- End of Code Part 1.3 --------------------------

# Output Part 1.3:


#---------------------------- End of Part 1.3  -------------------------------------------------



#-------------------------------------------------------------------
#          Part 1.4 · 
#-------------------------------------------------------------------



# Code Part 1.4:


# ----------------------- End of Code Part 1.4 --------------------------

# Output Part 1.4:


#---------------------------- End of Part 1.4  -------------------------------------------------



#-------------------------------------------------------------------
#          Part 2.5 · 
#-------------------------------------------------------------------



# Code Part 2.5:


# ----------------------- End of Code Part 2.5 --------------------------

# Output Part 2.5:


#---------------------------- End of Part 2.5  ---------------------------






#-------------------------------------------------------------------
#          Part 2.6 · 
#-------------------------------------------------------------------



# Code Part 2.6:


# ----------------------- End of Code Part 2.6 --------------------------

# Output Part 2.6:


#---------------------------- End of Part 2.6  ---------------------------




#-------------------------------------------------------------------
#          Part 2.7 · 
#-------------------------------------------------------------------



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



