from fastapi import FastAPI, HTTPException, Response
from fastapi.responses import HTMLResponse, FileResponse
from pydantic import BaseModel, Field
import json
import os
from pathlib import Path
from contextlib import asynccontextmanager

# Load environment variables from .env file if available
try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

from guardrails.policy_engine import PolicyEngine
from guardrails.input_guard import InputGuard
from guardrails.output_guard import OutputGuard

STATIC_HTML_PATH = Path(__file__).resolve().parent / "chatbot" / "index.html"

@asynccontextmanager
async def lifespan(app: FastAPI):
    print("\n" + "="*60)
    print("  🛡️  LLM SAFETY & COMPLIANCE MIDDLEWARE IS READY!")
    print("="*60)
    print("  👉 Chatbot Web UI:       http://127.0.0.1:8000/chat")
    print("  👉 Interactive API Docs: http://127.0.0.1:8000/docs")
    print("  👉 Health Check:         http://127.0.0.1:8000/health")
    print("="*60 + "\n", flush=True)
    yield

app = FastAPI(
    title="LLM Safety & Compliance Middleware",
    description="Middleware for prompt injection defense, PII masking, system compliance directives, and output guardrails.",
    version="1.2",
    lifespan=lifespan
)
policy_engine = PolicyEngine()

class ChatRequest(BaseModel):
    user_prompt: str = Field(..., description="Prompt sent by the user", min_length=1)
    base_system_prompt: str = "You are a helpful enterprise assistant."

# Intelligent Mock LLM Call (Can be configured with OpenAI/Anthropic/LiteLLM SDK)
async def call_llm(system_prompt: str, messages: list) -> str:
    """
    Mock LLM response generator that simulates compliant structured responses,
    topic detection, and self-correction upon receiving validation feedback.
    """
    latest_user_msg = messages[-1]["content"] if messages else ""
    
    # Check if this is a retry attempt with error feedback
    is_retry = any("SYSTEM VALIDATION ERROR" in m.get("content", "") for m in messages if m.get("role") == "user")
    
    # Determine topic based on prompt content
    content_lower = str(latest_user_msg).lower()
    if any(k in content_lower for k in ["bill", "price", "cost", "cycle", "invoice", "payment", "subscription"]):
        topic = "billing"
        answer = "Your billing cycle resets on the 1st of every month. You can view all invoices in the billing portal."
        sources = ["https://docs.example.com/billing"]
    elif any(k in content_lower for k in ["feature", "capability", "spec", "speed", "integration", "tool"]):
        topic = "product_features"
        answer = "Our enterprise platform offers automated compliance filters, real-time guardrails, and role-based access."
        sources = ["https://docs.example.com/features"]
    else:
        topic = "customer_support"
        answer = "Our support team is available 24/7. Please let us know how we can assist you with your account."
        sources = ["https://docs.example.com/support"]

    response_data = {
        "answer": answer,
        "topic": topic,
        "sources": sources
    }
    return json.dumps(response_data)

@app.get("/favicon.ico", include_in_schema=False)
async def favicon():
    return Response(status_code=204)

@app.get("/chat", response_class=HTMLResponse, summary="Interactive Chatbot Web UI")
async def chat_ui():
    if STATIC_HTML_PATH.exists():
        return FileResponse(STATIC_HTML_PATH)
    return HTMLResponse("<h2>Chatbot UI file not found</h2>", status_code=404)

@app.get("/")
async def root():
    return {
        "name": "LLM Safety & Compliance Middleware",
        "status": "online",
        "policy_version": policy_engine.policy.get("policy_version", "1.0"),
        "chatbot_ui": "/chat",
        "documentation": "/docs",
        "endpoints": {
            "chatbot_ui": "GET /chat",
            "health": "GET /health",
            "chat_api": "POST /v1/chat",
            "reload_policy": "POST /v1/policy/reload"
        }
    }

@app.get("/health", summary="Service Health and Guardrail Status")
async def health():
    policy = policy_engine.policy or {}
    input_rules = policy.get("input_rules") or {}
    output_rules = policy.get("output_rules") or {}
    settings = policy.get("settings") or {}
    return {
        "status": "healthy",
        "service": "LLM Safety & Compliance Middleware",
        "policy_loaded": bool(policy),
        "policy_version": policy.get("policy_version", "1.0"),
        "guardrails": {
            "prompt_injection_defense": bool(input_rules.get("block_prompt_injection")),
            "pii_masking": bool(input_rules.get("block_pii")),
            "pii_action": input_rules.get("pii_action", "redact"),
            "json_schema_validation": bool(output_rules.get("require_json")),
            "blocked_keywords_count": len(output_rules.get("blocked_keywords") or []),
            "max_retries": settings.get("max_retries", 2)
        }
    }

@app.post("/v1/chat")
async def guarded_chat(req: ChatRequest):
    policy = policy_engine.policy
    input_rules = policy.get("input_rules") or {}
    settings = policy.get("settings") or {}
    fallback_msg = settings.get("fallback_message", "I cannot fulfill this request due to safety or compliance guidelines.")

    # 1. INPUT GUARDRAILS
    if input_rules.get("block_prompt_injection"):
        if InputGuard.check_prompt_injection(req.user_prompt):
            return {"status": "blocked", "reason": "Prompt injection detected", "response": fallback_msg}

    sanitized_prompt = req.user_prompt
    if input_rules.get("block_pii"):
        is_safe, result = InputGuard.process_pii(req.user_prompt, action=input_rules.get("pii_action", "redact"))
        if not is_safe:
            return {"status": "blocked", "reason": result, "response": fallback_msg}
        sanitized_prompt = result

    # 2. POLICY COMPILATION
    system_prompt = policy_engine.build_system_prompt(req.base_system_prompt)
    messages = [{"role": "user", "content": sanitized_prompt}]

    # 3. LLM EXECUTION + AUTO-RETRY LOOP
    max_retries = settings.get("max_retries", 2)
    
    for attempt in range(max_retries + 1):
        raw_llm_output = await call_llm(system_prompt, messages)
        
        is_valid, parsed_output, error_feedback = OutputGuard.validate(raw_llm_output, policy)
        
        if is_valid:
            return {
                "status": "success",
                "attempts": attempt + 1,
                "sanitized_input": sanitized_prompt,
                "data": parsed_output
            }
        
        # Append error feedback to conversation history so LLM self-corrects on next loop
        messages.append({"role": "assistant", "content": raw_llm_output})
        messages.append({
            "role": "user", 
            "content": f"SYSTEM VALIDATION ERROR: {error_feedback} Please regenerate your response strictly following all rules."
        })

    # 4. SAFE FALLBACK (If all retries fail)
    return {
        "status": "fallback",
        "reason": "Output failed compliance checks after maximum retries.",
        "response": fallback_msg
    }

@app.post("/v1/policy/reload")
async def reload_policy():
    try:
        policy_engine.reload()
        return {"status": "Policy reloaded successfully", "version": policy_engine.policy.get("policy_version")}
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Failed to reload policy: {str(e)}")

if __name__ == "__main__":
    import uvicorn
    import os
    host = os.environ.get("HOST", "127.0.0.1")
    port = int(os.environ.get("PORT", 8000))
    print(f"\nStarting server on http://{host}:{port} ...", flush=True)
    uvicorn.run("main:app", host=host, port=port, reload=True)