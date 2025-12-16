"""Heuristic labeling methods to distinguish narrator and character segments."""
import re
from typing import Tuple


QUOTE_MARKERS = ['"', "'", '“', '”', '‚', '‘']
EM_DASHS = ['—', '–', '-']


def label_segment_by_heuristic(text: str, min_frac_dialogue: float = 0.3, min_quote_marks: int = 2, min_em_dashes: int = 2) -> Tuple[str, float]:
    """Return (label, confidence).

    Improved heuristic rules (sentence-level checks) with adjustable thresholds:
    - If a substantial fraction of sentences appear to be dialogue (quotes or starting dash), label as 'character'.
    - Thresholds can be tuned via parameters (use mode helpers below).
    - Otherwise label as 'narrator'.
    """
    t = text.strip()
    if not t:
        return 'narrator', 0.5

    # quick checks
    num_quote_marks = sum(t.count(q) for q in QUOTE_MARKERS)
    num_em_dashes = sum(t.count(d) for d in EM_DASHS)

    # sentence-level test using simple split (avoids heavy NLP dependency)
    sentences = re.split(r'[\.!\?]\s+', t)
    if not sentences:
        sentences = [t]

    dialogue_sentences = 0
    for s in sentences:
        s_strip = s.strip()
        # starts with a dash/em-dash -> likely dialogue
        if re.match(r'^[\s\-—–]+\w', s_strip):
            dialogue_sentences += 1
            continue
        # contains quoted substring with at least two words inside
        if re.search(r'["“”\'\']\s*\w+(?:\s+\w+)+\s*["“”\'\']', s_strip):
            dialogue_sentences += 1
            continue
        # pattern speaker: "text" or Name: "text"
        if re.search(r"\b\w+\s*:\s*[\"'“”].+", s_strip):
            dialogue_sentences += 1
            continue

    frac_dialogue = dialogue_sentences / max(1, len(sentences))

    # heuristics to decide using adjustable thresholds
    if frac_dialogue >= min_frac_dialogue or num_quote_marks >= min_quote_marks or num_em_dashes >= min_em_dashes:
        # higher confidence if many markers found
        conf = 0.9 if (num_quote_marks >= (min_quote_marks * 2) or num_em_dashes >= (min_em_dashes * 2) or frac_dialogue >= (min_frac_dialogue * 2)) else 0.8
        return 'character', conf

    # fallback narrator
    return 'narrator', 0.6


def label_segment_with_mode(text: str, mode: str = 'default') -> Tuple[str, float]:
    """Convenience wrapper that supports modes: 'default', 'aggressive', 'conservative'.

    - 'aggressive' lowers thresholds to favor labeling 'character'
    - 'conservative' raises thresholds to favor labeling 'narrator'
    """
    if mode == 'aggressive':
        return label_segment_by_heuristic(text, min_frac_dialogue=0.15, min_quote_marks=1, min_em_dashes=1)
    if mode == 'conservative':
        return label_segment_by_heuristic(text, min_frac_dialogue=0.5, min_quote_marks=3, min_em_dashes=3)
    # default
    return label_segment_by_heuristic(text)