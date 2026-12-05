import json
import uuid

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.ai.llm_provider import LLMProvider
from app.ai.prompts import get_system_prompt
from app.ai.retrieval_service import retrieve_relevant_documents
from app.ai.sql_query_service import query_structured_transparency_data
from app.models import ChatbotConversation, ChatbotMessage, PlatformSetting


def _format_inr_crore(amount: float) -> str:
    crore = amount / 10_000_000
    return f"₹{crore:,.2f} Cr (₹{amount:,.2f})"


def _build_grounded_fallback_answer(user_message: str, language: str, sql_ctx: dict, docs: list[dict]) -> str:
    is_hi = language.lower().startswith("hi")
    q = user_message.lower()

    if "state_detail" in sql_ctx:
        sd = sql_ctx["state_detail"]
        if sd["integration_status"] == "not_integrated":
            if is_hi:
                return (
                    f"{sd['name']} वर्तमान में JAN NIDHI में 'Not integrated' (अभी एकीकृत नहीं) के रूप में दर्ज है। "
                    "इसका अर्थ है कि इस राज्य/केंद्र शासित प्रदेश के आधिकारिक वित्तीय या परियोजना API स्रोत अभी तक नहीं जोड़े गए हैं।"
                )
            return (
                f"{sd['name']} is currently marked **Not integrated** in JAN NIDHI. "
                "No official state or project API feed has been connected for this entity yet; data coverage expands progressively as authorized sources are onboarded."
            )

        proj_lines = "\n".join(
            f"- **{p['code']}** — {p['name']} (Status: {p['status']}, Physical Progress: {p['physical_progress_pct']}%)"
            for p in sd["projects"][:5]
        )
        if is_hi:
            return (
                f"**{sd['name']}** का सत्यापित वित्तीय विवरण:\n"
                f"- आवंटित (Allocated): {_format_inr_crore(sd['allocated'])}\n"
                f"- स्वीकृत (Sanctioned): {_format_inr_crore(sd['sanctioned'])}\n"
                f"- जारी (Released): {_format_inr_crore(sd['released'])}\n"
                f"- दर्ज व्यय (Recorded Expenditure): {_format_inr_crore(sd['recorded_expenditure'])}\n\n"
                f"प्रमुख परियोजनाएँ:\n{proj_lines}"
            )
        return (
            f"Verified JAN NIDHI summary for **{sd['name']}** (status: `{sd['integration_status']}`):\n"
            f"- **Allocated**: {_format_inr_crore(sd['allocated'])}\n"
            f"- **Sanctioned**: {_format_inr_crore(sd['sanctioned'])}\n"
            f"- **Released**: {_format_inr_crore(sd['released'])}\n"
            f"- **Recorded Expenditure**: {_format_inr_crore(sd['recorded_expenditure'])}\n\n"
            f"Note: Financial utilization is tracked separately from officially reported physical progress.\n\n"
            f"**Projects:**\n{proj_lines}"
        )

    if "project_detail" in sql_ctx:
        pd = sql_ctx["project_detail"]
        ctrs = ", ".join(f"{c['name']} (Reg: {c['registration_number']})" for c in pd["contractors"]) or "Not listed"
        if is_hi:
            return (
                f"**{pd['project_code']} — {pd['name']}**\n"
                f"- स्थिति: {pd['status']} | आधिकारिक भौतिक प्रगति: {pd['official_physical_progress_pct']}%\n"
                f"- स्वीकृत राशि: {_format_inr_crore(pd['sanctioned'])} | जारी: {_format_inr_crore(pd['released'])} | व्यय: {_format_inr_crore(pd['recorded_expenditure'])}\n"
                f"- सूचीबद्ध ठेकेदार: {ctrs}\n"
                f"- मूल स्रोत: {pd['source_name']} ({pd['source_url']})"
            )
        return (
            f"**{pd['project_code']} — {pd['name']}**\n"
            f"- **Status**: `{pd['status']}` | **Official Physical Progress**: {pd['official_physical_progress_pct']}%\n"
            f"- **Sanctioned**: {_format_inr_crore(pd['sanctioned'])}\n"
            f"- **Released**: {_format_inr_crore(pd['released'])}\n"
            f"- **Recorded Expenditure**: {_format_inr_crore(pd['recorded_expenditure'])}\n"
            f"- **Listed Contractor**: {ctrs}\n"
            f"- **Source**: {pd['source_name']} ({pd['source_url']})\n\n"
            "*Financial utilization is kept separate from physical completion.*"
        )

    if "scheme_detail" in sql_ctx:
        sc = sql_ctx["scheme_detail"]
        return (
            f"**{sc['name']}** (`{sc['scheme_code']}`):\n"
            f"- **Allocated**: {_format_inr_crore(sc['allocated'])}\n"
            f"- **Sanctioned**: {_format_inr_crore(sc['sanctioned'])}\n"
            f"- **Released**: {_format_inr_crore(sc['released'])}\n"
            f"- **Recorded Expenditure**: {_format_inr_crore(sc['recorded_expenditure'])}\n"
            f"- **Source URL**: {sc['source_url']}"
        )

    if "district_detail" in sql_ctx:
        dd = sql_ctx["district_detail"]
        plist = "\n".join(
            f"- **{p['code']}**: {p['name']} ({p['status']}, Physical: {p['physical_progress_pct']}%)"
            for p in dd["projects"]
        )
        return (
            f"**{dd['name']} District Summary**:\n"
            f"- **Released**: {_format_inr_crore(dd['released'])}\n"
            f"- **Recorded Expenditure**: {_format_inr_crore(dd['recorded_expenditure'])}\n\n"
            f"**Projects**:\n{plist or 'No projects synced yet.'}"
        )

    nat = sql_ctx["national_overview"]
    fy_lines = "\n".join(
        f"- **FY {row['financial_year']}**: Released {_format_inr_crore(row['released'])} | Expenditure {_format_inr_crore(row['expenditure'])}"
        for row in nat["financial_year_comparison"]
    )
    doc_lines = "\n".join(f"- [{d['title']}]({d['source_url']}): {d['excerpt'][:160]}..." for d in docs[:2])
    states_list = ", ".join(nat["integrated_states_uts"])

    if "integrated" in q or "राज्य" in q or "which states" in q:
        if is_hi:
            return (
                f"वर्तमान में **{nat['total_states_uts_count']} राज्यों और केंद्र शासित प्रदेशों** में से **{nat['integrated_states_count']}** एकीकृत हैं: {states_list}।\n"
                "अन्य राज्य/UT पारदर्शिता के लिए 'Not integrated' के रूप में दिखाए जाते हैं।"
            )
        return (
            f"Currently **{nat['integrated_states_count']} of {nat['total_states_uts_count']} States & UTs** have active datasets integrated in JAN NIDHI: **{states_list}**.\n"
            "All remaining States and UTs are structured in the database and transparently marked **Not integrated** until authorized feeds are connected."
        )

    if is_hi:
        return (
            f"**JAN NIDHI राष्ट्रीय सारांश** ({nat['integrated_states_count']} एकीकृत राज्य/UT):\n"
            f"- कुल आवंटित: {_format_inr_crore(nat['total_allocated'])}\n"
            f"- कुल स्वीकृत: {_format_inr_crore(nat['total_sanctioned'])}\n"
            f"- कुल जारी: {_format_inr_crore(nat['total_released'])}\n"
            f"- कुल दर्ज व्यय: {_format_inr_crore(nat['total_recorded_expenditure'])}\n\n"
            f"वित्त वर्ष तुलना:\n{fy_lines}"
        )

    return (
        f"**JAN NIDHI National Overview** ({nat['integrated_states_count']} integrated States/UTs: {states_list}):\n"
        f"- **Total Allocated**: {_format_inr_crore(nat['total_allocated'])}\n"
        f"- **Total Sanctioned**: {_format_inr_crore(nat['total_sanctioned'])}\n"
        f"- **Total Released**: {_format_inr_crore(nat['total_released'])}\n"
        f"- **Total Recorded Expenditure**: {_format_inr_crore(nat['total_recorded_expenditure'])}\n\n"
        f"**Financial Year Comparison**:\n{fy_lines}\n\n"
        + (f"**Related Official Documents**:\n{doc_lines}" if doc_lines else "")
    )


async def handle_chat_query(
    db: Session,
    *,
    message: str,
    language: str = "en",
    session_token: str | None = None,
    conversation_id: uuid.UUID | None = None,
) -> dict:
    token = session_token or str(uuid.uuid4())
    conv = None
    if conversation_id:
        conv = db.get(ChatbotConversation, conversation_id)
    if not conv:
        conv = ChatbotConversation(session_token=token, language=language, title=message[:100])
        db.add(conv)
        db.flush()

    db.add(ChatbotMessage(conversation_id=conv.id, role="user", content=message, language=language))

    sql_ctx = query_structured_transparency_data(db, message)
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

    fallback_answer = _build_grounded_fallback_answer(message, language, sql_ctx, docs)

    ai_setting = db.scalar(select(PlatformSetting).where(PlatformSetting.key == "ai_config"))
    provider_override = ai_setting.value_json.get("provider") if ai_setting else None

    llm = LLMProvider()
    user_prompt = (
        f"User question ({language}): {message}\n\n"
        f"Verified SQL Context:\n{json.dumps(sql_ctx, default=str)}\n\n"
        f"Official Document Excerpts:\n{json.dumps(docs, default=str)}"
    )
    answer, provider_used = await llm.generate(
        system_prompt=get_system_prompt(language),
        user_prompt=user_prompt,
        fallback_answer=fallback_answer,
        provider_override=provider_override,
    )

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
