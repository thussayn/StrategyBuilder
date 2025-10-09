# app.py - النسخة النهائية المحدثة بالكامل والمترجمة بنظام core/i18n.py
import streamlit as st
from streamlit_cookies_manager import EncryptedCookieManager
import os
from core.i18n import get_text


# إعداد المجلدات الأساسية
os.makedirs("assets/logos", exist_ok=True)

# إعداد الصفحة مبكرًا
st.set_page_config(
    page_title=get_text("page_title"),
    layout="wide",
    initial_sidebar_state="collapsed"
)

# تهيئة مدير الكوكيز
cookies = EncryptedCookieManager(
    prefix="secure_modular_starter/",
    password="your-very-strong-secret-key-change-in-prod-2025!"
)

if not cookies.ready():
    st.stop()

# --- Early imports ---
from users.auth_service import (
    ensure_db_ready,
    restore_session_from_cookie,
    is_authenticated,
    get_current_user,
    logout,
    restore_session_from_query_params
)

# ✅ استيراد وحدات الثيم مبكراً
from core.theme import apply_theme, apply_navigation_fix

# ✅ نظام الترجمة الجديد

def update_user_language_and_theme(lang: str, theme: str):
    from users.auth_service import update_user_prefs
    user = get_current_user()
    if user:
        update_user_prefs(user["username"], preferred_lang=lang, preferred_theme=theme)

# تأكد من جاهزية قاعدة البيانات
ensure_db_ready()

# 🔐 معالجة طلب الخروج أولاً
if "logout" in st.query_params or st.session_state.get("force_logout"):
    print("🔄 معالجة طلب الخروج...")
    logout(cookies)
    # لا حاجة لـ st.rerun() أو st.stop() هنا لأن logout() تفعل ذلك

# ✅ إعادة تفعيل استعادة الجلسة من الكوكيز - فقط إذا لم نكن في حالة خروج
if not st.session_state.get("explicitly_logged_out"):
    restored = restore_session_from_query_params() or restore_session_from_cookie(cookies)

# تهيئة الحالة العامة للجلسة
if "lang" not in st.session_state:
    st.session_state.lang = cookies.get("lang", "en")
if "theme" not in st.session_state:
    st.session_state.theme = cookies.get("theme", "professional_dark")
if "active_tab" not in st.session_state:
    st.session_state.active_tab = "home"

# استيراد الوحدات الأساسية
from features import auth as auth_feature
from core.layout import app_header_new, app_footer
from features import dashboard_admin, dashboard_editor, dashboard_viewer, home, about

# إعداد الثيم
apply_theme(st.session_state.theme, st.session_state.lang)
apply_navigation_fix()

# ================================================================
# 📄 المنطق الرئيسي للتوجيه داخل التطبيق
# ================================================================
if not is_authenticated():
    # ✅ عرض صفحة Login
    auth_feature.render(cookies=cookies)
    st.stop()  # منع تنفيذ أي كود آخر
else:
    # المستخدم مسجل -> نرسم الواجهة كاملة
    app_header_new()

    # تعديل الفراغات بين الهيدر والتبويبات
    st.markdown(
        """
        <style>
        .stApp > div:nth-child(2) {
            margin-top: -1.2rem !important;
            padding-top: 0 !important;
        }
        .stColumn {
            padding-top: 0 !important;
            padding-bottom: 0 !important;
        }
        </style>
        """,
        unsafe_allow_html=True
    )

    # 🧭 شريط التنقل
    tab_labels = [
        ("home", get_text("home_title")),
        ("about", get_text("about_title")),
        ("dashboard", get_text("dashboard")),
        ("settings", get_text("settings"))
    ]

    user = get_current_user()
    if user and user.get("role") in ["Admin", "Editor"]:
        tab_labels.append(("strategy", get_text("strategy_management")))

    # زيادة عدد الأعمدة لاستيعاب أيقونة الخروج
    total_cols = len(tab_labels) + 3  # +3 للغة والثيم والخروج
    col_widths = [1] * (len(tab_labels) - 1)
    if len(tab_labels) > 4:
        col_widths.append(1.4)
    else:
        col_widths.append(1)
    col_widths += [1, 1, 0.8]  # اللغة، الثيم، الخروج
    cols = st.columns(col_widths)

    # --- CSS شامل لإصلاح كل المشاكل ---
    st.markdown(
        """
        <style>
        div[data-testid="stButton"] button,
        div[data-testid="stSelectbox"] div[data-baseweb="select"] {
            height: 42px !important;
            line-height: 42px !important;
            padding: 0 12px !important;
            display: flex !important;
            align-items: center !important;
            justify-content: center !important;
            font-size: 14px !important;
            border-radius: 8px !important;
            min-width: 100px !important;
            text-align: center !important;
            overflow: hidden !important;
            white-space: nowrap !important;
            text-overflow: ellipsis !important;
        }

        div[data-testid="stSelectbox"] div[data-baseweb="select"] {
            border: none !important;
            box-shadow: none !important;
            color: white !important;
        }

        div[data-testid="stSelectbox"] div[data-baseweb="select"] > div {
            padding: 0 8px !important;
            line-height: 42px !important;
            font-size: 16px !important;
            overflow: hidden !important;
            text-overflow: ellipsis !important;
            display: flex !important;
            align-items: center !important;
            justify-content: center !important;
        }

        div[data-testid="stButton"] button[kind="secondary"]:nth-last-child(3),
        div[data-testid="stButton"] button[kind="primary"]:nth-last-child(3) {
            font-size: 13px !important;
            padding: 0 10px !important;
            white-space: nowrap !important;
        }

        /* تنسيق زر الخروج الجديد */
        .logout-btn {
            background: transparent !important;
            border: 1px solid #64748B !important;
            color: #64748B !important;
            font-size: 1.2rem !important;
            padding: 0.5rem !important;
            min-width: 60px !important;
        }
        .logout-btn:hover {
            background: #EF4444 !important;
            border-color: #EF4444 !important;
            color: white !important;
        }
        </style>
        """,
        unsafe_allow_html=True
    )

    # --- التبويبات ---
    for i, (tab_key, tab_label) in enumerate(tab_labels):
        with cols[i]:
            if st.button(
                tab_label,
                key=f"tab_{tab_key}",
                use_container_width=True,
                type="primary" if st.session_state.active_tab == tab_key else "secondary"
            ):
                st.session_state.active_tab = tab_key
                st.rerun()

    # --- اختيار اللغة ---
    with cols[-3]:
        lang_keys = ["en", "ar"]
        idx = lang_keys.index(st.session_state.lang) if st.session_state.lang in lang_keys else 0
        lang = st.selectbox(
            "",
            options=lang_keys,
            format_func=lambda x: f"🌐 {get_text('english')}" if x == "en" else f"🌐 {get_text('arabic')}",
            index=idx,
            key="nav_lang_selector",
            label_visibility="collapsed"
        )
        if lang != st.session_state.lang:
            st.session_state.lang = lang
            cookies["lang"] = lang
            if is_authenticated():
                update_user_language_and_theme(lang, st.session_state.theme)
            cookies.save()
            st.rerun()

    # --- اختيار الثيم ---
    with cols[-2]:
        theme_keys = ["modern_light", "professional_dark", "warm_earth", "saudi", "soft"]
        current_theme = st.session_state.theme
        theme_icons = {
            "modern_light": "☀️",
            "professional_dark": "🌙",
            "warm_earth": "🍂",
            "saudi": "🇸🇦",
            "soft": "🌸"
        }
        theme_display = lambda x: f"{theme_icons[x]} {get_text(x)}"

        theme = st.selectbox(
            "",
            options=theme_keys,
            index=theme_keys.index(current_theme) if current_theme in theme_keys else 0,
            format_func=theme_display,
            key="nav_theme_selector",
            label_visibility="collapsed"
        )
        if theme != st.session_state.theme:
            st.session_state.theme = theme
            cookies["theme"] = theme
            if is_authenticated():
                update_user_language_and_theme(st.session_state.lang, theme)
            cookies.save()
            st.rerun()

    # --- أيقونة الخروج ---
    with cols[-1]:
        if st.button(
            "🚪",  # أيقونة باب مفتوح
            key="nav_logout_btn",
            use_container_width=True,
            type="secondary"
        ):
            print("🎯 تم النقر على زر الخروج!")
            st.session_state.force_logout = True
            st.rerun()

    # --- التوجيه ---
    if st.session_state.active_tab == "home":
        home.render()
    elif st.session_state.active_tab == "about":
        about.render()
    elif st.session_state.active_tab == "dashboard":
        role = user.get("role", "Viewer")
        if role == "Admin":
            dashboard_admin.render()
        elif role == "Editor":
            dashboard_editor.render()
        else:
            dashboard_viewer.render()
    elif st.session_state.active_tab == "settings":
        from ui.forms import settings_form
        settings_form(cookies=cookies)
    elif st.session_state.active_tab == "strategy":
        from features import strategy_management
        strategy_management.render()  # ✅ سيتم استدعاء الدالة render() التي أنشأناها

# --- تذييل الصفحة ---
app_footer(lang=st.session_state.lang)