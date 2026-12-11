
import os
import uuid
import json

from flask import (
    Flask,
    render_template,
    request,
    redirect,
    url_for,
    flash,
    send_file
)

from werkzeug.utils import secure_filename

from database import (
    initialize_database,
    get_dashboard_stats,
    get_connection,
    save_resume_profile,
    get_latest_resume_profile
)

from job_manager import add_job, get_all_jobs

from recruiter_manager import (
    add_recruiter,
    get_all_recruiters,
    delete_recruiter
)

from resume_manager import (
    extract_resume_text,
    analyze_resume,
    generate_resume_draft
)

from email_manager import (
    create_email_draft,
    get_all_email_drafts,
    update_email_draft,
    delete_email_draft,
    send_email_via_brevo
)


app = Flask(__name__)

app.config["SECRET_KEY"] = "recruitment-automation-secret-key"
app.config["MAX_CONTENT_LENGTH"] = 5 * 1024 * 1024

UPLOAD_FOLDER = "uploads"
GENERATED_FOLDER = "generated_resumes"

ALLOWED_EXTENSIONS = {"pdf", "docx"}

os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(GENERATED_FOLDER, exist_ok=True)


def allowed_file(filename):
    return (
        "." in filename
        and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS
    )


def extract_resume_highlights(resume_text):

    highlights = []

    important_words = [
        "developed",
        "built",
        "implemented",
        "designed",
        "created",
        "worked on",
        "project",
        "internship",
        "experience"
    ]

    for line in resume_text.splitlines():

        cleaned_line = line.strip()

        if not cleaned_line:
            continue

        if any(
            word in cleaned_line.lower()
            for word in important_words
        ):
            if len(cleaned_line) > 15:
                highlights.append(cleaned_line)

        if len(highlights) >= 3:
            break

    return highlights


# ---------------------------------------------
# DASHBOARD
# ---------------------------------------------

@app.route("/")
def home():

    return render_template(
        "index.html",
        stats=get_dashboard_stats(),
        jobs=get_all_jobs(),
        recruiters=get_all_recruiters(),
        email_drafts=get_all_email_drafts(),
        resume_result=None,
        edit_draft=None
    )


# ---------------------------------------------
# ADD JOB
# ---------------------------------------------

@app.route("/add-job", methods=["POST"])
def add_job_route():

    job_title = request.form.get("job_title", "").strip()
    company_name = request.form.get("company_name", "").strip()
    job_location = request.form.get("job_location", "").strip()
    job_description = request.form.get("job_description", "").strip()
    job_url = request.form.get("job_url", "").strip()

    if not job_title:
        flash("Job title is required.")
        return redirect(url_for("home"))

    success = add_job(
        job_title,
        company_name,
        job_location,
        job_description,
        job_url
    )

    flash(
        "Job added successfully!"
        if success else "Could not add the job."
    )

    return redirect(url_for("home"))


# ---------------------------------------------
# ADD RECRUITER
# ---------------------------------------------

@app.route("/add-recruiter", methods=["POST"])
def add_recruiter_route():

    recruiter_name = request.form.get("recruiter_name", "").strip()
    recruiter_email = request.form.get("recruiter_email", "").strip()
    company_name = request.form.get("company_name", "").strip()
    job_id = request.form.get("job_id", "").strip()

    if not recruiter_name:
        flash("Recruiter name is required.")
        return redirect(url_for("home"))

    success = add_recruiter(
        recruiter_name,
        recruiter_email,
        company_name,
        job_id
    )

    flash(
        "Recruiter added successfully!"
        if success else "Could not add recruiter."
    )

    return redirect(url_for("home"))


# ---------------------------------------------
# DELETE RECRUITER
# ---------------------------------------------

@app.route("/delete-recruiter/<int:recruiter_id>", methods=["POST"])
def delete_recruiter_route(recruiter_id):

    result = delete_recruiter(recruiter_id)

    flash(result["message"])

    return redirect(url_for("home"))


# ---------------------------------------------
# RESUME ANALYSIS
# ---------------------------------------------

@app.route("/analyze-resume", methods=["POST"])
def analyze_resume_route():

    resume_file = request.files.get("resume_file")
    job_id = request.form.get("resume_job_id", "").strip()

    if not resume_file or resume_file.filename == "":
        flash("Please select a resume file.")
        return redirect(url_for("home"))

    if not allowed_file(resume_file.filename):
        flash("Only PDF and DOCX files are supported.")
        return redirect(url_for("home"))

    if not job_id:
        flash("Please select a job.")
        return redirect(url_for("home"))

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute(
        "SELECT * FROM jobs WHERE id = ?",
        (job_id,)
    )

    selected_job = cursor.fetchone()
    connection.close()

    if not selected_job:
        flash("Selected job was not found.")
        return redirect(url_for("home"))

    job_description = selected_job["job_description"] or ""

    if not job_description.strip():
        flash("This job does not have a description.")
        return redirect(url_for("home"))

    original_name = secure_filename(resume_file.filename)
    extension = original_name.rsplit(".", 1)[1].lower()

    temporary_filename = str(uuid.uuid4()) + "." + extension
    file_path = os.path.join(UPLOAD_FOLDER, temporary_filename)

    try:

        resume_file.save(file_path)

        resume_text = extract_resume_text(file_path)

        if not resume_text or not resume_text.strip():
            flash("Could not extract text from this resume.")
            return redirect(url_for("home"))

        analysis = analyze_resume(
            resume_text,
            job_description
        )

        save_success = save_resume_profile(
            original_name,
            resume_text,
            analysis["resume_skills"]
        )

        if not save_success:
            flash("Resume analyzed, but could not save its profile.")

        resume_result = {
            "filename": original_name,
            "job_title": selected_job["job_title"],
            "company_name": selected_job["company_name"],
            "resume_text": resume_text,
            "resume_skills": analysis["resume_skills"],
            "job_skills": analysis["job_skills"],
            "matched_skills": analysis["matched_skills"],
            "missing_skills": analysis["missing_skills"],
            "match_percentage": analysis["match_percentage"],
            "suggestions": analysis["suggestions"],
            "matched_keywords": analysis["matched_keywords"],
            "missing_keywords": analysis["missing_keywords"]
        }

        return render_template(
            "index.html",
            stats=get_dashboard_stats(),
            jobs=get_all_jobs(),
            recruiters=get_all_recruiters(),
            email_drafts=get_all_email_drafts(),
            resume_result=resume_result,
            edit_draft=None
        )

    except Exception as error:

        print("Resume analysis error:", error)
        flash("An error occurred while analyzing the resume.")
        return redirect(url_for("home"))

    finally:

        if os.path.exists(file_path):
            os.remove(file_path)


# ---------------------------------------------
# GENERATE CUSTOMIZED RESUME
# ---------------------------------------------

@app.route("/generate-resume", methods=["POST"])
def generate_resume_route():

    resume_text = request.form.get("resume_text", "").strip()
    job_title = request.form.get("job_title", "").strip()
    company_name = request.form.get("company_name", "").strip()

    matched_skills = request.form.getlist("matched_skills")
    resume_skills = request.form.getlist("resume_skills")

    if not resume_text or not job_title:
        flash("Resume information is missing.")
        return redirect(url_for("home"))

    try:

        output_path = generate_resume_draft(
            resume_text,
            job_title,
            company_name,
            matched_skills,
            resume_skills
        )

        if not os.path.exists(output_path):
            flash("Could not generate the resume.")
            return redirect(url_for("home"))

        return send_file(
            output_path,
            as_attachment=True,
            download_name="Customized_Resume.docx"
        )

    except Exception as error:

        print("Resume generation error:", error)
        flash("An error occurred while generating the resume.")
        return redirect(url_for("home"))


# ---------------------------------------------
# GENERATE PERSONALIZED EMAIL DRAFT
# ---------------------------------------------

@app.route("/generate-email", methods=["POST"])
def generate_email_route():

    recruiter_id = request.form.get("recruiter_id", "").strip()
    job_id = request.form.get("email_job_id", "").strip()

    if not recruiter_id or not job_id:
        flash("Please select a recruiter and job.")
        return redirect(url_for("home"))

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute(
        "SELECT * FROM recruiters WHERE id = ?",
        (recruiter_id,)
    )

    recruiter = cursor.fetchone()

    cursor.execute(
        "SELECT * FROM jobs WHERE id = ?",
        (job_id,)
    )

    job = cursor.fetchone()

    connection.close()

    if not recruiter or not job:
        flash("Recruiter or job was not found.")
        return redirect(url_for("home"))

    resume_profile = get_latest_resume_profile()

    if not resume_profile:
        flash("Please upload and analyze your resume before generating an email.")
        return redirect(url_for("home"))

    resume_text = resume_profile["resume_text"]

    try:
        resume_skills = json.loads(
            resume_profile["resume_skills"] or "[]"
        )
    except (json.JSONDecodeError, TypeError):
        resume_skills = []

    job_description = job["job_description"] or ""

    analysis = analyze_resume(
        resume_text,
        job_description
    )

    matched_skills = analysis["matched_skills"]

    recruiter_name = recruiter["recruiter_name"]

    company_name = (
        job["company_name"]
        or recruiter["company_name"]
        or "your company"
    )

    job_title = job["job_title"]

    subject = f"Application Interest - {job_title}"

    body = f"""Dear {recruiter_name},

I hope you are doing well.

I am writing to express my interest in the {job_title} opportunity at {company_name}.

I am currently pursuing my B.Tech in Computer Science and Engineering. My uploaded resume highlights my technical background and the following skills relevant to this opportunity:

{", ".join(matched_skills) if matched_skills else "Please review my resume for my technical qualifications."}

I have also worked on the following projects or technical activities mentioned in my resume:

"""

    highlights = extract_resume_highlights(resume_text)

    if highlights:
        for highlight in highlights:
            body += f"- {highlight}\n"
    else:
        body += (
            "Please refer to my resume for details about my projects "
            "and technical experience.\n"
        )

    body += f"""
I would appreciate the opportunity to discuss how my background and skills could align with this role.

Thank you for your time and consideration.

Best regards,
Karthik Kumar
"""

    success = create_email_draft(
        recruiter_id,
        subject,
        body
    )

    flash(
        "Personalized email draft created using your uploaded resume. Please review it before sending."
        if success else "Could not create the email draft."
    )

    return redirect(url_for("home"))


# ---------------------------------------------
# EDIT EMAIL DRAFT
# ---------------------------------------------

@app.route("/edit-email/<int:draft_id>", methods=["GET", "POST"])
def edit_email_route(draft_id):

    if request.method == "POST":

        subject = request.form.get("email_subject", "").strip()
        body = request.form.get("email_body", "").strip()

        if not subject or not body:
            flash("Subject and message are required.")
            return redirect(
                url_for("edit_email_route", draft_id=draft_id)
            )

        success = update_email_draft(
            draft_id,
            subject,
            body
        )

        flash(
            "Email draft updated successfully!"
            if success else "Could not update this draft."
        )

        return redirect(url_for("home"))

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute(
        """
        SELECT *
        FROM email_history
        WHERE id = ?
        AND email_status = 'Draft'
        """,
        (draft_id,)
    )

    draft = cursor.fetchone()
    connection.close()

    if not draft:
        flash("Draft not found.")
        return redirect(url_for("home"))

    return render_template(
        "edit_email.html",
        draft=draft
    )


# ---------------------------------------------
# SEND EMAIL THROUGH BREVO
# ---------------------------------------------

@app.route("/send-email/<int:draft_id>", methods=["POST"])
def send_email_route(draft_id):

    confirmation = request.form.get("confirm_send")

    if confirmation != "yes":
        flash("Please confirm before sending this email.")
        return redirect(url_for("home"))

    result = send_email_via_brevo(draft_id)

    if result["success"]:
        flash("Email accepted by Brevo for sending successfully!")
    else:
        flash("Email was not sent: " + result["message"])

    return redirect(url_for("home"))


# ---------------------------------------------
# DELETE EMAIL DRAFT
# ---------------------------------------------

@app.route("/delete-email/<int:draft_id>", methods=["POST"])
def delete_email_route(draft_id):

    success = delete_email_draft(draft_id)

    flash(
        "Email draft deleted successfully!"
        if success else "Could not delete this draft."
    )

    return redirect(url_for("home"))


# ---------------------------------------------
# RUN APPLICATION
# ---------------------------------------------

if __name__ == "__main__":

    initialize_database()

    app.run(debug=True)
