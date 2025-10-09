# features/auth.py - النسخة النهائية المترجمة والمعتمدة على core/i18n.py فقط
import streamlit as st
from core.i18n import get_text
from users.auth_service import login

def _get_lang():
    return st.session_state.get("lang", "en")

def _card(content: str, title: str = None):
    """Helper to create a consistent card."""
    lang = _get_lang()
    is_rtl = lang == "ar"
    text_align = "right" if is_rtl else "left"
    direction = "rtl" if is_rtl else "ltr"

    title_html = f"<h3 style='color: var(--text); margin-top: 0; font-weight: 600;'>{title}</h3>" if title else ""

    return f"""
    <div dir="{direction}" style="
        background: var(--panel);
        padding: 1.5rem;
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

def render(cookies=None):
    lang = _get_lang()
    is_rtl = lang == "ar"

    # بطاقة تسجيل الدخول
    st.markdown(_card("", get_text("login")), unsafe_allow_html=True)

    # مفاتيح الجلسة لتخزين المدخلات مؤقتًا
    if "login_username" not in st.session_state:
        st.session_state.login_username = ""
    if "login_password" not in st.session_state:
        st.session_state.login_password = ""
    if "login_remember" not in st.session_state:
        st.session_state.login_remember = False

    # حقول الإدخال
    username = st.text_input(
        get_text("username"),
        value=st.session_state.login_username,
        key="login_username_input",
        label_visibility="visible"
    )
    password = st.text_input(
        get_text("password"),
        type="password",
        value=st.session_state.login_password,
        key="login_password_input",
        label_visibility="visible"
    )

    # خيار "Remember me"
    col1, col2 = st.columns([0.1, 0.9])
    with col1:
        remember = st.checkbox("", value=st.session_state.login_remember, key="login_remember_checkbox")
    with col2:
        st.markdown(
            f"<span style='color: var(--text); font-weight: 500; line-height: 1.5;'>{get_text('remember_me')}</span>",
            unsafe_allow_html=True
        )

    # تحديث القيم في الجلسة
    st.session_state.login_username = username
    st.session_state.login_password = password
    st.session_state.login_remember = remember

    # زر تسجيل الدخول
    if st.button(get_text("login_button"), type="primary", use_container_width=True):
        if username.strip() == "" or password.strip() == "":
            st.error(get_text("username_password_required"))
        else:
            success, message_key = login(username, password, remember, cookies=cookies)
            if success:
                if remember:
                    st.session_state.last_username = username
                st.success(get_text("logged_in_success"))
                st.rerun()
            else:
                st.error(get_text(message_key))

def render_register_user():
    lang = _get_lang()
    is_rtl = lang == "ar"
    direction = "rtl" if is_rtl else "ltr"
    align = "right" if is_rtl else "left"

    st.markdown(_card("", get_text("create_new_user")), unsafe_allow_html=True)

    username = st.text_input(get_text("username"))
    password = st.text_input(get_text("password"), type="password")

    # الأدوار مترجمة أيضًا
    role_options = [
        get_text("role_admin"),
        get_text("role_editor"),
        get_text("role_viewer")
    ]
    role = st.selectbox(get_text("role"), options=role_options)

    if st.button(get_text("create_user_button")):
        from users.auth_service import create_user
        # تحويل الاسم المترجم إلى الاسم الفعلي
        reverse_map = {
            get_text("role_admin"): "Admin",
            get_text("role_editor"): "Editor",
            get_text("role_viewer"): "Viewer"
        }
        role_internal = reverse_map.get(role, "Viewer")

        success, message_key = create_user(username, password, role_internal)
        if success:
            st.success(get_text("user_created_success"))
        else:
            st.error(get_text(message_key))

def render_logout():
    from users.auth_service import logout
    logout()
    st.success(get_text("logged_out_success"))
    st.rerun()
