/**
 * Japanese Vocabulary Notebook (Sổ tay từ vựng tiếng Nhật)
 * Client Application - Cross-Platform Vanilla ES6
 */

(function () {
  'use strict';

  // Client-side Memory Cache for 0ms Instant Re-search
  const clientSearchCache = new Map();

  // API Base URL (defaults to window.API_BASE_URL if set on Pages, or current host, or localStorage)
  const API_BASE = window.API_BASE_URL || localStorage.getItem('NIHONGO_API_BASE') || '';

  // Application State
  const state = {
    currentTab: 'search-view',
    searchResults: [],
    notebookWords: [],
    notebookTags: [],
    notebookCategories: [],
    activeCategoryFilter: null,
    activeTagFilter: null,
    editingWord: null,
    uploadedAudioPath: null,
    flashcards: [],
    fcIndex: 0,
    fcFlipped: false,
    theme: localStorage.getItem('nihongo_theme') || (window.matchMedia('(prefers-color-scheme: dark)').matches ? 'dark' : 'light'),
    lastTranslatedPassage: null,
    kaiwaScenarios: [],
    activeKaiwa: null,
    activeKaiwaCategory: null
  };

  // DOM Elements - Navigation
  const desktopNavButtons = document.querySelectorAll('.desktop-nav .nav-btn');
  const bottomNavButtons = document.querySelectorAll('.mobile-bottom-nav .bottom-nav-item');
  const viewPanels = document.querySelectorAll('.view-panel');
  const navVocabCount = document.getElementById('nav-vocab-count');
  const mobileVocabBadge = document.getElementById('mobile-vocab-badge');
  const themeToggleBtn = document.getElementById('theme-toggle-btn');

  // Search Elements
  const searchForm = document.getElementById('search-form');
  const searchInput = document.getElementById('search-input');
  const clearSearchBtn = document.getElementById('clear-search-btn');
  const searchLoading = document.getElementById('search-loading');
  const searchResultsContainer = document.getElementById('search-results-container');
  const quickTags = document.querySelectorAll('.quick-tag');

  // Notebook Elements
  const notebookSearchInput = document.getElementById('notebook-search-input');
  const notebookCategoryFilter = document.getElementById('notebook-category-filter');
  const notebookStatusFilter = document.getElementById('notebook-status-filter');
  const notebookSortSelect = document.getElementById('notebook-sort-select');
  const categoryPillsBar = document.getElementById('category-pills-bar');
  const notebookTagsContainer = document.getElementById('notebook-tags-container');
  const notebookListContainer = document.getElementById('notebook-list-container');
  const notebookEmpty = document.getElementById('notebook-empty');
  const notebookStatsPill = document.getElementById('notebook-stats-pill');

  // Kaiwa Elements
  const kaiwaCategoryChips = document.getElementById('kaiwa-category-chips');
  const kaiwaSearchInput = document.getElementById('kaiwa-search-input');
  const kaiwaListContainer = document.getElementById('kaiwa-list-container');
  const kaiwaPlayerEmpty = document.getElementById('kaiwa-player-empty');
  const kaiwaPlayerContent = document.getElementById('kaiwa-player-content');
  const playerCategoryBadge = document.getElementById('player-category-badge');
  const playerLevelBadge = document.getElementById('player-level-badge');
  const playerTitle = document.getElementById('player-title');
  const playerDesc = document.getElementById('player-desc');
  const playerPlayAllBtn = document.getElementById('player-play-all-btn');
  const dialogueThread = document.getElementById('dialogue-thread');
  const kaiwaVocabChips = document.getElementById('kaiwa-vocab-chips');

  // Kaiwa Adding Elements
  const addKaiwaScenarioBtn = document.getElementById('add-kaiwa-scenario-btn');
  const kaiwaModal = document.getElementById('kaiwa-modal');
  const kaiwaModalCloseBtn = document.getElementById('kaiwa-modal-close-btn');
  const kaiwaModalCancelBtn = document.getElementById('kaiwa-modal-cancel-btn');
  const kaiwaModalSubmitBtn = document.getElementById('kaiwa-modal-submit-btn');
  const kaiwaTitleInput = document.getElementById('kaiwa-title-input');
  const kaiwaCategorySelect = document.getElementById('kaiwa-category-select');
  const kaiwaLevelSelect = document.getElementById('kaiwa-level-select');
  const kaiwaDescInput = document.getElementById('kaiwa-desc-input');
  const kaiwaFirstSpeaker = document.getElementById('kaiwa-first-speaker');
  const kaiwaFirstJapanese = document.getElementById('kaiwa-first-japanese');
  const kaiwaFirstTrans = document.getElementById('kaiwa-first-trans');
  const appendLineForm = document.getElementById('append-line-form');
  const appendLineSpeaker = document.getElementById('append-line-speaker');
  const appendLineText = document.getElementById('append-line-text');
  const appendLineTrans = document.getElementById('append-line-trans');

  // Batch Import Elements
  const batchTextInput = document.getElementById('batch-text-input');
  const batchCategorySelect = document.getElementById('batch-category-select');
  const batchTagsInput = document.getElementById('batch-tags-input');
  const batchStatusSelect = document.getElementById('batch-status-select');
  const batchSubmitBtn = document.getElementById('batch-submit-btn');
  const batchProgress = document.getElementById('batch-progress');
  const batchStatusText = document.getElementById('batch-status-text');
  const batchResultBox = document.getElementById('batch-result-box');

  // Passage Translate Elements
  const passageInput = document.getElementById('passage-input');
  const translateSubmitBtn = document.getElementById('translate-submit-btn');
  const passageLoading = document.getElementById('passage-loading');
  const passageResultCard = document.getElementById('passage-result-card');
  const passageOutputText = document.getElementById('passage-output-text');
  const passageKanjiChips = document.getElementById('passage-kanji-chips');
  const saveSentenceFlashcardBtn = document.getElementById('save-sentence-flashcard-btn');

  // Flashcard Elements
  const flashcardCategorySelect = document.getElementById('flashcard-category-select');
  const flashcardFilterSelect = document.getElementById('flashcard-filter-select');
  const startFlashcardBtn = document.getElementById('start-flashcard-btn');
  const flashcardActiveContainer = document.getElementById('flashcard-active-container');
  const flashcardElement = document.getElementById('flashcard-element');
  const flashcardSummary = document.getElementById('flashcard-summary');
  const flashcardEmpty = document.getElementById('flashcard-empty');
  const fcCurrentIndex = document.getElementById('fc-current-index');
  const fcTotalCount = document.getElementById('fc-total-count');
  const flashcardProgressFill = document.getElementById('flashcard-progress-fill');
  const fcFrontWord = document.getElementById('fc-front-word');
  const fcAudioBtn = document.getElementById('fc-audio-btn');
  const fcBackFurigana = document.getElementById('fc-back-furigana');
  const fcBackAudioBtn = document.getElementById('fc-back-audio-btn');
  const fcBackVietnamese = document.getElementById('fc-back-vietnamese');
  const fcBackKanjiSection = document.getElementById('fc-back-kanji-section');
  const fcBackContext = document.getElementById('fc-back-context');
  const fcContextSentence = document.getElementById('fc-context-sentence');
  const fcContextTranslation = document.getElementById('fc-context-translation');
  const fcBackNotes = document.getElementById('fc-back-notes');
  const fcFlipBtn = document.getElementById('fc-flip-btn');
  const fcBtnAgain = document.getElementById('fc-btn-again');
  const fcBtnGood = document.getElementById('fc-btn-good');
  const fcRestartBtn = document.getElementById('fc-restart-btn');

  // Stats Elements
  const metricTotalWords = document.getElementById('metric-total-words');
  const metricMasteredWords = document.getElementById('metric-mastered-words');
  const metricLearningWords = document.getElementById('metric-learning-words');
  const metricMasteryRate = document.getElementById('metric-mastery-rate');
  const metricTotalReviews = document.getElementById('metric-total-reviews');
  const importFileInput = document.getElementById('import-file-input');
  const importBtn = document.getElementById('import-btn');
  const importStatus = document.getElementById('import-status');

  // Modal Elements (Full Customization & Audio Upload)
  const saveModal = document.getElementById('save-modal');
  const modalCloseBtn = document.getElementById('modal-close-btn');
  const modalCancelBtn = document.getElementById('modal-cancel-btn');
  const modalConfirmBtn = document.getElementById('modal-confirm-btn');
  const modalWordInput = document.getElementById('modal-word-input');
  const modalReadingInput = document.getElementById('modal-reading-input');
  const modalMeaningInput = document.getElementById('modal-meaning-input');
  const modalAudioUrlInput = document.getElementById('modal-audio-url-input');
  const modalAudioFileInput = document.getElementById('modal-audio-file-input');
  const modalUploadAudioBtn = document.getElementById('modal-upload-audio-btn');
  const modalAudioUploadStatus = document.getElementById('modal-audio-upload-status');
  const modalContextTextInput = document.getElementById('modal-context-text-input');
  const modalContextTransInput = document.getElementById('modal-context-trans-input');
  const modalNotesInput = document.getElementById('modal-notes-input');
  const modalCategorySelect = document.getElementById('modal-category-select');
  const modalTagsInput = document.getElementById('modal-tags-input');
  const modalStatusSelect = document.getElementById('modal-status-select');

  // ==========================================================
  // THEME MANAGEMENT (DARK / LIGHT)
  // ==========================================================

  function applyTheme(theme) {
    state.theme = theme;
    document.documentElement.setAttribute('data-theme', theme);
    localStorage.setItem('nihongo_theme', theme);
    const themeIcon = themeToggleBtn.querySelector('.theme-icon');
    if (themeIcon) {
      themeIcon.textContent = theme === 'dark' ? '☀️' : '🌙';
    }
    const metaTheme = document.querySelector('meta[name="theme-color"]');
    if (metaTheme) {
      metaTheme.setAttribute('content', theme === 'dark' ? '#090d16' : '#dc2626');
    }
  }

  themeToggleBtn.addEventListener('click', () => {
    applyTheme(state.theme === 'dark' ? 'light' : 'dark');
  });

  applyTheme(state.theme);

  // ==========================================================
  // UTILITY & AUDIO SYSTEM
  // ==========================================================

  function showToast(message, type = 'success') {
    const container = document.getElementById('toast-container');
    const toast = document.createElement('div');
    toast.className = `toast toast-${type}`;
    toast.innerHTML = `<span>${type === 'success' ? '✓' : '⚠️'}</span> <span>${message}</span>`;
    container.appendChild(toast);
    setTimeout(() => {
      toast.style.opacity = '0';
      toast.style.transform = 'translateY(10px)';
      toast.style.transition = 'all 0.3s ease';
      setTimeout(() => toast.remove(), 300);
    }, 3200);
  }

  function triggerVibrate(ms = 25) {
    if ('vibrate' in navigator) {
      try { navigator.vibrate(ms); } catch (e) {}
    }
  }

  /**
   * Plays audio with fallback:
   * 1. Custom uploaded audio file
   * 2. Custom online audio URL link
   * 3. Native Web Speech Synthesis (ja-JP)
   */
  function playAudio(itemOrWord) {
    triggerVibrate(20);

    let audioSrc = null;
    let fallbackText = '';

    if (typeof itemOrWord === 'object' && itemOrWord !== null) {
      audioSrc = itemOrWord.audio_file || itemOrWord.audio_url;
      fallbackText = itemOrWord.word || itemOrWord.reading || '';
    } else {
      fallbackText = String(itemOrWord || '');
    }

    if (audioSrc && audioSrc.trim()) {
      const audio = new Audio(audioSrc.trim());
      audio.play().catch(err => {
        console.warn('Custom audio playback failed, falling back to Web Speech:', err);
        speakJapanese(fallbackText);
      });
      return;
    }

    speakJapanese(fallbackText);
  }

  function speakJapanese(text) {
    if (!('speechSynthesis' in window)) {
      showToast('Trình duyệt không hỗ trợ tổng hợp giọng nói', 'error');
      return;
    }
    window.speechSynthesis.cancel();
    const utterance = new SpeechSynthesisUtterance(text);
    utterance.lang = 'ja-JP';
    utterance.rate = 0.9;
    window.speechSynthesis.speak(utterance);
  }

  function renderRubyHtml(furiganaSegments) {
    if (!furiganaSegments || !furiganaSegments.length) return '';
    return furiganaSegments.map(seg => {
      if (seg.rt && seg.rt.trim()) {
        return `<ruby>${escapeHtml(seg.ruby)}<rt>${escapeHtml(seg.rt)}</rt></ruby>`;
      }
      return escapeHtml(seg.ruby);
    }).join('');
  }

  function escapeHtml(str) {
    if (!str) return '';
    return String(str)
      .replace(/&/g, '&amp;')
      .replace(/</g, '&lt;')
      .replace(/>/g, '&gt;')
      .replace(/"/g, '&quot;')
      .replace(/'/g, '&#039;');
  }

  // ==========================================================
  // NAVIGATION & TAB SWITCHING
  // ==========================================================

  function switchTab(tabId) {
    state.currentTab = tabId;

    desktopNavButtons.forEach(btn => {
      btn.classList.toggle('active', btn.getAttribute('data-tab') === tabId);
    });

    bottomNavButtons.forEach(btn => {
      btn.classList.toggle('active', btn.getAttribute('data-tab') === tabId);
    });

    viewPanels.forEach(panel => {
      panel.classList.toggle('active', panel.id === tabId);
    });

    triggerVibrate(15);

    if (tabId === 'notebook-view') {
      loadNotebook();
    } else if (tabId === 'kaiwa-view') {
      loadKaiwaList();
      loadCategories();
    } else if (tabId === 'stats-view') {
      loadStats();
    }
  }
  window.switchTab = switchTab;

  desktopNavButtons.forEach(btn => {
    btn.addEventListener('click', () => switchTab(btn.getAttribute('data-tab')));
  });

  bottomNavButtons.forEach(btn => {
    btn.addEventListener('click', () => switchTab(btn.getAttribute('data-tab')));
  });

  // ==========================================================
  // HIGH-SPEED SEARCH MODULE (WITH IN-MEMORY CACHE)
  // ==========================================================

  async function executeSearch(keyword) {
    keyword = keyword.trim();
    if (!keyword) return;

    searchInput.value = keyword;
    clearSearchBtn.style.display = 'block';

    if (clientSearchCache.has(keyword)) {
      const cachedData = clientSearchCache.get(keyword);
      state.searchResults = cachedData.results;
      searchLoading.style.display = 'none';
      renderSearchResults(cachedData.results, cachedData.kanji_by_reading);
      return;
    }

    searchLoading.style.display = 'block';
    searchResultsContainer.innerHTML = '';

    try {
      const resp = await fetch(`${API_BASE}/api/search?keyword=${encodeURIComponent(keyword)}`);
      const data = await resp.json();

      searchLoading.style.display = 'none';

      if (!data.results || data.results.length === 0) {
        if (data.kanji_by_reading && data.kanji_by_reading.length > 0) {
          // If only Kanji match reading
          clientSearchCache.set(keyword, data);
          state.searchResults = [];
          renderSearchResults([], data.kanji_by_reading);
          return;
        }

        searchResultsContainer.innerHTML = `
          <div class="empty-state">
            <div class="empty-icon">🔍</div>
            <h3>Không tìm thấy kết quả cho "${escapeHtml(keyword)}"</h3>
            <p>Vui lòng kiểm tra lại chính tả hoặc thử tìm bằng Hiragana, Katakana hay Romaji.</p>
          </div>
        `;
        return;
      }

      clientSearchCache.set(keyword, data);
      state.searchResults = data.results;
      renderSearchResults(data.results, data.kanji_by_reading);
    } catch (err) {
      searchLoading.style.display = 'none';
      searchResultsContainer.innerHTML = `
        <div class="empty-state">
          <div class="empty-icon">⚠️</div>
          <h3>Đã xảy ra lỗi khi tìm kiếm</h3>
          <p>${escapeHtml(err.message)}</p>
        </div>
      `;
    }
  }

  function renderSearchResults(results, kanjiByReading = []) {
    searchResultsContainer.innerHTML = '';

    // If there are Kanji characters matching this reading (Hiragana search)
    if (kanjiByReading && kanjiByReading.length > 0) {
      const readingKanjiPanel = document.createElement('div');
      readingKanjiPanel.className = 'kanji-by-reading-panel';
      readingKanjiPanel.innerHTML = `
        <div class="kanji-by-reading-header">
          <span>🀄</span>
          <span>Chữ Hán có cách đọc tương ứng (${kanjiByReading.length} chữ):</span>
        </div>
        <div class="kanji-by-reading-grid">
          ${kanjiByReading.map(k => `
            <div class="kanji-by-reading-card" data-kanji="${escapeHtml(k.kanji)}" title="Tra cứu chữ ${escapeHtml(k.kanji)}">
              <div class="kanji-by-reading-char">${escapeHtml(k.kanji)}</div>
              <div class="kanji-by-reading-meta">
                <span class="kanji-by-reading-hanviet">${escapeHtml(k.han_viet || 'Chữ Hán')}</span>
                <span class="kanji-by-reading-meaning">${escapeHtml((k.meanings || []).slice(0, 2).join(', '))}</span>
              </div>
            </div>
          `).join('')}
        </div>
      `;
      readingKanjiPanel.querySelectorAll('.kanji-by-reading-card').forEach(card => {
        card.addEventListener('click', () => {
          const kj = card.getAttribute('data-kanji');
          executeSearch(kj);
        });
      });
      searchResultsContainer.appendChild(readingKanjiPanel);
    }

    results.forEach((item, index) => {
      const card = document.createElement('div');
      card.className = 'word-card';

      const rubyHtml = renderRubyHtml(item.furigana_json);
      const isSaved = item.is_saved;

      let badgesHtml = '';
      if (item.jlpt_level) {
        badgesHtml += `<span class="badge badge-jlpt">${escapeHtml(item.jlpt_level)}</span>`;
      }
      if (item.is_common) {
        badgesHtml += `<span class="badge badge-common">Thường dùng</span>`;
      }
      if (item.parts_of_speech && item.parts_of_speech.length) {
        item.parts_of_speech.slice(0, 3).forEach(pos => {
          badgesHtml += `<span class="badge badge-pos">${escapeHtml(pos)}</span>`;
        });
      }

      const vnMeaningsStr = (item.vietnamese_meanings_json && item.vietnamese_meanings_json.length)
        ? item.vietnamese_meanings_json.join(', ')
        : 'Chưa có bản dịch';

      let englishSensesHtml = '';
      if (item.senses_json && item.senses_json.length) {
        englishSensesHtml = item.senses_json.slice(0, 3).map((s, i) => {
          const defs = s.english_definitions.join(', ');
          return `
            <li class="english-sense-item">
              <span class="sense-num">${i + 1}.</span>
              <span>${escapeHtml(defs)}</span>
            </li>
          `;
        }).join('');
      }

      let kanjiGridHtml = '';
      if (item.kanji_data_json && item.kanji_data_json.length) {
        kanjiGridHtml = `
          <div class="kanji-section">
            <div class="section-label">Phân tích chữ Hán (Kanji Breakdown)</div>
            <div class="kanji-grid">
              ${item.kanji_data_json.map(k => {
                const kunStr = (k.kun_readings && k.kun_readings.length) ? k.kun_readings.slice(0, 3).join(', ') : '-';
                const onStr = (k.on_readings && k.on_readings.length) ? k.on_readings.slice(0, 3).join(', ') : '-';
                const meaningsStr = (k.meanings && k.meanings.length) ? k.meanings.slice(0, 3).join(', ') : '';

                return `
                  <div class="kanji-card">
                    <div class="kanji-char-box">
                      <div class="kanji-char">${escapeHtml(k.kanji)}</div>
                      <div class="kanji-strokes">${k.stroke_count ? k.stroke_count + ' nét' : ''}</div>
                    </div>
                    <div class="kanji-info-box">
                      <div class="kanji-hanviet">${escapeHtml(k.han_viet || 'Chữ Hán')}</div>
                      <div class="kanji-meanings-text">${escapeHtml(meaningsStr)}</div>
                      <div class="kanji-readings-row">
                        <div class="reading-line"><span class="reading-type">Kun:</span> ${escapeHtml(kunStr)}</div>
                        <div class="reading-line"><span class="reading-type">On:</span> ${escapeHtml(onStr)}</div>
                      </div>
                    </div>
                  </div>
                `;
              }).join('')}
            </div>
          </div>
        `;
      }

      card.innerHTML = `
        <div class="word-card-header">
          <div class="word-title-area">
            <div class="word-furigana-line">
              ${rubyHtml}
              <button type="button" class="audio-btn search-audio-btn" data-index="${index}" title="Nghe phát âm" aria-label="Play audio">🔊</button>
            </div>
            <div class="word-meta-badges">${badgesHtml}</div>
          </div>
          <div class="word-actions">
            <button class="btn ${isSaved ? 'btn-secondary' : 'btn-primary'} save-word-btn" data-index="${index}">
              ${isSaved ? '✓ Đã lưu (Sửa)' : '💾 Lưu đúng từ này'}
            </button>
          </div>
        </div>

        <div class="meanings-section">
          <div class="section-label">Nghĩa tiếng Việt</div>
          <div class="vietnamese-meanings">${escapeHtml(vnMeaningsStr)}</div>
          <div class="section-label" style="margin-top:0.75rem;">Nghĩa gốc (English)</div>
          <ul class="english-senses-list">${englishSensesHtml}</ul>
        </div>

        ${kanjiGridHtml}
      `;

      searchResultsContainer.appendChild(card);
    });

    searchResultsContainer.querySelectorAll('.search-audio-btn').forEach(btn => {
      btn.addEventListener('click', (e) => {
        e.stopPropagation();
        const idx = parseInt(btn.getAttribute('data-index'), 10);
        playAudio(results[idx]);
      });
    });

    searchResultsContainer.querySelectorAll('.save-word-btn').forEach(btn => {
      btn.addEventListener('click', () => {
        const idx = parseInt(btn.getAttribute('data-index'), 10);
        openSaveModal(results[idx]);
      });
    });
  }

  searchForm.addEventListener('submit', (e) => {
    e.preventDefault();
    executeSearch(searchInput.value);
  });

  searchInput.addEventListener('input', () => {
    clearSearchBtn.style.display = searchInput.value ? 'block' : 'none';
  });

  clearSearchBtn.addEventListener('click', () => {
    searchInput.value = '';
    clearSearchBtn.style.display = 'none';
    searchInput.focus();
  });

  quickTags.forEach(btn => {
    btn.addEventListener('click', () => {
      const word = btn.getAttribute('data-word');
      executeSearch(word);
    });
  });

  // ==========================================================
  // MODAL MODULE (LƯU ĐÚNG TỪ, AUDIO FILE & LINK, NGỮ CẢNH)
  // ==========================================================

  function openSaveModal(wordItem) {
    state.editingWord = wordItem;
    state.uploadedAudioPath = wordItem.audio_file || null;

    // Word & Reading editable so user can save the exact word needed
    modalWordInput.value = wordItem.word || '';
    modalReadingInput.value = wordItem.reading || '';

    const meanings = wordItem.vietnamese_meanings_json;
    modalMeaningInput.value = (Array.isArray(meanings) && meanings.length) ? meanings.join(', ') : (meanings || '');

    modalAudioUrlInput.value = wordItem.audio_url || '';
    modalAudioFileInput.value = '';
    modalAudioUploadStatus.textContent = state.uploadedAudioPath ? `Đang dùng tệp: ${state.uploadedAudioPath}` : '';
    modalAudioUploadStatus.style.color = 'var(--color-success)';

    modalContextTextInput.value = wordItem.context_text || '';
    modalContextTransInput.value = wordItem.context_translation || '';

    modalNotesInput.value = wordItem.saved_notes || wordItem.notes || '';
    if (modalCategorySelect) {
      modalCategorySelect.value = wordItem.category || 'Giao tiếp hàng ngày';
    }
    modalTagsInput.value = wordItem.saved_tags || wordItem.tags || '';
    modalStatusSelect.value = wordItem.saved_status || wordItem.status || 'learning';

    saveModal.style.display = 'flex';
  }

  function closeSaveModal() {
    saveModal.style.display = 'none';
    state.editingWord = null;
    state.uploadedAudioPath = null;
  }

  modalCloseBtn.addEventListener('click', closeSaveModal);
  modalCancelBtn.addEventListener('click', closeSaveModal);

  saveModal.addEventListener('click', (e) => {
    if (e.target === saveModal) closeSaveModal();
  });

  // Upload Custom Audio File Button
  modalUploadAudioBtn.addEventListener('click', async () => {
    if (!modalAudioFileInput.files || !modalAudioFileInput.files.length) {
      showToast('Vui lòng chọn một tệp âm thanh (.mp3, .wav, .m4a)', 'error');
      return;
    }

    const file = modalAudioFileInput.files[0];
    const formData = new FormData();
    formData.append('audio', file);

    modalAudioUploadStatus.textContent = 'Đang tải tệp lên...';
    modalAudioUploadStatus.style.color = 'var(--color-text-muted)';

    try {
      const resp = await fetch(`${API_BASE}/api/upload-audio', {
        method: 'POST',
        body: formData
      });
      const data = await resp.json();

      if (resp.ok) {
        state.uploadedAudioPath = data.audio_url;
        modalAudioUploadStatus.textContent = `✓ Đã tải: ${file.name}`;
        modalAudioUploadStatus.style.color = 'var(--color-success)';
        showToast('Tải tệp âm thanh thành công!');
      } else {
        modalAudioUploadStatus.textContent = data.error || 'Lỗi tải tệp';
        modalAudioUploadStatus.style.color = 'var(--color-danger)';
      }
    } catch (err) {
      modalAudioUploadStatus.textContent = 'Lỗi kết nối: ' + err.message;
      modalAudioUploadStatus.style.color = 'var(--color-danger)';
    }
  });

  modalConfirmBtn.addEventListener('click', async () => {
    if (!state.editingWord) return;

    const finalWord = modalWordInput.value.trim();
    const finalReading = modalReadingInput.value.trim();
    if (!finalWord) {
      showToast('Vui lòng nhập từ tiếng Nhật cần lưu', 'error');
      return;
    }

    const meaningVal = modalMeaningInput.value.trim();
    const meaningsArr = meaningVal ? meaningVal.split(',').map(m => m.trim()).filter(Boolean) : [];

    const payload = {
      ...state.editingWord,
      word: finalWord,
      reading: finalReading || finalWord,
      vietnamese_meanings_json: meaningsArr.length ? meaningsArr : (state.editingWord.vietnamese_meanings_json || []),
      audio_url: modalAudioUrlInput.value.trim(),
      audio_file: state.uploadedAudioPath || state.editingWord.audio_file || '',
      context_text: modalContextTextInput.value.trim(),
      context_translation: modalContextTransInput.value.trim(),
      category: modalCategorySelect ? modalCategorySelect.value : (state.editingWord.category || 'Giao tiếp hàng ngày'),
      notes: modalNotesInput.value.trim(),
      tags: modalTagsInput.value.trim(),
      status: modalStatusSelect.value
    };

    try {
      const resp = await fetch(`${API_BASE}/api/vocab', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(payload)
      });
      const saved = await resp.json();

      if (resp.ok) {
        showToast(`Đã lưu "${saved.word}" vào sổ tay!`);
        closeSaveModal();
        updateNavBadge();

        clientSearchCache.delete(saved.word);

        state.searchResults.forEach(r => {
          if (r.word === saved.word) {
            r.is_saved = true;
            r.saved_id = saved.id;
            r.saved_notes = saved.notes;
            r.saved_tags = saved.tags;
            r.saved_status = saved.status;
            r.audio_url = saved.audio_url;
            r.audio_file = saved.audio_file;
            r.context_text = saved.context_text;
            r.context_translation = saved.context_translation;
          }
        });

        if (state.currentTab === 'search-view' && state.searchResults.length) {
          renderSearchResults(state.searchResults);
        } else if (state.currentTab === 'notebook-view') {
          loadNotebook();
        }
      } else {
        showToast(saved.error || 'Lỗi khi lưu từ', 'error');
      }
    } catch (err) {
      showToast('Lỗi kết nối máy chủ: ' + err.message, 'error');
    }
  });

  // ==========================================================
  // BATCH IMPORT & AUTO-FLASHCARD GENERATOR MODULE
  // ==========================================================

  batchSubmitBtn.addEventListener('click', async () => {
    const textBlock = batchTextInput.value.trim();
    if (!textBlock) {
      showToast('Vui lòng dán danh sách từ vựng cần lưu', 'error');
      return;
    }

    const tags = batchTagsInput.value.trim();
    const category = batchCategorySelect ? batchCategorySelect.value : 'Giao tiếp hàng ngày';
    const status = batchStatusSelect.value;

    batchProgress.style.display = 'flex';
    batchResultBox.style.display = 'none';
    batchSubmitBtn.disabled = true;

    try {
      const resp = await fetch(`${API_BASE}/api/vocab/batch', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          text_block: textBlock,
          category: category,
          tags: tags,
          status: status
        })
      });
      const data = await resp.json();

      batchProgress.style.display = 'none';
      batchSubmitBtn.disabled = false;

      if (resp.ok) {
        showToast(data.message);
        batchResultBox.style.display = 'block';
        batchResultBox.innerHTML = `
          <h4 style="font-weight: 700; margin-bottom: 0.5rem; color: var(--color-success);">
            🎉 Đã tự động tạo ${data.imported_count} thẻ Flashcard!
          </h4>
          <p style="font-size: 0.92rem; margin-bottom: 0.75rem;">
            Các từ đã lưu: <strong>${data.words.map(escapeHtml).join(', ')}</strong>
          </p>
          <div style="display: flex; gap: 0.5rem;">
            <button class="btn btn-primary btn-sm" onclick="window.switchTab('flashcard-view')">Ôn tập Flashcard ngay</button>
            <button class="btn btn-secondary btn-sm" onclick="window.switchTab('notebook-view')">Xem Sổ tay</button>
          </div>
        `;
        batchTextInput.value = '';
        updateNavBadge();
        clientSearchCache.clear();
      } else {
        showToast(data.error || 'Lỗi khi nhập danh sách', 'error');
      }
    } catch (err) {
      batchProgress.style.display = 'none';
      batchSubmitBtn.disabled = false;
      showToast('Lỗi kết nối: ' + err.message, 'error');
    }
  });

  // ==========================================================
  // TEXT & SENTENCE TRANSLATION (VĂN BẢN DỊCH) MODULE
  // ==========================================================

  translateSubmitBtn.addEventListener('click', async () => {
    const text = passageInput.value.trim();
    if (!text) {
      showToast('Vui lòng nhập văn bản tiếng Nhật cần dịch', 'error');
      return;
    }

    passageLoading.style.display = 'block';
    passageResultCard.style.display = 'none';
    translateSubmitBtn.disabled = true;

    try {
      const resp = await fetch(`${API_BASE}/api/translate-text', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ text })
      });
      const data = await resp.json();

      passageLoading.style.display = 'none';
      translateSubmitBtn.disabled = false;

      if (resp.ok) {
        state.lastTranslatedPassage = data;
        passageOutputText.textContent = data.translation;
        passageResultCard.style.display = 'block';

        // Render extracted Kanji chips
        passageKanjiChips.innerHTML = '';
        if (data.kanji_list && data.kanji_list.length) {
          data.kanji_list.forEach(k => {
            const chip = document.createElement('div');
            chip.className = 'passage-kanji-chip';
            chip.innerHTML = `<strong>${escapeHtml(k.kanji)}</strong> <span>${escapeHtml(k.han_viet || 'Chữ Hán')}</span>`;
            chip.title = `Tra cứu chữ "${k.kanji}"`;
            chip.onclick = () => {
              switchTab('search-view');
              executeSearch(k.kanji);
            };
            passageKanjiChips.appendChild(chip);
          });
        }
      } else {
        showToast(data.error || 'Lỗi khi dịch văn bản', 'error');
      }
    } catch (err) {
      passageLoading.style.display = 'none';
      translateSubmitBtn.disabled = false;
      showToast('Lỗi kết nối: ' + err.message, 'error');
    }
  });

  saveSentenceFlashcardBtn.addEventListener('click', () => {
    if (!state.lastTranslatedPassage) return;
    const original = state.lastTranslatedPassage.original;
    const trans = state.lastTranslatedPassage.translation;

    openSaveModal({
      word: original,
      reading: '',
      vietnamese_meanings_json: [trans],
      context_text: original,
      context_translation: trans,
      tags: 'Câu văn mẫu'
    });
  });

  // ==========================================================
  // NOTEBOOK & TOPIC (CATEGORY) FILTERING MODULE
  // ==========================================================

  async function loadCategories() {
    try {
      const resp = await fetch(`${API_BASE}/api/categories');
      const cats = await resp.json();
      state.notebookCategories = cats;

      // Update Notebook Category Filter dropdown if present
      if (notebookCategoryFilter) {
        const cur = notebookCategoryFilter.value;
        notebookCategoryFilter.innerHTML = '<option value="">Tất cả chủ đề</option>';
        cats.forEach(c => {
          if (c !== 'Tất cả chủ đề') {
            const opt = document.createElement('option');
            opt.value = c;
            opt.textContent = c;
            notebookCategoryFilter.appendChild(opt);
          }
        });
        notebookCategoryFilter.value = cur;
      }

      // Update Flashcard Category dropdown if present
      if (flashcardCategorySelect) {
        const cur = flashcardCategorySelect.value;
        flashcardCategorySelect.innerHTML = '<option value="">Tất cả chủ đề</option>';
        cats.forEach(c => {
          if (c !== 'Tất cả chủ đề') {
            const opt = document.createElement('option');
            opt.value = c;
            opt.textContent = c;
            flashcardCategorySelect.appendChild(opt);
          }
        });
        flashcardCategorySelect.value = cur;
      }

      renderCategoryPills(cats);
    } catch (err) {
      console.warn('Could not load categories:', err);
    }
  }

  function renderCategoryPills(categories) {
    if (!categoryPillsBar) return;
    categoryPillsBar.innerHTML = '';

    categories.forEach(cat => {
      const pill = document.createElement('span');
      const isAll = (cat === 'Tất cả chủ đề');
      const isActive = (!state.activeCategoryFilter && isAll) || (state.activeCategoryFilter === cat);
      pill.className = `category-pill ${isActive ? 'active' : ''}`;
      pill.textContent = cat;
      pill.addEventListener('click', () => {
        state.activeCategoryFilter = isAll ? null : cat;
        if (notebookCategoryFilter) {
          notebookCategoryFilter.value = state.activeCategoryFilter || '';
        }
        renderCategoryPills(categories);
        loadNotebook();
      });
      categoryPillsBar.appendChild(pill);
    });
  }

  async function loadNotebook() {
    const q = notebookSearchInput.value.trim();
    const status = notebookStatusFilter.value;
    const cat = notebookCategoryFilter ? notebookCategoryFilter.value : state.activeCategoryFilter;
    const sortVal = notebookSortSelect.value;
    const [sortBy, order] = sortVal.split('-');

    let url = `${API_BASE}/api/vocab?sort_by=${sortBy}&order=${order}`;
    if (q) url += `&q=${encodeURIComponent(q)}`;
    if (status) url += `&status=${encodeURIComponent(status)}`;
    if (cat && cat !== 'Tất cả chủ đề') url += `&category=${encodeURIComponent(cat)}`;
    if (state.activeTagFilter) url += `&tag=${encodeURIComponent(state.activeTagFilter)}`;

    try {
      const resp = await fetch(url);
      const words = await resp.json();
      state.notebookWords = words;

      renderNotebookWords(words);
      loadNotebookTags();
      loadCategories();
      updateNavBadge();
    } catch (err) {
      showToast('Lỗi khi tải sổ tay: ' + err.message, 'error');
    }
  }

  async function loadNotebookTags() {
    try {
      const resp = await fetch(`${API_BASE}/api/tags');
      const tags = await resp.json();
      state.notebookTags = tags;

      notebookTagsContainer.innerHTML = '';
      if (tags.length === 0) {
        notebookTagsContainer.style.display = 'none';
        return;
      }
      notebookTagsContainer.style.display = 'flex';

      const allPill = document.createElement('span');
      allPill.className = `tag-pill ${!state.activeTagFilter ? 'active' : ''}`;
      allPill.textContent = 'Tất cả thẻ';
      allPill.addEventListener('click', () => {
        state.activeTagFilter = null;
        loadNotebook();
      });
      notebookTagsContainer.appendChild(allPill);

      tags.forEach(tag => {
        const pill = document.createElement('span');
        pill.className = `tag-pill ${state.activeTagFilter === tag ? 'active' : ''}`;
        pill.textContent = `#${tag}`;
        pill.addEventListener('click', () => {
          state.activeTagFilter = (state.activeTagFilter === tag) ? null : tag;
          loadNotebook();
        });
        notebookTagsContainer.appendChild(pill);
      });
    } catch (err) {
      console.warn('Could not fetch tags:', err);
    }
  }

  function renderNotebookWords(words) {
    notebookListContainer.innerHTML = '';
    notebookStatsPill.textContent = `${words.length} từ`;

    if (words.length === 0) {
      notebookEmpty.style.display = 'block';
      return;
    }
    notebookEmpty.style.display = 'none';

    words.forEach(item => {
      const card = document.createElement('div');
      card.className = 'vocab-card';

      const rubyHtml = renderRubyHtml(item.furigana_json);
      const isMastered = item.status === 'mastered';
      const vnMeaning = (item.vietnamese_meanings_json && item.vietnamese_meanings_json.length)
        ? item.vietnamese_meanings_json.join(', ')
        : 'Chưa có nghĩa';

      let hanVietSummary = '';
      if (item.kanji_data_json && item.kanji_data_json.length) {
        const hvParts = item.kanji_data_json.filter(k => k.han_viet).map(k => `${k.kanji}: ${k.han_viet}`);
        if (hvParts.length) {
          hanVietSummary = `<div class="card-hanviet-line" style="font-size:0.8rem; color:var(--color-text-muted); margin-bottom:0.4rem;">${escapeHtml(hvParts.join(' | '))}</div>`;
        }
      }

      let tagsHtml = '';
      if (item.tags) {
        tagsHtml = item.tags.split(',').map(t => t.trim()).filter(Boolean).map(t => `
          <span class="tag-pill" style="font-size:0.75rem; padding:0.15rem 0.5rem;">#${escapeHtml(t)}</span>
        `).join(' ');
      }

      // Context Box
      let contextHtml = '';
      if (item.context_text) {
        contextHtml = `
          <div class="vocab-card-context">
            <strong>📌 Ngữ cảnh:</strong> ${escapeHtml(item.context_text)}
            ${item.context_translation ? `<div style="color:var(--color-text-muted); font-size:0.78rem;">${escapeHtml(item.context_translation)}</div>` : ''}
          </div>
        `;
      }

      const hasCustomAudio = Boolean(item.audio_file || item.audio_url);

      card.innerHTML = `
        <div>
          <div class="vocab-card-top">
            <div>
              <div class="vocab-card-word">${rubyHtml}</div>
              <div class="vocab-card-reading">${escapeHtml(item.reading)}</div>
            </div>
            <button type="button" class="audio-btn nb-audio-btn" data-id="${item.id}" title="${hasCustomAudio ? 'Nghe âm thanh riêng 🎵' : 'Nghe phát âm chuẩn'}" aria-label="Play audio">
              ${hasCustomAudio ? '🎵' : '🔊'}
            </button>
          </div>

          <div class="vocab-card-meaning">${escapeHtml(vnMeaning)}</div>
          ${hanVietSummary}
          ${contextHtml}

          ${item.notes ? `<div class="vocab-card-notes">📝 ${escapeHtml(item.notes)}</div>` : ''}
          ${tagsHtml ? `<div style="margin-top:0.4rem; display:flex; flex-wrap:wrap; gap:0.25rem;">${tagsHtml}</div>` : ''}
        </div>

        <div class="vocab-card-footer">
          <button class="badge ${isMastered ? 'badge-mastered' : 'badge-learning'} toggle-status-btn" data-id="${item.id}" style="cursor:pointer; border:none;">
            ${isMastered ? '✓ Đã thuộc' : '🌱 Đang học'}
          </button>
          <div class="vocab-footer-actions">
            <span style="font-size:0.78rem; color:var(--color-text-muted);">Ôn: ${item.review_count || 0} lần</span>
            <button class="btn btn-secondary btn-sm edit-vocab-btn" data-id="${item.id}" aria-label="Edit">✏️</button>
            <button class="btn btn-danger btn-sm delete-vocab-btn" data-id="${item.id}" data-word="${escapeHtml(item.word)}" aria-label="Delete">🗑️</button>
          </div>
        </div>
      `;

      notebookListContainer.appendChild(card);
    });

    notebookListContainer.querySelectorAll('.nb-audio-btn').forEach(btn => {
      btn.addEventListener('click', () => {
        const id = btn.getAttribute('data-id');
        const word = words.find(w => w.id == id);
        if (word) playAudio(word);
      });
    });

    notebookListContainer.querySelectorAll('.toggle-status-btn').forEach(btn => {
      btn.addEventListener('click', async () => {
        const id = btn.getAttribute('data-id');
        const word = words.find(w => w.id == id);
        if (!word) return;
        const newStatus = word.status === 'mastered' ? 'learning' : 'mastered';
        await updateVocabStatus(id, newStatus);
      });
    });

    notebookListContainer.querySelectorAll('.edit-vocab-btn').forEach(btn => {
      btn.addEventListener('click', () => {
        const id = btn.getAttribute('data-id');
        const word = words.find(w => w.id == id);
        if (word) openSaveModal(word);
      });
    });

    notebookListContainer.querySelectorAll('.delete-vocab-btn').forEach(btn => {
      btn.addEventListener('click', async () => {
        const id = btn.getAttribute('data-id');
        const wordName = btn.getAttribute('data-word');
        if (confirm(`Bạn có chắc muốn xóa từ "${wordName}" khỏi sổ tay không?`)) {
          await deleteVocab(id);
        }
      });
    });
  }

  async function updateVocabStatus(id, status) {
    try {
      const resp = await fetch(`${API_BASE}/api/vocab/${id}`, {
        method: 'PUT',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ status })
      });
      if (resp.ok) {
        showToast('Đã cập nhật trạng thái');
        loadNotebook();
      }
    } catch (err) {
      showToast('Lỗi cập nhật: ' + err.message, 'error');
    }
  }

  async function deleteVocab(id) {
    try {
      const resp = await fetch(`${API_BASE}/api/vocab/${id}`, { method: 'DELETE' });
      if (resp.ok) {
        showToast('Đã xóa từ khỏi sổ tay');
        loadNotebook();
      }
    } catch (err) {
      showToast('Lỗi xóa từ: ' + err.message, 'error');
    }
  }

  let searchTimeout;
  notebookSearchInput.addEventListener('input', () => {
    clearTimeout(searchTimeout);
    searchTimeout = setTimeout(loadNotebook, 250);
  });

  if (notebookCategoryFilter) {
    notebookCategoryFilter.addEventListener('change', () => {
      state.activeCategoryFilter = notebookCategoryFilter.value || null;
      renderCategoryPills(state.notebookCategories);
      loadNotebook();
    });
  }
  notebookStatusFilter.addEventListener('change', loadNotebook);
  notebookSortSelect.addEventListener('change', loadNotebook);

  // ==========================================================
  // FLASHCARD REVIEW MODULE
  // ==========================================================

  startFlashcardBtn.addEventListener('click', async () => {
    const filter = flashcardFilterSelect.value;
    const cat = flashcardCategorySelect ? flashcardCategorySelect.value : '';

    let url = `${API_BASE}/api/vocab?sort_by=review_count&order=ASC';
    if (filter === 'learning' || filter === 'mastered') {
      url += `&status=${filter}`;
    }
    if (cat && cat !== 'Tất cả chủ đề') {
      url += `&category=${encodeURIComponent(cat)}`;
    }

    try {
      const resp = await fetch(url);
      const words = await resp.json();

      if (!words || words.length === 0) {
        showToast('Không có từ vựng nào trong danh sách được chọn', 'error');
        return;
      }

      state.flashcards = words.sort(() => Math.random() - 0.5);
      state.fcIndex = 0;
      state.fcFlipped = false;

      flashcardEmpty.style.display = 'none';
      flashcardSummary.style.display = 'none';
      flashcardActiveContainer.style.display = 'block';

      renderCurrentFlashcard();
    } catch (err) {
      showToast('Lỗi khi chuẩn bị ôn tập: ' + err.message, 'error');
    }
  });

  function renderCurrentFlashcard() {
    if (state.fcIndex >= state.flashcards.length) {
      flashcardActiveContainer.style.display = 'none';
      flashcardSummary.style.display = 'block';
      document.getElementById('summary-text').textContent =
        `Bạn đã hoàn thành phiên ôn tập gồm ${state.flashcards.length} từ vựng!`;
      triggerVibrate([40, 60, 40]);
      return;
    }

    const item = state.flashcards[state.fcIndex];
    state.fcFlipped = false;
    flashcardElement.classList.remove('flipped');

    fcCurrentIndex.textContent = state.fcIndex + 1;
    fcTotalCount.textContent = state.flashcards.length;
    const pct = ((state.fcIndex) / state.flashcards.length) * 100;
    flashcardProgressFill.style.width = `${pct}%`;

    // Front
    fcFrontWord.textContent = item.word;
    fcAudioBtn.onclick = (e) => {
      e.stopPropagation();
      playAudio(item);
    };

    // Back
    fcBackFurigana.innerHTML = renderRubyHtml(item.furigana_json);
    fcBackAudioBtn.onclick = (e) => {
      e.stopPropagation();
      playAudio(item);
    };

    const vnMeaning = (item.vietnamese_meanings_json && item.vietnamese_meanings_json.length)
      ? item.vietnamese_meanings_json.join(', ')
      : 'Chưa có nghĩa';
    fcBackVietnamese.textContent = vnMeaning;

    // Kanji breakdown chips
    fcBackKanjiSection.innerHTML = '';
    if (item.kanji_data_json && item.kanji_data_json.length) {
      item.kanji_data_json.forEach(k => {
        const chip = document.createElement('div');
        chip.className = 'fc-kanji-chip';
        chip.innerHTML = `<strong>${escapeHtml(k.kanji)}</strong> <span>${escapeHtml(k.han_viet || '')}</span>`;
        fcBackKanjiSection.appendChild(chip);
      });
      fcBackKanjiSection.style.display = 'flex';
    } else {
      fcBackKanjiSection.style.display = 'none';
    }

    // Context Sentence & Translation
    if (item.context_text) {
      fcContextSentence.textContent = item.context_text;
      fcContextTranslation.textContent = item.context_translation || '';
      fcBackContext.style.display = 'block';
    } else {
      fcBackContext.style.display = 'none';
    }

    // Notes
    if (item.notes) {
      fcBackNotes.textContent = item.notes;
      fcBackNotes.style.display = 'block';
    } else {
      fcBackNotes.style.display = 'none';
    }
  }

  function toggleFlip() {
    state.fcFlipped = !state.fcFlipped;
    flashcardElement.classList.toggle('flipped', state.fcFlipped);
    triggerVibrate(20);
  }

  flashcardElement.addEventListener('click', toggleFlip);
  fcFlipBtn.addEventListener('click', toggleFlip);

  async function handleRating(result) {
    if (state.fcIndex >= state.flashcards.length) return;
    const currentItem = state.flashcards[state.fcIndex];

    triggerVibrate(30);

    try {
      await fetch(`${API_BASE}/api/vocab/${currentItem.id}/review`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ result })
      });
    } catch (err) {
      console.warn('Could not record review:', err);
    }

    state.fcIndex++;
    renderCurrentFlashcard();
  }

  fcBtnAgain.addEventListener('click', () => handleRating('needs_review'));
  fcBtnGood.addEventListener('click', () => handleRating('remembered'));
  fcRestartBtn.addEventListener('click', () => startFlashcardBtn.click());

  // Keyboard Navigation
  document.addEventListener('keydown', (e) => {
    if (state.currentTab !== 'flashcard-view' || flashcardActiveContainer.style.display === 'none') {
      return;
    }
    if (e.target.tagName === 'INPUT' || e.target.tagName === 'TEXTAREA') return;

    if (e.code === 'Space') {
      e.preventDefault();
      toggleFlip();
    } else if (e.key === '1') {
      e.preventDefault();
      handleRating('needs_review');
    } else if (e.key === '2') {
      e.preventDefault();
      handleRating('remembered');
    }
  });

  // ==========================================================
  // STATS & BACKUP MODULE
  // ==========================================================

  async function loadStats() {
    try {
      const resp = await fetch(`${API_BASE}/api/stats');
      const stats = await resp.json();

      metricTotalWords.textContent = stats.total_words;
      metricMasteredWords.textContent = stats.mastered_words;
      metricLearningWords.textContent = stats.learning_words;
      metricMasteryRate.textContent = `${stats.mastery_rate}%`;
      metricTotalReviews.textContent = stats.total_reviews;
    } catch (err) {
      console.warn('Could not fetch stats:', err);
    }
  }

  async function updateNavBadge() {
    try {
      const resp = await fetch(`${API_BASE}/api/stats');
      const stats = await resp.json();
      navVocabCount.textContent = stats.total_words;
      if (mobileVocabBadge) {
        mobileVocabBadge.textContent = stats.total_words;
      }
    } catch (err) {
      console.warn('Could not update badge:', err);
    }
  }

  importBtn.addEventListener('click', async () => {
    if (!importFileInput.files || importFileInput.files.length === 0) {
      showToast('Vui lòng chọn một tệp JSON để nhập', 'error');
      return;
    }

    const file = importFileInput.files[0];
    const formData = new FormData();
    formData.append('file', file);

    importStatus.textContent = 'Đang xử lý nhập dữ liệu...';
    importStatus.style.color = 'var(--color-text-muted)';

    try {
      const resp = await fetch(`${API_BASE}/api/import', {
        method: 'POST',
        body: formData
      });
      const data = await resp.json();

      if (resp.ok) {
        importStatus.textContent = data.message;
        importStatus.style.color = 'var(--color-success)';
        showToast(data.message);
        importFileInput.value = '';
        updateNavBadge();
        loadStats();
        clientSearchCache.clear();
      } else {
        importStatus.textContent = data.error || 'Lỗi khi nhập dữ liệu';
        importStatus.style.color = 'var(--color-danger)';
      }
    } catch (err) {
      importStatus.textContent = 'Lỗi kết nối: ' + err.message;
      importStatus.style.color = 'var(--color-danger)';
    }
  });

  // ==========================================================
  // REAL-LIFE KAIWA CONVERSATIONS MODULE
  // ==========================================================

  async function loadKaiwaList() {
    const q = kaiwaSearchInput ? kaiwaSearchInput.value.trim() : '';
    const cat = state.activeKaiwaCategory;

    let url = `${API_BASE}/api/kaiwa?';
    if (cat && cat !== 'Tất cả chủ đề') url += `category=${encodeURIComponent(cat)}&`;
    if (q) url += `q=${encodeURIComponent(q)}&`;

    try {
      const resp = await fetch(url);
      const items = await resp.json();
      state.kaiwaScenarios = items;

      renderKaiwaCategoryChips();
      renderKaiwaScenarioList(items);

      // Auto-select first scenario if none active or current not in list
      if (items.length > 0) {
        if (!state.activeKaiwa || !items.some(i => i.id === state.activeKaiwa.id)) {
          selectKaiwaScenario(items[0]);
        }
      } else {
        kaiwaPlayerEmpty.style.display = 'block';
        kaiwaPlayerContent.style.display = 'none';
      }
    } catch (err) {
      showToast('Lỗi khi tải danh sách hội thoại: ' + err.message, 'error');
    }
  }

  function renderKaiwaCategoryChips() {
    if (!kaiwaCategoryChips) return;
    kaiwaCategoryChips.innerHTML = '';

    const categories = [
      'Tất cả chủ đề',
      'Ẩm thực & Nhà hàng',
      'Mua sắm & Konbini',
      'Du lịch & Đi lại',
      'Công việc & Công sở',
      'Y tế & Sức khỏe',
      'Giao tiếp hàng ngày'
    ];

    categories.forEach(cat => {
      const isAll = (cat === 'Tất cả chủ đề');
      const isActive = (!state.activeKaiwaCategory && isAll) || (state.activeKaiwaCategory === cat);

      const pill = document.createElement('button');
      pill.className = `category-pill ${isActive ? 'active' : ''}`;
      pill.textContent = cat;
      pill.addEventListener('click', () => {
        state.activeKaiwaCategory = isAll ? null : cat;
        loadKaiwaList();
      });
      kaiwaCategoryChips.appendChild(pill);
    });
  }

  function renderKaiwaScenarioList(items) {
    if (!kaiwaListContainer) return;
    kaiwaListContainer.innerHTML = '';

    if (items.length === 0) {
      kaiwaListContainer.innerHTML = '<div style="color:var(--color-text-muted); padding:1rem; font-size:0.9rem;">Không có tình huống nào phù hợp.</div>';
      return;
    }

    items.forEach(item => {
      const card = document.createElement('div');
      const isActive = state.activeKaiwa && state.activeKaiwa.id === item.id;
      card.className = `kaiwa-scenario-card ${isActive ? 'active' : ''}`;
      card.innerHTML = `
        <div class="kaiwa-card-header">
          <span class="kaiwa-card-category">${escapeHtml(item.category)}</span>
          <span class="kaiwa-card-level">${escapeHtml(item.level || 'N4')}</span>
        </div>
        <div class="kaiwa-card-title">${escapeHtml(item.title)}</div>
        <div class="kaiwa-card-desc">${escapeHtml(item.description || '')}</div>
      `;

      card.addEventListener('click', () => {
        selectKaiwaScenario(item);
      });

      kaiwaListContainer.appendChild(card);
    });
  }

  function selectKaiwaScenario(item) {
    state.activeKaiwa = item;

    // Highlight card
    if (kaiwaListContainer) {
      kaiwaListContainer.querySelectorAll('.kaiwa-scenario-card').forEach(c => {
        c.classList.remove('active');
      });
      const activeEl = Array.from(kaiwaListContainer.children).find(c => {
        return c.querySelector('.kaiwa-card-title')?.textContent === item.title;
      });
      if (activeEl) activeEl.classList.add('active');
    }

    kaiwaPlayerEmpty.style.display = 'none';
    kaiwaPlayerContent.style.display = 'block';

    playerCategoryBadge.textContent = item.category;
    playerLevelBadge.textContent = item.level || 'N4';
    playerTitle.textContent = item.title;
    playerDesc.textContent = item.description || '';

    // Render dialogue lines
    renderDialogueThread(item.dialogue_json || []);

    // Render key vocabulary chips
    renderKaiwaVocabChips(item.vocabulary_json || [], item.category);

    // Play all button handler
    playerPlayAllBtn.onclick = () => {
      playAllDialogueLines(item.dialogue_json || []);
    };
  }

  function renderDialogueThread(dialogue) {
    dialogueThread.innerHTML = '';

    dialogue.forEach((line, idx) => {
      const bubble = document.createElement('div');
      bubble.className = 'dialogue-line';

      bubble.innerHTML = `
        <div class="dialogue-avatar">${line.avatar || '🗣️'}</div>
        <div class="dialogue-content">
          <div class="dialogue-speaker">${escapeHtml(line.speaker)}</div>
          <div class="dialogue-japanese">${escapeHtml(line.text)}</div>
          <div class="dialogue-translation">${escapeHtml(line.translation)}</div>
          <div class="dialogue-actions">
            <button class="dialogue-action-btn line-audio-btn" data-text="${escapeHtml(line.text)}" title="Nghe câu này">
              🔊 Nghe
            </button>
            <button class="dialogue-action-btn line-save-btn" data-idx="${idx}" title="Lưu câu này vào Flashcard">
              💾 Lưu câu vào Flashcard
            </button>
          </div>
        </div>
      `;

      bubble.querySelector('.line-audio-btn').addEventListener('click', () => {
        speakJapanese(line.text);
      });

      bubble.querySelector('.line-save-btn').addEventListener('click', () => {
        openSaveModal({
          word: line.text,
          reading: '',
          vietnamese_meanings_json: [line.translation],
          context_text: line.text,
          context_translation: line.translation,
          category: state.activeKaiwa?.category || 'Giao tiếp hàng ngày',
          tags: `Kaiwa, ${state.activeKaiwa?.category || ''}`
        });
      });

      dialogueThread.appendChild(bubble);
    });
  }

  function renderKaiwaVocabChips(vocabList, category) {
    kaiwaVocabChips.innerHTML = '';

    if (!vocabList || vocabList.length === 0) {
      kaiwaVocabChips.innerHTML = '<span style="font-size:0.85rem; color:var(--color-text-muted);">Không có từ vựng riêng.</span>';
      return;
    }

    vocabList.forEach(v => {
      const chip = document.createElement('div');
      chip.className = 'kaiwa-vocab-chip';

      chip.innerHTML = `
        <div class="kaiwa-chip-japanese">
          <span class="kaiwa-chip-word">${escapeHtml(v.word)}</span>
          <span class="kaiwa-chip-reading">${escapeHtml(v.reading || '')}</span>
        </div>
        <div class="kaiwa-chip-meaning">${escapeHtml(v.meaning)}</div>
        <button class="kaiwa-chip-save-btn" title="Lưu vào Flashcard" aria-label="Save word">+</button>
      `;

      chip.querySelector('.kaiwa-chip-save-btn').addEventListener('click', () => {
        openSaveModal({
          word: v.word,
          reading: v.reading || '',
          vietnamese_meanings_json: [v.meaning],
          category: category || 'Giao tiếp hàng ngày',
          tags: 'Kaiwa, ' + (category || '')
        });
      });

      chip.addEventListener('click', (e) => {
        if (e.target.closest('.kaiwa-chip-save-btn')) return;
        speakJapanese(v.word);
      });

      kaiwaVocabChips.appendChild(chip);
    });
  }

  let dialoguePlayQueue = [];
  let isPlayingAll = false;

  function playAllDialogueLines(dialogue) {
    if (isPlayingAll) {
      window.speechSynthesis?.cancel();
      isPlayingAll = false;
      playerPlayAllBtn.textContent = '▶️ Nghe toàn bộ hội thoại';
      return;
    }

    if (!dialogue || !dialogue.length) return;

    isPlayingAll = true;
    playerPlayAllBtn.textContent = '⏹️ Dừng phát';

    dialoguePlayQueue = [...dialogue];

    function playNext() {
      if (!isPlayingAll || dialoguePlayQueue.length === 0) {
        isPlayingAll = false;
        playerPlayAllBtn.textContent = '▶️ Nghe toàn bộ hội thoại';
        return;
      }

      const item = dialoguePlayQueue.shift();
      const utterance = new SpeechSynthesisUtterance(item.text);
      utterance.lang = 'ja-JP';
      utterance.rate = 0.88;

      utterance.onend = () => {
        setTimeout(playNext, 600); // 600ms natural conversational pause
      };

      utterance.onerror = () => {
        isPlayingAll = false;
        playerPlayAllBtn.textContent = '▶️ Nghe toàn bộ hội thoại';
      };

      window.speechSynthesis.speak(utterance);
    }

    playNext();
  }

  if (kaiwaSearchInput) {
    let kaiwaSearchTimer;
    kaiwaSearchInput.addEventListener('input', () => {
      clearTimeout(kaiwaSearchTimer);
      kaiwaSearchTimer = setTimeout(loadKaiwaList, 250);
    });
  }

  // Handle Adding New Kaiwa Scenario (Modal)
  if (addKaiwaScenarioBtn) {
    addKaiwaScenarioBtn.addEventListener('click', () => {
      kaiwaTitleInput.value = '';
      kaiwaDescInput.value = '';
      kaiwaFirstSpeaker.value = '私 (Tôi)';
      kaiwaFirstJapanese.value = '';
      kaiwaFirstTrans.value = '';
      kaiwaModal.style.display = 'flex';
      kaiwaTitleInput.focus();
    });
  }

  function closeKaiwaModal() {
    if (kaiwaModal) kaiwaModal.style.display = 'none';
  }

  if (kaiwaModalCloseBtn) kaiwaModalCloseBtn.addEventListener('click', closeKaiwaModal);
  if (kaiwaModalCancelBtn) kaiwaModalCancelBtn.addEventListener('click', closeKaiwaModal);
  if (kaiwaModal) {
    kaiwaModal.addEventListener('click', (e) => {
      if (e.target === kaiwaModal) closeKaiwaModal();
    });
  }

  if (kaiwaModalSubmitBtn) {
    kaiwaModalSubmitBtn.addEventListener('click', async () => {
      const title = kaiwaTitleInput.value.trim();
      const firstJp = kaiwaFirstJapanese.value.trim();
      if (!title || !firstJp) {
        showToast('Vui lòng nhập tên tình huống và câu mở đầu', 'error');
        return;
      }

      let firstTrans = kaiwaFirstTrans.value.trim();
      if (!firstTrans) {
        try {
          const transResp = await fetch(`${API_BASE}/api/translate-text', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ text: firstJp })
          });
          const transData = await transResp.json();
          firstTrans = transData.translation || '';
        } catch (e) {
          firstTrans = '';
        }
      }

      const payload = {
        title: title,
        category: kaiwaCategorySelect.value,
        level: kaiwaLevelSelect.value,
        description: kaiwaDescInput.value.trim(),
        dialogue_json: [
          {
            speaker: kaiwaFirstSpeaker.value.trim() || '私 (Tôi)',
            avatar: '🗣️',
            text: firstJp,
            furigana: firstJp,
            translation: firstTrans
          }
        ],
        vocabulary_json: []
      };

      try {
        const resp = await fetch(`${API_BASE}/api/kaiwa', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify(payload)
        });
        const created = await resp.json();

        if (resp.ok) {
          showToast(`Đã thêm tình huống Kaiwa "${created.title}"!`);
          closeKaiwaModal();
          state.activeKaiwa = created;
          await loadKaiwaList();
          selectKaiwaScenario(created);
        } else {
          showToast(created.error || 'Lỗi khi tạo tình huống', 'error');
        }
      } catch (err) {
        showToast('Lỗi kết nối: ' + err.message, 'error');
      }
    });
  }

  // Handle Quick Appending Line to Active Kaiwa
  if (appendLineForm) {
    appendLineForm.addEventListener('submit', async (e) => {
      e.preventDefault();
      if (!state.activeKaiwa) {
        showToast('Vui lòng chọn một tình huống hội thoại trước', 'error');
        return;
      }

      const text = appendLineText.value.trim();
      if (!text) return;

      const speaker = appendLineSpeaker.value.trim() || '私';
      let translation = appendLineTrans.value.trim();

      const submitBtn = document.getElementById('append-line-submit-btn');
      if (submitBtn) {
        submitBtn.disabled = true;
        submitBtn.textContent = 'Đang ghi...';
      }

      try {
        const resp = await fetch(`${API_BASE}/api/kaiwa/${state.activeKaiwa.id}/line`, {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({
            speaker: speaker,
            avatar: '🗣️',
            text: text,
            furigana: text,
            translation: translation
          })
        });
        const updated = await resp.json();

        if (submitBtn) {
          submitBtn.disabled = false;
          submitBtn.textContent = '➕ Ghi câu này';
        }

        if (resp.ok) {
          showToast('Đã thêm câu hội thoại thành công!');
          appendLineText.value = '';
          appendLineTrans.value = '';
          state.activeKaiwa = updated;
          renderDialogueThread(updated.dialogue_json || []);
        } else {
          showToast(updated.error || 'Lỗi khi thêm câu', 'error');
        }
      } catch (err) {
        if (submitBtn) {
          submitBtn.disabled = false;
          submitBtn.textContent = '➕ Ghi câu này';
        }
        showToast('Lỗi kết nối: ' + err.message, 'error');
      }
    });
  }

  // Initial Badge Loading
  updateNavBadge();
})();
