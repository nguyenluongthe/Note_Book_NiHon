/**
 * Cloudflare Worker Backend for Japanese Vocabulary Notebook
 * - Routes: /api/search, /api/vocab, /api/kaiwa, /api/translate-text, /api/stats, /api/categories, /api/tags
 * - Jisho API proxy & KanjiAPI.dev proxy
 * - Google Translate multi-tier engine
 * - Google Cloud Firestore persistence
 */

import { HAN_VIET_DICT, OFFLINE_KANJI_FAST_DATA, READING_INDEX, cleanReading } from './kanji.js';
import { FirestoreClient } from './firestore.js';

// Pre-seeded Default Kaiwa Scenarios
const DEFAULT_KAIWA = [
  {
    title: "Tại quán Ramen: Gọi món & Xin nước lọc",
    category: "Ẩm thực & Nhà hàng",
    level: "N5",
    description: "Tình huống bước vào quán mì Ramen Nhật Bản, chọn chỗ ngồi, gọi món gợi ý và tính tiền.",
    dialogue_json: [
      { speaker: "店員 (Nhân viên)", avatar: "👨‍🍳", text: "いらっしゃいませ！何名様ですか？", furigana: "何名様(なんめいさま)", translation: "Kính chào quý khách! Quý khách đi mấy người ạ?" },
      { speaker: "客 (Khách)", avatar: "🙋‍♂️", text: "一人です。カウンター席でいいですか？", furigana: "一人(ひとり)です。カウンター席(せき)でいいですか？", translation: "Một người ạ. Tôi ngồi ghế quầy bar được không?" },
      { speaker: "店員 (Nhân viên)", avatar: "👨‍🍳", text: "はい、どうぞ！ご注文はお決まりですか？", furigana: "ご注文(ちゅうもん)はお決(き)まりですか？", translation: "Vâng, xin mời! Quý khách đã chọn được món chưa ạ?" },
      { speaker: "客 (Khách)", avatar: "🙋‍♂️", text: "おすすめの醤油ラーメンを一つと、お水をください。", furigana: "おすすめの醤油(しょうゆ)ラーメンを一(ひと)つと、お水(みず)をください。", translation: "Cho tôi một bát mì Shoyu Ramen đặc biệt và cho tôi xin cốc nước lọc." },
      { speaker: "店員 (Nhân viên)", avatar: "👨‍🍳", text: "かしこまりました。少々お待ちください。", furigana: "かしこまりました。少々(しょうしょう)お待(ま)ちください。", translation: "Tôi hiểu rồi ạ. Xin quý khách vui lòng đợi một chút." },
      { speaker: "客 (Khách)", avatar: "🙋‍♂️", text: "ごちそうさまでした！お会計をお願いします。", furigana: "ごちそうさまでした！お会計(かいけい)をお願(ねが)いします。", translation: "Cảm ơn vì bữa ăn ngon! Làm ơn tính tiền giúp tôi." }
    ],
    vocabulary_json: [
      { word: "何名様", reading: "なんめいさま", meaning: "mấy vị khách" },
      { word: "席", reading: "せき", meaning: "chỗ ngồi, ghế" },
      { word: "注文", reading: "ちゅうもん", meaning: "gọi món, đặt hàng" },
      { word: "おすすめ", reading: "おすすめ", meaning: "món gợi ý, tiến cử" },
      { word: "お会計", reading: "おかいけい", meaning: "tính tiền, thanh toán" }
    ]
  },
  {
    title: "Tại cửa hàng tiện lợi Konbini: Mua cơm hộp & Thanh toán",
    category: "Mua sắm & Konbini",
    level: "N5",
    description: "Giao tiếp chuẩn xác khi mua đồ ăn, yêu cầu hâm nóng bento và quẹt thẻ tại Konbini Nhật Bản.",
    dialogue_json: [
      { speaker: "店員 (Nhân viên)", avatar: "🏪", text: "いらっしゃいませ。お弁当、温めますか？", furigana: "お弁当(べんとう)、温(あたた)めますか？", translation: "Kính chào quý khách. Cơm hộp này có cần hâm nóng không ạ?" },
      { speaker: "客 (Khách)", avatar: "🙋‍♀️", text: "はい、お願いします。", furigana: "はい、お願(ねが)いします。", translation: "Vâng, làm ơn hâm nóng giúp tôi." },
      { speaker: "店員 (Nhân viên)", avatar: "🏪", text: "お箸はおつけしますか？", furigana: "お箸(はし)はおつけしますか？", translation: "Quý khách có lấy đũa không ạ?" },
      { speaker: "客 (Khách)", avatar: "🙋‍♀️", text: "一膳お願いします。あと、レジ袋も一枚ください。", furigana: "一膳(いちぜん)お願(ねが)いします。あと、レジ袋(ぶくろ)も一枚(いちまい)ください。", translation: "Cho tôi xin 1 đôi đũa. Và cho tôi 1 túi nilon nữa ạ." },
      { speaker: "店員 (Nhân viên)", avatar: "🏪", text: "合計で780円になります。お支払いはどうされますか？", furigana: "合計(ごうけい)で780円(えん)になります。お支払(しはら)いはどうされますか？", translation: "Tổng cộng là 780 yên. Quý khách thanh toán bằng phương thức nào ạ?" },
      { speaker: "客 (Khách)", avatar: "🙋‍♀️", text: "Suicaでお願いします。", furigana: "Suicaでお願(ねが)いします。", translation: "Tôi thanh toán bằng thẻ Suica ạ." }
    ],
    vocabulary_json: [
      { word: "弁当", reading: "べんとう", meaning: "cơm hộp" },
      { word: "温める", reading: "あたためる", meaning: "hâm nóng" },
      { word: "箸", reading: "はし", meaning: "đũa ăn" },
      { word: "レジ袋", reading: "レジぶくろ", meaning: "túi nilon đựng hàng" },
      { word: "合計", reading: "ごうけい", meaning: "tổng cộng" },
      { word: "支払い", reading: "しはらい", meaning: "thanh toán" }
    ]
  },
  {
    title: "Tại nhà ga: Hỏi cách đi tàu & Đổi tuyến",
    category: "Du lịch & Đi lại",
    level: "N4",
    description: "Cách hỏi nhân viên nhà ga khi cần tìm đúng tuyến xe điện và thời gian di chuyển.",
    dialogue_json: [
      { speaker: "旅行者 (Du khách)", avatar: "🧳", text: "すみません、新宿駅へ行きたいんですが、何番線に乗ればいいですか？", furigana: "新宿駅(しんじゅくえき)へ行(い)きたいんですが、何番線(なんばんせん)に乗(の)ればいいですか？", translation: "Xin lỗi, tôi muốn đi ga Shinjuku thì nên lên tàu ở đường ray số mấy ạ?" },
      { speaker: "駅員 (Nhân viên ga)", avatar: "👮‍♂️", text: "2番線の山手線内回りに乗ってください。", furigana: "2番線(ばんせん)の山手線(やまのてせん)内回(うちまわ)りに乗(の)ってください。", translation: "Xin mời bạn lên đường ray số 2, tuyến Yamanote chạy vòng trong." },
      { speaker: "旅行者 (Du khách)", avatar: "🧳", text: "ここから新宿まで何分くらいかかりますか？", furigana: "ここから新宿(しんじゅく)まで何分(なんぷん)くらいかかりますか？", translation: "Từ đây đến Shinjuku mất khoảng bao nhiêu phút ạ?" },
      { speaker: "駅員 (Nhân viên ga)", avatar: "👮‍♂️", text: "だいたい15分くらいで着きますよ。直通で行けます。", furigana: "だいたい15分(ふん)くらいで着(つ)きますよ。直通(ちょくつう)で行(い)けます。", translation: "Khoảng tầm 15 phút là đến nơi nhé. Tàu đi thẳng luôn không cần đổi." },
      { speaker: "旅行者 (Du khách)", avatar: "🧳", text: "助かりました。どうもありがとうございます！", furigana: "助(たす)かりました。どうもありがとうございます！", translation: "May quá. Cảm ơn bạn rất nhiều!" }
    ],
    vocabulary_json: [
      { word: "何番線", reading: "なんばんせん", meaning: "đường ray số mấy" },
      { word: "乗る", reading: "のる", meaning: "lên xe, đi tàu" },
      { word: "山手線", reading: "やまのてせん", meaning: "tuyến tàu Yamanote" },
      { word: "直通", reading: "ちょくつう", meaning: "đi thẳng, không đổi tuyến" },
      { word: "着く", reading: "つく", meaning: "đến nơi, tới nơi" }
    ]
  }
];

// Helper: CORS Headers
const corsHeaders = {
  'Access-Control-Allow-Origin': '*',
  'Access-Control-Allow-Methods': 'GET, POST, PUT, DELETE, OPTIONS',
  'Access-Control-Allow-Headers': 'Content-Type, Authorization',
};

function jsonResponse(data, status = 200) {
  return new Response(JSON.stringify(data), {
    status,
    headers: {
      'Content-Type': 'application/json; charset=utf-8',
      ...corsHeaders,
    },
  });
}

// Extraction utility for Kanji
function extractKanji(text) {
  if (!text) return [];
  const regex = /[\u4e00-\u9faf\u3400-\u4dbf]/g;
  const matches = text.match(regex);
  return matches ? Array.from(new Set(matches)) : [];
}

// Multi-tier Translation Engine
async function translateText(text, sl = 'ja', tl = 'vi') {
  if (!text || !text.trim()) return "";
  try {
    const p = new URLSearchParams({ client: 'gtx', sl, tl, dt: 't', q: text });
    const res = await fetch(`https://translate.googleapis.com/translate_a/single?${p.toString()}`);
    if (res.ok) {
      const data = await res.json();
      if (data && data[0] && Array.isArray(data[0])) {
        return data[0].map(s => s[0]).join('').trim();
      }
    }
  } catch (e) {
    console.warn("Google translate failed:", e);
  }

  // Fallback MyMemory
  try {
    const res2 = await fetch(`https://api.mymemory.translated.net/get?q=${encodeURIComponent(text)}&langpair=${sl}|${tl}`);
    if (res2.ok) {
      const data2 = await res2.json();
      if (data2.responseData && data2.responseData.translatedText) {
        return data2.responseData.translatedText;
      }
    }
  } catch (e) {}

  return text;
}

// Kanji details lookup
async function getKanjiDetails(k) {
  if (OFFLINE_KANJI_FAST_DATA[k]) {
    const d = OFFLINE_KANJI_FAST_DATA[k];
    return {
      kanji: k,
      han_viet: HAN_VIET_DICT[k] || "",
      stroke_count: d.stroke_count,
      meanings: d.meanings,
      kun_readings: d.kun_readings,
      on_readings: d.on_readings,
      jlpt: d.jlpt
    };
  }

  try {
    const res = await fetch(`https://kanjiapi.dev/v1/kanji/${encodeURIComponent(k)}`);
    if (res.ok) {
      const data = await res.json();
      return {
        kanji: k,
        han_viet: HAN_VIET_DICT[k] || "",
        stroke_count: data.stroke_count,
        meanings: data.meanings || [],
        kun_readings: data.kun_readings || [],
        on_readings: data.on_readings || [],
        jlpt: data.jlpt ? `N${data.jlpt}` : ""
      };
    }
  } catch (e) {}

  return {
    kanji: k,
    han_viet: HAN_VIET_DICT[k] || "",
    stroke_count: null,
    meanings: [],
    kun_readings: [],
    on_readings: []
  };
}

export default {
  async fetch(request, env, ctx) {
    const url = new URL(request.url);
    const method = request.method;

    if (method === 'OPTIONS') {
      return new Response(null, { headers: corsHeaders });
    }

    const firestore = new FirestoreClient(
      env.FIRESTORE_PROJECT_ID || 'demo-nihongo',
      env.FIREBASE_API_KEY || null
    );

    // ==========================================
    // 1. SEARCH ENDPOINT: /api/search
    // ==========================================
    if (url.pathname === '/api/search' && method === 'GET') {
      const keyword = (url.searchParams.get('keyword') || '').trim();
      if (!keyword) return jsonResponse({ keyword: "", results: [] });

      // Check kanji by reading
      const cleanRead = cleanReading(keyword);
      const matchedChars = READING_INDEX[cleanRead] || [];
      const kanjiByReading = await Promise.all(matchedChars.map(k => getKanjiDetails(k)));

      try {
        const jishoRes = await fetch(`https://jisho.org/api/v1/search/words?keyword=${encodeURIComponent(keyword)}`);
        const jishoData = jishoRes.ok ? await jishoRes.json() : { data: [] };

        const results = [];
        for (const item of (jishoData.data || []).slice(0, 5)) {
          const jp = (item.japanese && item.japanese[0]) || {};
          const word = jp.word || jp.reading || keyword;
          const reading = jp.reading || word;
          const kanjiChars = extractKanji(word);

          // Get definitions
          const defs = [];
          for (const s of (item.senses || []).slice(0, 3)) {
            defs.push(...(s.english_definitions || []));
          }
          const vnTranslation = await translateText(defs.slice(0, 4).join('; '), 'en', 'vi');
          const vnMeanings = vnTranslation.split(';').map(s => s.trim()).filter(Boolean);

          const kanjiData = await Promise.all(kanjiChars.map(k => getKanjiDetails(k)));

          // Furigana
          const furigana = [];
          if (word !== reading && kanjiChars.length > 0) {
            furigana.push({ ruby: word, rt: reading });
          } else {
            furigana.push({ ruby: word, rt: "" });
          }

          results.push({
            word,
            reading,
            furigana_json: furigana,
            parts_of_speech: item.senses[0]?.parts_of_speech || [],
            senses_json: item.senses || [],
            vietnamese_meanings_json: vnMeanings.length ? vnMeanings : defs.slice(0, 3),
            kanji_data_json: kanjiData.length ? kanjiData : kanjiByReading,
            jlpt_level: (item.jlpt && item.jlpt[0]) ? item.jlpt[0].toUpperCase().replace("JLPT-", "") : "",
            is_common: Boolean(item.is_common),
            is_saved: false
          });
        }

        return jsonResponse({
          keyword,
          results,
          kanji_by_reading: kanjiByReading
        });
      } catch (err) {
        return jsonResponse({
          keyword,
          results: [],
          kanji_by_reading: kanjiByReading,
          error: err.message
        });
      }
    }

    // ==========================================
    // 2. VOCABULARY ENDPOINTS: /api/vocab
    // ==========================================
    if (url.pathname === '/api/vocab') {
      // GET: List vocab
      if (method === 'GET') {
        const docs = await firestore.listDocs('vocab');
        const q = (url.searchParams.get('q') || '').toLowerCase();
        const cat = url.searchParams.get('category');
        const status = url.searchParams.get('status');

        let filtered = docs.filter(d => {
          if (cat && cat !== 'Tất cả chủ đề' && d.category !== cat) return false;
          if (status && d.status !== status) return false;
          if (q) {
            const matchesWord = d.word && d.word.toLowerCase().includes(q);
            const matchesRead = d.reading && d.reading.toLowerCase().includes(q);
            const matchesMean = (d.vietnamese_meanings_json || []).some(m => String(m).toLowerCase().includes(q));
            if (!matchesWord && !matchesRead && !matchesMean) return false;
          }
          return true;
        });

        // Default sort by created_at DESC
        filtered.sort((a, b) => new Date(b.created_at || 0) - new Date(a.created_at || 0));
        return jsonResponse(filtered);
      }

      // POST: Save or Upsert vocab
      if (method === 'POST') {
        const body = await request.json();
        const word = body.word && body.word.trim();
        if (!word) return jsonResponse({ error: "Thiếu từ vựng" }, 400);

        // Sanitize doc ID
        const docId = encodeURIComponent(word).replace(/\./g, '_');
        const saved = await firestore.setDoc('vocab', docId, {
          word: word,
          reading: body.reading || word,
          furigana_json: body.furigana_json || [],
          vietnamese_meanings_json: body.vietnamese_meanings_json || [],
          kanji_data_json: body.kanji_data_json || [],
          parts_of_speech: body.parts_of_speech || [],
          jlpt_level: body.jlpt_level || "",
          category: body.category || "Giao tiếp hàng ngày",
          notes: body.notes || "",
          tags: body.tags || "",
          status: body.status || "learning",
          review_count: body.review_count || 0,
          audio_url: body.audio_url || "",
          audio_file: body.audio_file || "",
          context_text: body.context_text || "",
          context_translation: body.context_translation || "",
          created_at: body.created_at || new Date().toISOString()
        });
        return jsonResponse(saved, 201);
      }
    }

    // PUT/DELETE Single Vocab
    const vocabMatch = url.pathname.match(/^\/api\/vocab\/(.+)$/);
    if (vocabMatch) {
      const id = vocabMatch[1];
      if (method === 'PUT') {
        const body = await request.json();
        const existing = await firestore.getDoc('vocab', id);
        if (!existing) return jsonResponse({ error: "Not found" }, 404);
        const updated = await firestore.setDoc('vocab', id, { ...existing, ...body });
        return jsonResponse(updated);
      }
      if (method === 'DELETE') {
        await firestore.deleteDoc('vocab', id);
        return jsonResponse({ message: "Đã xóa từ vựng", id });
      }
    }

    // Batch Import: /api/vocab/batch
    if (url.pathname === '/api/vocab/batch' && method === 'POST') {
      const body = await request.json();
      const textBlock = body.text_block || "";
      const lines = textBlock.split(/[\r\n,;]+/).map(s => s.trim()).filter(Boolean);
      const category = body.category || "Giao tiếp hàng ngày";
      const tags = body.tags || "";
      const status = body.status || "learning";

      const added = [];
      for (const w of lines) {
        const docId = encodeURIComponent(w).replace(/\./g, '_');
        const saved = await firestore.setDoc('vocab', docId, {
          word: w,
          reading: w,
          vietnamese_meanings_json: [w],
          category,
          tags,
          status,
          review_count: 0,
          created_at: new Date().toISOString()
        });
        added.push(w);
      }
      return jsonResponse({
        message: `Đã tự động nhập ${added.length} từ vào Flashcard`,
        imported_count: added.length,
        words: added
      }, 201);
    }

    // ==========================================
    // 3. KAIWA CONVERSATIONS: /api/kaiwa
    // ==========================================
    if (url.pathname === '/api/kaiwa') {
      if (method === 'GET') {
        let docs = await firestore.listDocs('kaiwa');
        if (!docs || docs.length === 0) {
          // Pre-seed default scenarios
          for (const s of DEFAULT_KAIWA) {
            await firestore.addDoc('kaiwa', s);
          }
          docs = await firestore.listDocs('kaiwa');
        }

        const cat = url.searchParams.get('category');
        const q = (url.searchParams.get('q') || '').toLowerCase();
        let filtered = docs.filter(k => {
          if (cat && cat !== 'Tất cả chủ đề' && k.category !== cat) return false;
          if (q) {
            const hasTitle = (k.title || '').toLowerCase().includes(q);
            const hasDesc = (k.description || '').toLowerCase().includes(q);
            if (!hasTitle && !hasDesc) return false;
          }
          return true;
        });
        return jsonResponse(filtered);
      }

      if (method === 'POST') {
        const body = await request.json();
        const created = await firestore.addDoc('kaiwa', {
          title: body.title || "Tình huống Kaiwa",
          category: body.category || "Giao tiếp hàng ngày",
          level: body.level || "N4",
          description: body.description || "",
          dialogue_json: body.dialogue_json || body.dialogue || [],
          vocabulary_json: body.vocabulary_json || body.vocabulary || []
        });
        return jsonResponse(created, 201);
      }
    }

    // Append dialogue line: /api/kaiwa/:id/line
    const lineMatch = url.pathname.match(/^\/api\/kaiwa\/(.+)\/line$/);
    if (lineMatch && method === 'POST') {
      const kaiwaId = lineMatch[1];
      const body = await request.json();
      const existing = await firestore.getDoc('kaiwa', kaiwaId);
      if (!existing) return jsonResponse({ error: "Không tìm thấy tình huống" }, 404);

      let trans = body.translation;
      if (!trans && body.text) {
        trans = await translateText(body.text, 'ja', 'vi');
      }

      const lines = existing.dialogue_json || [];
      lines.push({
        speaker: body.speaker || "私 (Tôi)",
        avatar: body.avatar || "🗣️",
        text: body.text,
        furigana: body.furigana || body.text,
        translation: trans || ""
      });

      const updated = await firestore.setDoc('kaiwa', kaiwaId, {
        ...existing,
        dialogue_json: lines
      });
      return jsonResponse(updated);
    }

    // DELETE Kaiwa
    const kaiwaDelMatch = url.pathname.match(/^\/api\/kaiwa\/(.+)$/);
    if (kaiwaDelMatch && method === 'DELETE') {
      await firestore.deleteDoc('kaiwa', kaiwaDelMatch[1]);
      return jsonResponse({ message: "Đã xóa đoạn hội thoại", id: kaiwaDelMatch[1] });
    }

    // ==========================================
    // 4. TEXT TRANSLATION: /api/translate-text
    // ==========================================
    if (url.pathname === '/api/translate-text' && method === 'POST') {
      const body = await request.json();
      const text = body.text || "";
      const translation = await translateText(text, 'ja', 'vi');
      const kanjis = extractKanji(text);
      const kanjiList = await Promise.all(kanjis.slice(0, 15).map(k => getKanjiDetails(k)));

      return jsonResponse({
        original: text,
        translation,
        kanji_list: kanjiList
      });
    }

    // ==========================================
    // 5. STATS & CATEGORIES: /api/stats, /api/categories
    // ==========================================
    if (url.pathname === '/api/stats' && method === 'GET') {
      const docs = await firestore.listDocs('vocab');
      const total = docs.length;
      const mastered = docs.filter(d => d.status === 'mastered').length;
      const learning = total - mastered;
      const reviews = docs.reduce((acc, d) => acc + (d.review_count || 0), 0);
      return jsonResponse({
        total_words: total,
        mastered_words: mastered,
        learning_words: learning,
        total_reviews: reviews,
        mastery_rate: total > 0 ? Math.round((mastered / total) * 100) : 0
      });
    }

    if (url.pathname === '/api/categories' && method === 'GET') {
      return jsonResponse([
        "Tất cả chủ đề",
        "Giao tiếp hàng ngày",
        "Ẩm thực & Nhà hàng",
        "Mua sắm & Konbini",
        "Du lịch & Đi lại",
        "Công việc & Công sở",
        "Y tế & Sức khỏe",
        "Luyện thi JLPT",
        "Trường học & Bạn bè"
      ]);
    }

    return jsonResponse({ error: "Endpoint not found" }, 404);
  }
};
