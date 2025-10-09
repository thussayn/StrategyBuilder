# features/home.py
import streamlit as st
from core.i18n import get_text

def render():
    """Renders the Home page with enhanced UI."""
    lang = st.session_state.get("lang", "en")
    
    # بطاقة ترحيبية حديثة
    st.markdown(
        f"""
        <div style="
            background: var(--panel);
            padding: 1.5rem;
            border-radius: var(--radius);
            box-shadow: 0 2px 8px rgba(0,0,0,0.08);
            border: 1px solid var(--muted);
            margin-bottom: 1.5rem;
        ">
            <h3 style="color: var(--text); margin-top: 0;">{get_text("home_page_welcome")}</h3>
            <p style="color: var(--muted); line-height: 1.6;">
                {get_text("welcome_msg")}
            </p>
        </div>
        """,
        unsafe_allow_html=True
    )
    
    # يمكنك إضافة محتوى إضافي هنا (مقالات، أخبار، إلخ)