import os
import hashlib
import pandas as pd
import re

_BL_RE = re.compile(r"\bBL[1-6]\b", re.IGNORECASE)

def _normalize_bl(bl):
    m = _BL_RE.search(str(bl))
    return m.group(0).upper() if m else "BL1"

def _make_id(text):
    return hashlib.sha1(text.strip().lower().encode()).hexdigest()

def load_questions_from_qb(path):
    df = pd.read_excel(path)
    df.columns = [c.strip().lower() for c in df.columns]

    q_col = next(c for c in df.columns if "question" in c)
    bl_col = next(c for c in df.columns if "bl" in c or "bloom" in c)

    questions = []
    for _, r in df.iterrows():
        text = str(r[q_col]).strip()
        if not text:
            continue
        questions.append({
            "id": _make_id(text),
            "text": text,
            "bl": _normalize_bl(r[bl_col])
        })

    return questions
