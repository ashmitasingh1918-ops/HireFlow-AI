
from database.db import get_connection


def create_evaluation(
    candidate_id,
    job_id,
    match_score,
    evaluation_report
):
    connection = get_connection()
    cursor = connection.cursor()

    try:
        # Check for an existing evaluation
        cursor.execute("""
            SELECT id FROM evaluations
            WHERE candidate_id = ? AND job_id = ?
            ORDER BY id DESC
            LIMIT 1
        """, (candidate_id, job_id))

        existing = cursor.fetchone()

        if existing:
            evaluation_id = existing["id"]

            cursor.execute("""
                UPDATE evaluations
                SET match_score = ?,
                    evaluation_report = ?,
                    created_at = CURRENT_TIMESTAMP
                WHERE id = ?
            """, (
                match_score,
                evaluation_report,
                evaluation_id
            ))

            message = "Existing evaluation updated successfully."

        else:
            cursor.execute("""
                INSERT INTO evaluations (
                    candidate_id,
                    job_id,
                    match_score,
                    evaluation_report
                )
                VALUES (?, ?, ?, ?)
            """, (
                candidate_id,
                job_id,
                match_score,
                evaluation_report
            ))

            evaluation_id = cursor.lastrowid
            message = "Candidate evaluation saved successfully."

        connection.commit()

        return {
            "success": True,
            "evaluation_id": evaluation_id,
            "message": message
        }

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()


def get_evaluation_by_id(evaluation_id):
    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute(
        "SELECT * FROM evaluations WHERE id = ?",
        (evaluation_id,)
    )

    evaluation = cursor.fetchone()
    connection.close()

    return dict(evaluation) if evaluation else None


def get_all_evaluations():
    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute(
        "SELECT * FROM evaluations ORDER BY id DESC"
    )

    evaluations = [
        dict(row) for row in cursor.fetchall()
    ]

    connection.close()

    return evaluations
