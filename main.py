from fastapi import FastAPI, File, UploadFile, Form
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
import os
import pdfplumber
import docx
from nlp_pipeline import parse_resume_text
from nlp_pipeline import match_resume_to_job

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, set this to your frontend domain
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

UPLOAD_DIR = "uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)

@app.post("/upload")
async def upload_resume(resumeFile: UploadFile = File(...), jobDesc: str = Form(...)):
    # Save uploaded file
    file_location = os.path.join(UPLOAD_DIR, resumeFile.filename)
    with open(file_location, "wb") as f:
        f.write(await resumeFile.read())

    # Parse file based on extension
    ext = resumeFile.filename.lower().split('.')[-1]
    if ext == "pdf":
        text = extract_text_from_pdf(file_location)
    elif ext == "docx":
        text = extract_text_from_docx(file_location)
    elif ext == "txt":
        with open(file_location, "r", encoding="utf-8", errors="ignore") as f:
            text = f.read()
    else:
        return JSONResponse(status_code=400, content={"error": "Unsupported file type."})

    # Use NLP pipeline to extract structured data
    parsed = parse_resume_text(text)
    match_score = match_resume_to_job(parsed, jobDesc)
    score = score_resume(parsed, match_score)
    report = generate_report(parsed, score, match_score)

    return {
        "parsed": parsed,
        "score": score,
        "match_score": match_score,
        "report": report
    }

def extract_text_from_pdf(path):
    text = ""
    with pdfplumber.open(path) as pdf:
        for page in pdf.pages:
            text += page.extract_text() or ""
    return text

def extract_text_from_docx(path):
    doc = docx.Document(path)
    return "\n".join([para.text for para in doc.paragraphs])

# Dummy scoring and report generation (replace with advanced logic as needed)
def score_resume(parsed, match_score):
    score = 0
    if parsed["education"]:
        score += 25
    if parsed["experience"]:
        score += 25
    if parsed["skills"]:
        score += 25
    if parsed["email"] != "Unknown":
        score += 5
    score += int(match_score * 20)  # up to 20 points for match
    return min(score, 100)

def generate_report(parsed, score, match_score):
    report = []
    report.append(f"Resume-Job Match: {int(match_score*100)}%\n")
    if score > 80:
        report.append("Excellent candidate with strong background.")
    elif score > 60:
        report.append("Good candidate, some areas for improvement.")
    else:
        report.append("Candidate may not meet all requirements.")
    return " ".join(report)