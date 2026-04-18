import json

from app.services.extractor import extract_document
from app.services.llm.ollama_client import ollama_client
from app.services.llm.ocr_client import run_ocr
from app.services.policies import POLICIES


async def run_audit(file_bytes: bytes, text: str, filename: str):
    """
    Main audit pipeline: handles input, extracts text, sends to LLM,
    validates structured JSON audit response.
    """

    # ----------------------------------------------------
    # 1️⃣ Determine Input Source
    # ----------------------------------------------------
    if text:
        extracted_text = text

    elif file_bytes and filename:
        doc = await extract_document(file_bytes, filename)

        if doc["type"] == "text":
            extracted_text = doc["content"]

        elif doc["type"] == "scanned_pdf":
            extracted_text = await run_ocr(doc["content"])

        else:
            raise Exception("Unknown document type")

    else:
        raise Exception("No input provided")

    # ----------------------------------------------------
    # 2️⃣ Format POLICIES into readable bullet list
    # ----------------------------------------------------
    formatted_policies = "\n".join(
        [f"- {name}: {desc}" for name, desc in POLICIES.items()]
    )

    # ----------------------------------------------------
    # 3️⃣ Robust & Strict Prompt for LLM
    # ----------------------------------------------------
    prompt = f"""
You are a senior compliance auditor.

Analyze the following contract:

\"\"\" 
{extracted_text[:15000]}
\"\"\"

Evaluate it against these policies (names must match EXACTLY):

{formatted_policies}

RULES:
- For each policy:
    - status must be "pass", "fail", or "warning"
    - If missing → "fail"
    - If unclear → "warning"
    - If present → "pass"
- issue must contain a short explanation when status = fail or warning
- Do NOT skip any policy
- Do NOT generate extra fields
- Do NOT add text outside JSON
- Output MUST be valid JSON

RETURN ONLY THIS JSON STRUCTURE:

{{
  "summary": "short summary of compliance",
  "overall_status": "compliant | partially_compliant | non_compliant",
  "policies": [
    {{
      "policy_name": "string",
      "status": "pass | fail | warning",
      "issue": "string"
    }}
  ]
}}
"""

    # ----------------------------------------------------
    # 4️⃣ Send Prompt to LLM
    # ----------------------------------------------------
    raw_result = await ollama_client.generate(prompt)

    print("\n====== RAW LLM OUTPUT ======\n", raw_result, "\n============================\n")

    # ----------------------------------------------------
    # 5️⃣ Validate & Parse JSON safely
    # ----------------------------------------------------
    try:
        parsed = json.loads(raw_result)
        return parsed

    except Exception:
        # LLM misbehaved → return fallback clean structure
        return {
            "summary": "LLM returned invalid JSON",
            "overall_status": "failed",
            "policies": [],
            "raw_output": raw_result
        }