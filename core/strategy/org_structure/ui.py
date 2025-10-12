# core/strategy/org_structure/ui.py
import streamlit as st
from pyvis.network import Network
from datetime import datetime
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager
from PIL import Image
import tempfile, os, base64, time
from core.i18n import get_text   # ✅ إضافة دعم الترجمة
from .models import (
    create_org_table,
    get_org_units,
    add_org_unit,
    update_org_unit_name,
    delete_org_unit,
    update_parent,
)
from .helpers import build_hierarchy


def render(strategy_id: int):
    """الواجهة الكاملة لإدارة الهيكل التنظيمي"""
    st.title(f"🏛️ {get_text('org_structure_title')}")

    create_org_table()
    rows = get_org_units(strategy_id)
    hierarchy = build_hierarchy(rows)

    # 🎨 اختيار سمة العرض
    themes = {
        get_text("theme_blue"): ("#E7F3FF", "#4A90E2"),
        get_text("theme_green"): ("#E8F5E9", "#43A047"),
        get_text("theme_dark"): ("#2C2C2C", "#9FA8DA"),
        get_text("theme_light"): ("#FFFFFF", "#333333"),
    }
    theme_name = st.selectbox(get_text("choose_display_theme"), list(themes.keys()))
    bg_color, border_color = themes[theme_name]

    # ======= عرض الرسم =======
    html_code = None
    if hierarchy:
        st.subheader(f"🌳 {get_text('interactive_view')}")
        html_code = render_interactive_graph(hierarchy, bg_color, border_color)
    else:
        st.info(get_text("no_departments_yet"))

    st.divider()
    st.subheader(f"⚙️ {get_text('manage_departments_sections')}")

    id_to_name = {r[0]: r[1] for r in rows}
    id_to_parent = {r[0]: r[2] for r in rows}
    parent_options = [None] + list(id_to_name.keys())

    tab_add, tab_edit, tab_delete = st.tabs([
        f"➕ {get_text('add_tab')}",
        f"✏️ {get_text('edit_tab')}",
        f"🗑️ {get_text('delete_tab')}"
    ])

    # ==============================
    # ➕ إضافة إدارة
    # ==============================
    with tab_add:
        with st.form("add_unit_form"):
            name = st.text_input(get_text("new_department_name"))
            parent_id = st.selectbox(
                get_text("optional_parent_department"),
                options=parent_options,
                format_func=lambda x: get_text("none") if x is None else id_to_name.get(x, get_text("unknown")),
            )
            if st.form_submit_button(get_text("add_department")):
                if name.strip():
                    add_org_unit(name.strip(), parent_id, strategy_id)
                    st.success(get_text("add_success"))
                    st.rerun()
                else:
                    st.warning(get_text("enter_department_name_warning"))

    # ==============================
    # ✏️ تعديل إدارة
    # ==============================
    with tab_edit:
        if not rows:
            st.info(get_text("no_departments_to_edit"))
        else:
            selected_id = st.selectbox(
                get_text("select_department_to_edit"),
                options=list(id_to_name.keys()),
                format_func=lambda x: id_to_name[x],
                key="edit_selected_unit",
            )

            current_name = id_to_name[selected_id]
            current_parent = id_to_parent[selected_id]
            parent_opts = [None] + [r[0] for r in rows if r[0] != selected_id]
            parent_index = parent_opts.index(current_parent) if current_parent in parent_opts else 0

            with st.form("edit_unit_form"):
                new_name = st.text_input(get_text("new_name"), value=current_name)
                new_parent_id = st.selectbox(
                    get_text("move_to_new_parent"),
                    options=parent_opts,
                    index=parent_index,
                    format_func=lambda x: get_text("none") if x is None else id_to_name.get(x, get_text("unknown")),
                )

                if st.form_submit_button(get_text("save_changes")):
                    update_org_unit_name(selected_id, new_name.strip())
                    update_parent(selected_id, new_parent_id)

                    if new_parent_id != current_parent and new_parent_id is not None:
                        st.info(get_text("moved_to_new_parent"))
                    elif new_name.strip() != current_name.strip():
                        st.success(get_text("name_updated_successfully"))
                    else:
                        st.success(get_text("no_major_changes"))
                    st.rerun()

    # ==============================
    # 🗑️ حذف إدارة
    # ==============================
    with tab_delete:
        if not rows:
            st.info(get_text("no_departments_to_delete"))
        else:
            selected_id = st.selectbox(
                get_text("select_department_to_delete"),
                options=list(id_to_name.keys()),
                format_func=lambda x: id_to_name[x],
            )

            if "confirm_delete" not in st.session_state:
                st.session_state.confirm_delete = False

            col_confirm, col_delete = st.columns([1, 2])

            with col_confirm:
                label = (
                    f"✅ {get_text('confirm_delete')}"
                    if not st.session_state.confirm_delete
                    else f"❌ {get_text('cancel_confirmation')}"
                )
                if st.button(label, use_container_width=True, key="confirm_delete_button"):
                    st.session_state.confirm_delete = not st.session_state.confirm_delete

            with col_delete:
                if st.button(f"🗑️ {get_text('delete_department')}", type="primary", use_container_width=True, key="delete_button"):
                    if st.session_state.confirm_delete:
                        delete_org_unit(selected_id)
                        st.warning(f"🗑️ {get_text('department_deleted_successfully')} ({id_to_name[selected_id]})")
                        st.session_state.confirm_delete = False
                        st.rerun()
                    else:
                        st.info(get_text("please_confirm_before_delete"))


def render_interactive_graph(nodes, bg_color, border_color):
    """توليد ملف HTML ثابت يحتوي على رسم الهيكل التنظيمي"""
    import os
    from pyvis.network import Network

    # ✅ ألوان تلقائية للنمط الداكن أو الفاتح
    if bg_color.lower() in ["#2c2c2c", "#000000", "black"]:
        font_color = "#FFFFFF"
        node_bg = "#3B3B3B"
        border_color = "#9FA8DA"
    else:
        font_color = "#222"
        node_bg = bg_color

    net = Network(
        height="750px",
        width="100%",
        directed=True,
        bgcolor=bg_color,
        font_color=font_color,
    )

    # إعدادات PyVis
    net.set_options("""
    {
      "layout": {
        "hierarchical": {
          "enabled": true,
          "levelSeparation": 150,
          "nodeSpacing": 200,
          "treeSpacing": 250,
          "direction": "UD",
          "sortMethod": "directed"
        }
      },
      "interaction": {
        "navigationButtons": true,
        "keyboard": true,
        "zoomView": true,
        "dragView": true
      },
      "manipulation": { "enabled": false },
      "physics": { "enabled": false },
      "edges": {
        "arrows": { "to": { "enabled": true, "scaleFactor": 0.7 } },
        "smooth": { "type": "cubicBezier", "forceDirection": "vertical", "roundness": 0.6 }
      },
      "nodes": {
        "shape": "box",
        "borderWidth": 1,
        "shadow": true,
        "color": { "background": "#FFFFFF", "border": "#4A90E2" },
        "font": { "face": "Tajawal", "size": 18, "color": "#222" }
      }
    }
    """)

    def add_nodes(node_list, parent=None, level=0):
        for node in node_list:
            children_count = len(node["children"])
            label = f"{node['name']} ({children_count})" if children_count else node["name"]
            tooltip = f"<b>{node['name']}</b><br>{get_text('branches_count')}: {children_count}<br>{get_text('level')}: {level+1}"

            net.add_node(
                node["id"],
                label=label,
                title=tooltip,
                color={"background": node_bg, "border": border_color},
                font={"face": "Tajawal", "size": 16, "color": font_color},
                shape="box",
            )
            if parent:
                net.add_edge(parent, node["id"])
            if node["children"]:
                add_nodes(node["children"], node["id"], level + 1)

    add_nodes(nodes)

    export_dir = os.path.join("core", "strategy", "org_structure", "exports")
    os.makedirs(export_dir, exist_ok=True)
    html_path = os.path.join(export_dir, "org_chart_preview.html")

    net.write_html(html_path)
    print(f"✅ {get_text('org_chart_created')}: {html_path}")

    with open(html_path, "r", encoding="utf-8") as f:
        html_code = f.read()
    st.components.v1.html(html_code, height=800, scrolling=True)

    return html_path
