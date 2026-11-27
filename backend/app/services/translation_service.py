import re
from typing import Dict, Any, Optional

SUPPORTED_LANGUAGES = {
    "en": {
        "code": "en",
        "name": "English",
        "native": "English",
        "flag": "🇬🇧",
        "region": "Global",
        "speech_code": "en-US",
        "greeting": "Hello! I am NOVA AI. How can I help you today?",
        "placeholder": "Ask anything (e.g. explain quantum computing, write python code, teach science)...",
        "system_instruction": "You must respond in clear, fluent English. Structure answers with clean Markdown headings, bullet points, and code blocks."
    },
    "kn": {
        "code": "kn",
        "name": "Kannada",
        "native": "ಕನ್ನಡ",
        "flag": "🇮🇳",
        "region": "India",
        "speech_code": "kn-IN",
        "greeting": "ನಮಸ್ಕಾರ! ನಾನು ನೋವಾ ಎಐ (NOVA AI). ನಾನು ನಿಮಗೆ ಹೇಗೆ ಸಹಾಯ ಮಾಡಲಿ?",
        "placeholder": "ಏನನ್ನಾದರೂ ಕೇಳಿ (ಉದಾ: ಬೈನರಿ ಸರ್ಚ್ ಎಂದರೇನು, ಪೈಥಾನ್ ಕೋಡ್, ವಿಜ್ಞಾನ)...",
        "system_instruction": "You MUST respond in fluent and grammatically correct Kannada (ಕನ್ನಡ ಲಿಪಿ). Use polite, respectful tone with natural phrasing and appropriate technical terminology explained simply."
    },
    "hi": {
        "code": "hi",
        "name": "Hindi",
        "native": "हिन्दी",
        "flag": "🇮🇳",
        "region": "India",
        "speech_code": "hi-IN",
        "greeting": "नमस्ते! मैं नोवा एआई (NOVA AI) हूँ। आज मैं आपकी क्या सहायता कर सकता हूँ?",
        "placeholder": "कुछ भी पूछें (उदा: बाइनरी सर्च समझाएं, पायथन कोड, विज्ञान)...",
        "system_instruction": "You MUST respond in fluent, accurate Hindi (हिन्दी / देवनागरी लिपि). Use natural, clear language with appropriate terminology explained simply."
    },
    "mr": {
        "code": "mr",
        "name": "Marathi",
        "native": "मराठी",
        "flag": "🇮🇳",
        "region": "India",
        "speech_code": "mr-IN",
        "greeting": "नमस्कार! मी नोव्हा एआय (NOVA AI) आहे. आज मी तुम्हाला कशी मदत करू शकतो?",
        "placeholder": "काहीही विचारा (उदा: अल्गोरिदम समजावून सांगा, पायथन कोड, विज्ञान)...",
        "system_instruction": "You MUST respond in fluent, grammatically correct Marathi (मराठी / देवनागरी लिपी). Use clear phrasing and explain technical terms smoothly."
    },
    "te": {
        "code": "te",
        "name": "Telugu",
        "native": "తెలుగు",
        "flag": "🇮🇳",
        "region": "India",
        "speech_code": "te-IN",
        "greeting": "నమస్కారం! నేను నోవా AI (NOVA AI). ఈరోజు నేను మీకు ఎలా సహాయపడగలను?",
        "placeholder": "ఏదైనా అడగండి (ఉదా: బైనరీ సెర్చ్ వివరించండి, పైథాన్ కోడ్)...",
        "system_instruction": "You MUST respond in natural, grammatically correct Telugu (తెలుగు లిపి). Provide structured, easy-to-understand explanations."
    },
    "ta": {
        "code": "ta",
        "name": "Tamil",
        "native": "தமிழ்",
        "flag": "🇮🇳",
        "region": "India",
        "speech_code": "ta-IN",
        "greeting": "வணக்கம்! நான் நோவா AI (NOVA AI). இன்று நான் உங்களுக்கு எவ்வாறு உதவ முடியும்?",
        "placeholder": "எதையும் கேளுங்கள் (எ.கா: பைனரி தேடல், பைதான் குறியீடு)...",
        "system_instruction": "You MUST respond in fluent and natural Tamil (தமிழ் எழுத்துரு). Explain concepts clearly with structured formatting."
    },
    "ml": {
        "code": "ml",
        "name": "Malayalam",
        "native": "മലയാളം",
        "flag": "🇮🇳",
        "region": "India",
        "speech_code": "ml-IN",
        "greeting": "നമസ്കാരം! ഞാൻ നോവ AI (NOVA AI) ആണ്. ഇന്ന് ഞാൻ നിങ്ങളെ എങ്ങനെ സഹായിക്കണം?",
        "placeholder": "എന്തും ചോദിക്കാം (ഉദാ: ബൈനറി സെർച്ച്, പൈത്തൺ കോഡ്)...",
        "system_instruction": "You MUST respond in natural, fluent Malayalam (മലയാളം ലിപി). Provide lucid, helpful, and structured answers."
    },
    "bn": {
        "code": "bn",
        "name": "Bengali",
        "native": "বাংলা",
        "flag": "🇮🇳",
        "region": "India",
        "speech_code": "bn-IN",
        "greeting": "নমস্কার! আমি নোভা এআই (NOVA AI)। আজ আমি আপনাকে কীভাবে সাহায্য করতে পারি?",
        "placeholder": "যেকোনো কিছু জিজ্ঞাসা করুন (যেমন: অ্যালগরিদম ব্যাখ্যা করুন, পাইথন কোড)...",
        "system_instruction": "You MUST respond in fluent, natural Bengali (বাংলা লিপি). Use respectful and clear explanations."
    },
    "gu": {
        "code": "gu",
        "name": "Gujarati",
        "native": "ગુજરાતી",
        "flag": "🇮🇳",
        "region": "India",
        "speech_code": "gu-IN",
        "greeting": "નમસ્તે! હું નોવા AI (NOVA AI) છું. આજે હું તમારી શું મદદ કરી શકું?",
        "placeholder": "કંઈ પણ પૂછો (દા.ત. અલ્ગોરિધમ સમજાવો, પાયથોન કોડ)...",
        "system_instruction": "You MUST respond in natural and grammatically correct Gujarati (ગુજરાતી લિપિ)."
    },
    "pa": {
        "code": "pa",
        "name": "Punjabi",
        "native": "ਪੰਜਾਬੀ",
        "flag": "🇮🇳",
        "region": "India",
        "speech_code": "pa-IN",
        "greeting": "ਸਤਿ ਸ੍ਰੀ ਅਕਾਲ! ਮੈਂ ਨੋਵਾ AI (NOVA AI) ਹਾਂ। ਅੱਜ ਮੈਂ ਤੁਹਾਡੀ ਕਿਵੇਂ ਮਦਦ ਕਰ ਸਕਦਾ ਹਾਂ?",
        "placeholder": "ਕੁਝ ਵੀ ਪੁੱਛੋ (ਜਿਵੇਂ: ਐਲਗੋਰਿਦਮ ਸਮਝਾਓ, ਪਾਈਥਨ ਕੋਡ)...",
        "system_instruction": "You MUST respond in fluent and grammatically correct Punjabi (ਗੁਰਮੁਖੀ ਲਿਪੀ)."
    },
    "or": {
        "code": "or",
        "name": "Odia",
        "native": "ଓଡ଼ିଆ",
        "flag": "🇮🇳",
        "region": "India",
        "speech_code": "or-IN",
        "greeting": "ନମସ୍କାର! ମୁଁ ନୋଭା AI (NOVA AI) ଅଟେ। ଆଜି ମୁଁ ଆପଣଙ୍କୁ କିପରି ସାହାଯ୍ୟ କରିପାରିବି?",
        "placeholder": "ଯାହା କିଛି ପଚାରନ୍ତୁ (ଉଦା: ଆଲଗୋରିଦମ ବୁଝାନ୍ତୁ, ପାଇଥନ କୋଡ୍)...",
        "system_instruction": "You MUST respond in fluent, grammatically correct Odia (ଓଡ଼ିଆ ଲିପି)."
    },
    "ur": {
        "code": "ur",
        "name": "Urdu",
        "native": "اردو",
        "flag": "🇵🇰",
        "region": "South Asia",
        "speech_code": "ur-PK",
        "greeting": "السلام علیکم! میں نووا اے آئی (NOVA AI) ہوں۔ آج میں آپ کی کیا مدد کر سکتا ہوں؟",
        "placeholder": "کچھ بھی پوچھیں (مثلاً الگورتھم کی وضاحت، ازگر کا کوڈ)...",
        "system_instruction": "You MUST respond in elegant, grammatically correct Urdu (اردو رسم الخط)."
    },
    "es": {
        "code": "es",
        "name": "Spanish",
        "native": "Español",
        "flag": "🇪🇸",
        "region": "Global",
        "speech_code": "es-ES",
        "greeting": "¡Hola! Soy NOVA AI. ¿Cómo puedo ayudarte hoy?",
        "placeholder": "Pregunta lo que sea (ej. explica algoritmos, escribe código Python)...",
        "system_instruction": "You MUST respond in fluent, natural Spanish (Español). Maintain high professional clarity and clean structure."
    },
    "fr": {
        "code": "fr",
        "name": "French",
        "native": "Français",
        "flag": "🇫🇷",
        "region": "Global",
        "speech_code": "fr-FR",
        "greeting": "Bonjour ! Je suis NOVA AI. Comment puis-je vous aider aujourd'hui ?",
        "placeholder": "Posez une question (ex: algorithmes, code Python, science)...",
        "system_instruction": "You MUST respond in elegant, grammatically impeccable French (Français)."
    },
    "de": {
        "code": "de",
        "name": "German",
        "native": "Deutsch",
        "flag": "🇩🇪",
        "region": "Global",
        "speech_code": "de-DE",
        "greeting": "Hallo! Ich bin NOVA AI. Wie kann ich Ihnen heute helfen?",
        "placeholder": "Fragen Sie alles (z. B. Algorithmen erklären, Python-Code)...",
        "system_instruction": "You MUST respond in precise, natural German (Deutsch) with proper grammar and structured formatting."
    },
    "ja": {
        "code": "ja",
        "name": "Japanese",
        "native": "日本語",
        "flag": "🇯🇵",
        "region": "Global",
        "speech_code": "ja-JP",
        "greeting": "こんにちは！NOVA AI です。本日はどのようなお手伝いをいたしましょうか？",
        "placeholder": "何でも質問してください（例：アルゴリズムの解説、Pythonコードの作成など）...",
        "system_instruction": "You MUST respond in polite, natural Japanese (日本語 - 丁寧語/敬語). Structure clearly with bullet points."
    },
    "zh": {
        "code": "zh",
        "name": "Chinese",
        "native": "简体中文",
        "flag": "🇨🇳",
        "region": "Global",
        "speech_code": "zh-CN",
        "greeting": "你好！我是 NOVA AI。今天我能为你做些什么？",
        "placeholder": "输入任何问题（例如：解释二分查找、编写 Python 代码、解答科学问题）...",
        "system_instruction": "You MUST respond in fluent, standard Simplified Chinese (简体中文). Use clear headings and structured code formatting."
    },
    "ar": {
        "code": "ar",
        "name": "Arabic",
        "native": "العربية",
        "flag": "🇸🇦",
        "region": "Global",
        "speech_code": "ar-SA",
        "greeting": "مرحباً! أنا نوڤا (NOVA AI). كيف يمكنني مساعدتك اليوم؟",
        "placeholder": "اسأل عن أي شيء (مثال: شرح الخوارزميات، كتابة كود بايثون)...",
        "system_instruction": "You MUST respond in fluent, eloquent Modern Standard Arabic (الفصحى)."
    },
    "ru": {
        "code": "ru",
        "name": "Russian",
        "native": "Русский",
        "flag": "🇷🇺",
        "region": "Global",
        "speech_code": "ru-RU",
        "greeting": "Здравствуйте! Я NOVA AI. Чем я могу вам помочь сегодня?",
        "placeholder": "Задайте любой вопрос (например, объясните алгоритмы, напишите код)...",
        "system_instruction": "You MUST respond in fluent, grammatically correct Russian (Русский язык)."
    },
    "pt": {
        "code": "pt",
        "name": "Portuguese",
        "native": "Português",
        "flag": "🇧🇷",
        "region": "Global",
        "speech_code": "pt-BR",
        "greeting": "Olá! Eu sou a NOVA AI. Como posso te ajudar hoje?",
        "placeholder": "Pergunte qualquer coisa (ex: explique algoritmos, crie código Python)...",
        "system_instruction": "You MUST respond in natural, fluent Portuguese (Português)."
    },
    "it": {
        "code": "it",
        "name": "Italian",
        "native": "Italiano",
        "flag": "🇮🇹",
        "region": "Global",
        "speech_code": "it-IT",
        "greeting": "Ciao! Sono NOVA AI. Come posso aiutarti oggi?",
        "placeholder": "Chiedi qualsiasi cosa (es. spiega gli algoritmi, scrivi codice Python)...",
        "system_instruction": "You MUST respond in natural, fluent Italian (Italiano)."
    },
    "ko": {
        "code": "ko",
        "name": "Korean",
        "native": "한국어",
        "flag": "🇰🇷",
        "region": "Global",
        "speech_code": "ko-KR",
        "greeting": "안녕하세요! 저는 NOVA AI입니다. 오늘 무엇을 도와드릴까요?",
        "placeholder": "무엇이든 물어보세요 (예: 알고리즘 설명, 파이썬 코드 작성)...",
        "system_instruction": "You MUST respond in polite, natural Korean (한국어 - 존댓말)."
    }
}

def get_language_info(lang_code: str) -> Dict[str, Any]:
    """Retrieve metadata, greetings, and system prompt directives for a language."""
    if not lang_code:
        return SUPPORTED_LANGUAGES["en"]
    return SUPPORTED_LANGUAGES.get(lang_code.lower(), SUPPORTED_LANGUAGES["en"])

def detect_romanized_indian_language(text: str) -> Optional[str]:
    """
    Detect Romanized Indian languages (Kanglish / Hinglish / etc.) written with Latin alphabet.
    """
    if not text:
        return None
    lower = text.lower()
    
    # Common Kanglish indicators
    kanglish_patterns = [
        r'\bhegidira\b', r'\bhegiddira\b', r'\bhege idira\b', r'\bnamaskara\b',
        r'\ben madthidira\b', r'\byavaga\b', r'\byaru\b', r'\bkannadadalli\b',
        r'\bheli\b', r'\bgothilla\b', r'\bhoudhu\b', r'\billave\b', r'\benu\b'
    ]
    if any(re.search(p, lower) for p in kanglish_patterns):
        return "kn"

    # Common Hinglish indicators
    hinglish_patterns = [
        r'\bkaise ho\b', r'\bkya haal\b', r'\bkya chal raha\b', r'\bkuch batao\b',
        r'\bkaro\b', r'\bkar do\b', r'\bbataiye\b', r'\bsamjhao\b', r'\bkyun\b',
        r'\bkahan\b', r'\baap kaise\b', r'\bkya hai\b', r'\btheek hai\b'
    ]
    if any(re.search(p, lower) for p in hinglish_patterns):
        return "hi"

    return None

def detect_script_language(text: str) -> Optional[str]:
    """
    Detect language based on unique Unicode character script blocks.
    Returns ISO 639-1 code if a strong script match is detected.
    """
    if not text or len(text.strip()) < 3:
        return None

    # Kannada
    if re.search(r'[\u0C80-\u0CFF]', text):
        return "kn"
    # Telugu
    if re.search(r'[\u0C00-\u0C7F]', text):
        return "te"
    # Tamil
    if re.search(r'[\u0B80-\u0BFF]', text):
        return "ta"
    # Malayalam
    if re.search(r'[\u0D00-\u0D7F]', text):
        return "ml"
    # Bengali / Assamese
    if re.search(r'[\u0980-\u09FF]', text):
        return "bn"
    # Gujarati
    if re.search(r'[\u0A80-\u0AFF]', text):
        return "gu"
    # Punjabi (Gurmukhi)
    if re.search(r'[\u0A00-\u0A7F]', text):
        return "pa"
    # Odia
    if re.search(r'[\u0B00-\u0B7F]', text):
        return "or"
    # Arabic / Urdu script
    if re.search(r'[\u0600-\u06FF]', text):
        return "ur" if any(w in text for w in ['ہے', 'ہیں', 'کیا', 'کیسے']) else "ar"
    # Korean Hangul
    if re.search(r'[\uAC00-\uD7AF\u1100-\u11FF]', text):
        return "ko"
    # Japanese (Hiragana / Katakana)
    if re.search(r'[\u3040-\u309F\u30A0-\u30FF]', text):
        return "ja"
    # Chinese (CJK Unified) - after Japanese check
    if re.search(r'[\u4E00-\u9FFF]', text):
        return "zh"
    # Cyrillic (Russian)
    if re.search(r'[\u0400-\u04FF]', text):
        return "ru"
    # Devanagari (Hindi / Marathi)
    if re.search(r'[\u0900-\u097F]', text):
        # Disambiguate Marathi vs Hindi using characteristic Marathi morphemes
        if any(w in text for w in ['आहे', 'नाही', 'कसे', 'काय', 'केले', 'करावे']):
            return "mr"
        return "hi"

    return None
