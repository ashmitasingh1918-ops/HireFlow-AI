
from tools.job_tools import create_job, get_all_jobs, get_job_by_id

# 1. Create a job
result = create_job(
    title="Python Developer Intern",
    department="Engineering",
    experience_level="Fresher",
    required_skills="Python, SQL, APIs, Problem Solving",
    job_description="Looking for a Python intern with basic programming and API knowledge."
)

print("1. Creation result:")
print(result)

# 2. Retrieve all jobs
print("\n2. All available jobs:")
print(get_all_jobs())

# 3. Retrieve the newly created job by ID
if result.get("success"):
    job_id = result.get("job_id")

    print("\n3. Job retrieved by ID:")
    print(get_job_by_id(job_id))
