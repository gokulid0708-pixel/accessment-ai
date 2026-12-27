# ACCESSMATE AI

**Tagline:** *Technology Without Barriers.*  
**Hackathon:** KG HackForge — Problem Statement #10: *The Digital Barrier – Services Everyone Cannot Access*

ACCESSMATE AI is a full-stack, multilingual, accessibility-first digital public service assistance platform designed for elderly users, persons with disabilities, people with limited digital literacy, and users facing language barriers. It helps people discover verified public services, understand requirements, explain notices or rejection letters, fill preparation forms using voice or text, review every field, and download a printable summary PDF — while keeping users strictly in control of their personal data and final actions.

---

## 1. Problem Statement
**The Digital Barrier – Services Everyone Cannot Access.**  
Many citizens struggle with complex government portals, technical terminology, English-only instructions, multi-step forms, and unreadable notices or rejection letters.

## 2. Proposed Solution
ACCESSMATE AI acts as a calm, multilingual companion that guides users through:

**Discover → Understand → Prepare → Fill → Review → Continue**

## 3. Core Features Implemented
- **Smart Onboarding (M1):** Language selection (Tamil, English, Hindi — extensible), interaction mode, text scaling, high contrast, reduced motion, speech speed, and skip option.
- **Multilingual AI Voice Assistant (M2):** Browser Web Speech API STT/TTS with explicit `idle`, `listening`, `processing`, `speaking`, and `error` states; Tamil, English, Hindi, and Tanglish support; repeat/pause/stop controls; speech speed slider; text fallback; and BHASHINI adapter ready for credentials.
- **AI Conversational Assistant (M3):** Modular intent recognition validated with Pydantic `StructuredIntent`, grounded local Verified RAG retrieval, optional OpenAI/Gemini LLM adapters, source citations, and user-confirmed suggested actions.
- **Smart Service Discovery (M4):** 8 service categories (Identity, Education, Certificates, Employment, Agriculture, Social Welfare, Public Healthcare, Banking) with search, voice search, filters, saved services, recently viewed, official portal URLs, and honest verification badges.
- **AI Eligibility Assistant (M5):** Configurable rules-based engine returning 3 exact outcomes (`criteria_satisfied`, `additional_info_required`, `criteria_unmet`), supporting document checklist, disclaimer, and save option.
- **AI Smart Form Filling (M6):** Conversational voice/text-to-field extraction, Mistake Prevention Engine (missing fields, formats, conflicting values, duplicate draft warning), Safe Practice Mode (fictional data), draft save/resume, explicit user approval gate, and ReportLab PDF generation clearly marked as a *PREPARED DRAFT*.
- **AI Document Intelligence (M7):** Private PDF/JPG/JPEG/PNG upload with validation, `pypdf` digital PDF extraction, optional `pytesseract` OCR adapter, editable OCR correction/manual fallback, **Talk to Your Document**, **Explain My Rejection**, dates/amounts/requirements extraction, and permanent delete.
- **Adaptive Accessibility Engine (M8):** Global text scaling, WCAG 2.2 AA+ high-contrast theme, keyboard navigation, skip link, visible focus rings, reduced motion, simplified UI, ARIA live announcements, and `axe-core` automated checks.
- **Application Management (M9):** Saved drafts, prepared applications, timeline, and honest non-submission status (zero fake government reference numbers).
- **Offline-Friendly PWA (M10):** Web manifest + service worker caching the app shell and previously viewed public service records (never private authenticated endpoints) + live offline indicator.
- **Human Assistance (M11):** Consent-based internal support request workflow with explicit opt-in before sharing any document.
- **Protected Admin Dashboard (M12):** Server-side RBAC, overview metrics, service CRUD (rebuilds RAG index live), source management, audit logs, and aggregate-only analytics.

---

## 4. Architecture

```mermaid
flowchart LR
    U["User (Voice / Text / Screen Reader)"] --> FE["React + Vite + TS + Tailwind + PWA"]
    FE -->|"REST API + JWT/Cookie"| API["FastAPI Backend"]
    API --> AUTH["Security Layer (scrypt + JWT + RBAC + Rate Limit)"]
    API --> ORCH["Modular AI Orchestrator"]
    ORCH --> RAG["Verified RAG Retriever (TF-IDF)"]
    ORCH --> LLM["Optional LLM Adapter (OpenAI / Gemini)"]
    ORCH --> BH["Optional BHASHINI Adapter"]
    API --> DOC["Document Intelligence (pypdf + optional Tesseract)"]
    API --> PDF["ReportLab PDF Draft Generator"]
    API --> DB[("Repository Layer: MongoDB Atlas / Local SQLite")]
    API --> ST[("Private Per-User Upload Storage")]
```

---

## 5. Technology Stack
- **Frontend:** React 18, Vite 6, TypeScript, Tailwind CSS 3, Framer Motion, React Router 6, TanStack Query 5, React Hook Form, Zod, Lucide Icons, Vitest, axe-core.
- **Backend:** Python 3.12+ (tested on 3.15), FastAPI, Pydantic v2, Uvicorn, PyJWT, httpx, ReportLab (BSD), pypdf (BSD-3), Pillow (MIT-CMU), pytest.
- **Database:** Dual repository adapter — MongoDB (`motor`, Apache-2.0) for production/Atlas, and ACID SQLite (`sqlite3` stdlib) for zero-config local execution.
- **Optional Adapters:** `motor`, `pytesseract` (Apache-2.0 + system Tesseract binary), `pymupdf` (AGPL-3.0 — review license before commercial use), `openai-whisper` (MIT).

---

## 6. Folder Structure

```text
d:\myteam2/
├── .env.example
├── .gitignore
├── DEVELOPMENT_STATUS.md
├── docker-compose.yml
├── render.yaml
├── vercel.json
├── docs/
│   ├── ARCHITECTURE.md
│   └── PITCH_DECK_OUTLINE.md
├── backend/
│   ├── Dockerfile
│   ├── requirements.txt
│   ├── requirements-optional.txt
│   ├── app/
│   │   ├── config.py
│   │   ├── main.py
│   │   ├── schemas.py
│   │   ├── security.py
│   │   ├── db/ (repository.py, sqlite_repo.py, mongo_repo.py, seed_data.py)
│   │   ├── services/ (ai_adapters.py, rag_engine.py, assistant_service.py, eligibility_service.py, form_service.py, pdf_service.py, document_service.py)
│   │   └── routes/ (auth.py, user.py, services.py, assistant.py, eligibility.py, forms.py, documents.py, applications.py, notifications.py, support.py, admin.py)
│   └── tests/test_api.py
└── frontend/
    ├── Dockerfile
    ├── nginx.conf
    ├── package.json
    ├── public/ (icon.svg, manifest.webmanifest, sw.js)
    └── src/
        ├── App.tsx, main.tsx, index.css
        ├── components/ (Layout.tsx, ServiceCard.tsx, VoiceButton.tsx, UniversalNavigator.tsx)
        ├── contexts/ (AccessibilityContext.tsx, AuthContext.tsx)
        ├── lib/ (api.ts, i18n.ts, speech.ts)
        ├── pages/ (Welcome, Onboarding, Auth, Dashboard, Assistant, Services, Eligibility, SmartForm, Documents, Applications, SettingsAndSupport, Admin)
        └── test/ (setup.ts, app.test.tsx)
```

---

## 7. Quick Start (Local Development)

### Prerequisites
- Node.js 20+ and `pnpm`
- Python 3.12+ (tested on 3.15)
- Optional: MongoDB Atlas URI (otherwise zero-config SQLite runs automatically)
- Optional: Tesseract OCR (`eng+tam+hin`) for image OCR

### 1. Backend
```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\pip.exe install -r requirements.txt
# Optional: copy ..\.env.example to .env and configure BOOTSTRAP_ADMIN_EMAIL / BOOTSTRAP_ADMIN_PASSWORD
.\.venv\Scripts\uvicorn.exe app.main:app --reload --port 8000
```
API docs: `http://localhost:8000/docs`  
Health check: `http://localhost:8000/api/health`

### 2. Frontend
```powershell
cd frontend
pnpm install
pnpm dev
```
Open: `http://localhost:5173`

---

## 8. Running with MongoDB Atlas or Docker Compose
- **MongoDB Atlas:** Install `pip install -r backend/requirements-optional.txt`, set `DATABASE_MODE=mongodb` and `MONGODB_URI=<your-uri>` in `backend/.env`.
- **Docker Compose:** Run `docker compose up --build` (includes MongoDB 7, FastAPI with Tesseract `eng+tam+hin`, and Nginx-served React frontend).

---

## 9. Key REST API Endpoints
- Auth: `POST /api/auth/register`, `POST /api/auth/login`, `POST /api/auth/admin/login`, `POST /api/auth/logout`, `GET /api/auth/me`, `POST /api/auth/forgot-password`
- User: `GET/PATCH /api/user/profile`, `GET/PATCH /api/user/accessibility`
- Services: `GET /api/services`, `GET /api/services/search`, `GET /api/services/categories`, `GET /api/services/{id}`
- Assistant: `GET /api/assistant/capabilities`, `POST /api/assistant/chat`, `POST /api/assistant/voice`, `GET /api/assistant/history`
- Eligibility: `POST /api/eligibility/check`
- Forms: `GET /api/forms/templates`, `POST /api/forms/extract`, `POST /api/forms/validate`, `GET /api/forms/drafts`, `POST /api/forms/draft`, `PATCH /api/forms/draft/{id}`, `POST /api/forms/generate-pdf`
- Documents: `GET /api/documents/engine-status`, `GET /api/documents`, `POST /api/documents/upload`, `POST /api/documents/ocr`, `POST /api/documents/explain`, `DELETE /api/documents/{id}`
- Applications: `GET /api/applications`, `GET /api/applications/{id}`, `POST /api/applications`, `DELETE /api/applications/{id}`
- Notifications: `GET /api/notifications`, `PATCH /api/notifications/{id}`
- Support: `POST /api/support/requests`, `GET /api/support/requests`, `POST /api/support/feedback`
- Admin (RBAC): `GET /api/admin/dashboard`, `GET/POST /api/admin/services`, `PATCH/DELETE /api/admin/services/{id}`, `GET/POST /api/admin/sources`, `GET /api/admin/analytics`

---

## 10. Testing
```powershell
# Backend integration & security tests
cd backend
.\.venv\Scripts\python.exe -m pytest -v

# Frontend TypeScript check, Vitest + axe-core accessibility tests, and production build
cd frontend
.\node_modules\.bin\tsc.cmd --noEmit
.\node_modules\.bin\vitest.cmd run
.\node_modules\.bin\vite.cmd build
```

---

## 11. Demo Workflow (Hackathon Presentation)
1. Open `/` → switch language between **தமிழ் / English / हिन्दी** → click **Get Started** to show Smart Onboarding.
2. Open **AI Assistant** → ask `"எனக்கு income certificate apply பண்ணணும்."` → show intent detection, Tamil reply, verified source citation, and suggested action confirmation.
3. Open **Services** → inspect **Income Certificate** with official portal reference (`tnesevai.tn.gov.in`) and Universal Service Navigator.
4. Open **Eligibility** → answer guided rules and view the three-outcome screening + document checklist.
5. Open **Smart Form Wizard** → click **Safe Practice Mode** OR type `"My name is Arun Kumar, mobile 9876543210, Coimbatore, income 120000"` → validate → approve final review → download the branded PDF draft.
6. Open **Documents** → upload a sample PDF rejection notice → inspect extracted dates/amounts → click **Explain My Rejection** and ask a question in **Talk to Your Document**.
7. Toggle **High Contrast** & **A+** from the top bar to demonstrate live adaptive accessibility.

---

## 12. Honest Limitations & Future Enhancements
- **No direct government portal submission:** This platform prepares drafts and guides users to genuine official portals; it does not connect to live e-Sevai/UIDAI/NSP submission APIs.
- **External AI/Speech credentials optional:** Without `LLM_API_KEY` or `BHASHINI_API_KEY`, the system uses verified local RAG templates and browser Web Speech API with text fallback.
- **Image OCR in local Windows sandbox:** Tesseract OCR is not pre-installed on this machine; digital PDF text extraction (`pypdf`) works out-of-the-box and image uploads fall back cleanly to manual text entry. The included `backend/Dockerfile` installs `tesseract-ocr` with `eng+tam+hin`.
- **Future enhancements:** Add Telugu, Kannada, Malayalam language packs; live authorized government API connectors where legally available; vector embeddings DB (Qdrant/Atlas Vector Search); screen-reader QA pass with NVDA/TalkBack; and Playwright E2E CI pipeline.
#   a c c e s s m e n t - a i  
 