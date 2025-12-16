"""Feature extraction for text segments."""
from collections import Counter
import string
from typing import Dict

PRONOUNS = set(['i', 'me', 'we', 'us', 'you', 'he', 'she', 'they', 'them', 'him', 'her'])


def compute_basic_features(text: str) -> Dict[str, float]:
    tokens = [t for t in text.split() if t]
    words = [w.strip(string.punctuation) for w in tokens if w.strip(string.punctuation)]
    sentences = [s for s in text.split('.') if s.strip()]
    num_tokens = len(tokens)
    num_words = len(words)

    avg_sentence_length = (num_words / len(sentences)) if sentences else num_words
    num_dialogue_markers = text.count('"') + text.count('—') + text.count('-')
    lexical_diversity = (len(set(words)) / num_words) if num_words else 0.0
    punctuation_count = sum(1 for c in text if c in string.punctuation)
    punctuation_ratio = punctuation_count / max(1, len(text))
    pronoun_count = sum(1 for w in words if w.lower() in PRONOUNS)
    pronoun_ratio = pronoun_count / max(1, num_words)

    # verb_density placeholder (requires POS tagger for accuracy)
    verb_density = 0.0

    return {
        'avg_sentence_length': float(avg_sentence_length),
        'num_dialogue_markers': int(num_dialogue_markers),
        'verb_density': float(verb_density),
        'lexical_diversity': float(lexical_diversity),
        'segment_length_words': int(num_words),
        'punctuation_ratio': float(punctuation_ratio),
        'pronoun_ratio': float(pronoun_ratio),
        'ner_ratio': 0.0
    }
