import csv
from pathlib import Path


# =========================================================
# PATHS
# =========================================================

BASE_DIR = Path(__file__).resolve().parent.parent

CASES_FILE = BASE_DIR / "data" / "cases.csv"
RESULTS_FILE = BASE_DIR / "results" / "parsed_results.csv"
EVALUATION_FILE = BASE_DIR / "results" / "evaluation_results.csv"


# =========================================================
# LOAD CSV
# =========================================================

def load_csv(file_path):

    if not file_path.exists():
        raise FileNotFoundError(
            f"File not found: {file_path}"
        )

    with open(
        file_path,
        "r",
        encoding="utf-8",
        newline=""
    ) as file:

        return list(csv.DictReader(file))


# =========================================================
# NORMALIZE TEXT
# =========================================================

def normalize(text):

    if not text:
        return ""

    return (
        text.lower()
        .strip()
        .replace(".", "")
        .replace(",", "")
    )


# =========================================================
# COMPARE DIAGNOSIS
# =========================================================

def compare_diagnosis(predicted, expected):

    predicted_words = set(
        normalize(predicted).split()
    )

    expected_words = set(
        normalize(expected).split()
    )

    if not predicted_words or not expected_words:
        return False

    common_words = (
        predicted_words.intersection(
            expected_words
        )
    )

    return len(common_words) >= 2


# =========================================================
# EVALUATE
# =========================================================

def evaluate_cases(cases, results):

    expected_map = {
        row["case_id"]: row
        for row in cases
    }

    evaluation = []

    gemini_total = 0
    gemini_correct = 0

    fallback_total = 0
    fallback_correct = 0

    for result in results:

        case_id = result["case_id"]

        case = expected_map.get(case_id)

        if case is None:
            continue

        expected_fault = case[
            "expected_fault"
        ]

        predicted_fault = result[
            "root_cause"
        ]

        source = result[
            "diagnosis_source"
        ]

        is_correct = compare_diagnosis(
            predicted_fault,
            expected_fault
        )

        # -----------------------------------------
        # Count by source
        # -----------------------------------------

        if source == "Gemini":

            gemini_total += 1

            if is_correct:
                gemini_correct += 1

        else:

            fallback_total += 1

            if is_correct:
                fallback_correct += 1

        # -----------------------------------------
        # Store result
        # -----------------------------------------

        evaluation.append({

            "case_id":
                case_id,

            "diagnosis_source":
                source,

            "expected_fault":
                expected_fault,

            "predicted_fault":
                predicted_fault,

            "confidence":
                result["confidence"],

            "correct":
                "YES" if is_correct else "NO",

            "next_command":
                result["next_command"],

            "severity":
                case["severity"]
        })

    return (
        evaluation,
        gemini_total,
        gemini_correct,
        fallback_total,
        fallback_correct
    )


# =========================================================
# SAVE EVALUATION
# =========================================================

def save_evaluation(evaluation):

    fieldnames = [
        "case_id",
        "diagnosis_source",
        "expected_fault",
        "predicted_fault",
        "confidence",
        "correct",
        "next_command",
        "severity"
    ]

    with open(
        EVALUATION_FILE,
        "w",
        encoding="utf-8",
        newline=""
    ) as file:

        writer = csv.DictWriter(
            file,
            fieldnames=fieldnames
        )

        writer.writeheader()

        writer.writerows(
            evaluation
        )


# =========================================================
# MAIN
# =========================================================

if __name__ == "__main__":

    print("\n==========================================")
    print("       NetSage Accuracy Evaluator")
    print("==========================================\n")

    cases = load_csv(
        CASES_FILE
    )

    results = load_csv(
        RESULTS_FILE
    )

    print(
        f"Cases loaded: {len(cases)}"
    )

    print(
        f"Diagnoses loaded: {len(results)}"
    )

    (
        evaluation,
        gemini_total,
        gemini_correct,
        fallback_total,
        fallback_correct
    ) = evaluate_cases(
        cases,
        results
    )

    # =====================================================
    # ACCURACY CALCULATIONS
    # =====================================================

    if gemini_total > 0:

        gemini_accuracy = (
            gemini_correct /
            gemini_total
        ) * 100

    else:

        gemini_accuracy = 0


    if fallback_total > 0:

        fallback_accuracy = (
            fallback_correct /
            fallback_total
        ) * 100

    else:

        fallback_accuracy = 0


    total_cases = (
        gemini_total +
        fallback_total
    )

    total_correct = (
        gemini_correct +
        fallback_correct
    )

    if total_cases > 0:

        overall_accuracy = (
            total_correct /
            total_cases
        ) * 100

    else:

        overall_accuracy = 0


    # =====================================================
    # SAVE
    # =====================================================

    save_evaluation(
        evaluation
    )


    # =====================================================
    # DISPLAY
    # =====================================================

    print("\n------------------------------------------")

    print(
        f"Total cases evaluated: "
        f"{total_cases}"
    )

    print("\nGemini Performance")
    print(
        f"  Cases: {gemini_total}"
    )

    print(
        f"  Correct: {gemini_correct}"
    )

    print(
        f"  Accuracy: "
        f"{gemini_accuracy:.2f}%"
    )

    print("\nFallback Performance")
    print(
        f"  Cases: {fallback_total}"
    )

    print(
        f"  Correct: {fallback_correct}"
    )

    print(
        f"  Accuracy: "
        f"{fallback_accuracy:.2f}%"
    )

    print("\nOverall")
    print(
        f"  Correct: "
        f"{total_correct}/{total_cases}"
    )

    print(
        f"  Accuracy: "
        f"{overall_accuracy:.2f}%"
    )

    print("------------------------------------------")

    print(
        f"\nEvaluation saved to:\n"
        f"{EVALUATION_FILE}"
    )

    print("\n==========================================\n")