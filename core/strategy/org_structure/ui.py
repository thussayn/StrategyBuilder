# core/strategy/org_structure/ui.py - واجهة إدارة الهيكل التنظيمي

import streamlit as st
from core.i18n import get_text

def _t(key: str, fallback_ar: str, fallback_en: str) -> str:
    """استخدم get_text إن وُجد المفتاح، وإلا اعرض fallback بدون تعديل i18n الحالي."""
    v = get_text(key)
    if v and not (isinstance(v, str) and v.startswith("[")):  # get_text يعيد "[key]" عند عدم وجوده
        return v
    lang = st.session_state.get("lang", "en")
    return fallback_ar if lang == "ar" else fallback_en

def render(strategy_id):
    lang = st.session_state.get("lang", "en")
    is_rtl = (lang == "ar")
    text_align = "right" if is_rtl else "left"

    title = _t("org_structure_title", "الهيكل التنظيمي", "Organizational Structure")
    desc  = _t("org_structure_desc",
               "هذه الصفحة مخصّصة لبناء وعرض الهيكل التنظيمي المرتبط بهذه الاستراتيجية.",
               "This page is for building and viewing the organizational structure linked to this strategy.")

    st.markdown(
        f"""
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
        """,
        unsafe_allow_html=True
    )

    st.info(_t("org_structure_dev_notice",
               "هذه واجهة أولية — سنضيف لاحقًا إنشاء الإدارات/الأقسام وعرض شجرة الهيكل.",
               "This is an initial stub — we’ll add units/departments creation and an org chart next."))

    # Placeholder بسيط يثبت أن التبويب يعمل
    st.write(_t("current_strategy_id", "معرّف الاستراتيجية:", "Strategy ID:"), strategy_id)


