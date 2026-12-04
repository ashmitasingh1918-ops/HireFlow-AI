
from database.db import get_connection


def create_email_draft(candidate_id, subject, body):
    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        INSERT INTO email_drafts (
            candidate_id,
            subject,
            body
        )
        VALUES (?, ?, ?)
    """, (candidate_id, subject, body))

    draft_id = cursor.lastrowid

    connection.commit()
    connection.close()

    return {
        "success": True,
        "draft_id": draft_id,
        "message": "Email draft saved successfully."
    }


def get_all_email_drafts():
    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        SELECT * FROM email_drafts
        ORDER BY id DESC
    """)

    drafts = [dict(row) for row in cursor.fetchall()]
    connection.close()

    return drafts


def get_email_draft_by_id(draft_id):
    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute(
        "SELECT * FROM email_drafts WHERE id = ?",
        (draft_id,)
    )

    draft = cursor.fetchone()
    connection.close()

    return dict(draft) if draft else None


def get_candidate_email_drafts(candidate_id):
    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        SELECT * FROM email_drafts
        WHERE candidate_id = ?
        ORDER BY id DESC
    """, (candidate_id,))

    drafts = [dict(row) for row in cursor.fetchall()]
    connection.close()

    return drafts
