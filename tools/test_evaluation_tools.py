
import sqlite3
import pytest

import tools.evaluation_tools as evaluation_tools


@pytest.fixture
def test_db(tmp_path, monkeypatch):
    db_path = tmp_path / "test_hireflow.db"

    def get_test_connection():
        connection = sqlite3.connect(db_path)
        connection.row_factory = sqlite3.Row
        return connection

    monkeypatch.setattr(
        evaluation_tools,
        "get_connection",
        get_test_connection
    )

    connection = get_test_connection()
    connection.execute("""
        CREATE TABLE evaluations (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            candidate_id INTEGER,
            job_id INTEGER,
            match_score REAL,
            evaluation_report TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    connection.commit()
    connection.close()

    return db_path


def test_evaluation_is_created(test_db):
    result = evaluation_tools.create_evaluation(
        candidate_id=1,
        job_id=1,
        match_score=75,
        evaluation_report="Good candidate"
    )

    assert result["success"] is True
    assert result["evaluation_id"] == 1

    evaluation = evaluation_tools.get_evaluation_by_id(1)

    assert evaluation["match_score"] == 75
    assert evaluation["evaluation_report"] == "Good candidate"


def test_evaluation_is_updated_not_duplicated(test_db):
    first = evaluation_tools.create_evaluation(
        candidate_id=1,
        job_id=1,
        match_score=70,
        evaluation_report="Initial evaluation"
    )

    second = evaluation_tools.create_evaluation(
        candidate_id=1,
        job_id=1,
        match_score=90,
        evaluation_report="Updated evaluation"
    )

    assert first["evaluation_id"] == second["evaluation_id"]

    evaluations = evaluation_tools.get_all_evaluations()

    assert len(evaluations) == 1
    assert evaluations[0]["match_score"] == 90
    assert evaluations[0]["evaluation_report"] == "Updated evaluation"


def test_different_jobs_create_separate_evaluations(test_db):
    evaluation_tools.create_evaluation(
        candidate_id=1,
        job_id=1,
        match_score=80,
        evaluation_report="Job 1 evaluation"
    )

    evaluation_tools.create_evaluation(
        candidate_id=1,
        job_id=2,
        match_score=90,
        evaluation_report="Job 2 evaluation"
    )

    evaluations = evaluation_tools.get_all_evaluations()

    assert len(evaluations) == 2
