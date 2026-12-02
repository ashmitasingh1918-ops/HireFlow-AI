from agents.resume_agent import run_resume_agent

resume_path = input("Enter PDF resume path: ").strip().strip('"')

result = run_resume_agent(resume_path)

print("\n========== RESUME AGENT RESULT ==========")
print(result)