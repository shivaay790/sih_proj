# InternSathi Recommendation Platform

AI-assisted internship discovery, resume personalization, and skill-gap guidance for the Government Internship System (InternSathi). The platform combines a FastAPI backend, a conversational bot service, and a React + Tailwind dashboard to help students discover opportunities, generate customized resumes, and follow targeted learning roadmaps that align with partner ministries and private organizations.

## Highlights
- **Dual FastAPI services** for the main recommendation API (`backend/api_main.py`) and the conversational dispute bot (`backend/bot_api.py`).
- **Resume intelligence pipeline** that parses PDF/DOCX uploads, enriches profiles with GitHub activity, extracts skills, and renders polished PDFs via Jinja2 templates.
- **Skill-gap analytics** and learning roadmaps driven by curated datasets in `database/`, including NPTEL/SWAYAM-aligned course schemas.
- **React dashboard** (`frontend/`) with student analytics, roadmap visualizations, internship search, and integrated bot support.
- **Turnkey scripts** (`start_all_servers.bat`, `setup_and_run.bat`) that launch backend, bot, and frontend experiences in separate terminals on Windows.

## Repository Structure
```
recommendation/
├── backend/               # FastAPI services, resume builder, scrapers, PDFs
│   ├── database/          # JSON data sources used by the APIs
│   ├── resume_builder/    # Standalone resume builder module and templates
│   ├── requirements.txt   # Python dependencies (install once per venv)
│   └── *.py               # Aggregation, AI customization, scraping, tests
├── frontend/              # Vite + React + Tailwind application
│   ├── src/               # Pages, components, contexts, schemas
│   └── package.json       # Node dependencies and scripts
├── database/              # High-level synthetic data shared across services
├── start_all_servers.bat  # Launch bot API, main API, and frontend together
└── README.md              # Project overview (this file)
```

## Prerequisites
- **Python** 3.10+ (recommended for `torch` and FastAPI tooling)
- **Node.js** 18+ and **npm** 9+
- Windows users can rely on the provided `.bat` scripts; macOS/Linux users can adapt the same commands manually.

> All Python dependencies belong in `backend/requirements.txt` (do not duplicate elsewhere).

## Setup

### 1. Backend (FastAPI + Resume Services)
```powershell
cd backend
python -m venv venv
venv\Scripts\activate           # On PowerShell, use .\venv\Scripts\Activate.ps1
pip install --upgrade pip
pip install -r requirements.txt
python -m spacy download en_core_web_sm  # or install the wheel listed at the bottom of requirements.txt
```

Create `.env` in `backend/` (optional keys fall back to demo defaults but production should override):
```
GITHUB_TOKEN=your_github_pat
GOOGLE_API_KEY=your_gemini_key
```

Run the main API:
```powershell
uvicorn api_main:app --reload --port 8000
```

Run the conversational bot API (separate terminal):
```powershell
uvicorn bot_api:app --reload --port 8001
```

### 2. Frontend (React + Vite)
```powershell
cd frontend
npm install
npm run dev -- --port 3000
```

The dashboard is now available at `http://localhost:3000`. Swagger docs for the APIs live at `http://localhost:8000/docs` and `http://localhost:8001/docs`.

### 3. One-Click Startup (Windows)
From the repository root:
```powershell
start_all_servers.bat
```
The script opens three terminals for the bot API (8001), main API (8000), and frontend (3000).

## Key Workflows
- **Resume parsing & skill analysis**: Upload resumes (`/parse-resume`) to receive structured entities, skill-match scoring, and recommendations sourced from `SkillExtractor` + curated requirements.
- **Customized resume generation**: Use `/build-resume` or `/generate-personalized-resume` to fetch GitHub activity, align with job descriptions, and render PDFs with templates in `backend/resume_builder/`.
- **Internship matching**: Data in `database/companies.json`, `database/candidates.json`, and `database/internships.json` powers company listings, skill matching, and dashboard analytics.
- **Conversational bot & dispute handling**: `backend/bot_service.py` integrates retrieval-augmented generation, audit logging, and dispute workflows accessible from the frontend bot view.

## Testing & Quality
- **Backend unit tests** live alongside services (e.g., `backend/test_*.py`). Activate the virtual environment before running:
  ```powershell
  cd backend
  venv\Scripts\activate
  pytest
  ```
- **Frontend linting**:
  ```powershell
  cd frontend
  npm run lint
  ```
- **Selenium scrapers** include helper scripts (`test_selenium_setup.bat`, `backend/test_selenium_scraper.py`) for validating headless scraping flows.

## Utilities
- `download_assets.py` / `download_company_logos.py`: Populate local asset folders for the frontend.
- `setup_and_run.bat`: Convenience bootstrapper that mirrors manual steps if you need a clean environment.
- `LOGO_DOWNLOAD_GUIDE.md`: Documentation for sourcing partner logos.

## Next Steps
- Configure production-ready store for resumes and logs (current defaults store files within `backend/`).
- Harden authentication/authorization (demo AuthContext is client-side only).
- Extend RAG document store by updating `database/rag_documents.json` and bot knowledge base loaders.

---
Need help or want to contribute? Document changes modularly, keep the shared JSON schemas in sync between backend and frontend, and follow the existing separation-of-concerns pattern throughout the stack.

