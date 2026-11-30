# Technical Plan: Japanese Vocabulary Notebook

**Feature ID:** `001-japanese-vocab-notebook`  
**Spec Reference:** `specs/001-japanese-vocab-notebook/spec.md`  
**Constitution Reference:** `.specify/memory/constitution.md`  

---

## 1. System Architecture Overview

The system is a lightweight, local-first web application designed to run on any personal computer without external runtime dependencies (no Node.js, no Docker required; pure Python 3.12+).

```
┌───────────────────────────────────────────────────────────┐
│              Browser Client (Vanilla HTML/CSS/ES6)        │
│  - Tra cứu (Search)    - Sổ tay (Notebook)                │
│  - Flashcard Ôn tập    - Thống kê & Sao lưu (Import/Export)│
└─────────────────────────────┬─────────────────────────────┘
                              │ HTTP / REST JSON
┌─────────────────────────────▼─────────────────────────────┐
│                 Python 3.12 + Flask Backend                │
│  - Static & Template Server (`/`, `static/`, `templates/`)│
│  - REST API Routes (`/api/search`, `/api/vocab`, etc.)    │
│  - Service Layer:                                         │
│    ├─ JishoService (Words, Readings, Senses, Furigana)    │
│    ├─ KanjiService (KanjiAPI.dev details + Han Viet)      │
│    ├─ TranslationService (Multi-tier Fallback Engine)     │
│    └─ VocabRepository (SQLite database manager)           │
└───────────────────────┬───────────────────────────┬───────┘
                        │                           │
                        ▼                           ▼
          ┌───────────────────────────┐    ┌─────────────────┐
          │     External REST APIs    │    │  Local SQLite   │
          │  - Jisho API              │    │  (data/vocab.db)│
          │  - KanjiAPI.dev           │    └─────────────────┘
          │  - Multi-tier Translation │
          └───────────────────────────┘
```

---

## 2. Directory Structure

```text
nihongo/
├── .specify/
│   └── memory/
│       └── constitution.md
├── specs/
│   └── 001-japanese-vocab-notebook/
│       ├── spec.md
│       ├── plan.md
│       └── tasks.md
├── app.py                      # Flask entrypoint & application factory
├── config.py                   # Configuration & default settings
├── services/
│   ├── __init__.py
│   ├── db.py                   # SQLite schema initialization and CRUD repository
│   ├── jisho_service.py        # Jisho API client & furigana parsing
│   ├── kanji_service.py        # KanjiAPI.dev client & Kanji breakdown
│   └── translation_service.py  # Resilient translation with fallback chain
├── static/
│   ├── css/
│   │   └── style.css           # Modern, responsive, Japanese-optimized CSS
│   └── js/
│       ├── app.js              # State management, router/tabs, API client
│       ├── search.js           # Search view & dictionary rendering
│       ├── notebook.js         # Saved vocabulary list, filter, edit, delete
│       └── flashcard.js        # Flashcard review mode logic & hotkeys
├── templates/
│   └── index.html              # Clean single-page HTML5 structure
├── data/                       # Local SQLite database directory (auto-created)
│   └── vocab.db
├── tests/
│   ├── test_services.py        # Unit tests for Jisho, Kanji, and Translation
│   └── test_api.py             # Integration tests for Flask endpoints
├── requirements.txt            # Python dependencies
├── run.py                      # Convenient startup script
└── README.md                   # User manual & developer guide
```

---

## 3. Data Schema & Persistence (SQLite)

Database file: `data/vocab.db`

### Table: `vocab`
| Column | Type | Description |
|---|---|---|
| `id` | INTEGER PRIMARY KEY AUTOINCREMENT | Unique ID |
| `word` | TEXT NOT NULL UNIQUE | Main word representation (e.g. `勉強`, `猫`) |
| `reading` | TEXT NOT NULL | Kana reading (e.g. `べんきょう`, `ねこ`) |
| `furigana_json` | TEXT | JSON array of `{ruby, rt}` segments for rendering |
| `parts_of_speech` | TEXT | Comma-separated or JSON list of POS |
| `senses_json` | TEXT | JSON array of dictionary definitions (English) |
| `vietnamese_meanings_json` | TEXT | JSON array of translated Vietnamese definitions |
| `kanji_data_json` | TEXT | JSON array of Kanji breakdown objects |
| `jlpt_level` | TEXT | JLPT level (e.g. `N5`, `N3`) |
| `notes` | TEXT | Personal learner notes |
| `tags` | TEXT | Comma-separated user tags (e.g. `JLPT N3, Du lịch`) |
| `status` | TEXT DEFAULT 'learning' | Status: `learning` or `mastered` |
| `review_count` | INTEGER DEFAULT 0 | Number of times reviewed in flashcard |
| `last_reviewed_at` | TIMESTAMP | Last review timestamp |
| `created_at` | TIMESTAMP DEFAULT CURRENT_TIMESTAMP | Date saved |
| `updated_at` | TIMESTAMP DEFAULT CURRENT_TIMESTAMP | Date updated |

### Table: `api_cache`
| Column | Type | Description |
|---|---|---|
| `cache_key` | TEXT PRIMARY KEY | Hash/Key (e.g. `jisho:keyword`, `kanji:漢`) |
| `response_json` | TEXT NOT NULL | Cached JSON response |
| `created_at` | TIMESTAMP DEFAULT CURRENT_TIMESTAMP | Cache creation timestamp |

---

## 4. API Specification & Integration Details

### 4.1 Word Lookup (`JishoService`)
- Endpoint: `https://jisho.org/api/v1/search/words?keyword={keyword}`
- Output parsing:
  - Extract slug, japanese (`word`, `reading`).
  - Generate furigana breakdown matching Kanji to kana characters.
  - Senses: english definitions, parts_of_speech, tags.
  - Extract all individual Kanji characters using Unicode regex `[\u4e00-\u9faf]`.

### 4.2 Kanji Analysis (`KanjiService`)
- For each Kanji character:
  - Endpoint: `https://kanjiapi.dev/v1/kanji/{char}`
  - Extract: `kanji`, `grade`, `stroke_count`, `meanings`, `kun_readings`, `on_readings`, `name_readings`, `jlpt`.
  - Sino-Vietnamese (Hán Việt) lookup: Built-in mapping for common Kanji characters to provide instantaneous Hán Việt readings (e.g. `勉` -> `MIỄN`, `強` -> `CƯỜNG/CƯỠNG`).

### 4.3 Translation Fallback Chain (`TranslationService`)
- Goal: Translate definitions into natural Vietnamese with 100% reliability.
- **Chain:**
  1. **Primary:** Google Translate Client API (`translate.googleapis.com/translate_a/single?client=gtx&sl=en&tl=vi&dt=t&q={text}`) or direct JA -> VI.
  2. **Secondary Fallback:** MyMemory Translated API (`api.mymemory.translated.net/get?q={text}&langpair=en|vi`).
  3. **Tertiary Fallback:** If internet is disconnected or all APIs fail, preserve original English dictionary glosses cleanly and mark with `[Bản gốc Tiếng Anh]`.

### 4.4 Flask REST Endpoints
- `GET /api/search?keyword=<query>`: Proxies, translates, aggregates Kanji breakdown, and returns complete word object.
- `GET /api/vocab`: Filter by `q`, `tag`, `status`, sort by `created_at`, `word`, `review_count`.
- `POST /api/vocab`: Create or update word.
- `GET /api/vocab/<id>`: Get single vocabulary item.
- `PUT /api/vocab/<id>`: Update notes, tags, status.
- `DELETE /api/vocab/<id>`: Remove word.
- `POST /api/vocab/<id>/review`: Increment review count, update status based on rating.
- `GET /api/tags`: List unique tags.
- `GET /api/stats`: Return total count, mastered count, learning count, JLPT distribution.
- `GET /api/export`: Download all records as JSON.
- `POST /api/import`: Upload and merge/replace records from JSON.

---

## 5. Frontend & UI Design
- **Single Page Application (SPA) structure:** Zero-reload tab navigation:
  - 🔍 **Tra cứu (Search):** Prominent search bar, quick suggestions, detailed card with furigana ruby tags, audio playback (Web Speech API for native Japanese voice), Vietnamese and English meanings, Kanji breakdown tiles, one-click save.
  - 📖 **Sổ tay (Notebook):** Filterable list, search within notes, badge tags, quick status toggle (Đang học / Đã thuộc), edit notes modal, delete.
  - 🗂️ **Ôn tập (Flashcards):** Minimalist card UI, 3D flip animation, hotkeys (Space to flip, 1: Cần ôn lại, 2: Đã thuộc), progress counter.
  - 📊 **Thống kê & Cài đặt (Stats & Tools):** Mastery metrics, JSON backup export & import.
- **Styling:** CSS3 modern layout, Japanese typographic aesthetic, clean dark/light mode accents, zero external CSS/JS libraries needed.
