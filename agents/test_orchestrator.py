
from agents.orchestrator import run_recruitment_workflow
from tools.job_tools import get_all_jobs

# Display available jobs
jobs = get_all_jobs()

print("\n========== AVAILABLE JOBS ==========")

for job in jobs:
    print(f"ID: {job['id']} | Title: {job['title']}")

if not jobs:
    print("No jobs found. Create a job first.")
    exit()

# Get user input
resume_path = input("\nEnter PDF resume path: ").strip().strip('"')
job_id = int(input("Enter Job ID: "))

# Run complete workflow
result = run_recruitment_workflow(
    resume_path=resume_path,
    job_id=job_id
)

print("\n========== FINAL WORKFLOW RESULT ==========")
print(result)
