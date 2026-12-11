
from database import get_connection


def add_recruiter(recruiter_name, recruiter_email, company_name, job_id):
    connection = get_connection()
    cursor = connection.cursor()

    try:
        cursor.execute("""
            INSERT INTO recruiters (
                recruiter_name,
                recruiter_email,
                company_name,
                job_id,
                contact_source
            )
            VALUES (?, ?, ?, ?, ?)
        """, (
            recruiter_name,
            recruiter_email,
            company_name,
            job_id if job_id else None,
            "Manually Added"
        ))

        connection.commit()
        return True

    except Exception as error:
        print("Error adding recruiter:", error)
        return False

    finally:
        connection.close()


def get_all_recruiters():
    connection = get_connection()
    cursor = connection.cursor()

    try:
        cursor.execute("""
            SELECT recruiters.*, jobs.job_title
            FROM recruiters
            LEFT JOIN jobs ON recruiters.job_id = jobs.id
            ORDER BY recruiters.created_at DESC
        """)

        return cursor.fetchall()

    finally:
        connection.close()


def delete_recruiter(recruiter_id):
    connection = get_connection()
    cursor = connection.cursor()

    try:
        cursor.execute("BEGIN IMMEDIATE")

        cursor.execute("""
            SELECT id
            FROM recruiters
            WHERE id = ?
        """, (recruiter_id,))

        recruiter = cursor.fetchone()

        if not recruiter:
            connection.rollback()
            return {
                "success": False,
                "message": "Recruiter not found."
            }

        cursor.execute("""
            SELECT COUNT(*)
            FROM email_history
            WHERE recruiter_id = ?
        """, (recruiter_id,))

        email_count = cursor.fetchone()[0]

        if email_count > 0:
            connection.rollback()
            return {
                "success": False,
                "message": "This recruiter has associated email records. Delete or retain those records before removing the recruiter."
            }

        cursor.execute("""
            DELETE FROM recruiters
            WHERE id = ?
        """, (recruiter_id,))

        connection.commit()

        return {
            "success": True,
            "message": "Recruiter deleted successfully!"
        }

    except Exception as error:
        connection.rollback()
        print("Error deleting recruiter:", error)

        return {
            "success": False,
            "message": "Could not delete recruiter."
        }

    finally:
        connection.close()
