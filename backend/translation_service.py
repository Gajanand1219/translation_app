import logging
import os
import threading
from huggingface_hub import hf_hub_download, login
from llama_cpp import Llama
from langdetect import detect

logger = logging.getLogger(__name__)

# User provided token
HF_TOKEN = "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"

# Language mapping from codes to full names for the prompt
LANG_MAP = {
    'af': 'Afrikaans', 'sq': 'Albanian', 'am': 'Amharic', 'ar': 'Arabic', 'hy': 'Armenian',
    'az': 'Azerbaijani', 'eu': 'Basque', 'be': 'Belarusian', 'bn': 'Bengali', 'bs': 'Bosnian',
    'bg': 'Bulgarian', 'ca': 'Catalan', 'ceb': 'Cebuano', 'ny': 'Chichewa', 'zh-CN': 'Chinese (Simplified)',
    'zh-TW': 'Chinese (Traditional)', 'co': 'Corsican', 'hr': 'Croatian', 'cs': 'Czech', 'da': 'Danish',
    'nl': 'Dutch', 'en': 'English', 'eo': 'Esperanto', 'et': 'Estonian', 'tl': 'Filipino',
    'fi': 'Finnish', 'fr': 'French', 'fy': 'Frisian', 'gl': 'Galician', 'ka': 'Georgian',
    'de': 'German', 'el': 'Greek', 'gu': 'Gujarati', 'ht': 'Haitian Creole', 'ha': 'Hausa',
    'haw': 'Hawaiian', 'iw': 'Hebrew', 'hi': 'Hindi', 'hmn': 'Hmong', 'hu': 'Hungarian',
    'is': 'Icelandic', 'ig': 'Igbo', 'id': 'Indonesian', 'ga': 'Irish', 'it': 'Italian',
    'ja': 'Japanese', 'jw': 'Javanese', 'kn': 'Kannada', 'kk': 'Kazakh', 'km': 'Khmer',
    'rw': 'Kinyarwanda', 'ko': 'Korean', 'ku': 'Kurdish (Kurmanji)', 'ky': 'Kyrgyz', 'lo': 'Lao',
    'la': 'Latin', 'lv': 'Latvian', 'lt': 'Lithuanian', 'lb': 'Luxembourgish', 'mk': 'Macedonian',
    'mg': 'Malagasy', 'ms': 'Malay', 'ml': 'Malayalam', 'mt': 'Maltese', 'mi': 'Maori',
    'mr': 'Marathi', 'mn': 'Mongolian', 'my': 'Myanmar (Burmese)', 'ne': 'Nepali', 'no': 'Norwegian',
    'or': 'Odia (Oriya)', 'ps': 'Pashto', 'fa': 'Persian', 'pl': 'Polish', 'pt': 'Portuguese',
    'pa': 'Punjabi', 'ro': 'Romanian', 'ru': 'Russian', 'sm': 'Samoan', 'gd': 'Scots Gaelic',
    'sr': 'Serbian', 'st': 'Sesotho', 'sn': 'Shona', 'sd': 'Sindhi', 'si': 'Sinhala',
    'sk': 'Slovak', 'sl': 'Slovenian', 'so': 'Somali', 'es': 'Spanish', 'su': 'Sundanese',
    'sw': 'Swahili', 'sv': 'Swedish', 'tg': 'Tajik', 'ta': 'Tamil', 'tt': 'Tatar',
    'te': 'Telugu', 'th': 'Thai', 'tr': 'Turkish', 'tk': 'Turkmen', 'uk': 'Ukrainian',
    'ur': 'Urdu', 'ug': 'Uyghur', 'uz': 'Uzbek', 'vi': 'Vietnamese', 'cy': 'Welsh',
    'xh': 'Xhosa', 'yi': 'Yiddish', 'yo': 'Yoruba', 'zu': 'Zulu'
}

class TranslationService:
    def __init__(self):
        self.model = None
        self.is_loaded = False
        self.loading_lock = threading.Lock()
        self.translate_lock = threading.Lock()
        self.model_path = None
        
        if HF_TOKEN:
            try:
                login(token=HF_TOKEN)
                logger.info("Logged into Hugging Face Hub successfully.")
            except Exception as e:
                logger.warning(f"HF Login failed: {e}")

    def load_model(self):
        with self.loading_lock:
            if self.is_loaded:
                return
            
            # Using official Tencent Q4_K_M version which is much more stable 
            # and compatible with llama-cpp-python's current engine.
            variant = {
                "repo": "tencent/HY-MT1.5-1.8B-GGUF",
                "file": "HY-MT1.5-1.8B-Q4_K_M.gguf"
            }
            
            try:
                logger.info(f"Downloading official stable model: {variant['file']}...")
                self.model_path = hf_hub_download(
                    repo_id=variant['repo'],
                    filename=variant['file'],
                    token=HF_TOKEN
                )
                
                logger.info(f"Model downloaded to {self.model_path}. Initializing Llama...")
                self.model = Llama(
                    model_path=self.model_path,
                    n_ctx=2048,
                    n_threads=os.cpu_count() or 4,
                    verbose=False
                )
                self.is_loaded = True
                logger.info(f"Official Hy-MT1.5 (Q4_K_M) loaded successfully.")
            except Exception as e:
                logger.error(f"Failed to load official model: {e}")
                self.is_loaded = False

    def translate(self, text: str, source_lang: str, target_lang: str) -> dict:
        if not text.strip():
            return {"text": "", "detected": source_lang}

        if not self.is_loaded:
            self.load_model()
            if not self.is_loaded:
                return {"text": "Error: Local model could not be loaded. Please check logs.", "detected": source_lang}

        with self.translate_lock: # Ensure only one translation happens at a time
            try:
                detected_lang = source_lang
                if source_lang == 'auto':
                    try:
                        detected_lang = detect(text)
                    except:
                        detected_lang = 'en'

                target_lang_name = LANG_MAP.get(target_lang, target_lang)
                prompt = f"Translate the following segment into {target_lang_name}, without additional explanation：{text}"
                
                logger.info(f"Local Inference: '{text[:20]}...' -> {target_lang_name}")
                
                response = self.model(
                    prompt,
                    max_tokens=1024,
                    stop=["\n", "："],
                    echo=False
                )
                
                result = response['choices'][0]['text'].strip()
                
                return {
                    "text": result,
                    "detected": detected_lang
                }
                
            except Exception as e:
                logger.error(f"Translation failed: {e}")
                return {
                    "text": f"Error during translation: {str(e)}",
                    "detected": source_lang
                }

translation_service = TranslationService()
