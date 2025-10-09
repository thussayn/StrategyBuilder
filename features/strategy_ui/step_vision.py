# features/strategy_ui/step_vision.py
import streamlit as st
from core.i18n import get_text

def render_step_vision(username, data):
    """الخطوة 1 - الرؤية"""
    current_value = data.get("edited_vision", data.get("vision", ""))

    st.markdown(f"#### {get_text('edit_or_create_vision')}")

    col1, col2 = st.columns([5, 1])
    with col1:
        st.text_input(
            label="",
            value=current_value,
            key="vision_text_input",
            label_visibility="collapsed",
            placeholder=get_text("enter_vision_here")
        )
    with col2:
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