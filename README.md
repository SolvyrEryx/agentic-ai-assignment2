<div align="center">

# ScholarDesk

### A learning workspace by Rahul J

**Less searching. More understanding.**

Turn course PDFs into cited study material, practise with reviewed questions, and keep your next revision session within reach.

[![Checks](https://github.com/SolvyrEryx/agentic-ai-assignment2/actions/workflows/checks.yml/badge.svg)](https://github.com/SolvyrEryx/agentic-ai-assignment2/actions/workflows/checks.yml)

[Quick start](#quick-start) · [What's new](#made-for-focused-revision) · [Architecture](#how-it-works) · [Verification](VALIDATION.md)

</div>

![ScholarDesk workspace](docs/workspace.jpg)

## A calmer place to learn

ScholarDesk brings document-grounded study notes, assessment generation and teacher review into one workspace. Students can inspect source citations, take an interactive quiz and revisit the questions they missed. Teachers can upload course PDFs, inspect generation runs and approve content before final delivery.

The design uses parchment backgrounds, warm copper accents, serif headings and quiet transitions. Navigation stays familiar across learning, revision and teacher workspaces, with reduced-motion support and responsive layouts.

**Rahul J — interface redesign, rebranding and revision features.** This is an MIT-licensed adaptation; the required copyright notice is preserved in [LICENSE](LICENSE).

## Made for focused revision

Two additions make the study-to-practice loop more useful:

| Addition | What it does |
| --- | --- |
| **Revision Shelf** | Bookmark generated study notes, search by chapter or document, remove bookmarks, and download a Markdown revision notebook. Citations remain attached. |
| **Quiz Review Export** | Download your attempt, answer key and explanations. A focused revision list highlights incorrect or unanswered MCQs. Descriptive answers are clearly marked as ungraded. |

The shelf and quiz attempts are stored in the current Streamlit session. Download them before closing or restarting. Attempt reports include answer keys; keep them private during an active assessment.

### Core workspaces

- **Overview & Dashboard:** workspace entry points and operational status.
- **Documents & Library:** teacher-authorized PDF upload, indexing and document management.
- **Study Materials:** chapter summaries, explanations and citations, with retrieval preview.
- **Quiz Generator & Take Quiz:** MCQs, descriptive questions, progress and local MCQ scoring.
- **Teacher Approvals:** authenticated approval/rejection of reviewed content.
- **Workflow Monitor:** retrieval, agents, specialist verification and approval states.
- **Revision Shelf:** session-local saved notes with portable export.

## Quick start

Use **Python 3.11**. Windows is supported; the pinned dependency files now exclude Linux-only `uvloop` on Windows.

```bash
git clone https://github.com/SolvyrEryx/agentic-ai-assignment2.git
cd agentic-ai-assignment2
```

### Windows

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
Copy-Item .env.example .env
```

In `.env`, set a valid `GOOGLE_API_KEY` for Gemini generation **and embeddings**. Configure a strong `TEACHER_API_KEY`; do not use the development placeholder for a shared deployment.

Start these in separate terminals, from the project root:

```powershell
# Terminal 1: backend
.\.venv\Scripts\python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8000

# Terminal 2: independent verification specialist
.\.venv\Scripts\python.exe -m app.a2a.specialist_server

# Terminal 3: frontend
.\.venv\Scripts\python.exe -m streamlit run frontend/Home.py
```

Open **http://127.0.0.1:8501**. API documentation: **http://127.0.0.1:8000/docs**.

For macOS/Linux, use `python3 -m venv .venv` and `.venv/bin/python` in place of the Windows executable. Copy the environment template with `cp .env.example .env`.

### First study session

1. Choose **Teacher** in the sidebar and verify the teacher key configured in `.env`.
2. Upload a text-based chapter PDF under **Documents**.
3. Open **Study Materials**, select the document and chapter/topic, then run generation.
4. Inspect retrieved evidence, generated notes, questions and accuracy review. Complete teacher approval when requested.
5. Save useful notes to **Revision Shelf**.
6. Load the generated request ID in **Take Quiz**, answer the questions and submit.
7. Download the attempt report and revision notebook.

The sample PDFs are synthetic teaching fixtures, not evaluation results or licensed textbooks. Generate them again with `python scripts/generate_sample_pdfs.py` if needed.

## How it works

```mermaid
flowchart TD
    PDF[Teacher uploads PDF] --> Ingest[Extract pages and chunk text]
    Ingest --> Index[Gemini embeddings / Chroma]
    Request[Chapter and assessment request] --> RAG[Retrieve supporting evidence]
    Index --> RAG
    RAG --> Analyst[Content Analyst]
    Analyst --> Quiz[Quiz Creator]
    Quiz --> Review[Accuracy Reviewer]
    Review --> Route[LangGraph routing]
    Route -->|More verification needed| A2A[Separate A2A specialist]
    A2A --> Approval[Teacher approval]
    Route --> Approval
    Approval -->|Approved| Final[Final material]
    Final --> Revision[Saved notes and quiz review]
    Final --> Optional[Optional n8n and email delivery]
```

**CrewAI** coordinates the content analyst, question creator and accuracy reviewer. **LangGraph** controls workflow state, bounded revisions and human approval, with SQLite checkpoints. The verification specialist runs as a separate HTTP process. Retrieval preserves document/page information for inspectable citations.

```text
app/
  agents/          Specialist roles, prompts and schemas
  rag/             PDF ingestion, embeddings, chunks and Chroma retrieval
  crew/            CrewAI generation pipeline
  workflow/        LangGraph nodes, routing and checkpointing
  a2a/             Independent verification service
  services/        Generation, approval and optional delivery
  api/             FastAPI endpoints and authorization
frontend/
  Home.py          Application entry point
  pages/           Learning and teacher workspaces
  components/      Shared navigation, citations and cards
  revision.py      Saved-note and quiz-report logic
  styles/          Base components and ScholarDesk redesign
tests/             Unit, integration and Streamlit interaction checks
n8n/workflows/     Optional automation template
```

## Optional delivery integrations

The core learning interface does not require Gmail or n8n. Automated distribution needs additional configuration:

- Import `n8n/workflows/scholardesk_approved_content_delivery.json` into your own n8n instance.
- Configure `N8N_WEBHOOK_URL`, a strong `N8N_SHARED_SECRET` and your own SMTP credential.
- Set `SMTP_FROM_EMAIL`, recipient/test-inbox settings and IMAP configuration when using receipt verification.
- Do not place a real sender address, credentials or private inbox results in the repository.

The template contains no configured personal sender fallback. External delivery is gated by approval. No email was sent while preparing this adaptation. Live delivery and inbox receipt require your own credentials and separate verification.

## Verification

```powershell
.\.venv\Scripts\python.exe -m pytest -m "not live" -q
.\.venv\Scripts\python.exe -m pip check
```

The local non-live suite passed **184 tests**, including API authorization, RAG contracts, graph routing, human-approval lifecycle and Streamlit interactions. Four tests requiring live services were deselected. The suite includes regression checks for the new revision shelf, report exports, source-citation preservation and quiz-retake reset.

Tests using injected model responses are not live Gemini validation. No real Gemini, SMTP or IMAP credentials were configured during this work. See [VALIDATION.md](VALIDATION.md) for the exact checks and limitations. GitHub Actions runs the non-live suite on Linux; the badge reflects its latest result.

## Configuration, cost and privacy

The frontend, API, SQLite and embedded Chroma run locally. **Gemini generation and embedding requests are external API calls** and are subject to your account's model access, quotas and pricing. There is no guarantee of unlimited free use.

Uploaded PDFs and workflow data are persisted under local `data/`; logs and generated evidence stay out of Git. Inference can send retrieved excerpts to Gemini. Use course material you are allowed to process with that provider. Student role does not attach teacher credentials; teacher operations require API authorization.

For an existing installation, note that branding-related defaults changed to `scholardesk_materials`, `scholardesk.db` and `SCHOLARDESK_REQUEST_TIMEOUT` / `SCHOLARDESK_GENERATION_TIMEOUT`. Keep explicit environment overrides if you need to retain an existing data store. Older runtime data is not automatically migrated.

## Practical limits

- Text-based PDFs work best. Image-only/scanned material needs OCR; tables and equations may extract imperfectly.
- Generated material and source citations require human review. A citation is not proof that an answer is correct.
- MCQ grading uses local exact matching against the returned answer key. Descriptive responses are not automatically scored.
- Revision bookmarks and quiz answers are temporary session data; they are not durable accounts or a database-backed grade book.
- Default teacher credentials are for local development only. Configure real secrets before sharing the app.
- Docker/n8n/SMTP/IMAP deployment was not tested live for this adaptation. Do not treat CI as an external-service certification.

## Licence

MIT. Rahul J's redesign and additions are covered alongside the retained required copyright notice. Read [LICENSE](LICENSE) before redistribution. Third-party libraries retain their own licences.

---

<div align="center">ScholarDesk · Rahul J<br><em>Read with purpose. Practise with clarity.</em></div>
