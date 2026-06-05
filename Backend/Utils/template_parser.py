# backend/utils/template_parser.py

import pandas as pd
from typing import Dict

def parse_template_excel(path: str) -> Dict[str, Dict[str, int]]:
    df = pd.read_excel(path)

    # -------------------------
    # Normalize column names
    # -------------------------
    df.columns = [c.strip().lower() for c in df.columns]

    column_map = {}

    for c in df.columns:
        if c in ["section", "section name", "section_name"]:
            column_map[c] = "Section"
        elif c in ["bl", "bloom", "bloom level", "bloom_level"]:
            column_map[c] = "BL"
        elif c in ["count", "no of questions", "number", "no_of_questions"]:
            column_map[c] = "Count"

    df = df.rename(columns=column_map)

    # -------------------------
    # Validate template schema
    # -------------------------
    required = {"Section", "BL", "Count"}
    if not required.issubset(df.columns):
        raise ValueError(
            f"Template Excel must contain columns: {required}. "
            f"Found: {list(df.columns)}"
        )

    # -------------------------
    # Build template structure
    # -------------------------
    template: Dict[str, Dict[str, int]] = {}

    for _, row in df.iterrows():
        section = str(row["Section"]).strip().upper()
        bl = str(row["BL"]).strip().upper()
        count = int(row["Count"])

        if not section or not bl or count <= 0:
            continue

        template.setdefault(section, {})
        template[section][bl] = template[section].get(bl, 0) + count

    if not template:
        raise ValueError("Template Excel contains no valid entries")

    return template
