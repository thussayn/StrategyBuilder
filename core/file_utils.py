# core/file_utils.py
import os
import streamlit as st
import time

def validate_logo_file(uploaded_file):
    """التحقق من صحة ملف اللوجو"""
    # التحقق من الحجم (5MB)
    max_size = 5 * 1024 * 1024
    if uploaded_file.size > max_size:
        raise ValueError("حجم الشعار يتجاوز الحد المسموح 5MB")
    
    # التحقق من الامتداد
    file_ext = os.path.splitext(uploaded_file.name)[1].lower()
    allowed_extensions = (".png", ".jpg", ".jpeg")
    if file_ext not in allowed_extensions:
        raise ValueError("صيغة الشعار غير صالحة. المسموح: PNG, JPG, JPEG")
    
    return True

def save_logo_file(uploaded_file, username, strategy_id):
    """حفظ ملف الشعار وإرجاع المسار"""
    try:
        # ✅ الحفظ مباشرة في assets/logos بدون مجلدات فرعية
        logos_dir = "assets/logos"
        os.makedirs(logos_dir, exist_ok=True)
        
        # ✅ إنشاء اسم فريد للملف
        file_extension = os.path.splitext(uploaded_file.name)[1].lower()
        filename = f"strategy_{strategy_id}_{int(time.time())}{file_extension}"
        file_path = os.path.join(logos_dir, filename)
        
        # ✅ حفظ الملف
        with open(file_path, "wb") as f:
            f.write(uploaded_file.getvalue())
        
        # ✅ التحقق من الحفظ
        if os.path.exists(file_path) and os.path.getsize(file_path) > 0:
            print(f"✅ تم حفظ الشعار في: {file_path}")
            return file_path
        else:
            print(f"❌ فشل حفظ الشعار في: {file_path}")
            return None
            
    except Exception as e:
        print(f"❌ خطأ في حفظ الشعار: {str(e)}")
        return None

def delete_logo_file(logo_path):
    """حذف ملف اللوجو"""
    try:
        if logo_path and os.path.exists(logo_path):
            os.remove(logo_path)
            print(f"✅ تم حذف الشعار: {logo_path}")
            return True
    except Exception as e:
        print(f"❌ خطأ في حذف الشعار: {str(e)}")
    return False
    
def delete_logo_file(logo_path):
    """حذف ملف اللوجو"""
    try:
        if logo_path and os.path.exists(logo_path):
            os.remove(logo_path)
            return True
    except Exception:
        pass
    return False

def get_logo_url(logo_path):
    """الحصول على رابط اللوجو للعرض"""
    if not logo_path or not os.path.exists(logo_path):
        return None
    
    return logo_path