
import sqlite3
import json

DATABASE_NAME = "data/recruitment.db"


def get_connection():
    connection = sqlite3.connect(DATABASE_NAME)
    connection.row_factory = sqlite3.Row
    return connection


# ---------------------------------------------
# JOBS TABLE
# ---------------------------------------------

def create_jobs_table():

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS jobs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            job_title TEXT NOT NULL,
            company_name TEXT,
            job_location TEXT,
            job_description TEXT,
            job_url TEXT UNIQUE,
            posted_date TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    connection.commit()
    connection.close()


# ---------------------------------------------
# RECRUITERS TABLE
# ---------------------------------------------

def create_recruiters_table():

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS recruiters (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            recruiter_name TEXT NOT NULL,
            recruiter_email TEXT,
            company_name TEXT,
            job_id INTEGER,
            contact_source TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (job_id) REFERENCES jobs(id)
        )
    """)

    connection.commit()
    connection.close()


# ---------------------------------------------
# EMAIL HISTORY TABLE
# ---------------------------------------------

def create_email_history_table():

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS email_history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            recruiter_id INTEGER,
            email_subject TEXT,
            email_body TEXT,
            sent_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            email_status TEXT DEFAULT 'Draft',
            replied INTEGER DEFAULT 0,
            FOREIGN KEY (recruiter_id) REFERENCES recruiters(id)
        )
    """)

    connection.commit()
    connection.close()


# ---------------------------------------------
# RESUME PROFILES TABLE
# ---------------------------------------------

def create_resume_profiles_table():

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS resume_profiles (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            filename TEXT,
            resume_text TEXT NOT NULL,
            resume_skills TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    connection.commit()
    connection.close()


# ---------------------------------------------
# SAVE UPLOADED RESUME
# ---------------------------------------------

def save_resume_profile(filename, resume_text, resume_skills):

    connection = get_connection()
    cursor = connection.cursor()

    try:

        cursor.execute("""
            INSERT INTO resume_profiles (
                filename,
                resume_text,
                resume_skills
            )
            VALUES (?, ?, ?)
        """, (
            filename,
            resume_text,
            json.dumps(resume_skills)
        ))

        connection.commit()
        return True

    except Exception as error:

        print("Error saving resume:", error)
        return False

    finally:

        connection.close()


# ---------------------------------------------
# GET LATEST UPLOADED RESUME
# ---------------------------------------------

def get_latest_resume_profile():

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        SELECT *
        FROM resume_profiles
        ORDER BY created_at DESC, id DESC
        LIMIT 1
    """)

    resume = cursor.fetchone()

    connection.close()

    return resume


# ---------------------------------------------
# INITIALIZE DATABASE
# ---------------------------------------------

def initialize_database():

    create_jobs_table()
    create_recruiters_table()
    create_email_history_table()
    create_resume_profiles_table()

    print("Database and tables created successfully!")


# ---------------------------------------------
# DASHBOARD STATISTICS
# ---------------------------------------------

def get_dashboard_stats():

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("SELECT COUNT(*) FROM jobs")
    total_jobs = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM recruiters")
    total_recruiters = cursor.fetchone()[0]

    cursor.execute("""
        SELECT COUNT(*)
        FROM email_history
        WHERE email_status = 'Draft'
    """)
    total_drafts = cursor.fetchone()[0]

    connection.close()

    return {
        "total_jobs": total_jobs,
        "total_recruiters": total_recruiters,
        "total_drafts": total_drafts
    }
