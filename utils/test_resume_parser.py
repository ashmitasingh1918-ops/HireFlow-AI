
from utils.resume_parser import extract_resume_text

resume_path = input("Enter PDF resume path: ").strip().strip('"')

result = extract_resume_text(resume_path)

if result["success"]:
    print("\nResume extracted successfully!")
    print("\n========== RESUME CONTENT ==========")
    print(result["text"])
else:
    print("\nError:", result["message"])
