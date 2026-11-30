import sqlite3
import json
from datetime import datetime
from typing import Optional, List, Dict, Any
from pathlib import Path
import config

def get_db_connection(db_path: Optional[Path] = None) -> sqlite3.Connection:
    path = db_path or config.DB_PATH
    conn = sqlite3.connect(str(path))
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn

def seed_default_kaiwa(conn: sqlite3.Connection):
    """Seeds rich, realistic everyday Japanese conversation dialogues."""
    sample_dialogues = [
        {
            "title": "Tại quán Ramen: Gọi món & Xin nước lọc",
            "category": "Ẩm thực & Nhà hàng",
            "level": "N5",
            "description": "Tình huống bước vào quán mì Ramen Nhật Bản, chọn chỗ ngồi, gọi món gợi ý và tính tiền.",
            "dialogue": [
                {"speaker": "店員 (Nhân viên)", "avatar": "👨‍🍳", "text": "いらっしゃいませ！何名様ですか？", "furigana": "何名様(なんめいさま)", "translation": "Kính chào quý khách! Quý khách đi mấy người ạ?"},
                {"speaker": "客 (Khách)", "avatar": "🙋‍♂️", "text": "一人です。カウンター席でいいですか？", "furigana": "一人(ひとり)です。カウンター席(せき)でいいですか？", "translation": "Một người ạ. Tôi ngồi ghế quầy bar được không?"},
                {"speaker": "店員 (Nhân viên)", "avatar": "👨‍🍳", "text": "はい、どうぞ！ご注文はお決まりですか？", "furigana": "ご注文(ちゅうもん)はお決(き)まりですか？", "translation": "Vâng, xin mời! Quý khách đã chọn được món chưa ạ?"},
                {"speaker": "客 (Khách)", "avatar": "🙋‍♂️", "text": "おすすめの醤油ラーメンを一つと、お水をください。", "furigana": "おすすめの醤油(しょうゆ)ラーメンを一(ひと)つと、お水(みず)をください。", "translation": "Cho tôi một bát mì Shoyu Ramen đặc biệt và cho tôi xin cốc nước lọc."},
                {"speaker": "店員 (Nhân viên)", "avatar": "👨‍🍳", "text": "かしこまりました。少々お待ちください。", "furigana": "かしこまりました。少々(しょうしょう)お待(ま)ちください。", "translation": "Tôi hiểu rồi ạ. Xin quý khách vui lòng đợi một chút."},
                {"speaker": "客 (Khách)", "avatar": "🙋‍♂️", "text": "ごちそうさまでした！お会計をお願いします。", "furigana": "ごちそうさまでした！お会計(かいけい)をお願(ねが)いします。", "translation": "Cảm ơn vì bữa ăn ngon! Làm ơn tính tiền giúp tôi."}
            ],
            "vocabulary": [
                {"word": "何名様", "reading": "なんめいさま", "meaning": "mấy vị khách"},
                {"word": "席", "reading": "せき", "meaning": "chỗ ngồi, ghế"},
                {"word": "注文", "reading": "ちゅうもん", "meaning": "gọi món, đặt hàng"},
                {"word": "おすすめ", "reading": "おすすめ", "meaning": "món gợi ý, tiến cử"},
                {"word": "お会計", "reading": "おかいけい", "meaning": "tính tiền, thanh toán"}
            ]
        },
        {
            "title": "Tại cửa hàng tiện lợi Konbini: Mua cơm hộp & Thanh toán",
            "category": "Mua sắm & Konbini",
            "level": "N5",
            "description": "Giao tiếp chuẩn xác khi mua đồ ăn, yêu cầu hâm nóng bento và quẹt thẻ tại Konbini Nhật Bản.",
            "dialogue": [
                {"speaker": "店員 (Nhân viên)", "avatar": "🏪", "text": "いらっしゃいませ。お弁当、温めますか？", "furigana": "お弁当(べんとう)、温(あたた)めますか？", "translation": "Kính chào quý khách. Cơm hộp này có cần hâm nóng không ạ?"},
                {"speaker": "客 (Khách)", "avatar": "🙋‍♀️", "text": "はい、お願いします。", "furigana": "はい、お願(ねが)いします。", "translation": "Vâng, làm ơn hâm nóng giúp tôi."},
                {"speaker": "店員 (Nhân viên)", "avatar": "🏪", "text": "お箸はおつけしますか？", "furigana": "お箸(はし)はおつけしますか？", "translation": "Quý khách có lấy đũa không ạ?"},
                {"speaker": "客 (Khách)", "avatar": "🙋‍♀️", "text": "一膳お願いします。あと、レジ袋も一枚ください。", "furigana": "一膳(いちぜん)お願(ねが)いします。あと、レジ袋(ぶくろ)も一枚(いちまい)ください。", "translation": "Cho tôi xin 1 đôi đũa. Và cho tôi 1 túi nilon nữa ạ."},
                {"speaker": "店員 (Nhân viên)", "avatar": "🏪", "text": "合計で780円になります。お支払いはどうされますか？", "furigana": "合計(ごうけい)で780円(えん)になります。お支払(しはら)いはどうされますか？", "translation": "Tổng cộng là 780 yên. Quý khách thanh toán bằng phương thức nào ạ?"},
                {"speaker": "客 (Khách)", "avatar": "🙋‍♀️", "text": "Suicaでお願いします。", "furigana": "Suicaでお願(ねが)いします。", "translation": "Tôi thanh toán bằng thẻ Suica ạ."}
            ],
            "vocabulary": [
                {"word": "弁当", "reading": "べんとう", "meaning": "cơm hộp"},
                {"word": "温める", "reading": "あたためる", "meaning": "hâm nóng"},
                {"word": "箸", "reading": "はし", "meaning": "đũa ăn"},
                {"word": "レジ袋", "reading": "レジぶくろ", "meaning": "túi nilon đựng hàng"},
                {"word": "合計", "reading": "ごうけい", "meaning": "tổng cộng"},
                {"word": "支払い", "reading": "しはらい", "meaning": "thanh toán"}
            ]
        },
        {
            "title": "Tại nhà ga: Hỏi cách đi tàu & Đổi tuyến",
            "category": "Du lịch & Đi lại",
            "level": "N4",
            "description": "Cách hỏi nhân viên nhà ga khi cần tìm đúng tuyến xe điện và thời gian di chuyển.",
            "dialogue": [
                {"speaker": "旅行者 (Du khách)", "avatar": "🧳", "text": "すみません、新宿駅へ行きたいんですが、何番線に乗ればいいですか？", "furigana": "新宿駅(しんじゅくえき)へ行(い)きたいんですが、何番線(なんばんせん)に乗(の)ればいいですか？", "translation": "Xin lỗi, tôi muốn đi ga Shinjuku thì nên lên tàu ở đường ray số mấy ạ?"},
                {"speaker": "駅員 (Nhân viên ga)", "avatar": "👮‍♂️", "text": "2番線の山手線内回りに乗ってください。", "furigana": "2番線(ばんせん)の山手線(やまのてせん)内回(うちまわ)りに乗(の)ってください。", "translation": "Xin mời bạn lên đường ray số 2, tuyến Yamanote chạy vòng trong."},
                {"speaker": "旅行者 (Du khách)", "avatar": "🧳", "text": "ここから新宿まで何分くらいかかりますか？", "furigana": "ここから新宿(しんじゅく)まで何分(なんぷん)くらいかかりますか？", "translation": "Từ đây đến Shinjuku mất khoảng bao nhiêu phút ạ?"},
                {"speaker": "駅員 (Nhân viên ga)", "avatar": "👮‍♂️", "text": "だいたい15分くらいで着きますよ。直通で行けます。", "furigana": "だいたい15分(ふん)くらいで着(つ)きますよ。直通(ちょくつう)で行(い)けます。", "translation": "Khoảng tầm 15 phút là đến nơi nhé. Tàu đi thẳng luôn không cần đổi."},
                {"speaker": "旅行者 (Du khách)", "avatar": "🧳", "text": "助かりました。どうもありがとうございます！", "furigana": "助(たす)かりました。どうもありがとうございます！", "translation": "May quá. Cảm ơn bạn rất nhiều!"}
            ],
            "vocabulary": [
                {"word": "何番線", "reading": "なんばんせん", "meaning": "đường ray số mấy"},
                {"word": "乗る", "reading": "のる", "meaning": "lên xe, đi tàu"},
                {"word": "山手線", "reading": "やまのてせん", "meaning": "tuyến tàu Yamanote"},
                {"word": "直通", "reading": "ちょくつう", "meaning": "đi thẳng, không đổi tuyến"},
                {"word": "着く", "reading": "つく", "meaning": "đến nơi, tới nơi"}
            ]
        },
        {
            "title": "Giao tiếp công sở: Chào hỏi ngày đầu đi làm",
            "category": "Công việc & Công sở",
            "level": "N4",
            "description": "Tình huống nhân viên mới ra mắt phòng ban và nhận lời hướng dẫn từ tiền bối.",
            "dialogue": [
                {"speaker": "新人 (Nhân viên mới)", "avatar": "💼", "text": "おはようございます！今日から配属になりましたグエンと申します。", "furigana": "今日(きょう)から配属(はいぞく)になりましたグエンと申(もう)します。", "translation": "Chào buổi sáng! Tôi là Nguyen, từ hôm nay được phân công về phòng mình ạ."},
                {"speaker": "先輩 (Tiền bối)", "avatar": "👩‍💼", "text": "グエンさん、ようこそ！分からないことがあったらいつでも遠慮なく聞いてね。", "furigana": "分(わ)からないことがあったらいつでも遠慮(えんりょ)なく聞(き)いてね。", "translation": "Chào mừng em! Nếu có điều gì chưa hiểu cứ tự nhiên hỏi chị bất cứ lúc nào nhé."},
                {"speaker": "新人 (Nhân viên mới)", "avatar": "💼", "text": "はい！一生懸命頑張りますので、ご指導よろしくお願いします。", "furigana": "一生懸命(いっしょうけんめい)頑張(がんば)りますので、ご指導(しどう)よろしくお願(ねが)いします。", "translation": "Vâng! Em sẽ cố gắng hết mình, xin được chị chỉ bảo giúp đỡ ạ."},
                {"speaker": "先輩 (Tiền bối)", "avatar": "👩‍💼", "text": "まずは社内の設備とチームのメンバーを紹介するね。", "furigana": "まずは社内(しゃない)の設備(せつび)とチームのメンバーを紹介(しょうかい)するね。", "translation": "Trước tiên chị sẽ giới thiệu trang thiết bị trong công ty và các thành viên trong đội nhé."}
            ],
            "vocabulary": [
                {"word": "配属", "reading": "はいぞく", "meaning": "phân công về đơn vị/phòng ban"},
                {"word": "遠慮", "reading": "えんりょ", "meaning": "ngại ngùng, e dè"},
                {"word": "一生懸命", "reading": "いっしょうけんめい", "meaning": "hết mình, chăm chỉ"},
                {"word": "指導", "reading": "しどう", "meaning": "chỉ bảo, hướng dẫn"},
                {"word": "紹介", "reading": "しょうかい", "meaning": "giới thiệu"}
            ]
        },
        {
            "title": "Tại phòng khám (Naika): Trình bày triệu chứng bệnh",
            "category": "Y tế & Sức khỏe",
            "level": "N4",
            "description": "Cách trình bày tình trạng sốt, ho, đau họng và nghe bác sĩ dặn dò uống thuốc.",
            "dialogue": [
                {"speaker": "医師 (Bác sĩ)", "avatar": "🩺", "text": "今日はどうされましたか？", "furigana": "今日(きょう)はどうされましたか？", "translation": "Hôm nay bạn thấy trong người thế nào ạ?"},
                {"speaker": "患者 (Bệnh nhân)", "avatar": "🤒", "text": "昨日から熱があって、喉もすごく痛いんです。", "furigana": "昨日(きのう)から熱(ねつ)があって、喉(のど)もすごく痛(いた)いんです。", "translation": "Từ hôm qua tôi bị sốt và cổ họng cũng rất đau ạ."},
                {"speaker": "医師 (Bác sĩ)", "avatar": "🩺", "text": "熱は何度ありますか？咳や鼻水は出ますか？", "furigana": "熱(ねつ)は何(なん)度(ど)ありますか？咳(せき)や鼻水(はなみず)は出(で)ますか？", "translation": "Sốt bao nhiêu độ vậy bạn? Có bị ho hay chảy nước mũi không?"},
                {"speaker": "患者 (Bệnh nhân)", "avatar": "🤒", "text": "今朝測ったら38度5分でした。咳も少し出ます。", "furigana": "今朝(けさ)測(はか)ったら38度(ど)5分(ぶ)でした。咳(せき)も少(すこ)し出(で)ます。", "translation": "Sáng nay đo là 38 độ 5 ạ. Cũng có hơi ho một chút."},
                {"speaker": "医師 (Bác sĩ)", "avatar": "🩺", "text": "風邪ですね。3日分の解熱剤と抗生剤を出しておきます。暖かくして安静にしてください。", "furigana": "風邪(かぜ)ですね。3日分(みっかぶん)の解熱剤(げねつざい)を出(だ)しておきます。暖(あたた)かくして安静(あんせい)にしてください。", "translation": "Bị cảm rồi nhé. Tôi sẽ kê thuốc hạ sốt uống trong 3 ngày. Bạn nhớ giữ ấm và nghỉ ngơi yên tĩnh nhé."}
            ],
            "vocabulary": [
                {"word": "熱", "reading": "ねつ", "meaning": "sốt, nhiệt độ"},
                {"word": "喉", "reading": "のど", "meaning": "cổ họng"},
                {"word": "咳", "reading": "せき", "meaning": "ho"},
                {"word": "風邪", "reading": "かぜ", "meaning": "cảm cúm"},
                {"word": "安静", "reading": "あんせい", "meaning": "nghỉ ngơi yên tĩnh"}
            ]
        },
        {
            "title": "Hẹn bạn bè đi cà phê cuối tuần",
            "category": "Giao tiếp hàng ngày",
            "level": "N5",
            "description": "Rủ bạn bè đi chơi, hẹn giờ giấc và địa điểm gặp mặt một cách tự nhiên.",
            "dialogue": [
                {"speaker": "友達A (Bạn A)", "avatar": "👩", "text": "今週の土曜日、何か予定ある？", "furigana": "今週(こんしゅう)の土曜日(どようび)、何(なに)か予定(よてい)ある？", "translation": "Thứ Bảy tuần này cậu có kế hoạch gì chưa?"},
                {"speaker": "友達B (Bạn B)", "avatar": "🧑", "text": "ううん、特に何もないよ。どうしたの？", "furigana": "ううん、特(とく)に何(なに)もないよ。どうしたの？", "translation": "Chưa, chẳng có việc gì đặc biệt cả. Sao thế cậu?"},
                {"speaker": "友達A (Bạn A)", "avatar": "👩", "text": "駅前に新しくできたカフェに行ってみない？ケーキがすごく美味しいらしいよ！", "furigana": "駅前(えきまえ)に新(あたら)しくできたカフェに行(い)ってみない？ケーキがすごく美味(おい)しいらしいよ！", "translation": "Cậu có muốn đi thử quán cà phê mới mở trước ga không? Nghe nói bánh ngọt ở đó ngon lắm!"},
                {"speaker": "友達B (Bạn B)", "avatar": "🧑", "text": "いいね！行こう！何時にどこで待ち合わせする？", "furigana": "いいね！行(い)こう！何時(なんじ)にどこで待(ま)ち合(あ)わせする？", "translation": "Hay quá! Đi luôn! Mấy giờ và gặp nhau ở đâu đây?"},
                {"speaker": "友達A (Bạn A)", "avatar": "👩", "text": "午後2時に駅の東口改札前でどう？", "furigana": "午後(ごご)2時(じ)に駅(えき)の東口(ひがしぐち)改札前(かいさつまえ)でどう？", "translation": "2 giờ chiều trước cổng soát vé cửa Đông ga được không?"},
                {"speaker": "友達B (Bạn B)", "avatar": "🧑", "text": "オッケー！じゃあ土曜日ね、楽しみ！", "furigana": "オッケー！じゃあ土曜日(どようび)ね、楽(たの)しみ！", "translation": "Ok chốt! Vậy hẹn thứ Bảy nhé, mong chờ ghê!"}
            ],
            "vocabulary": [
                {"word": "予定", "reading": "よてい", "meaning": "kế hoạch, dự định"},
                {"word": "特に", "reading": "とくに", "meaning": "đặc biệt"},
                {"word": "待ち合わせ", "reading": "まちあわせ", "meaning": "hẹn gặp, điểm hẹn"},
                {"word": "改札", "reading": "かいさつ", "meaning": "cổng soát vé"},
                {"word": "楽しみ", "reading": "たのしみ", "meaning": "háo hức, mong chờ"}
            ]
        }
    ]

    for item in sample_dialogues:
        conn.execute("""
            INSERT INTO kaiwa (title, category, level, description, dialogue_json, vocabulary_json)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (
            item["title"],
            item["category"],
            item["level"],
            item["description"],
            json.dumps(item["dialogue"], ensure_ascii=False),
            json.dumps(item["vocabulary"], ensure_ascii=False)
        ))

def init_db(db_path: Optional[Path] = None):
    """Initializes tables for vocabulary, kaiwa, and API cache."""
    conn = get_db_connection(db_path)
    try:
        with conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS vocab (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    word TEXT NOT NULL UNIQUE,
                    reading TEXT NOT NULL,
                    furigana_json TEXT,
                    parts_of_speech TEXT,
                    senses_json TEXT,
                    vietnamese_meanings_json TEXT,
                    kanji_data_json TEXT,
                    jlpt_level TEXT,
                    category TEXT DEFAULT 'Giao tiếp hàng ngày',
                    notes TEXT,
                    tags TEXT,
                    status TEXT DEFAULT 'learning',
                    review_count INTEGER DEFAULT 0,
                    last_reviewed_at TIMESTAMP,
                    audio_url TEXT,
                    audio_file TEXT,
                    context_text TEXT,
                    context_translation TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)

            # Migration: Ensure new columns exist in existing database
            cursor = conn.cursor()
            cursor.execute("PRAGMA table_info(vocab)")
            existing_cols = {row[1] for row in cursor.fetchall()}
            new_cols = [
                ("audio_url", "TEXT"),
                ("audio_file", "TEXT"),
                ("context_text", "TEXT"),
                ("context_translation", "TEXT"),
                ("category", "TEXT DEFAULT 'Giao tiếp hàng ngày'")
            ]
            for col_name, col_type in new_cols:
                if col_name not in existing_cols:
                    try:
                        conn.execute(f"ALTER TABLE vocab ADD COLUMN {col_name} {col_type}")
                    except Exception:
                        pass

            conn.execute("""
                CREATE TABLE IF NOT EXISTS kaiwa (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    title TEXT NOT NULL,
                    category TEXT NOT NULL,
                    level TEXT DEFAULT 'N4',
                    description TEXT,
                    dialogue_json TEXT NOT NULL,
                    vocabulary_json TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            conn.execute("CREATE INDEX IF NOT EXISTS idx_kaiwa_category ON kaiwa(category)")

            conn.execute("""
                CREATE TABLE IF NOT EXISTS api_cache (
                    cache_key TEXT PRIMARY KEY,
                    response_json TEXT NOT NULL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)

            conn.execute("CREATE INDEX IF NOT EXISTS idx_vocab_status ON vocab(status)")
            conn.execute("CREATE INDEX IF NOT EXISTS idx_vocab_created_at ON vocab(created_at)")
            conn.execute("CREATE INDEX IF NOT EXISTS idx_vocab_category ON vocab(category)")

            # Pre-seed realistic Kaiwa scenarios if empty
            cursor.execute("SELECT COUNT(*) as count FROM kaiwa")
            if cursor.fetchone()[0] == 0:
                seed_default_kaiwa(conn)
    finally:
        conn.close()

class VocabRepository:
    def __init__(self, db_path: Optional[Path] = None):
        self.db_path = db_path
        init_db(self.db_path)

    def _conn(self) -> sqlite3.Connection:
        return get_db_connection(self.db_path)

    def _row_to_dict(self, row: sqlite3.Row) -> Dict[str, Any]:
        data = dict(row)
        for key in ['furigana_json', 'senses_json', 'vietnamese_meanings_json', 'kanji_data_json']:
            if data.get(key):
                try:
                    data[key] = json.loads(data[key])
                except Exception:
                    data[key] = []
            else:
                data[key] = []
        return data

    def save_or_update(self, item: Dict[str, Any]) -> Dict[str, Any]:
        """Saves a new word or updates an existing one."""
        word = item['word'].strip()
        reading = item.get('reading', '').strip()
        furigana_json = json.dumps(item.get('furigana_json', []), ensure_ascii=False)
        parts_of_speech = item.get('parts_of_speech', '')
        if isinstance(parts_of_speech, list):
            parts_of_speech = ", ".join(parts_of_speech)
        senses_json = json.dumps(item.get('senses_json', []), ensure_ascii=False)
        vietnamese_meanings_json = json.dumps(item.get('vietnamese_meanings_json', []), ensure_ascii=False)
        kanji_data_json = json.dumps(item.get('kanji_data_json', []), ensure_ascii=False)
        jlpt_level = item.get('jlpt_level', '')
        notes = item.get('notes', '')
        tags = item.get('tags', '')
        status = item.get('status', 'learning')
        category = item.get('category', 'Giao tiếp hàng ngày')
        audio_url = item.get('audio_url', '')
        audio_file = item.get('audio_file', '')
        context_text = item.get('context_text', '')
        context_translation = item.get('context_translation', '')

        conn = self._conn()
        try:
            with conn:
                cursor = conn.cursor()
                cursor.execute("""
                    SELECT id, review_count, last_reviewed_at, notes, tags,
                           category, audio_url, audio_file, context_text, context_translation
                    FROM vocab WHERE word = ?
                """, (word,))
                existing = cursor.fetchone()

                if existing:
                    vocab_id = existing['id']
                    final_notes = notes if notes != '' else existing['notes']
                    final_tags = tags if tags != '' else existing['tags']
                    final_category = category if category != '' else (existing['category'] or 'Giao tiếp hàng ngày')
                    final_audio_url = audio_url if audio_url != '' else (existing['audio_url'] or '')
                    final_audio_file = audio_file if audio_file != '' else (existing['audio_file'] or '')
                    final_ctx_text = context_text if context_text != '' else (existing['context_text'] or '')
                    final_ctx_trans = context_translation if context_translation != '' else (existing['context_translation'] or '')

                    cursor.execute("""
                        UPDATE vocab
                        SET reading = ?, furigana_json = ?, parts_of_speech = ?,
                            senses_json = ?, vietnamese_meanings_json = ?, kanji_data_json = ?,
                            jlpt_level = ?, notes = ?, tags = ?, status = ?, category = ?,
                            audio_url = ?, audio_file = ?, context_text = ?, context_translation = ?,
                            updated_at = CURRENT_TIMESTAMP
                        WHERE id = ?
                    """, (
                        reading, furigana_json, parts_of_speech, senses_json,
                        vietnamese_meanings_json, kanji_data_json, jlpt_level,
                        final_notes, final_tags, status, final_category,
                        final_audio_url, final_audio_file, final_ctx_text, final_ctx_trans,
                        vocab_id
                    ))
                else:
                    cursor.execute("""
                        INSERT INTO vocab (
                            word, reading, furigana_json, parts_of_speech,
                            senses_json, vietnamese_meanings_json, kanji_data_json,
                            jlpt_level, notes, tags, status, category,
                            audio_url, audio_file, context_text, context_translation
                        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """, (
                        word, reading, furigana_json, parts_of_speech,
                        senses_json, vietnamese_meanings_json, kanji_data_json,
                        jlpt_level, notes, tags, status, category,
                        audio_url, audio_file, context_text, context_translation
                    ))
                    vocab_id = cursor.lastrowid
        finally:
            conn.close()

        return self.get_by_id(vocab_id)

    def get_by_id(self, vocab_id: int) -> Optional[Dict[str, Any]]:
        conn = self._conn()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM vocab WHERE id = ?", (vocab_id,))
        row = cursor.fetchone()
        conn.close()
        return self._row_to_dict(row) if row else None

    def get_by_word(self, word: str) -> Optional[Dict[str, Any]]:
        conn = self._conn()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM vocab WHERE word = ?", (word.strip(),))
        row = cursor.fetchone()
        conn.close()
        return self._row_to_dict(row) if row else None

    def list_vocab(
        self,
        q: Optional[str] = None,
        tag: Optional[str] = None,
        category: Optional[str] = None,
        status: Optional[str] = None,
        sort_by: str = 'created_at',
        order: str = 'DESC'
    ) -> List[Dict[str, Any]]:
        conn = self._conn()
        cursor = conn.cursor()

        valid_sort_cols = {'created_at', 'word', 'reading', 'review_count', 'updated_at'}
        sort_col = sort_by if sort_by in valid_sort_cols else 'created_at'
        sort_order = 'ASC' if order.upper() == 'ASC' else 'DESC'

        conditions = []
        params = []

        if q:
            term = f"%{q.strip()}%"
            conditions.append("(word LIKE ? OR reading LIKE ? OR vietnamese_meanings_json LIKE ? OR notes LIKE ? OR context_text LIKE ? OR context_translation LIKE ?)")
            params.extend([term, term, term, term, term, term])

        if tag:
            conditions.append("tags LIKE ?")
            params.append(f"%{tag.strip()}%")

        if category:
            conditions.append("category = ?")
            params.append(category.strip())

        if status and status in ('learning', 'mastered'):
            conditions.append("status = ?")
            params.append(status)

        query = "SELECT * FROM vocab"
        if conditions:
            query += " WHERE " + " AND ".join(conditions)
        query += f" ORDER BY {sort_col} {sort_order}"

        cursor.execute(query, params)
        rows = cursor.fetchall()
        conn.close()
        return [self._row_to_dict(r) for r in rows]

    def update_item(
        self,
        vocab_id: int,
        notes: Optional[str] = None,
        tags: Optional[str] = None,
        category: Optional[str] = None,
        status: Optional[str] = None,
        audio_url: Optional[str] = None,
        audio_file: Optional[str] = None,
        context_text: Optional[str] = None,
        context_translation: Optional[str] = None
    ) -> Optional[Dict[str, Any]]:
        conn = self._conn()
        with conn:
            cursor = conn.cursor()
            updates = []
            params = []
            if notes is not None:
                updates.append("notes = ?")
                params.append(notes)
            if tags is not None:
                updates.append("tags = ?")
                params.append(tags)
            if category is not None:
                updates.append("category = ?")
                params.append(category)
            if status is not None and status in ('learning', 'mastered'):
                updates.append("status = ?")
                params.append(status)
            if audio_url is not None:
                updates.append("audio_url = ?")
                params.append(audio_url)
            if audio_file is not None:
                updates.append("audio_file = ?")
                params.append(audio_file)
            if context_text is not None:
                updates.append("context_text = ?")
                params.append(context_text)
            if context_translation is not None:
                updates.append("context_translation = ?")
                params.append(context_translation)

            if updates:
                updates.append("updated_at = CURRENT_TIMESTAMP")
                params.append(vocab_id)
                query = f"UPDATE vocab SET {', '.join(updates)} WHERE id = ?"
                cursor.execute(query, params)
        conn.close()
        return self.get_by_id(vocab_id)

    def record_review(self, vocab_id: int, result: str = 'remembered') -> Optional[Dict[str, Any]]:
        conn = self._conn()
        with conn:
            cursor = conn.cursor()
            # If remembered, increment count and optionally promote to mastered if reached 3+
            cursor.execute("SELECT review_count, status FROM vocab WHERE id = ?", (vocab_id,))
            row = cursor.fetchone()
            if not row:
                conn.close()
                return None

            new_count = row['review_count'] + 1
            new_status = row['status']
            if result == 'mastered' or (result == 'remembered' and new_count >= 3):
                new_status = 'mastered'
            elif result == 'needs_review':
                new_status = 'learning'

            cursor.execute("""
                UPDATE vocab
                SET review_count = ?, status = ?, last_reviewed_at = CURRENT_TIMESTAMP, updated_at = CURRENT_TIMESTAMP
                WHERE id = ?
            """, (new_count, new_status, vocab_id))
        conn.close()
        return self.get_by_id(vocab_id)

    def delete_vocab(self, vocab_id: int) -> bool:
        conn = self._conn()
        with conn:
            cursor = conn.cursor()
            cursor.execute("DELETE FROM vocab WHERE id = ?", (vocab_id,))
            deleted = cursor.rowcount > 0
        conn.close()
        return deleted

    def get_all_tags(self) -> List[str]:
        conn = self._conn()
        cursor = conn.cursor()
        cursor.execute("SELECT tags FROM vocab WHERE tags IS NOT NULL AND tags != ''")
        rows = cursor.fetchall()
        conn.close()

        tag_set = set()
        for r in rows:
            for t in r['tags'].split(','):
                cleaned = t.strip()
                if cleaned:
                    tag_set.add(cleaned)
        return sorted(list(tag_set))

    def get_all_categories(self) -> List[str]:
        standard_categories = [
            "Tất cả chủ đề",
            "Giao tiếp hàng ngày",
            "Ẩm thực & Nhà hàng",
            "Mua sắm & Konbini",
            "Du lịch & Đi lại",
            "Công việc & Công sở",
            "Y tế & Sức khỏe",
            "Luyện thi JLPT",
            "Trường học & Bạn bè"
        ]
        conn = self._conn()
        cursor = conn.cursor()
        cursor.execute("SELECT DISTINCT category FROM vocab WHERE category IS NOT NULL AND category != ''")
        db_cats = [r['category'] for r in cursor.fetchall()]
        conn.close()

        for c in db_cats:
            if c not in standard_categories:
                standard_categories.append(c)
        return standard_categories

    def get_statistics(self) -> Dict[str, Any]:
        conn = self._conn()
        cursor = conn.cursor()
        cursor.execute("SELECT COUNT(*) as total FROM vocab")
        total = cursor.fetchone()['total']

        cursor.execute("SELECT COUNT(*) as mastered FROM vocab WHERE status = 'mastered'")
        mastered = cursor.fetchone()['mastered']

        cursor.execute("SELECT COUNT(*) as learning FROM vocab WHERE status = 'learning'")
        learning = cursor.fetchone()['learning']

        cursor.execute("SELECT SUM(review_count) as total_reviews FROM vocab")
        rev_sum = cursor.fetchone()['total_reviews'] or 0

        # JLPT distribution
        cursor.execute("SELECT jlpt_level, COUNT(*) as count FROM vocab GROUP BY jlpt_level")
        jlpt_dist = {r['jlpt_level'] or 'Uncategorized': r['count'] for r in cursor.fetchall()}

        conn.close()
        return {
            "total_words": total,
            "mastered_words": mastered,
            "learning_words": learning,
            "total_reviews": rev_sum,
            "jlpt_distribution": jlpt_dist,
            "mastery_rate": round((mastered / total * 100), 1) if total > 0 else 0
        }

    def export_all(self) -> List[Dict[str, Any]]:
        conn = self._conn()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM vocab ORDER BY id ASC")
        rows = cursor.fetchall()
        conn.close()
        return [self._row_to_dict(r) for r in rows]

    def import_records(self, items: List[Dict[str, Any]]) -> Dict[str, int]:
        imported_count = 0
        updated_count = 0
        for item in items:
            if not item.get('word'):
                continue
            existing = self.get_by_word(item['word'])
            self.save_or_update(item)
            if existing:
                updated_count += 1
            else:
                imported_count += 1
        return {"imported": imported_count, "updated": updated_count}


class CacheRepository:
    def __init__(self, db_path: Optional[Path] = None):
        self.db_path = db_path
        init_db(self.db_path)

    def _conn(self) -> sqlite3.Connection:
        return get_db_connection(self.db_path)

    def get(self, cache_key: str) -> Optional[Any]:
        conn = self._conn()
        cursor = conn.cursor()
        cursor.execute("SELECT response_json FROM api_cache WHERE cache_key = ?", (cache_key,))
        row = cursor.fetchone()
        conn.close()
        if row:
            try:
                return json.loads(row['response_json'])
            except Exception:
                return None
        return None

    def set(self, cache_key: str, data: Any):
        conn = self._conn()
        with conn:
            cursor = conn.cursor()
            cursor.execute("""
                INSERT INTO api_cache (cache_key, response_json, created_at)
                VALUES (?, ?, CURRENT_TIMESTAMP)
                ON CONFLICT(cache_key) DO UPDATE SET
                    response_json = excluded.response_json,
                    created_at = CURRENT_TIMESTAMP
            """, (cache_key, json.dumps(data, ensure_ascii=False)))
        conn.close()


class KaiwaRepository:
    def __init__(self, db_path: Optional[Path] = None):
        self.db_path = db_path
        init_db(self.db_path)

    def _conn(self) -> sqlite3.Connection:
        return get_db_connection(self.db_path)

    def _row_to_dict(self, row: sqlite3.Row) -> Dict[str, Any]:
        data = dict(row)
        for key in ['dialogue_json', 'vocabulary_json']:
            if data.get(key):
                try:
                    data[key] = json.loads(data[key])
                except Exception:
                    data[key] = []
            else:
                data[key] = []
        return data

    def list_kaiwa(self, category: Optional[str] = None, level: Optional[str] = None, q: Optional[str] = None) -> List[Dict[str, Any]]:
        conn = self._conn()
        cursor = conn.cursor()
        conditions = []
        params = []

        if category and category != 'Tất cả chủ đề':
            conditions.append("category = ?")
            params.append(category)

        if level:
            conditions.append("level = ?")
            params.append(level)

        if q:
            term = f"%{q.strip()}%"
            conditions.append("(title LIKE ? OR description LIKE ? OR dialogue_json LIKE ?)")
            params.extend([term, term, term])

        query = "SELECT * FROM kaiwa"
        if conditions:
            query += " WHERE " + " AND ".join(conditions)
        query += " ORDER BY id ASC"

        cursor.execute(query, params)
        rows = cursor.fetchall()
        conn.close()
        return [self._row_to_dict(r) for r in rows]

    def get_by_id(self, kaiwa_id: int) -> Optional[Dict[str, Any]]:
        conn = self._conn()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM kaiwa WHERE id = ?", (kaiwa_id,))
        row = cursor.fetchone()
        conn.close()
        return self._row_to_dict(row) if row else None

    def create_kaiwa(self, data: Dict[str, Any]) -> Dict[str, Any]:
        title = data.get("title", "").strip()
        category = data.get("category", "Giao tiếp hàng ngày").strip()
        level = data.get("level", "N4").strip()
        description = data.get("description", "").strip()
        dialogue = data.get("dialogue_json", [])
        vocab = data.get("vocabulary_json", [])

        dialogue_str = json.dumps(dialogue, ensure_ascii=False) if isinstance(dialogue, list) else str(dialogue)
        vocab_str = json.dumps(vocab, ensure_ascii=False) if isinstance(vocab, list) else str(vocab)

        conn = self._conn()
        with conn:
            cursor = conn.cursor()
            cursor.execute("""
                INSERT INTO kaiwa (title, category, level, description, dialogue_json, vocabulary_json)
                VALUES (?, ?, ?, ?, ?, ?)
            """, (title, category, level, description, dialogue_str, vocab_str))
            kaiwa_id = cursor.lastrowid
        conn.close()
        return self.get_by_id(kaiwa_id)

    def add_dialogue_line(self, kaiwa_id: int, line_data: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """Appends a new conversation sentence/line to an existing Kaiwa scenario."""
        item = self.get_by_id(kaiwa_id)
        if not item:
            return None
        
        dialogue = item.get("dialogue_json") or []
        dialogue.append(line_data)
        
        conn = self._conn()
        with conn:
            cursor = conn.cursor()
            cursor.execute("""
                UPDATE kaiwa
                SET dialogue_json = ?
                WHERE id = ?
            """, (json.dumps(dialogue, ensure_ascii=False), kaiwa_id))
        conn.close()
        return self.get_by_id(kaiwa_id)

    def delete_kaiwa(self, kaiwa_id: int) -> bool:
        conn = self._conn()
        with conn:
            cursor = conn.cursor()
            cursor.execute("DELETE FROM kaiwa WHERE id = ?", (kaiwa_id,))
            deleted = cursor.rowcount > 0
        conn.close()
        return deleted

    def get_categories(self) -> List[str]:
        conn = self._conn()
        cursor = conn.cursor()
        cursor.execute("SELECT DISTINCT category FROM kaiwa ORDER BY category ASC")
        rows = cursor.fetchall()
        conn.close()
        cats = [r['category'] for r in rows]
        all_cats = [
            "Tất cả chủ đề",
            "Giao tiếp hàng ngày",
            "Ẩm thực & Nhà hàng",
            "Mua sắm & Konbini",
            "Du lịch & Đi lại",
            "Công việc & Công sở",
            "Y tế & Sức khỏe"
        ]
        for c in cats:
            if c not in all_cats:
                all_cats.append(c)
        return all_cats
