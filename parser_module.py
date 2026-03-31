"""
parser_module.py — Parses option2_job_links.xlsx and option2_jobs.json,
then joins them on id / # to produce a unified list of job dicts.
"""

import json
import openpyxl


def parse_and_join(xlsx_path: str, json_path: str) -> list[dict]:
    """
    Returns a list of job dicts with keys:
        id, title, company, url, resume_path,
        description, requirements, nice_to_have
    """

    # ── 1. Read Excel ──────────────────────────────────────────────────────────
    wb   = openpyxl.load_workbook(xlsx_path)
    ws   = wb.active

    headers = [cell.value for cell in next(ws.iter_rows(min_row=1, max_row=1))]
    headers = [str(h).strip() if h else "" for h in headers]

    xlsx_rows: dict[int, dict] = {}
    for row in ws.iter_rows(min_row=2, values_only=True):
        if not any(row):          # skip blank rows
            continue
        record = dict(zip(headers, row))
        row_id = int(record.get("#") or record.get("id") or 0)
        xlsx_rows[row_id] = {
            "id":          row_id,
            "title":       str(record.get("Job Title", "")).strip(),
            "company":     str(record.get("Company", "")).strip(),
            "url":         str(record.get("URL", "")).strip(),
            "resume_path": str(record.get("Resume Path", "")).strip(),
        }

    # ── 2. Read JSON ───────────────────────────────────────────────────────────
    with open(json_path, "r", encoding="utf-8") as fh:
        raw = json.load(fh)

    json_jobs: dict[int, dict] = {}
    for job in raw.get("jobs", []):
        jid = int(job.get("id", 0))
        json_jobs[jid] = {
            "description":  job.get("description", ""),
            "requirements": job.get("requirements", []),
            "nice_to_have": job.get("nice_to_have", []),
        }

    # ── 3. Join on id ─────────────────────────────────────────────────────────
    combined = []
    for job_id, xlsx_data in xlsx_rows.items():
        json_data = json_jobs.get(job_id, {})
        combined.append({**xlsx_data, **json_data})

    if not combined:
        raise ValueError("No jobs found after joining xlsx and json — check your input files.")

    return combined
