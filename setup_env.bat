@echo off
title Setup Strategy App Environment
echo ============================================
echo  🔧 إعداد بيئة التشغيل لتطبيق StrategyBuilder
echo ============================================
echo.

REM التحقق من وجود Python
python --version >nul 2>&1
if errorlevel 1 (
    echo ❌ Python غير مثبت على هذا الجهاز!
    echo يرجى تثبيت Python من https://www.python.org/downloads/
    pause
    exit /b
)

REM إنشاء بيئة افتراضية
if not exist ".venv" (
    echo 🧱 إنشاء بيئة افتراضية...
    python -m venv .venv
) else (
    echo ⚙️ البيئة الافتراضية موجودة مسبقًا.
)

REM تفعيل البيئة
echo 🔁 تفعيل البيئة الافتراضية...
call .venv\Scripts\activate

REM تحديث pip
echo 🚀 تحديث أداة pip...
python -m pip install --upgrade pip

REM تثبيت المكتبات من requirements.txt
if exist "requirements.txt" (
    echo 📦 تثبيت المكتبات المطلوبة...
    pip install -r requirements.txt
) else (
    echo ⚠️ ملف requirements.txt غير موجود في هذا المجلد!
    pause
    exit /b
)

REM تشغيل التطبيق
echo ============================================
echo ✅ تم تثبيت كل المكتبات بنجاح!
echo 🚀 يتم الآن تشغيل التطبيق...
echo ============================================
streamlit run app.py

pause
