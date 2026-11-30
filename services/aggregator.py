import logging
from typing import Dict, Any, List, Optional
from concurrent.futures import ThreadPoolExecutor
from services.jisho_service import JishoService
from services.kanji_service import KanjiService
from services.translation_service import TranslationService
from services.db import VocabRepository, CacheRepository

logger = logging.getLogger(__name__)

class LookupAggregator:
    def __init__(
        self,
        jisho_service: Optional[JishoService] = None,
        kanji_service: Optional[KanjiService] = None,
        translation_service: Optional[TranslationService] = None,
        vocab_repo: Optional[VocabRepository] = None,
        cache_repo: Optional[CacheRepository] = None
    ):
        self.cache_repo = cache_repo or CacheRepository()
        self.jisho = jisho_service or JishoService(self.cache_repo)
        self.kanji = kanji_service or KanjiService(self.cache_repo)
        self.translation = translation_service or TranslationService(self.cache_repo)
        self.vocab_repo = vocab_repo or VocabRepository()

    def lookup(self, keyword: str) -> Dict[str, Any]:
        """
        Executes unified high-speed search with concurrent parallel fetching:
        - Jisho dictionary match
        - Parallel Kanji breakdown for all unique Kanji
        - Parallel Vietnamese multi-tier translation
        - Local database match status (is_saved, notes, tags)
        """
        keyword = keyword.strip()
        if not keyword:
            return {"keyword": "", "results": []}

        jisho_results = self.jisho.search(keyword)
        # Also search for Kanji characters matching this reading (essential for Hiragana lookups)
        kanji_by_reading = self.kanji.find_kanji_by_reading(keyword)

        if not jisho_results:
            return {
                "keyword": keyword,
                "results": [],
                "kanji_by_reading": kanji_by_reading
            }

        # Collect unique Kanji characters across all results
        all_unique_kanji = list({k for item in jisho_results for k in item.get("kanji_list", [])})

        # Collect English definition batches for translation
        defs_per_item = []
        for item in jisho_results:
            all_defs = []
            for sense in item.get("senses_json", []):
                for ed in sense.get("english_definitions", []):
                    if ed not in all_defs:
                        all_defs.append(ed)
            defs_per_item.append(all_defs[:5])

        # Concurrent parallel processing for Kanji lookups and translations
        kanji_results_map: Dict[str, Any] = {}
        translated_meanings_list: List[List[str]] = [[] for _ in jisho_results]

        with ThreadPoolExecutor(max_workers=8) as executor:
            # Submit Kanji lookups in parallel
            kanji_futures = {k: executor.submit(self.kanji.get_kanji_details, k) for k in all_unique_kanji}
            
            # Submit Translations in parallel
            trans_futures = [executor.submit(self.translation.translate_definitions, defs) for defs in defs_per_item]

            # Gather Kanji results
            for k, fut in kanji_futures.items():
                try:
                    kanji_results_map[k] = fut.result()
                except Exception as e:
                    logger.warning(f"Error resolving Kanji '{k}': {e}")
                    kanji_results_map[k] = {"kanji": k, "meanings": [], "han_viet": ""}

            # Gather Translation results
            for idx, fut in enumerate(trans_futures):
                try:
                    translated_meanings_list[idx] = fut.result()
                except Exception as e:
                    logger.warning(f"Error resolving translation for item {idx}: {e}")
                    translated_meanings_list[idx] = defs_per_item[idx]

        # Assemble final enriched results
        enriched_results = []
        for idx, item in enumerate(jisho_results):
            word = item["word"]
            reading = item["reading"]
            kanji_list = item.get("kanji_list", [])

            kanji_details = [kanji_results_map.get(k, {"kanji": k}) for k in kanji_list]
            if not kanji_details and kanji_by_reading:
                kanji_details = kanji_by_reading

            vietnamese_meanings = translated_meanings_list[idx]

            # Check if saved in local database
            saved_entry = self.vocab_repo.get_by_word(word)

            enriched_results.append({
                "word": word,
                "reading": reading,
                "furigana_json": item.get("furigana_json", []),
                "parts_of_speech": item.get("parts_of_speech", []),
                "senses_json": item.get("senses_json", []),
                "vietnamese_meanings_json": vietnamese_meanings,
                "kanji_data_json": kanji_details,
                "jlpt_level": item.get("jlpt_level", ""),
                "is_common": item.get("is_common", False),
                "is_saved": bool(saved_entry),
                "saved_id": saved_entry["id"] if saved_entry else None,
                "saved_notes": saved_entry.get("notes", "") if saved_entry else "",
                "saved_tags": saved_entry.get("tags", "") if saved_entry else "",
                "saved_status": saved_entry.get("status", "learning") if saved_entry else None,
                "audio_url": saved_entry.get("audio_url", "") if saved_entry else "",
                "audio_file": saved_entry.get("audio_file", "") if saved_entry else "",
                "context_text": saved_entry.get("context_text", "") if saved_entry else "",
                "context_translation": saved_entry.get("context_translation", "") if saved_entry else ""
            })

        return {
            "keyword": keyword,
            "results": enriched_results,
            "kanji_by_reading": kanji_by_reading
        }
