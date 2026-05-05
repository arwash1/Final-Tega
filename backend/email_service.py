# هذا الملف مسؤول عن إرسال رسائل البريد الإلكتروني داخل المشروع.
# وظيفته الأساسية تشمل:
# •	إرسال رسالة التحقق من البريد الإلكتروني
# •	إرسال رابط إعادة تعيين كلمة المرور
# •	إرسال إشعار نجاح تغيير كلمة المرور
# لأن المشروع يعتمد على البريد الإلكتروني في أكثر من خطوة مهمة، مثل:
# •	تفعيل الحساب بعد التسجيل
# •	استرجاع كلمة المرور
# •	إشعار المستخدم إذا تغيّرت كلمة مروره
# وفي البداية كنا نحاول الإرسال باستخدام SMTP، لكن بعد النشر على Render Free ظهرت مشكلة لأن SMTP كان محظورًا.
# لذلك انتقلنا إلى Resend API لأنه يعتمد على HTTPS requests بدل منافذ SMTP.

import os
# •	os: للوصول إلى متغيرات البيئة مثل:
# RESEND_API_KEY
# SMTP_FROM
# FRONTEND_URL

from urllib.parse import urlencode
# urlencode: لاستخدامه عند بناء روابط تحتوي على token
import requests
# requests: لإرسال طلب HTTP إلى خدمة Resend

def _send_html_email(to_email: str, subject: str, html: str) -> bool:
  #  هذه دالة داخلية وأساسية، وكل دوال الإرسال الأخرى تعتمد عليها. 
#   وش بتستقبل؟
# •	to_email: البريد المستلم
# •	subject: عنوان الرسالة
# •	html: محتوى الرسالة بصيغة HTML
# الفائدة
# بدل تكرار كود الإرسال في كل مرة، جمعنا منطق الإرسال الكامل في دالة واحدة.

    resend_api_key = os.getenv("RESEND_API_KEY")
    from_addr = os.getenv("SMTP_FROM", "TEGA <onboarding@resend.dev>")
# هنا نقرأ متغيرين مهمين من البيئة:
# •	RESEND_API_KEY: المفتاح السري الذي يسمح للنظام باستخدام خدمة Resend
# •	SMTP_FROM: عنوان البريد الذي ستظهر الرسالة وكأنها صادرة منه
# اسم المتغير SMTP_FROM مع أننا لم نعد نستخدم SMTP؟
# عشان تبقى الاستفاده من نفس البنية القديمة للإعدادات

    if not resend_api_key:
        return False
# إذا لم يوجد مفتاح Resend، لا يمكن إرسال أي رسالة، لذلك ترجع الدالة False.
    payload = {
        "from": from_addr,
        "to": [to_email],
        "subject": subject,
        "html": html,
    }
# هنا قمنا ببناء البيانات التي سنرسلها إلى Resend.

    response = requests.post(
        "https://api.resend.com/emails",
        headers={
            "Authorization": f"Bearer {resend_api_key}",
            "Content-Type": "application/json",
        },
        json=payload,
        timeout=30,
    )
# هنا نرسل طلب POST إلى Resend API.
#بنرسل 
# 	الرابط الخاص بإرسال الإيميلات
# 	الـ headers:
# 	Authorization: يحتوي على المفتاح السري
# 	Content-Type: لأننا نرسل JSON
# 	الـ payload بصيغة JSON
# 	timeout=30: حتى لا يبقى الطلب معلقًا مدة طويلة

    if not response.ok:
        raise Exception(f"Resend error {response.status_code}: {response.text}")

    return True
# عد إرسال الطلب، نتحقق هل كان ناجحًا أم لا

def send_email_verification_email(to_email: str, user_name: str, token: str) -> bool:
    # هذه الدالة مسؤولة عن إرسال إيميل التحقق بعد تسجيل المستخدم.
    # تربط بين عملية التسجيل وعملية تفعيل الحساب.

    frontend_url = os.getenv("FRONTEND_URL", "http://localhost:5173")
    verify_link = f"{frontend_url}/verify-email?{urlencode({'token': token})}"
  # هنا نقرأ رابط الواجهة الأمامية من البيئة، ثم نبني رابط التفعيل.

    html = f"""
    <html>
      <body style="font-family: Arial, sans-serif; background:#ffffff; padding:24px; text-align:center;">
        <h2>Verify Your Email ✨</h2>
        <p>
          Hi <b>{user_name}</b>,<br/>
          Please verify your email to activate your TEGA account.
        </p>
        <p style="margin:24px 0;">
          <a href="{verify_link}"
             style="display:inline-block; padding:12px 18px; background:#0b1a3a; color:#ffffff;
                    text-decoration:none; border-radius:10px; font-weight:bold;">
            Verify Email
          </a>
        </p>
        <p style="font-size:13px; color:#666;">
          If you did not create this account, please ignore this email.
        </p>
      </body>
    </html>
    """
    #هنا أنشأنا محتوى الإيميل نفسه بصيغة HTML.
    return _send_html_email(to_email, "TEGA - Verify Your Email", html)
  # بعد تجهيز الرسالة، نرسلها باستخدام الدالة الأساسية _send_html_email.

def send_password_reset_email(to_email: str, user_name: str, token: str) -> bool:
    # هذه الدالة مسؤولة عن إرسال رابط إعادة تعيين كلمة المرور.
    frontend_url = os.getenv("FRONTEND_URL", "http://localhost:5173")
    reset_link = f"{frontend_url}/reset-password?{urlencode({'token': token})}"
    # هنا نبني الرابط الذي سيقود المستخدم إلى صفحة إعادة تعيين كلمة المرور.

    html = f"""
    <html>
      <body style="font-family: Arial, sans-serif; background:#ffffff; padding:24px; text-align:center;">
        <h2>Reset Your Password 🔐</h2>
        <p>
          Hi <b>{user_name}</b>,<br/>
          Click the button below to reset your password.
        </p>
        <p style="margin:24px 0;">
          <a href="{reset_link}"
             style="display:inline-block; padding:12px 18px; background:#0b1a3a; color:#ffffff;
                    text-decoration:none; border-radius:10px; font-weight:bold;">
            Reset Password
          </a>
        </p>
        <p style="font-size:13px; color:#666;">
          If you did not request this, please ignore this email.
        </p>
      </body>
    </html>
    """
    # هذا هو محتوى إيميل إعادة التعيين.

    return _send_html_email(to_email, "TEGA - Password Reset Link", html)


def send_password_changed_email(to_email: str, user_name: str) -> bool:
    # هذه الدالة مسؤولة عن إرسال إشعار إلى المستخدم بعد نجاح تغيير كلمة المرور.
    html = f"""
    <html>
      <body style="font-family: Arial, sans-serif; background:#ffffff; padding:24px; text-align:center;">
        <h2>Password Changed Successfully ✅</h2>
        <p>
          Hi <b>{user_name}</b>,<br/>
          Your TEGA password has been changed successfully.
        </p>
        <p style="font-size:13px; color:#666;">
          If this wasn’t you, please contact support immediately.
        </p>
      </body>
    </html>
    """
    return _send_html_email(to_email, "TEGA - Password Changed", html)
    # نرسل رسالة الإشعار باستخدام نفس الدالة العامة.