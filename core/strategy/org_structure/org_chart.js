// ==========================================================
// core/strategy/org_structure/org_chart.js
// النسخة النهائية — الثيم الفعلي + حفظ فعلي في DB + Header ديناميكي
// ==========================================================

window.addEventListener("DOMContentLoaded", () => initOrgChart());

function initOrgChart() {
  const svg = d3.select("svg");
  const g = svg.append("g").attr("transform", "translate(100,50)");
  const tree = d3.tree().nodeSize([120, 150]);
  let root = d3.hierarchy(data);
  tree(root);

  // 🎨 استخدم الألوان القادمة من Streamlit
  const brand = theme.brand.trim();
  const panel = theme.panel.trim();
  const muted = theme.muted.trim();
  const text = theme.text.trim();
  const accent = theme.accent.trim();

  // 🔍 Zoom + Reset
  const zoom = d3.zoom().scaleExtent([0.5, 2]).on("zoom", (e) => g.attr("transform", e.transform));
  svg.call(zoom);
  const initialTransform = d3.zoomIdentity.translate(100, 50).scale(1);

  const resetBtn = document.createElement("button");
  resetBtn.innerText = "🔍 Reset Zoom";
  Object.assign(resetBtn.style, {
    position: "absolute",
    top: "10px",
    [direction === "rtl" ? "right" : "left"]: "10px",
    padding: "6px 12px",
    border: `1px solid ${muted}`,
    borderRadius: "8px",
    background: panel,
    color: text,
    cursor: "pointer",
    zIndex: 9999,
  });
  resetBtn.onclick = () => svg.transition().duration(600).call(zoom.transform, initialTransform);
  document.body.appendChild(resetBtn);

  drawTree();
  updateHeader();

  function updateHeader(action = null) {
    const count = root.descendants().length;
    const baseText = `${texts.total_units}: ${count}`;
    const defaultState = `${baseText} | ${texts.ready_state}`;
    if (action) {
      orgHeader.textContent = `${baseText} | ${action}`;
      orgHeader.style.transition = "color 0.3s ease";
      orgHeader.style.color = brand;
      setTimeout(() => {
        orgHeader.textContent = defaultState;
        orgHeader.style.color = text;
      }, 5000);
    } else {
      orgHeader.textContent = defaultState;
    }
  }

  // 🎨 رسم الشجرة
  function drawTree() {
    g.selectAll("*").remove();
    tree(root);

    g.selectAll(".link")
      .data(root.links())
      .enter()
      .append("path")
      .attr("d", d3.linkHorizontal().x((d) => d.y).y((d) => d.x))
      .attr("stroke", muted)
      .attr("fill", "none")
      .attr("stroke-width", 1.8);

    const node = g
      .selectAll(".node")
      .data(root.descendants())
      .enter()
      .append("g")
      .attr("class", "node")
      .attr("transform", (d) => `translate(${d.y},${d.x})`)
      .call(d3.drag().on("start", dragstart).on("drag", dragging).on("end", dragend));

    node
      .append("rect")
      .attr("x", -70)
      .attr("y", -20)
      .attr("width", 140)
      .attr("height", 40)
      .attr("rx", 10)
      .attr("ry", 10)
      .attr("fill", panel)
      .attr("stroke", brand)
      .attr("stroke-width", 2)
      .style("cursor", "pointer");

    node
      .append("text")
      .attr("dy", 5)
      .attr("text-anchor", "middle")
      .attr("fill", text)
      .text((d) => d.data.name);

    node.on("click", (event, d) => showMenu(event, d));
  }

  // القائمة المنبثقة
  const menu = document.createElement("div");
  Object.assign(menu.style, {
    position: "absolute",
    display: "none",
    background: panel,
    border: `1px solid ${muted}`,
    borderRadius: "10px",
    padding: "6px",
    boxShadow: "0 2px 8px rgba(0,0,0,0.25)",
    minWidth: "150px",
    zIndex: 10000,
  });
  document.body.appendChild(menu);
  let currentNode = null;

  function showMenu(event, d) {
    event.stopPropagation();
    currentNode = d;
    menu.innerHTML = `
      <button id="editBtn">✏️ ${texts.edit}</button>
      <button id="addBtn">➕ ${texts.add_new_unit}</button>
      <button id="deleteBtn">🗑️ ${texts.delete}</button>
    `;
    menu.style.left = event.pageX + "px";
    menu.style.top = event.pageY + "px";
    menu.style.display = "block";

    document.getElementById("editBtn").onclick = () => {
      const newName = prompt(texts.prompt_edit_msg, currentNode.data.name);
      if (newName && newName.trim() !== "") {
        saveAction({ type: "edit", id: currentNode.data.id, name: newName.trim() });
        currentNode.data.name = newName.trim();
        drawTree();
        updateHeader(texts.edited_action);
      }
      menu.style.display = "none";
    };

    document.getElementById("addBtn").onclick = () => {
      const name = prompt(texts.add_unit, "");
      if (name && name.trim() !== "") {
        saveAction({ type: "add", parent_id: currentNode.data.id, name: name.trim() });
        const newNode = { id: Date.now(), name: name.trim(), children: [] };
        if (!currentNode.data.children) currentNode.data.children = [];
        currentNode.data.children.push(newNode);
        root = d3.hierarchy(data);
        drawTree();
        updateHeader(texts.added_action);
      }
      menu.style.display = "none";
    };

    document.getElementById("deleteBtn").onclick = () => {
      if (confirm(`${texts.are_you_sure}\n${texts.confirm_delete_msg} ${currentNode.data.name}?`)) {
        saveAction({ type: "delete", id: currentNode.data.id });
        removeNode(currentNode.data.id, data);
        root = d3.hierarchy(data);
        drawTree();
        updateHeader(texts.deleted_action);
      }
      menu.style.display = "none";
    };
  }

  document.addEventListener("click", (e) => {
    if (!menu.contains(e.target)) menu.style.display = "none";
  });

  function removeNode(id, node) {
    if (!node.children) return;
    node.children = node.children.filter((c) => c.id !== id);
    node.children.forEach((c) => removeNode(id, c));
  }

  // 💾 الحفظ الفعلي - عبر query string (يرسله Streamlit)
  function saveAction(action) {
    const payload = encodeURIComponent(JSON.stringify(action));
    window.parent.location.search = `?org_msg=${payload}`;
  }

  // 🖱️ السحب والإفلات
  function dragstart(event, d) {
    d3.select(this).select("rect").attr("stroke", accent).attr("stroke-width", 3);
  }

  function dragging(event, d) {
    d3.select(this).attr("transform", `translate(${event.x},${event.y})`);
  }

  function dragend(event, d) {
    d3.selectAll("rect").attr("stroke-width", 2).attr("stroke", brand);
    const drop = root.descendants().find((n) => {
      const dx = n.x - event.y;
      const dy = n.y - event.x;
      return Math.sqrt(dx * dx + dy * dy) < 40 && n !== d;
    });
    if (drop) {
      if (confirm(`${texts.confirm_move_msg} ${drop.data.name}?`)) {
        saveAction({ type: "move", id: d.data.id, new_parent_id: drop.data.id });
        updateHeader(texts.moved_action);
      }
    }
  }
}
