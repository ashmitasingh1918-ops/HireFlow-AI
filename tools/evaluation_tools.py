
from database.db import get_connection


def create_evaluation(
    candidate_id,
    job_id,
    match_score,
    evaluation_report
):
    connection = get_connection()
    cursor = connection.cursor()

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

    connection.commit()
    connection.close()

    return {
        "success": True,
        "evaluation_id": evaluation_id,
        "message": "Candidate evaluation saved successfully."
    }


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
