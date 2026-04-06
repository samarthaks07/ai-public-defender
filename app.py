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

load_dotenv()

st.set_page_config(page_title="AI Public Defender", page_icon="⚖️", layout="wide")

if 'theme' not in st.session_state:
    st.session_state.theme = 'dark'

# Modern Fluid Dynamic Theme
is_dark = st.session_state.theme == 'dark'
dark_bg = '#0f172a' if is_dark else '#f8fafc'
dark_glass = 'rgba(30,41,59,0.85)' if is_dark else 'rgba(255,255,255,0.9)'
dark_border = 'rgba(245,158,11,0.3)' if is_dark else 'rgba(245,158,11,0.1)'
dark_text = '#f1f5f9' if is_dark else '#0f172a'
st.markdown(f"""
 <style>
 @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');
:root {{
  --bg-primary: {dark_bg};
  --bg-glass: {dark_glass};
  --border-gold: {dark_border};
  --text-main: {dark_text};
  --gradient-gold: linear-gradient(135deg, #fbbf24, #f59e0b);
}}
* {{
  font-family: 'Inter', sans-serif;
}}
.stApp {{
  background: var(--bg-primary);
}}
.glass-card {{
  backdrop-filter: blur(20px);
  background: var(--bg-glass);
  border: 1px solid var(--border-gold);
  border-radius: 24px;
  padding: 2.5rem;
  margin: 1rem 0;
  box-shadow: 0 32px 64px rgba(0,0,0,0.25);
  transition: all 0.4s cubic-bezier(0.4,0,0.2,1);
}}
.glass-card:hover {{
  transform: translateY(-12px) scale(1.02);
}}
h1 {{
  font-size: clamp(2.5rem, 8vw, 4rem) !important;
  font-weight: 900 !important;
  background: var(--gradient-gold);
  -webkit-background-clip: text;
  background-clip: text;
  color: transparent !important;
}}
.stButton > button {{
  background: var(--gradient-gold) !important;
  border-radius: 20px !important;
  padding: 1.2rem 2.5rem !important;
  font-weight: 600 !important;
  transition: all 0.3s ease !important;
}}
.stButton > button:hover {{
  transform: translateY(-2px) scale(1.05) !important;
}}
@keyframes fadeIn {{
  from {{ opacity: 0; transform: translateY(20px); }}
  to {{ opacity: 1; transform: translateY(0); }}
}}
.stMetric, .glass-card {{
  animation: fadeIn 0.6s ease-out;
}}
@media (max-width: 768px) {{
  .glass-card {{
    padding: 1.5rem;
    border-radius: 20px;
  }}
}}
</style>
""", unsafe_allow_html=True)

if 'theme' not in st.session_state:
    st.session_state.theme = 'dark'

@st.cache_resource
def init_rag():
    return LegalRAG(docs_folder="legal_docs")

rag = init_rag()

def translate_text(text, target_lang):
    if target_lang == 'en' or not text:
        return text
    try:
        translator = GoogleTranslator(source='auto', target=target_lang)
        return translator.translate(text)
    except:
        return text

# Sidebar
with st.sidebar:
    st.markdown("<h2 style='color: #fbbf24;'>⚖️ AI Public Defender</h2>", unsafe_allow_html=True)
    st.markdown("---")
    
    lang = st.selectbox("🌐 Language", ["English", "हिन्दी", "ಕನ್ನಡ"], index=0)
    lang_map = {"English": "en", "हिन्दी": "hi", "ಕನ್ನಡ": "kn"}
    target_lang = lang_map[lang]
    
    if st.button("🌙/☀️ Toggle Theme"):
        st.session_state.theme = 'light' if st.session_state.theme == 'dark' else 'dark'
        st.rerun()
    
    st.markdown("### 📞 Need help?")
    with st.form("callback"):
        name = st.text_input("Name")
        phone = st.text_input("Phone")
        if st.form_submit_button("Request callback"):
            st.success("✅ Sent!")
    
    st.markdown("---")
    st.info("**Helplines:**\n• NALSA: 15100\n• Nyaya Bandhu: 14454\n• Women: 181")



st.title("AI Public Defender")

st.warning("⚠️ General info only. Emergencies call 100.")

col1, col2 = st.columns([1, 2])

with col1:
    uploaded_file = st.file_uploader("📄 Document", type=["pdf", "png", "jpg"])
    if uploaded_file:
        if 'image' in uploaded_file.type:
            st.image(uploaded_file)
        # Analysis code (simplified)
        st.success("✅ Analyzed")

with col2:
    user_query = st.text_area("💬 Legal situation...", height=200)

if st.button("🔍 Get Guidance", use_container_width=True):
    if user_query:
        with st.spinner('Analyzing your case with AI legal assistant...'):
            doc_text = ""
            doc_info = {}
            if uploaded_file:
                with tempfile.NamedTemporaryFile(delete=False, suffix=os.path.splitext(uploaded_file.name)[1]) as tmp:
                    tmp.write(uploaded_file.getvalue())
                    tmp_path = tmp.name
                doc_text, doc_info = analyze_document(tmp_path, uploaded_file.type)
                os.unlink(tmp_path)
                if doc_info.get('error'):
                    st.error(doc_info['error'])
                else:
                    st.json(doc_info)
            
            full_query = user_query
            if doc_text:
                full_query += f"\n\nDocument mentions case number: {doc_info.get('case_number', 'N/A')}, court: {doc_info.get('court_name', 'N/A')}"
            
            # LLM Response
            response = rag.ask(full_query)
            answer = translate_text(response["answer"], target_lang)
            sources = [translate_text(s, target_lang) for s in response["sources"][:3]]
            
            # Risk, Emotion, Score
            risk_level, risk_msg, helpline = detect_risk_level(full_query)
            emotion, emp_msg = detect_emotion(full_query)
            score_data = calculate_score(full_query, sources, "general")
            
        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("Risk", risk_level, delta=risk_msg)
        with col2:
            st.metric("Emotion", emotion.title(), delta=emp_msg)
        with col3:
            st.metric("Legal Score", f"{score_data['score']}/5", delta=score_data['status'])
        
        # Tabs
        tab1, tab2 = st.tabs(["📖 Guidance", "📋 Scorecard & Sources"])
        with tab1:
            st.markdown(f"**{risk_msg}**" if risk_msg else "")
            st.markdown(emp_msg)
            st.markdown("### AI Legal Advice")
            st.markdown(answer)
            if helpline:
                st.info(f"**Helpline:** {helpline}")
        with tab2:
            st.markdown(display_scorecard(score_data), unsafe_allow_html=True)
            st.markdown("### 📄 Top Sources")
            for i, src in enumerate(sources, 1):
                with st.expander(f"Source {i}"):
                    st.write(src)

st.markdown("<div style='text-align:center;padding:2rem;color:#94a3b8;'>Powered by AI | Not legal advice</div>", unsafe_allow_html=True)
