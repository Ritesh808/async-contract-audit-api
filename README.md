# Asynchronous Contract Audit API

An asynchronous FastAPI service that accepts contract text or uploaded documents, audits them against internal compliance policies using a local LLM via Ollama, and returns a structured compliance report.

## What this project does

- Accepts a contract as:
  - raw text
  - uploaded PDF
  - scanned PDF (via OCR fallback)
- Runs the audit asynchronously
- Returns a `job_id` immediately
- Lets the client poll job status and receive the final audit report
- Handles LLM/OCR failures gracefully without crashing the API

## Tech stack

- Python
- FastAPI
- Uvicorn
- Ollama
- Local models:
  - `llama3.2:3b` for text analysis
  - `llava:7b` for OCR / scanned document extraction
- `pypdf` for text-based PDF extraction
- `httpx` for Ollama API calls

## Compliance policies checked

The system evaluates contracts against these internal policies:

- Data Privacy Compliance
- Liability Cap
- IP Ownership
- Termination Clause
- SLA Uptime
- Governing Law
- Indemnification
- Confidentiality
- Data Residency
- Audit Rights

Recommended IDE

Use Visual Studio Code.

Useful VS Code extensions:

Python
Pylance
Prerequisites

Install these first:

Python 3.11 or later
Visual Studio Code
Ollama

Step-by-step local setup

1. Clone the repository
git clone <YOUR_GITHUB_REPO_URL>
cd sapl-audit

2. Create a virtual environment
Windows PowerShell
python -m venv venv
.\venv\Scripts\Activate.ps1
Windows CMD
python -m venv venv
venv\Scripts\activate

3. Install Python dependencies
pip install fastapi uvicorn httpx pypdf python-multipart pydantic-settings pytz pymupdf

4. Create .env

Create a file named .env in the project root:

APP_NAME=SAPL Compliance Audit
APP_VERSION=1.0.0
OLLAMA_BASE_URL=http://localhost:11434
OLLAMA_TEXT_MODEL=llama3.2:3b
OLLAMA_VISION_MODEL=llava:7b
MAX_FILE_SIZE_MB=20
Install and run Ollama
5. Install Ollama

Download and install Ollama from the official Windows installer.

6. Pull the required models
ollama pull llama3.2:3b
ollama pull llava:7b

7. Check installed models
ollama list

8. Check if Ollama is running

If Ollama is already running, this command may show a port-in-use message. That is fine.

To verify the server and running models:

ollama ps

Optional API check:

curl http://localhost:11434/api/ps
Run the API

9. Start FastAPI
uvicorn app.main:app --reload

Open Swagger UI:

http://127.0.0.1:8000/docs
How to use the API
POST /api/v1/audit-document

Submit:

a PDF file
or raw text

The API returns a job_id immediately.

Example response:

{
  "job_id": "JOB-20260418-160913-BE19E8",
  "status": "pending"
}
GET /api/v1/audit-status/{job_id}

Poll this endpoint using the returned job_id.

Possible responses:

pending
running
completed
failed

Architecture:

1. FastAPI is used as the API layer to handle requests.
2. POST /audit-document creates a job and returns a job_id instantly.
3. GET /audit-status/{job_id} is used to check job progress and results.
4. Background tasks are used so the API does not block during processing.
5. An in-memory store is used to track jobs (simple MVP approach).
6. Extractor layer detects input type (text / PDF / scanned PDF).
7. OCR is used for scanned PDFs when text extraction fails.
8. Ollama LLM is used to analyze contracts against policies.
9. Policies are hardcoded for transparency and simplicity.
10. LLM is forced to return structured JSON output.
11. Error handling ensures failures don’t crash the system.
12. Job status lifecycle: pending → running → completed / failed.

Design assumptions:

1. This is an MVP, so no database is used.
2. Documents are assumed to be contracts or SLA-like files.
3. Ollama is available locally for LLM processing.
4. Policies are predefined and static.
5. Small local models may not be fully accurate.
6. System prioritizes stability over perfect accuracy.
7. Failures are handled gracefully instead of breaking the API.

What I would add to make it production-ready:

1. Add a database (PostgreSQL) for persistent job storage.
2. Use a queue system (Celery + Redis) for reliable background jobs.
3. Add authentication and authorization (JWT, OAuth).
4. Implement multi-user support with user accounts.
5. Add a simple UI for uploading documents and viewing reports.
6. Add retry logic for OCR and LLM failures.
7. Improve OCR for large and low-quality documents.
8. Add strict schema validation for LLM output.
9. Reduce hallucination using better prompts and validation.
10. Extract and show exact clause evidence for each policy.
11. Add logging, monitoring, and error tracking.
12. Implement rate limiting and file validation.
13. Add model fallback and selection strategies.
14. Introduce human review for uncertain outputs.
15. Containerize using Docker for deployment.
16. Add cloud deployment (AWS/GCP/Azure).
17. Ensure data backup and persistence.
18. Optimize performance for large documents.