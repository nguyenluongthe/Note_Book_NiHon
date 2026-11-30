# Specification: Japanese Vocabulary Notebook (Sổ tay từ vựng tiếng Nhật)

**Feature ID:** `001-japanese-vocab-notebook`  
**Status:** Approved  
**Author:** AI Agent (Antigravity) & User  
**Date:** 2026-11-30  

---

## 1. Problem Statement & Motivation
Learners of the Japanese language frequently encounter new words while reading manga, watching anime, studying for JLPT, or reading news. Looking up a word typically requires switching between multiple tools:
1. Jisho for readings, definitions, and furigana.
2. Kanji dictionaries for stroke counts, Kunyomi/Onyomi readings, and breakdown.
3. Translation tools to understand the nuance in Vietnamese.
4. Anki or a physical notebook to record and review the word later.

This friction leads to abandoned lookups and fragmented study notes.

**Japanese Vocabulary Notebook (Sổ tay từ vựng tiếng Nhật)** solves this by providing a unified, ultra-lightweight desktop web application running locally. With a single word entry, the application automatically aggregates reading, furigana, Vietnamese translation, and deep Kanji analysis, while offering an integrated notebook and flashcard review system.

---

## 2. Target Users & User Personas
- **Primary User:** Vietnamese native speakers studying Japanese at any level (N5 to N1), who want a clean, fast personal dictionary and vocabulary organizer running on their PC.
- **Key Use Cases:**
  - Quick lookup during reading/study sessions.
  - One-click saving to personal vocabulary collection.
  - Reviewing saved words using search, tags, and flashcards.

---

## 3. User Scenarios & Acceptance Criteria

### Scenario 1: Comprehensive Word Lookup
- **Given** the user is on the main search screen,
- **When** the user types a Japanese term (e.g. `勉強`, `食べる`, `花火`, or `すし`) and submits,
- **Then** the application retrieves and presents:
  1. Main word representation with ruby/furigana markup.
  2. Kana reading(s).
  3. Part of speech tags (Noun, Ichidan verb, etc.).
  4. Vietnamese definitions (with multi-tier fallback if translation service is unreachable).
  5. Original English definitions from the dictionary source.
  6. Automatic breakdown of all Kanji characters present in the term (stroke count, Onyomi, Kunyomi, JLPT level, grade).
  7. Audio pronunciation button to listen to native text-to-speech.

### Scenario 2: Saving Word to Vocabulary Notebook
- **Given** a search result is displayed,
- **When** the user clicks "Lưu vào sổ tay" (Save to Notebook),
- **Then** the word, readings, Vietnamese meaning, Kanji breakdown data, and an optional user note / tag are saved into the local database.
- **And** the UI immediately reflects the saved state with a visual confirmation badge.
- **And** if the word already exists, the user can easily update notes or tags without duplicating the entry.

### Scenario 3: Notebook Library Browsing & Filtering
- **Given** the user navigates to the "Sổ tay của tôi" (My Notebook) tab,
- **When** the notebook loads,
- **Then** all saved vocabulary items are displayed in chronological or alphabetical order.
- **And** the user can filter by tags, search by keyword (Japanese, Romaji, or Vietnamese), and toggle between "Đang học" (Learning) and "Đã thuộc" (Mastered).

### Scenario 4: Flashcard Review Mode
- **Given** the user has saved vocabulary items in their notebook,
- **When** the user enters "Chế độ Ôn tập" (Flashcard / Review Mode),
- **Then** cards are presented one at a time showing the Japanese prompt.
- **When** the user clicks "Lật thẻ" (Flip Card) or presses Spacebar,
- **Then** the reading, Vietnamese meaning, and Kanji breakdown are revealed.
- **And** the user can mark the word as "Cần ôn lại" (Needs Review) or "Đã nhớ" (Remembered) to update their learning progress.

### Scenario 5: Data Portability (Export & Import)
- **Given** the user wants to back up their data or move to another machine,
- **When** the user clicks "Xuất dữ liệu" (Export),
- **Then** all saved vocabulary is exported as a clean JSON file.
- **And** the user can import a previously exported JSON file to restore their vocabulary list.

---

## 4. Non-Functional Requirements
- **Performance:** Local page loads under 100ms; word search query returns within 1-2 seconds over broadband.
- **Resilience:** If KanjiAPI or translation service is slow or down, the core word definition and reading must still render gracefully.
- **Simplicity:** Zero setup of node packages or heavy build tools. Pure browser standards (HTML5/CSS3/ES6).
- **Accessibility & Design:** Responsive layout, clean typography optimized for Japanese CJK glyphs, high contrast, and keyboard navigation support.
