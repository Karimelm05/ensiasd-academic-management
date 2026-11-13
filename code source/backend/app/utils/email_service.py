"""
Email service for sending credentials and notifications
"""
from flask import current_app
from flask_mail import Mail, Message
import logging

mail = Mail()

def init_mail(app):
    """Initialize Flask-Mail with the app"""
    mail.init_app(app)
    
    # Suppress verbose SMTP debug output
    logging.getLogger('flask_mail').setLevel(logging.WARNING)
    
    app.logger.info("Email service initialized")


def send_credentials_email(email, name, password, role="user"):
    """
    Send credentials email to a new user
    
    Args:
        email (str): Recipient email address
        name (str): User's full name
        password (str): Temporary password
        role (str): User role (admin, professor, student)
    
    Returns:
        bool: True if email sent successfully, False otherwise
    """
    try:
        subject = f"Welcome to Scheduler System - Your {role.title()} Credentials"
        
        # HTML email body
        html_body = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <style>
                body {{ font-family: Arial, sans-serif; line-height: 1.6; color: #333; }}
                .container {{ max-width: 600px; margin: 0 auto; padding: 20px; }}
                .header {{ background-color: #4F46E5; color: white; padding: 20px; text-align: center; border-radius: 5px 5px 0 0; }}
                .content {{ background-color: #f9f9f9; padding: 30px; border-radius: 0 0 5px 5px; }}
                .credentials {{ background-color: white; padding: 20px; border-left: 4px solid #4F46E5; margin: 20px 0; }}
                .credential-item {{ margin: 10px 0; }}
                .label {{ font-weight: bold; color: #4F46E5; }}
                .warning {{ background-color: #FEF3C7; border-left: 4px solid #F59E0B; padding: 15px; margin: 20px 0; }}
                .footer {{ text-align: center; color: #666; margin-top: 30px; font-size: 12px; }}
            </style>
        </head>
        <body>
            <div class="container">
                <div class="header">
                    <h1>Welcome to Scheduler System</h1>
                </div>
                <div class="content">
                    <p>Hello <strong>{name}</strong>,</p>
                    
                    <p>Your {role} account has been successfully created. Below are your login credentials:</p>
                    
                    <div class="credentials">
                        <div class="credential-item">
                            <span class="label">Email:</span> {email}
                        </div>
                        <div class="credential-item">
                            <span class="label">Temporary Password:</span> <code>{password}</code>
                        </div>
                        <div class="credential-item">
                            <span class="label">Role:</span> {role.title()}
                        </div>
                    </div>
                    
                    <div class="warning">
                        <strong>⚠️ Important:</strong> Please change your password after your first login for security reasons.
                    </div>
                    
                    <p>You can now access the system using these credentials.</p>
                    
                    <p>If you have any questions or didn't request this account, please contact the system administrator immediately.</p>
                    
                    <p>Best regards,<br>
                    <strong>Scheduler System Team</strong></p>
                </div>
                <div class="footer">
                    <p>This is an automated message. Please do not reply to this email.</p>
                    <p>&copy; 2025 Scheduler System. All rights reserved.</p>
                </div>
            </div>
        </body>
        </html>
        """
        
        # Plain text version
        text_body = f"""
        Welcome to Scheduler System
        
        Hello {name},
        
        Your {role} account has been successfully created. Below are your login credentials:
        
        Email: {email}
        Temporary Password: {password}
        Role: {role.title()}
        
        IMPORTANT: Please change your password after your first login for security reasons.
        
        You can now access the system using these credentials.
        
        If you have any questions or didn't request this account, please contact the system administrator immediately.
        
        Best regards,
        Scheduler System Team
        
        ---
        This is an automated message. Please do not reply to this email.
        """
        
        msg = Message(
            subject=subject,
            recipients=[email],
            body=text_body,
            html=html_body
        )
        
        mail.send(msg)
        current_app.logger.info(f"Credentials email sent successfully to {email} ({role})")
        return True
        
    except Exception as e:
        current_app.logger.error(f"Failed to send email to {email}: {str(e)}")
        return False


def send_password_reset_email(email, name, reset_link):
    """
    Send password reset email
    
    Args:
        email (str): Recipient email address
        name (str): User's full name
        reset_link (str): Password reset link
    
    Returns:
        bool: True if email sent successfully, False otherwise
    """
    try:
        subject = "Password Reset Request - Scheduler System"
        
        html_body = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <style>
                body {{ font-family: Arial, sans-serif; line-height: 1.6; color: #333; }}
                .container {{ max-width: 600px; margin: 0 auto; padding: 20px; }}
                .header {{ background-color: #4F46E5; color: white; padding: 20px; text-align: center; border-radius: 5px 5px 0 0; }}
                .content {{ background-color: #f9f9f9; padding: 30px; border-radius: 0 0 5px 5px; }}
                .button {{ display: inline-block; background-color: #4F46E5; color: white; padding: 12px 30px; text-decoration: none; border-radius: 5px; margin: 20px 0; }}
                .warning {{ background-color: #FEF3C7; border-left: 4px solid #F59E0B; padding: 15px; margin: 20px 0; }}
                .footer {{ text-align: center; color: #666; margin-top: 30px; font-size: 12px; }}
            </style>
        </head>
        <body>
            <div class="container">
                <div class="header">
                    <h1>Password Reset Request</h1>
                </div>
                <div class="content">
                    <p>Hello <strong>{name}</strong>,</p>
                    
                    <p>We received a request to reset your password. Click the button below to reset it:</p>
                    
                    <center>
                        <a href="{reset_link}" class="button">Reset Password</a>
                    </center>
                    
                    <p>Or copy and paste this link into your browser:</p>
                    <p><code>{reset_link}</code></p>
                    
                    <div class="warning">
                        <strong>⚠️ Important:</strong> This link will expire in 1 hour. If you didn't request a password reset, please ignore this email.
                    </div>
                    
                    <p>Best regards,<br>
                    <strong>Scheduler System Team</strong></p>
                </div>
                <div class="footer">
                    <p>This is an automated message. Please do not reply to this email.</p>
                </div>
            </div>
        </body>
        </html>
        """
        
        text_body = f"""
        Password Reset Request
        
        Hello {name},
        
        We received a request to reset your password. Use the link below to reset it:
        
        {reset_link}
        
        IMPORTANT: This link will expire in 1 hour. If you didn't request a password reset, please ignore this email.
        
        Best regards,
        Scheduler System Team
        """
        
        msg = Message(
            subject=subject,
            recipients=[email],
            body=text_body,
            html=html_body
        )
        
        mail.send(msg)
        current_app.logger.info(f"Password reset email sent successfully to {email}")
        return True
        
    except Exception as e:
        current_app.logger.error(f"Failed to send password reset email to {email}: {str(e)}")
        return False
