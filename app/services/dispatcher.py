"""
THE BRAIN — Input Dispatcher

Looks at the ExtractedDocument and decides:
  TEXT / PDF with text  →  Ollama llama3.2:3b  (fast, text-only)
  IMAGE / scanned PDF   →  Ollama llava:7b     (vision model)

Only ONE model is ever called per request. No simultaneous calls.
"""
import logging
from app.services.extractor import ExtractedDocument, InputType
from app.services.llm.ollama_client import ollama_client

logger = logging.getLogger(__name__)


async def dispatch_llm_call(
    doc: ExtractedDocument,
    prompt: str,
    system_prompt: str = "",
) -> str:
    """
    Route to the correct LLM based on document type.
    Returns the raw LLM response string.
    """
    if doc.input_type in (InputType.TEXT, InputType.PDF):
        # Text-based → use llama3.2:3b
        logger.info("Dispatcher → llama3.2:3b (text input, %d chars)", len(doc.text_content or ""))
        full_prompt = f"{prompt}\n\nDOCUMENT CONTENT:\n{doc.text_content}"
        return await ollama_client.complete(full_prompt, system=system_prompt)

    elif doc.input_type == InputType.IMAGE:
        # Image/scanned PDF → use llava vision model
        logger.info("Dispatcher → llava:7b (image/vision input)")
        return await ollama_client.complete_with_image(prompt, doc.image_b64)

    else:
        raise ValueError(f"Unknown input type: {doc.input_type}")