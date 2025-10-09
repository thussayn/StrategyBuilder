# features/strategy_ui/step_values.py
import streamlit as st
from core.i18n import get_text
from data.strategy_elements import (
    get_values_for_vision_and_message,
    get_all_values
)

def render_step_values(username, data):
    linked_values = get_values_for_vision_and_message(
        data.get("selected_vision", ""), data.get("selected_message", ""), username
    )
    all_values = get_all_values(username)

    if "selected_linked_values" not in data:
        data["selected_linked_values"] = [val for val in data.get("strategic_values", []) if val in linked_values]

    if "selected_bank_values" not in data:
        data["selected_bank_values"] = [val for val in data.get("strategic_values", []) if val in all_values and val not in linked_values]

    if "custom_values" not in data:
        data["custom_values"] = [val for val in data.get("strategic_values", []) if val not in linked_values and val not in all_values]

    if linked_values:
        st.markdown(f"""<div style="background: var(--panel); padding: 1.25rem; border-radius: var(--radius);
        box-shadow: 0 2px 8px rgba(0,0,0,0.08); border: 1px solid var(--muted); margin-bottom: 1.5rem;">
        <h4 style='color: var(--text); margin-top: 0; font-weight: 600;'>{get_text("values_linked_to_message")}</h4></div>""", unsafe_allow_html=True)

        selected_from_linked = st.multiselect(
            get_text("select_from_linked_values"),
            options=linked_values,
            default=data["selected_linked_values"],
            key="linked_values_select",
            placeholder=get_text("choose_values_placeholder")

        )

        if selected_from_linked != data["selected_linked_values"]:
            data["selected_linked_values"] = selected_from_linked
            st.rerun()
    else:
        st.info(get_text("no_linked_values"))

    st.markdown("---")

    st.markdown(f"""<div style="background: var(--panel); padding: 1.25rem; border-radius: var(--radius);
    box-shadow: 0 2px 8px rgba(0,0,0,0.08); border: 1px solid var(--muted); margin-bottom: 1.5rem;">
    <h4 style='color: var(--text); margin-top: 0; font-weight: 600;'>{get_text("all_bank_values")}</h4></div>""", unsafe_allow_html=True)

    available_bank_values = [val for val in all_values if val not in linked_values]

    selected_from_all = st.multiselect(
        get_text("select_from_all_values"),
        options=available_bank_values,
        default=data["selected_bank_values"],
        key="all_values_select",
        placeholder=get_text("choose_values_placeholder")
    )

    if selected_from_all != data["selected_bank_values"]:
        data["selected_bank_values"] = selected_from_all
        st.rerun()

    st.markdown("---")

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
                if (val_clean not in data["custom_values"] and 
                    val_clean not in data["selected_linked_values"] and 
                    val_clean not in data["selected_bank_values"]):
                    data["custom_values"].append(val_clean)
                    st.rerun()
            else:
                st.warning(get_text("please_enter_value"))

    st.markdown("---")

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
                if value in data["selected_linked_values"]:
                    st.markdown(f"🔗 **{value}** (مرتبطة بالرسالة - لإزالتها، ألغِ التحديد من القائمة أعلاه)")
                elif value in data["selected_bank_values"]:
                    st.markdown(f"🏦 **{value}** (من البنك - لإزالتها، ألغِ التحديد من القائمة أعلاه)")
                else:
                    st.markdown(f"✏️ **{value}** (مخصصة للاستراتيجية الحالية فقط)")

            with col2:
                if value in data["custom_values"]:
                    if st.button("🗑️", key=f"del_val_{i}", help="حذف هذه القيمة المخصصة"):
                        value_to_remove = value

        if value_to_remove is not None:
            if value_to_remove in data["custom_values"]:
                data["custom_values"].remove(value_to_remove)
                st.rerun()
    else:
        st.info(get_text("no_values_selected"))

    data["strategic_values"] = (
        data["selected_linked_values"] + 
        data["selected_bank_values"] + 
        data["custom_values"]
    )

    if data["strategic_values"]:
        st.markdown(f"**الإجمالي: {len(data['strategic_values'])} قيمة** "
                   f"({len(data['selected_linked_values'])} مرتبطة, "
                   f"{len(data['selected_bank_values'])} من البنك, "
                   f"{len(data['custom_values'])} مخصصة)")

    col1, col2 = st.columns(2)
    with col1:
        if st.button(get_text("back"), key="val_back_btn", use_container_width=True):
            keys_to_clean = ["linked_values_select", "all_values_select"]
            for key in keys_to_clean:
                if key in st.session_state:
                    del st.session_state[key]
            st.session_state.strategy_builder_step = 3
            st.rerun()
    with col2:
        if st.button(get_text("save_and_continue"), key="val_continue_btn", type="primary", use_container_width=True):
            keys_to_clean = ["linked_values_select", "all_values_select"]
            for key in keys_to_clean:
                if key in st.session_state:
                    del st.session_state[key]
            st.session_state.strategy_builder_step = 5
            st.rerun()