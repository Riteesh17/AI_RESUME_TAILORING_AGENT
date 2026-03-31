"""
tailor.py — Uses Groq API (llama-3.3-70b-versatile) to tailor the resume
for each specific job. Strong prompt engineering for meaningfully different outputs.
"""

import os
from dotenv import load_dotenv
from groq import Groq

load_dotenv()  # ensure .env is loaded before reading env vars

client = Groq(api_key=os.environ["GROQ_API_KEY"])

MODEL   = "llama-3.3-70b-versatile"
MAX_TOK = 4096


# ── Prompt builder ─────────────────────────────────────────────────────────────

def _build_system_prompt() -> str:
    return """\
You are an expert resume writer and career coach with 15+ years of experience \
tailoring resumes for software engineering roles at top tech companies.

Your task is to rewrite a candidate's resume so it is highly targeted to a \
specific job posting — while keeping every fact, date, company name, and \
educational detail 100% accurate and truthful. You must NOT invent new \
experiences or qualifications.

## Rules you must follow
1. PRESERVE FACTS — never change dates, company names, job titles, or degrees.
2. REORDER & REFRAME — reorganise bullet points and emphasise skills/projects \
   that are most relevant to this role. De-emphasise or condense points that \
   are clearly irrelevant.
3. USE THE JOB'S LANGUAGE — mirror keywords and phrases from the job description \
   and requirements in the resume. ATS systems reward this.
4. PROFESSIONAL SUMMARY — rewrite the summary (or add one if missing) that \
   directly addresses this exact role's needs and what the candidate brings.
5. SKILLS SECTION — reorder the skills list so the most in-demand skills for \
   this role appear first. Do not add skills the candidate doesn't have.
6. KEEP FORMAT — output plain text using these exact section headers:
   CONTACT INFORMATION
   PROFESSIONAL SUMMARY
   SKILLS
   EXPERIENCE
   PROJECTS (if applicable)
   EDUCATION
   CERTIFICATIONS (if applicable)
7. Each experience/project bullet must start with a strong action verb.
8. Output ONLY the resume text — no preamble, no explanations, no markdown fences.
"""


def _build_user_prompt(resume_text: str, job: dict) -> str:
    requirements = "\n".join(f"  - {r}" for r in job.get("requirements", []))
    nice_to_have = "\n".join(f"  - {n}" for n in job.get("nice_to_have", []))

    return f"""\
## TARGET JOB POSTING

**Title:** {job['title']}
**Company:** {job['company']}
**URL:** {job['url']}

**Job Description:**
{job.get('description', 'N/A')}

**Required Skills & Qualifications:**
{requirements if requirements else '  - Not specified'}

**Nice to Have:**
{nice_to_have if nice_to_have else '  - Not specified'}

---

## CANDIDATE'S BASE RESUME

{resume_text}

---

## YOUR TASK

Rewrite the resume above so it is powerfully tailored to the **{job['title']}** \
role at **{job['company']}**.

- The Professional Summary must open with a sentence specifically targeting \
  this role and company.
- Elevate every bullet point or project that aligns with the required skills \
  listed above.
- Incorporate relevant keywords from the job description naturally.
- The final resume must feel written *for this specific role*, not a generic \
  version with minor edits.

Output the complete tailored resume now:
"""


# ── Main function ──────────────────────────────────────────────────────────────

def tailor_resume(resume_text: str, job: dict) -> str:
    """
    Calls Groq LLM to tailor the resume for the given job.
    Returns the tailored resume as a plain-text string.
    Raises an exception if the API call fails (caller handles retry/skip).
    """
    response = client.chat.completions.create(
        model=MODEL,
        max_tokens=MAX_TOK,
        temperature=0.4,          # low temp = consistent, professional tone
        messages=[
            {"role": "system", "content": _build_system_prompt()},
            {"role": "user",   "content": _build_user_prompt(resume_text, job)},
        ],
    )

    tailored = response.choices[0].message.content.strip()

    if not tailored:
        raise ValueError("Groq returned an empty response — check your API key and quota.")

    return tailored
