# features/dashboard_admin.py
import streamlit as st
from core.i18n import get_text

def render():
    lang = st.session_state.get("lang", "en")
    is_rtl = lang == "ar"
    text_align = "right" if is_rtl else "left"
    
    st.markdown(
        f"""
        <div style="
            background: var(--panel);
            padding: 1.5rem;
            border-radius: var(--radius);
            box-shadow: 0 2px 8px rgba(0,0,0,0.08);
            border: 1px solid var(--muted);
            margin-bottom: 1.5rem;
            text-align: {text_align};
        ">
            <h3 style="color: var(--text); margin-top: 0; font-weight: 600;">{get_text('admin_dashboard_title')}</h3>
            <p style="color: var(--muted); line-height: 1.6; margin-bottom: 0;">
                {get_text('admin_dashboard_welcome')}
            </p>
        </div>
        """,
        unsafe_allow_html=True
    )
    # Admin-related functionalities (user management, settings, etc.) can be added here.