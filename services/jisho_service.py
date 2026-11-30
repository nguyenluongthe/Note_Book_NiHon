import re
import urllib.parse
import urllib.request
import json
import logging
from typing import List, Dict, Any, Optional
import config
from services.db import CacheRepository

logger = logging.getLogger(__name__)

KANJI_REGEX = re.compile(r'[\u4e00-\u9faf]')

def extract_kanji(text: str) -> List[str]:
    """Returns a unique list of Kanji characters present in the text in order of appearance."""
    seen = set()
    kanjis = []
    for char in text:
        if KANJI_REGEX.match(char) and char not in seen:
            seen.add(char)
            kanjis.append(char)
    return kanjis

def build_furigana_ruby(word: str, reading: str) -> List[Dict[str, str]]:
    """
    Constructs ruby furigana pairs for rendering in HTML.
    Example:
      word="食べる", reading="たべる" -> [{'ruby': '食', 'rt': 'た'}, {'ruby': 'べる', 'rt': ''}]
      word="勉強", reading="べんきょう" -> [{'ruby': '勉強', 'rt': 'べんきょう'}]
      word="すし", reading="すし" -> [{'ruby': 'すし', 'rt': ''}]
    """
    if not word or not reading:
        return [{'ruby': word or reading, 'rt': ''}]

    # If word and reading are identical or word has no kanji, no furigana needed
    if word == reading or not extract_kanji(word):
        return [{'ruby': word, 'rt': ''}]

    # Look for common prefix and suffix (okurigana)
    prefix_len = 0
    while prefix_len < len(word) and prefix_len < len(reading) and word[prefix_len] == reading[prefix_len]:
        prefix_len += 1

    suffix_len = 0
    while (
        suffix_len < (len(word) - prefix_len) and
        suffix_len < (len(reading) - prefix_len) and
        word[-(suffix_len + 1)] == reading[-(suffix_len + 1)]
    ):
        suffix_len += 1

    segments = []
    # Prefix (kana that matches)
    if prefix_len > 0:
        segments.append({'ruby': word[:prefix_len], 'rt': ''})

    # Middle (Kanji stem with its reading)
    middle_word = word[prefix_len:len(word) - suffix_len] if suffix_len > 0 else word[prefix_len:]
    middle_reading = reading[prefix_len:len(reading) - suffix_len] if suffix_len > 0 else reading[prefix_len:]
    
    if middle_word:
        segments.append({'ruby': middle_word, 'rt': middle_reading})

    # Suffix (okurigana)
    if suffix_len > 0:
        segments.append({'ruby': word[len(word) - suffix_len:], 'rt': ''})

    return segments

_GLOBAL_JISHO_MEM_CACHE: dict = {}

class JishoService:
    def __init__(self, cache_repo: Optional[CacheRepository] = None):
        self.cache_repo = cache_repo or CacheRepository()

    def search(self, keyword: str) -> List[Dict[str, Any]]:
        keyword = keyword.strip()
        if not keyword:
            return []

        if keyword in _GLOBAL_JISHO_MEM_CACHE:
            return _GLOBAL_JISHO_MEM_CACHE[keyword]

        cache_key = f"jisho:{keyword}"
        cached = self.cache_repo.get(cache_key)
        if cached is not None:
            _GLOBAL_JISHO_MEM_CACHE[keyword] = cached
            return cached

        url = f"{config.JISHO_API_URL}?keyword={urllib.parse.quote(keyword)}"
        headers = {
            "User-Agent": "NihongoVocabNotebook/1.0 (Local learning app)"
        }

        try:
            req = urllib.request.Request(url, headers=headers)
            with urllib.request.urlopen(req, timeout=config.REQUEST_TIMEOUT) as resp:
                data = json.loads(resp.read().decode('utf-8'))
        except Exception as e:
            logger.warning(f"Jisho API request failed for '{keyword}': {e}")
            return []

        results = []
        for item in data.get('data', [])[:5]:  # Top 5 matches
            japanese_forms = item.get('japanese', [{}])
            primary_form = japanese_forms[0] if japanese_forms else {}
            
            # Extract primary word and reading
            word_str = primary_form.get('word') or primary_form.get('reading') or item.get('slug', '')
            reading_str = primary_form.get('reading') or word_str

            # Smart check: If primary form is pure kana, look for a Kanji variant in other forms or slug
            kanjis = extract_kanji(word_str)
            if not kanjis:
                for form in japanese_forms:
                    f_word = form.get('word', '')
                    f_kanji = extract_kanji(f_word)
                    if f_kanji:
                        kanjis.extend(f_kanji)
                        # Switch display word to the Kanji representation
                        word_str = f_word
                        reading_str = primary_form.get('reading') or form.get('reading') or reading_str
                        break

            # If still no kanji, inspect slug (e.g. slug="桜-1" or "猫")
            if not kanjis and item.get('slug'):
                slug_kanjis = extract_kanji(item.get('slug', ''))
                if slug_kanjis:
                    kanjis.extend(slug_kanjis)
                    if not extract_kanji(word_str):
                        word_str = item.get('slug', '').split('-')[0]

            furigana_segments = build_furigana_ruby(word_str, reading_str)

            # Senses parsing
            senses = []
            parts_of_speech_set = set()
            for sense in item.get('senses', []):
                defs = sense.get('english_definitions', [])
                pos = sense.get('parts_of_speech', [])
                for p in pos:
                    parts_of_speech_set.add(p)
                senses.append({
                    "english_definitions": defs,
                    "parts_of_speech": pos,
                    "info": sense.get('info', [])
                })

            # JLPT level
            jlpt_level = ""
            for tag in item.get('jlpt', []):
                # Format: "jlpt-n3" -> "N3"
                if "jlpt-" in tag.lower():
                    jlpt_level = tag.upper().replace("JLPT-", "")
                    break

            is_common = item.get('is_common', False)

            parsed_item = {
                "word": word_str,
                "reading": reading_str,
                "furigana_json": furigana_segments,
                "parts_of_speech": list(parts_of_speech_set),
                "senses_json": senses,
                "kanji_list": kanjis,
                "jlpt_level": jlpt_level,
                "is_common": is_common
            }
            results.append(parsed_item)

        if results:
            self.cache_repo.set(cache_key, results)
        _GLOBAL_JISHO_MEM_CACHE[keyword] = results

        return results
