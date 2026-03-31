"""
emailer.py — Sends tailored resumes via Gmail SMTP with TLS.
Uses App Password (not your Google account password).
"""

import os
import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text      import MIMEText
from email.mime.base      import MIMEBase
from email                import encoders
from pathlib              import Path


GMAIL_USER = os.environ["GMAIL_USER"]          # your Gmail address
GMAIL_PASS = os.environ["GMAIL_APP_PASSWORD"]  # 16-char Google App Password
SMTP_HOST  = "smtp.gmail.com"
SMTP_PORT  = 587


def _build_html_body(job_title: str, company: str, job_url: str) -> str:
    return f"""\
<html><body style="font-family: Calibri, Arial, sans-serif; color: #333;">
  <p>Hi,</p>

  <p>Please find attached a tailored resume for the following role:</p>

  <table style="border-collapse:collapse; margin: 12px 0;">
    <tr>
      <td style="padding: 4px 16px 4px 0; font-weight:bold;">Position</td>
      <td>{job_title}</td>
    </tr>
    <tr>
      <td style="padding: 4px 16px 4px 0; font-weight:bold;">Company</td>
      <td>{company}</td>
    </tr>
    <tr>
      <td style="padding: 4px 16px 4px 0; font-weight:bold;">Job Posting</td>
      <td><a href="{job_url}">{job_url}</a></td>
    </tr>
  </table>

  <p>The resume has been tailored to emphasise the skills and experience most
  relevant to this specific role. Please review the attachment.</p>

  <p>Best regards,<br/>AI Resume Tailoring Agent</p>
</body></html>
"""


def send_email(
    to_address: str,
    job_title: str,
    company: str,
    job_url: str,
    attachment_path: str,
):
    """
    Sends an email with the tailored resume as an attachment.
    Raises an exception on failure (caller handles per-job error isolation).
    """
    subject = f"Tailored Resume — {job_title} @ {company}"

    msg = MIMEMultipart("alternative")
    msg["Subject"] = subject
    msg["From"]    = GMAIL_USER
    msg["To"]      = to_address

    # ── HTML body ──────────────────────────────────────────────────────────────
    html_part = MIMEText(_build_html_body(job_title, company, job_url), "html")
    msg.attach(html_part)

    # ── Attachment ─────────────────────────────────────────────────────────────
    path = Path(attachment_path)
    if not path.exists():
        raise FileNotFoundError(f"Attachment not found: {attachment_path}")

    with open(path, "rb") as fh:
        part = MIMEBase("application", "octet-stream")
        part.set_payload(fh.read())

    encoders.encode_base64(part)
    part.add_header(
        "Content-Disposition",
        f'attachment; filename="{path.name}"',
    )
    msg.attach(part)

    # ── Send via SMTP TLS ──────────────────────────────────────────────────────
    with smtplib.SMTP(SMTP_HOST, SMTP_PORT) as server:
        server.ehlo()
        server.starttls()
        server.login(GMAIL_USER, GMAIL_PASS)
        server.sendmail(GMAIL_USER, to_address, msg.as_string())
