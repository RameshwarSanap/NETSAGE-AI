import csv
from pathlib import Path
from datetime import datetime


# =========================================================
# PATHS
# =========================================================

BASE_DIR = Path(__file__).resolve().parent.parent

EVALUATION_FILE = (
    BASE_DIR / "results" / "evaluation_results.csv"
)

REVIEW_FILE = (
    BASE_DIR / "results" / "human_review.csv"
)

AUDIT_FILE = (
    BASE_DIR / "results" / "audit_log.csv"
)


# =========================================================
# LOAD CSV
# =========================================================

def load_csv(file_path):

    if not file_path.exists():
        raise FileNotFoundError(
            f"File not found:\n{file_path}"
        )

    with open(
        file_path,
        "r",
        encoding="utf-8",
        newline=""
    ) as file:

        return list(csv.DictReader(file))


# =========================================================
# CREATE AUDIT LOG
# =========================================================

def create_audit_log(evaluation, reviews):

    review_map = {
        row["case_id"]: row
        for row in reviews
    }

    audit_records = []

    for result in evaluation:

        case_id = result["case_id"]

        review = review_map.get(
            case_id,
            {}
        )

        audit_records.append({

            "audit_timestamp":
                datetime.now().strftime(
                    "%Y-%m-%d %H:%M:%S"
                ),

            "case_id":
                case_id,

            "diagnosis_source":
                result["diagnosis_source"],

            "confidence":
                result["confidence"],

            "expected_fault":
                result["expected_fault"],

            "ai_diagnosis":
                result["predicted_fault"],

            "evaluation_result":
                result["correct"],

            "next_command":
                result["next_command"],

            "severity":
                result["severity"],

            "human_decision":
                review.get(
                    "review_decision",
                    "Not Reviewed"
                ),

            "corrected_diagnosis":
                review.get(
                    "corrected_diagnosis",
                    ""
                ),

            "human_comment":
                review.get(
                    "review_comment",
                    ""
                ),

            "review_timestamp":
                review.get(
                    "review_timestamp",
                    ""
                )
        })

    return audit_records


# =========================================================
# SAVE AUDIT LOG
# =========================================================

def save_audit_log(records):

    fieldnames = [

        "audit_timestamp",

        "case_id",

        "diagnosis_source",

        "confidence",

        "expected_fault",

        "ai_diagnosis",

        "evaluation_result",

        "next_command",

        "severity",

        "human_decision",

        "corrected_diagnosis",

        "human_comment",

        "review_timestamp"
    ]

    with open(
        AUDIT_FILE,
        "w",
        encoding="utf-8",
        newline=""
    ) as file:

        writer = csv.DictWriter(
            file,
            fieldnames=fieldnames
        )

        writer.writeheader()

        writer.writerows(records)


# =========================================================
# MAIN
# =========================================================

if __name__ == "__main__":

    print("\n==========================================")
    print("        NetSage Audit Logger")
    print("==========================================\n")

    print("Loading evaluation results...")

    evaluation = load_csv(
        EVALUATION_FILE
    )

    print(
        f"Evaluation records: "
        f"{len(evaluation)}"
    )

    print("\nLoading human reviews...")

    reviews = load_csv(
        REVIEW_FILE
    )

    print(
        f"Human review records: "
        f"{len(reviews)}"
    )

    print("\nCreating audit log...")

    audit_records = create_audit_log(
        evaluation,
        reviews
    )

    save_audit_log(
        audit_records
    )

    # =====================================================
    # STATISTICS
    # =====================================================

    accepted = sum(
        1
        for r in audit_records
        if r["human_decision"] == "Accepted"
    )

    edited = sum(
        1
        for r in audit_records
        if r["human_decision"] == "Edited"
    )

    rejected = sum(
        1
        for r in audit_records
        if r["human_decision"] == "Rejected"
    )

    gemini = sum(
        1
        for r in audit_records
        if r["diagnosis_source"] == "Gemini"
    )

    fallback = sum(
        1
        for r in audit_records
        if r["diagnosis_source"]
        == "Fallback Rule Engine"
    )

    print("\n------------------------------------------")

    print(
        f"Total audit records: "
        f"{len(audit_records)}"
    )

    print(
        f"Gemini diagnoses: "
        f"{gemini}"
    )

    print(
        f"Fallback diagnoses: "
        f"{fallback}"
    )

    print(
        f"Human Accepted: "
        f"{accepted}"
    )

    print(
        f"Human Edited: "
        f"{edited}"
    )

    print(
        f"Human Rejected: "
        f"{rejected}"
    )

    print("------------------------------------------")

    print(
        f"\nAudit log saved to:\n"
        f"{AUDIT_FILE}"
    )

    print("\n==========================================\n")