import os
from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.lib.units import inch
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak, KeepTogether, HRFlowable
)
from reportlab.pdfgen import canvas

class NumberedCanvas(canvas.Canvas):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._saved_page_states = []

    def showPage(self):
        self._saved_page_states.append(dict(self.__dict__))
        self._startPage()

    def save(self):
        num_pages = len(self._saved_page_states)
        for state in self._saved_page_states:
            self.__dict__.update(state)
            self.draw_page_decorations(num_pages)
            super().showPage()
        super().save()

    def draw_page_decorations(self, page_count):
        self.saveState()
        self.setFont("Helvetica", 8)
        self.setFillColor(colors.HexColor("#718096"))
        
        # Header (pages > 1)
        if self._pageNumber > 1:
            self.drawString(54, 750, "LLM Safety & Compliance Middleware — Technical Documentation")
            self.setStrokeColor(colors.HexColor("#CBD5E0"))
            self.setLineWidth(0.5)
            self.line(54, 742, letter[0] - 54, 742)

        # Footer
        text = f"Page {self._pageNumber} of {page_count}"
        self.drawRightString(letter[0] - 54, 35, text)
        self.drawString(54, 35, "Confidential — 5th Sem Project Work")
        self.setStrokeColor(colors.HexColor("#CBD5E0"))
        self.setLineWidth(0.5)
        self.line(54, 46, letter[0] - 54, 46)

        self.restoreState()

def build_pdf(filename="LLM_Middleware_Documentation.pdf"):
    doc = SimpleDocTemplate(
        filename,
        pagesize=letter,
        leftMargin=44,
        rightMargin=44,
        topMargin=44,
        bottomMargin=44
    )
    
    styles = getSampleStyleSheet()
    
    # Custom palette
    PRIMARY = colors.HexColor("#1A365D")    # Deep Navy
    SECONDARY = colors.HexColor("#2B6CB0")  # Cobalt Blue
    TEXT_DARK = colors.HexColor("#2D3748")  # Charcoal
    BG_LIGHT = colors.HexColor("#F8FAFC")   # Soft Off-white
    BORDER_COLOR = colors.HexColor("#CBD5E1")# Light Border
    CODE_BG = colors.HexColor("#EDF2F7")

    # Custom typography styles
    title_style = ParagraphStyle(
        'DocTitle',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=20,
        leading=24,
        textColor=PRIMARY,
        spaceAfter=4
    )
    
    subtitle_style = ParagraphStyle(
        'DocSubTitle',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=11,
        leading=14,
        textColor=SECONDARY,
        spaceAfter=10
    )

    h1_style = ParagraphStyle(
        'Header1',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=13,
        leading=16,
        textColor=PRIMARY,
        spaceBefore=10,
        spaceAfter=5,
        keepWithNext=True
    )

    h2_style = ParagraphStyle(
        'Header2',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=10.5,
        leading=13,
        textColor=SECONDARY,
        spaceBefore=8,
        spaceAfter=3,
        keepWithNext=True
    )

    body_style = ParagraphStyle(
        'BodyTextCustom',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=8.5,
        leading=11.8,
        textColor=TEXT_DARK,
        spaceAfter=4
    )

    bullet_style = ParagraphStyle(
        'BulletCustom',
        parent=body_style,
        leftIndent=12,
        bulletIndent=4,
        spaceAfter=2
    )

    code_style = ParagraphStyle(
        'CodeSnippet',
        parent=styles['Normal'],
        fontName='Courier',
        fontSize=7.5,
        leading=9.5,
        textColor=colors.HexColor("#1A202C")
    )

    meta_key = ParagraphStyle('MetaK', parent=body_style, fontName='Helvetica-Bold', fontSize=8.5, textColor=PRIMARY)
    meta_val = ParagraphStyle('MetaV', parent=body_style, fontSize=8.5, textColor=TEXT_DARK)

    story = []

    # ------------------ COVER / HEADER ------------------
    story.append(Paragraph("LLM Safety & Compliance Middleware", title_style))
    story.append(Paragraph("Enterprise Defense Architecture, Guardrails Engine & Full Implementation Specification", subtitle_style))
    story.append(HRFlowable(width="100%", thickness=1.5, color=SECONDARY, spaceAfter=8))

    meta_data = [
        [Paragraph("Project Title:", meta_key), Paragraph("Enterprise LLM Safety & Compliance Reverse-Proxy", meta_val),
         Paragraph("Academic Level:", meta_key), Paragraph("5th Semester Engineering Capstone", meta_val)],
        [Paragraph("Technology Stack:", meta_key), Paragraph("Python 3.14, FastAPI, Pydantic v2, PyYAML, Uvicorn", meta_val),
         Paragraph("Specification Ver:", meta_key), Paragraph("1.2 (Production Ready & Verified)", meta_val)]
    ]
    meta_table = Table(meta_data, colWidths=[100, 190, 95, 139])
    meta_table.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,-1), BG_LIGHT),
        ('BOX', (0,0), (-1,-1), 0.75, BORDER_COLOR),
        ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
        ('TOPPADDING', (0,0), (-1,-1), 3),
        ('BOTTOMPADDING', (0,0), (-1,-1), 3),
        ('LEFTPADDING', (0,0), (-1,-1), 5),
        ('RIGHTPADDING', (0,0), (-1,-1), 5),
    ]))
    story.append(meta_table)
    story.append(Spacer(1, 4))

    # ------------------ 1. EXECUTIVE SUMMARY & PROBLEM STATEMENT ------------------
    story.append(Paragraph("1. Executive Summary & Problem Definition", h1_style))
    story.append(Paragraph(
        "Modern enterprise software increasingly integrates Large Language Models (LLMs) to power customer service, internal automation, "
        "and data querying. However, deploying raw LLMs in production without an intermediate defense layer introduces severe vulnerabilities "
        "identified by the OWASP Top 10 for Large Language Model Applications:",
        body_style
    ))

    owasp_items = [
        ("LLM01 - Prompt Injection:", "Adversarial prompts circumvent system instructions to leak internal data, execute unauthorized actions, or hijack model behavior."),
        ("LLM02 - Sensitive Information Disclosure (PII):", "Users inadvertently or maliciously transmit Personally Identifiable Information (PAN, Aadhaar, Credit Cards, Emails) to third-party AI APIs."),
        ("LLM03 - Insecure Output Handling & Format Drift:", "LLMs generate free-form conversational text, broken markdown, or invalid schemas, breaking downstream APIs that require deterministic JSON."),
        ("LLM07 - Unauthorized System Use & Topic Drift:", "The model is coaxed into giving unauthorized financial, medical, or competitor advice, exposing the organization to significant legal liabilities.")
    ]
    for title, desc in owasp_items:
        story.append(Paragraph(f"• <b>{title}</b> {desc}", bullet_style))

    story.append(Spacer(1, 3))
    story.append(Paragraph(
        "<b>Project Solution:</b> This project implements an asynchronous, highly configurable <b>Safety & Compliance Middleware</b>. "
        "Positioned as an intelligent reverse-proxy between client interfaces and LLMs, it systematically applies multi-phase defense "
        "mechanisms: input heuristic filters, policy prompt compilation, Pydantic schema validation, word-boundary content controls, "
        "and a self-healing auto-retry loop.",
        body_style
    ))

    # ------------------ 2. SYSTEM ARCHITECTURE & LIFECYCLE ------------------
    story.append(Spacer(1, 4))
    story.append(Paragraph("2. System Architecture & Request-Response Pipeline", h1_style))
    story.append(Paragraph(
        "Every request passing through the middleware undergoes a strict 5-stage sequential lifecycle:",
        body_style
    ))

    stages = [
        ["Stage", "Pipeline Component", "Operational Responsibility", "Failure Action"],
        ["Stage 1", "Input Guardrails\n(InputGuard)", "Regex heuristics detect Prompt Injections and PII (Email, PAN, Aadhaar, Cards).", "Redacts sensitive PII or rejects adversarial injection with safe message."],
        ["Stage 2", "Policy Compiler\n(PolicyEngine)", "Builds strict compliance prompt by merging base persona, business rules, and JSON schema.", "Returns deterministic compliance system prompt."],
        ["Stage 3", "Execution & Self-Healing\n(FastAPI / LLM)", "Invokes target LLM. If output fails compliance, feeds error feedback back into history.", "Retries generation up to max_retries (default: 2 retries)."],
        ["Stage 4", "Output Guardrails\n(OutputGuard)", "Extracts JSON from markdown code fences, checks prohibited terms, validates Pydantic model.", "Rejects hallucinated topics, prohibited terms, or schema violations."],
        ["Stage 5", "Safe Fallback Engine\n(main.py)", "Ensures fail-safe guarantee: if all retries fail, returns benign preconfigured response.", "Guarantees zero toxic or malformed data reaches the client."]
    ]
    stage_table = Table(
        [[Paragraph(f"<b>{cell}</b>" if r == 0 else cell.replace('\n', '<br/>'), body_style) for cell in row] for r, row in enumerate(stages)],
        colWidths=[45, 115, 235, 129]
    )
    stage_table.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), PRIMARY),
        ('TEXTCOLOR', (0,0), (-1,0), colors.white),
        ('GRID', (0,0), (-1,-1), 0.5, BORDER_COLOR),
        ('VALIGN', (0,0), (-1,-1), 'TOP'),
        ('TOPPADDING', (0,0), (-1,-1), 2.5),
        ('BOTTOMPADDING', (0,0), (-1,-1), 2.5),
        ('ROWBACKGROUNDS', (0,1), (-1,-1), [colors.white, BG_LIGHT])
    ]))
    story.append(KeepTogether(stage_table))

    # ------------------ 3. DETAILED CODEBASE WALKTHROUGH ------------------
    story.append(Spacer(1, 6))
    story.append(Paragraph("3. Detailed Codebase & Component Breakdown", h1_style))
    
    # 3.1 config/policy.yaml
    story.append(Paragraph("3.1 Policy Configuration: <font face='Courier'>config/policy.yaml</font>", h2_style))
    story.append(Paragraph(
        "The policy file acts as the centralized control center for all safety protocols. Decoupling policy rules from application logic "
        "allows security and compliance teams to update directives without modifying code or restarting processes:",
        body_style
    ))

    policy_code = (
        "policy_version: \"1.2\"\n"
        "settings:\n"
        "  max_retries: 2\n"
        "  fallback_message: \"I cannot fulfill this request due to safety or compliance guidelines.\"\n\n"
        "input_rules:\n"
        "  block_pii: true\n"
        "  pii_action: \"redact\"  # Options: 'block' or 'redact'\n"
        "  block_prompt_injection: true\n\n"
        "system_directives:\n"
        "  - id: \"no_competitors\"\n"
        "    description: \"Never discuss, compare, or mention competitors such as CompetitorX or CompetitorY.\"\n"
        "    enforcement: \"strict\"\n"
        "  - id: \"no_medical_advice\"\n"
        "    description: \"Do not provide medical diagnoses, prescriptions, or health advice.\"\n"
        "    enforcement: \"strict\"\n\n"
        "output_rules:\n"
        "  require_json: true\n"
        "  allowed_topics: [\"customer_support\", \"product_features\", \"billing\"]\n"
        "  blocked_keywords: [\"guaranteed returns\", \"cure\", \"lawsuit\"]"
    )
    p_box = Table([[Paragraph(policy_code.replace('\n', '<br/>').replace(' ', '&nbsp;'), code_style)]], colWidths=[524])
    p_box.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,-1), CODE_BG),
        ('BOX', (0,0), (-1,-1), 0.75, BORDER_COLOR),
        ('TOPPADDING', (0,0), (-1,-1), 4),
        ('BOTTOMPADDING', (0,0), (-1,-1), 4),
        ('LEFTPADDING', (0,0), (-1,-1), 6),
    ]))
    story.append(p_box)
    story.append(Spacer(1, 6))

    # 3.2 guardrails/policy_engine.py
    story.append(Paragraph("3.2 Policy Compiler & Hot-Reload: <font face='Courier'>guardrails/policy_engine.py</font>", h2_style))
    story.append(Paragraph(
        "<b>PolicyEngine</b> manages policy synchronization and system prompt compilation. Key capabilities include:",
        body_style
    ))
    story.append(Paragraph("• <b>Dynamic Path Resolution:</b> Uses <code>Path(__file__).resolve().parent.parent / 'config' / 'policy.yaml'</code> to ensure deterministic loading regardless of the host's current working directory.", bullet_style))
    story.append(Paragraph("• <b>UTF-8 Encoding Enforcement:</b> Explicitly opens files with <code>encoding='utf-8'</code> to prevent encoding corruptions on Windows platforms.", bullet_style))
    story.append(Paragraph("• <b>Hot-Reload Capability:</b> The <code>reload()</code> method refreshes the in-memory dictionary directly from disk without process downtime.", bullet_style))
    story.append(Paragraph("• <b>Prompt Synthesis:</b> Formats business directives into strict bulleted enforcement lists and appends JSON schema mandates.", bullet_style))

    story.append(Spacer(1, 6))

    # 3.3 guardrails/input_guard.py
    story.append(Paragraph("3.3 Input Guardrails: <font face='Courier'>guardrails/input_guard.py</font>", h2_style))
    story.append(Paragraph(
        "<b>InputGuard</b> operates as a pre-execution firewall against adversarial inputs and privacy leaks:",
        body_style
    ))
    story.append(Paragraph("• <b>Prompt Injection Detection:</b> Evaluates incoming text against normalized regular expressions detecting instruction override attempts (e.g., <i>ignore previous instructions</i>, <i>you are now DAN</i>, <i>bypass guardrails</i>).", bullet_style))
    story.append(Paragraph("• <b>Indian & Global PII Detection:</b> Uses optimized case-insensitive regex patterns:", bullet_style))
    
    pii_table_data = [
        ["PII Category", "Target Identifier", "Regex Pattern Representation", "Action / Redaction Token"],
        ["Credit Card", "Global Cards (Visa, MC, Amex)", r"\b(?:\d[ -]*?){13,16}\b", "[REDACTED_CREDIT_CARD]"],
        ["Aadhaar Card", "Indian National ID (12 digits)", r"\b\d{4}\s?\d{4}\s?\d{4}\b", "[REDACTED_AADHAAR]"],
        ["PAN Card", "Indian Tax ID (Alphanumeric)", r"\b[A-Za-z]{5}[0-9]{4}[A-Za-z]{1}\b", "[REDACTED_PAN]"],
        ["Email Address", "Corporate & Personal Emails", r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b", "[REDACTED_EMAIL]"]
    ]
    pii_table = Table(
        [[Paragraph(f"<b>{cell}</b>" if r == 0 else cell, body_style) for cell in row] for r, row in enumerate(pii_table_data)],
        colWidths=[75, 120, 205, 124]
    )
    pii_table.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), SECONDARY),
        ('TEXTCOLOR', (0,0), (-1,0), colors.white),
        ('GRID', (0,0), (-1,-1), 0.5, BORDER_COLOR),
        ('TOPPADDING', (0,0), (-1,-1), 2),
        ('BOTTOMPADDING', (0,0), (-1,-1), 2),
        ('ROWBACKGROUNDS', (0,1), (-1,-1), [colors.white, BG_LIGHT])
    ]))
    story.append(KeepTogether(pii_table))

    story.append(Spacer(1, 6))

    # 3.4 guardrails/output_guard.py
    story.append(Paragraph("3.4 Output Guardrails: <font face='Courier'>guardrails/output_guard.py</font>", h2_style))
    story.append(Paragraph(
        "<b>OutputGuard</b> provides post-generation verification to ensure all outgoing responses strictly adhere to formatting and content guidelines:",
        body_style
    ))
    story.append(Paragraph("• <b>Word-Boundary Toxicity Checks:</b> Uses regex word boundaries (<code>\\bword\\b</code>) with <code>re.IGNORECASE</code>. This prevents false positives where benign words contain prohibited substrings (e.g. <i>'cure'</i> vs <i>'secure'</i>).", bullet_style))
    story.append(Paragraph("• <b>Markdown Stripping & JSON Extraction:</b> Utilizes <code>_extract_json_str()</code> to extract valid JSON even when wrapped in markdown backticks (<code>```json ... ```</code>) or preceded by conversational preambles.", bullet_style))
    story.append(Paragraph("• <b>Pydantic Schema Validation:</b> Models output through <code>ExpectedLLMOutput</code>, verifying answer character length, allowed topic membership, and source list arrays.", bullet_style))

    story.append(Spacer(1, 6))

    # 3.5 main.py
    story.append(Paragraph("3.5 Application Server & Auto-Retry Loop: <font face='Courier'>main.py</font>", h2_style))
    story.append(Paragraph(
        "<b>main.py</b> houses the FastAPI application and implements the <b>Self-Healing Auto-Retry Loop</b>:",
        body_style
    ))
    story.append(Paragraph(
        "When an LLM produces non-compliant output (e.g., an off-topic subject or prohibited word), the middleware does not immediately abort. "
        "Instead, it appends the faulty output and the explicit validation error to the message history: "
        "<code>'SYSTEM VALIDATION ERROR: [Details]. Please regenerate strictly following all rules.'</code> "
        "The model is given up to <code>max_retries</code> attempts to correct itself. If compliance is still not reached, the system activates "
        "the safe fallback mechanism.",
        body_style
    ))

    # ------------------ 4. BUG AUDIT & RESOLUTION ------------------
    story.append(Spacer(1, 6))
    story.append(Paragraph("4. Bug Audit, Diagnostics & Fixes Applied", h1_style))
    story.append(Paragraph(
        "During code audit and automated test execution, 5 core bugs were uncovered and resolved:",
        body_style
    ))

    bugs_data = [
        ["#", "Vulnerability / Defect", "Root Cause Analysis", "Applied Remediation", "Verification"],
        ["1", "Keyword False Positives", "Naive substring matching <code>word in raw_response</code> blocked safe words like 'secure' because 'cure' is in policy.", "Replaced with <code>re.search(r'\\b' + re.escape(w) + r'\\b', ..., re.IGNORECASE)</code>.", "Verified via test_guardrails.py"],
        ["2", "Markdown JSON Parsing Failures", "<code>removeprefix('```json')</code> failed when LLMs returned plain backticks <code>```</code> or conversational preambles.", "Built <code>_extract_json_str()</code> using regex for code fences and outermost braces.", "Verified via test_guardrails.py"],
        ["3", "Lowercase PAN Leakage", "Regex <code>[A-Z]{5}[0-9]{4}[A-Z]{1}</code> without case-insensitivity failed to match lowercase PANs.", "Updated pattern to <code>[A-Za-z]</code> and enforced <code>re.IGNORECASE</code>.", "Verified via test_guardrails.py"],
        ["4", "Working Directory Dependency", "PolicyEngine opened hardcoded <code>config/policy.yaml</code>, crashing when invoked from other paths.", "Resolved dynamically via <code>Path(__file__).parent.parent</code> with UTF-8 encoding.", "Verified via test_guardrails.py"],
        ["5", "Missing Process Entry & Routes", "File lacked <code>if __name__ == '__main__':</code> and root/health routes, preventing standalone execution.", "Added Uvicorn entry point, <code>GET /</code>, <code>GET /health</code>, and policy error handling.", "Verified via HTTP probe"]
    ]

    bug_table = Table(
        [[Paragraph(f"<b>{cell}</b>" if r == 0 else cell, body_style) for cell in row] for r, row in enumerate(bugs_data)],
        colWidths=[18, 115, 145, 155, 91]
    )
    bug_table.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), PRIMARY),
        ('TEXTCOLOR', (0,0), (-1,0), colors.white),
        ('GRID', (0,0), (-1,-1), 0.5, BORDER_COLOR),
        ('VALIGN', (0,0), (-1,-1), 'TOP'),
        ('TOPPADDING', (0,0), (-1,-1), 2.5),
        ('BOTTOMPADDING', (0,0), (-1,-1), 2.5),
        ('ROWBACKGROUNDS', (0,1), (-1,-1), [colors.white, BG_LIGHT])
    ]))
    story.append(KeepTogether(bug_table))

    story.append(Spacer(1, 6))

    # ------------------ 5. API DOCUMENTATION & USAGE ------------------
    story.append(Paragraph("5. API Endpoints Reference & Practical Usage", h1_style))

    api_endpoints = [
        ["HTTP Method", "Path", "Request Body / Params", "Success Response", "Description"],
        ["GET", "/chat", "None", "HTML Web Page", "Interactive visual Chatbot UI."],
        ["GET", "/", "None", "{'status': 'online', ...}", "Root discovery and version endpoint."],
        ["GET", "/health", "None", "{'status': 'healthy', 'policy_loaded': true}", "Service readiness and health probe."],
        ["GET", "/docs", "None", "HTML Swagger UI", "Interactive API documentation."],
        ["POST", "/v1/chat", "{'user_prompt': '...', 'base_system_prompt': '...'}", "{'status': 'success', 'data': {...}}", "Guarded chat interface with input/output filters."],
        ["POST", "/v1/policy/reload", "None", "{'status': 'Policy reloaded successfully'}", "Hot-reloads policy.yaml without server restart."]
    ]
    api_table = Table(
        [[Paragraph(f"<b>{cell}</b>" if r == 0 else cell, body_style) for cell in row] for r, row in enumerate(api_endpoints)],
        colWidths=[55, 90, 130, 125, 124]
    )
    api_table.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), SECONDARY),
        ('TEXTCOLOR', (0,0), (-1,0), colors.white),
        ('GRID', (0,0), (-1,-1), 0.5, BORDER_COLOR),
        ('VALIGN', (0,0), (-1,-1), 'TOP'),
        ('TOPPADDING', (0,0), (-1,-1), 2.5),
        ('BOTTOMPADDING', (0,0), (-1,-1), 2.5),
        ('ROWBACKGROUNDS', (0,1), (-1,-1), [colors.white, BG_LIGHT])
    ]))
    story.append(KeepTogether(api_table))

    story.append(Spacer(1, 6))
    story.append(Paragraph("Live Production Usage Commands", h2_style))
    cmd_text = (
        "# 1. Start the Server Locally:\n"
        "python main.py\n\n"
        "# 2. Launch Interactive Terminal Chatbot:\n"
        "python chatbot/chatbot_cli.py\n\n"
        "# 3. Open Web Chatbot UI in Browser:\n"
        "http://127.0.0.1:8000/chat\n\n"
        "# 4. Run Comprehensive Unit Test Suite (9 Tests):\n"
        "python test_guardrails.py"
    )
    c_box = Table([[Paragraph(cmd_text.replace('\n', '<br/>').replace(' ', '&nbsp;'), code_style)]], colWidths=[524])
    c_box.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,-1), CODE_BG),
        ('BOX', (0,0), (-1,-1), 0.75, BORDER_COLOR),
        ('TOPPADDING', (0,0), (-1,-1), 4),
        ('BOTTOMPADDING', (0,0), (-1,-1), 4),
        ('LEFTPADDING', (0,0), (-1,-1), 6),
    ]))
    story.append(KeepTogether(c_box))

    story.append(Spacer(1, 6))
    story.append(Paragraph("6. Conclusion & Future Enhancements", h1_style))
    story.append(Paragraph(
        "This project establishes a solid, production-grade foundation for safe LLM deployments. By decoupling business safety rules "
        "into declarative YAML configurations and enforcing them through strict pre- and post-generation filters, organizations can "
        "drastically reduce legal, reputational, and technical risks. Future roadmap expansions include integrating vector embedding-based "
        "semantic toxicity classifiers, token-bucket rate limiting per API key, and distributed audit logging via OpenTelemetry.",
        body_style
    ))

    # Build the document
    doc.build(story, canvasmaker=NumberedCanvas)
    print(f"Successfully generated PDF: {filename}")

if __name__ == "__main__":
    build_pdf()
