
import os
import html
import requests

from dotenv import load_dotenv
from database import get_connection


# ---------------------------------------------
# CREATE EMAIL DRAFT
# ---------------------------------------------

def create_email_draft(recruiter_id, email_subject, email_body):

    connection = get_connection()
    cursor = connection.cursor()

    try:
        cursor.execute("""
            INSERT INTO email_history (
                recruiter_id,
                email_subject,
                email_body,
                email_status
            )
            VALUES (?, ?, ?, ?)
        """, (
            recruiter_id,
            email_subject,
            email_body,
            "Draft"
        ))

        connection.commit()
        return True

    except Exception as error:
        print("Error creating email draft:", error)
        return False

    finally:
        connection.close()


# ---------------------------------------------
# GET ALL EMAIL DRAFTS
# ---------------------------------------------

def get_all_email_drafts():

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        SELECT
            email_history.*,
            recruiters.recruiter_name,
            recruiters.recruiter_email,
            recruiters.company_name
        FROM email_history
        LEFT JOIN recruiters
        ON email_history.recruiter_id = recruiters.id
        ORDER BY email_history.sent_date DESC
    """)

    drafts = cursor.fetchall()
    connection.close()

    return drafts


# ---------------------------------------------
# UPDATE EMAIL DRAFT
# ---------------------------------------------

def update_email_draft(draft_id, email_subject, email_body):

    connection = get_connection()
    cursor = connection.cursor()

    try:
        cursor.execute("""
            UPDATE email_history
            SET email_subject = ?,
                email_body = ?
            WHERE id = ?
              AND email_status = 'Draft'
        """, (
            email_subject,
            email_body,
            draft_id
        ))

        connection.commit()
        return cursor.rowcount > 0

    except Exception as error:
        print("Error updating email draft:", error)
        return False

    finally:
        connection.close()


# ---------------------------------------------
# DELETE EMAIL DRAFT
# ---------------------------------------------

def delete_email_draft(draft_id):

    connection = get_connection()
    cursor = connection.cursor()

    try:
        cursor.execute("""
            DELETE FROM email_history
            WHERE id = ?
              AND email_status = 'Draft'
        """, (draft_id,))

        connection.commit()
        return cursor.rowcount > 0

    except Exception as error:
        print("Error deleting email draft:", error)
        return False

    finally:
        connection.close()


# ---------------------------------------------
# SEND EMAIL USING BREVO API
# ---------------------------------------------

def send_email_via_brevo(draft_id):

    load_dotenv()

    api_key = os.getenv("BREVO_API_KEY")
    sender_email = os.getenv("BREVO_SENDER_EMAIL")
    sender_name = os.getenv("BREVO_SENDER_NAME")

    if not api_key or not sender_email or not sender_name:
        return {
            "success": False,
            "message": "Brevo configuration is incomplete. Check your .env file."
        }

    connection = get_connection()
    cursor = connection.cursor()

    try:
        cursor.execute("""
            SELECT
                email_history.*,
                recruiters.recruiter_name,
                recruiters.recruiter_email,
                recruiters.company_name
            FROM email_history
            LEFT JOIN recruiters
            ON email_history.recruiter_id = recruiters.id
            WHERE email_history.id = ?
        """, (draft_id,))

        draft = cursor.fetchone()

        if not draft:
            return {
                "success": False,
                "message": "Email draft not found."
            }

        if draft["email_status"] != "Draft":
            return {
                "success": False,
                "message": "Only saved drafts can be sent."
            }

        recipient_email = draft["recruiter_email"]

        if not recipient_email:
            return {
                "success": False,
                "message": "Recruiter email address is missing."
            }

        if recipient_email.lower().endswith(
            ("@example.com", "@example.org", "@example.net")
        ):
            return {
                "success": False,
                "message": "This is a placeholder email address. Add a real, authorized recipient before sending."
            }

        # Convert plain text email into safe HTML.
        email_html = html.escape(draft["email_body"])
        email_html = email_html.replace("\n", "<br>")

        payload = {
            "sender": {
                "name": sender_name,
                "email": sender_email
            },
            "to": [
                {
                    "email": recipient_email,
                    "name": draft["recruiter_name"] or recipient_email
                }
            ],
            "subject": draft["email_subject"],
            "htmlContent": email_html
        }

        response = requests.post(
            "https://api.brevo.com/v3/smtp/email",
            headers={
                "accept": "application/json",
                "api-key": api_key,
                "content-type": "application/json"
            },
            json=payload,
            timeout=20
        )

        if response.status_code not in (200, 201):
            try:
                error_data = response.json()
                error_message = error_data.get(
                    "message",
                    "Brevo rejected the email request."
                )
            except ValueError:
                error_message = "Brevo rejected the email request."

            return {
                "success": False,
                "message": error_message
            }

        # Update status only after Brevo accepts the request.
        cursor.execute("""
            UPDATE email_history
            SET email_status = 'Sent',
                sent_date = CURRENT_TIMESTAMP
            WHERE id = ?
              AND email_status = 'Draft'
        """, (draft_id,))

        connection.commit()

        return {
            "success": True,
            "message": "Brevo accepted the email for sending."
        }

    except requests.RequestException as error:
        print("Brevo connection error:", error)

        return {
            "success": False,
            "message": "Could not connect to Brevo. Check your internet connection."
        }

    except Exception as error:
        print("Email sending error:", error)

        return {
            "success": False,
            "message": "An unexpected error occurred while processing the email."
        }

    finally:
        connection.close()
