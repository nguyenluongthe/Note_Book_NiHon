# Project Constitution: Japanese Vocabulary Notebook (Sổ tay từ vựng tiếng Nhật)

## 1. Core Principles & Philosophy
- **Spec-Driven Development (SDD):** All development follows the GitHub Spec Kit lifecycle: Constitution -> Specify (`spec.md`) -> Plan (`plan.md`) -> Tasks (`tasks.md`) -> Implementation (`implement`). Code must strictly satisfy specifications.
- **Local-First & Lightweight:** The system must run on standard personal computers with minimal setup overhead. No heavy runtime dependencies, node_modules, or frontend build pipelines (No React, Vue, Angular, Webpack, etc.).
- **Resilience & Graceful Degradation:** External APIs (Jisho, KanjiAPI, Translation services) can fail, rate-limit, or lack specific data. The application must feature robust fallbacks (e.g. translation fallback chains, offline/cached responses, and graceful error messages).
- **Simplicity & Maintainability:** Pure Python 3.12 + Flask backend, SQLite local database, and semantic HTML5, modern CSS3, Vanilla ES6 JavaScript frontend.

## 2. Technology Stack & Hard Constraints
- **Backend:** Python 3.12+ with Flask (lightweight microframework).
- **Database:** SQLite3 (embedded file-based database, zero-configuration, ACID compliant).
- **Frontend:** Vanilla HTML5, CSS3 (Modern Flexbox/Grid, Dark/Light friendly clean aesthetics), modern ES6 JavaScript (Fetch API, modules if needed, DOM manipulation, Web Speech API for Japanese pronunciation).
- **External Data Providers:**
  - Word dictionary & furigana: Jisho API (`https://jisho.org/api/v1/search/words?keyword=...`).
  - Kanji structural breakdown: KanjiAPI.dev (`https://kanjiapi.dev/v1/kanji/...`).
  - Translation engine: Multi-tier fallback architecture (Tier 1: Google Translate API endpoint; Tier 2: MyMemory API; Tier 3: English gloss fallback from Jisho).
- **Banned Patterns:**
  - No bloated NPM dependencies, no Node.js required for runtime.
  - No heavy ORM overhead (direct sqlite3 standard library or lightweight helper with parameterization to prevent SQL injection).
  - No monolithic untestable scripts.

## 3. Architecture & Data Flow
- **Client-Server Contract:** RESTful JSON endpoints (`/api/...`) connecting the Vanilla JS client to the Flask backend.
- **Static Assets:** Served directly by Flask from `static/` and `templates/`.
- **Database Isolation:** Database access strictly encapsulated in repository/database module.
- **API Aggregator:** Backend acts as proxy & aggregator for Jisho, KanjiAPI, and Translation, protecting client from CORS issues, adding local caching, and consolidating data into clean JSON schemas for the UI.

## 4. Quality & Verification Standards
- Automated unit and integration tests for dictionary lookup, translation fallback, Kanji breakdown, and CRUD operations on the vocabulary notebook.
- Responsive design friendly to desktop and tablet/mobile viewports.
