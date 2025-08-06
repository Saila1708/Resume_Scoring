import re
from typing import List, Dict

def extract_name(text: str) -> str:
    # Simple heuristic: first line or first capitalized phrase
    lines = text.splitlines()
    for line in lines[:5]:
        if line.strip() and len(line.split()) <= 4 and line[0].isupper():
            return line.strip()
    return "Unknown"

def extract_email(text: str) -> str:
    match = re.search(r"[\w\.-]+@[\w\.-]+", text)
    return match.group(0) if match else "Unknown"

def extract_education(text: str) -> List[str]:
    # Look for lines with degree keywords
    degrees = ["bachelor", "master", "phd", "b.sc", "m.sc", "btech", "mtech", "mba"]
    results = []
    for line in text.lower().splitlines():
        if any(deg in line for deg in degrees):
            results.append(line.strip())
    return results

def extract_experience(text: str) -> List[str]:
    # Look for lines with years or company/role keywords
    results = []
    for line in text.splitlines():
        if re.search(r"\b(20\d{2}|19\d{2})\b", line) or "experience" in line.lower():
            results.append(line.strip())
    return results

def extract_skills(text: str) -> List[str]:
    # Look for a section with 'Skills' and extract following lines
    skills = []
    lines = text.lower().splitlines()
    for i, line in enumerate(lines):
        if "skill" in line:
            for j in range(i+1, min(i+6, len(lines))):
                if lines[j].strip() and len(lines[j].split()) < 8:
                    skills.append(lines[j].strip())
            break
    return skills

def parse_resume_text(text: str) -> Dict:
    return {
        "name": extract_name(text),
        "email": extract_email(text),
        "education": extract_education(text),
        "experience": extract_experience(text),
        "skills": extract_skills(text)
    }

def match_resume_to_job(parsed: dict, job_desc: str) -> float:
    # Lowercase and tokenize job description
    job_desc = job_desc.lower()
    job_keywords = set(job_desc.split())
    # Collect keywords from resume
    resume_keywords = set()
    for field in ["skills", "experience", "education"]:
        for item in parsed.get(field, []):
            resume_keywords.update(item.lower().split())
    # Compute overlap
    if not job_keywords:
        return 0.0
    overlap = job_keywords & resume_keywords
    match_score = len(overlap) / len(job_keywords)
    return min(max(match_score, 0.0), 1.0)