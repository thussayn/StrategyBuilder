# core/strategy/org_structure/helpers.py

def build_hierarchy(rows):
    """تحويل قائمة الإدارات إلى هيكل هرمي"""
    nodes = {r[0]: {"id": r[0], "name": r[1], "children": []} for r in rows}
    roots = []
    for uid, name, parent_id in rows:
        if parent_id is None:
            roots.append(nodes[uid])
        elif parent_id in nodes:
            nodes[parent_id]["children"].append(nodes[uid])
    return roots
