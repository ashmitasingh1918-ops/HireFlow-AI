
from pathlib import Path
from pypdf import PdfReader


def extract_resume_text(file_path):
    path = Path(file_path)

    if not path.exists():
        return {
            "success": False,
            "message": "Resume file not found."
        }

    if path.suffix.lower() != ".pdf":
        return {
            "success": False,
            "message": "Only PDF resumes are supported."
        }

    try:
        reader = PdfReader(str(path))
        extracted_text = []

        for page in reader.pages:
            text = page.extract_text()
            if text:
                extracted_text.append(text)

        resume_text = "\n".join(extracted_text).strip()

        if not resume_text:
            return {
                "success": False,
                "message": "No readable text found in PDF."
            }

        return {
            "success": True,
            "text": resume_text
        }

    except Exception as error:
        return {
            "success": False,
            "message": str(error)
        }
