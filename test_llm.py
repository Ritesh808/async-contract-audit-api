import asyncio
import json

from app.services.llm.ollama_client import ollama_client
from app.services.policies import POLICIES

async def test_policy_audit():

    # SAMPLE CONTRACT TEXT — replace this with real PDF text later
    sample_text = """
    This contract includes confidentiality and termination.
    SLA uptime provided: 99.5%.
    Governing Law is India.
    IP Ownership is not mentioned.
    """

    # STRICT JSON PROMPT
    prompt = f"""
You are a senior enterprise compliance auditor.

Analyze the contract below and check it against these company policies:

{json.dumps(POLICIES, indent=2)}

Contract text:
\"\"\"
{sample_text}
\"\"\"

Return STRICT JSON ONLY in this format:

{{
  "summary": "short summary of findings",
  "overall_status": "compliant / partially_compliant / non_compliant",
  "policies": [
    {{
      "policy_name": "same as the key from POLICIES",
      "status": "present / missing / unclear",
      "issue": "describe missing/unclear part, else empty string"
    }}
  ]
}}

RULES:
- NO markdown
- NO ```json
- NO explanations outside JSON
- ONLY return pure JSON
"""

    print("\n===== SENDING TO OLLAMA... =====\n")
    response = await ollama_client.generate(prompt)

    print("===== RAW OUTPUT =====\n")
    print(response)

    # Test if JSON is valid
    print("\n===== JSON VALIDATION =====")
    try:
        parsed = json.loads(response)
        print("VALID JSON ✔")
        print("\n===== PARSED RESULT =====")
        print(parsed)
    except Exception as e:
        print("❌ INVALID JSON\nFix your prompt.\n")
        print(e)


asyncio.run(test_policy_audit())