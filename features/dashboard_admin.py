# features/dashboard_admin.py

import streamlit as st
from core.i18n import get_text
from users.auth_service import list_users, create_user, delete_user, set_role, update_user

def render():
    lang = st.session_state.get("lang", "en")
    is_rtl = lang == "ar"
    text_align = "right" if is_rtl else "left"

    # عرض عنوان "إدارة المستخدمين"
    st.markdown(
        f"""
        <div style="background: var(--panel); padding: 1.5rem; border-radius: var(--radius); box-shadow: 0 2px 8px rgba(0,0,0,0.08); border: 1px solid var(--muted); margin-bottom: 1.5rem; text-align: {text_align};">
            <h3 style="color: var(--text); margin-top: 0; font-weight: 600;">{get_text('user_management')}</h3>
        </div>
        """,
        unsafe_allow_html=True
    )

    # معالجة الحذف أولاً قبل عرض المستخدمين
    handle_user_deletion()
    
    # عرض المستخدمين في Card Layout
    users = list_users()
    
    if users:
        for user in users:
            render_user_card(user, text_align)
    else:
        st.write(get_text("no_users_available"))

    # إضافة مستخدم جديد
    render_create_user_form()

def handle_user_deletion():
    """معالجة طلبات حذف المستخدمين"""
    if "user_to_delete" in st.session_state:
        username = st.session_state.user_to_delete
        with st.spinner(f"جاري حذف المستخدم {username}..."):
            success, message = delete_user(username)
            if success:
                st.success(get_text('user_deleted_success'))
                # تنظيف حالة الحذف
                if "user_to_delete" in st.session_state:
                    del st.session_state.user_to_delete
                st.rerun()
            else:
                st.error(message)
                if "user_to_delete" in st.session_state:
                    del st.session_state.user_to_delete

def render_user_card(user, text_align):
    """عرض بطاقة المستخدم مع إمكانية التعديل والحذف"""
    with st.expander(f"👤 {user['username']} ({get_text(f'role_{user['role'].lower()}')})", expanded=False):
        col1, col2, col3, col4 = st.columns([2, 2, 1, 1])

        with col1:
            new_username = st.text_input(
                get_text('username'),
                value=user['username'],
                key=f"username_{user['username']}"
            )
        with col2:
            new_password = st.text_input(
                get_text('password'), 
                type="password", 
                placeholder="أدخل كلمة مرور جديدة",
                key=f"password_{user['username']}"
            )
        with col3:
            role_options = [get_text('role_admin'), get_text('role_editor'), get_text('role_viewer')]
            current_role_display = get_text(f"role_{user['role'].lower()}")
            
            try:
                current_role_index = role_options.index(current_role_display)
            except ValueError:
                current_role_index = 0
            
            new_role = st.selectbox(
                get_text('role'), 
                role_options,
                index=current_role_index, 
                key=f"role_{user['username']}"
            )

        with col4:
            # زر الحفظ
            if st.button(
                f"💾 {get_text('save_changes_button')}", 
                key=f"save_{user['username']}",
                use_container_width=True
            ):
                with st.spinner("جاري حفظ التعديلات..."):
                    success, message = save_user_changes(
                        user['username'], 
                        user['role'], 
                        new_username, 
                        new_password, 
                        new_role
                    )
                    if success:
                        st.success(get_text('user_updated_success'))
                        st.rerun()
                    else:
                        st.error(message)

            # زر الحذف - استخدام session state لتتبع حالة الحذف
            delete_key = f"delete_pending_{user['username']}"
            
            if delete_key not in st.session_state:
                st.session_state[delete_key] = False
            
            if not st.session_state[delete_key]:
                # عرض زر الحذف العادي
                if st.button(
                    f"🗑️ {get_text('delete_user_button')}", 
                    key=f"delete_btn_{user['username']}",
                    use_container_width=True,
                    type="secondary"
                ):
                    st.session_state[delete_key] = True
                    st.rerun()
            else:
                # عرض تأكيد الحذف
                st.warning(f"⚠️ {get_text('are_you_sure')} {get_text('delete_user_button')} '{user['username']}'?")
                
                col_confirm1, col_confirm2 = st.columns(2)
                with col_confirm1:
                    if st.button(
                        f"✅ {get_text('yes')}", 
                        key=f"confirm_yes_{user['username']}", 
                        use_container_width=True,
                        type="primary"
                    ):
                        # تعيين المستخدم للحذف في الجلسة
                        st.session_state.user_to_delete = user['username']
                        # تنظيف حالة التأكيد
                        st.session_state[delete_key] = False
                        st.rerun()
                
                with col_confirm2:
                    if st.button(
                        f"❌ {get_text('no')}", 
                        key=f"confirm_no_{user['username']}", 
                        use_container_width=True
                    ):
                        st.session_state[delete_key] = False
                        st.rerun()

def render_create_user_form():
    """عرض نموذج إضافة مستخدم جديد"""
    st.markdown("---")
    st.subheader(get_text('create_new_user'))
    
    # استخدام form لمنع التحديث التلقائي
    with st.form("create_user_form", clear_on_submit=True):
        # تخطيط أفضل مع أعمدة متساوية تقريباً
        col1, col2, col3 = st.columns([2, 2, 2])
        
        with col1:
            new_username = st.text_input(
                get_text('username'),
                key="new_user_username",
                placeholder="أدخل اسم المستخدم"
            )
        with col2:
            new_password = st.text_input(
                get_text('password'), 
                type="password",
                key="new_user_password",
                placeholder="أدخل كلمة المرور"
            )
        with col3:
            role_options = [get_text('role_admin'), get_text('role_editor'), get_text('role_viewer')]
            new_role = st.selectbox(
                get_text('role'), 
                role_options,
                key="new_user_role"
            )
        
        # زر الإنشاء في سطر منفصل ومحاذي في المنتصف
        col_btn1, col_btn2, col_btn3 = st.columns([1, 2, 1])
        with col_btn2:
            if st.form_submit_button(
                f"➕ {get_text('create_user_button')}",
                use_container_width=True
                # بدون type="primary" أو type="secondary" - يستخدم الثيم الافتراضي
            ):
                if new_username and new_password:
                    # تحويل الدور إلى التنسيق الإنجليزي للتخزين
                    role_mapping = {
                        get_text('role_admin'): 'Admin',
                        get_text('role_editor'): 'Editor', 
                        get_text('role_viewer'): 'Viewer'
                    }
                    english_role = role_mapping.get(new_role, 'Viewer')
                    
                    success, message = create_new_user(new_username, new_password, english_role)
                    if success:
                        st.success(get_text('user_created_success'))
                        st.rerun()
                    else:
                        st.error(message)
                else:
                    st.error(get_text('username_password_required'))

def save_user_changes(current_username, current_role, new_username, new_password, new_role):
    """دالة محسنة لحفظ التعديلات مع التحقق من التغييرات"""
    
    # التحقق من القيم الفارغة
    if not new_username or not new_username.strip():
        return False, "Username cannot be empty"
    
    # تنظيف البيانات
    new_username = new_username.strip()
    if new_password:
        new_password = new_password.strip()
    
    # تحويل الأدوار من العرض إلى التخزين
    role_mapping = {
        get_text('role_admin'): 'Admin',
        get_text('role_editor'): 'Editor',
        get_text('role_viewer'): 'Viewer'
    }
    
    # الحصول على الدور الجديد للتخزين
    new_role_english = role_mapping.get(new_role, 'Viewer')
    
    # التحقق من التغييرات
    username_changed = new_username != current_username
    password_changed = new_password and new_password != "********" and len(new_password) > 0
    role_changed = new_role_english != current_role
    
    # إذا لم يكن هناك تغييرات
    if not username_changed and not password_changed and not role_changed:
        return False, get_text("no_changes_detected")
    
    # إعداد كلمة المرور للتحديث (فقط إذا تم تغييرها فعلياً)
    password_to_update = new_password if password_changed else None
    
    try:
        # استدعاء دالة التحديث
        success, message = update_user(current_username, new_username, password_to_update, new_role_english)
        return success, message
    except Exception as e:
        return False, f"Error updating user: {str(e)}"

def create_new_user(username, password, role):
    """دالة إنشاء مستخدم جديد"""
    try:
        success, message = create_user(username, password, role)
        return success, message
    except Exception as e:
        return False, f"Error creating user: {str(e)}"