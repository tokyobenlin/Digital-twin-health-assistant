# medical_assistant.py

import streamlit as st
from io import BytesIO

from app.services.ocr import extract_text_from_pdf, to_markdown
from app.services.security import is_malicious_file
from app.services.agents.medical_agent import run_medical_agent, medical_web_search_tool

# -------------------- Page Config --------------------
st.set_page_config(page_title="Digital Twin Health Assistant", layout="wide")

# -------------------- CSS Styling (Embedded) --------------------
st.markdown("""
<style>
/* Background and text */
body, .css-18e3th9 {background-color: #0f172a; color: #f8fafc;}
h1, h2, h3, h4, h5, h6 {color: #f8fafc; font-family: 'Inter', sans-serif;}

/* Header */
.header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding: 1rem 2rem;
    background-color: #1e293b;
    border-bottom: 1px solid #334155;
    border-radius: 0.5rem;
    margin-bottom: 1rem;
}
.header h1 {
    font-size: 1.75rem;
    font-weight: 700;
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    display: flex;
    align-items: center;
    gap: 0.5rem;
}
.header .theme-toggle {
    cursor: pointer;
    font-size: 1.25rem;
}

/* Navigation buttons */
.nav-btn {
    padding: 0.75rem 1.5rem;
    margin-right: 0.5rem;
    border-radius: 0.5rem;
    font-weight: 500;
    cursor: pointer;
    border: 2px solid transparent;
    background-color: #1e293b;
    color: #cbd5e1;
    transition: all 0.2s;
}
.nav-btn.active {
    color: #3b82f6;
    border-bottom: 3px solid #3b82f6;
}
.nav-btn:hover {
    color: #f8fafc;
    background-color: #334155;
}

/* Card style output */
.card {
    background-color: #1e293b;
    padding: 1rem;
    border-radius: 0.5rem;
    margin: 1rem 0;
    border: 1px solid #334155;
}

/* Buttons inside cards */
button.stButton>button {
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    color: white;
    border-radius: 0.5rem;
    padding: 0.5rem 1rem;
    font-weight: 500;
}
button.stButton>button:hover {
    filter: brightness(1.1);
}
</style>
""", unsafe_allow_html=True)

# -------------------- Header --------------------
col1, col2 = st.columns([6,1])
with col1:
    st.markdown('<div class="header"><h1>🏥 Digital Twin Health Assistant</h1></div>', unsafe_allow_html=True)
with col2:
    theme_toggle = st.button("🌙 / ☀️", key="theme_toggle")

# -------------------- Navigation --------------------
current_view = st.session_state.get("current_view", "upload")
col1, col2, col3 = st.columns([1,1,1])
with col1:
    if st.button("📄 Upload Report", key="nav_upload"):
        st.session_state.current_view = "upload"
with col2:
    if st.button("💬 Chat with AI", key="nav_chat"):
        st.session_state.current_view = "chat"
with col3:
    if st.button("🧬 Digital Representation", key="nav_digital"):
        st.session_state.current_view = "digital"

current_view = st.session_state.get("current_view", "upload")

# -------------------- Llama-safe PDF chunking --------------------
def chunk_text(text, max_tokens=800):
  
    approx_chunk_size = max_tokens * 4  # 1 token ~ 4 chars
    chunks = []
    start = 0
    while start < len(text):
        chunk = text[start:start + approx_chunk_size]
        chunks.append(chunk.strip())
        start += approx_chunk_size
    return chunks

# -------------------- Upload PDF --------------------
if current_view == "upload":
    st.subheader("Upload your lab report (PDF)")
    uploaded_file = st.file_uploader("Choose PDF", type="pdf")
    
    if uploaded_file:
        file_bytes = uploaded_file.read()
        malicious, reason = is_malicious_file(file_bytes)
        if malicious:
            st.error(f"⚠️ File is potentially malicious: {reason}")
        else:
            st.success("✅ File passed malware scan")
            st.info("Extracting text from PDF...")
            
            extracted_text = extract_text_from_pdf(file_bytes)
            markdown_text = to_markdown(extracted_text)

            # Use llama-safe chunking
            chunks = chunk_text(markdown_text)
            
            if len(chunks) == 0:
                st.warning("No text found in PDF.")
            else:
                # Slider for multiple pages
                page = 1
                if len(chunks) > 1:
                    page = st.slider("Select Page", min_value=1, max_value=len(chunks), value=1)
                st.markdown(f"<div class='card'>{chunks[page-1]}</div>", unsafe_allow_html=True)

                if st.button(f"Analyze Page {page}"):
                    st.info("Analyzing page...")
                    agent_response = run_medical_agent(
                        session_id="default",
                        user_text="Analyze this lab report page.",
                        context_report=chunks[page-1]
                    )
                    st.markdown(f"<div class='card'>{agent_response}</div>", unsafe_allow_html=True)

# -------------------- Chat --------------------
elif current_view == "chat":
    st.subheader("Chat with AI")
    user_input = st.text_input("Your question:")
    if st.button("Send"):
        response = run_medical_agent(session_id="default", user_text=user_input)
        st.markdown(f"<div class='card'>{response}</div>", unsafe_allow_html=True)

# -------------------- Digital Representation --------------------
elif current_view == "digital":
    st.subheader("Digital Representation")
    st.info("This section can display charts or 3D visualizations based on your lab report data.")
