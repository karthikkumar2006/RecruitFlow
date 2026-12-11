
import os
import re

from pypdf import PdfReader
from docx import Document
from docx.shared import Pt, Inches, RGBColor


# --------------------------------------------------
# 1. EXTRACT TEXT FROM PDF
# --------------------------------------------------

def extract_pdf_text(file_path):
    reader = PdfReader(file_path)

    extracted_text = ""

    for page in reader.pages:
        page_text = page.extract_text()

        if page_text:
            extracted_text += page_text + "\n"

    return extracted_text


# --------------------------------------------------
# 2. EXTRACT TEXT FROM DOCX
# --------------------------------------------------

def extract_docx_text(file_path):
    document = Document(file_path)

    extracted_text = ""

    for paragraph in document.paragraphs:
        extracted_text += paragraph.text + "\n"

    return extracted_text


# --------------------------------------------------
# 3. EXTRACT RESUME TEXT
# --------------------------------------------------

def extract_resume_text(file_path):

    extension = os.path.splitext(file_path)[1].lower()

    try:
        if extension == ".pdf":
            return extract_pdf_text(file_path)

        elif extension == ".docx":
            return extract_docx_text(file_path)

        else:
            return None

    except Exception as error:
        print("Resume extraction error:", error)
        return None


# --------------------------------------------------
# 4. TECHNICAL SKILL DATABASE
# --------------------------------------------------

SKILL_DATABASE = {
    "Python": ["python"],
    "Java": ["java"],
    "C++": ["c++"],
    "C": ["c language"],
    "JavaScript": ["javascript", "js"],
    "HTML": ["html"],
    "CSS": ["css"],
    "Flask": ["flask"],
    "Django": ["django"],
    "React": ["react", "reactjs"],
    "Node.js": ["node.js", "nodejs"],
    "Bootstrap": ["bootstrap"],
    "REST APIs": ["rest api", "rest apis", "restful api"],
    "SQL": [
        "sql",
        "mysql",
        "postgresql",
        "postgres",
        "sqlite",
        "mariadb",
        "sql server"
    ],
    "MongoDB": ["mongodb"],
    "AWS": ["aws", "amazon web services"],
    "AWS EC2": ["ec2"],
    "AWS S3": ["s3"],
    "AWS Lambda": ["aws lambda", "lambda function"],
    "Azure": ["microsoft azure", "azure"],
    "Google Cloud": ["google cloud", "gcp"],
    "Linux": ["linux"],
    "Git": ["git"],
    "GitHub": ["github"],
    "Docker": ["docker"],
    "Kubernetes": ["kubernetes"],
    "CI/CD": ["ci/cd", "continuous integration", "continuous delivery"],
    "Machine Learning": ["machine learning"],
    "Deep Learning": ["deep learning"],
    "Artificial Intelligence": ["artificial intelligence", "ai"],
    "Pandas": ["pandas"],
    "NumPy": ["numpy"],
    "Data Structures": ["data structures", "dsa"],
    "Computer Networks": ["computer networks", "networking"],
    "OOP": ["object oriented programming", "oops", "oop"],
    "DBMS": ["dbms", "database management system"],
    "Microsoft Excel": ["microsoft excel", "ms excel", "excel"],
    "Power BI": ["power bi"],
    "Figma": ["figma"],
    "Communication": ["communication skills", "communication"],
    "Problem Solving": ["problem solving", "problem-solving"]
}


# --------------------------------------------------
# 5. CHECK WHETHER A SKILL EXISTS IN TEXT
# --------------------------------------------------

def contains_skill(text, aliases):

    normalized_text = text.lower()

    for alias in aliases:
        pattern = (
            r"(?<![a-z0-9])"
            + re.escape(alias.lower())
            + r"(?![a-z0-9])"
        )

        if re.search(pattern, normalized_text):
            return True

    return False


# --------------------------------------------------
# 6. IDENTIFY SKILLS IN TEXT
# --------------------------------------------------

def extract_skills(text):

    detected_skills = []

    for skill, aliases in SKILL_DATABASE.items():

        if contains_skill(text, aliases):
            detected_skills.append(skill)

    return detected_skills


# --------------------------------------------------
# 7. ANALYZE RESUME
# --------------------------------------------------

def analyze_resume(resume_text, job_description):

    resume_skills = extract_skills(resume_text)
    job_skills = extract_skills(job_description)

    matched_skills = [
        skill for skill in job_skills
        if skill in resume_skills
    ]

    missing_skills = [
        skill for skill in job_skills
        if skill not in resume_skills
    ]

    if job_skills:
        match_percentage = round(
            len(matched_skills) / len(job_skills) * 100,
            2
        )
    else:
        match_percentage = 0

    suggestions = []

    if matched_skills:
        suggestions.append(
            "Highlight your matching technical skills "
            "in your resume's Skills and Projects sections."
        )

    if missing_skills:
        for skill in missing_skills:
            suggestions.append(
                f"If you genuinely have experience with {skill}, "
                "include it in a relevant section. "
                "Do not add skills you do not know."
            )

    if not job_skills:
        suggestions.append(
            "The job description does not contain recognized skills. "
            "Add more technical requirements to improve the analysis."
        )

    return {
        "resume_skills": resume_skills,
        "job_skills": job_skills,
        "matched_skills": matched_skills,
        "missing_skills": missing_skills,
        "match_percentage": match_percentage,
        "suggestions": suggestions,
        "matched_keywords": matched_skills,
        "missing_keywords": missing_skills
    }


# --------------------------------------------------
# 8. GENERATE JOB-SPECIFIC RESUME DRAFT
# --------------------------------------------------

def generate_resume_draft(
    resume_text,
    job_title,
    company_name,
    matched_skills,
    resume_skills
):

    document = Document()

    # Page formatting

    section = document.sections[0]
    section.top_margin = Inches(0.7)
    section.bottom_margin = Inches(0.7)
    section.left_margin = Inches(0.8)
    section.right_margin = Inches(0.8)

    # Default font

    styles = document.styles

    styles["Normal"].font.name = "Arial"
    styles["Normal"].font.size = Pt(10)

    # Main heading

    title = document.add_heading("JOB-TARGETED RESUME DRAFT", 0)
    title.alignment = 1

    # Target role

    document.add_heading("Target Position", level=1)

    document.add_paragraph(job_title)

    if company_name:
        document.add_paragraph(
            f"Target Company: {company_name}"
        )

    # Professional summary

    document.add_heading("Professional Summary", level=1)

    if matched_skills:

        skill_text = ", ".join(matched_skills)

        summary = (
            f"Candidate targeting the {job_title} position, "
            f"with the following relevant skills identified "
            f"in the original resume: {skill_text}. "
            "Please review this summary and add only accurate "
            "details about your experience and achievements."
        )

    else:

        summary = (
            f"Candidate targeting the {job_title} position. "
            "Review the original resume and add a professional "
            "summary that accurately describes your qualifications."
        )

    document.add_paragraph(summary)

    # Relevant skills

    document.add_heading("Relevant Skills", level=1)

    if matched_skills:

        document.add_paragraph(
            ", ".join(matched_skills)
        )

    else:

        document.add_paragraph(
            "No matching skills were identified automatically."
        )

    # Additional skills

    additional_skills = [
        skill for skill in resume_skills
        if skill not in matched_skills
    ]

    document.add_heading("Additional Skills", level=1)

    if additional_skills:

        document.add_paragraph(
            ", ".join(additional_skills)
        )

    else:

        document.add_paragraph(
            "No additional recognized skills."
        )

    # Original resume content

    document.add_heading(
        "Original Resume Content - Preserved",
        level=1
    )

    document.add_paragraph(
        "The following content is extracted from your uploaded "
        "resume. Review its formatting and details before applying."
    )

    for line in resume_text.splitlines():

        cleaned_line = line.strip()

        if cleaned_line:
            document.add_paragraph(cleaned_line)

    # Draft notice

    document.add_paragraph(
        "Note: This is an automatically organized draft. "
        "Verify all information and formatting before submitting it."
    )

    # Save document

    output_folder = "generated_resumes"

    os.makedirs(output_folder, exist_ok=True)

    filename = "customized_resume.docx"

    output_path = os.path.join(output_folder, filename)

    document.save(output_path)

    return output_path
