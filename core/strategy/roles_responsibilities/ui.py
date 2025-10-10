# core/strategy/roles_responsibilities/ui.py - واجهة إدارة الأدوار والمسؤوليات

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

    title = _t("roles_responsibilities_title", "الأدوار والمسؤوليات", "Roles and Responsibilities")
    desc  = _t("roles_responsibilities_desc",
               "هذه الصفحة لإدارة الأدوار والمسؤوليات داخل الإدارات والأقسام المرتبطة بالاستراتيجية.",
               "This page is for managing roles and responsibilities within strategy-related departments.")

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

    st.info(_t("roles_responsibilities_dev_notice",
               "واجهة أولية — قريبًا سيتم بناء مصفوفة الصلاحيات (RACI) وربطها بالمستخدمين والأدوار.",
               "Initial stub — the RACI matrix and role assignments will be added soon."))

    st.write(_t("current_strategy_id", "معرّف الاستراتيجية:", "Strategy ID:"), strategy_id)
