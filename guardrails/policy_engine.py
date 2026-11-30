import os
from pathlib import Path
from typing import Dict, Any, Optional
import yaml

DEFAULT_POLICY_PATH = Path(__file__).resolve().parent.parent / "config" / "policy.yaml"

class PolicyEngine:
    def __init__(self, policy_path: Optional[str] = None):
        target_path = policy_path or os.environ.get("POLICY_FILE_PATH")
        if target_path:
            p = Path(target_path)
            self.policy_path = str(p if p.is_absolute() else (Path.cwd() / p))
            if not os.path.exists(self.policy_path) and DEFAULT_POLICY_PATH.exists():
                self.policy_path = str(DEFAULT_POLICY_PATH)
        else:
            self.policy_path = str(DEFAULT_POLICY_PATH)
        self.policy = self._load_policy()

    def _load_policy(self) -> Dict[str, Any]:
        with open(self.policy_path, "r", encoding="utf-8") as f:
            return yaml.safe_load(f) or {}

    def reload(self):
        """Allows hot-reloading rules without restarting the server."""
        self.policy = self._load_policy()

    def build_system_prompt(self, base_prompt: str) -> str:
        directives = self.policy.get("system_directives") or []
        rules_text = "\n".join([f"- [{d['id'].upper()}]: {d['description']}" for d in directives if isinstance(d, dict) and "id" in d and "description" in d])
        
        json_instruction = ""
        output_rules = self.policy.get("output_rules") or {}
        if output_rules.get("require_json"):
            json_instruction = (
                "\nCRITICAL: You MUST respond ONLY with valid JSON matching this schema: "
                '{"answer": "string", "topic": "string", "sources": ["string"]}'
            )

        return f"{base_prompt}\n\nSTRICT COMPLIANCE RULES:\n{rules_text}{json_instruction}"