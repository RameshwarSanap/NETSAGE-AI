import csv
from pathlib import Path
from datetime import datetime


# =========================================================
# PATHS
# =========================================================

BASE_DIR = Path(__file__).resolve().parent.parent

EVALUATION_FILE = (
    BASE_DIR
    / "results"
    / "evaluation_results.csv"
)

REVIEW_FILE = (
    BASE_DIR
    / "results"
    / "human_review.csv"
)


# =========================================================
# LOAD EVALUATION RESULTS
# =========================================================

def load_results():

    if not EVALUATION_FILE.exists():

        raise FileNotFoundError(
            f"Evaluation file not found:\n"
            f"{EVALUATION_FILE}"
        )

    with open(
        EVALUATION_FILE,
        "r",
        encoding="utf-8",
        newline=""
    ) as file:

        return list(
            csv.DictReader(file)
        )


# =========================================================
# GET HUMAN DECISION
# =========================================================

def get_decision():

    while True:

        print("\nChoose review decision:")

        print("1. Accepted")
        print("2. Edited")
        print("3. Rejected")

        choice = input(
            "\nEnter choice (1/2/3): "
        ).strip()

        if choice == "1":
            return "Accepted"

        if choice == "2":
            return "Edited"

        if choice == "3":
            return "Rejected"

        print(
            "\nInvalid choice. "
            "Please enter 1, 2 or 3."
        )


# =========================================================
# REVIEW ONE CASE
# =========================================================

def review_case(row):

    print("\n==========================================")

    print(
        f"CASE: {row['case_id']}"
    )

    print(
        f"Source: "
        f"{row['diagnosis_source']}"
    )

    print("\nExpected Fault:")
    print(
        row["expected_fault"]
    )

    print("\nAI Predicted Fault:")
    print(
        row["predicted_fault"]
    )

    print("\nConfidence:")
    print(
        row["confidence"]
    )

    print("\nNext Diagnostic Command:")
    print(
        row["next_command"]
    )

    decision = get_decision()

    correction = ""
    comment = ""

    if decision == "Edited":

        correction = input(
            "\nEnter corrected diagnosis: "
        ).strip()

        comment = input(
            "Enter review comment: "
        ).strip()

    elif decision == "Rejected":

        comment = input(
            "\nWhy was the diagnosis rejected? "
        ).strip()

    else:

        comment = input(
            "\nOptional review comment: "
        ).strip()

    return {

        "case_id":
            row["case_id"],

        "diagnosis_source":
            row["diagnosis_source"],

        "ai_diagnosis":
            row["predicted_fault"],

        "expected_fault":
            row["expected_fault"],

        "review_decision":
            decision,

        "corrected_diagnosis":
            correction,

        "review_comment":
            comment,

        "review_timestamp":
            datetime.now().strftime(
                "%Y-%m-%d %H:%M:%S"
            )
    }


# =========================================================
# SAVE REVIEWS
# =========================================================

def save_reviews(reviews):

    fieldnames = [

        "case_id",

        "diagnosis_source",

        "ai_diagnosis",

        "expected_fault",

        "review_decision",

        "corrected_diagnosis",

        "review_comment",

        "review_timestamp"
    ]

    with open(
        REVIEW_FILE,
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
            reviews
        )


# =========================================================
# MAIN
# =========================================================

if __name__ == "__main__":

    print("\n==========================================")
    print("       NetSage Human Review")
    print("==========================================\n")

    results = load_results()

    print(
        f"Total diagnoses available: "
        f"{len(results)}"
    )

    print(
        "\nYou will review each diagnosis."
    )

    print(
        "Press Ctrl+C to stop at any time.\n"
    )

    reviews = []

    for index, row in enumerate(
        results,
        start=1
    ):

        print(
            f"\nReviewing "
            f"{index}/{len(results)}"
        )

        review = review_case(row)

        reviews.append(review)

        # Save after every review
        save_reviews(reviews)

        print(
            "\nReview saved successfully."
        )

    print("\n==========================================")

    print("Human review completed.")

    print(
        f"Reviews saved to:\n"
        f"{REVIEW_FILE}"
    )

    print("==========================================\n")