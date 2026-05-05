# BackEnd Tega - start
# هذا الملف يعتبر نقطة البداية الأساسية للـ backend في مشروع TEGA.
# وظيفته الرئيسية هي:
# تشغيل تطبيق FastAPI
# تحميل متغيرات البيئة
# تفعيل CORS
# إضافة مسارات النظام المختلفة
# توفير endpoints بسيطة لفحص حالة النظام وقاعدة البيانات
##################################################################

# في هذا الجزء قمنا باستيراد المكتبات التي يعتمد عليها الملف:
# os: للوصول إلى متغيرات البيئة
import os
# load_dotenv: لتحميل القيم الموجودة داخل ملف .env
from dotenv import load_dotenv
# FastAPI: لإنشاء تطبيق الباك إند
from fastapi import FastAPI
# CORSMiddleware: للسماح بالتواصل بين الفرونت إند والباك إند من دومينات مختلفة
from fastapi.middleware.cors import CORSMiddleware

# هنا استوردنا أجزاء داخلية من المشروع نفسه:
# get_conn من ملف db، وهي الدالة المسؤولة عن إنشاء اتصال مع قاعدة البيانات
from db import get_conn
# auth_router من ملف auth_routes، وهو الراوتر الخاص بالمصادقة مثل التسجيل والدخول والتحقق من الإيميل
from auth_routes import router as auth_router

load_dotenv()
# هذا السطر يخلي التطبيق يقرأ متغيرات البيئة من ملف .env.
# ليه؟ 
# لأننا نضع في .env أشياء مهمة مثل:
# رابط الفرونت إند
# بيانات قاعدة البيانات
# مفاتيح الخدمات الخارجية
# إعدادات الإيميل

app = FastAPI(title="TEGA Backend")
# هنا أنشأنا التطبيق الرئيسي للباك إند باستخدام FastAPI.
# ينشئ الكائن app الذي يمثل تطبيق الـ API كله.
#  ليش حطينا ؟title؟
# حتى يظهر اسم النظام بشكل واضح داخل صفحة التوثيق التلقائي مثل /docs.
# هذا السطر هو الأساس الذي يبنى عليه الباك إند كله.

frontend_url = os.getenv("FRONTEND_URL", "http://localhost:5173")
# CORS (to allow frontend requests)
# هنا نحاول أخذ رابط الفرونت إند من متغير البيئة FRONTEND_URL
# أثناء التطوير المحلي يستخدم localhost
# وبعد النشر يستخدم الدومين الحقيقي

allowed_origins = [
    "http://localhost:5173",
    "*",
    "https://tegaapp.com",
    "https://www.tegaapp.com",
    "https://tega-project.vercel.app",
]
# في هذا الجزء حددنا قائمة الـ origins المسموح لها بإرسال طلبات إلى الباك إند.
# ما هي الـ origins هنا؟
# هي روابط الواجهة الأمامية التي نسمح لها بالتواصل مع الباك إند، مثل:
# الدومين الرسمي
# نسخة www
# رابط Vercel 
# هذا يمنع أي موقع خارجي غير مصرح له من الوصول إلى الـ API.

if frontend_url and frontend_url not in allowed_origins:
    allowed_origins.append(frontend_url)
# نا نتحقق من قيمة frontend_url التي جاءت من .env.
# إذا كانت موجودة، ولم تكن مضافة مسبقًا داخل القائمة، نقوم بإضافتها.
# لأنه يجعل الكود مرنًا إذا تغير رابط الفرونت مستقبلاً دون الحاجة إلى تعديل القائمة يدويًا كل مرة.


app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],  #
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
    expose_headers=["Content-Disposition"],  
)
# يفعّل CORS داخل التطبيق.
# وشهيCORS؟
# يسمح للفرونت إند والباك إند بالتواصل عندما يكونان على روابط مختلفة.
# allow_origins=allowed_origins
# يسمح فقط للدومينات المحددة بالاتصال
# allow_credentials=True
# يسمح بتمرير بيانات الجلسة أو معلومات الاعتماد عند الحاجة
# allow_methods=["*"]
# يسمح بجميع أنواع الطلبات مثل:
# GET
# POST
# DELETE
# PUT
# allow_headers=["*"]
# يسمح بجميع أنواع الـ headers
#-------------------------------
# هذا الجزء هو الذي حل مشكلة الربط بين:
# Vercel
# Render
# والدومين الجديد tegaapp.com


# Health check
@app.get("/health")
def health():
    return {"status": "ok"}
# هذا endpoint بسيط جدًا يُستخدم للتأكد أن السيرفر شغال.
# ماذا يرجع؟
# يرجع JSON بالشكل:
# {"status": "ok"}
# يفيد في:
# اختبار أن الباك إند يعمل
# استخدامه كفحص سريع للصحة العامة للنظام
# التأكد من أن النشر ناجح


# DB check
@app.get("/db-health")
def db_health():
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("SELECT 1;")
    cur.close()
    conn.close()
    return {"db": "ok"}
# هذا endpoint يستخدم للتأكد أن قاعدة البيانات تعمل ويمكن الاتصال بها.
# يفتح اتصالًا بقاعدة البيانات
# هذا مفيد جدًا في مرحلة التطوير والنشر، خصوصًا أثناء ربط الباك إند بقاعدة بيانات Render.


# auth
app.include_router(auth_router)
# هذا مفيد جدًا في مرحلة التطوير والنشر، خصوصًا أثناء ربط الباك إند بقاعدة بيانات Render.
# هنا قمنا بإضافة الراوتر المسؤول عن المصادقة داخل التطبيق.

# guest
from guest_routes import router as guest_router
app.include_router(guest_router)
# في هذا الجزء استوردنا راوتر خاص الضيف ثم أضفناه إلى التطبيق.

# chat/history
from chat_routes import router as chat_router
app.include_router(chat_router)
# في هذا الجزء استوردنا راوتر خاص بوضع الضيف، ثم أضفناه إلى التطبيق.
# هذا الجزء هو المسؤول عن ربط الشات بقاعدة البيانات