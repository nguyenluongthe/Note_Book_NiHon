import urllib.request
import urllib.parse
import json
import logging
from typing import Dict, Any, Optional, List
import config
from services.db import CacheRepository

logger = logging.getLogger(__name__)

# Common Sino-Vietnamese (Hán-Việt) mapping for frequent Japanese Kanji
HAN_VIET_DICT = {
    "一": "NHẤT", "二": "NHỊ", "三": "TAM", "四": "TỨ", "五": "NGŨ",
    "六": "LỤC", "七": "THẤT", "八": "BÁT", "九": "CỬU", "十": "THẬP",
    "百": "BÁCH", "千": "THIÊN", "万": "VẠN", "円": "VIÊN", "日": "NHẬT",
    "月": "NGUYỆT", "火": "HỎA", "水": "THỦY", "木": "MỘC", "金": "KIM",
    "土": "THỔ", "年": "NIÊN", "時": "THỜI", "分": "PHÂN", "今": "KIM",
    "先": "TIÊN", "生": "SINH", "学": "HỌC", "校": "HIỆU", "本": "BẢN",
    "人": "NHÂN", "名": "DANH", "前": "TIỀN", "後": "HẬU", "午": "NGỌ",
    "何": "HÀ", "男": "NAM", "女": "NỮ", "子": "TỬ", "父": "PHỤ",
    "母": "MẪU", "友": "HỮU", "私": "TƯ", "語": "NGỮ", "話": "THOẠI",
    "読": "ĐỘC", "書": "THƯ", "聞": "VĂN", "見": "KIẾN", "行": "HÀNH",
    "来": "LAI", "帰": "QUY", "食": "THỰC", "飲": "ẨM", "買": "MÃI",
    "出": "XUẤT", "入": "NHẬP", "会": "HỘI", "社": "XÃ", "車": "XA",
    "駅": "DỊCH", "道": "ĐẠO", "店": "ĐIẾM", "電": "ĐIỆN", "気": "KHÍ",
    "天": "THIÊN", "雨": "VŨ", "白": "BẠCH", "黒": "HẮC", "赤": "XÍCH",
    "青": "THANH", "高": "CAO", "安": "AN", "新": "TÂN", "古": "CỔ",
    "長": "TRƯỜNG", "短": "ĐOẢN", "多": "ĐA", "少": "THIỂU", "大": "ĐẠI",
    "小": "TIỂU", "上": "THƯỢNG", "下": "HẠ", "中": "TRUNG", "右": "HỮU",
    "左": "TẢ", "北": "BẮC", "南": "NAM", "東": "ĐÔNG", "西": "TÂY",
    "山": "SƠN", "川": "XUYÊN", "海": "HẢI", "空": "KHÔNG", "花": "HOA",
    "勉": "MIỄN", "強": "CƯỜNG", "漢": "HÁN", "字": "TỰ", "手": "THỦ",
    "足": "TÚC", "目": "MỤC", "耳": "NHĨ", "口": "KHẨU", "心": "TÂM",
    "体": "THỂ", "頭": "ĐẦU", "顔": "NHAN", "病": "BỆNH", "院": "VIỆN",
    "薬": "DƯỢC", "医": "Y", "者": "GIẢ", "仕": "SĨ", "事": "SỰ",
    "業": "NGHIỆP", "開": "KHAI", "閉": "BẾ", "休": "HƯU", "作": "TÁC",
    "使": "SỬ", "思": "TƯ", "知": "TRI", "持": "TRÌ", "待": "ĐÃI",
    "立": "LẬP", "座": "TỌA", "歩": "BỘ", "走": "TẨU", "止": "CHỈ",
    "教": "GIÁO", "習": "TẬP", "試": "THÍ", "験": "NGHIỆM", "問": "VẤN",
    "題": "ĐỀ", "答": "ĐÁP", "文": "VĂN", "英": "ANH", "国": "QUỐC",
    "外": "NGOẠI", "旅": "LỮ", "館": "QUÁN", "町": "ĐINH", "村": "THÔN",
    "市": "THỊ", "京": "KINH", "都": "ĐÔ", "世": "THẾ", "界": "GIỚI",
    "家": "GIA", "屋": "ỐC", "室": "THẤT", "門": "MÔN", "場": "TRƯỜNG",
    "所": "SỞ", "地": "ĐỊA", "方": "PHƯƠNG", "物": "VẬT", "料": "LIỆU",
    "理": "LÝ", "味": "VỊ", "魚": "NGƯ", "肉": "NHỤC", "犬": "KHUYỂN",
    "鳥": "ĐIỂU", "猫": "MIÊU", "馬": "MÃ", "牛": "NGƯU", "飯": "PHẠN",
    "茶": "TRÀ", "酒": "TỬU", "春": "XUÂN", "夏": "HẠ", "秋": "THU",
    "冬": "ĐÔNG", "風": "PHONG", "雪": "TUYẾT", "光": "QUANG", "音": "ÂM",
    "楽": "LẠC", "歌": "CA", "画": "HỌA", "映": "ÁNH", "写": "TẢ",
    "真": "CHÂN", "送": "TỐNG", "切": "THIẾT", "貸": "THẢI", "借": "TÁ",
    "忘": "VONG", "朝": "TRIÊU", "昼": "TRÚ", "夜": "DẠ", "夕": "TỊCH",
    "早": "TẢO", "遅": "TRÌ", "広": "QUẢNG", "重": "TRỌNG", "軽": "KHINH",
    "早": "TẢO", "近": "CẬN", "遠": "VIỄN", "速": "TỐC", "明": "MINH",
    "暗": "ÁM", "寒": "HÀN", "暑": "THỬ", "熱": "NHIỆT", "冷": "LÃNH",
    "温": "ÔN", "涼": "LƯƠNG", "忙": "MANG", "暇": "HẠ", "難": "NAN",
    "易": "DỊ", "好": "HẢO", "嫌": "HIỀM", "親": "THÂN", "切": "THIẾT",
    "便": "TIỆN", "利": "LỢI", "有": "HỮU", "無": "VÔ", "不": "BẤT",
    "同": "ĐỒNG", "違": "VI", "全": "TOÀN", "部": "BỘ", "最": "TỐI",
    "初": "SƠ", "終": "CHUNG", "始": "THỦY", "次": "THỨ", "特": "ĐẶC",
    "別": "BIỆT", "同": "ĐỒNG", "自": "TỰ", "動": "ĐỘNG", "転": "CHUYỂN",
    "乗": "THỪA", "降": "HÀNG", "着": "TRƯỚC", "脱": "THOÁT", "洗": "TẨY",
    "干": "CAN", "払": "PHẤT", "受": "THỤ", "渡": "ĐỘ", "届": "GIỚI",
    "約": "ƯỚC", "束": "THÚC", "桜": "ANH", "達": "ĐẠT",
    "愛": "ÁI", "情": "TÌNH", "感": "CẢM", "想": "TƯỞNG", "信": "TÍN",
    "望": "VỌNG", "夢": "MỘNG", "恋": "LUYẾN", "悲": "BI", "喜": "HỈ",
    "怒": "NỘ", "恐": "KHỦNG", "怖": "PHỐ", "怖": "BỐ", "変": "BIẾN",
    "変": "BIẾN", "化": "HÓA", "神": "THẦN", "仏": "PHẬT", "祭": "TẾ",
    "祝": "CHÚC", "福": "PHÚC", "幸": "HẠNH", "命": "MỆNH", "死": "TỬ",
    "結": "KẾT", "婚": "HÔN", "連": "LIÊN", "絡": "LẠC", "相": "TƯƠNG",
    "談": "ĐÀM", "紹": "THIỆU", "介": "GIỚI", "案": "ÁN", "内": "NỘI"
}

# Pre-compiled high-frequency Joyo Kanji quick data (0ms instant lookup)
OFFLINE_KANJI_FAST_DATA = {
    "日": {"grade": 1, "stroke_count": 4, "meanings": ["day", "sun", "Japan"], "kun_readings": ["ひ", "-び", "-か"], "on_readings": ["ニチ", "ジツ"], "jlpt": "N5"},
    "本": {"grade": 1, "stroke_count": 5, "meanings": ["book", "origin", "main"], "kun_readings": ["もと"], "on_readings": ["ホン"], "jlpt": "N5"},
    "語": {"grade": 2, "stroke_count": 14, "meanings": ["word", "speech", "language"], "kun_readings": ["かた.る", "かた.らう"], "on_readings": ["ゴ"], "jlpt": "N5"},
    "学": {"grade": 1, "stroke_count": 8, "meanings": ["study", "learning", "science"], "kun_readings": ["まな.ぶ"], "on_readings": ["ガク"], "jlpt": "N5"},
    "校": {"grade": 1, "stroke_count": 10, "meanings": ["exam", "school"], "kun_readings": [], "on_readings": ["コウ", "キョウ"], "jlpt": "N5"},
    "生": {"grade": 1, "stroke_count": 5, "meanings": ["life", "genuine", "birth"], "kun_readings": ["い.きる", "う.まれる", "なま"], "on_readings": ["セイ", "ショウ"], "jlpt": "N5"},
    "先": {"grade": 1, "stroke_count": 6, "meanings": ["before", "ahead", "previous"], "kun_readings": ["さき", "ま.ず"], "on_readings": ["セン"], "jlpt": "N5"},
    "勉": {"grade": 3, "stroke_count": 10, "meanings": ["exertion", "endeavour", "encourage"], "kun_readings": ["つと.める"], "on_readings": ["ベン"], "jlpt": "N5"},
    "強": {"grade": 2, "stroke_count": 11, "meanings": ["strong"], "kun_readings": ["つよ.い", "つよ.まる", "し.いる"], "on_readings": ["キョウ", "ゴウ"], "jlpt": "N5"},
    "食": {"grade": 2, "stroke_count": 9, "meanings": ["eat", "food"], "kun_readings": ["く.う", "た.べる", "は.む"], "on_readings": ["ショク", "ジキ"], "jlpt": "N5"},
    "飲": {"grade": 3, "stroke_count": 12, "meanings": ["drink", "smoke", "take"], "kun_readings": ["の.む"], "on_readings": ["イン", "オン"], "jlpt": "N5"},
    "見": {"grade": 1, "stroke_count": 7, "meanings": ["see", "hopes", "chances", "idea"], "kun_readings": ["み.る", "み.える", "み.せる"], "on_readings": ["ケン"], "jlpt": "N5"},
    "聞": {"grade": 2, "stroke_count": 14, "meanings": ["hear", "ask", "listen"], "kun_readings": ["き.く", "き.こえる"], "on_readings": ["ブン", "モン"], "jlpt": "N5"},
    "書": {"grade": 2, "stroke_count": 10, "meanings": ["write"], "kun_readings": ["か.く"], "on_readings": ["ショ"], "jlpt": "N5"},
    "読": {"grade": 2, "stroke_count": 14, "meanings": ["read"], "kun_readings": ["よ.む"], "on_readings": ["ドク", "トク", "トウ"], "jlpt": "N5"},
    "行": {"grade": 2, "stroke_count": 6, "meanings": ["going", "journey", "carry out"], "kun_readings": ["い.く", "ゆ.く", "おこな.う"], "on_readings": ["コウ", "ギョウ", "アン"], "jlpt": "N5"},
    "来": {"grade": 2, "stroke_count": 7, "meanings": ["come", "due", "next", "cause"], "kun_readings": ["く.る", "きた.る", "き.たる"], "on_readings": ["ライ", "タイ"], "jlpt": "N5"},
    "友": {"grade": 2, "stroke_count": 4, "meanings": ["friend"], "kun_readings": ["とも"], "on_readings": ["ユウ"], "jlpt": "N5"},
    "達": {"grade": 4, "stroke_count": 12, "meanings": ["accomplished", "reach", "arrive"], "kun_readings": ["-たち"], "on_readings": ["タツ", "ダ"], "jlpt": "N4"},
    "猫": {"grade": 8, "stroke_count": 11, "meanings": ["cat"], "kun_readings": ["ねこ"], "on_readings": ["ビョウ"], "jlpt": "N2"},
    "犬": {"grade": 1, "stroke_count": 4, "meanings": ["dog"], "kun_readings": ["いぬ"], "on_readings": ["ケン"], "jlpt": "N5"},
    "花": {"grade": 1, "stroke_count": 7, "meanings": ["flower"], "kun_readings": ["はな"], "on_readings": ["カ", "ケ"], "jlpt": "N5"},
    "桜": {"grade": 5, "stroke_count": 10, "meanings": ["cherry"], "kun_readings": ["さくら"], "on_readings": ["オウ", "ヨウ"], "jlpt": "N3"},
    "約": {"grade": 4, "stroke_count": 9, "meanings": ["promise", "approximately", "shrink"], "kun_readings": ["つづ.まる"], "on_readings": ["ヤク"], "jlpt": "N4"},
    "束": {"grade": 4, "stroke_count": 7, "meanings": ["bundle", "sheaf", "manage"], "kun_readings": ["たば", "たば.ねる"], "on_readings": ["ソク"], "jlpt": "N4"},
    "車": {"grade": 1, "stroke_count": 7, "meanings": ["car", "wheel"], "kun_readings": ["くるま"], "on_readings": ["シャ"], "jlpt": "N5"},
    "電": {"grade": 2, "stroke_count": 13, "meanings": ["electricity"], "kun_readings": [], "on_readings": ["デン"], "jlpt": "N5"},
    "気": {"grade": 1, "stroke_count": 6, "meanings": ["spirit", "mind", "air", "mood"], "kun_readings": ["き"], "on_readings": ["キ", "ケ"], "jlpt": "N5"},
    "時": {"grade": 2, "stroke_count": 10, "meanings": ["time", "hour"], "kun_readings": ["とき", "-どき"], "on_readings": ["ジ"], "jlpt": "N5"},
    "分": {"grade": 2, "stroke_count": 4, "meanings": ["part", "minute", "understand"], "kun_readings": ["わ.ける", "わ.かる"], "on_readings": ["ブン", "フン", "ブ"], "jlpt": "N5"},
    "人": {"grade": 1, "stroke_count": 2, "meanings": ["person"], "kun_readings": ["ひと", "-り", "-と"], "on_readings": ["ジン", "ニン"], "jlpt": "N5"},
    "大": {"grade": 1, "stroke_count": 3, "meanings": ["large", "big"], "kun_readings": ["おお-", "おお.きい"], "on_readings": ["ダイ", "タイ"], "jlpt": "N5"},
    "小": {"grade": 1, "stroke_count": 3, "meanings": ["little", "small"], "kun_readings": ["ちい.さい", "こ-", "お-"], "on_readings": ["ショウ"], "jlpt": "N5"},
    "中": {"grade": 1, "stroke_count": 4, "meanings": ["in", "inside", "middle", "mean"], "kun_readings": ["なか", "うち", "あた.る"], "on_readings": ["チュウ"], "jlpt": "N5"},
    "上": {"grade": 1, "stroke_count": 3, "meanings": ["above", "up"], "kun_readings": ["うえ", "あ.がる", "のぼ.る"], "on_readings": ["ジョウ", "ショウ"], "jlpt": "N5"},
    "下": {"grade": 1, "stroke_count": 3, "meanings": ["below", "down", "descend"], "kun_readings": ["した", "さ.がる", "くだ.る"], "on_readings": ["カ", "ゲ"], "jlpt": "N5"},
    "会": {"grade": 2, "stroke_count": 6, "meanings": ["meeting", "meet", "party", "associate"], "kun_readings": ["あ.う", "あ.わせる"], "on_readings": ["カイ", "エ"], "jlpt": "N5"},
    "社": {"grade": 2, "stroke_count": 7, "meanings": ["company", "firm", "office", "association"], "kun_readings": ["やしろ"], "on_readings": ["シャ"], "jlpt": "N5"},
    "話": {"grade": 2, "stroke_count": 13, "meanings": ["tale", "talk"], "kun_readings": ["はな.す", "はなし"], "on_readings": ["ワ"], "jlpt": "N5"},
    "水": {"grade": 1, "stroke_count": 4, "meanings": ["water"], "kun_readings": ["みず", "みず-"], "on_readings": ["スイ"], "jlpt": "N5"},
    "火": {"grade": 1, "stroke_count": 4, "meanings": ["fire"], "kun_readings": ["ひ", "-び", "ほ-"], "on_readings": ["カ"], "jlpt": "N5"},
    "木": {"grade": 1, "stroke_count": 4, "meanings": ["tree", "wood"], "kun_readings": ["き", "こ-"], "on_readings": ["ボク", "モク"], "jlpt": "N5"},
    "金": {"grade": 1, "stroke_count": 8, "meanings": ["gold", "money"], "kun_readings": ["かね", "かな-"], "on_readings": ["キン", "コン", "ゴン"], "jlpt": "N5"},
    "土": {"grade": 1, "stroke_count": 3, "meanings": ["soil", "earth", "ground"], "kun_readings": ["つち"], "on_readings": ["ド", "ト"], "jlpt": "N5"},
    "山": {"grade": 1, "stroke_count": 3, "meanings": ["mountain"], "kun_readings": ["やま"], "on_readings": ["サン", "セン"], "jlpt": "N5"},
    "川": {"grade": 1, "stroke_count": 3, "meanings": ["stream", "river"], "kun_readings": ["かわ"], "on_readings": ["セン"], "jlpt": "N5"},
    "海": {"grade": 2, "stroke_count": 9, "meanings": ["sea", "ocean"], "kun_readings": ["うみ"], "on_readings": ["カイ"], "jlpt": "N4"},
    "空": {"grade": 1, "stroke_count": 8, "meanings": ["empty", "sky", "void"], "kun_readings": ["そら", "あ.く", "から"], "on_readings": ["クウ"], "jlpt": "N4"},
    "雨": {"grade": 1, "stroke_count": 8, "meanings": ["rain"], "kun_readings": ["あめ", "あま-"], "on_readings": ["ウ"], "jlpt": "N5"},
    "雪": {"grade": 2, "stroke_count": 11, "meanings": ["snow"], "kun_readings": ["ゆき"], "on_readings": ["セツ"], "jlpt": "N3"},
    "風": {"grade": 2, "stroke_count": 9, "meanings": ["wind", "air", "style"], "kun_readings": ["かぜ", "かざ-"], "on_readings": ["フウ", "フ"], "jlpt": "N4"},
    "月": {"grade": 1, "stroke_count": 4, "meanings": ["month", "moon"], "kun_readings": ["つき"], "on_readings": ["ゲツ", "ガツ"], "jlpt": "N5"},
    "年": {"grade": 1, "stroke_count": 6, "meanings": ["year", "counter for years"], "kun_readings": ["とし"], "on_readings": ["ネン"], "jlpt": "N5"},
    "今": {"grade": 2, "stroke_count": 4, "meanings": ["now"], "kun_readings": ["いま"], "on_readings": ["コン", "キン"], "jlpt": "N5"},
    "朝": {"grade": 2, "stroke_count": 12, "meanings": ["morning"], "kun_readings": ["あさ"], "on_readings": ["チョウ"], "jlpt": "N4"},
    "昼": {"grade": 2, "stroke_count": 9, "meanings": ["daytime", "noon"], "kun_readings": ["ひる"], "on_readings": ["チュウ"], "jlpt": "N4"},
    "夜": {"grade": 2, "stroke_count": 8, "meanings": ["night", "evening"], "kun_readings": ["よ", "よる"], "on_readings": ["ヤ"], "jlpt": "N4"},
    "手": {"grade": 1, "stroke_count": 4, "meanings": ["hand"], "kun_readings": ["て", "た-"], "on_readings": ["シュ", "ズ"], "jlpt": "N5"},
    "足": {"grade": 1, "stroke_count": 7, "meanings": ["leg", "foot", "be sufficient"], "kun_readings": ["あし", "た.りる"], "on_readings": ["ソク"], "jlpt": "N5"},
    "目": {"grade": 1, "stroke_count": 5, "meanings": ["eye", "class", "look"], "kun_readings": ["め", "-め", "ま-"], "on_readings": ["モク", "ボク"], "jlpt": "N5"},
    "耳": {"grade": 1, "stroke_count": 6, "meanings": ["ear"], "kun_readings": ["みみ"], "on_readings": ["ジ"], "jlpt": "N4"},
    "口": {"grade": 1, "stroke_count": 3, "meanings": ["mouth"], "kun_readings": ["くち"], "on_readings": ["コウ", "ク"], "jlpt": "N5"},
    "心": {"grade": 2, "stroke_count": 4, "meanings": ["heart", "mind", "spirit"], "kun_readings": ["こころ"], "on_readings": ["シン"], "jlpt": "N4"},
    "道": {"grade": 2, "stroke_count": 12, "meanings": ["road-way", "street", "course"], "kun_readings": ["みち"], "on_readings": ["ドウ", "トウ"], "jlpt": "N5"},
    "店": {"grade": 2, "stroke_count": 8, "meanings": ["store", "shop"], "kun_readings": ["みせ", "たな"], "on_readings": ["テン"], "jlpt": "N5"},
    "駅": {"grade": 3, "stroke_count": 14, "meanings": ["station"], "kun_readings": [], "on_readings": ["エキ"], "jlpt": "N5"},
    "買": {"grade": 2, "stroke_count": 12, "meanings": ["buy"], "kun_readings": ["か.う"], "on_readings": ["バイ"], "jlpt": "N5"},
    "愛": {"grade": 4, "stroke_count": 13, "meanings": ["love", "affection", "favourite"], "kun_readings": ["いと.しい", "め.づる"], "on_readings": ["アイ"], "jlpt": "N3"},
    "私": {"grade": 6, "stroke_count": 7, "meanings": ["private", "I", "me"], "kun_readings": ["わたくし", "わたし"], "on_readings": ["シ"], "jlpt": "N5"},
    "家": {"grade": 2, "stroke_count": 10, "meanings": ["house", "home", "family"], "kun_readings": ["いえ", "や", "うち"], "on_readings": ["カ", "ケ"], "jlpt": "N5"}
}

def katakana_to_hiragana(text: str) -> str:
    """Converts Katakana characters in text to Hiragana."""
    res = []
    for ch in text:
        code = ord(ch)
        if 0x30A1 <= code <= 0x30F6:
            res.append(chr(code - 0x60))
        else:
            res.append(ch)
    return "".join(res)

def clean_reading(r: str) -> str:
    """Strips okurigana dots and dashes: e.g. 'た.べる' -> 'たべる', 'みず-' -> 'みず'."""
    return r.replace('.', '').replace('-', '').strip()

# Build inverted reading-to-kanji index for instant Hiragana lookup
_READING_TO_KANJI_INDEX: Dict[str, list] = {}
for _k_char, _k_data in OFFLINE_KANJI_FAST_DATA.items():
    _all_readings = []
    for _kun in _k_data.get("kun_readings", []):
        _all_readings.append(clean_reading(_kun))
        # also add stem: 'た.べる' stem is 'た'
        if '.' in _kun:
            _all_readings.append(_kun.split('.')[0])
    for _on in _k_data.get("on_readings", []):
        _all_readings.append(katakana_to_hiragana(clean_reading(_on)))
        _all_readings.append(clean_reading(_on))

    for _r in set(_all_readings):
        if _r:
            _READING_TO_KANJI_INDEX.setdefault(_r, []).append(_k_char)

# In-memory session cache for microsecond lookups
_GLOBAL_KANJI_MEM_CACHE: Dict[str, Any] = {}

class KanjiService:
    def __init__(self, cache_repo: Optional[CacheRepository] = None):
        self.cache_repo = cache_repo or CacheRepository()

    def get_kanji_details(self, kanji_char: str) -> Dict[str, Any]:
        """
        Fetches Kanji details from memory, offline fast-data, local cache, or KanjiAPI.dev,
        enriched with Sino-Vietnamese readings.
        """
        kanji_char = kanji_char.strip()
        if not kanji_char:
            return {}

        # 1. Microsecond in-memory cache check
        if kanji_char in _GLOBAL_KANJI_MEM_CACHE:
            return _GLOBAL_KANJI_MEM_CACHE[kanji_char]

        # 2. Check Sino-Vietnamese reading
        han_viet = HAN_VIET_DICT.get(kanji_char, "")

        # 3. Check offline pre-compiled fast dataset (0ms latency)
        if kanji_char in OFFLINE_KANJI_FAST_DATA:
            data = OFFLINE_KANJI_FAST_DATA[kanji_char].copy()
            data["kanji"] = kanji_char
            data["han_viet"] = han_viet
            data["name_readings"] = []
            _GLOBAL_KANJI_MEM_CACHE[kanji_char] = data
            return data

        # 4. Check SQLite cache
        cache_key = f"kanji:{kanji_char}"
        cached = self.cache_repo.get(cache_key)
        if cached is not None:
            _GLOBAL_KANJI_MEM_CACHE[kanji_char] = cached
            return cached

        # 5. External API fallback
        url = f"{config.KANJI_API_URL}/{urllib.parse.quote(kanji_char)}"
        headers = {"User-Agent": "NihongoVocabNotebook/1.0"}

        result = {
            "kanji": kanji_char,
            "han_viet": han_viet,
            "grade": None,
            "stroke_count": None,
            "meanings": [],
            "kun_readings": [],
            "on_readings": [],
            "name_readings": [],
            "jlpt": None
        }

        try:
            req = urllib.request.Request(url, headers=headers)
            with urllib.request.urlopen(req, timeout=config.KANJI_TIMEOUT) as resp:
                data = json.loads(resp.read().decode('utf-8'))
                result.update({
                    "grade": data.get("grade"),
                    "stroke_count": data.get("stroke_count"),
                    "meanings": data.get("meanings", []),
                    "kun_readings": data.get("kun_readings", []),
                    "on_readings": data.get("on_readings", []),
                    "name_readings": data.get("name_readings", []),
                    "jlpt": f"N{data.get('jlpt')}" if data.get('jlpt') else None
                })
        except Exception as e:
            logger.warning(f"KanjiAPI request failed for '{kanji_char}': {e}")
            result["meanings"] = [f"Chữ Hán '{kanji_char}'"] if not han_viet else [f"Hán-Việt: {han_viet}"]

        self.cache_repo.set(cache_key, result)
        _GLOBAL_KANJI_MEM_CACHE[kanji_char] = result
        return result

    def find_kanji_by_reading(self, reading: str) -> List[Dict[str, Any]]:
        """
        Finds Kanji characters matching a Hiragana or Katakana reading.
        E.g. 'みず' -> [details of 水], 'さくら' -> [details of 桜], 'ねこ' -> [details of 猫]
        """
        reading = reading.strip()
        if not reading:
            return []

        hira_reading = katakana_to_hiragana(reading)
        matched_chars = []

        # 1. Check local offline index
        if hira_reading in _READING_TO_KANJI_INDEX:
            matched_chars.extend(_READING_TO_KANJI_INDEX[hira_reading])
        if reading in _READING_TO_KANJI_INDEX:
            for c in _READING_TO_KANJI_INDEX[reading]:
                if c not in matched_chars:
                    matched_chars.append(c)

        # 2. Check remote API reading endpoint if not found in offline set
        if not matched_chars:
            cache_key = f"kanji_reading:{hira_reading}"
            cached = self.cache_repo.get(cache_key)
            if cached is not None:
                matched_chars.extend(cached)
            else:
                try:
                    url = f"https://kanjiapi.dev/v1/reading/{urllib.parse.quote(reading)}"
                    req = urllib.request.Request(url, headers={"User-Agent": "NihongoVocabNotebook/1.0"})
                    with urllib.request.urlopen(req, timeout=config.KANJI_TIMEOUT) as resp:
                        data = json.loads(resp.read().decode('utf-8'))
                        remote_kanjis = data.get("main_kanji", [])[:8]
                        matched_chars.extend(remote_kanjis)
                        self.cache_repo.set(cache_key, remote_kanjis)
                except Exception:
                    pass

        # Return full details for matched characters
        results = []
        for char in matched_chars[:8]:
            results.append(self.get_kanji_details(char))
        return results
