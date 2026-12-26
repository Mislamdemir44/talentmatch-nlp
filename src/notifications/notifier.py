"""Adaylara SMTP üzerinden e-posta gönderir."""
import os
import smtplib
from email.message import EmailMessage


class EmailNotifier:
    def __init__(self):
        self.host = os.getenv("SMTP_HOST", "smtp.gmail.com")
        self.port = int(os.getenv("SMTP_PORT", "587"))
        self.username = os.getenv("EMAIL_USERNAME")
        self.password = os.getenv("EMAIL_PASSWORD")

    @property
    def configured(self) -> bool:
        return bool(self.username and self.password)

    def send_match(self, to: str, name: str | None, job_title: str, company: str) -> None:
        message = EmailMessage()
        message["From"] = self.username
        message["To"] = to
        # Satır sonu içeren bir başlık, iletiye fazladan başlık ekletebilir.
        message["Subject"] = " ".join(f"{job_title} pozisyonu hakkında".split())
        message.set_content(
            f"Merhaba {name or ''},\n\n".replace(" ,", ",")
            + f"Özgeçmişiniz {company} bünyesindeki {job_title} pozisyonu için dikkatimizi çekti. "
              "Görüşmek isterseniz bu e-postayı yanıtlayabilirsiniz.\n\nİyi günler dileriz.")
        with smtplib.SMTP(self.host, self.port, timeout=20) as server:
            server.starttls()
            server.login(self.username, self.password)
            server.send_message(message)
