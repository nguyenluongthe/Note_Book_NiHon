import os
import json
from flask import Flask, render_template, request, jsonify, Response
from pathlib import Path
from typing import Optional

import config
from services.db import init_db, VocabRepository, CacheRepository, KaiwaRepository
from services.aggregator import LookupAggregator

def create_app(db_path: Optional[Path] = None) -> Flask:
    app = Flask(
        __name__,
        static_folder="static",
        template_folder="templates"
    )

    actual_db_path = db_path or config.DB_PATH
    init_db(actual_db_path)

    vocab_repo = VocabRepository(actual_db_path)
    cache_repo = CacheRepository(actual_db_path)
    kaiwa_repo = KaiwaRepository(actual_db_path)
    aggregator = LookupAggregator(vocab_repo=vocab_repo, cache_repo=cache_repo)

    @app.route("/")
    def index():
        return render_template("index.html")

    # ==================== SEARCH & LOOKUP ====================
    @app.route("/api/search", methods=["GET"])
    def search_word():
        keyword = request.args.get("keyword", "").strip()
        if not keyword:
            return jsonify({"keyword": "", "results": []})
        try:
            results = aggregator.lookup(keyword)
            return jsonify(results)
        except Exception as e:
            app.logger.error(f"Error during search lookup for '{keyword}': {e}")
            return jsonify({"error": "Lỗi khi tra cứu từ", "details": str(e)}), 500

    # ==================== VOCABULARY CRUD ====================
    @app.route("/api/vocab", methods=["GET"])
    def list_vocab():
        q = request.args.get("q")
        tag = request.args.get("tag")
        category = request.args.get("category")
        status = request.args.get("status")
        sort_by = request.args.get("sort_by", "created_at")
        order = request.args.get("order", "DESC")

        items = vocab_repo.list_vocab(
            q=q,
            tag=tag,
            category=category,
            status=status,
            sort_by=sort_by,
            order=order
        )
        return jsonify(items)

    @app.route("/api/vocab", methods=["POST"])
    def save_vocab():
        data = request.get_json(silent=True) or {}
        if not data.get("word"):
            return jsonify({"error": "Thiếu thông tin từ vựng (word)"}), 400

        try:
            saved_item = vocab_repo.save_or_update(data)
            return jsonify(saved_item), 201
        except Exception as e:
            app.logger.error(f"Error saving vocabulary item: {e}")
            return jsonify({"error": "Lỗi khi lưu từ vựng", "details": str(e)}), 500

    @app.route("/api/vocab/<int:vocab_id>", methods=["GET"])
    def get_vocab(vocab_id: int):
        item = vocab_repo.get_by_id(vocab_id)
        if not item:
            return jsonify({"error": "Không tìm thấy từ vựng"}), 404
        return jsonify(item)

    @app.route("/api/vocab/<int:vocab_id>", methods=["PUT"])
    def update_vocab(vocab_id: int):
        data = request.get_json(silent=True) or {}
        notes = data.get("notes")
        tags = data.get("tags")
        category = data.get("category")
        status = data.get("status")
        audio_url = data.get("audio_url")
        audio_file = data.get("audio_file")
        context_text = data.get("context_text")
        context_translation = data.get("context_translation")

        updated = vocab_repo.update_item(
            vocab_id,
            notes=notes,
            tags=tags,
            category=category,
            status=status,
            audio_url=audio_url,
            audio_file=audio_file,
            context_text=context_text,
            context_translation=context_translation
        )
        if not updated:
            return jsonify({"error": "Không tìm thấy từ vựng để cập nhật"}), 404
        return jsonify(updated)

    @app.route("/api/vocab/<int:vocab_id>", methods=["DELETE"])
    def delete_vocab(vocab_id: int):
        success = vocab_repo.delete_vocab(vocab_id)
        if not success:
            return jsonify({"error": "Không tìm thấy từ vựng để xóa"}), 404
        return jsonify({"message": "Đã xóa từ vựng khỏi sổ tay", "id": vocab_id})

    # ==================== BATCH IMPORT VOCABULARY LIST ====================
    @app.route("/api/vocab/batch", methods=["POST"])
    def batch_import_vocab():
        """
        Takes a list of Japanese words (e.g. from a pasted text list),
        automatically looks up each word (reading, furigana, VN meaning, Kanji breakdown),
        and saves them into the notebook as Flashcards.
        """
        data = request.get_json(silent=True) or {}
        words_raw = data.get("words", [])
        text_block = data.get("text_block", "")
        default_tags = data.get("tags", "").strip()
        default_status = data.get("status", "learning")

        # Parse text block into words if provided
        if text_block and not words_raw:
            import re
            lines = [line.strip() for line in re.split(r'[\r\n,;]+', text_block) if line.strip()]
            words_raw = lines

        if not words_raw:
            return jsonify({"error": "Không có từ vựng nào để nhập"}), 400

        added_items = []
        for raw_word in words_raw:
            clean_word = raw_word.strip()
            if not clean_word:
                continue

            try:
                # Perform lookup
                lookup_res = aggregator.lookup(clean_word)
                results = lookup_res.get("results", [])

                if results:
                    # Pick the best match (exact word match or first item)
                    best_item = None
                    for r in results:
                        if r["word"] == clean_word or r["reading"] == clean_word:
                            best_item = r
                            break
                    if not best_item:
                        best_item = results[0]

                    payload = {
                        "word": best_item["word"],
                        "reading": best_item["reading"],
                        "furigana_json": best_item.get("furigana_json", []),
                        "parts_of_speech": best_item.get("parts_of_speech", []),
                        "senses_json": best_item.get("senses_json", []),
                        "vietnamese_meanings_json": best_item.get("vietnamese_meanings_json", []),
                        "kanji_data_json": best_item.get("kanji_data_json", []),
                        "jlpt_level": best_item.get("jlpt_level", ""),
                        "notes": data.get("notes", ""),
                        "tags": default_tags,
                        "status": default_status
                    }
                else:
                    # Fallback entry if word not in Jisho
                    payload = {
                        "word": clean_word,
                        "reading": clean_word,
                        "furigana_json": [{"ruby": clean_word, "rt": ""}],
                        "vietnamese_meanings_json": ["Chưa có nghĩa"],
                        "tags": default_tags,
                        "status": default_status
                    }

                saved = vocab_repo.save_or_update(payload)
                added_items.append(saved)
            except Exception as e:
                app.logger.warning(f"Batch import error for word '{clean_word}': {e}")

        return jsonify({
            "message": f"Đã lưu thành công {len(added_items)} từ vựng vào Flashcard!",
            "imported_count": len(added_items),
            "words": [item["word"] for item in added_items]
        }), 201

    # ==================== AUDIO UPLOAD ====================
    @app.route("/api/upload-audio", methods=["POST"])
    def upload_audio():
        """Upload custom audio file for pronunciation."""
        if "audio" not in request.files:
            return jsonify({"error": "Không tìm thấy tệp âm thanh (audio)"}), 400

        file = request.files["audio"]
        if not file.filename:
            return jsonify({"error": "Tên tệp không hợp lệ"}), 400

        ext = file.filename.rsplit(".", 1)[-1].lower() if "." in file.filename else ""
        if ext not in config.ALLOWED_AUDIO_EXTENSIONS:
            return jsonify({"error": f"Định dạng âm thanh không hợp lệ (hỗ trợ: {', '.join(config.ALLOWED_AUDIO_EXTENSIONS)})"}), 400

        import time
        import re
        safe_name = re.sub(r'[^a-zA-Z0-9_\.-]', '_', file.filename)
        unique_filename = f"audio_{int(time.time()*1000)}_{safe_name}"
        save_path = config.UPLOAD_DIR / unique_filename

        try:
            file.save(str(save_path))
            audio_url = f"/static/uploads/audio/{unique_filename}"
            return jsonify({
                "message": "Tải tệp âm thanh thành công!",
                "audio_url": audio_url,
                "audio_file": unique_filename
            })
        except Exception as e:
            app.logger.error(f"Error saving audio file: {e}")
            return jsonify({"error": "Lỗi khi lưu tệp âm thanh", "details": str(e)}), 500

    # ==================== TEXT & SENTENCE TRANSLATION ====================
    @app.route("/api/translate-text", methods=["POST"])
    def translate_passage():
        """Translates Japanese sentence/paragraph and extracts key Kanji/words for Flashcard study."""
        data = request.get_json(silent=True) or {}
        text = data.get("text", "").strip()
        if not text:
            return jsonify({"error": "Thiếu nội dung văn bản"}), 400

        try:
            from services.jisho_service import extract_kanji
            translated = aggregator.translation.translate_text(text, source_lang="ja", target_lang="vi")
            kanjis = extract_kanji(text)

            # Enrich found kanjis
            kanji_details = [aggregator.kanji.get_kanji_details(k) for k in kanjis[:12]]

            return jsonify({
                "original": text,
                "translation": translated,
                "kanji_list": kanji_details
            })
        except Exception as e:
            app.logger.error(f"Error translating passage: {e}")
            return jsonify({"error": "Lỗi khi dịch văn bản", "details": str(e)}), 500

    # ==================== FLASHCARD & STUDY ====================
    @app.route("/api/vocab/<int:vocab_id>/review", methods=["POST"])
    def review_vocab(vocab_id: int):
        data = request.get_json(silent=True) or {}
        result = data.get("result", "remembered")  # remembered | needs_review | mastered
        updated = vocab_repo.record_review(vocab_id, result=result)
        if not updated:
            return jsonify({"error": "Không tìm thấy từ vựng"}), 404
        return jsonify(updated)

    # ==================== STATS, TAGS & DATA EXPORT/IMPORT ====================
    @app.route("/api/tags", methods=["GET"])
    def get_tags():
        tags = vocab_repo.get_all_tags()
        return jsonify(tags)

    @app.route("/api/categories", methods=["GET"])
    def get_categories():
        cats = vocab_repo.get_all_categories()
        return jsonify(cats)

    # ==================== REAL-LIFE KAIWA CONVERSATIONS ====================
    @app.route("/api/kaiwa", methods=["GET"])
    def list_kaiwa():
        category = request.args.get("category")
        level = request.args.get("level")
        q = request.args.get("q")
        items = kaiwa_repo.list_kaiwa(category=category, level=level, q=q)
        return jsonify(items)

    @app.route("/api/kaiwa/<int:kaiwa_id>", methods=["GET"])
    def get_kaiwa(kaiwa_id: int):
        item = kaiwa_repo.get_by_id(kaiwa_id)
        if not item:
            return jsonify({"error": "Không tìm thấy đoạn hội thoại"}), 404
        return jsonify(item)

    @app.route("/api/kaiwa", methods=["POST"])
    def create_kaiwa():
        data = request.get_json(silent=True) or {}
        dialogue = data.get("dialogue_json") or data.get("dialogue")
        if not data.get("title") or not dialogue:
            return jsonify({"error": "Thiếu tiêu đề hoặc nội dung hội thoại"}), 400

        data["dialogue_json"] = dialogue
        if "vocabulary" in data and "vocabulary_json" not in data:
            data["vocabulary_json"] = data["vocabulary"]

        try:
            created = kaiwa_repo.create_kaiwa(data)
            return jsonify(created), 201
        except Exception as e:
            app.logger.error(f"Error creating kaiwa: {e}")
            return jsonify({"error": "Lỗi khi lưu hội thoại", "details": str(e)}), 500

    @app.route("/api/kaiwa/<int:kaiwa_id>/line", methods=["POST"])
    def add_kaiwa_line(kaiwa_id: int):
        data = request.get_json(silent=True) or {}
        text = data.get("text", "").strip()
        if not text:
            return jsonify({"error": "Nội dung câu nói không được để trống"}), 400

        # Auto-translate translation if not provided
        translation = data.get("translation", "").strip()
        if not translation:
            try:
                translation = aggregator.translation.translate_text(text, source_lang="ja", target_lang="vi")
            except Exception:
                translation = ""

        line_payload = {
            "speaker": data.get("speaker", "私 (Tôi)").strip(),
            "avatar": data.get("avatar", "🗣️").strip() or "🗣️",
            "text": text,
            "furigana": data.get("furigana", "").strip() or text,
            "translation": translation
        }

        updated = kaiwa_repo.add_dialogue_line(kaiwa_id, line_payload)
        if not updated:
            return jsonify({"error": "Không tìm thấy tình huống hội thoại"}), 404
        return jsonify(updated), 200

    @app.route("/api/kaiwa/<int:kaiwa_id>", methods=["DELETE"])
    def delete_kaiwa(kaiwa_id: int):
        success = kaiwa_repo.delete_kaiwa(kaiwa_id)
        if not success:
            return jsonify({"error": "Không tìm thấy đoạn hội thoại để xóa"}), 404
        return jsonify({"message": "Đã xóa đoạn hội thoại", "id": kaiwa_id})

    @app.route("/api/stats", methods=["GET"])
    def get_stats():
        stats = vocab_repo.get_statistics()
        return jsonify(stats)

    @app.route("/api/export", methods=["GET"])
    def export_data():
        records = vocab_repo.export_all()
        json_str = json.dumps(records, ensure_ascii=False, indent=2)
        return Response(
            json_str,
            mimetype="application/json",
            headers={"Content-Disposition": "attachment;filename=nihongo_vocab_export.json"}
        )

    @app.route("/api/import", methods=["POST"])
    def import_data():
        data = None
        if "file" in request.files:
            file = request.files["file"]
            try:
                data = json.load(file)
            except Exception as e:
                return jsonify({"error": "File JSON không hợp lệ", "details": str(e)}), 400
        else:
            data = request.get_json(silent=True)

        if not isinstance(data, list):
            return jsonify({"error": "Dữ liệu nhập phải là một danh sách các từ vựng"}), 400

        res = vocab_repo.import_records(data)
        return jsonify({
            "message": f"Nhập dữ liệu thành công! Đã thêm {res['imported']} từ mới, cập nhật {res['updated']} từ."
        })

    return app

if __name__ == "__main__":
    app = create_app()
    print(f"🚀 Japanese Vocabulary Notebook đang chạy tại: http://{config.HOST}:{config.PORT}")
    app.run(host=config.HOST, port=config.PORT, debug=config.DEBUG)
