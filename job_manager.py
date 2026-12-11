
from database import get_connection


def add_job(job_title, company_name, job_location, job_description, job_url=""):
    connection = get_connection()
    cursor = connection.cursor()

    try:
        cursor.execute("""
            INSERT INTO jobs (
                job_title,
                company_name,
                job_location,
                job_description,
                job_url
            )
            VALUES (?, ?, ?, ?, ?)
        """, (
            job_title,
            company_name,
            job_location,
            job_description,
            job_url if job_url else None
        ))

        connection.commit()
        return True

    except Exception as error:
        print("Error adding job:", error)
        return False

    finally:
        connection.close()


def get_all_jobs():
    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        SELECT * FROM jobs
        ORDER BY created_at DESC
    """)

    jobs = cursor.fetchall()
    connection.close()

    return jobs
