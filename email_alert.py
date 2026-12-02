
import os
import json
import smtplib
import ssl
from email.message import EmailMessage


def send_pipeline_email(report_path="pipeline_report.json"):
    # Get email credentials from environment variables
    sender = os.getenv("ETL_EMAIL_SENDER")
    password = os.getenv("ETL_EMAIL_PASSWORD")
    receiver = os.getenv("ETL_EMAIL_RECEIVER")

    if not sender or not password or not receiver:
        raise ValueError("Email credentials are missing from environment variables")

    # Read the pipeline report
    with open(report_path, "r", encoding="utf-8") as file:
        report = json.load(file)

    status = report["pipeline_status"]
    duration = report["duration_seconds"]

    # Build email message
    message = EmailMessage()
    message["Subject"] = f"ETL Pipeline {status.upper()}"
    message["From"] = sender
    message["To"] = receiver

    message.set_content(
        f"""
ETL Pipeline Summary

Status: {status}
Duration: {duration} seconds

Started at: {report["started_at"]}
Completed at: {report["completed_at"]}

Script results:
"""
        + "\n".join(
            f'- {item["script"]}: {item["status"]}'
            for item in report["scripts"]
        )
    )

    # Connect securely to Gmail and send
    context = ssl.create_default_context()

    with smtplib.SMTP_SSL(
        "smtp.gmail.com",
        465,
        context=context
    ) as server:
        server.login(sender, password)
        server.send_message(message)

    print("Pipeline email alert sent successfully.")


if __name__ == "__main__":
    send_pipeline_email()
