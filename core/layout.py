import streamlit as st
import streamlit.components.v1 as components
from .i18n import LANGS, get_text


def _is_rtl(lang: str) -> bool:
    return LANGS.get(lang, {}).get("dir") == "rtl"


def app_header_new():
    lang = st.session_state.get("lang", "en")
    is_rtl = _is_rtl(lang)

    # 🎨 التدرجات اللونية مع تحديد الألوان الطرفية
    gradient_colors = {
        "modern_light": {
            "start": "#3B82F6",
            "end": "#10B981",
            "gradient": "linear-gradient(90deg, #3B82F6, #10B981)"
        },
        "professional_dark": {
            "start": "#6366F1", 
            "end": "#F59E0B",
            "gradient": "linear-gradient(90deg, #6366F1, #F59E0B)"
        },
        "warm_earth": {
            "start": "#D97706",
            "end": "#65A30D",
            "gradient": "linear-gradient(90deg, #D97706, #65A30D)"
        },
        "saudi": {
            "start": "#0B4F32",
            "end": "#4CAF50", 
            "gradient": "linear-gradient(90deg, #0B4F32, #4CAF50)"
        },
        "soft": {
            "start": "#E91E63",
            "end": "#FF6B6B",
            "gradient": "linear-gradient(90deg, #E91E63, #FF6B6B)"
        },
    }
    
    current_theme = st.session_state.get("theme", "professional_dark")
    theme_colors = gradient_colors.get(current_theme, gradient_colors["professional_dark"])
    
    # تحديد اللون المناسب حسب اللغة - نستخدم اللون النهائي لكلا اللغتين
    if is_rtl:
        # في العربية: التدرج من اليمين إلى اليسار، فاللون النهائي هو البداية في الإنجليزية
        # ولكننا نريد اللون النهائي بصريًا (اللون الذي يظهر في النهاية)
        solid_color = theme_colors["end"]  # هذا هو اللون النهائي في RTL
        gradient_css = f"linear-gradient(90deg, {theme_colors['end']}, {theme_colors['start']})"
    else:
        # في الإنجليزية: التدرج من اليسار إلى اليمين، فاللون النهائي هو النهاية
        solid_color = theme_colors["end"]  # اللون الذي ينتهي إليه التدرج في LTR
        gradient_css = theme_colors["gradient"]

    # 🧭 النصوص من ملف الترجمة
    slogan = {
        "en": get_text("slogan_text"),
        "ar": get_text("slogan_text"),
    }

    # المستخدم الحالي
    from users.auth_service import get_current_user
    user = get_current_user()
    username = user["username"] if user else ""
    role = user.get("role", "Viewer") if user else ""

    # تحديد ترتيب الخليتين حسب اللغة
    gradient_cell = f"""
    <!-- الخلية الأولى: الخلفية المتدرجة (الجزء الرئيسي) -->
    <div style="
        background: {gradient_css};
        padding: 1.2rem 1.8rem;
        color: white;
        direction: {'rtl' if is_rtl else 'ltr'};
        flex: 1;
        display: flex;
        flex-direction: column;
        justify-content: center;
        {'border-top-left-radius: 16px; border-bottom-left-radius: 16px;' if not is_rtl else 'border-top-right-radius: 16px; border-bottom-right-radius: 16px;'}
    ">
        <h2 style="margin: 0; font-weight: 700; font-size: 1.4rem;">{get_text('app_title')}</h2>
        <p style="margin-top: 0.4rem; opacity: 0.9; font-size: 0.95rem;">{slogan.get(lang, slogan.get('en', ''))}</p>
    </div>
    """

    user_cell = f"""
    <!-- الخلية الثانية: الخلفية الموحدة (معلومات المستخدم) -->
    <div style="
        background: {solid_color};
        padding: 1.2rem;
        color: white;
        direction: {'rtl' if is_rtl else 'ltr'};
        display: flex;
        align-items: center;
        justify-content: center;
        min-width: 300px;
        width: auto;
        {'border-top-right-radius: 16px; border-bottom-right-radius: 16px;' if not is_rtl else 'border-top-left-radius: 16px; border-bottom-left-radius: 16px;'}
    ">
        {"" if not user else f'''
        <div style="
            display: flex;
            align-items: center;
            gap: 1rem;
            width: 100%;
            justify-content: {'flex-start' if is_rtl else 'flex-end'};
            flex-direction: {'row' if is_rtl else 'row-reverse'};
        ">
            <div style="text-align: {'right' if is_rtl else 'left'};">
                <div style='font-weight:600; color:white; font-size:1rem;'>{username}</div>
                <div style='opacity:0.85; font-size:0.8rem; color:#f0f0f0;'>{role}</div>
            </div>
            
            <span style='font-size:1.4rem; opacity:0.9;'>👤</span>
        </div>
        '''}
    </div>
    """

    # ترتيب الخليتين حسب اللغة
    if is_rtl:
        # العربية: المتدرجة في اليمين، المستخدم في اليسار
        cells_order = user_cell + gradient_cell
        flex_direction = "row"
    else:
        # الإنجليزية: المتدرجة في اليسار، المستخدم في اليمين  
        cells_order = gradient_cell + user_cell
        flex_direction = "row"

    # 💠 HTML للهيدر الجديد (بدون زر الخروج)
    header_html = f"""
    <div style="
        width: 100%;
        border-radius: 16px;
        margin-bottom: 0.5rem;
        overflow: hidden;
        box-shadow: 0 3px 10px rgba(0,0,0,0.12);
        font-family: 'Segoe UI', sans-serif;
        display: flex;
        height: 120px;
        flex-direction: {flex_direction};
    ">
        {cells_order}
    </div>
    """

    components.html(header_html, height=120)


def app_footer(lang: str = "en"):
    is_rtl = _is_rtl(lang)
    footer_html = f"""
    <hr style="margin: 1.2rem 0 1rem 0; border-color: #64748B;"/>
    <div style="
        opacity: 0.8;
        font-size: 0.85rem;
        color: #94A3B8;
        direction: {'rtl' if is_rtl else 'ltr'};
        text-align: {'right' if is_rtl else 'left'};
        padding: 0.4rem 0;
    ">
        {get_text('footer_text_full')} |
        <a href="https://basicsystems.sa" target="_blank" style="color: #F59E0B; text-decoration: none;">
            {get_text('footer_company_link')}
        </a>
    </div>
    """
    st.markdown(footer_html, unsafe_allow_html=True)