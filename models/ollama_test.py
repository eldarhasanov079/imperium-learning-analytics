import os
import smtplib
from email.mime.text import MIMEText
import ollama


def generate_notification(data: dict, model: str = "llama3.2") -> str:
    prompt = f"Summarize this data in one friendly notification: {data}"
    resp = ollama.generate(model=model, prompt=prompt)
    message = resp["response"].strip()
    print(f"🔔 Notification: {message}")
    return message

def send_email(subject: str, body: str, to_email: str, sender: str, app_password: str):
    if not sender or not app_password:
        raise RuntimeError("Missing sender/app password. Set them or pass directly.")

    msg = MIMEText(body, "plain", "utf-8")
    msg["Subject"] = subject
    msg["From"] = sender
    msg["To"] = to_email

    with smtplib.SMTP_SSL("smtp.gmail.com", 465) as server:
        server.login(sender, app_password)
        server.send_message(msg)

def notify_and_email(
    data: dict,
    to_email: str,
    *,
    subject: str = "🔔 Hackathon Test Notification",
    model: str = "llama3.2",
    sender: str | None = None,
    app_password: str | None = None,
):
    sender = sender or os.getenv("SMTP_USER")
    app_password = app_password or os.getenv("SMTP_PASS")

    message = generate_notification(data, model=model)
    send_email(subject, message, to_email, sender, app_password)
    print(f"Email sent to {to_email}")
    return message

# ---------- 4) Example usage ----------
if __name__ == "__main__":
    # Ensure Ollama is running locally and the model is pulled:
    #   ollama pull llama3.2
    dummy_data = {
        "p_id": "P00007344",
        "module": "I2300582",
        "status": "completed successfully",
        "timestamp": "2025-11-01 10:30:00",
    }

    notify_and_email(dummy_data, to_email="eldar.hasanov@example.ac.uk")