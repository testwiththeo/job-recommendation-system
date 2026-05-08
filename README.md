# Job Recommendation System

A full-stack job recommendation system that matches alumni skill profiles to job vacancies using **TF-IDF + Cosine Similarity** as the ML engine.

---

## Repository Structure

```
job-recommender-system/
├── backend/    # FastAPI REST API + ML engine
└── frontend/   # Next.js web application
```

---

## Backend

**Stack:** FastAPI · PostgreSQL · SQLAlchemy 2.0 (async) · scikit-learn · JWT

- 11 REST endpoints: auth, profiles, job CRUD, recommendations
- TF-IDF recommendation engine over 600K+ Jobstreet job vacancies
- 62 automated tests (pytest-asyncio) — 100% pass rate

→ See [`backend/README.md`](backend/README.md) for full setup guide.

## Frontend

**Stack:** Next.js 14 · TypeScript · Tailwind CSS

- Login / Register pages
- Job listing with recommendation view
- Connects to the FastAPI backend

---

## Quick Start

```bash
# 1. Backend
cd backend
python3 -m venv venv && source venv/bin/activate
pip install --prefer-binary -r requirements.txt
cp .env.example .env          # fill in DATABASE_URL and SECRET_KEY
sudo bash setup_postgres.sh   # Arch/CachyOS — installs + configures PostgreSQL
uvicorn app.main:app --reload --port 8000

# 2. Frontend
cd frontend
npm install
npm run dev
```

API docs: http://localhost:8000/docs  
Frontend: http://localhost:3000
