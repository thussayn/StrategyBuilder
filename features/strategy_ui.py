# features/strategy_ui.py
import streamlit as st
import os
from core.i18n import get_text
from data.strategy_elements import (
    get_objectives_for_vision_and_message,
    get_all_objectives,
    get_values_for_vision_and_message,
    get_all_values
)
from data.models import save_custom_element
from core.file_utils import validate_logo_file, save_logo_file, delete_logo_file

try:
    from PIL import Image
    PIL_AVAILABLE = True
except ImportError:
    PIL_AVAILABLE = False
    st.warning("⚠️ مكتبة Pillow غير مثبتة. سيتم استخدام طريقة بديلة لعرض الصور.")

# ==============================
# 🔹 أدوات مساعدة
# ==============================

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


# ==============================
# 🔸 الخطوة 0: قائمة الاستراتيجيات
# ==============================

def render_strategy_list(username):
    """عرض قائمة الاستراتيجيات المحفوظة"""
    from data.models import get_user_strategies, delete_strategy

    strategies = get_user_strategies(username)

    if not strategies:
        st.markdown(_card(
            f"<p style='color: var(--muted); margin: 0;'>{get_text('no_saved_strategies')}</p>",
            get_text("saved_strategies")
        ), unsafe_allow_html=True)
    else:
        st.markdown(_card("", get_text("saved_strategies")), unsafe_allow_html=True)
        for strategy in strategies:
            with st.expander(f"📌 {strategy['name']}", expanded=False):
                # ✅ الإصلاح: تحميل بيانات الصورة مباشرة
                logo_path = strategy.get('logo_path')
                if logo_path and os.path.exists(logo_path):
                    try:
                        # ✅ استخدام PIL لعرض الصورة
                        if PIL_AVAILABLE:
                            image = Image.open(logo_path)
                            st.image(image, width=100, caption=get_text("strategy_logo_caption"))
                        else:
                            # ✅ الطريقة البديلة
                            with open(logo_path, "rb") as f:
                                logo_data = f.read()
                            st.image(logo_data, width=100, caption=get_text("strategy_logo_caption"))
                    except Exception as e:
                        st.error(f"❌ خطأ في تحميل الشعار: {str(e)}")
                        st.info(get_text("no_logo_uploaded"))
                else:
                    st.info(get_text("no_logo_uploaded"))
                    if logo_path:
                        st.write(f"❌ المسار غير موجود: {logo_path}")
                st.markdown(f"""
                <p><strong>{get_text('strategy_description')}:</strong> {strategy['description'] or '—'}</p>
                <p><strong>{get_text('select_vision')}:</strong> {strategy['vision']}</p>
                <p><strong>{get_text('select_message')}:</strong> {strategy['message']}</p>
                <p><strong>{get_text('strategic_objectives')}:</strong> {', '.join(strategy['objectives'])}</p>
                <p><strong>{get_text('strategic_values')}:</strong> {', '.join(strategy['strategic_values'])}</p>
                """, unsafe_allow_html=True)

                col1, col2, col3 = st.columns(3)

                button_style = """
                <style>
                div[data-testid="stButton"] button.blue-btn {
                    background-color: #2e7df6 !important;
                    color: white !important;
                    border: none !important;
                    border-radius: 8px !important;
                    padding: 0.6rem 1.2rem !important;
                    font-weight: 500 !important;
                    transition: all 0.2s ease-in-out;
                }
                div[data-testid="stButton"] button.blue-btn:hover {
                    background-color: #1a66d4 !important;
                }
                </style>
                """
                st.markdown(button_style, unsafe_allow_html=True)

                # زر التعديل
                with col1:
                    if st.button(get_text("edit"), key=f"edit_{strategy['id']}", use_container_width=True):
                        st.session_state.current_strategy_data = {
                            "name": strategy["name"],
                            "description": strategy["description"],
                            "vision": strategy["vision"],
                            "message": strategy["message"],
                            "objectives": strategy["objectives"],
                            "strategic_values": strategy["strategic_values"],
                            "logo_path": strategy.get("logo_path"),
                            "edited_vision": strategy["vision"],
                            "edited_message": strategy["message"]
                        }
                        # 🧩 الإصلاح: تنظيف حالة العرض القديمة وضبط الـ ID الجديد بوضوح
                        if "view_strategy" in st.session_state:
                            del st.session_state["view_strategy"]

                        st.session_state.editing_strategy_id = strategy["id"]
                        st.session_state.current_editing_id = strategy["id"]  # ✅ للتأكيد
                        st.session_state.strategy_builder_step = 1
                        st.session_state.force_refresh = True  # مؤشر لجعل rerun فعّال
                        st.rerun()

                # زر الحذف
                with col2:
                    if st.button(get_text("delete"), key=f"delete_{strategy['id']}", use_container_width=True):
                        from data.models import delete_strategy
                        if delete_strategy(strategy["id"], username):
                            if strategy.get('logo_path'):
                                from core.file_utils import delete_logo_file
                                delete_logo_file(strategy['logo_path'])
                            st.success(get_text("strategy_deleted_success"))
                            st.rerun()
                        else:
                            st.error(get_text("error_deleting_strategy"))

                # زر العرض
                with col3:
                    if st.button(get_text("view"), key=f"view_{strategy['id']}", use_container_width=True):
                        st.session_state.view_strategy = strategy
                        st.session_state.strategy_builder_step = 5
                        st.session_state.editing_strategy_id = None

                        # 🧹 إصلاح إضافي: تنظيف معرف التعديل المؤقت لتفادي تداخل التعديلات
                        if "current_editing_id" in st.session_state:
                            del st.session_state["current_editing_id"]

                        st.rerun()
    st.markdown("---")
    if st.button("➕ " + get_text("create_new_strategy")):
        # 🧹 تنظيف حالة العرض القديمة
        if "view_strategy" in st.session_state:
            del st.session_state["view_strategy"]

        st.session_state.current_strategy_data = {
            "name": "", "description": "", "vision": "", "message": "",
            "objectives": [], "strategic_values": [], "logo_path": None,
            "edited_vision": "", "edited_message": ""
        }
        st.session_state.editing_strategy_id = None
        st.session_state.strategy_builder_step = 1
        st.rerun()

# ==============================
# 🔸 الخطوة 1: الرؤية
# ==============================

def render_step_vision(username, data):
    """الخطوة 1 - الرؤية"""
    current_value = data.get("edited_vision", data.get("vision", ""))

    st.markdown(f"#### {get_text('edit_or_create_vision')}")

    col1, col2 = st.columns([5, 1])
    with col1:
        # حقل إدخال سطر واحد بارتفاع الزر
        st.text_input(
            label="",
            value=current_value,
            key="vision_text_input",
            label_visibility="collapsed",
            placeholder=get_text("enter_vision_here")
        )
    with col2:
        # زر بجانب الحقل بنفس الستايل والارتفاع
        if st.button(get_text("browse_visions"), type="primary", use_container_width=True):
            from features.strategy_dialogs import vision_selector_dialog
            vision_selector_dialog(username, data)

    st.markdown("---")

    if st.button(get_text("save_and_continue"), type="primary", use_container_width=True):
        final_vision = st.session_state.vision_text_input.strip()
        if not final_vision:
            st.error(get_text("vision_cannot_be_empty"))
        else:
            data["edited_vision"] = final_vision
            data["vision"] = final_vision
            data["selected_vision"] = final_vision
            st.session_state.strategy_builder_step = 2
            st.rerun()


# ==============================
# 🔸 الخطوة 2: الرسالة
# ==============================

def render_step_message(username, data):
    """الخطوة 2 - الرسالة"""
    current_value = data.get("edited_message", data.get("message", ""))

    st.markdown(f"#### {get_text('edit_or_create_message')}")

    col1, col2 = st.columns([5, 1])
    with col1:
        st.text_input(
            label="",
            value=current_value,
            key="message_text_input",
            label_visibility="collapsed",
            placeholder=get_text("enter_message_here")
        )
    with col2:
        if st.button(get_text("browse_messages"), type="primary", use_container_width=True):
            from features.strategy_dialogs import message_selector_dialog
            message_selector_dialog(username, data)

    st.markdown("---")

    col3, col4 = st.columns(2)
    with col3:
        if st.button(get_text("back"), use_container_width=True):
            st.session_state.strategy_builder_step = 1
            st.rerun()
    with col4:
        if st.button(get_text("save_and_continue"), type="primary", use_container_width=True):
            final_message = st.session_state.message_text_input.strip()
            if not final_message:
                st.error(get_text("message_cannot_be_empty"))
            else:
                data["edited_message"] = final_message
                data["message"] = final_message
                data["selected_message"] = final_message
                st.session_state.strategy_builder_step = 3
                st.rerun()


# ==============================
# 🔸 الخطوة 3: الأهداف
# ==============================

# ==============================
# 🔸 الخطوة 3: الأهداف - الكود النهائي
# ==============================
def render_step_objectives(username, data):
    # الحصول على البيانات
    linked_objectives = get_objectives_for_vision_and_message(
        data.get("selected_vision", ""), data.get("selected_message", ""), username
    )
    all_objectives = get_all_objectives(username)
    
    # تهيئة القوائم المختارة إذا لم تكن موجودة
    if "selected_linked_objectives" not in data:
        data["selected_linked_objectives"] = [obj for obj in data.get("objectives", []) if obj in linked_objectives]
    
    if "selected_bank_objectives" not in data:
        data["selected_bank_objectives"] = [obj for obj in data.get("objectives", []) if obj in all_objectives and obj not in linked_objectives]
    
    if "custom_objectives" not in data:
        data["custom_objectives"] = [obj for obj in data.get("objectives", []) if obj not in linked_objectives and obj not in all_objectives]

    # ==========================
    # 1. الأهداف المرتبطة بالرسالة
    # ==========================
    if linked_objectives:
        st.markdown(_card("", get_text("objectives_linked_to_message")), unsafe_allow_html=True)
        
        selected_from_linked = st.multiselect(
            get_text("select_from_linked_objectives"),
            options=linked_objectives,
            default=data["selected_linked_objectives"],
            key="linked_objectives_select"
        )
        
        # تحديث القائمة إذا تغير الاختيار
        if selected_from_linked != data["selected_linked_objectives"]:
            data["selected_linked_objectives"] = selected_from_linked
            st.rerun()
            
    else:
        st.info(get_text("no_linked_objectives"))

    st.markdown("---")

    # ==========================
    # 2. جميع الأهداف في البنك
    # ==========================
    st.markdown(_card("", get_text("all_bank_objectives")), unsafe_allow_html=True)
    
    # تصفية الأهداف الموجودة في البنك وغير موجودة في الأهداف المرتبطة
    available_bank_objectives = [obj for obj in all_objectives if obj not in linked_objectives]
    
    selected_from_all = st.multiselect(
        get_text("select_from_all_objectives"),
        options=available_bank_objectives,
        default=data["selected_bank_objectives"],
        key="all_objectives_select"
    )
    
    # تحديث القائمة إذا تغير الاختيار
    if selected_from_all != data["selected_bank_objectives"]:
        data["selected_bank_objectives"] = selected_from_all
        st.rerun()

    st.markdown("---")

    # ==========================
    # 3. إضافة أهداف جديدة يدوياً
    # ==========================
    st.markdown(f"**{get_text('or_add_new_objective')}**")

    col1, col2 = st.columns([8, 2])
    with col1:
        new_objective = st.text_input(
            "", 
            value="",
            key="new_objective_input",
            placeholder=get_text("enter_new_objective")
        )
    with col2:
        st.markdown("<div style='height:28px;'></div>", unsafe_allow_html=True)
        
        if st.button(get_text("add_objective"), key="add_obj_btn", use_container_width=True):
            if new_objective and new_objective.strip():
                obj_clean = new_objective.strip()
                # التحقق من عدم وجود الهدف في أي من القوائم الأخرى
                if (obj_clean not in data["custom_objectives"] and 
                    obj_clean not in data["selected_linked_objectives"] and 
                    obj_clean not in data["selected_bank_objectives"]):
                    
                    # الإضافة للاستراتيجية الحالية فقط - لا تضاف للبنك
                    data["custom_objectives"].append(obj_clean)
                    st.rerun()
                else:
                    st.warning(get_text("objective_already_exists"))
            else:
                st.warning(get_text("please_enter_objective"))

    st.markdown("---")

    # ==========================
    # 4. عرض جميع الأهداف المختارة مع خيار الحذف للمخصصة فقط
    # ==========================
    
    # دمج جميع الأهداف المختارة
    all_selected_objectives = (
        data["selected_linked_objectives"] + 
        data["selected_bank_objectives"] + 
        data["custom_objectives"]
    )
    
    if all_selected_objectives:
        st.markdown(f"#### {get_text('selected_objectives')}")
        
        objective_to_remove = None
        
        for i, objective in enumerate(all_selected_objectives):
            col1, col2 = st.columns([12, 1])
            with col1:
                # تحديد نوع الهدف لعرضه بشكل مختلف
                if objective in data["selected_linked_objectives"]:
                    st.markdown(f"🔗 **{objective}** (مرتبط بالرسالة - لإزالته، ألغِ التحديد من القائمة أعلاه)")
                elif objective in data["selected_bank_objectives"]:
                    st.markdown(f"🏦 **{objective}** (من البنك - لإزالته، ألغِ التحديد من القائمة أعلاه)")
                else:
                    st.markdown(f"✏️ **{objective}** (مخصص للاستراتيجية الحالية فقط)")
                    
            with col2:
                # زر الحذف يظهر فقط للأهداف المخصصة
                if objective in data["custom_objectives"]:
                    if st.button("🗑️", key=f"del_obj_{i}", help="حذف هذا الهدف المخصص"):
                        objective_to_remove = objective
                else:
                    # مساحة فارغة للأهداف غير قابلة للحذف
                    st.write("")  # مساحة فارغة للمحاذاة
        
        # معالجة الحذف - فقط للأهداف المخصصة
        if objective_to_remove is not None:
            if objective_to_remove in data["custom_objectives"]:
                data["custom_objectives"].remove(objective_to_remove)
                st.rerun()
    else:
        st.info(get_text("no_objectives_selected"))

    # ==========================
    # 5. تحديث البيانات النهائية وأزرار التنقل
    # ==========================
    
    # دمج جميع الأهداف في قائمة واحدة نهائية
    data["objectives"] = (
        data["selected_linked_objectives"] + 
        data["selected_bank_objectives"] + 
        data["custom_objectives"]
    )

    # عرض إحصائية سريعة
    if data["objectives"]:
        st.markdown(f"**الإجمالي: {len(data['objectives'])} هدف** "
                   f"({len(data['selected_linked_objectives'])} مرتبط, "
                   f"{len(data['selected_bank_objectives'])} من البنك, "
                   f"{len(data['custom_objectives'])} مخصص)")

    col1, col2 = st.columns(2)
    with col1:
        if st.button(get_text("back"), key="obj_back_btn", use_container_width=True):
            # تنظيف session state قبل العودة
            keys_to_clean = ["linked_objectives_select", "all_objectives_select"]
            for key in keys_to_clean:
                if key in st.session_state:
                    del st.session_state[key]
            st.session_state.strategy_builder_step = 2
            st.rerun()
    with col2:
        if st.button(get_text("save_and_continue"), key="obj_continue_btn", type="primary", use_container_width=True):
            # تنظيف session state قبل المتابعة
            keys_to_clean = ["linked_objectives_select", "all_objectives_select"]
            for key in keys_to_clean:
                if key in st.session_state:
                    del st.session_state[key]
            st.session_state.strategy_builder_step = 4
            st.rerun()

# ==============================
# 🔸 الخطوة 4: القيم
# ==============================

# ==============================
# 🔸 الخطوة 4: القيم - الكود النهائي
# ==============================
def render_step_values(username, data):
    # الحصول على البيانات
    linked_values = get_values_for_vision_and_message(
        data.get("selected_vision", ""), data.get("selected_message", ""), username
    )
    all_values = get_all_values(username)
    
    # تهيئة القوائم المختارة إذا لم تكن موجودة
    if "selected_linked_values" not in data:
        data["selected_linked_values"] = [val for val in data.get("strategic_values", []) if val in linked_values]
    
    if "selected_bank_values" not in data:
        data["selected_bank_values"] = [val for val in data.get("strategic_values", []) if val in all_values and val not in linked_values]
    
    if "custom_values" not in data:
        data["custom_values"] = [val for val in data.get("strategic_values", []) if val not in linked_values and val not in all_values]

    # ==========================
    # 1. القيم المرتبطة بالرسالة
    # ==========================
    if linked_values:
        st.markdown(_card("", get_text("values_linked_to_message")), unsafe_allow_html=True)
        
        selected_from_linked = st.multiselect(
            get_text("select_from_linked_values"),
            options=linked_values,
            default=data["selected_linked_values"],
            key="linked_values_select"
        )
        
        # تحديث القائمة إذا تغير الاختيار
        if selected_from_linked != data["selected_linked_values"]:
            data["selected_linked_values"] = selected_from_linked
            st.rerun()
            
    else:
        st.info(get_text("no_linked_values"))

    st.markdown("---")

    # ==========================
    # 2. جميع القيم في البنك
    # ==========================
    st.markdown(_card("", get_text("all_bank_values")), unsafe_allow_html=True)
    
    # تصفية القيم الموجودة في البنك وغير موجودة في القيم المرتبطة
    available_bank_values = [val for val in all_values if val not in linked_values]
    
    selected_from_all = st.multiselect(
        get_text("select_from_all_values"),
        options=available_bank_values,
        default=data["selected_bank_values"],
        key="all_values_select"
    )
    
    # تحديث القائمة إذا تغير الاختيار
    if selected_from_all != data["selected_bank_values"]:
        data["selected_bank_values"] = selected_from_all
        st.rerun()

    st.markdown("---")

    # ==========================
    # 3. إضافة قيم جديدة يدوياً
    # ==========================
    st.markdown(f"**{get_text('or_add_new_value')}**")

    col1, col2 = st.columns([8, 2])
    with col1:
        new_value = st.text_input(
            "", 
            value="",
            key="new_value_input",
            placeholder=get_text("enter_new_value")
        )
    with col2:
        st.markdown("<div style='height:28px;'></div>", unsafe_allow_html=True)
        
        if st.button(get_text("add_value"), key="add_val_btn", use_container_width=True):
            if new_value and new_value.strip():
                val_clean = new_value.strip()
                # التحقق من عدم وجود القيمة في أي من القوائم الأخرى
                if (val_clean not in data["custom_values"] and 
                    val_clean not in data["selected_linked_values"] and 
                    val_clean not in data["selected_bank_values"]):
                    
                    # الإضافة للاستراتيجية الحالية فقط - لا تضاف للبنك
                    data["custom_values"].append(val_clean)
                    st.rerun()
                else:
                    st.warning(get_text("value_already_exists"))
            else:
                st.warning(get_text("please_enter_value"))

    st.markdown("---")

    # ==========================
    # 4. عرض جميع القيم المختارة مع خيار الحذف للمخصصة فقط
    # ==========================
    
    # دمج جميع القيم المختارة
    all_selected_values = (
        data["selected_linked_values"] + 
        data["selected_bank_values"] + 
        data["custom_values"]
    )
    
    if all_selected_values:
        st.markdown(f"#### {get_text('selected_values')}")
        
        value_to_remove = None
        
        for i, value in enumerate(all_selected_values):
            col1, col2 = st.columns([12, 1])
            with col1:
                # تحديد نوع القيمة لعرضها بشكل مختلف
                if value in data["selected_linked_values"]:
                    st.markdown(f"🔗 **{value}** (مرتبطة بالرسالة - لإزالتها، ألغِ التحديد من القائمة أعلاه)")
                elif value in data["selected_bank_values"]:
                    st.markdown(f"🏦 **{value}** (من البنك - لإزالتها، ألغِ التحديد من القائمة أعلاه)")
                else:
                    st.markdown(f"✏️ **{value}** (مخصصة للاستراتيجية الحالية فقط)")
                    
            with col2:
                # زر الحذف يظهر فقط للقيم المخصصة
                if value in data["custom_values"]:
                    if st.button("🗑️", key=f"del_val_{i}", help="حذف هذه القيمة المخصصة"):
                        value_to_remove = value
                else:
                    # مساحة فارغة للقيم غير قابلة للحذف
                    st.write("")  # مساحة فارغة للمحاذاة
        
        # معالجة الحذف - فقط للقيم المخصصة
        if value_to_remove is not None:
            if value_to_remove in data["custom_values"]:
                data["custom_values"].remove(value_to_remove)
                st.rerun()
    else:
        st.info(get_text("no_values_selected"))

    # ==========================
    # 5. تحديث البيانات النهائية وأزرار التنقل
    # ==========================
    
    # دمج جميع القيم في قائمة واحدة نهائية
    data["strategic_values"] = (
        data["selected_linked_values"] + 
        data["selected_bank_values"] + 
        data["custom_values"]
    )

    # عرض إحصائية سريعة
    if data["strategic_values"]:
        st.markdown(f"**الإجمالي: {len(data['strategic_values'])} قيمة** "
                   f"({len(data['selected_linked_values'])} مرتبطة, "
                   f"{len(data['selected_bank_values'])} من البنك, "
                   f"{len(data['custom_values'])} مخصصة)")

    col1, col2 = st.columns(2)
    with col1:
        if st.button(get_text("back"), key="val_back_btn", use_container_width=True):
            # تنظيف session state قبل العودة
            keys_to_clean = ["linked_values_select", "all_values_select"]
            for key in keys_to_clean:
                if key in st.session_state:
                    del st.session_state[key]
            st.session_state.strategy_builder_step = 3
            st.rerun()
    with col2:
        if st.button(get_text("save_and_continue"), key="val_continue_btn", type="primary", use_container_width=True):
            # تنظيف session state قبل المتابعة
            keys_to_clean = ["linked_values_select", "all_values_select"]
            for key in keys_to_clean:
                if key in st.session_state:
                    del st.session_state[key]
            st.session_state.strategy_builder_step = 5
            st.rerun()

# ==============================
# 🔸 الخطوة 5: المعاينة والحفظ
# ==============================

def render_step_preview(username, data):
    from data.models import create_strategy, update_strategy

    # ✅ منطق دقيق لتفعيل وضع العرض فقط
    is_view_mode = False
    if (
        "view_strategy" in st.session_state
        and st.session_state.get("view_strategy")
        and st.session_state.get("strategy_builder_step") == 5
        and st.session_state.get("editing_strategy_id") is None
    ):
        is_view_mode = True
    st.markdown(_card("", get_text("preview_and_save")), unsafe_allow_html=True)
    if is_view_mode:
        st.info("👁️ عرض فقط - لا يمكن تعديل أو حفظ هذه الاستراتيجية.")

    name = st.text_input(get_text("strategy_name"), value=data["name"], disabled=is_view_mode)
    description = st.text_area(get_text("strategy_description"), value=data["description"], disabled=is_view_mode)

    data["name"], data["description"] = name, description

    st.markdown("---")
    st.markdown(_card("", "📸 " + get_text("upload_logo")), unsafe_allow_html=True)

    col1, col2 = st.columns([2, 3])
    with col1,col2:
        uploaded_logo = st.file_uploader(
            get_text("upload_logo"), 
            type=["png", "jpg", "jpeg"],
            help=get_text("logo_upload_help"),
            key="logo_uploader",
            disabled=is_view_mode
        )
        
        if uploaded_logo:
            try:
                validate_logo_file(uploaded_logo)
                # ✅ الإصلاح: حفظ الشعار المؤقت في data أيضًا
                import tempfile
                with tempfile.NamedTemporaryFile(delete=False, suffix=".png") as tmp_file:
                    tmp_file.write(uploaded_logo.getvalue())
                    temp_logo_path = tmp_file.name
                
                # ✅ الإصلاح: حفظ المسار في session state و data
                st.session_state.uploaded_logo_file = uploaded_logo
                st.session_state.temp_logo_path = temp_logo_path
                data["temp_logo_path"] = temp_logo_path  # ✅ حفظ في data أيضًا
                
                st.success("✅ تم تحميل الشعار بنجاح! انظر المعاينة على اليسار.")
                   
            except Exception as e:
                st.error(str(e))

    # معاينة المحتوى
    vision = data.get("edited_vision", data.get("vision", ""))
    message = data.get("edited_message", data.get("message", ""))

    # ✅ الإصلاح: تحديد مسار الشعار للعرض بشكل صحيح
    preview_logo_path = None
    if hasattr(st.session_state, 'temp_logo_path') and st.session_state.temp_logo_path:
        preview_logo_path = st.session_state.temp_logo_path
    elif data.get("logo_path") and os.path.exists(data["logo_path"]):
        preview_logo_path = data["logo_path"]
    
    if preview_logo_path:
        try:
            st.image(preview_logo_path, width=120, caption=get_text("strategy_logo_caption"))
        except Exception as e:
            st.error(f"خطأ في عرض الشعار: {str(e)}")

    st.markdown(f"""
    <h4 style="margin-top:0">{get_text('select_vision')}</h4><p>{vision}</p>
    <h4>{get_text('select_message')}</h4><p>{message}</p>
    <h4>{get_text('strategic_objectives')}</h4>
    {''.join([f"<p>• {o}</p>" for o in data['objectives']])}
    <h4>{get_text('strategic_values')}</h4>
    {''.join([f"<p>• {v}</p>" for v in data['strategic_values']])}
    """, unsafe_allow_html=True)

    # أزرار الحفظ والتصدير
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        if not is_view_mode:
            if st.button(get_text("back"), use_container_width=True):
                st.session_state.strategy_builder_step = 4
                st.rerun()
        else:
            st.empty()
    with col2:
        if not is_view_mode:
            if st.button(get_text("save_strategy"), type="primary", use_container_width=True, key="save_strategy_btn"):
                if not name.strip():
                    st.error(get_text("strategy_name_required"))
                else:
                    final_logo_path = data.get("logo_path")
                
                # ✅ معالجة الشعار الجديد بشكل صحيح
                if hasattr(st.session_state, 'uploaded_logo_file') and st.session_state.uploaded_logo_file:
                    if data.get("logo_path") and os.path.exists(data["logo_path"]):
                        delete_logo_file(data["logo_path"])
                    strategy_id = st.session_state.editing_strategy_id or "new"
                    final_logo_path = save_logo_file(st.session_state.uploaded_logo_file, username, strategy_id)
                    if hasattr(st.session_state, 'temp_logo_path') and st.session_state.temp_logo_path:
                        try:
                            os.unlink(st.session_state.temp_logo_path)
                        except:
                            pass
                
                final_vision = data.get("edited_vision", data.get("vision", ""))
                final_message = data.get("edited_message", data.get("message", ""))

                # ✅ إصلاح: التأكد من أن الـ editing_strategy_id حديث ومطابق للمعرّف الحالي
                if "current_editing_id" in st.session_state:
                    st.session_state.editing_strategy_id = st.session_state.current_editing_id
                
                if st.session_state.editing_strategy_id:
                    success = update_strategy(
                        st.session_state.editing_strategy_id, 
                        username, 
                        name, 
                        description,
                        final_vision, 
                        final_message, 
                        data["objectives"], 
                        data["strategic_values"],
                        final_logo_path
                    )
                else:
                    success = create_strategy(
                        username, 
                        name, 
                        description, 
                        final_vision, 
                        final_message,
                        data["objectives"], 
                        data["strategic_values"],
                        final_logo_path
                    )

                if success:
                    st.success(get_text("strategy_saved_success"))
                    # 🧹 تنظيف المعرفات بعد الحفظ لتفادي التداخل بين الجلسات
                    if "current_editing_id" in st.session_state:
                        del st.session_state["current_editing_id"]
                    st.success(get_text("strategy_saved_success"))
                    if final_logo_path and os.path.exists(final_logo_path):
                        st.success(f"✅ الشعار محفوظ في: {final_logo_path}")
                        file_size = os.path.getsize(final_logo_path)
                        st.write(f"📊 حجم الملف: {file_size} bytes")
                    else:
                        st.error(f"❌ الشعار لم يحفظ في: {final_logo_path}")

                    data["logo_path"] = final_logo_path
                    
                    if hasattr(st.session_state, 'uploaded_logo_file'):
                        del st.session_state.uploaded_logo_file
                    if hasattr(st.session_state, 'temp_logo_path'):
                        del st.session_state.temp_logo_path
                    if "logo_uploader" in st.session_state:
                        del st.session_state["logo_uploader"]
                    
                    st.session_state.strategy_builder_step = 0
                    st.rerun()
        else:
            st.empty()

    with col3:
        if st.button(get_text("export_to_word"), use_container_width=True):
            from features.strategy_export import export_to_word
            export_to_word({
                "name": name,
                "description": description,
                "vision": vision,
                "message": message,
                "objectives": data["objectives"],
                "strategic_values": data["strategic_values"],
                "logo_path": preview_logo_path
            })

    with col4:
        if st.button(get_text("export_to_pdf"), use_container_width=True):
            from features.strategy_export import export_to_pdf
            export_to_pdf({
                "name": name,
                "description": description,
                "vision": vision,
                "message": message,
                "objectives": data["objectives"],
                "strategic_values": data["strategic_values"],
                "logo_path": preview_logo_path
            })