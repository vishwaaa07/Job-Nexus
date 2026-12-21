import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "backend"))
from config import LLM_API_KEY, LLM_BASE_URL, LLM_MODEL
from llm_client import LLMUnavailable, ask_json

print(f"Service: {LLM_BASE_URL}")
print(f"Model: {LLM_MODEL}")
print(f"Key set: {bool(LLM_API_KEY)}")
try:
    print("Answer:", ask_json("Return the word ok.", {"type": "object", "properties": {"reply": {"type": "string"}}}))
except LLMUnavailable as error:
    print("Error:", error)
