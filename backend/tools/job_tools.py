
from database.db import get_connection


def create_job(
    title,
    department,
    experience_level,
    required_skills,
    job_description
):
    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        INSERT INTO jobs (
            title,
            department,
            experience_level,
            required_skills,
            job_description
        )
        VALUES (?, ?, ?, ?, ?)
    """, (
        title,
        department,
        experience_level,
        required_skills,
        job_description
    ))

    job_id = cursor.lastrowid

    connection.commit()
    connection.close()

    return {
        "success": True,
        "job_id": job_id,
        "message": f"Job '{title}' created successfully."
    }


def get_all_jobs():
    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("SELECT * FROM jobs ORDER BY id DESC")

    jobs = [dict(row) for row in cursor.fetchall()]

    connection.close()

    return jobs

def get_job_by_id(job_id):
    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute(
        "SELECT * FROM jobs WHERE id = ?",
        (job_id,)
    )

    job = cursor.fetchone()

    connection.close()

    return dict(job) if job else None

    if job:
        return dict(job)

    return {
        "success": False,
        "message": f"No job found with ID {job_id}."
    }
