# هذا الملف مسؤول عن نظام المحادثات والهيستوري داخل المشروع.
# وظيفته الأساسية تشمل:
# إنشاء محادثة جديدة
# جلب قائمة المحادثات السابقة للمستخدم
# جلب الرسائل داخل محادثة معينة
# إضافة رسالة جديدة إلى محادثة
# حذف محادثة كاملة
#هذا الملف هو المسؤول عن إدارة الشات وحفظه داخل قاعدة البيانات بدل أن يكون مؤقتًا داخل الواجهة فقط.

from fastapi import APIRouter, HTTPException, Form, File
# HTTPException: لإرجاع أخطاء واضحة عند حدوث مشكلة
# APIRouter: لإنشاء مجموعة Routes خاصة بالشات
from db import get_conn
# get_conn: لإنشاء اتصال بقاعدة البيانات
from models import CreateConversationRequest, AddMessageRequest
from input.detector import detect_input
from input.normalize import normalize_input
from processing.pipeline import process_text
import json
from input.csv_handler import process_csv_and_return
from fastapi.responses import StreamingResponse
from io import BytesIO

# CreateConversationRequest و AddMessageRequest: النماذج التي تحدد شكل البيانات القادمة من الفرونت

router = APIRouter(prefix="/chat", tags=["chat"])
# هنا أنشأنا Router خاص بجميع العمليات المتعلقة بالمحادثات.
# prefix="/chat"
# يعني كل المسارات داخل هذا الملف ستبدأ بـ /chat
# tags=["chat"]
# حتى تظهر هذه المسارات تحت قسم chat في Swagger docs

def _make_title(text: str, max_len: int = 60) -> str:
    # Create a short title from the first user message
    t = " ".join(text.strip().split())
    if len(t) <= max_len:
        return t
    return t[:max_len].rstrip() + "..."
# هذه دالة داخلية تستخدم لاستخراج عنوان مختصر للمحادثة من أول رسالة يرسلها المستخدم.
# 1.	تنظف النص من الفراغات الزائدة
# 2.	إذا كان طوله أقل من الحد المطلوب، ترجعه كما هو
# 3.	إذا كان طويلًا، تقصه إلى 60 حرفًا ثم تضيف ...
#  نريد في الـ history عنوانًا مختصرًا وواضحًا لكل محادثة بدل عرض الرسالة كاملة


@router.post("/conversations")
def create_conversation(req: CreateConversationRequest):
# هذه الدالة مسؤولة عن إنشاء محادثة جديدة للمستخدم.
# كل مرة يبدأ المستخدم Chat جديد، يتم إنشاء سجل جديد داخل جدول conversations.

    title = req.title.strip() if req.title and req.title.strip() else "New chat"
# هنا نحدد عنوان المحادثة الجديدة.
# •	إذا أرسل الفرونت عنوانًا موجودًا وغير فارغ، نستخدمه
# •	وإذا لم يوجد عنوان، نعطي المحادثة عنوانًا افتراضيًا:
# "New chat"

    conn = get_conn()
    cur = conn.cursor()
    # هنا نفتح اتصالًا بقاعدة البيانات وننشئ cursor لتنفيذ أوامر SQL
    
    try:
        cur.execute(
            """
            INSERT INTO conversations (user_id, title)
            VALUES (%s, %s)
            RETURNING conversation_id, created_at;
            """,
            (req.user_id, title),
        )
        row = cur.fetchone()
        conn.commit()
# هنا يتم حفظ المحادثة الجديدة داخل جدول conversations
# هذا ينشئ المحادثة رسميًا داخل قاعدة البيانات ويعيد بياناتها مباشرة.

        return {"ok": True, "conversation_id": row[0], "title": title, "created_at": str(row[1])}
    # الواجهة تستخدم هذه البيانات لتحديث الـ history أو الاستمرار في نفس المحادثة.

    except Exception as e:
        conn.rollback()
        raise HTTPException(status_code=500, detail=f"DB error: {str(e)}")
    finally:
        cur.close()
        conn.close()
# إذا صار خطأ أثناء إدخال المحادثة:
# •	نلغي التغييرات
# •	نرجع خطأ مناسب
# وفي النهاية نغلق الاتصال مهما كانت النتيجة.
# يحافظ على سلامة قاعدة البيانات ويمنع بقاء اتصالات مفتوحة.


@router.get("/conversations")
def list_conversations(user_id: int):
 #هذه الدالة تستخدم لجلب جميع المحادثات الخاصة بمستخدم معين.
    conn = get_conn()
    cur = conn.cursor()
    try:
        cur.execute(
            """
            SELECT conversation_id, title, created_at
            FROM conversations
            WHERE user_id=%s
            ORDER BY created_at DESC;
            """,
            (user_id,),
        )
        rows = cur.fetchall()
# هنا نبحث في جدول conversations عن جميع المحادثات المرتبطة بالمستخدم.

        items = []
        for cid, title, created_at in rows:
            items.append({"conversation_id": cid, "title": title, "created_at": str(created_at)})
# هنا نحول نتائج قاعدة البيانات إلى قائمة من القواميس JSON-ready.

        return {"ok": True, "items": items}
    # نرجع قائمة المحادثات للواجهة.
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"DB error: {str(e)}")
    finally:
        cur.close()
        conn.close()


@router.get("/conversations/{conversation_id}/messages")
def get_messages(conversation_id: int):
# هذه الدالة مسؤولة عن جلب جميع الرسائل داخل محادثة محددة.
# عند الضغط على عنصر في الهيستوري، تستخدم الواجهة هذا endpoint لتحميل الرسائل الخاصة بتلك المحادثة.

    conn = get_conn()
    cur = conn.cursor()
    try:
        cur.execute(
            """
            SELECT message_id, role, content, created_at
            FROM messages
            WHERE conversation_id=%s
            ORDER BY created_at ASC;
            """,
            (conversation_id,),
        )
        rows = cur.fetchall()
# هنا نبحث في جدول messages عن جميع الرسائل التابعة للمحادثة المطلوبة.
#لماذا ASC؟
# حتى تظهر الرسائل من الأقدم إلى الأحدث داخل واجهة المحادثة

        items = []
        for mid, role, content, created_at in rows:
            items.append(
                {"message_id": mid, "role": role, "content": content, "created_at": str(created_at)}
            )
        #  هنا نحول كل رسالة إلى كائن JSON منظم.   
# يصبح من السهل على الفرونت عرض كل رسالة داخل MessageBubble.
       
        return {"ok": True, "conversation_id": conversation_id, "items": items}
# •	رقم المحادثة
# •	قائمة الرسائل
# هذا هو الرد الذي تعتمد عليه صفحة الهوم عندما يريد المستخدم فتح محادثة قديمة

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"DB error: {str(e)}")
    finally:
        cur.close()
        conn.close()


@router.post("/conversations/{conversation_id}/messages")
async def add_message(
    conversation_id: int,
    role: str = Form("user"),
    content: str = Form(""),
    file=File(None)
):
    if not (content.strip() if content else "") and not file:
        raise HTTPException(status_code=400, detail="Text or CSV file is required")

    file_content = None
    original_filename = "translated.csv"

    if file:
        if file.content_type not in ("text/csv", "application/vnd.ms-excel"):
            raise HTTPException(status_code=400, detail="Only CSV files are supported")
        file_bytes = await file.read()
        file_content = file_bytes.decode("utf-8-sig", errors="replace")
        original_filename = file.filename or "translated.csv"

    try:
        input_type = detect_input(text=content, file=file)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

    if input_type == "csv":
        processed_csv = process_csv_and_return(file_bytes)

        conn = get_conn()
        cur = conn.cursor()
        try:
            cur.execute(
                "INSERT INTO messages (conversation_id, role, content) VALUES (%s, %s, %s) RETURNING message_id, created_at;",
                (conversation_id, role, f"Uploaded CSV: {original_filename}"),
            )
            cur.execute(
                "INSERT INTO messages (conversation_id, role, content) VALUES (%s, %s, %s);",
                (conversation_id, "assistant", f"CSV translated successfully: {original_filename}"),
            )
            conn.commit()
        except Exception as e:
            conn.rollback()
        finally:
            cur.close()
            conn.close()

        return StreamingResponse(
            BytesIO(processed_csv),
            media_type="text/csv",
            headers={
                "Content-Disposition": f"attachment; filename=translated_{original_filename}",
                "X-Translation-Type": "csv"
            }
        )

    # ── Normal text flow ──────────────────────────────────────
    try:
        normalized_input = normalize_input(
            input_type=input_type,
            text=content,
            file_content=file_content,
        )
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

    message_content = content if content and content.strip() else normalized_input

    try:
        assistant_response = process_text(normalized_input, conversation_id=conversation_id)
        assistant_response = assistant_response["translation"]
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Processing error: {str(e)}")

    conn = get_conn()
    cur = conn.cursor()
    try:
        cur.execute(
            "SELECT title FROM conversations WHERE conversation_id=%s;",
            (conversation_id,),
        )
        row = cur.fetchone()
        if not row:
            raise HTTPException(status_code=404, detail="Conversation not found")

        current_title = row[0]

        cur.execute(
            "INSERT INTO messages (conversation_id, role, content) VALUES (%s, %s, %s) RETURNING message_id, created_at;",
            (conversation_id, role, message_content),
        )
        msg_row = cur.fetchone()

        cur.execute(
            "INSERT INTO messages (conversation_id, role, content) VALUES (%s, %s, %s);",
            (conversation_id, "assistant", assistant_response),
        )

        if role == "user":
            if current_title and current_title.strip().lower() == "new chat":
                new_title = _make_title(message_content)
                cur.execute(
                    "UPDATE conversations SET title=%s WHERE conversation_id=%s;",
                    (new_title, conversation_id),
                )

        conn.commit()

        return {
            "ok": True,
            "conversation_id": conversation_id,
            "message_id": msg_row[0],
            "created_at": str(msg_row[1]),
            "assistant_response": assistant_response,
        }

    except HTTPException:
        raise
    except Exception as e:
        conn.rollback()
        raise HTTPException(status_code=500, detail=f"DB error: {str(e)}")
    finally:
        cur.close()
        conn.close()

        
@router.delete("/conversations/{conversation_id}")
def delete_conversation(conversation_id: int):
    # Delete a conversation (messages delete via cascade)
    # تمكن المستخدم من إزالة محادثة من الهيستوري.

    conn = get_conn()
    cur = conn.cursor()
    try:
        cur.execute(
            "DELETE FROM conversations WHERE conversation_id=%s RETURNING conversation_id;",
            (conversation_id,),
        )
        row = cur.fetchone()
        conn.commit()
# هنا نحذف المحادثة من جدول conversations.

        if not row:
            raise HTTPException(status_code=404, detail="Conversation not found")
# إذا لم ترجع قاعدة البيانات أي نتيجة، فهذا يعني أن المحادثة غير موجودة أصلًا.

        return {"ok": True, "deleted_conversation_id": row[0]}
    # إذا تم الحذف بنجاح، نرجع رقم المحادثة المحذوفة.
    
    except HTTPException:
        raise
    except Exception as e:
        conn.rollback()
        raise HTTPException(status_code=500, detail=f"DB error: {str(e)}")
    finally:
        cur.close()
        conn.close()