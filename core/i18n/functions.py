# core/i18n/functions.py
import streamlit as st
from .languages import LANGS
from .translations import _DEF_TEXTS

def get_text(key: str) -> str:
    """استرجاع النص المترجم حسب اللغة الحالية."""
    lang = st.session_state.get("lang", "en")
    if lang not in LANGS:
        lang = "en"  # fallback إلى الإنجليزية إذا كانت اللغة غير مدعومة

    if key in _DEF_TEXTS:
        return _DEF_TEXTS[key].get(lang, _DEF_TEXTS[key].get("en", key))

    print(f"⚠️ Missing translation: {key} (lang: {lang})")
    return f"[{key}]"

def init_language(default: str = "en"):
    """تهيئة اللغة الافتراضية في حالة عدم وجودها في الجلسة."""
    if "lang" not in st.session_state:
        st.session_state.lang = default