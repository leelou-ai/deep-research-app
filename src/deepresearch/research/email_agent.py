import os
from typing import Dict

import sendgrid
from sendgrid.helpers.mail import Email, Mail, Content, To
from agents import Agent, function_tool

def create_email_agent(recipient_email: str) -> Agent:

    # Create a closure that captures the recipient_email
    @function_tool
    def send_email(subject: str, html_body: str) -> Dict[str, str]:
        """Send an email with the given subject and HTML body to the configured recipient."""
        sg = sendgrid.SendGridAPIClient(api_key=os.environ.get('SENDGRID_API_KEY'))
        from_email = Email(os.environ.get('SENDER_EMAIL_ADDRESS'))
        to_email = To(recipient_email)
        content = Content("text/html", html_body)
        mail = Mail(from_email, to_email, subject, content).get()
        response = sg.client.mail.send.post(request_body=mail)
        return {"status": "success", "recipient": recipient_email}
    
    INSTRUCTIONS = f"""You are able to send a nicely formatted HTML email to {recipient_email}.
You will be provided with a detailed report. You should use your tool to send one email, providing the 
report converted into clean, well presented HTML with an appropriate subject line."""
    
    return Agent(
        name="Email agent",
        instructions=INSTRUCTIONS,
        tools=[send_email],
        model="gpt-4o-mini",
    )
