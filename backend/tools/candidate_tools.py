
import json

from database.db import get_connection


def to_database_value(value):
    """Ensure SQLite receives a supported value."""
    if value is None:
        return None

    if isinstance(value, str):
        return value.strip()

    if isinstance(value, (int, float)):
        return value

    if isinstance(value, list):
        return ", ".join(
            str(item).strip()
            for item in value
            if item is not None
        )

    if isinstance(value, dict):
        return json.dumps(value, ensure_ascii=False)

    return str(value)


def create_candidate(
    name,
    email,
    skills,
    experience,
    resume_filename=None,
    phone=None,
    education=None,
    projects=None,
    certifications=None,
    qualifications=None,
    primary_domain=None,
    experience_level=None,
    profile_completeness=None
):
    connection = get_connection()

    try:
        cursor = connection.cursor()

        values = (
            name,
            email,
            skills,
            experience,
            resume_filename,
            phone,
            education,
            projects,
            certifications,
            qualifications,
            primary_domain,
            experience_level,
            profile_completeness
        )

        values = tuple(
            to_database_value(value)
            for value in values
        )

        cursor.execute("""
            INSERT INTO candidates (
                name,
                email,
                skills,
                experience,
                resume_filename,
                phone,
                education,
                projects,
                certifications,
                qualifications,
                primary_domain,
                experience_level,
                profile_completeness
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, values)

        candidate_id = cursor.lastrowid
        connection.commit()

        return {
            "success": True,
            "candidate_id": candidate_id,
            "message": f"Candidate '{name}' created successfully."
        }

    finally:
        connection.close()


def get_all_candidates():
    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute(
            "SELECT * FROM candidates ORDER BY id DESC"
        )

        return [dict(row) for row in cursor.fetchall()]

    finally:
        connection.close()


def get_candidate_by_id(candidate_id):
    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute(
            "SELECT * FROM candidates WHERE id = ?",
            (candidate_id,)
        )

        candidate = cursor.fetchone()

        return dict(candidate) if candidate else None

    finally:
        connection.close()


def get_candidate_by_email(email):
    if not email or not str(email).strip():
        return None

    normalized_email = str(email).strip().lower()
    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute(
            "SELECT * FROM candidates WHERE LOWER(TRIM(email)) = ?",
            (normalized_email,)
        )

        candidate = cursor.fetchone()

        return dict(candidate) if candidate else None

    finally:
        connection.close()


def update_candidate_by_email(
    email,
    name,
    skills,
    experience,
    resume_filename=None,
    phone=None,
    education=None,
    projects=None,
    certifications=None,
    qualifications=None,
    primary_domain=None,
    experience_level=None,
    profile_completeness=None
):
    if not email or not str(email).strip():
        return {
            "success": False,
            "message": "Email is required to update candidate."
        }

    normalized_email = str(email).strip().lower()
    connection = get_connection()

    try:
        cursor = connection.cursor()

        values = (
            name,
            skills,
            experience,
            resume_filename,
            phone,
            education,
            projects,
            certifications,
            qualifications,
            primary_domain,
            experience_level,
            profile_completeness
        )

        values = tuple(
            to_database_value(value)
            for value in values
        )

        cursor.execute("""
            UPDATE candidates
            SET
                name = ?,
                skills = ?,
                experience = ?,
                resume_filename = ?,
                phone = COALESCE(?, phone),
                education = COALESCE(?, education),
                projects = COALESCE(?, projects),
                certifications = COALESCE(?, certifications),
                qualifications = COALESCE(?, qualifications),
                primary_domain = COALESCE(?, primary_domain),
                experience_level = COALESCE(?, experience_level),
                profile_completeness = COALESCE(?, profile_completeness)
            WHERE LOWER(TRIM(email)) = ?
        """, values + (normalized_email,))

        connection.commit()

        updated = cursor.rowcount > 0

        cursor.execute(
            "SELECT id FROM candidates WHERE LOWER(TRIM(email)) = ?",
            (normalized_email,)
        )

        candidate = cursor.fetchone()

        if not updated or not candidate:
            return {
                "success": False,
                "message": "Candidate not found. No profile updated."
            }

        return {
            "success": True,
            "candidate_id": candidate["id"],
            "message": f"Candidate '{name}' updated successfully."
        }

    finally:
        connection.close()
