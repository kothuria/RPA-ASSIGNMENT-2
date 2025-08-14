import os, smtplib, ssl, mimetypes
from email.message import EmailMessage
from typing import List

def send_email(host: str, port: int, user: str, password: str, sender: str, to_addr: str, subject: str, body: str, attachments: List[str] = None):
    if not host or not to_addr or not sender:
        return False
    msg = EmailMessage()
    msg["Subject"] = subject
    msg["From"] = sender
    msg["To"] = to_addr
    msg.set_content(body)
    for path in attachments or []:
        ctype, _ = mimetypes.guess_type(path)
        maintype, subtype = (ctype.split("/", 1) if ctype else ("application","octet-stream"))
        with open(path, "rb") as f:
            msg.add_attachment(f.read(), maintype=maintype, subtype=subtype, filename=os.path.basename(path))
    context = ssl.create_default_context()
    with smtplib.SMTP(host, port) as server:
        server.starttls(context=context)
        if user and password:
            server.login(user, password)
        server.send_message(msg)
    return True
