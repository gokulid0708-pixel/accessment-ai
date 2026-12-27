# ACCESSMATE AI — Architecture Documentation

## System Overview
```mermaid
flowchart TD
    subgraph Client["Frontend (React 18 + TypeScript + Tailwind + PWA)"]
        UI["Accessible Pages (32 Routes)"]
        A11Y["AccessibilityContext (Scale, Contrast, Motion, Lang)"]
        VOICE["Web Speech STT/TTS Wrapper"]
        SW["Service Worker (App Shell + /api/services Cache)"]
    end

    subgraph Server["Backend (FastAPI + Pydantic v2)"]
        MW["CORS + Rate Limiter + Security Headers"]
        AUTH["Auth & RBAC (scrypt + JWT + HttpOnly Cookie)"]
        SVC_API["Services, Eligibility, Forms, Applications, Support, Admin"]
        AI["AI Orchestrator"]
        DOC["Document Intelligence"]
        PDF["ReportLab PDF Draft Engine"]
    end

    subgraph Adapters["Pluggable External Adapters"]
        LLM["LLM Adapter (none | openai | gemini)"]
        BH["BHASHINI Pipeline Adapter"]
        WH["Whisper Fallback Adapter"]
        TESS["Tesseract OCR (Optional Binary)"]
    end

    subgraph Storage["Persistence"]
        REPO["DataRepository Protocol (18 Collections)"]
        MONGO["MongoDB Atlas (motor)"]
        SQLITE["Local ACID SQLite (Zero-Config Dev)"]
        FS["Private Per-User Upload Storage"]
    end

    Client --> MW --> AUTH --> SVC_API
    MW --> AI
    MW --> DOC
    SVC_API --> PDF
    AI --> LLM
    AI --> BH
    AI --> WH
    DOC --> TESS
    SVC_API --> REPO
    AI --> REPO
    DOC --> REPO
    DOC --> FS
    REPO --> MONGO
    REPO --> SQLITE
```

## RAG Knowledge Pipeline
```mermaid
flowchart LR
    S["Verified Service Records"] --> N["Clean & Normalize Text"]
    N --> K["Store in knowledge_documents"]
    K --> T["Tokenize (EN / TA / HI + Tanglish Aliases)"]
    T --> I["Build TF-IDF Index"]
    Q["User Query"] --> T2["Tokenize & Expand"]
    T2 --> R["Cosine Similarity Ranking"]
    I --> R
    R --> G{"Score >= Threshold?"}
    G -->|"Yes"| C["Return Grounded Reply + Source Citations"]
    G -->|"No"| U["Honest 'Cannot Verify' Response"]
```

## Security Controls
- Memory-hard password hashing with stdlib `hashlib.scrypt` + per-user random salt + constant-time `hmac.compare_digest`.
- JWT signed with environment-supplied `JWT_SECRET` (production fails fast if unset).
- HttpOnly cookie + Bearer token support.
- Strict server-side ownership checks on `documents`, `form_drafts`, `applications`, `notifications`, and `support_requests`.
- File upload validation: extension allowlist, MIME check, max size, magic byte verification, sanitized filename, internal disk paths never returned.
- Admin routes protected by `require_admin` RBAC dependency; zero hardcoded admin passwords.
- Explicit user consent required before attaching documents to support requests.
- Rate limiting middleware + `X-Content-Type-Options`, `X-Frame-Options`, `Referrer-Policy`.
