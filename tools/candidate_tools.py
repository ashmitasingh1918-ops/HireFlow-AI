
from database.db import get_connection


def create_candidate(
    name,
    email,
    skills,
    experience,
    resume_filename=None
):
    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        INSERT INTO candidates (
            name,
            email,
            skills,
            experience,
            resume_filename
        )
        VALUES (?, ?, ?, ?, ?)
    """, (
        name,
        email,
        skills,
        experience,
        resume_filename
    ))

    candidate_id = cursor.lastrowid

    connection.commit()
    connection.close()

    return {
        "success": True,
        "candidate_id": candidate_id,
        "message": f"Candidate '{name}' created successfully."
    }


def get_all_candidates():
    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute(
        "SELECT * FROM candidates ORDER BY id DESC"
    )

    candidates = [dict(row) for row in cursor.fetchall()]

    connection.close()

    return candidates


def get_candidate_by_id(candidate_id):
    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute(
        "SELECT * FROM candidates WHERE id = ?",
        (candidate_id,)
    )

    candidate = cursor.fetchone()

    connection.close()

    return dict(candidate) if candidate else None
