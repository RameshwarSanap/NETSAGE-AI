import csv
import json
import time
import os
from pathlib import Path

from google import genai


# =========================================================
# PATHS
# =========================================================

BASE_DIR = Path(__file__).resolve().parent.parent

DATA_FILE = BASE_DIR / "data" / "cases.csv"
PROMPT_FILE = BASE_DIR / "prompts" / "diagnose_prompt.md"
RESULTS_DIR = BASE_DIR / "results"
RESULTS_FILE = RESULTS_DIR / "diagnosis_results.csv"


# =========================================================
# GEMINI CLIENT
# =========================================================

API_KEY = os.environ.get("GEMINI_API_KEY")

if not API_KEY:
    raise ValueError(
        "GEMINI_API_KEY is not set. "
        "Set it in the terminal before running the program."
    )

client = genai.Client(api_key=API_KEY)


# =========================================================
# LOAD PROMPT
# =========================================================

def load_prompt():
    """Load the diagnosis prompt."""

    if not PROMPT_FILE.exists():
        raise FileNotFoundError(
            f"Prompt file not found: {PROMPT_FILE}"
        )

    with open(
        PROMPT_FILE,
        "r",
        encoding="utf-8"
    ) as file:
        return file.read()


# =========================================================
# LOAD CASES
# =========================================================

def load_cases():
    """Load all network troubleshooting cases."""

    if not DATA_FILE.exists():
        raise FileNotFoundError(
            f"Dataset not found: {DATA_FILE}"
        )

    with open(
        DATA_FILE,
        "r",
        encoding="utf-8",
        newline=""
    ) as file:

        reader = csv.DictReader(file)

        return list(reader)


# =========================================================
# CREATE CASE INPUT
# =========================================================

def create_case_input(case):
    """Convert one CSV case into a structured AI input."""

    return f"""
CASE ID:
{case['case_id']}

ISSUE TYPE:
{case['issue_type']}

SYMPTOM:
{case['symptom']}

TOPOLOGY:
{case['topology_note']}

SHOW COMMAND OUTPUT:
{case['show_outputs']}

EXPECTED FAULT:
{case['expected_fault']}

OSI LAYER:
{case['osi_layer']}

CONCEPT:
{case['concept']}

SEVERITY:
{case['severity']}
"""


# =========================================================
# ASK GEMINI
# =========================================================

# def ask_gemini(prompt, case_input):
#     """Send one troubleshooting case to Gemini."""

#     full_prompt = f"""
# {prompt}

# Now diagnose the following network troubleshooting case.

# {case_input}

# Return ONLY valid JSON.
# Do not use markdown code fences.
# """

#     interaction = client.interactions.create(
#         model="gemini-3.6-flash",
#         input=full_prompt
#     )

#     return interaction.output_text

def ask_gemini(prompt, case_input):
    """Send one troubleshooting case to Gemini with retry handling."""

    full_prompt = f"""
{prompt}

Now diagnose the following network troubleshooting case.

{case_input}

Return ONLY valid JSON.
Do not use markdown code fences.
"""

    while True:

        try:

            interaction = client.interactions.create(
                model="gemini-3.6-flash",
                input=full_prompt
            )

            # Wait before the next request
            time.sleep(4)

            return interaction.output_text

        except Exception as error:

            error_text = str(error)

            if "429" in error_text or "too_many_requests" in error_text:

                print("\nGemini rate limit reached.")
                print("Waiting 65 seconds before retrying...\n")

                time.sleep(65)

            else:

                raise error
# =========================================================
# PARSE AI RESPONSE
# =========================================================

def parse_response(response, case_id):
    """
    Convert Gemini response into Python dictionary.
    """

    response = response.strip()

    # Remove accidental markdown fences
    if response.startswith("```"):
        response = response.replace("```json", "")
        response = response.replace("```", "")
        response = response.strip()

    try:
        result = json.loads(response)

    except json.JSONDecodeError:

        print(
            f"WARNING: Could not parse JSON for {case_id}"
        )

        result = {
            "case_id": case_id,
            "root_cause": response,
            "confidence": 0.0,
            "evidence": [],
            "next_command": "",
            "fix_steps": [],
            "explanation": "AI response could not be parsed as JSON."
        }

    return result


# =========================================================
# SAVE RESULTS
# =========================================================

def save_results(results):
    """Save all AI diagnoses to CSV."""

    RESULTS_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    fieldnames = [
        "case_id",
        "root_cause",
        "confidence",
        "evidence",
        "next_command",
        "fix_steps",
        "explanation"
    ]

    with open(
        RESULTS_FILE,
        "w",
        encoding="utf-8",
        newline=""
    ) as file:

        writer = csv.DictWriter(
            file,
            fieldnames=fieldnames
        )

        writer.writeheader()

        for result in results:

            writer.writerow({
                "case_id": result.get(
                    "case_id",
                    ""
                ),

                "root_cause": result.get(
                    "root_cause",
                    ""
                ),

                "confidence": result.get(
                    "confidence",
                    ""
                ),

                "evidence": json.dumps(
                    result.get(
                        "evidence",
                        []
                    )
                ),

                "next_command": result.get(
                    "next_command",
                    ""
                ),

                "fix_steps": json.dumps(
                    result.get(
                        "fix_steps",
                        []
                    )
                ),

                "explanation": result.get(
                    "explanation",
                    ""
                )
            })


# =========================================================
# MAIN
# =========================================================

if __name__ == "__main__":

    print("\n==========================================")
    print("       NetSage AI Diagnosis Engine")
    print("==========================================\n")

    prompt = load_prompt()

    cases = load_cases()

    print(
        f"Total cases loaded: {len(cases)}"
    )

    results = []

    for index, case in enumerate(cases, start=1):

        case_id = case["case_id"]

        print(
            f"\n[{index}/{len(cases)}] "
            f"Analyzing {case_id}..."
        )

        try:

            case_input = create_case_input(case)

            ai_response = ask_gemini(
                prompt,
                case_input
            )

            diagnosis = parse_response(
                ai_response,
                case_id
            )

            # Make sure case ID is preserved
            diagnosis["case_id"] = case_id

            results.append(diagnosis)

            # Save immediately after every successful case
            save_results(results)

            print(
                f"Root cause: "
                f"{diagnosis.get('root_cause', 'N/A')}"
            )

            print("Result saved.")

        except Exception as error:

            print(
                f"ERROR processing {case_id}: "
                f"{error}"
            )

            results.append({
                "case_id": case_id,
                "root_cause": "Diagnosis failed",
                "confidence": 0,
                "evidence": [],
                "next_command": "",
                "fix_steps": [],
                "explanation": str(error)
            })

            # Save even when a case fails
            save_results(results)

    print("\n==========================================")
    print("AI diagnosis completed.")
    print(f"Results saved to:")
    print(RESULTS_FILE)
    print("==========================================\n")