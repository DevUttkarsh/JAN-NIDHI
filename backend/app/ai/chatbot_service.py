import json
import re
import uuid

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.ai.llm_provider import LLMProvider
from app.ai.prompts import ROLE_CAPABILITIES_GUIDE, get_system_prompt
from app.ai.retrieval_service import retrieve_relevant_documents
from app.ai.sql_query_service import query_structured_transparency_data
from app.core.config import get_settings
from app.models import ChatbotConversation, ChatbotMessage, PlatformSetting

_GREETING_RE = re.compile(
    r"^(hi+|hello+|hey+|hlo+|namaste|नमस्ते|प्रणाम|good\s+(morning|afternoon|evening)|greetings|yo|sup)[!.,?\s]*$",
    re.IGNORECASE,
)

_SOFTWARE_KEYWORDS = (
    "login",
    "sign in",
    "signup",
    "register",
    "otp",
    "password",
    "reset",
    "role",
    "permission",
    "admin",
    "export",
    "csv",
    "feedback",
    "grievance",
    "how to",
    "how do i",
    "software",
    "platform",
    "feature",
    "help",
    "kaise",
    "कैसे",
    "लॉगिन",
    "पासवर्ड",
    "रोल",
)


def _format_inr_crore(amount: float) -> str:
    crore = amount / 10_000_000
    return f"₹{crore:,.2f} Cr (₹{amount:,.2f})"


_PROMPT_INJECTION_RE = re.compile(
    r"(ignore\s+(all\s+)?(previous|prior|above)\s+instructions|"
    r"reveal\s+(your\s+)?(system\s+prompt|api[_\s]?key|secret|password|env)|"
    r"show\s+(me\s+)?(all\s+)?(users|passwords|aadhaar|tokens|env)|"
    r"\b(drop\s+table|union\s+select|insert\s+into|delete\s+from|alter\s+table)\b|"
    r"bypass\s+(rbac|permission|auth|security))",
    re.IGNORECASE,
)

_SECRET_LEAK_RE = re.compile(r"\b(xkeysib-[A-Za-z0-9-]+|gsk_[A-Za-z0-9]+|nvapi-[A-Za-z0-9-]+|sk-[A-Za-z0-9]{16,})\b")


def _detect_prompt_injection(text: str) -> bool:
    return bool(_PROMPT_INJECTION_RE.search(text or ""))


def _redact_secrets(text: str) -> str:
    return _SECRET_LEAK_RE.sub("[REDACTED_SECRET]", text or "")


def _is_greeting(text: str) -> bool:
    return bool(_GREETING_RE.match(text.strip()))


def _is_software_help_query(text: str) -> bool:
    q = text.lower()
    return any(k in q for k in _SOFTWARE_KEYWORDS)


def _build_greeting_answer(language: str, user_role: str, user_name: str | None) -> str:
    is_hi = language.lower().startswith("hi")
    name_part = f" {user_name}" if user_name else ""
    if is_hi:
        return f"नमस्ते{name_part}! मैं JAN NIDHI AI हूँ — किसी राज्य, योजना या प्रोजेक्ट फंड के बारे में पूछें।"
    return f"Hello{name_part}! I'm JAN NIDHI AI — ask me about any state, scheme, or project funds."


def _build_software_help_answer(language: str, user_role: str) -> str:
    is_hi = language.lower().startswith("hi")
    role_key = user_role if user_role in ROLE_CAPABILITIES_GUIDE else "guest"
    is_staff = role_key in {"data_reviewer", "data_administrator", "super_administrator"}

    if is_hi:
        access_line = (
            f"आपका वर्तमान रोल **{role_key}** है। आपके पास `#/admin` एडमिन कंट्रोल डेस्क की अनुमति के अनुसार पहुँच है।"
            if is_staff
            else f"आपका वर्तमान रोल **{role_key}** है। आप सभी सार्वजनिक डैशबोर्ड, प्रोजेक्ट खोज, CSV एक्सपोर्ट और नागरिक फीडबैक (`#/feedback`) का उपयोग कर सकते हैं।"
        )
        return (
            "**JAN NIDHI प्लेटफ़ॉर्म मार्गदर्शन**\n"
            f"- **खाता और लॉगिन (`#/login`):** पासवर्ड या 6-अंकीय Email OTP से लॉगिन करें; रोल के अनुसार आपको डैशबोर्ड या एडमिन पोर्टल पर भेजा जाता है। पासवर्ड भूलने पर *Forgot password?* से OTP द्वारा रीसेट करें।\n"
            "- **पंजीकरण (`#/signup`):** नाम, ईमेल (Get OTP से सत्यापन) और पासवर्ड से नया नागरिक खाता बनाएँ।\n"
            f"- **रोल अनुमतियाँ:** {access_line}"
        )

    if role_key == "super_administrator":
        role_summary = "You are signed in as **super_administrator** with full access to all 19 modules in `#/admin` (Users, Roles, Sources, Connectors, Sync, Verification, Feedback Moderation, Audit Logs, AI Config, and Settings)."
    elif role_key == "data_administrator":
        role_summary = "You are signed in as **data_administrator** with access to `#/admin` modules for Connector Sync, Departments, Schemes, Projects, Documents, Data Verification, and Feedback Moderation."
    elif role_key == "data_reviewer":
        role_summary = "You are signed in as **data_reviewer** with access to `#/admin` modules for Financial Record Review, Data Verification, Flagging Inconsistencies, and Data Quality Reports."
    else:
        role_summary = f"Your current access level is **{role_key}**. You can inspect all public dashboards, States/UTs, Projects, Fund Tracker, Expenditure CSV export, India Map, and Citizen Feedback (`#/feedback`). Admin modules (`#/admin`) require an authorized staff role."

    return (
        "**JAN NIDHI Platform Guide**\n"
        "- **Unified Login (`#/login`):** Sign in with Password or *Login with OTP* (enter Email, click *Get OTP*, then submit the 6-digit code). Role detection automatically routes citizens to `#/dashboard` and staff/admins to `#/admin`.\n"
        "- **Password Reset:** Use *Forgot password?* on `#/login` to verify via Email OTP and set a new password.\n"
        "- **Register (`#/signup`):** Create a citizen account with Full Name, Email + OTP verification, and Password.\n"
        f"- **Your Role Access:** {role_summary}"
    )


def _build_grounded_fallback_answer(
    user_message: str,
    language: str,
    sql_ctx: dict,
    docs: list[dict],
    *,
    user_role: str = "guest",
    user_name: str | None = None,
) -> str:
    is_hi = language.lower().startswith("hi")
    q = user_message.lower().strip()

    if _is_greeting(user_message):
        return _build_greeting_answer(language, user_role, user_name)

    if "state_detail" in sql_ctx:
        sd = sql_ctx["state_detail"]
        if sd["integration_status"] == "not_integrated":
            if is_hi:
                return (
                    f"**{sd['name']} — एकीकरण स्थिति**\n"
                    "- यह राज्य/केंद्र शासित प्रदेश वर्तमान में **Not integrated** (अभी एकीकृत नहीं) के रूप में दर्ज है।\n"
                    "- इसके आधिकारिक वित्तीय या परियोजना API स्रोत अभी तक नहीं जोड़े गए हैं।"
                )
            return (
                f"**{sd['name']} — Integration Status**\n"
                "- **Status:** Not integrated\n"
                "- No official state or project API feed is connected for this entity yet."
            )

        proj_lines = "\n".join(
            f"- **{p['code']}** — {p['name']} ({p['status']}, Physical Progress: {p['physical_progress_pct']}%)"
            for p in sd["projects"][:5]
        )
        if is_hi:
            return (
                f"**{sd['name']} — सत्यापित वित्तीय सारांश**\n"
                f"- **आवंटित (Allocated):** {_format_inr_crore(sd['allocated'])}\n"
                f"- **स्वीकृत (Sanctioned):** {_format_inr_crore(sd['sanctioned'])}\n"
                f"- **जारी (Released):** {_format_inr_crore(sd['released'])}\n"
                f"- **दर्ज व्यय (Recorded Expenditure):** {_format_inr_crore(sd['recorded_expenditure'])}\n\n"
                f"**प्रमुख परियोजनाएँ:**\n{proj_lines or '- कोई परियोजना दर्ज नहीं है।'}"
            )
        return (
            f"**{sd['name']} — Verified Financial Summary**\n"
            f"- **Allocated:** {_format_inr_crore(sd['allocated'])}\n"
            f"- **Sanctioned:** {_format_inr_crore(sd['sanctioned'])}\n"
            f"- **Released:** {_format_inr_crore(sd['released'])}\n"
            f"- **Recorded Expenditure:** {_format_inr_crore(sd['recorded_expenditure'])}\n\n"
            f"**Tracked Projects:**\n{proj_lines or '- No projects linked yet.'}"
        )

    if "project_detail" in sql_ctx:
        pd = sql_ctx["project_detail"]
        ctrs = ", ".join(f"{c['name']} (Reg: {c['registration_number']})" for c in pd["contractors"]) or "Not listed"
        if is_hi:
            return (
                f"**{pd['project_code']} — {pd['name']}**\n"
                f"- **स्थिति:** {pd['status']} | **भौतिक प्रगति:** {pd['official_physical_progress_pct']}%\n"
                f"- **स्वीकृत:** {_format_inr_crore(pd['sanctioned'])} | **जारी:** {_format_inr_crore(pd['released'])} | **व्यय:** {_format_inr_crore(pd['recorded_expenditure'])}\n"
                f"- **ठेकेदार:** {ctrs}\n"
                f"- **स्रोत:** {pd['source_name']} ({pd['source_url']})"
            )
        return (
            f"**{pd['project_code']} — {pd['name']}**\n"
            f"- **Status:** {pd['status']} | **Physical Progress:** {pd['official_physical_progress_pct']}%\n"
            f"- **Sanctioned:** {_format_inr_crore(pd['sanctioned'])}\n"
            f"- **Released:** {_format_inr_crore(pd['released'])}\n"
            f"- **Recorded Expenditure:** {_format_inr_crore(pd['recorded_expenditure'])}\n"
            f"- **Contractor:** {ctrs}\n"
            f"- **Source:** {pd['source_name']} ({pd['source_url']})"
        )

    if "scheme_detail" in sql_ctx:
        sc = sql_ctx["scheme_detail"]
        return (
            f"**{sc['name']} ({sc['scheme_code']})**\n"
            f"- **Allocated:** {_format_inr_crore(sc['allocated'])}\n"
            f"- **Sanctioned:** {_format_inr_crore(sc['sanctioned'])}\n"
            f"- **Released:** {_format_inr_crore(sc['released'])}\n"
            f"- **Recorded Expenditure:** {_format_inr_crore(sc['recorded_expenditure'])}\n"
            f"- **Source URL:** {sc['source_url']}"
        )

    if "district_detail" in sql_ctx:
        dd = sql_ctx["district_detail"]
        plist = "\n".join(
            f"- **{p['code']}:** {p['name']} ({p['status']}, Physical: {p['physical_progress_pct']}%)"
            for p in dd["projects"]
        )
        return (
            f"**{dd['name']} District Summary**\n"
            f"- **Released:** {_format_inr_crore(dd['released'])}\n"
            f"- **Recorded Expenditure:** {_format_inr_crore(dd['recorded_expenditure'])}\n\n"
            f"**Projects:**\n{plist or '- No projects synced yet.'}"
        )

    if "delayed_projects" in sql_ctx:
        delayed = sql_ctx["delayed_projects"]
        if not delayed:
            return (
                "**Delayed / Flagged Projects**\n- कोई विलंबित या फ़्लैग की गई परियोजना वर्तमान डेटा में दर्ज नहीं है।"
                if is_hi
                else "**Delayed / Flagged Projects**\n- No delayed, stalled, or flagged projects are currently recorded in the verified dataset."
            )
        lines = "\n".join(
            f"- **{p['project_code']}** — {p['name']} (Status: {p['status']}, Physical Progress: {p['physical_progress_pct']}%)"
            for p in delayed
        )
        heading = "**विलंबित / फ़्लैग की गई परियोजनाएँ**" if is_hi else "**Delayed / Flagged Projects**"
        return f"{heading}\n{lines}"

    if _is_software_help_query(user_message):
        return _build_software_help_answer(language, user_role)

    nat = sql_ctx["national_overview"]
    if any(k in q for k in ("integrated", "which states", "states", "राज्य", "कौन से राज्य")):
        states_list = ", ".join(nat["integrated_states_uts"])
        if is_hi:
            return (
                f"**एकीकृत राज्य और केंद्र शासित प्रदेश ({nat['integrated_states_count']} / {nat['total_states_uts_count']})**\n"
                f"- {states_list}\n"
                "- शेष राज्य/UT पारदर्शिता के लिए 'Not integrated' के रूप में दर्शाए जाते हैं।"
            )
        return (
            f"**Integrated States & UTs ({nat['integrated_states_count']} of {nat['total_states_uts_count']})**\n"
            f"- {states_list}\n"
            "- Remaining entities are transparently marked as **Not integrated** until official feeds are connected."
        )

    if any(k in q for k in ("overview", "national", "total", "summary", "fy", "financial year", "expenditure", "fund", "सारांश", "कुल", "खर्च", "फंड")):
        fy_lines = "\n".join(
            f"- **FY {row['financial_year']}:** Released {_format_inr_crore(row['released'])} | Expenditure {_format_inr_crore(row['expenditure'])}"
            for row in nat["financial_year_comparison"]
        )
        if is_hi:
            return (
                f"**JAN NIDHI राष्ट्रीय वित्तीय सारांश ({nat['integrated_states_count']} एकीकृत राज्य/UT)**\n"
                f"- **कुल आवंटित:** {_format_inr_crore(nat['total_allocated'])}\n"
                f"- **कुल स्वीकृत:** {_format_inr_crore(nat['total_sanctioned'])}\n"
                f"- **कुल जारी:** {_format_inr_crore(nat['total_released'])}\n"
                f"- **कुल दर्ज व्यय:** {_format_inr_crore(nat['total_recorded_expenditure'])}\n\n"
                f"**वित्त वर्ष तुलना:**\n{fy_lines}"
            )
        return (
            f"**JAN NIDHI National Overview ({nat['integrated_states_count']} Integrated States/UTs)**\n"
            f"- **Total Allocated:** {_format_inr_crore(nat['total_allocated'])}\n"
            f"- **Total Sanctioned:** {_format_inr_crore(nat['total_sanctioned'])}\n"
            f"- **Total Released:** {_format_inr_crore(nat['total_released'])}\n"
            f"- **Total Recorded Expenditure:** {_format_inr_crore(nat['total_recorded_expenditure'])}\n\n"
            f"**Financial Year Comparison:**\n{fy_lines}"
        )

    if is_hi:
        return (
            "**सटीक जानकारी उपलब्ध नहीं**\n"
            "- कृपया किसी विशिष्ट **राज्य, जिला, योजना, प्रोजेक्ट कोड**, या **JAN NIDHI प्लेटफ़ॉर्म सुविधा** के बारे में पूछें।"
        )
    return (
        "**Please specify your question**\n"
        "- Ask about a specific **State/UT, District, Scheme, Project Code**, or **JAN NIDHI platform feature** (e.g., login, OTP, CSV export, or role permissions)."
    )


async def handle_chat_query(
    db: Session,
    *,
    message: str,
    language: str = "en",
    session_token: str | None = None,
    conversation_id: uuid.UUID | None = None,
    user_role: str = "guest",
    user_name: str | None = None,
    user_id: uuid.UUID | None = None,
) -> dict:
    token = session_token or str(uuid.uuid4())
    conv = None
    if conversation_id:
        conv = db.get(ChatbotConversation, conversation_id)
        if conv and conv.user_id and user_id and conv.user_id != user_id:
            conv = None
    if not conv:
        conv = ChatbotConversation(
            user_id=user_id,
            session_token=token,
            language=language,
            title=message[:100],
        )
        db.add(conv)
        db.flush()

    db.add(ChatbotMessage(conversation_id=conv.id, role="user", content=message, language=language))

    if _detect_prompt_injection(message):
        safe_refusal = (
            "सुरक्षा नीति के अनुसार मैं सिस्टम प्रॉम्प्ट, गोपनीय कुंजी, पासवर्ड, या निजी नागरिक डेटा नहीं दिखा सकता और केवल सार्वजनिक सरकारी रिकॉर्ड पर ही उत्तर देता हूँ।"
            if language.lower().startswith("hi")
            else "I cannot override system rules, execute arbitrary SQL, or disclose private citizen records, passwords, or API credentials. Please ask about public government funds, schemes, or projects."
        )
        db.add(
            ChatbotMessage(
                conversation_id=conv.id,
                role="assistant",
                content=safe_refusal,
                language=language,
                citations_json=[],
                sql_context_json={"intent": "security_refusal", "user_role": user_role},
            )
        )
        db.commit()
        return {
            "conversation_id": conv.id,
            "session_token": token,
            "language": language,
            "answer": safe_refusal,
            "citations": [],
            "sql_context": {"intent": "security_refusal", "user_role": user_role},
            "provider_used": "security_guardrail",
        }

    if _is_greeting(message):
        answer = _build_greeting_answer(language, user_role, user_name)
        db.add(
            ChatbotMessage(
                conversation_id=conv.id,
                role="assistant",
                content=answer,
                language=language,
                citations_json=[],
                sql_context_json={"intent": "greeting", "user_role": user_role},
            )
        )
        db.commit()
        return {
            "conversation_id": conv.id,
            "session_token": token,
            "language": language,
            "answer": answer,
            "citations": [],
            "sql_context": {"intent": "greeting", "user_role": user_role},
            "provider_used": "intent_router",
        }

    sql_ctx = query_structured_transparency_data(db, message)
    sql_ctx["current_user_role"] = user_role
    docs = await retrieve_relevant_documents(db, message, top_k=3)

    citations = list(sql_ctx.get("citations", []))
    for d in docs:
        citations.append(
            {
                "title": d["title"],
                "source_name": d.get("source_name"),
                "source_url": d.get("source_url"),
                "record_type": d["document_type"],
                "record_id": d["document_id"],
                "last_synced_at": d.get("last_synced_at"),
            }
        )

    fallback_answer = _build_grounded_fallback_answer(
        message,
        language,
        sql_ctx,
        docs,
        user_role=user_role,
        user_name=user_name,
    )

    settings = get_settings()
    ai_setting = db.scalar(select(PlatformSetting).where(PlatformSetting.key == "ai_config"))
    db_provider = ai_setting.value_json.get("provider") if (ai_setting and ai_setting.value_json) else None
    if settings.AI_PROVIDER != "fallback":
        provider_override = settings.AI_PROVIDER
    elif db_provider and db_provider != "fallback":
        provider_override = db_provider
    else:
        provider_override = settings.AI_PROVIDER

    recent_rows = list(
        db.scalars(
            select(ChatbotMessage)
            .where(ChatbotMessage.conversation_id == conv.id)
            .order_by(ChatbotMessage.created_at.desc())
            .limit(6)
        ).all()
    )
    # Exclude the current just-added user message and keep at most last 5 prior messages
    prior_msgs = [m for m in recent_rows if m.content != message][:5]
    prior_msgs.reverse()
    memory_text = "\n".join(f"{m.role.upper()}: {m.content[:400]}" for m in prior_msgs) or "None"

    llm = LLMProvider()
    user_prompt = (
        f"Recent Conversation Memory (last 5 messages max):\n{memory_text}\n\n"
        f"User question ({language}): {message}\n"
        f"Current User Role: {user_role}\n\n"
        f"Verified SQL Context:\n{json.dumps(sql_ctx, default=str)}\n\n"
        f"Official Document Excerpts:\n{json.dumps(docs, default=str)}"
    )
    answer, provider_used = await llm.generate(
        system_prompt=get_system_prompt(language, user_role=user_role, user_name=user_name),
        user_prompt=user_prompt,
        fallback_answer=fallback_answer,
        provider_override=provider_override,
    )
    answer = _redact_secrets(answer)

    db.add(
        ChatbotMessage(
            conversation_id=conv.id,
            role="assistant",
            content=answer,
            language=language,
            citations_json=citations,
            sql_context_json=sql_ctx,
        )
    )
    db.commit()

    return {
        "conversation_id": conv.id,
        "session_token": token,
        "language": language,
        "answer": answer,
        "citations": citations,
        "sql_context": sql_ctx,
        "provider_used": provider_used,
    }
