from fastapi import APIRouter, HTTPException, Form, File
import os
import secrets

from db import get_conn
from input.detector import detect_input
from input.normalize import normalize_input
from processing.pipeline import process_text

router = APIRouter(prefix="/guest", tags=["guest"])


def _guest_limit() -> int:
    try:
        return int(os.getenv("GUEST_LIMIT", "5"))
    except Exception:
        return 5


def _create_guest(cur):
    token = secrets.token_urlsafe(24)
    cur.execute(
        """
        INSERT INTO guest_usage (guest_token, usage_count, last_used_at)
        VALUES (%s, 0, NOW())
        RETURNING guest_id, guest_token, usage_count;
        """,
        (token,),
    )
    return cur.fetchone()


@router.post("/start")
def start_guest():
    """
    Create guest token (one-time per guest session).
    Frontend stores this token in localStorage.
    """
    conn = get_conn()
    cur = conn.cursor()
    try:
        guest_id, guest_token, usage_count = _create_guest(cur)
        conn.commit()
        return {
            "ok": True,
            "guest_token": guest_token,
            "usage_count": usage_count,
            "limit": _guest_limit(),
        }
    except Exception as e:
        conn.rollback()
        raise HTTPException(status_code=500, detail=f"DB error: {str(e)}")
    finally:
        cur.close()
        conn.close()


@router.post("/use")
def use_guest(guest_token: str):
    """
    Increment guest usage by 1.
    Call this endpoint whenever guest sends a message / request.
    """
    limit = _guest_limit()

    conn = get_conn()
    cur = conn.cursor()
    try:
        cur.execute(
            "SELECT guest_id, usage_count FROM guest_usage WHERE guest_token=%s;",
            (guest_token,),
        )
        row = cur.fetchone()

        if not row:
            raise HTTPException(status_code=400, detail="Invalid guest token")

        guest_id, usage_count = row

        if usage_count >= limit:
            return {
                "ok": False,
                "limit_reached": True,
                "usage_count": usage_count,
                "limit": limit,
            }

        new_count = usage_count + 1

        cur.execute(
            """
            UPDATE guest_usage
            SET usage_count=%s, last_used_at=NOW()
            WHERE guest_id=%s;
            """,
            (new_count, guest_id),
        )
        conn.commit()

        return {
            "ok": True,
            "limit_reached": False,
            "usage_count": new_count,
            "limit": limit,
        }

    except HTTPException:
        raise
    except Exception as e:
        conn.rollback()
        raise HTTPException(status_code=500, detail=f"DB error: {str(e)}")
    finally:
        cur.close()
        conn.close()


@router.post("/message")
async def guest_message(
    guest_token: str = Form(""),
    content: str = Form(""),
    file=File(None),
):
    """
    Process a guest message without redirecting to login.
    A guest is allowed up to GUEST_LIMIT successful messages.
    """
    limit = _guest_limit()

    if file:
        raise HTTPException(
            status_code=400,
            detail="Guest mode supports text messages only. Please log in to translate files.",
        )

    if not content or not content.strip():
        raise HTTPException(status_code=400, detail="Text is required")

    conn = get_conn()
    cur = conn.cursor()
    try:
        token = guest_token.strip()

        if token:
            cur.execute(
                "SELECT guest_id, guest_token, usage_count FROM guest_usage WHERE guest_token=%s;",
                (token,),
            )
            row = cur.fetchone()
        else:
            row = None

        if not row:
            row = _create_guest(cur)

        guest_id, token, usage_count = row

        if usage_count >= limit:
            conn.commit()
            return {
                "ok": False,
                "limit_reached": True,
                "guest_token": token,
                "usage_count": usage_count,
                "limit": limit,
            }

        try:
            input_type = detect_input(text=content, file=None)

            normalized_input = normalize_input(
                input_type=input_type,
                text=content,
                file_content=None,
            )

            assistant_response = process_text(
                normalized_input,
                conversation_id=f"guest:{guest_id}",
            )["translation"]

        except ValueError as e:
            raise HTTPException(status_code=400, detail=str(e))
        except HTTPException:
            raise
        except Exception as e:
            raise HTTPException(status_code=500, detail=f"Processing error: {str(e)}")

        new_count = usage_count + 1

        cur.execute(
            """
            UPDATE guest_usage
            SET usage_count=%s, last_used_at=NOW()
            WHERE guest_id=%s;
            """,
            (new_count, guest_id),
        )
        conn.commit()

        return {
            "ok": True,
            "limit_reached": False,
            "guest_token": token,
            "usage_count": new_count,
            "limit": limit,
            "assistant_response": assistant_response,
        }

    except HTTPException:
        conn.rollback()
        raise
    except Exception as e:
        conn.rollback()
        raise HTTPException(status_code=500, detail=f"DB error: {str(e)}")
    finally:
        cur.close()
        conn.close()