import urllib.request
import urllib.parse
import json
import logging
from typing import List, Optional
import config
from services.db import CacheRepository

logger = logging.getLogger(__name__)

# Global memory cache for instant repeated translations
_GLOBAL_TRANS_MEM_CACHE: dict = {}

class TranslationService:
    def __init__(self, cache_repo: Optional[CacheRepository] = None):
        self.cache_repo = cache_repo or CacheRepository()

    def translate_text(self, text: str, source_lang: str = "en", target_lang: str = "vi") -> str:
        """
        Translates text with a multi-tier fallback architecture:
        Tier 1: Google Translate API (client=gtx)
        Tier 2: MyMemory Translated API
        Tier 3: Graceful fallback to original text
        """
        text = text.strip()
        if not text:
            return ""

        cache_key = f"trans:{source_lang}:{target_lang}:{text}"
        if cache_key in _GLOBAL_TRANS_MEM_CACHE:
            return _GLOBAL_TRANS_MEM_CACHE[cache_key]

        cached = self.cache_repo.get(cache_key)
        if cached is not None:
            _GLOBAL_TRANS_MEM_CACHE[cache_key] = cached
            return cached

        # Tier 1: Google Translate
        translated = self._translate_google(text, source_lang, target_lang)
        if translated:
            self.cache_repo.set(cache_key, translated)
            _GLOBAL_TRANS_MEM_CACHE[cache_key] = translated
            return translated

        # Tier 2: MyMemory API
        translated = self._translate_mymemory(text, source_lang, target_lang)
        if translated:
            self.cache_repo.set(cache_key, translated)
            _GLOBAL_TRANS_MEM_CACHE[cache_key] = translated
            return translated

        # Tier 3: Return original with note
        fallback = f"{text} (gốc)"
        self.cache_repo.set(cache_key, fallback)
        _GLOBAL_TRANS_MEM_CACHE[cache_key] = fallback
        return fallback

    def translate_definitions(self, english_defs: List[str]) -> List[str]:
        """Translates a list of English definition phrases into Vietnamese."""
        if not english_defs:
            return []

        # Join with delimiter for batch translation efficiency
        joined = "; ".join(english_defs)
        translated_str = self.translate_text(joined, source_lang="en", target_lang="vi")

        # Split back
        results = [part.strip() for part in translated_str.split(";") if part.strip()]
        return results if results else english_defs

    def _translate_google(self, text: str, sl: str, tl: str) -> Optional[str]:
        try:
            params = {
                "client": "gtx",
                "sl": sl,
                "tl": tl,
                "dt": "t",
                "q": text
            }
            url = f"{config.GOOGLE_TRANSLATE_URL}?{urllib.parse.urlencode(params)}"
            req = urllib.request.Request(
                url,
                headers={"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"}
            )
            with urllib.request.urlopen(req, timeout=config.TRANSLATION_TIMEOUT) as resp:
                data = json.loads(resp.read().decode('utf-8'))
                # Response structure is [[[translated_text, original_text, ...]]]
                if data and isinstance(data, list) and len(data) > 0 and isinstance(data[0], list):
                    translated_parts = [segment[0] for segment in data[0] if segment and segment[0]]
                    if translated_parts:
                        return "".join(translated_parts).strip()
        except Exception as e:
            logger.debug(f"Tier 1 (Google) translation failed for '{text[:20]}...': {e}")
        return None

    def _translate_mymemory(self, text: str, sl: str, tl: str) -> Optional[str]:
        try:
            params = {
                "q": text,
                "langpair": f"{sl}|{tl}"
            }
            url = f"{config.MYMEMORY_TRANSLATE_URL}?{urllib.parse.urlencode(params)}"
            req = urllib.request.Request(
                url,
                headers={"User-Agent": "NihongoVocabNotebook/1.0"}
            )
            with urllib.request.urlopen(req, timeout=config.TRANSLATION_TIMEOUT) as resp:
                data = json.loads(resp.read().decode('utf-8'))
                response_data = data.get("responseData", {})
                translated = response_data.get("translatedText")
                if translated and translated.strip() and not translated.startswith("MYMEMORY WARNING"):
                    return translated.strip()
        except Exception as e:
            logger.debug(f"Tier 2 (MyMemory) translation failed for '{text[:20]}...': {e}")
        return None
