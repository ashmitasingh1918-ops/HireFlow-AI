# HireFlow AI

HireFlow AI is a multi-agent recruitment platform powered by FastAPI, Google Gemini, SQLite, and React/Vite. It automates resume screening, candidate registration, job creation, candidate evaluation and ranking, interview brief generation, and interview invitation email drafting.

## Project Structure

```text
HireFlow-AI/
├── backend/
│   ├── api/                # FastAPI application and endpoints
│   ├── agents/             # Gemini-powered recruitment agents & orchestrator
│   ├── database/           # SQLite schema initialization & connection helper
│   ├── tools/              # Database & candidate ranking tools
│   ├── utils/              # Gemini client & PDF resume text parser
│   ├── tests/              # Pytest suite
│   ├── pytest.ini          # Pytest configuration
│   ├── requirements.txt    # Backend Python dependencies
│   └── .env.example        # Backend environment variable template
├── frontend/
│   ├── src/                # React dashboard & API client (api.js)
│   ├── public/             # Static assets
│   ├── package.json        # Frontend dependencies & scripts
│   ├── vite.config.js      # Vite configuration
│   └── .env.example        # Frontend environment variable template
├── .gitignore
├── README.md
└── render.yaml             # Render Web Service blueprint for backend
```

## Environment Variables

### Backend (`backend/.env`)

Copy `backend/.env.example` to `backend/.env` for local development:

| Variable | Required | Default | Description |
| --- | --- | --- | --- |
| `GEMINI_API_KEY` | Yes | — | Google Gemini API key |
| `GEMINI_MODEL` | No | `gemini-3.5-flash` | Default model used by `utils.gemini_client` |
| `CORS_ORIGINS` | No | `http://localhost:5173,http://127.0.0.1:5173` | Comma-separated allowed frontend origins (e.g., your Vercel domain) |
| `FRONTEND_URL` | No | — | Optional single frontend origin added to CORS allowlist |
| `CORS_ORIGIN_REGEX` | No | — | Optional regex for preview origins (e.g., `https://.*\.vercel\.app`) |
| `DATABASE_PATH` | No | `backend/database/hireflow.db` | Explicit path to the SQLite database file |
| `UPLOAD_DIR` | No | `backend/uploads` | Temporary directory for uploaded PDF resumes (deleted after processing) |

### Frontend (`frontend/.env`)

Copy `frontend/.env.example` to `frontend/.env` when overriding the local API URL:

| Variable | Required | Default | Description |
| --- | --- | --- | --- |
| `VITE_API_URL` | Yes (in prod) | `http://127.0.0.1:8000` (dev only) | Base URL of the FastAPI backend (e.g., `https://your-backend.onrender.com`) |

## Local Development

### 1. Start the Backend (FastAPI)

Run from the `backend/` directory:

```bash
cd backend
python -m venv ../venv        # optional if venv already exists at repo root
# Activate your virtual environment, then install dependencies:
pip install -r requirements.txt
cp .env.example .env         # add your GEMINI_API_KEY
uvicorn api.main:app --reload --host 127.0.0.1 --port 8000
```

- Backend API: `http://127.0.0.1:8000`
- Health Check: `http://127.0.0.1:8000/health`
- Interactive Docs: `http://127.0.0.1:8000/docs`

### 2. Start the Frontend (React + Vite)

In a separate terminal:

```bash
cd frontend
npm install
npm run dev
```

- Frontend Dashboard: `http://localhost:5173`

### 3. Run Backend Tests

From the `backend/` directory:

```bash
cd backend
pytest
```

## Deployment

### Backend on Render

This repository includes a `render.yaml` blueprint configured for the `backend/` root directory:

1. Connect the GitHub repository to Render and create a **Web Service** (or use **Blueprint** to load `render.yaml`).
2. Configure the service settings:
   - **Root Directory:** `backend`
   - **Runtime:** Python
   - **Build Command:** `pip install -r requirements.txt`
   - **Start Command:** `uvicorn api.main:app --host 0.0.0.0 --port $PORT`
   - **Health Check Path:** `/health`
3. Set Environment Variables in Render:
   - `GEMINI_API_KEY`: your Gemini API key
   - `CORS_ORIGINS`: your deployed Vercel URL (e.g., `https://hireflow-ai.vercel.app`)
4. Verify deployment by visiting:
   - `https://<your-render-service>.onrender.com/health`

#### SQLite Persistence Limitation on Render

HireFlow AI currently uses SQLite (`backend/database/hireflow.db`) for demo simplicity. On **Render's free tier**, the filesystem is **ephemeral**, meaning SQLite database records (jobs, candidates, evaluations, email drafts) will not persist across service restarts, spins downs, or redeployments unless you attach a Render Persistent Disk (e.g., mounted at `/var/data` with `DATABASE_PATH=/var/data/hireflow.db`) or migrate to an external managed database. Tables are automatically initialized at FastAPI startup if the database file is empty or newly created.

### Frontend on Vercel

1. Import the repository in Vercel.
2. Configure project settings:
   - **Root Directory:** `frontend`
   - **Framework Preset:** Vite
   - **Build Command:** `npm run build`
   - **Output Directory:** `dist`
3. Add Environment Variable in Vercel:
   - `VITE_API_URL`: `https://<your-render-service>.onrender.com` (no trailing slash)
4. Deploy, then add your Vercel domain (`https://<your-app>.vercel.app`) to `CORS_ORIGINS` on Render and redeploy/restart the backend if needed.

## Testing the AI Agents

### 1. Resume Screening Agent & Full Recruitment Workflow

- **Via Dashboard:** Open the **Resume Screening** / **Dashboard** view in the frontend, select a job, upload a `.pdf` resume, and submit.
- **Via API:**
  - Resume extraction & registration only:
    ```bash
    curl -X POST http://127.0.0.1:8000/api/resume/analyze \
      -F "file=@/path/to/resume.pdf"
    ```
  - Full Resume -> Evaluation -> Email Draft workflow:
    ```bash
    curl -X POST http://127.0.0.1:8000/api/recruitment/run \
      -F "file=@/path/to/resume.pdf" \
      -F "job_id=1"
    ```
- Temporary PDFs are saved to `backend/uploads/` during processing and automatically deleted immediately afterward.

### 2. AI Recruitment Copilot & Manager Agent

- **Recruitment Copilot (Candidate Ranking + Interview Brief + Personalized Email Drafts):**
  - **Via Dashboard:** Open **Recruitment Copilot**, choose a target job and shortlist limit (`1`–`10`), and run the copilot.
  - **Via API:**
    ```bash
    curl -X POST "http://127.0.0.1:8000/api/copilot/run?job_id=1&limit=3"
    ```
- **Manager Agent (Natural-Language Job Creation & Candidate Registration):**
  - **Via Dashboard:** Use the natural-language command bar / job creation prompt.
  - **Via API:**
    ```bash
    curl -X POST http://127.0.0.1:8000/api/manager/request \
      -H "Content-Type: application/json" \
      -d '{"user_request": "Create a Backend Python Intern job in Engineering for freshers requiring Python, FastAPI, and SQL."}'
    ```
