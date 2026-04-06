import streamlit as st
import os
from dotenv import load_dotenv
from utils.rag_engine import LegalRAG
from utils.risk_detector import detect_risk_level, extract_urgency_entities
from utils.emotion_analyzer import detect_emotion, tailor_response
from utils.health_scorecard import calculate_score, display_scorecard
from utils.document_analyzer import analyze_document
from deep_translator import GoogleTranslator
import tempfile
import shutil

load_dotenv()

st.set_page_config(page_title="AI Public Defender", page_icon="⚖️", layout="wide")

# ---------- Custom CSS for Modern Sleek Look ----------
st.markdown("""
<style>
    /* Import font */
    @import url('https://fonts.googleapis.com/css2?family=Inter:opsz,wght@14..32,300;14..32,400;14..32,600;14..32,700&display=swap');
    
    html, body, [class*="css"] {
        font-family: 'Inter', sans-serif;
    }
    
    /* Main background gradient */
    .stApp {
        background: linear-gradient(135deg, #0f172a 0%, #1e1b4b 100%);
        background-attachment: fixed;
    }
    
    /* Glassmorphism card */
    .glass-card {
        background: rgba(30, 41, 59, 0.6);
        backdrop-filter: blur(12px);
        border: 1px solid rgba(245, 158, 11, 0.2);
        border-radius: 1.5rem;
        padding: 1.5rem;
        margin-bottom: 1.5rem;
        box-shadow: 0 8px 32px rgba(0,0,0,0.2);
        transition: all 0.3s ease;
    }
    .glass-card:hover {
        border-color: rgba(245, 158, 11, 0.5);
        box-shadow: 0 12px 48px rgba(0,0,0,0.3);
    }
    
    /* Headers */
    h1 {
        font-size: 3rem !important;
        font-weight: 800 !important;
        background: linear-gradient(135deg, #fbbf24, #f59e0b);
        -webkit-background-clip: text !important;
        background-clip: text !important;
        color: transparent !important;
        text-align: center;
    }
    h2, h3 {
        color: #fbbf24 !important;
        font-weight: 600 !important;
    }
    
    /* Input fields */
    .stTextArea textarea, .stTextInput input {
        background-color: rgba(15, 23, 42, 0.8) !important;
        border: 1px solid #334155 !important;
        border-radius: 1rem !important;
        color: white !important;
        font-size: 1rem !important;
        padding: 0.75rem !important;
    }
    .stTextArea textarea:focus, .stTextInput input:focus {
        border-color: #f59e0b !important;
        box-shadow: 0 0 0 2px rgba(245,158,11,0.2) !important;
    }
    
    /* Buttons */
    .stButton > button {
        background: linear-gradient(135deg, #f59e0b, #d97706) !important;
        color: white !important;
        border: none !important;
        border-radius: 2rem !important;
        padding: 0.6rem 1.5rem !important;
        font-weight: 600 !important;
        transition: all 0.2s ease !important;
        width: 100%;
    }
    .stButton > button:hover {
        transform: scale(1.02);
        box-shadow: 0 4px 12px rgba(245,158,11,0.4);
    }
    
    /* Expander */
    .streamlit-expanderHeader {
        background-color: rgba(30, 41, 59, 0.8) !important;
        border-radius: 1rem !important;
        color: #fbbf24 !important;
    }
    .streamlit-expanderContent {
        background-color: rgba(15, 23, 42, 0.6) !important;
        border-radius: 1rem !important;
        padding: 1rem !important;
    }
    
    /* Alert boxes */
    .stAlert {
        border-radius: 1rem !important;
        border-left: 4px solid #f59e0b !important;
    }
    
    /* File uploader */
    .stFileUploader {
        background-color: rgba(30, 41, 59, 0.4) !important;
        border-radius: 1rem !important;
        padding: 0.5rem;
    }
    
    /* Custom animated banner */
    @keyframes pulse {
        0% { box-shadow: 0 0 0 0 rgba(245,158,11,0.4); }
        70% { box-shadow: 0 0 0 10px rgba(245,158,11,0); }
        100% { box-shadow: 0 0 0 0 rgba(245,158,11,0); }
    }
    .emergency-critical {
        animation: pulse 1.5s infinite;
    }
    
    /* Sidebar styling */
    .css-1d391kg {
        background-color: rgba(15, 23, 42, 0.8) !important;
        backdrop-filter: blur(8px);
    }
</style>
""", unsafe_allow_html=True)

# ---------- Initialize RAG (cached) ----------
@st.cache_resource
def init_rag():
    return LegalRAG(docs_folder="legal_docs")

rag = init_rag()

# ---------- Translation helpers ----------
def translate_text(text, target_lang):
    if target_lang == 'en' or not text:
        return text
    try:
        translator = GoogleTranslator(source='auto', target=target_lang)
        return translator.translate(text)
    except:
        return text

# ---------- Sidebar ----------
with st.sidebar:
    st.markdown("### ⚖️ AI Public Defender")
    st.markdown("---")
    lang = st.selectbox("🌐 Language", ["English", "हिन्दी", "ಕನ್ನಡ"], index=0)
    lang_map = {"English": "en", "हिन्दी": "hi", "ಕನ್ನಡ": "kn"}
    target_lang = lang_map[lang]
    
    st.markdown("### 📞 Need human help?")
    with st.form("callback"):
        name = st.text_input("Your name")
        phone = st.text_input("Phone number")
        submitted = st.form_submit_button("Request callback")
        if submitted and name and phone:
            st.success("✅ Demo: Callback request sent (simulated).")
    
    st.markdown("---")
    st.markdown("### 📜 Free Legal Aid")
    st.markdown("- NALSA: **15100**\n- Nyaya Bandhu: **14454**\n- Women Helpline: **181**")

# ---------- Main content ----------
st.title("AI Public Defender")

st.markdown("""
<div style="text-align: center; margin-bottom: 2rem;">
    <p style="color: #94a3b8; background: rgba(0,0,0,0.3); padding: 0.5rem; border-radius: 1rem;">
        ⚠️ This tool provides general legal information, not legal advice. If in immediate danger, call 100.
    </p>
</div>
""", unsafe_allow_html=True)

# Document upload
uploaded_file = st.file_uploader("📄 Upload a legal notice (image or PDF)", type=["jpg", "png", "jpeg", "pdf"])
doc_text = ""
doc_info = {}
if uploaded_file:
    with tempfile.NamedTemporaryFile(delete=False, suffix=os.path.splitext(uploaded_file.name)[1]) as tmp:
        tmp.write(uploaded_file.getvalue())
        tmp_path = tmp.name
    try:
        doc_text, doc_info = analyze_document(tmp_path, uploaded_file.type)
        if doc_info:
            st.success("✅ Document analyzed!")
            with st.expander("📋 Extracted information"):
                for k, v in doc_info.items():
                    st.write(f"**{k.replace('_',' ').title()}:** {v}")
    finally:
        os.unlink(tmp_path)

# User question
user_query = st.text_area("Describe your legal situation", height=150, placeholder="e.g., 'My landlord locked me out today' or 'I'm scared, my husband hit me'")

if st.button("Get Guidance", type="primary", use_container_width=True):
    if not user_query.strip():
        st.warning("Please describe your situation.")
    else:
        combined = user_query
        if doc_text:
            combined += f"\n\n[Document content]:\n{doc_text[:3000]}"
        
        # Translate to English if needed
        eng_query = translate_text(combined, "en") if target_lang != "en" else combined
        
        # Emotion
        emotion, _ = detect_emotion(eng_query)
        
        # Risk
        risk_level, risk_msg, helpline = detect_risk_level(eng_query)
        if risk_level == "critical":
            st.markdown(f'<div class="emergency-critical" style="background:#ffebee; border-left:8px solid #d32f2f; padding:1rem; border-radius:1rem; margin-bottom:1rem;">🚨 {risk_msg}<br>📞 {helpline}</div>', unsafe_allow_html=True)
        elif risk_level == "high":
            st.markdown(f'<div style="background:#fff3e0; border-left:8px solid #ff9800; padding:1rem; border-radius:1rem; margin-bottom:1rem;">⚠️ {risk_msg}<br>📞 {helpline}</div>', unsafe_allow_html=True)
        
        # Dates
        dates = extract_urgency_entities(eng_query)
        if dates:
            st.info(f"📅 Detected dates: {', '.join(dates)}")
        
        # RAG
        with st.spinner("Analyzing..."):
            result = rag.ask(eng_query)
        
        # Scorecard
        score_data = calculate_score(eng_query, result["sources"], "general")
        st.markdown(display_scorecard(score_data), unsafe_allow_html=True)
        
        # Emotion‑tailored answer
        final_answer = tailor_response(result["answer"], emotion)
        
        # Translate answer back
        if target_lang != "en":
            final_answer = translate_text(final_answer, target_lang)
        
        # Display answer
        st.markdown("### 💡 Guidance")
        st.info(final_answer)
        
        # Sources
        with st.expander("📖 Legal sources used"):
            for i, src in enumerate(result["sources"]):
                st.markdown(f"**Source {i+1}:**")
                st.write(src)
                st.markdown("---")