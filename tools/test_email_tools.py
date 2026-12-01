
from tools.email_tools import (
    create_email_draft,
    get_all_email_drafts,
    get_email_draft_by_id,
    get_candidate_email_drafts
)

# Use the candidate we registered earlier
candidate_id = 3

result = create_email_draft(
    candidate_id=candidate_id,
    subject="Interview Invitation - HireFlow AI",
    body="Dear Ananya, we are pleased to invite you for an interview."
)

print("1. Email draft creation:")
print(result)

print("\n2. All email drafts:")
print(get_all_email_drafts())

print("\n3. Draft retrieved by ID:")
print(get_email_draft_by_id(result["draft_id"]))

print("\n4. Candidate email drafts:")
print(get_candidate_email_drafts(candidate_id))
