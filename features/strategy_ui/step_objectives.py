# features/strategy_ui/step_objectives.py
import streamlit as st
from core.i18n import get_text
from data.strategy_elements import (
    get_objectives_for_vision_and_message,
    get_all_objectives,
)
def render_step_objectives(username, data):
    linked_objectives = get_objectives_for_vision_and_message(
        data.get("selected_vision", ""), data.get("selected_message", ""), username
    )
    all_objectives = get_all_objectives(username)

    if "selected_linked_objectives" not in data:
        data["selected_linked_objectives"] = [obj for obj in data.get("objectives", []) if obj in linked_objectives]

    if "selected_bank_objectives" not in data:
        data["selected_bank_objectives"] = [obj for obj in data.get("objectives", []) if obj in all_objectives and obj not in linked_objectives]

    if "custom_objectives" not in data:
        data["custom_objectives"] = [obj for obj in data.get("objectives", []) if obj not in linked_objectives and obj not in all_objectives]

    if linked_objectives:
        st.markdown(f"""<div style="background: var(--panel); padding: 1.25rem; border-radius: var(--radius);
        box-shadow: 0 2px 8px rgba(0,0,0,0.08); border: 1px solid var(--muted); margin-bottom: 1.5rem;">
        <h4 style='color: var(--text); margin-top: 0; font-weight: 600;'>{get_text("objectives_linked_to_message")}</h4></div>""", unsafe_allow_html=True)

        selected_from_linked = st.multiselect(
            get_text("select_from_linked_objectives"),
            options=linked_objectives,
            default=data["selected_linked_objectives"],
            key="linked_objectives_select",
            placeholder=get_text("choose_objectives_placeholder")
        )

        if selected_from_linked != data["selected_linked_objectives"]:
            data["selected_linked_objectives"] = selected_from_linked
            st.rerun()
    else:
        st.info(get_text("no_linked_objectives"))

    st.markdown("---")

    st.markdown(f"""<div style="background: var(--panel); padding: 1.25rem; border-radius: var(--radius);
    box-shadow: 0 2px 8px rgba(0,0,0,0.08); border: 1px solid var(--muted); margin-bottom: 1.5rem;">
    <h4 style='color: var(--text); margin-top: 0; font-weight: 600;'>{get_text("all_bank_objectives")}</h4></div>""", unsafe_allow_html=True)

    available_bank_objectives = [obj for obj in all_objectives if obj not in linked_objectives]

    selected_from_all = st.multiselect(
        get_text("select_from_all_objectives"),
        options=available_bank_objectives,
        default=data["selected_bank_objectives"],
        key="all_objectives_select",
        placeholder=get_text("choose_objectives_placeholder")
    )

    if selected_from_all != data["selected_bank_objectives"]:
        data["selected_bank_objectives"] = selected_from_all
        st.rerun()

    st.markdown("---")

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
                if (obj_clean not in data["custom_objectives"] and 
                    obj_clean not in data["selected_linked_objectives"] and 
                    obj_clean not in data["selected_bank_objectives"]):
                    data["custom_objectives"].append(obj_clean)
                    st.rerun()
            else:
                st.warning(get_text("please_enter_objective"))

    st.markdown("---")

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
                if objective in data["selected_linked_objectives"]:
                    st.markdown(f"🔗 **{objective}** (مرتبط بالرسالة - لإزالته، ألغِ التحديد من القائمة أعلاه)")
                elif objective in data["selected_bank_objectives"]:
                    st.markdown(f"🏦 **{objective}** (من البنك - لإزالته، ألغِ التحديد من القائمة أعلاه)")
                else:
                    st.markdown(f"✏️ **{objective}** (مخصص للاستراتيجية الحالية فقط)")

            with col2:
                if objective in data["custom_objectives"]:
                    if st.button("🗑️", key=f"del_obj_{i}", help="حذف هذا الهدف المخصص"):
                        objective_to_remove = objective

        if objective_to_remove is not None:
            if objective_to_remove in data["custom_objectives"]:
                data["custom_objectives"].remove(objective_to_remove)
                st.rerun()
    else:
        st.info(get_text("no_objectives_selected"))

    data["objectives"] = (
        data["selected_linked_objectives"] + 
        data["selected_bank_objectives"] + 
        data["custom_objectives"]
    )

    if data["objectives"]:
        st.markdown(f"**الإجمالي: {len(data['objectives'])} هدف** "
                   f"({len(data['selected_linked_objectives'])} مرتبط, "
                   f"{len(data['selected_bank_objectives'])} من البنك, "
                   f"{len(data['custom_objectives'])} مخصص)")

    col1, col2 = st.columns(2)
    with col1:
        if st.button(get_text("back"), key="obj_back_btn", use_container_width=True):
            keys_to_clean = ["linked_objectives_select", "all_objectives_select"]
            for key in keys_to_clean:
                if key in st.session_state:
                    del st.session_state[key]
            st.session_state.strategy_builder_step = 2
            st.rerun()
    with col2:
        if st.button(get_text("save_and_continue"), key="obj_continue_btn", type="primary", use_container_width=True):
            keys_to_clean = ["linked_objectives_select", "all_objectives_select"]
            for key in keys_to_clean:
                if key in st.session_state:
                    del st.session_state[key]
            st.session_state.strategy_builder_step = 4
            st.rerun()