import pytest
import tempfile
import json
from pathlib import Path
from app import create_app

@pytest.fixture
def client():
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmpdir:
        test_db = Path(tmpdir) / "test_api.db"
        app = create_app(test_db)
        app.config["TESTING"] = True
        with app.test_client() as client:
            yield client

def test_index_route(client):
    response = client.get("/")
    assert response.status_code == 200
    assert "Sổ tay từ vựng" in response.get_data(as_text=True)

def test_vocab_api_lifecycle(client):
    # 1. Initially empty list
    resp = client.get("/api/vocab")
    assert resp.status_code == 200
    assert resp.get_json() == []

    # 2. Add word
    word_payload = {
        "word": "桜",
        "reading": "さくら",
        "furigana_json": [{"ruby": "桜", "rt": "さくら"}],
        "parts_of_speech": "Noun",
        "vietnamese_meanings_json": ["Hoa anh đào"],
        "kanji_data_json": [{"kanji": "桜", "han_viet": "ANH"}],
        "jlpt_level": "N3",
        "notes": "Biểu tượng Nhật Bản",
        "tags": "N3, Thiên nhiên",
        "status": "learning"
    }
    create_resp = client.post("/api/vocab", json=word_payload)
    assert create_resp.status_code == 201
    created_data = create_resp.get_json()
    assert created_data["id"] is not None
    vocab_id = created_data["id"]

    # 3. Retrieve single word
    get_resp = client.get(f"/api/vocab/{vocab_id}")
    assert get_resp.status_code == 200
    assert get_resp.get_json()["word"] == "桜"

    # 4. Update word
    update_resp = client.put(f"/api/vocab/{vocab_id}", json={"notes": "Hoa đào nở vào mùa xuân", "status": "mastered"})
    assert update_resp.status_code == 200
    assert update_resp.get_json()["notes"] == "Hoa đào nở vào mùa xuân"
    assert update_resp.get_json()["status"] == "mastered"

    # 5. Review word
    review_resp = client.post(f"/api/vocab/{vocab_id}/review", json={"result": "remembered"})
    assert review_resp.status_code == 200
    assert review_resp.get_json()["review_count"] == 1

    # 6. Check stats
    stats_resp = client.get("/api/stats")
    assert stats_resp.status_code == 200
    stats = stats_resp.get_json()
    assert stats["total_words"] == 1
    assert stats["mastered_words"] == 1

    # 7. Check tags
    tags_resp = client.get("/api/tags")
    assert tags_resp.status_code == 200
    tags = tags_resp.get_json()
    assert "N3" in tags

    # 8. Export data
    export_resp = client.get("/api/export")
    assert export_resp.status_code == 200
    export_data = json.loads(export_resp.get_data(as_text=True))
    assert len(export_data) == 1
    assert export_data[0]["word"] == "桜"

    # 9. Import data
    new_records = [
        {
            "word": "猫",
            "reading": "ねこ",
            "furigana_json": [{"ruby": "猫", "rt": "ねこ"}],
            "vietnamese_meanings_json": ["Con mèo"],
            "status": "learning"
        }
    ]
    import_resp = client.post("/api/import", json=new_records)
    assert import_resp.status_code == 200
    assert "thành công" in import_resp.get_json()["message"]

    # Now total should be 2
    list_after_import = client.get("/api/vocab").get_json()
    assert len(list_after_import) == 2

    # 10. Delete word
    del_resp = client.delete(f"/api/vocab/{vocab_id}")
    assert del_resp.status_code == 200
    assert client.get(f"/api/vocab/{vocab_id}").status_code == 404

def test_batch_import_and_audio_api(client):
    # 1. Test Batch Import
    batch_payload = {
        "text_block": "友達\n時間\n生活",
        "tags": "Bài 1",
        "status": "learning"
    }
    resp = client.post("/api/vocab/batch", json=batch_payload)
    assert resp.status_code == 201
    data = resp.get_json()
    assert data["imported_count"] == 3
    assert "友達" in data["words"]
    assert "時間" in data["words"]

    # Check that they exist in /api/vocab
    vocab_list = client.get("/api/vocab").get_json()
    assert len(vocab_list) == 3

    # 2. Test Audio Upload
    import io
    fake_audio_content = b"ID3\x03\x00\x00\x00fake audio byte stream"
    file_data = {
        "audio": (io.BytesIO(fake_audio_content), "pronunciation.mp3")
    }
    upload_resp = client.post("/api/upload-audio", data=file_data, content_type="multipart/form-data")
    assert upload_resp.status_code == 200
    upload_json = upload_resp.get_json()
    assert "audio_url" in upload_json
    assert "/static/uploads/audio/" in upload_json["audio_url"]

    # 3. Test Text Translation
    trans_resp = client.post("/api/translate-text", json={"text": "こんにちは世界"})
    assert trans_resp.status_code == 200
    trans_data = trans_resp.get_json()
    assert "translation" in trans_data
    assert trans_data["original"] == "こんにちは世界"

def test_categories_and_kaiwa_api(client):
    # 1. Test Categories
    cat_resp = client.get("/api/categories")
    assert cat_resp.status_code == 200
    cats = cat_resp.get_json()
    assert "Ẩm thực & Nhà hàng" in cats
    assert "Giao tiếp hàng ngày" in cats

    # 2. Test Kaiwa List (seeded)
    kaiwa_resp = client.get("/api/kaiwa")
    assert kaiwa_resp.status_code == 200
    kaiwas = kaiwa_resp.get_json()
    assert len(kaiwas) >= 5

    # Filter kaiwa by category
    filter_resp = client.get("/api/kaiwa", query_string={"category": "Ẩm thực & Nhà hàng"})
    assert filter_resp.status_code == 200
    filtered = filter_resp.get_json()
    assert len(filtered) >= 1
    assert any("Ramen" in item["title"] for item in filtered)

    # 3. Create custom Kaiwa scenario
    new_kaiwa = {
        "title": "Hỏi đường tới Tokyo Tower",
        "category": "Du lịch & Đi lại",
        "level": "N5",
        "description": "Hỏi đường đi dạo",
        "dialogue": [
            {"speaker": "A", "avatar": "🧑", "text": "東京タワーはどこですか？", "furigana": "東京タワー(とうきょうたわー)はどこですか？", "translation": "Tháp Tokyo ở đâu vậy?"}
        ],
        "vocabulary": [
            {"word": "東京タワー", "reading": "とうきょうたわー", "meaning": "Tháp Tokyo"}
        ]
    }
    create_k_resp = client.post("/api/kaiwa", json=new_kaiwa)
    assert create_k_resp.status_code == 201
    created_item = create_k_resp.get_json()
    assert created_item["id"] is not None

    # 4. Test appending sentence line to Kaiwa
    line_payload = {
        "speaker": "B (Người đi đường)",
        "avatar": "👮‍♂️",
        "text": "あそこを右に曲がってください。",
        "translation": "Hãy rẽ phải ở đằng kia nhé."
    }
    line_resp = client.post(f"/api/kaiwa/{created_item['id']}/line", json=line_payload)
    assert line_resp.status_code == 200
    updated_k = line_resp.get_json()
    assert len(updated_k["dialogue_json"]) == 2
    assert updated_k["dialogue_json"][1]["speaker"] == "B (Người đi đường)"

    # Delete kaiwa
    del_k_resp = client.delete(f"/api/kaiwa/{created_item['id']}")
    assert del_k_resp.status_code == 200
