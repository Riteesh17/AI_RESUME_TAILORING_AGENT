# AI Resume Tailoring Agent — Option 2

> An agentic Python pipeline that reads 5 job postings, uses **Groq LLM (llama-3.3-70b-versatile)** to tailor a candidate's resume for each role, generates a formatted `.docx` per job, and delivers each via **Gmail**.

---

## 🎬 Demo Video
<!-- Replace with your actual link after recording -->
🔗 [Watch the demo on YouTube / Loom](https://www.loom.com/share/7937975f647c4c90ac2dc8249ec13f7a)

---

## 📌 Why I Chose Option 2

Option 2 best showcases skills directly relevant to the AI Engineer role at ApplyWiz:
- **LLM prompt engineering** — crafting prompts that produce meaningfully different resume tailoring per role
- **Agentic pipeline design** — multi-step, fault-tolerant automation
- **Document generation** — programmatic `.docx` creation with formatting
- **Real-world integration** — email delivery, Excel/JSON parsing, error isolation

---

## 🗂️ Project Structure

```
option2-resume-agent/
├── main.py                   # Orchestrator — runs the full pipeline
├── parser_module.py          # Parses xlsx + json and joins on id/#
├── resume_extractor.py       # Extracts text from candidate_resume.docx
├── tailor.py                 # Groq API call + prompt engineering
├── document_generator.py     # Generates formatted .docx output
├── emailer.py                # Gmail SMTP delivery
│
├── candidate_resume.docx     # YOUR resume (input)
├── option2_job_links.xlsx    # Job metadata (input)
├── option2_jobs.json         # Full job descriptions (input)
│
├── output/                   # Generated tailored resumes (auto-created)
├── requirements.txt
├── .env.example              # Template — copy to .env and fill in values
└── README.md
```

---

## ⚙️ Setup & Installation

### Prerequisites
- Python 3.10 or higher
- A **Groq API key** (free) → [console.groq.com](https://console.groq.com)
- A **Gmail account** with 2-Step Verification enabled
- A **Gmail App Password** (16 chars) → [myaccount.google.com/apppasswords](https://myaccount.google.com/apppasswords)

### Step-by-step

```bash
# 1. Clone the repository
git clone https://github.com/YOUR_USERNAME/option2-resume-agent.git
cd option2-resume-agent

# 2. Create and activate a virtual environment
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Set up environment variables
cp .env.example .env
# Open .env and fill in:
#   GROQ_API_KEY         → your Groq API key
#   GMAIL_USER           → your Gmail address
#   GMAIL_APP_PASSWORD   → your 16-char App Password
#   RECIPIENT_EMAIL      → who should receive the emails

# 5. Add your input files to the project root
#   candidate_resume.docx    ← YOUR resume
#   option2_job_links.xlsx   ← provided input
#   option2_jobs.json        ← provided input

# 6. Run the agent
python main.py
```

---

## 🔑 Environment Variables

| Variable             | Description                                      |
|----------------------|--------------------------------------------------|
| `GROQ_API_KEY`       | API key from console.groq.com                    |
| `GMAIL_USER`         | Your Gmail address (`you@gmail.com`)             |
| `GMAIL_APP_PASSWORD` | 16-char Google App Password (not your password)  |
| `RECIPIENT_EMAIL`    | Email address to receive the tailored resumes    |

> ⚠️ Never commit your `.env` file. It is listed in `.gitignore`.

---

## 🏗️ Architecture & Design Decisions

### Pipeline (per job)

```
Input Files
│
├── option2_job_links.xlsx  ──┐
└── option2_jobs.json  ───────┴─► parser_module.py  (join on id/#)
                                          │
                                          ▼
candidate_resume.docx ─────► resume_extractor.py  (extract text)
                                          │
                                          ▼
                                      tailor.py  (Groq LLM call)
                                          │
                                          ▼
                              document_generator.py  (.docx output)
                                          │
                                          ▼
                                      emailer.py  (Gmail SMTP)
```

### Key Design Decisions

**1. Per-job error isolation**
Each job runs inside its own `try/except` block. A failed LLM call or email send for one job logs the error and moves on — the other 4 jobs are never blocked.

**2. Groq model choice: `llama-3.3-70b-versatile`**
This model offers an excellent balance of instruction-following capability and speed on Groq's LPU hardware. Temperature is set to `0.4` — low enough for consistent, professional output, with slight variation to allow natural language diversity.

**3. Prompt engineering strategy**
The system prompt enforces 8 strict rules (fact preservation, keyword mirroring, ATS optimisation, strong action verbs). The user prompt embeds the *full* job description, all requirements, and nice-to-haves, then explicitly instructs the model to produce a version that feels "written for this specific role." This produces meaningfully different resumes per role rather than minor rewording.

**4. Structured section headers**
The LLM is instructed to use fixed headers (`PROFESSIONAL SUMMARY`, `SKILLS`, etc.) which `document_generator.py` uses to apply styled formatting in the `.docx`.

**5. Gmail App Password over OAuth**
App Passwords require only one setup step and zero OAuth callbacks — appropriate for a CLI tool. All credentials stay in `.env`.

---

## 🧠 Assumptions

- `candidate_resume.docx` is a standard `.docx` file (not scanned/image-based)
- The `#` column in the Excel file and the `id` field in the JSON are integers and match 1:1
- The recipient of all emails is the same address (`RECIPIENT_EMAIL`)
- All 5 jobs are processed regardless of URL accessibility (URLs are for email body display only in Option 2)
- Groq free-tier rate limits are sufficient for 5 sequential API calls

---

## 🚀 What I Would Improve Given More Time

1. **PDF output** — Add `reportlab` or `weasyprint` to generate polished PDFs alongside `.docx`
2. **Retry logic** — Exponential backoff for Groq rate-limit errors (`429`)
3. **Async pipeline** — Use `asyncio` + `asyncgroq` to run all 5 jobs concurrently
4. **Resume diff view** — Generate a side-by-side HTML comparison of original vs tailored
5. **Web UI** — A simple Streamlit front-end to upload a resume and trigger the pipeline interactively
6. **Unit tests** — `pytest` tests for parser, extractor, and document generator
7. **Config file** — Move model name, temperature, and other constants to `config.yaml`

---

## 📦 Dependencies

| Package          | Purpose                             |
|------------------|-------------------------------------|
| `groq`           | Groq Python SDK for LLM API calls   |
| `openpyxl`       | Read `.xlsx` files                  |
| `python-docx`    | Read/write `.docx` files            |
| `python-dotenv`  | Load `.env` variables               |

---

## 📄 License

MIT
