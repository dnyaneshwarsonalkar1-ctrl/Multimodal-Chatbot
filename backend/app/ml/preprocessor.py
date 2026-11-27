import re
import string

# Lightweight, robust NLP preprocessor with zero hard external download dependencies
# Built for deterministic performance across platforms

STOPWORDS = {
    'i', 'me', 'my', 'myself', 'we', 'our', 'ours', 'ourselves', 'you', "you're", "you've",
    "you'll", "you'd", 'your', 'yours', 'yourself', 'yourselves', 'he', 'him', 'his', 'himself',
    'she', "she's", 'her', 'hers', 'herself', 'it', "it's", 'its', 'itself', 'they', 'them',
    'their', 'theirs', 'themselves', 'what', 'which', 'who', 'whom', 'this', 'that', "that'll",
    'these', 'those', 'am', 'is', 'are', 'was', 'were', 'be', 'been', 'being', 'have', 'has',
    'had', 'having', 'do', 'does', 'did', 'doing', 'a', 'an', 'the', 'and', 'but', 'if', 'or',
    'because', 'as', 'until', 'while', 'of', 'at', 'by', 'for', 'with', 'about', 'against',
    'between', 'into', 'through', 'during', 'before', 'after', 'above', 'below', 'to', 'from',
    'up', 'down', 'in', 'out', 'on', 'off', 'over', 'under', 'again', 'further', 'then', 'once',
    'here', 'there', 'when', 'where', 'why', 'how', 'all', 'any', 'both', 'each', 'few', 'more',
    'most', 'other', 'some', 'such', 'no', 'nor', 'not', 'only', 'own', 'same', 'so', 'than',
    'too', 'very', 's', 't', 'can', 'will', 'just', 'don', 'should', "should've", 'now'
}

CONTRACTIONS = {
    "ain't": "am not", "aren't": "are not", "can't": "cannot", "can't've": "cannot have",
    "'cause": "because", "could've": "could have", "couldn't": "could not", "didn't": "did not",
    "doesn't": "does not", "don't": "do not", "hadn't": "had not", "hasn't": "has not",
    "haven't": "have not", "he'd": "he would", "he'll": "he will", "he's": "he is",
    "how'd": "how did", "how'll": "how will", "how's": "how is", "i'd": "i would",
    "i'll": "i will", "i'm": "i am", "i've": "i have", "isn't": "is not", "it'd": "it would",
    "it'll": "it will", "it's": "it is", "let's": "let us", "mightn't": "might not",
    "mustn't": "must not", "shan't": "shall not", "she'd": "she would", "she'll": "she will",
    "she's": "she is", "shouldn't": "should not", "that's": "that is", "there's": "there is",
    "they'd": "they would", "they'll": "they will", "they're": "they are", "they've": "they have",
    "wasn't": "was not", "we'd": "we would", "we'll": "we will", "we're": "we are",
    "we've": "we have", "weren't": "were not", "what'll": "what will", "what're": "what are",
    "what's": "what is", "what've": "what have", "where's": "where is", "who'll": "who will",
    "who's": "who is", "won't": "will not", "wouldn't": "would not", "you'd": "you would",
    "you'll": "you will", "you're": "you are", "you've": "you have"
}

# Rule-based simple lemmatizer / suffix normalizer
SUFFIX_RULES = [
    ('sses', 'ss'),
    ('ies', 'y'),
    ('ing', ''),
    ('ed', ''),
    ('ly', ''),
    ('tion', 'te'),
    ('ment', '')
]

def expand_contractions(text: str) -> str:
    """Expand conversational contractions (e.g. don't -> do not)."""
    pattern = re.compile(r'\b(' + '|'.join(re.escape(k) for k in CONTRACTIONS.keys()) + r')\b', re.IGNORECASE)
    def replace(match):
        return CONTRACTIONS.get(match.group(0).lower(), match.group(0))
    return pattern.sub(replace, text)

def simple_lemmatize(word: str) -> str:
    """Normalize simple suffixes for basic lemmatization without external dictionary bloat."""
    if len(word) <= 3:
        return word
    for suffix, replacement in SUFFIX_RULES:
        if word.endswith(suffix) and len(word) - len(suffix) >= 3:
            return word[:-len(suffix)] + replacement
    if word.endswith('s') and not word.endswith('ss') and len(word) > 3:
        return word[:-1]
    return word

def preprocess_text(text: str, remove_stopwords: bool = False, lemmatize: bool = True) -> str:
    """
    Standard NLP Preprocessing Pipeline:
    1. Case Folding (lowercase)
    2. Contraction Expansion
    3. Punctuation and Special Symbol Stripping
    4. Tokenization
    5. Optional Stopword Filtering
    6. Lemmatization
    """
    if not text or not isinstance(text, str):
        return ""

    # 1. Lowercase
    cleaned = text.lower().strip()

    # 2. Contractions
    cleaned = expand_contractions(cleaned)

    # 3. Strip non-alphanumeric (keep spaces and basic punctuation for math/code if needed)
    cleaned = re.sub(r'[^a-zA-Z0-9\s+=\-*/^]', ' ', cleaned)

    # 4. Tokenize on whitespace
    tokens = [t for t in cleaned.split() if t]

    # 5. Stopword filtering (optional, usually skipped for intent classification to retain interrogatives like 'what', 'how')
    if remove_stopwords:
        tokens = [t for t in tokens if t not in STOPWORDS]

    # 6. Lemmatization
    if lemmatize:
        tokens = [simple_lemmatize(t) for t in tokens]

    return " ".join(tokens)
