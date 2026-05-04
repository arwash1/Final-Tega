#هذا الملف هو المسؤول عن الدورة الكاملة لحساب المستخدم من لحظة إنشاء الحساب حتى الدخول واسترجاع كلمة المرور.
# APIRouter: لإنشاء مجموعة Routes خاصة بالمصادقة
# HTTPException: لإرجاع أخطاء واضحة عند حدوث مشكلة
from fastapi import APIRouter, HTTPException
#bcrypt: لتشفير كلمات المرور والتحقق منها
from passlib.hash import bcrypt
#datetime, timedelta, timezone: للتعامل مع وقت انتهاء صلاحية التوكنات 
from datetime import datetime, timedelta, timezone
# secrets:لانشاء توكنات عشوائية وامنه للتحقق من الايميل واعادة تعيين كلمة المرور
import secrets
# هذا الجزء يجهز الادوات التي يعتمد عليها النظام في الامان والتحقق

from db import get_conn
# هذا لانشاء اتصال بقاعدة البيانات

from models import (
    RegisterRequest,
    LoginRequest,
    ForgotPasswordRequest,
    ResetPasswordRequest,
    VerifyEmailRequest,
)
# ويحتوي على النماذج التي تحدد شكل البيانات القادمه من الفرونت

from email_service import (
    send_email_verification_email,
    send_password_reset_email,
    send_password_changed_email,
)
# ويحتوي على الدوال المسؤولة عن ارسال الايميلات

router = APIRouter(prefix="/auth", tags=["auth"])
#هنا انشأنا router للمصادقه 
# prefix="/auth" : يعني كل المسارات  داخل هذا الملف ستبدا ب auth
# tags=["auth"] : حتى تظهر هذه المسارات تحت تصنيف auth في swagger docs
# ينظم جميع العمليات المتعلقة بالحسابات في مكان واحد وواضح

def _password_too_long(pw: str) -> bool:
    return len(pw.encode("utf-8")) > 72
# وظيفتها تتاكد من طول كلمة المرور انها ماتتعدى 72 بايت بعد تحويلها الى UTF-8 
# لأن bcrypt له حد فعلي عند التعامل مع طول كلمة المرور، وإذا تجاوزته قد تظهر مشاكل في التحقق.

@router.post("/register")
def register(req: RegisterRequest):
# هذي الداله مسؤوله عن تسجيل مستخدم جديد في النظام 
# بياخذ الاسم والايميل و كلمة المرور عن طريق registerRequest 
# هي البدايه الفعليه لكل لانشاء الحساب 
    email = req.email.lower().strip()
    name = req.name.strip()
# هذا يصير قبل حفظ البيانات لتنظيف المدخلات 
# lower(): يصير الايميل بحروف صغيره
# strip(): لازاله الفراغات الزائده

    if _password_too_long(req.password):
        raise HTTPException(status_code=400, detail="Password is too long (max 72 bytes).")
# هنا نتحقق من ان كلمة المرور ضمن الحد المقبول 
# لو طويل بيطلع خطا فيه توضيح  للخطا

    pw_hash = bcrypt.hash(req.password)
    verify_token = secrets.token_urlsafe(32)
    expires_at = datetime.now(timezone.utc) + timedelta(hours=24)
# تشفير كلمة المرور بـ bcrypt
# إنشاء توكن عشوائي وآمن لتفعيل الإيميل
# تحديد وقت انتهاء صلاحية التوكن بعد 24 ساعة

    conn = get_conn()
    cur = conn.cursor()
# هنا انشأنا اتصالا بقاعدة البيانات ثم انشأنا curser  لتنفيذ اوامر SQL 
# هو المدخل عشان نتعامل مع الجداول داخل postgreSql

    try:
        cur.execute(
            """
            INSERT INTO users (name, email, password_hash, is_verified)
            VALUES (%s, %s, %s, TRUE)
            RETURNING user_id;
            """,
            (name, email, pw_hash),
        )
        user_id = cur.fetchone()[0]
# هنا إضافة المستخدم الجديد إلى جدول users.
# لماذا is_verified = FALSE؟
# لأن الحساب عند التسجيل لا يكون مفعّلًا مباشرة، بل يحتاج إلى التحقق من البريد الإلكتروني.
# لماذا RETURNING user_id؟
# حتى نحصل مباشرة على user_id الجديد ونستخدمه لاحقًا.
# هذه الخطوة تنشئ الحساب فعليًا داخل قاعدة البيانات.

        # cur.execute(
        #     """
        #     INSERT INTO email_verification_tokens (user_id, token, expires_at, used)
        #     VALUES (%s, %s, %s, TRUE);
        #     """,
        #     (user_id, verify_token, expires_at),
        # )
# بعد إنشاء الحساب، نحفظ توكن التفعيل داخل جدول خاص    
# ماذا نخزن؟ user_id التوكن حالة الاستخدام
# هذا يسمح للنظام بالتحقق من الرابط عندما يضغط المستخدم على رسالة التفعيل.

        conn.commit()
# هذا السطر يحفظ كل التعديلات السابقة داخل قاعدة البيانات بشكل نهائي
    
    except Exception as e:
        conn.rollback()
        msg = str(e).lower()
        if "duplicate key" in msg or "unique" in msg or "already exists" in msg:
            raise HTTPException(status_code=409, detail="Email already exists")
        raise HTTPException(status_code=500, detail=f"DB error: {str(e)}")
# هذا الجزء يعالج الأخطاء التي قد تحصل أثناء الحفظ.
# وش يسوي ؟
# يلغي العملية إذا صار خطأ
# إذا كان الخطأ بسبب تكرار الإيميل، يرجع 409
# وإذا كان أي خطأ آخر، يرجع 500
# ليه مهم؟
# يعطي رسائل واضحة للمستخدم ويحافظ على سلامة البيانات.

    finally:
        cur.close()
        conn.close()
# في النهاية نغلق الـ cursor والاتصال بقاعدة البيانات مهما كانت النتيجة.
# هذا يمنع تسرب الاتصالات ويحافظ على كفاءة النظام.

    email_sent = False
    # try:
    #     email_sent = send_email_verification_email(email, name, verify_token)
    #     print("EMAIL SENT RESULT:", email_sent)
    # except Exception as e:
    #     print("EMAIL SEND ERROR:", str(e))
    #     email_sent = False
# بعد إنشاء الحساب، نحاول إرسال رسالة التفعيل إلى البريد الإلكتروني.
# ليه استخدمنا try/except؟
# حتى لو فشل الإيميل، لا ينهار التسجيل نفسه.
# يسمح للنظام بإرسال رابط التفعيل، ويعطي مخرجات مفيدة أثناء اختبار المشروع
    
    return {
        "ok": True,
        "user_id": user_id,
        "email_sent": email_sent,
        "message": "Account created. Please verify your email before logging in.",
    }
# في النهاية يرجع النظام ردًا يحتوي على:
# نجاح العملية
# رقم المستخدم
# هل تم إرسال الإيميل أم لا
# رسالة واضحة للمستخدم
# هذا الرد تستخدمه الواجهة لإظهار حالة التسجيل للمستخدم.

@router.post("/verify-email")
def verify_email(req: VerifyEmailRequest):
    # هذي الداله عشان لما يضغط المستخدم على الرابط التفعيل في الايميل يعني هي المسؤوله عن تفعيل الحساب بشكل اساسي
    token = req.token.strip()
    # هنا نشيل الفراغات لو ارسل الستخدم طلب التفعيل ينظفه عشان نتاكد من ان القيمة المستخدمه في البحث صحيحه

    conn = get_conn()
    cur = conn.cursor()
# هنا انشأنا اتصالا بقاعدة البيانات ثم انشأنا curser  لتنفيذ اوامر SQL 
# هو المدخل عشان نتعامل مع الجداول داخل postgreSql

    try:
        cur.execute(
            """
            SELECT verify_id, user_id, expires_at, used
            FROM email_verification_tokens
            WHERE token=%s;
            """,
            (token,),
        )
        row = cur.fetchone()
#نبحث عن التوكن داخل جدول email_verification_tokens.

        if not row:
            raise HTTPException(status_code=400, detail="Invalid verification token")
# إذا لم نجد التوكن، نرجع خطأ بأن الرابط غير صالح.

        verify_id, user_id, expires_at, used = row
# هنا قمنا باستخراج البيانات المهمة من النتيجة.
# نستخدمها في التحقق من صلاحية الرابط وتفعيل الحساب.

        if used:
            return {"ok": True, "message": "Your email is already verified. You can log in now."}
# إذا كان التوكن مستخدمًا من قبل، لا نرجع خطأ، بل نرجع رسالة واضحة أن الحساب مفعل مسبقًا.

        if expires_at < datetime.utcnow():
            raise HTTPException(status_code=400, detail="Verification token expired")

# هنا نتحقق هل الوقت الحالي تجاوز وقت انتهاء التوكن.
# وبكذا يمنع استخدام روابط تفعيل قديمة بعد انتهاء صلاحيتها.

        cur.execute(
            "UPDATE users SET is_verified=TRUE WHERE user_id=%s;",
            (user_id,),
        )
        cur.execute(
            "UPDATE email_verification_tokens SET used=TRUE WHERE verify_id=%s;",
            (verify_id,),
        )
        conn.commit()
# فعّل المستخدم في جدول users
# ونعلم التوكن بأنه مستخدم
# هذا هو الجزء الذي ينقل الحساب من غير مفعل إلى مفعل
    
    except HTTPException:
        raise
    except Exception as e:
        conn.rollback()
        raise HTTPException(status_code=500, detail=f"DB error: {str(e)}")

    finally:
        cur.close()
        conn.close()

    return {"ok": True, "message": "Email verified successfully"}
# إذا نجح كل شيء، نرجع رسالة نجاح.

@router.post("/login")
def login(req: LoginRequest):
    # هذي مسؤوله عن تسجيل الدخول بحيث انها تتحقق من الايميل وكلمة المرور وحالة التفعيل

    email = req.email.lower().strip()
    if _password_too_long(req.password):
        raise HTTPException(status_code=400, detail="Password is too long (max 72 bytes).")
#إذا نجح كل شيء، نرجع رسالة نجاح.

    conn = get_conn()
    cur = conn.cursor()

    try:
        cur.execute(
            """
            SELECT user_id, name, password_hash, is_verified
            FROM users
            WHERE email=%s;
            """,
            (email,),
        )
        row = cur.fetchone()
# نبحث عن المستخدم  بواسطة الايميل داخل جدول users

        if not row:
            raise HTTPException(status_code=401, detail="Invalid email or password")
# إذا لم يوجد مستخدم بهذا الإيميل، نرجع رسالة خطأ عامة.

        user_id, name, pw_hash, is_verified = row

        if not bcrypt.verify(req.password, pw_hash):
            raise HTTPException(status_code=401, detail="Invalid email or password")
# هنا نقارن كلمة المرور المخزنه مع الهاش المخزن

        if not is_verified:
            raise HTTPException(status_code=403, detail="Please verify your email before logging in")
# هنا حتى لو كان بيانات حسابه صح يمنعه من الدخول لين يفعله

        return {"ok": True, "user_id": user_id, "name": name, "email": email}
# إذا نجحت كل الشروط، نرجع بيانات المستخدم الأساسية.

    finally:
        cur.close()
        conn.close()


@router.post("/forgot-password")
def forgot_password(req: ForgotPasswordRequest):
    email = req.email.lower().strip()
# هذي الداله تستعمل لما يطلب اعادة تعيين كلمة المرور 
    conn = get_conn()
    cur = conn.cursor()

    try:
        cur.execute("SELECT user_id, name FROM users WHERE email=%s;", (email,))
        row = cur.fetchone()
# نبحث عن الايميل داخل جدول users

        if not row:
            return {"ok": True, "message": "If the email exists, a reset link was sent."}
# حتى لو الايميل مو موجود نرسل نفس الرساله

        user_id, name = row

        token = secrets.token_urlsafe(32)
        expires_at = datetime.now(timezone.utc) + timedelta(minutes=15)
# هنا ننشئ توكن امن ونحدد له مدة صلاحية 15 دقيقه

        cur.execute(
            """
            INSERT INTO password_reset_tokens (user_id, token, expires_at, used)
            VALUES (%s, %s, %s, FALSE);
            """,
            (user_id, token, expires_at),
        )
        conn.commit()
# هنا بينحفظ التوكن في قاعدة البيانات
# عشان نقدر نتحقق منه لما نفتح رابط اعادة التعيين

    except Exception as e:
        conn.rollback()
        raise HTTPException(status_code=500, detail=f"DB error: {str(e)}")

    finally:
        cur.close()
        conn.close()

    email_sent = False
    try:
        email_sent = send_password_reset_email(email, name, token)
    except Exception:
        email_sent = False
# بعد حفظ التوكن بنحاول ارسال رساله اعادة تعيين 
    return {
        "ok": True,
        "email_sent": email_sent,
        "message": "If the email exists, a reset link was sent.",
    }
# هنا يرجع النظام نتيجة توضح نجاح الطلب دون كشف تفاصيل اضافيه

@router.post("/reset-password")
def reset_password(req: ResetPasswordRequest):
    # هذي الداله هي المرحله الاخيره في استرجاع كلمة المرور

    token = req.token.strip()

    if req.new_password != req.confirm_password:
        raise HTTPException(status_code=400, detail="Passwords do not match")
# التحقق من تطابق الباسورد الجديده وتاكيدها
    if _password_too_long(req.new_password):
        raise HTTPException(status_code=400, detail="Password is too long (max 72 bytes).")
# تتاكد انها نفس الحد المطلوب 
    conn = get_conn()
    cur = conn.cursor()

    try:
        cur.execute(
            """
            SELECT reset_id, user_id, expires_at, used
            FROM password_reset_tokens
            WHERE token=%s;
            """,
            (token,),
        )
        row = cur.fetchone()
# هنا نبحث عن التوكن حق اعادة التعيين داخل جدول password_reset_tokens
# بحيث يتحدد اذا الرابط صالح او لا

        if not row:
            raise HTTPException(status_code=400, detail="Invalid reset token")

        reset_id, user_id, expires_at, used = row

        if used:
            raise HTTPException(status_code=400, detail="This reset token is already used")

        if expires_at < datetime.now(timezone.utc):
            raise HTTPException(status_code=400, detail="Reset token expired")
# التاكد من صلاحية التوكن 

        new_hash = bcrypt.hash(req.new_password)

        cur.execute("UPDATE users SET password_hash=%s WHERE user_id=%s;", (new_hash, user_id))
        cur.execute("UPDATE password_reset_tokens SET used=TRUE WHERE reset_id=%s;", (reset_id,))
        conn.commit()
# هنا تتشفر كلمة المرور الجديده وتحديثها 

        cur.execute("SELECT email, name FROM users WHERE user_id=%s;", (user_id,))
        u = cur.fetchone()
# نسترجع الايميل والاسم حتى نستخدمها في رسالة التاكيد
# عشان نرسل للمستخدم اشعار ان كلمة المرور تغيرت

    except HTTPException:
        raise
    except Exception as e:
        conn.rollback()
        raise HTTPException(status_code=500, detail=f"DB error: {str(e)}")
    finally:
        cur.close()
        conn.close()

    if u:
        user_email, user_name = u
        try:
            send_password_changed_email(user_email, user_name)
        except Exception:
            pass
# اذا البيانات صحيحه وتم العثور على بيانات المستخدم بينرسل ايميل يخبره ان كلمة المرور تغيرت

    return {"ok": True, "message": "Password reset successfully"}
# هنا نرجع رسالة تاكيد على اكتمال العمليه