
from agents.candidate_agent import run_candidate_agent
from tools.candidate_tools import get_all_candidates

request = """
Register a new candidate named Priya Verma.

Her email is priya@example.com.
She is a fresher with skills in Python, SQL,
Machine Learning, and REST APIs.

Her resume filename is priya_resume.pdf.
"""

print("Candidate Agent Response:")

result = run_candidate_agent(request)

print(result)

print("\nCandidates stored in database:")

for candidate in get_all_candidates():
    print(candidate)
