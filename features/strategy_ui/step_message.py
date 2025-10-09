# features/strategy_ui/step_message.py
import streamlit as st
from core.i18n import get_text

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