# core/strategy/org_structure/models.py
from data.db import get_conn

def create_org_table():
    """إنشاء جدول الهيكل التنظيمي (نسخة مستقرة)"""
    conn = get_conn()
    conn.execute("""
        CREATE TABLE IF NOT EXISTS org_units (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            parent_id INTEGER,
            strategy_id INTEGER,
            FOREIGN KEY (parent_id) REFERENCES org_units(id)
        )
    """)
    conn.commit()
    conn.close()


def get_org_units(strategy_id):
    """جلب كل الإدارات حسب الاستراتيجية"""
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("SELECT id, name, parent_id FROM org_units WHERE strategy_id=? ORDER BY id", (strategy_id,))
    rows = cur.fetchall()
    conn.close()
    return [(r["id"], r["name"], r["parent_id"]) for r in rows]


def add_org_unit(name, parent_id, strategy_id):
    conn = get_conn()
    conn.execute(
        "INSERT INTO org_units (name, parent_id, strategy_id) VALUES (?, ?, ?)",
        (name, parent_id, strategy_id)
    )
    conn.commit()
    conn.close()


def update_org_unit_name(unit_id, new_name):
    conn = get_conn()
    conn.execute("UPDATE org_units SET name=? WHERE id=?", (new_name, unit_id))
    conn.commit()
    conn.close()


def delete_org_unit(unit_id):
    """حذف إدارة وكل الإدارات الفرعية التابعة لها"""
    conn = get_conn()
    cur = conn.cursor()

    # حذف الأبناء أولاً (recursive)
    cur.execute("SELECT id FROM org_units WHERE parent_id=?", (unit_id,))
    child_ids = [r["id"] for r in cur.fetchall()]
    for cid in child_ids:
        delete_org_unit(cid)

    # حذف الإدارة نفسها
    cur.execute("DELETE FROM org_units WHERE id=?", (unit_id,))
    conn.commit()
    conn.close()

def update_parent(unit_id: int, new_parent_id):
    """تحديث الإدارة لتصبح فرعية تحت إدارة أخرى أو بدون إدارة أم."""
    from data.db import get_conn
    conn = get_conn()
    cur = conn.cursor()

    # تأكد أن None يتم حفظها كـ NULL فعلي في قاعدة البيانات
    if new_parent_id in ["None", "", 0]:
        new_parent_id = None

    cur.execute(
        "UPDATE org_units SET parent_id = ? WHERE id = ?",
        (new_parent_id, unit_id)
    )
    conn.commit()
    conn.close()

