"""Text preprocessing utilities: cleaning, segmentation, tokenization."""
import re
from typing import List
import nltk

nltk.download('punkt', quiet=True)


PG_HEADER_FOOTER_RE = re.compile(r'(^\*\*\*.*?START OF THIS PROJECT GUTENBERG EBOOK.*?$)|(^\*\*\*.*?END OF THIS PROJECT GUTENBERG EBOOK.*?$)', re.M | re.S)


def clean_gutenberg_text(text: str) -> str:
    # remove typical Gutenberg header/footer
    cleaned = PG_HEADER_FOOTER_RE.sub('', text)
    # normalize newlines and whitespace
    cleaned = re.sub(r"\r\n", "\n", cleaned)
    cleaned = re.sub(r"\n{3,}", "\n\n", cleaned)
    cleaned = cleaned.strip()
    return cleaned


def segment_paragraphs(text: str) -> List[str]:
    parts = [p.strip() for p in text.split('\n\n') if p.strip()]
    return parts


def sentence_tokenize(segment: str) -> List[str]:
    return nltk.sent_tokenize(segment)


def word_tokenize(segment: str) -> List[str]:
    return nltk.word_tokenize(segment)
