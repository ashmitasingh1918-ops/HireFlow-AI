
from agents.evaluation_agent import run_evaluation_agent

print("========== HIRE FLOW AI ==========")
print("Starting Candidate Evaluation...\n")

result = run_evaluation_agent(
    candidate_id=3,
    job_id=4
)

print("\nEvaluation Agent Response:")
print(result)
