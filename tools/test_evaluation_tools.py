
from tools.candidate_tools import get_candidate_by_id
from tools.job_tools import get_job_by_id
from tools.evaluation_tools import create_evaluation, get_all_evaluations

candidate = get_candidate_by_id(3)
job = get_job_by_id(4)

if candidate and job:
    result = create_evaluation(
        candidate_id=3,
        job_id=4,
        match_score=75,
        evaluation_report="Sample evaluation: Candidate has relevant frontend skills."
    )

    print("Evaluation creation:")
    print(result)

    print("\nAll evaluations:")
    print(get_all_evaluations())
else:
    print("Candidate or job not found.")
