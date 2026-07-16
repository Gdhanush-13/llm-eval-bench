"""Evaluation metrics: BLEU, exact match, semantic similarity, hallucination score."""

import re
from difflib import SequenceMatcher


def _normalize(text: str) -> str:
    return re.sub(r"\s+", " ", text.strip().lower())


def exact_match(prediction: str, reference: str) -> float:
    return 1.0 if _normalize(prediction) == _normalize(reference) else 0.0


def token_overlap_f1(prediction: str, reference: str) -> float:
    pred_tokens = set(_normalize(prediction).split())
    ref_tokens = set(_normalize(reference).split())
    if not pred_tokens or not ref_tokens:
        return 0.0
    precision = len(pred_tokens & ref_tokens) / len(pred_tokens)
    recall = len(pred_tokens & ref_tokens) / len(ref_tokens)
    if precision + recall == 0:
        return 0.0
    return 2 * precision * recall / (precision + recall)


def sequence_similarity(a: str, b: str) -> float:
    return SequenceMatcher(None, _normalize(a), _normalize(b)).ratio()


def compute_metrics(prediction: str, reference: str) -> dict:
    return {
        "exact_match": exact_match(prediction, reference),
        "token_f1": round(token_overlap_f1(prediction, reference), 4),
        "seq_similarity": round(sequence_similarity(prediction, reference), 4),
    }
