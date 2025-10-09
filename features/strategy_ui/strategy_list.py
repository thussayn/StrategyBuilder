# features/strategy_ui/strategy_list.py
import streamlit as st
import os
from core.i18n import get_text
from .helpers import _card, PIL_AVAILABLE
try:
    from PIL import Image
except Exception:
    Image = None  # type: ignore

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
                logo_path = strategy.get('logo_path')
                if logo_path and os.path.exists(logo_path):
                    try:
                        if PIL_AVAILABLE and Image is not None:
                            image = Image.open(logo_path)
                            st.image(image, width=100, caption=get_text("strategy_logo_caption"))
                        else:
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
                        if "view_strategy" in st.session_state:
                            del st.session_state["view_strategy"]

                        st.session_state.editing_strategy_id = strategy["id"]
                        st.session_state.current_editing_id = strategy["id"]
                        st.session_state.strategy_builder_step = 1
                        st.session_state.force_refresh = True
                        st.rerun()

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

                with col3:
                    if st.button(get_text("view"), key=f"view_{strategy['id']}", use_container_width=True):
                        st.session_state.view_strategy = strategy
                        st.session_state.strategy_builder_step = 5
                        st.session_state.editing_strategy_id = None
                        if "current_editing_id" in st.session_state:
                            del st.session_state["current_editing_id"]
                        st.rerun()
    st.markdown("---")
    if st.button("➕ " + get_text("create_new_strategy")):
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