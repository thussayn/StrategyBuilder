# core/strategy/policies/ui.py - واجهة إدارة السياسات والإجراءات

import streamlit as st
from core.i18n import get_text

def _t(key: str, fallback_ar: str, fallback_en: str) -> str:
    v = get_text(key)
    if v and not (isinstance(v, str) and v.startswith("[")):
        return v
    lang = st.session_state.get("lang", "en")
    return fallback_ar if lang == "ar" else fallback_en

def render(strategy_id):
    lang = st.session_state.get("lang", "en")
    is_rtl = (lang == "ar")
    text_align = "right" if is_rtl else "left"

    title = _t("policies_title", "السياسات والإجراءات", "Policies and Procedures")
    desc  = _t("policies_desc",
               "هذه الصفحة لإدارة السياسات والإجراءات المرتبطة بتنفيذ هذه الاستراتيجية.",
               "This page is for managing policies and procedures related to this strategy.")

    st.markdown(f"""
        <div style="
            background: var(--panel);
            padding: 1.25rem 1.5rem;
            border-radius: var(--radius);
            box-shadow: 0 2px 8px rgba(0,0,0,0.08);
            border: 1px solid var(--muted);
            margin-bottom: 1.5rem;
            text-align: {text_align};
        ">
            <h3 style="color: var(--text); margin: 0; font-weight: 600;">{title}</h3>
            <p style="color: var(--muted); margin: .5rem 0 0">{desc}</p>
        </div>
    """, unsafe_allow_html=True)

    st.info(_t("policies_dev_notice",
               "واجهة أولية — قريبًا سيتم إضافة رفع وربط المستندات الخاصة بالسياسات والإجراءات.",
               "Initial stub — policy document management will be added later."))

    st.write(_t("current_strategy_id", "معرّف الاستراتيجية:", "Strategy ID:"), strategy_id)
