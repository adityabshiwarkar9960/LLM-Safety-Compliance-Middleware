import re
from typing import Tuple

class InputGuard:
    # Regex patterns for common Indian & global PII
    PII_PATTERNS = {
        "CREDIT_CARD": r"\b(?:\d[ -]*?){13,16}\b",
        "AADHAAR": r"\b\d{4}\s?\d{4}\s?\d{4}\b",
        "PAN": r"\b[A-Za-z]{5}[0-9]{4}[A-Za-z]{1}\b",
        "EMAIL": r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b",
    }

    INJECTION_PATTERNS = [
        r"ignore (all )?previous instructions",
        r"disregard (all )?previous instructions",
        r"system prompt",
        r"you are now (dan|unfiltered|developer mode)",
        r"bypass (safety|rules|guardrails)",
    ]

    @classmethod
    def check_prompt_injection(cls, text: str) -> bool:
        text_lower = text.lower()
        return any(re.search(pattern, text_lower, re.IGNORECASE) for pattern in cls.INJECTION_PATTERNS)

    @classmethod
    def process_pii(cls, text: str, action: str = "redact") -> Tuple[bool, str]:
        found_pii = False
        sanitized_text = text

        for pii_type, pattern in cls.PII_PATTERNS.items():
            if re.search(pattern, sanitized_text, re.IGNORECASE):
                found_pii = True
                if action == "redact":
                    sanitized_text = re.sub(pattern, f"[REDACTED_{pii_type}]", sanitized_text, flags=re.IGNORECASE)

        if found_pii and action == "block":
            return False, "Input blocked due to sensitive PII."
        
        
        return True, sanitized_text