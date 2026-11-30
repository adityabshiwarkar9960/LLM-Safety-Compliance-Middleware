# Chatbot Client Module

This folder contains the chatbot interfaces connected to the **LLM Safety & Compliance Middleware**.

---

## Files in this Directory

| File | Description |
|---|---|
| `index.html` | Web-based Chatbot interface with real-time guardrail visualizers (served at `/chat`). |
| `chatbot_cli.py` | Interactive terminal CLI chatbot to converse with the middleware directly from the command prompt. |

---

## How to Run

### 1. Web Chatbot (Browser)
Make sure the main server is running:
```powershell
python main.py
```
Then open in your browser:
👉 **[http://127.0.0.1:8000/chat](http://127.0.0.1:8000/chat)**

### 2. Terminal CLI Chatbot
With the server running in one terminal, open another terminal window and run:
```powershell
python chatbot/chatbot_cli.py
```

- Type any message to interact with the LLM through safety guardrails.
- Type `test` to run automatic compliance attack and PII tests.
- Type `exit` to quit.
