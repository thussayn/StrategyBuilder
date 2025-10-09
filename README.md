# StrategyBuilder
StrategyBuilder/
│
├── app.db                # قاعدة بيانات المشروع
├── app.py                # نقطة الدخول الرئيسية للمشروع
├── AppTemplate.zip       # الملف المضغوط الذي يحتوي على مكونات المشروع
├── app_config.json       # إعدادات التطبيق بتنسيق JSON
├── Project Definition.txt # وثيقة تعريف المشروع
│
├── .streamlit            # ملفات إعدادات Streamlit
│   └── config.toml       # إعدادات خاصة بمنصة Streamlit
│
├── .vscode               # إعدادات بيئة التطوير Visual Studio Code
│   └── launch.json       # إعدادات تشغيل المشروع في VS Code
│
├── assets                # مجلد يحتوي على الأصول مثل الصور
│   └── logos             # مجلد يحتوي على شعارات التطبيق
│
├── core                  # الملفات الأساسية في المشروع
│   ├── i18n.py           # ملفات الترجمات (i18n)
│   ├── i18n
│   |  ├──  __init__.py          ← يصدّر نفس الدوال القديمة (للتوافق)
│   |  ├──  languages.py         ← يحتوي تعريف LANGS
│   |  ├──  translations.py      ← يحتوي على القاموس الكبير _DEF_TEXTS
│   |  └──  functions.py         ← يحتوي على get_text() و init_language()
│   ├── layout.py         # تصميم الواجهة
│   ├── security.py       # معالجة الأمان
│   ├── theme.py          # إعدادات السمة والتصميم
│   ├── file_utils.py     # لإدارة ملفات اللوجوهات
│   ├── __init__.py       # ملف لتحديد المجلد كمكتبة
│   ├── __pycache__/      # ملفات بايثون المترجمة
│   └──  strategy/
|      ├── builder/
|      │   └── README.txt      ← يوضح أن ملفات البناء الحالية في features/strategy_ui
|      ├── org_structure/
|      │   ├── ui.py                          ← واجهة إدارة الهيكل التنظيمي
|      │   ├── models.py                      ← CRUD لجداول الهيكل التنظيمي
|      │   └── helpers.py                     ← دوال مساعدة لعرض الشجرة
|      ├── operating_model/
|      │   ├── ui.py                          ← واجهة إدارة النموذج التشغيلي
|      │   ├── models.py                      ← CRUD لجداول الأنشطة والعمليات
|      │   └── helpers.py                     ← دوال تنظيم الأنشطة وربطها بالأهداف
|      ├── roles_responsibilities/
|      │   ├── ui.py                          ← واجهة الأدوار والمسؤوليات
|      │   ├── models.py                      ← CRUD لجداول roles/responsibilities
|      │   └── helpers.py                     ← دوال إنشاء مصفوفة الصلاحيات (RACI)
|      ├── okrs/
|      │   ├── ui.py                          ← واجهة إدارة الأهداف والنتائج الرئيسية
|      │   ├── models.py                      ← CRUD لجداول okrs/key_results
|      │   └── helpers.py                     ← دوال حساب نسب التقدم
|      ├── policies/
|      │   ├── ui.py                          ← واجهة إدارة السياسات والإجراءات
|      │   ├── models.py                      ← CRUD لجداول policies/procedures
|      │   └── helpers.py                     ← دوال رفع وربط المستندات
|      └── monitoring/
|          ├── ui.py                          ← واجهة المتابعة والتقييم
|          ├── models.py                      ← CRUD لجداول monitoring/performance_reports
|          └── helpers.py                     ← دوال حساب مؤشرات الأداء وإظهار التنبيهات
├── data                  # ملفات تتعلق بالبيانات والنماذج
│   ├── db.py             # معالجة قاعدة البيانات
│   ├── models.py         # تعريف النماذج
│   ├── seed.py           # تحميل البيانات الأولية (seed data)
│   ├── بنك_الاستراتيجية v2.0.xlsx         # ملف بنك الاستراتيجيات
│   ├── strategy_bank_loader.py # التعامل مع بيانات الاستراتيجيات
│   └── __pycache__/      # ملفات بايثون المترجمة
│
├── features              # خصائص التطبيق المختلفة
│   ├── about.py          # صفحة عن المشروع
│   ├── auth.py           # معالجة المصادقة (Authentication)
│   ├── dashboard_admin.py # لوحة تحكم المسؤول
│   ├── dashboard_editor.py # لوحة تحكم المحرر
│   ├── dashboard_viewer.py # لوحة تحكم المشاهد
│   ├── home.py           # الصفحة الرئيسية
│   ├── strategy_management.py # صفحة إدارة الاستراتيجيات
│   ├── strategy_export.py - وظائف التصدير (Word, PDF)
│   ├── strategy_dialogs.py - الـ Dialogs لاختيار الرؤية والرسالة
│   ├── strategy_ui.py - مكونات واجهة المستخدم غلاف متوافق للخلفية
│   ├── strategy_ui/
│   |  ├── __init__.py                  ← يصدّر كل الدوال كما كانت
│   |  ├── helpers.py                   ← الدوال المساعدة (_get_lang, _is_rtl, _card, ...)
│   |  ├── strategy_list.py             ← render_strategy_list
│   |  ├── step_vision.py               ← render_step_vision
│   |  ├── step_message.py              ← render_step_message
│   |  ├── step_objectives.py           ← render_step_objectives
│   |  ├── step_values.py               ← render_step_values
│   |  └── step_preview.py              ← render_step_preview
│   ├── strategy_crud.py - عمليات CRUD الأساسية
│   ├── strategy_operations.py - العمليات والمنطق
│   ├── strategy_management.py - الملف الرئيسي (مخفض)
│   └── __pycache__/      # ملفات بايثون المترجمة
│
├── settings              # ملفات الإعدادات الخاصة بالمشروع
│   ├── config.py         # إعدادات النظام
│   ├── user_settings.py  # إعدادات المستخدم
│   └── __pycache__/      # ملفات بايثون المترجمة
│
├── ui                    # ملفات واجهة المستخدم
│   ├── forms.py          # تعريف النماذج في واجهة المستخدم
│   └── __pycache__/      # ملفات بايثون المترجمة
├── Fonts                 # الخطوط المستخدمة في التصدير
│   ├── Amiri-Bold.ttf
│   ├── Amiri-BoldItalic.ttf
│   ├── Amiri-Italic.ttf
│   ├── Amiri-Regular.ttf
│   ├── NotoNaskhArabic-Bold.ttf
│   ├── NotoNaskhArabic-Medium.ttf
│   ├── NotoNaskhArabic-Regular.ttf
│   ├── NotoNaskhArabic-VariableFont_wght.ttf
│   ├── Tajawal-Black.ttf
│   ├── Tajawal-Bold.ttf
│   ├── Tajawal-ExtraBold.ttf
│   ├── Tajawal-ExtraLight.ttf
│   ├── Tajawal-Light.ttf
│   ├── Tajawal-Medium.ttf
│   └── Tajawal-Regular.ttf
└── users                 # معالجة المستخدمين والمصادقة
    ├── auth_service.py   # خدمة المصادقة للمستخدمين
    └── __pycache__/      # ملفات بايثون المترجمة

