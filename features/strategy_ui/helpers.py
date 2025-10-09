# features/strategy_ui/helpers.py
import streamlit as st

try:
    from PIL import Image  # noqa: F401
    PIL_AVAILABLE = True
except ImportError:
    PIL_AVAILABLE = False
    st.warning("⚠️ مكتبة Pillow غير مثبتة. سيتم استخدام طريقة بديلة لعرض الصور.")

def _get_lang():
    return st.session_state.get("lang", "en")

def _is_rtl():
    return _get_lang() == "ar"

def _card(content: str, title: str = None):
    is_rtl = _is_rtl()
    text_align = "right" if is_rtl else "left"
    title_html = f"<h4 style='color: var(--text); margin-top: 0; font-weight: 600;'>{title}</h4>" if title else ""
    return f"""
    <div style="
        background: var(--panel);
        padding: 1.25rem;
        border-radius: var(--radius);
        box-shadow: 0 2px 8px rgba(0,0,0,0.08);
        border: 1px solid var(--muted);
        margin-bottom: 1.5rem;
        text-align: {text_align};
    ">
        {title_html}
        {content}
    </div>
    """

def _remove_from_multiselect_state(keys, value):
    """يحذف القيمة من multiselects في session_state إذا كانت موجودة"""
    for key in keys:
        if key in st.session_state and isinstance(st.session_state[key], list):
            if value in st.session_state[key]:
                st.session_state[key].remove(value)

        # معالجة خاصة لمفاتيح multiselect في Streamlit
        multiselect_key = f"{key}_multiselect"
        if multiselect_key in st.session_state and isinstance(st.session_state[multiselect_key], list):
            if value in st.session_state[multiselect_key]:
                st.session_state[multiselect_key].remove(value)


def _append_unique(lst, items):
    """إضافة عناصر للقائمة مع الحفاظ على الترتيب ومنع التكرار"""
    changed = False
    for it in items:
        if it not in lst:
            lst.append(it)
            changed = True
    return changed