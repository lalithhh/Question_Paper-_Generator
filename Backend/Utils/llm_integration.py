"""
Robust Bloom's Level (BL) classifier using Gemini LLM.

✔ Handles list of strings OR list of objects
✔ Strips markdown
✔ Normalizes K/C/Ap/An/Ev/Sy → BL1–BL5
✔ Hard-fails on invalid LLM output
"""

import json
import logging
import re
from typing import List

from utils.gemini_client import generate_text, is_available

logger = logging.getLogger(__name__)

# -----------------------------
# Bloom Normalization
# -----------------------------
BLOOM_MAP = {
    "K": "BL1",
    "C": "BL2",
    "AP": "BL3",
    "AN": "BL4",
    "EV": "BL5",
    "SY": "BL6",
}

VALID_KEYS = set(BLOOM_MAP.keys())

# -----------------------------
# Helpers
# -----------------------------
def _strip_markdown(text: str) -> str:
    text = text.strip()
    if text.startswith("```"):
        text = re.sub(r"^```[a-zA-Z]*", "", text)
        text = re.sub(r"```$", "", text)
    return text.strip()


def _extract_label(item) -> str:
    """
    Supports:
    - "K"
    - {"classification": "K"}
    """
    if isinstance(item, str):
        return item.strip().upper()

    if isinstance(item, dict):
        val = item.get("classification") or item.get("bl")
        if not val:
            raise ValueError(f"Missing classification key: {item}")
        return str(val).strip().upper()

    raise ValueError(f"Unsupported LLM item type: {item}")


# -----------------------------
# Main Classifier
# -----------------------------
def classify_bl_batch(texts: List[str]) -> List[str]:
    if not texts:
        return []

    if not is_available():
        raise RuntimeError("Gemini API not available")

    logger.info("[LLM] Starting BL verification")
    logger.info(f"[LLM] Received {len(texts)} questions for BL classification")

    prompt = (
        "Classify each question using Bloom's Taxonomy.\n"
        "Return ONLY a JSON array.\n\n"
        "Allowed labels:\n"
        "K, C, Ap, An, Ev, Sy\n\n"
        "Questions:\n"
    )

    for i, q in enumerate(texts, 1):
        prompt += f"{i}. {q}\n"

    try:
        raw = generate_text(prompt)

        logger.info("[LLM] Raw Gemini response:")
        logger.info(raw)

        cleaned = _strip_markdown(raw)

        logger.info("[LLM] Cleaned Gemini response:")
        logger.info(cleaned)

        arr = json.loads(cleaned)

        if not isinstance(arr, list):
            raise ValueError("LLM output is not a list")

        if len(arr) != len(texts):
            raise ValueError(
                f"LLM returned {len(arr)} labels for {len(texts)} questions"
            )

        normalized = []

        for item in arr:
            label = _extract_label(item)

            if label not in VALID_KEYS:
                raise ValueError(f"Invalid Bloom label: {label}")

            normalized.append(BLOOM_MAP[label])

        return normalized

    except Exception as e:
        logger.exception("[LLM] Hard failure – no fallback allowed")
        raise RuntimeError("LLM failed – generation aborted") from e
