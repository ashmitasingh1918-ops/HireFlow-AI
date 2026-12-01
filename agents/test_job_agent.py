from agents.job_agent import run_job_agent
from tools.job_tools import get_all_jobs

print("Starting HireFlow Job Agent...\n")

request = """
Create a Python Developer Intern position
in the Engineering department.
It is for freshers.
Required skills are Python, SQL, REST APIs,
and problem solving.
The candidate should have basic programming
and API knowledge.
"""

print("Recruiter's request:")
print(request)

print("\nJob Agent response:")
result = run_job_agent(request)
print(result)

print("\nJobs currently saved in database:")
for job in get_all_jobs():
    print(job)