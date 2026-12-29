# ACCESSMATE AI

> **Technology Without Barriers** — A multilingual, accessibility-first platform that helps citizens discover, understand, prepare, and review public service applications in **Tamil**, **English**, and **Hindi**.

![React](https://img.shields.io/badge/Frontend-React%2018%20%2B%20TypeScript-122B48?logo=react&logoColor=61DAFB)
![FastAPI](https://img.shields.io/badge/Backend-FastAPI%20%2B%20Pydantic%20v2-237A70?logo=fastapi&logoColor=white)
![Languages](https://img.shields.io/badge/Languages-Tamil%20%7C%20English%20%7C%20Hindi-F1B84B)
![Accessibility](https://img.shields.io/badge/Accessibility-WCAG%202.2%20AA%20Target-1E3A5F)
![PWA](https://img.shields.io/badge/Offline-PWA%20Ready-237A70)

---

## Table of Contents

- [Overview](#overview)
- [Key Features](#key-features)
- [Official-Style Form Filling](#official-style-form-filling)
- [Architecture](#architecture)
- [Tech Stack](#tech-stack)
- [Project Structure](#project-structure)
- [Getting Started](#getting-started)
- [Environment Configuration](#environment-configuration)
- [Testing & Quality Checks](#testing--quality-checks)
- [API Reference Summary](#api-reference-summary)
- [Deployment](#deployment)
- [Security & Honesty Guarantees](#security--honesty-guarantees)
- [Documentation](#documentation)

---

## Overview

Millions of citizens struggle with English-heavy government portals, dense legal wording, confusing multi-section forms, and unexplained rejection notices. **ACCESSMATE AI** guides users step by step through the full preparation journey:

**Discover → Understand → Check Eligibility → Fill Real-Style Form → Review & Sign → Download Draft PDF**

It is built as an **honest preparation companion** — it never invents personal data, never fabricates government reference numbers, and never submits forms on a user's behalf.

---

## Key Features

| Module | Capability |
| --- | --- |
| **Multilingual UI (EN / TA / HI)** | Full interface and voice support across Tamil, English, and Hindi with strict 100% key and placeholder parity (`npm run check:i18n`). |
| **Conversational AI Assistant & RAG** | Grounded TF-IDF retrieval over verified public service records with source citations and honest "cannot verify" fallbacks. Supports Tamil/Tanglish/English/Hindi queries and optional OpenAI/Gemini/BHASHINI adapters. |
| **Smart Service Discovery** | Searchable catalog of public services (Revenue, Welfare, Education, Identity, and more) with official portal links, verification status, required documents, and step-by-step guides. |
| **AI Eligibility Screening** | Deterministic rules engine returning three transparent outcomes: *Criteria appear satisfied*, *Additional information required*, or *One or more criteria appear unmet*. |
| **Official-Style Smart Forms** | Authentic government-form sheet layout with digit boxes, radio options, passport photo preview, live signature pad, enclosures checklist, voice-to-field autofill, and A4 PDF export. |
| **Document Intelligence** | Private upload of PDF/JPG/PNG notices with `pypdf` extraction (+ optional Tesseract OCR), date/amount extraction, editable text fallback, and plain-language rejection explanation. |
| **Adaptive Accessibility Engine** | High Contrast mode, dynamic text scaling (`85%`–`175%`), reduced motion, simplified UI mode, captions toggle, adjustable speech rate, visible focus indicators, and skip links. |
| **Applications & Draft Management** | Save private drafts, track prepared PDFs, manage saved services, and receive notifications — with zero fabricated official statuses. |
| **Human Assistance & Admin Console** | Consent-based support queue (explicit consent required before sharing any document) and RBAC-protected admin console for managing services, verified sources, and aggregate analytics. |
| **Offline-Friendly PWA** | Installable Progressive Web App with network-first HTML updates and service worker caching for core assets and public service listings. |

---

## Official-Style Form Filling

The Smart Form Wizard (`frontend/src/pages/SmartFormPage.tsx`) mirrors real official Indian government department applications while staying accessible and voice-friendly:

- **Two View Modes:**
  - **Official Form Sheet (Default):** Crisp double-bordered A4 paper-style layout with form code (e.g., `REV-INC-01`, `SWD-OAP-02`, `NSP-PMS-03`, `UID-ADR-04`), department masthead, `PREPARATION COPY` stamp, and date header.
  - **Step-by-Step Guided Mode:** Fill one numbered section at a time with Previous/Next controls — ideal for first-time, elderly, or screen-reader users.
- **Real Form Inputs:**
  - **10-box Mobile Number & 6-box PIN Code** digit grids with auto-advance, arrow/backspace navigation, and paste support.
  - **Radio circles** for concise choices such as Gender.
  - **Live INR Currency Preview** (Indian digit grouping, e.g., `₹1,20,000`) for income fields.
  - **35 × 45 mm Passport Photo Box** with optional client-side preview (stays strictly in browser memory).
  - **Interactive Declaration & Signature Pad:** Draw with mouse/touch/stylus or type a styled signature, embedded directly into the exported PDF.
  - **Enclosures Checklist Table** (`S.No | Document | Status | Ready?`).
- **Multilingual Voice-to-Field Autofill:** Deterministic Tamil, English, and Hindi parsers extract spoken names, dates, mobile numbers, addresses, and Indian-format spoken numbers (e.g., *"ஒரு லட்சத்து இருபதாயிரம்"* / *"one lakh twenty thousand"* / *"एक लाख बीस हजार"*) in milliseconds, with confirmation queues for ambiguous or overwritten fields.
- **Safe Persistence & Print:** Automatic local draft saving, private account cloud drafts, **Print Form** (`@media print` A4 rules), **Safe Practice Mode** with fictional demo data, and **explicit user approval gate** before generating the watermarked ReportLab A4 PDF.

---

## Architecture

```mermaid
flowchart LR
    subgraph Client["Frontend (React 18 + Vite + TS + Tailwind + PWA)"]
        UI["Accessible Pages & Official Form Sheet"]
        A11Y["AccessibilityContext (EN / TA / HI, Scale, Contrast)"]
        VOICE["Web Speech STT / TTS Wrapper"]
    end

    subgraph Server["Backend (FastAPI + Pydantic v2)"]
        AUTH["Auth & RBAC (scrypt + JWT + HttpOnly Cookie)"]
        CORE["Services, Eligibility, Forms, Documents, Admin"]
        PARSERS["Deterministic EN / TA / HI Voice Parsers"]
        RAG["Verified Local TF-IDF RAG Engine"]
        PDF["ReportLab Official-Style A4 PDF Generator"]
    end

    subgraph Storage["Persistence"]
        REPO["DataRepository Protocol"]
        SQLITE["SQLite (Local Zero-Config Dev)"]
        MONGO["MongoDB Atlas (Production)"]
    end

    Client --> AUTH --> CORE
    CORE --> PARSERS
    CORE --> RAG
    CORE --> PDF
    CORE --> REPO
    REPO --> SQLITE
    REPO --> MONGO
```

For full system and RAG pipeline diagrams, see [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md).

---

## Tech Stack

| Layer | Technologies |
| --- | --- |
| **Frontend** | React 18, TypeScript, Vite 6, Tailwind CSS, React Router, TanStack Query, Framer Motion, Lucide Icons, Zod |
| **Backend** | Python 3.11+, FastAPI, Pydantic v2, Uvicorn, PyJWT, ReportLab, pypdf, Pillow, httpx |
| **Database** | SQLite (zero-config local dev) · MongoDB Atlas via `motor` (production) |
| **AI & Speech** | Local TF-IDF RAG · Modular EN/TA/HI parsers · Web Speech API · Optional OpenAI, Gemini, BHASHINI, Whisper, Tesseract OCR adapters |
| **Testing** | pytest, Vitest, React Testing Library, `axe-core` accessibility audits, custom i18n parity checker |
| **Deployment** | Vercel (Frontend + Python Serverless `/api/*`) · Render (FastAPI) · Docker Compose |

---

## Project Structure

```text
accessmate-ai/
├── api/
│   └── index.py                  # Vercel Python Serverless entry point (/api/*)
├── backend/
│   ├── app/
│   │   ├── db/                   # Repository protocol, SQLite/MongoDB adapters, seed data & official forms
│   │   ├── routes/               # REST API routers (auth, services, assistant, forms, documents, admin, ...)
│   │   ├── services/             # Eligibility, RAG, PDF generator, document OCR & EN/TA/HI voice parsers
│   │   ├── config.py             # Environment-driven configuration
│   │   ├── main.py               # FastAPI app factory, middleware & startup seeding
│   │   ├── schemas.py            # Pydantic v2 request/response models
│   │   └── security.py           # scrypt hashing, JWT, rate limiter & upload validation
│   ├── tests/                    # Backend integration & multilingual parser tests
│   ├── Dockerfile
│   ├── requirements.txt
│   └── requirements-optional.txt # Optional motor, pytesseract, whisper adapters
├── docs/
│   ├── ARCHITECTURE.md           # Detailed architecture & security controls
│   ├── DEVELOPMENT_STATUS.md     # Module-by-module implementation & QA status
│   └── PITCH_DECK_OUTLINE.md     # Hackathon pitch deck outline
├── frontend/
│   ├── public/                   # PWA manifest, service worker & icons
│   ├── src/
│   │   ├── components/
│   │   │   ├── forms/            # DigitBoxInput, PhotoUploadBox, SignaturePad
│   │   │   └── ...               # Layout, ServiceCard, UniversalNavigator, VoiceButton
│   │   ├── contexts/             # AuthContext, AccessibilityContext
│   │   ├── lib/                  # API client, i18n & EN/TA/HI locale dictionaries, Web Speech wrapper
│   │   ├── pages/                # Application views including SmartFormPage
│   │   └── test/                 # Vitest + axe-core accessibility tests
│   ├── Dockerfile
│   ├── nginx.conf
│   └── package.json
├── scripts/
│   ├── check_i18n.mjs            # EN / TA / HI key, value & placeholder parity check
│   └── dev.mjs                   # Single-command local dev launcher (backend + frontend)
├── .env.example                  # Environment variable template
├── docker-compose.yml            # Full-stack local container setup
├── package.json                  # Root orchestration scripts
├── pyrefly.toml                  # Pyrefly type-checker path & venv config
├── pytest.ini                    # pytest configuration
├── render.yaml                   # Render backend deployment blueprint
├── requirements.txt              # Root Python deps for Vercel serverless functions
└── vercel.json                   # Vercel build, routing & security headers config
```

---

## Getting Started

### Prerequisites

- **Node.js** `>= 20` and **npm**
- **Python** `>= 3.11`

### 1. Clone & Configure Environment

```bash
git clone https://github.com/gokulid0708-pixel/accessment-ai.git
cd accessment-ai
cp .env.example backend/.env
```

*(Local development defaults to zero-config SQLite — no external database or API keys are required to run the full application.)*

### 2. Install Backend Dependencies

**Windows (PowerShell):**
```powershell
python -m venv backend\.venv
backend\.venv\Scripts\pip install -r backend\requirements.txt
```

**macOS / Linux:**
```bash
python3 -m venv backend/.venv
backend/.venv/bin/pip install -r backend/requirements.txt
```

### 3. Install Frontend Dependencies

```bash
npm install --prefix frontend
```

### 4. Run Both Servers Together

```bash
npm run dev
```

| Service | URL |
| --- | --- |
| **Frontend (React + Vite)** | `http://localhost:5173` |
| **Backend Health Check** | `http://127.0.0.1:8000/api/health` |
| **Interactive API Docs (Swagger)** | `http://127.0.0.1:8000/docs` |

You can also run them individually with `npm run dev:frontend` or `npm run dev:backend`.

### Optional: Run with Docker Compose

```bash
docker compose up --build
```

---

## Environment Configuration

Copy `.env.example` and configure only what you need:

| Variable | Default | Purpose |
| --- | --- | --- |
| `APP_ENV` | `development` | `development` \| `testing` \| `production` |
| `DATABASE_MODE` | `sqlite` | `sqlite` (local) \| `mongodb` (production) |
| `MONGODB_URI` | *(empty)* | Required when `DATABASE_MODE=mongodb` |
| `JWT_SECRET` | *(dev key)* | Strong random secret (required in production) |
| `BOOTSTRAP_ADMIN_EMAIL` / `BOOTSTRAP_ADMIN_PASSWORD` | *(empty)* | Optional first-run admin account (never hardcoded) |
| `LLM_PROVIDER` | `none` | `none` (verified local RAG) \| `openai` \| `gemini` |
| `BHASHINI_API_KEY` / `BHASHINI_USER_ID` | *(empty)* | Optional Indian-language speech/translation pipeline |
| `TESSERACT_CMD` / `OCR_LANGUAGES` | `eng+tam+hin` | Optional local OCR binary for scanned images |
| `VITE_API_BASE_URL` | `/api` | Frontend API base URL override when deploying separately |

---

## Testing & Quality Checks

Run all verification checks from the repository root:

```bash
# Backend integration & multilingual voice parser tests
npm run test:backend

# Frontend unit, i18n parity & axe-core accessibility tests
npm run test:frontend

# Standalone EN / TA / HI dictionary parity verification
npm run check:i18n

# Production TypeScript & Vite build
npm run build
```

---

## API Reference Summary

All endpoints are served under `/api`:

| Group | Endpoints |
| --- | --- |
| **Health** | `GET /api/health` |
| **Auth** | `POST /api/auth/register`, `/login`, `/admin/login`, `/logout`, `/forgot-password` · `GET /api/auth/me` |
| **User & A11y** | `GET/PATCH /api/user/profile`, `/api/user/accessibility` |
| **Services** | `GET /api/services`, `/api/services/search`, `/api/services/categories`, `/api/services/{id}` |
| **Assistant** | `GET /api/assistant/capabilities`, `/history` · `POST /api/assistant/chat`, `/voice` |
| **Eligibility** | `POST /api/eligibility/check` |
| **Smart Forms** | `GET /api/forms/templates`, `/drafts` · `POST /api/forms/extract`, `/validate`, `/draft`, `/generate-pdf` · `PATCH /api/forms/draft/{id}` |
| **Documents** | `GET /api/documents/engine-status` · `POST /api/documents/upload`, `/ocr`, `/explain` · `DELETE /api/documents/{id}` |
| **Applications** | `GET/POST /api/applications` · `GET/DELETE /api/applications/{id}` |
| **Notifications** | `GET /api/notifications` · `PATCH /api/notifications/{id}` |
| **Support** | `GET/POST /api/support/requests` · `POST /api/support/feedback` |
| **Admin (RBAC)** | `GET /api/admin/dashboard`, `/analytics` · `POST /api/admin/services`, `/sources` |

---

## Deployment

- **Vercel (Full-Stack Preview):** Configured via `vercel.json` + `api/index.py` + root `requirements.txt`. Serves the React frontend and FastAPI `/api/*` routes from the same domain. Set `DATABASE_MODE=mongodb` and `MONGODB_URI` for persistent storage across cold starts.
- **Render (Dedicated Backend):** Configured via `render.yaml` pointing to `backend/` with `motor` installed for MongoDB Atlas. Set `VITE_API_BASE_URL` on the frontend host to the Render service URL.
- **Docker:** Use `docker-compose.yml` for containerized MongoDB + FastAPI + Nginx/React.

---

## Security & Honesty Guarantees

- **No fake submissions or statuses:** Every generated PDF carries a prominent `PREPARED DRAFT — NOT OFFICIALLY SUBMITTED` watermark and notice.
- **Zero hardcoded credentials:** Admin bootstrap strictly reads environment variables; passwords use stdlib `hashlib.scrypt` with per-user salts and constant-time comparison.
- **Strict data isolation:** Server-side ownership checks protect all user drafts, uploaded documents, applications, notifications, and support requests.
- **Validated uploads & signatures:** File extension/MIME/magic-byte verification on uploads, and strict PNG data-URL validation on embedded form signatures.
- **Privacy by design:** Passport photo previews stay strictly in browser memory; explicit consent is required before sharing any document with support.
- **Security headers & rate limiting:** Per-IP API/auth rate limiting alongside `X-Content-Type-Options`, `X-Frame-Options`, and `Referrer-Policy`.

---

## Documentation

- [Architecture & Security Controls](docs/ARCHITECTURE.md)
- [Development Status](docs/DEVELOPMENT_STATUS.md)
- [Pitch Deck Outline](docs/PITCH_DECK_OUTLINE.md)

---

*Built for accessible digital public services — **ACCESSMATE AI: Technology Without Barriers.***
