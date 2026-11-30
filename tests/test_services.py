import pytest
import tempfile
from pathlib import Path
from services.jisho_service import extract_kanji, build_furigana_ruby, JishoService
from services.kanji_service import KanjiService, HAN_VIET_DICT
from services.translation_service import TranslationService
from services.db import init_db, VocabRepository, CacheRepository

def test_extract_kanji():
    assert extract_kanji("勉強") == ["勉", "強"]
    assert extract_kanji("食べる") == ["食"]
    assert extract_kanji("すし") == []
    assert extract_kanji("日曜日") == ["日", "曜"]  # Deduplicated unique in order

def test_build_furigana_ruby():
    # Kanji stem with okurigana
    res1 = build_furigana_ruby("食べる", "たべる")
    assert len(res1) == 2
    assert res1[0] == {"ruby": "食", "rt": "た"}
    assert res1[1] == {"ruby": "べる", "rt": ""}

    # Pure Kanji word
    res2 = build_furigana_ruby("勉強", "べんきょう")
    assert res2 == [{"ruby": "勉強", "rt": "べんきょう"}]

    # Pure kana word
    res3 = build_furigana_ruby("すし", "すし")
    assert res3 == [{"ruby": "すし", "rt": ""}]

def test_kanji_service_han_viet():
    service = KanjiService(CacheRepository())
    res_mian = service.get_kanji_details("勉")
    assert res_mian["kanji"] == "勉"
    assert res_mian["han_viet"] == "MIỄN"

    res_cuong = service.get_kanji_details("強")
    assert res_cuong["kanji"] == "強"
    assert res_cuong["han_viet"] == "CƯỜNG"

def test_translation_resilience():
    # Test fallback mechanism when network APIs are unreachable
    service = TranslationService(CacheRepository())
    result = service.translate_text("to study", source_lang="en", target_lang="vi")
    # Should either return translated text or graceful fallback without crashing
    assert result is not None
    assert len(result) > 0

def test_vocab_repository_crud():
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmpdir:
        test_db = Path(tmpdir) / "test_vocab.db"
        init_db(test_db)
        repo = VocabRepository(test_db)

        # 1. Save new word
        word_data = {
            "word": "約束",
            "reading": "やくそく",
            "furigana_json": [{"ruby": "約束", "rt": "やくそく"}],
            "parts_of_speech": ["Noun"],
            "vietnamese_meanings_json": ["Lời hứa", "Hẹn ước"],
            "kanji_data_json": [{"kanji": "約", "han_viet": "ƯỚC"}, {"kanji": "束", "han_viet": "THÚC"}],
            "jlpt_level": "N4",
            "notes": "Quan trọng",
            "tags": "N4, Giao tiếp",
            "status": "learning"
        }

        saved = repo.save_or_update(word_data)
        assert saved is not None
        assert saved["id"] is not None
        assert saved["word"] == "約束"
        assert saved["reading"] == "やくそく"
        assert saved["vietnamese_meanings_json"] == ["Lời hứa", "Hẹn ước"]

        # 2. Query word by ID and text
        item_by_id = repo.get_by_id(saved["id"])
        assert item_by_id["word"] == "約束"

        item_by_word = repo.get_by_word("約束")
        assert item_by_word["id"] == saved["id"]

        # 3. List with search filter
        list_match = repo.list_vocab(q="hẹn")
        assert len(list_match) == 1
        assert list_match[0]["word"] == "約束"

        # 4. Update notes & status
        updated = repo.update_item(saved["id"], notes="Ghi chú mới", status="mastered")
        assert updated["notes"] == "Ghi chú mới"
        assert updated["status"] == "mastered"

        # 5. Record review
        reviewed = repo.record_review(saved["id"], result="remembered")
        assert reviewed["review_count"] == 1

        # 6. Tags and statistics
        tags = repo.get_all_tags()
        assert "N4" in tags
        assert "Giao tiếp" in tags

        stats = repo.get_statistics()
        assert stats["total_words"] == 1
        assert stats["mastered_words"] == 1

        # 7. Export and Import
        exported = repo.export_all()
        assert len(exported) == 1

        # 8. Delete
        del_res = repo.delete_vocab(saved["id"])
        assert del_res is True
        assert repo.get_by_id(saved["id"]) is None
