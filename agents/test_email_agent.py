
from agents.email_agent import run_email_agent

print("========== HIRE FLOW AI ==========")
print("Starting Email Drafting Agent...")

result = run_email_agent(
    candidate_id=3,
    job_id=4
)

print("\nEmail Agent Response:")
print(result)
