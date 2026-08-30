import csv
from pathlib import Path
from datetime import datetime


# =========================================================
# PATHS
# =========================================================

BASE_DIR = Path(__file__).resolve().parent.parent

REVIEW_FILE = (
    BASE_DIR
    / "results"
    / "human_review.csv"
)


# =========================================================
# CASES TO UPDATE
# =========================================================

CASES_TO_EDIT = {

    "C002": {
        "corrected_diagnosis":
            "The required VLAN is not allowed on the trunk interface connecting SW1 to R1.",

        "review_comment":
            "Human review confirmed the trunk is not permitting the required VLAN."
    },

    "C005": {
        "corrected_diagnosis":
            "The PC has an incorrect default gateway or is using a gateway that belongs to a different subnet than the PC.",

        "review_comment":
            "Human review clarified the specific relationship between the PC gateway and its subnet."
    },

    "C008": {
        "corrected_diagnosis":
            "The server or return-path device is missing the correct route or default gateway needed to return traffic to the source network.",

        "review_comment":
            "Human review clarified that the failure is specifically related to the return path."
    },

    "C017": {
        "corrected_diagnosis":
            "Routing information is missing or incorrect on R1, potentially due to a missing route or a routing protocol/network statement mismatch.",

        "review_comment":
            "Human review clarified the routing configuration issue using the available routing evidence."
    },

    "C020": {
        "corrected_diagnosis":
            "The routing protocol configuration between R1 and R2 is mismatched, or the required interfaces are not participating correctly in the routing process.",

        "review_comment":
            "Human review clarified the possible routing protocol configuration and participating-interface mismatch."
    }
}


# =========================================================
# LOAD EXISTING REVIEWS
# =========================================================

def load_reviews():

    if not REVIEW_FILE.exists():

        raise FileNotFoundError(
            f"Human review file not found:\n{REVIEW_FILE}"
        )

    with open(
        REVIEW_FILE,
        "r",
        encoding="utf-8",
        newline=""
    ) as file:

        return list(
            csv.DictReader(file)
        )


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
        writer.writerows(reviews)


# =========================================================
# UPDATE SELECTED CASES
# =========================================================

def update_reviews(reviews):

    updated = 0

    for row in reviews:

        case_id = row["case_id"]

        if case_id in CASES_TO_EDIT:

            correction = CASES_TO_EDIT[case_id]

            row["review_decision"] = "Edited"

            row["corrected_diagnosis"] = (
                correction["corrected_diagnosis"]
            )

            row["review_comment"] = (
                correction["review_comment"]
            )

            row["review_timestamp"] = (
                datetime.now().strftime(
                    "%Y-%m-%d %H:%M:%S"
                )
            )

            updated += 1

    return updated


# =========================================================
# MAIN
# =========================================================

if __name__ == "__main__":

    print("\n==========================================")
    print("    NetSage Human Review Update")
    print("==========================================\n")

    reviews = load_reviews()

    print(
        f"Existing reviews loaded: {len(reviews)}"
    )

    updated = update_reviews(reviews)

    save_reviews(reviews)

    print(
        f"\nCases updated: {updated}"
    )

    print(
        "\nUpdated cases:"
    )

    for case_id in CASES_TO_EDIT:
        print(
            f"  {case_id} → Edited"
        )

    print(
        "\nAll existing reviews have been preserved."
    )

    print(
        f"\nSaved to:\n{REVIEW_FILE}"
    )

    print("\n==========================================\n")