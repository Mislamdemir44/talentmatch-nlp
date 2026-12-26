
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from datetime import datetime
from typing import List, Optional
import os

class NotificationManager:
    def __init__(self, smtp_server: str = "smtp.gmail.com", smtp_port: int = 587):
        self.smtp_server = smtp_server
        self.smtp_port = smtp_port
        self.email_username = os.getenv("EMAIL_USERNAME")
        self.email_password = os.getenv("EMAIL_PASSWORD")

    def send_email_notification(self, 
                              to_emails: List[str], 
                              subject: str, 
                              message: str, 
                              html_message: Optional[str] = None) -> bool:
        """Send email notification to specified recipients."""
        try:
            # Create message
            msg = MIMEMultipart('alternative')
            msg['From'] = self.email_username
            msg['To'] = ', '.join(to_emails)
            msg['Subject'] = subject

            # Add text part
            text_part = MIMEText(message, 'plain')
            msg.attach(text_part)

            # Add HTML part if provided
            if html_message:
                html_part = MIMEText(html_message, 'html')
                msg.attach(html_part)

            # Send email
            with smtplib.SMTP(self.smtp_server, self.smtp_port) as server:
                server.starttls()
                server.login(self.email_username, self.email_password)
                server.send_message(msg)

            return True
        except Exception as e:
            print(f"Failed to send email: {str(e)}")
            return False

    def send_match_notification(self, 
                              candidate_email: str, 
                              job_title: str, 
                              company_name: str, 
                              match_percentage: float) -> bool:
        """Send job match notification to candidate."""
        subject = f"New Job Match: {job_title} at {company_name}"
        
        message = f"""
Dear Candidate,

We found a great job match for you!

Job Title: {job_title}
Company: {company_name}
Match Percentage: {match_percentage:.1f}%

This position aligns well with your skills and experience. We encourage you to apply!

Best regards,
TalentMatch NLP Team
        """
        
        html_message = f"""
        <html>
        <body>
            <h2>New Job Match Found!</h2>
            <p>Dear Candidate,</p>
            <p>We found a great job match for you!</p>
            
            <div style="background-color: #f0f8ff; padding: 15px; border-radius: 5px; margin: 20px 0;">
                <h3>{job_title}</h3>
                <p><strong>Company:</strong> {company_name}</p>
                <p><strong>Match Percentage:</strong> <span style="color: #28a745; font-weight: bold;">{match_percentage:.1f}%</span></p>
            </div>
            
            <p>This position aligns well with your skills and experience. We encourage you to apply!</p>
            
            <p>Best regards,<br>
            <strong>TalentMatch NLP Team</strong></p>
        </body>
        </html>
        """
        
        return self.send_email_notification([candidate_email], subject, message, html_message)

    def send_admin_notification(self, 
                              admin_email: str, 
                              notification_type: str, 
                              details: str) -> bool:
        """Send notification to admin."""
        subject = f"TalentMatch NLP - {notification_type}"
        
        message = f"""
Admin Notification

Type: {notification_type}
Details: {details}

Timestamp: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

TalentMatch NLP System
        """
        
        return self.send_email_notification([admin_email], subject, message)

# SMS notification placeholder (would require SMS service integration)
class SMSNotificationManager:
    def __init__(self, api_key: str = None, api_secret: str = None):
        self.api_key = api_key or os.getenv("SMS_API_KEY")
        self.api_secret = api_secret or os.getenv("SMS_API_SECRET")

    def send_sms_notification(self, phone_number: str, message: str) -> bool:
        """Send SMS notification. This is a placeholder implementation."""
        # In a real implementation, you would integrate with services like:
        # - Twilio
        # - AWS SNS
        # - Nexmo/Vonage
        # - etc.
        
        print(f"SMS to {phone_number}: {message}")
        print("Note: SMS functionality requires integration with an SMS service provider.")
        return True

