from agents.manager_agent import run_manager_agent

print("========== HIRE FLOW AI ==========")

request = """
Register a new candidate named Ananya Sharma.
Her email is ananya@example.com.
She is a fresher with skills in Python, SQL,
React, and REST APIs.
Her resume filename is ananya_resume.pdf.
"""

print("\nRecruiter Request:")
print(request)

print("\nManager Agent Response:")
result = run_manager_agent(request)
print(result)