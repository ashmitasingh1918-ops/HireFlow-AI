
from tools.candidate_tools import (
    create_candidate,
    get_all_candidates,
    get_candidate_by_id
)

result = create_candidate(
    name="Rahul Sharma",
    email="rahul@example.com",
    skills="Python, SQL, REST APIs",
    experience="Fresher",
    resume_filename="rahul_resume.pdf"
)

print("1. Candidate creation:")
print(result)

print("\n2. All candidates:")
print(get_all_candidates())

print("\n3. Candidate retrieved by ID:")
print(get_candidate_by_id(result["candidate_id"]))
