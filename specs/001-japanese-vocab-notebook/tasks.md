# Implementation Tasks: Japanese Vocabulary Notebook

**Feature ID:** `001-japanese-vocab-notebook`  
**Plan Reference:** `specs/001-japanese-vocab-notebook/plan.md`  

---

## Phase 1: Scaffolding & Dependencies
- [x] **T1.1:** Create `requirements.txt` with Flask and urllib/requests utilities.
- [x] **T1.2:** Configure application entrypoint `app.py`, `config.py`, and project directory structure (`services/`, `static/`, `templates/`, `data/`, `tests/`).

## Phase 2: Database & Storage Engine
- [x] **T2.1:** Implement SQLite connection manager and auto-initialization schema in `services/db.py` (table `vocab`, table `api_cache`).
- [x] **T2.2:** Implement CRUD operations in `VocabRepository`:
  - `save_word()`, `get_word()`, `get_word_by_text()`, `list_words(filters)`, `update_word()`, `delete_word()`, `record_review()`, `get_stats()`, `export_all()`, `import_records()`.
- [x] **T2.3:** Implement Cache repository (`get_cached()`, `set_cached()`) for fast offline access and API throttling protection.

## Phase 3: External API Clients & Aggregator
- [x] **T3.1:** Implement `JishoService` in `services/jisho_service.py`:
  - Query Jisho API with error handling.
  - Parse Japanese word forms, Kana readings, definitions, JLPT tags.
  - Generate ruby furigana representation for display.
  - Extract individual Kanji characters from words.
- [x] **T3.2:** Implement `KanjiService` in `services/kanji_service.py`:
  - Query KanjiAPI.dev (`/v1/kanji/{char}`) for stroke count, Onyomi, Kunyomi, meanings, JLPT, grade.
  - Built-in Sino-Vietnamese (Hán Việt) dictionary mapping for common Kanji characters.
- [x] **T3.3:** Implement `TranslationService` in `services/translation_service.py`:
  - Tier 1: Google Translate API endpoint (translating English definitions to Vietnamese or Japanese to Vietnamese).
  - Tier 2: MyMemory API fallback.
  - Tier 3: English fallback with clear indication.
  - Caching layer to avoid duplicate translation calls.
- [x] **T3.4:** Implement integrated `LookupAggregator`:
  - Merges Jisho word info + Vietnamese translations + Kanji details into one unified JSON payload.

## Phase 4: Flask REST API Endpoints
- [x] **T4.1:** Search endpoint: `GET /api/search?keyword=...`
- [x] **T4.2:** Vocabulary CRUD endpoints:
  - `GET /api/vocab`, `POST /api/vocab`, `GET /api/vocab/<id>`, `PUT /api/vocab/<id>`, `DELETE /api/vocab/<id>`.
- [x] **T4.3:** Review & Study endpoint: `POST /api/vocab/<id>/review`
- [x] **T4.4:** Meta & Data management: `GET /api/tags`, `GET /api/stats`, `GET /api/export`, `POST /api/import`.

## Phase 5: Frontend UI (HTML5 / Modern CSS3 / Vanilla JS ES6)
- [x] **T5.1:** Semantic, responsive HTML5 layout (`templates/index.html`) featuring header, 4 main view tabs (Tra cứu, Sổ tay, Flashcard, Thống kê), search bar, modals, and toast notifications.
- [x] **T5.2:** Modern, clean CSS3 styling (`static/css/style.css`):
  - Japanese typography support (Noto Sans JP, Hiragino, Meiryo).
  - Modern card layouts, badge tags, ruby styling, responsive mobile/desktop grid.
  - 3D Flashcard flip animation.
- [x] **T5.3:** Client-side JavaScript (`static/js/app.js`):
  - Tab navigation router.
  - Toast notification system.
  - Audio pronunciation integration via browser Web Speech API (`SpeechSynthesisUtterance` with `ja-JP` lang).
- [x] **T5.4:** Search & Lookup view controller (`static/js/search.js` integrated into `app.js`):
  - Async search execution with loading spinner.
  - Rich word card rendering (ruby furigana, audio button, Vietnamese definitions, Kanji breakdown chips).
  - One-click Save to Notebook modal / button with tags and notes input.
- [x] **T5.5:** Notebook view controller (`static/js/notebook.js` integrated into `app.js`):
  - Live filtering (search keyword, tags, status: all/learning/mastered).
  - Word card expansion, note editing, status toggling, deletion with confirmation.
- [x] **T5.6:** Flashcard Study view controller (`static/js/flashcard.js` integrated into `app.js`):
  - Shuffle and display saved words.
  - Flip animation on click or Spacebar.
  - Review buttons ("Cần ôn lại" vs "Đã thuộc") with keyboard shortcuts (1 and 2).
  - Progress bar and summary at the end of session.
- [x] **T5.7:** Stats & Backup view controller (`static/js/stats.js` integrated into `app.js`):
  - Total count, learning vs mastered visual progress.
  - Export database to JSON file download.
  - Import JSON file upload with validation.

## Phase 6: Automated Verification & Testing
- [x] **T6.1:** Unit tests for `services/db.py`, `services/jisho_service.py`, `services/kanji_service.py`, `services/translation_service.py`.
- [x] **T6.2:** Integration tests for Flask endpoints (`/api/search`, `/api/vocab`, `/api/export`, `/api/import`).
- [x] **T6.3:** End-to-end verification of local server startup and response checking.

## Phase 7: Documentation & Startup Convenience
- [x] **T7.1:** Create `run.py` (one-click launch script).
- [x] **T7.2:** Write comprehensive `README.md` with features, setup guide, screenshots/diagrams, and usage instructions.
