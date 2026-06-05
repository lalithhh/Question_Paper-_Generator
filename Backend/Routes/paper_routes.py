# backend/routes/paper_routes.py

import os
import io
import zipfile
import logging
import random
from collections import defaultdict
from flask import Blueprint, request, jsonify, send_file

from utils.preprocessing import load_questions_from_qb
from utils.template_parser import parse_template_excel
from utils.reportlab_generator import generate_pdf
from utils.llm_integration import classify_bl_batch
from utils.results_analyzer import generate_full_results

paper_routes = Blueprint("paper_routes", __name__)
logger = logging.getLogger(__name__)

BASE_DIR = os.path.dirname(__file__)
UPLOAD_FOLDER = os.path.join(BASE_DIR, "../static/uploads")
GENERATED_FOLDER = os.path.join(BASE_DIR, "../static/generated")

os.makedirs(GENERATED_FOLDER, exist_ok=True)


@paper_routes.route("/generate-qp", methods=["POST"])
def generate_qp():
    try:
        data = request.json or {}
        num_sets = int(data.get("num_sets", 1))
        verify_with_llm = bool(data.get("verify_with_llm", True))

        logger.info("[GEN] Requested generation of %d set(s)", num_sets)

        # -----------------------------------
        # Locate uploaded files (fixed names)
        # -----------------------------------
        qb_path = os.path.join(UPLOAD_FOLDER, "current_qb.xlsx")
        template_path = os.path.join(UPLOAD_FOLDER, "current_template.xlsx")

        if not os.path.exists(qb_path) or not os.path.exists(template_path):
            return jsonify({"error": "Upload Question Bank and Template first"}), 400

        logger.info("[GEN] Using QB file: %s", qb_path)
        logger.info("[GEN] Using Template file: %s", template_path)

        # -----------------------------------
        # Load Question Bank
        # -----------------------------------
        question_bank = load_questions_from_qb(qb_path)
        logger.info("[GEN] Loaded %d questions from QB", len(question_bank))

        original_bls = [q["bl"] for q in question_bank]

        # -----------------------------------
        # LLM-based BL verification
        # -----------------------------------
        if verify_with_llm:
            logger.info("[LLM] Starting BL verification")
            texts = [q["text"] for q in question_bank]
            predicted = classify_bl_batch(texts)

            for i, q in enumerate(question_bank):
                q["bl"] = predicted[i]

        predicted_bls = [q["bl"] for q in question_bank]

        # -----------------------------------
        # Load Template
        # -----------------------------------
        template = parse_template_excel(template_path)
        logger.info("[GEN] Template loaded: %s", template)

        # -----------------------------------
        # Build BL-wise pools (NO repetition)
        # -----------------------------------
        bl_pools = defaultdict(list)
        for q in question_bank:
            bl_pools[q["bl"]].append(q)

        for bl in bl_pools:
            random.shuffle(bl_pools[bl])

        logger.info(
            "[GEN] BL pools after verification: %s",
            {bl: len(qs) for bl, qs in bl_pools.items()}
        )

        # -----------------------------------
        # LLM-aware feasibility check
        # -----------------------------------
        max_sets = float("inf")
        for section, bl_map in template.items():
            for bl, count in bl_map.items():
                available = len(bl_pools.get(bl, []))
                possible = available // count
                max_sets = min(max_sets, possible)

        if max_sets == 0:
            raise ValueError(
                "Insufficient questions after LLM verification "
                "to generate even one complete set."
            )

        if num_sets > max_sets:
            raise ValueError(
                f"Requested {num_sets} sets, but only {max_sets} set(s) "
                f"can be generated after LLM BL verification."
            )

        generated_bls = []
        zip_buffer = io.BytesIO()

        # -----------------------------------
        # Generate Question Papers
        # -----------------------------------
        with zipfile.ZipFile(zip_buffer, "w", zipfile.ZIP_DEFLATED) as zf:
            for s in range(1, num_sets + 1):
                logger.info("[GEN] Generating Set %d", s)
                sections = []

                for section, bl_map in template.items():
                    sec_qs = []

                    for bl, count in bl_map.items():
                        pool = bl_pools.get(bl, [])

                        logger.info(
                            "[GEN] %s %s - required=%d remaining=%d",
                            section, bl, count, len(pool)
                        )

                        selected = pool[:count]
                        bl_pools[bl] = pool[count:]

                        for q in selected:
                            generated_bls.append(q["bl"])
                            logger.debug("[GEN][Q] %s", q["text"])

                        sec_qs.extend(selected)

                    sections.append({
                        "section": section,
                        "questions": sec_qs
                    })

                pdf_name = f"QuestionPaper_Set{s}.pdf"
                pdf_path = os.path.join(GENERATED_FOLDER, pdf_name)
                generate_pdf(pdf_path, sections, title=f"Question Paper Set {s}")
                zf.write(pdf_path, arcname=pdf_name)

        # -----------------------------------
        # Save ZIP
        # -----------------------------------
        zip_path = os.path.join(GENERATED_FOLDER, "QuestionPapers.zip")
        with open(zip_path, "wb") as f:
            f.write(zip_buffer.getvalue())

        # -----------------------------------
        # Results & Analytics
        # -----------------------------------
        results_dir = os.path.join(GENERATED_FOLDER, "results")
        results = generate_full_results(
            original_bls,
            predicted_bls,
            generated_bls,
            results_dir
        )

        with zipfile.ZipFile(zip_path, "a", zipfile.ZIP_DEFLATED) as zf:
            zf.write(results["confusion_matrix"], "results/confusion_matrix.png")
            zf.write(results["bl_distribution"], "results/bl_distribution.png")
            zf.write(results["metrics_json"], "results/metrics.json")

        logger.info("[GEN] Question Paper generation completed successfully")
        return send_file(zip_path, as_attachment=True)

    except Exception as e:
        logger.exception("[ERROR] QP generation failed")
        return jsonify({"error": str(e)}), 500
