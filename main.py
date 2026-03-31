"""
main.py — Orchestrator for AI Resume Tailoring Agent
Runs the full pipeline for all 5 jobs independently.
"""

import os
import logging
from dotenv import load_dotenv

from parser_module import parse_and_join
from resume_extractor import extract_resume_text
from tailor import tailor_resume
from document_generator import generate_docx
from emailer import send_email

load_dotenv()

# ── Logging setup ──────────────────────────────────────────────────────────────
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s  %(levelname)-8s  %(message)s",
    datefmt="%H:%M:%S",
)
log = logging.getLogger(__name__)

# ── Constants ──────────────────────────────────────────────────────────────────
XLSX_PATH       = "option2_job_links.xlsx"
JSON_PATH       = "option2_jobs.json"
RESUME_PATH     = "candidate_resume.docx"
OUTPUT_DIR      = "output"
RECIPIENT_EMAIL = os.getenv("RECIPIENT_EMAIL", "")   # who receives the emails


def slugify(text: str) -> str:
    """Convert job title to a safe filename slug."""
    return text.lower().replace(" ", "_").replace("/", "_")


def main():
    os.makedirs(OUTPUT_DIR, exist_ok=True)

    # ── Step 1: Parse & join input files ──────────────────────────────────────
    log.info("Parsing input files …")
    jobs = parse_and_join(XLSX_PATH, JSON_PATH)
    log.info(f"Found {len(jobs)} jobs to process.")

    # ── Step 2: Extract base resume text ──────────────────────────────────────
    log.info("Extracting base resume text …")
    resume_text = extract_resume_text(RESUME_PATH)

    # ── Step 3–5: Per-job pipeline ─────────────────────────────────────────────
    results = {"success": [], "failed": []}

    for job in jobs:
        job_id    = job["id"]
        job_title = job["title"]
        company   = job["company"]
        job_url   = job["url"]

        log.info(f"[Job {job_id}] Starting → {job_title} @ {company}")

        try:
            # Step 3: Tailor resume via Groq LLM
            log.info(f"[Job {job_id}] Calling Groq to tailor resume …")
            tailored_text = tailor_resume(resume_text, job)

            # Step 4: Generate output .docx
            filename  = f"resume_{slugify(job_title)}.docx"
            out_path  = os.path.join(OUTPUT_DIR, filename)
            generate_docx(tailored_text, out_path, job_title, company)
            log.info(f"[Job {job_id}] Saved → {out_path}")

            # Step 5: Send email
            log.info(f"[Job {job_id}] Sending email …")
            send_email(
                to_address=RECIPIENT_EMAIL,
                job_title=job_title,
                company=company,
                job_url=job_url,
                attachment_path=out_path,
            )
            log.info(f"[Job {job_id}] ✅ Email sent successfully.")
            results["success"].append(job_title)

        except Exception as exc:
            log.error(f"[Job {job_id}] ❌ Failed — {exc}")
            results["failed"].append({"job": job_title, "error": str(exc)})

    # ── Summary ────────────────────────────────────────────────────────────────
    log.info("=" * 60)
    log.info(f"Pipeline complete.  ✅ {len(results['success'])} succeeded  |  ❌ {len(results['failed'])} failed")
    if results["failed"]:
        for item in results["failed"]:
            log.warning(f"  FAILED → {item['job']}: {item['error']}")
    log.info("=" * 60)


if __name__ == "__main__":
    main()
