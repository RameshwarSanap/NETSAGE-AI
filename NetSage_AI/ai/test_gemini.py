from google import genai
import os

api_key = os.environ.get("GEMINI_API_KEY")

if not api_key:
    raise ValueError("GEMINI_API_KEY is not set.")

client = genai.Client(api_key=api_key)

interaction = client.interactions.create(
    model="gemini-3.6-flash",
    input="Explain VLAN troubleshooting in one sentence."
)

print("\n========== Gemini Test ==========\n")
print(interaction.output_text)