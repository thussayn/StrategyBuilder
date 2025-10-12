# features/strategy_ui/step_preview.py
import streamlit as st
import os
from core.i18n import get_text
from core.file_utils import validate_logo_file, save_logo_file, delete_logo_file

def render_step_preview(username, data):
    from data.models import create_strategy, update_strategy

    is_view_mode = False
    if (
        "view_strategy" in st.session_state
        and st.session_state.get("view_strategy")
        and st.session_state.get("strategy_builder_step") == 5
        and st.session_state.get("editing_strategy_id") is None
    ):
        is_view_mode = True

    st.markdown(f"""
    <div style="background: var(--panel); padding: 1.25rem; border-radius: var(--radius);
    box-shadow: 0 2px 8px rgba(0,0,0,0.08); border: 1px solid var(--muted); margin-bottom: 1.5rem;">
    <h4 style='color: var(--text); margin-top: 0; font-weight: 600;'>{get_text("preview_and_save")}</h4></div>
    """, unsafe_allow_html=True)

    if is_view_mode:
        st.info(f"👁️ {get_text('view_only_mode_message')}")

    name = st.text_input(get_text("strategy_name"), value=data["name"], disabled=is_view_mode)
    description = st.text_area(get_text("strategy_description"), value=data["description"], disabled=is_view_mode)
    data["name"], data["description"] = name, description

    st.markdown("---")
    st.markdown(f"""
    <div style="background: var(--panel); padding: 1.25rem; border-radius: var(--radius);
    box-shadow: 0 2px 8px rgba(0,0,0,0.08); border: 1px solid var(--muted); margin-bottom: 1.5rem;">
    <h4 style='color: var(--text); margin-top: 0; font-weight: 600;'>📸 {get_text("upload_logo")}</h4></div>
    """, unsafe_allow_html=True)

    # 🔸 تحديد strategy_id من الجلسة أو البيانات
    _strategy_id = (
        (st.session_state.get("current_editing_id"))
        or (st.session_state.get("editing_strategy_id"))
        or ((st.session_state.get("view_strategy") or {}).get("id") if st.session_state.get("view_strategy") else None)
        or (data.get("id") if isinstance(data, dict) else None)
    )

    col1, col2 = st.columns([2, 3])
    with col1, col2:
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
                import tempfile
                with tempfile.NamedTemporaryFile(delete=False, suffix=".png") as tmp_file:
                    tmp_file.write(uploaded_logo.getvalue())
                    temp_logo_path = tmp_file.name

                st.session_state.uploaded_logo_file = uploaded_logo
                st.session_state.temp_logo_path = temp_logo_path
                data["temp_logo_path"] = temp_logo_path

                st.success(get_text("logo_uploaded_success"))
            except Exception as e:
                st.error(str(e))

    # 🔹 إعدادات البيانات
    vision = data.get("edited_vision", data.get("vision", ""))
    message = data.get("edited_message", data.get("message", ""))

    preview_logo_path = None
    if hasattr(st.session_state, "temp_logo_path") and st.session_state.temp_logo_path:
        preview_logo_path = st.session_state.temp_logo_path
    elif data.get("logo_path") and os.path.exists(data["logo_path"]):
        preview_logo_path = data["logo_path"]

    if preview_logo_path:
        try:
            st.image(preview_logo_path, width=120, caption=get_text("strategy_logo_caption"))
        except Exception as e:
            st.error(f"{get_text('error_displaying_logo')}: {str(e)}")

    # 🔹 عرض تفاصيل الاستراتيجية
    st.markdown(f"""
    <h4 style="margin-top:0">{get_text('select_vision')}</h4><p>{vision}</p>
    <h4>{get_text('select_message')}</h4><p>{message}</p>
    <h4>{get_text('strategic_objectives')}</h4>
    {''.join([f"<p>• {o}</p>" for o in data['objectives']])}
    <h4>{get_text('strategic_values')}</h4>
    {''.join([f"<p>• {v}</p>" for v in data['strategic_values']])}
    """, unsafe_allow_html=True)

    # 🔹 أزرار الإجراءات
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

                if hasattr(st.session_state, "uploaded_logo_file") and st.session_state.uploaded_logo_file:
                    if data.get("logo_path") and os.path.exists(data["logo_path"]):
                        delete_logo_file(data["logo_path"])
                    strategy_id = st.session_state.editing_strategy_id or "new"
                    final_logo_path = save_logo_file(st.session_state.uploaded_logo_file, username, strategy_id)
                    if hasattr(st.session_state, "temp_logo_path") and st.session_state.temp_logo_path:
                        try:
                            os.unlink(st.session_state.temp_logo_path)
                        except:
                            pass

                final_vision = data.get("edited_vision", data.get("vision", ""))
                final_message = data.get("edited_message", data.get("message", ""))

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
                        final_logo_path,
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
                        final_logo_path,
                    )

                if success:
                    st.success(get_text("strategy_saved_success"))
                    if "current_editing_id" in st.session_state:
                        del st.session_state["current_editing_id"]

                    if final_logo_path and os.path.exists(final_logo_path):
                        st.success(f"✅ {get_text('logo_saved_at')}: {final_logo_path}")
                        file_size = os.path.getsize(final_logo_path)
                        st.write(f"📊 {get_text('file_size')}: {file_size} bytes")
                    else:
                        st.error(f"❌ {get_text('logo_not_saved_at')}: {final_logo_path}")

                    data["logo_path"] = final_logo_path

                    if hasattr(st.session_state, "uploaded_logo_file"):
                        del st.session_state.uploaded_logo_file
                    if hasattr(st.session_state, "temp_logo_path"):
                        del st.session_state.temp_logo_path
                    if "logo_uploader" in st.session_state:
                        del st.session_state["logo_uploader"]

                    st.session_state.strategy_builder_step = 0
                    st.rerun()
        else:
            st.empty()

    # 🔹 التصدير
    with col3:
        if st.button(get_text("export_to_word"), use_container_width=True):
            from features.strategy_export import export_to_word
            export_to_word({
                "id": _strategy_id,
                "name": name,
                "description": description,
                "vision": vision,
                "message": message,
                "objectives": data["objectives"],
                "strategic_values": data["strategic_values"],
                "logo_path": preview_logo_path,
            })

    with col4:
        if st.button(get_text("export_to_pdf"), use_container_width=True):
            from features.strategy_export import export_to_pdf
            export_to_pdf({
                "id": _strategy_id,
                "name": name,
                "description": description,
                "vision": vision,
                "message": message,
                "objectives": data["objectives"],
                "strategic_values": data["strategic_values"],
                "logo_path": preview_logo_path,
            })

    st.markdown("---")

    # 🔹 تبويبات المزايا الإضافية
    tabs_labels = [
        get_text("org_structure_title"),
        get_text("operating_model_title"),
        get_text("roles_responsibilities_title"),
        get_text("okrs_title"),
        get_text("policies_title"),
        get_text("monitoring_title"),
    ]

    tab_org, tab_operating, tab_roles, tab_okrs, tab_policies, tab_monitoring = st.tabs(tabs_labels)

    with tab_org:
        from core.strategy.org_structure.ui import render as render_org_structure
        render_org_structure(_strategy_id)

    with tab_operating:
        from core.strategy.operating_model.ui import render as render_operating_model
        render_operating_model(_strategy_id)

    with tab_roles:
        from core.strategy.roles_responsibilities.ui import render as render_roles_responsibilities
        render_roles_responsibilities(_strategy_id)

    with tab_okrs:
        from core.strategy.okrs.ui import render as render_okrs
        render_okrs(_strategy_id)

    with tab_policies:
        from core.strategy.policies.ui import render as render_policies
        render_policies(_strategy_id)

    with tab_monitoring:
        from core.strategy.monitoring.ui import render as render_monitoring
        render_monitoring(_strategy_id)
