from typing import Any, Dict, List, TypedDict
from langchain_core.messages import BaseMessage

from app.models.db import get_session
from app.models.entities import LabReport
from app.services.web_search import medical_search
from app.services.llama_service import run_llama
from app.config import get_settings


_settings = get_settings()

# --------- Tools (local only) ---------

def simulate_intervention_tool(instruction: str) -> str:
    return (
        "Simulation (educational): Based on typical clinical patterns and literature, here is a qualitative projection and monitoring plan for: "
        + instruction
        + "\n\n- Expected trend: modest improvement over 2-8 weeks depending on baseline and adherence.\n"
          "- Monitoring: repeat relevant labs in 4-8 weeks; track symptoms.\n"
          "- Safety: review contraindications and drug interactions with your clinician.\n"
          "- Note: Individual responses vary; this is not a diagnosis or medical advice."
    )

def latest_report_markdown_tool(session_id: str) -> str:
    with get_session() as session:
        from sqlmodel import select
        report = session.exec(
            select(LabReport).where(LabReport.session_id == session_id).order_by(LabReport.created_at.desc())
        ).first()
        return report.markdown_content if report else ""

def medical_web_search_tool(query: str) -> str:
    results = medical_search(query, _settings.trusted_medical_domains, max_results=5)
    blocks = []
    for r in results:
        src = f"- [{r.get('title')}]({r.get('url')})\n\n{r.get('content') or r.get('snippet') or ''}"
        blocks.append(src)
    return "\n\n".join(blocks) if blocks else "No trusted sources found."


# --------- Language detection helpers ---------

def detect_language_from_text(text: str) -> str | None:
    import re
    if re.search(r'[\u4e00-\u9fff]', text):
        simplified_chars = re.search(r'[\u4e00-\u9fa5]', text)
        traditional_chars = re.search(r'[\u9fa6-\u9fff\uf900-\ufaff]', text)
        if traditional_chars or '臺' in text or '註' in text:
            return 'zh-TW'
        return 'zh-CN'
    if re.search(r'[\u3040-\u309f\u30a0-\u30ff\u4e00-\u9fff]', text):
        if re.search(r'[\u3040-\u309f\u30a0-\u30ff]', text):
            return 'ja'
    if re.search(r'[\uac00-\ud7af\u1100-\u11ff\u3130-\u318f]', text):
        return 'ko'
    if re.search(r'[\u0600-\u06ff\u0750-\u077f\u08a0-\u08ff\ufb50-\ufdff\ufe70-\ufeff]', text):
        return 'ar'
    return None

def get_language_name(lang_code: str) -> str:
    language_map = {
        'zh-CN': 'Simplified Chinese (简体中文)',
        'zh-TW': 'Traditional Chinese (繁體中文)',
        'ja': 'Japanese (日本語)',
        'ko': 'Korean (한국어)',
        'ar': 'Arabic (العربية)',
        'en': 'English',
        'hi': 'Hindi (हिन्दी)',
        'es': 'Spanish (Español)',
        'fr': 'French (Français)',
        'de': 'German (Deutsch)',
        'it': 'Italian (Italiano)',
        'pt': 'Portuguese (Português)',
        'ru': 'Russian (Русский)'
    }
    return language_map.get(lang_code, lang_code)


# --------- Core LLaMA-based Agent ---------

def run_medical_agent(session_id: str, user_text: str, context_report: str | None = None, language: str | None = None) -> str:
    try:
        detected_lang = detect_language_from_text(user_text)
        active_language = detected_lang or language

        if active_language:
            lang_name = get_language_name(active_language)
            lang_instr = (
                f"IMPORTANT: Respond ONLY in {lang_name}. "
                f"Use proper {lang_name} grammar, vocabulary, and cultural context. "
                f"Do not mix languages or add English translations unless specifically requested. "
                f"Maintain medical terminology accuracy in {lang_name}."
            )
        else:
            lang_instr = "Respond in the same language as the user's question, or English if unclear."

        prompt = f"""You are a clinical assistant helping patients and doctors understand lab reports and symptoms.

Context:
- Session ID: {session_id}
- User Question: {user_text}
- Lab Report Context: {context_report[:4000] if context_report else "No lab report available."}

Instructions:
- Use trusted medical sources when searching: {', '.join(_settings.trusted_medical_domains)}
- Always explain uncertainty, recommend follow-up, and include clear actions
- If asked to simulate, provide qualitative trends and monitoring plan, with a medical disclaimer
- Do not provide definitive diagnoses or treatment. Encourage consulting a clinician
- Be helpful, educational, and supportive
- If user asks for nutrition advice, ask them about their age and medical history if not available and then create a chart
- {lang_instr}

Please provide a helpful response to the user's question:
"""

        # Run local model (llama.cpp)
        answer = run_llama(prompt)
        return answer

    except Exception as e:
        return f"I encountered an error: {str(e)}. Please try again."
