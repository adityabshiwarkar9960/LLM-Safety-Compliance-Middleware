import json
import re
from pydantic import BaseModel, ValidationError, Field
from typing import List, Tuple, Dict, Any

class ExpectedLLMOutput(BaseModel):
    answer: str = Field(..., min_length=5)
    topic: str
    sources: List[str] = Field(default_factory=list)

class OutputGuard:
    @staticmethod
    def _extract_json_str(text: str) -> str:
        """
        Extracts JSON string from raw LLM responses that may be
        wrapped in markdown blocks or surrounded by conversational text.
        """
        text = text.strip()
        # 1. Check for markdown code fence ```json ... ``` or ``` ... ```
        match = re.search(r"```(?:json)?\s*([\s\S]*?)\s*```", text, re.IGNORECASE)
        if match:
            return match.group(1).strip()
        
        # 2. Check for outermost JSON object { ... }
        match = re.search(r"(\{[\s\S]*\})", text)
        if match:
            return match.group(1).strip()

        return text

    @staticmethod
    def validate(raw_response: str, policy: Dict[str, Any]) -> Tuple[bool, Any, str]:
        """
        Returns: (is_valid, parsed_data_or_raw, error_feedback_for_retry)
        """
        rules = policy.get("output_rules") or {}
        
        # 1. Blocked Keywords / Toxicity Check (word-boundary aware to prevent false positives like 'secure' matching 'cure')
        blocked_words = rules.get("blocked_keywords", [])
        for word in blocked_words:
            pattern = r"\b" + re.escape(word) + r"\b"
            if re.search(pattern, raw_response, re.IGNORECASE):
                return False, None, f"Response contained prohibited term: '{word}'. Remove it."

        # 2. Schema Validation (JSON)
        if rules.get("require_json"):
            try:
                cleaned = OutputGuard._extract_json_str(raw_response)
                data = json.loads(cleaned)
                validated_obj = ExpectedLLMOutput(**data)
            except (json.JSONDecodeError, ValidationError) as e:
                return False, None, f"Output failed JSON schema validation: {str(e)}. Fix the JSON formatting."

            # 3. Topic Adherence Check
            allowed_topics = rules.get("allowed_topics", [])
            if allowed_topics and validated_obj.topic not in allowed_topics:
                return False, None, f"Topic '{validated_obj.topic}' is out of scope. Allowed topics: {allowed_topics}."

            return True, validated_obj.model_dump(), ""

        return True, raw_response, ""