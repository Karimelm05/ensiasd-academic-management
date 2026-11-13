# Email Service Setup Guide

## Overview
The application now includes an email service that automatically sends credentials to users when their accounts are created (Admin, Professor, Student).

## Email Configuration

### 1. Install Dependencies
```bash
cd backend
pip install Flask-Mail==0.9.1
```

Or install all requirements:
```bash
pip install -r requirements.txt
```

### 2. Configure Email Settings

Copy the `.env.example` to `.env` and update the email settings:

```env
# Email Configuration
MAIL_SERVER='smtp.gmail.com'
MAIL_PORT=587
MAIL_USE_TLS=True
MAIL_USE_SSL=False
MAIL_USERNAME='your-email@gmail.com'
MAIL_PASSWORD='your-app-password'
MAIL_DEFAULT_SENDER='your-email@gmail.com'
```

### 3. Gmail Setup (Recommended)

If using Gmail:

1. **Enable 2-Factor Authentication** on your Google account
2. **Generate an App Password**:
   - Go to: https://myaccount.google.com/apppasswords
   - Select "Mail" and your device
   - Copy the generated 16-character password
   - Use this password in `MAIL_PASSWORD` (without spaces)

Example `.env`:
```env
MAIL_SERVER='smtp.gmail.com'
MAIL_PORT=587
MAIL_USE_TLS=True
MAIL_USE_SSL=False
MAIL_USERNAME='scheduler.system@gmail.com'
MAIL_PASSWORD='abcd efgh ijkl mnop'  # Your 16-char app password
MAIL_DEFAULT_SENDER='scheduler.system@gmail.com'
```

### 4. Alternative Email Providers

#### Outlook/Hotmail
```env
MAIL_SERVER='smtp-mail.outlook.com'
MAIL_PORT=587
MAIL_USE_TLS=True
MAIL_USERNAME='your-email@outlook.com'
MAIL_PASSWORD='your-password'
```

#### SendGrid (Recommended for Production)
```env
MAIL_SERVER='smtp.sendgrid.net'
MAIL_PORT=587
MAIL_USE_TLS=True
MAIL_USERNAME='apikey'
MAIL_PASSWORD='your-sendgrid-api-key'
```

#### Custom SMTP Server
```env
MAIL_SERVER='mail.yourdomain.com'
MAIL_PORT=587
MAIL_USE_TLS=True
MAIL_USERNAME='no-reply@yourdomain.com'
MAIL_PASSWORD='your-password'
```

## Usage

### Creating First Admin
```bash
cd backend
python -m scripts.create_admin
```

The script will:
1. Prompt for admin details (name, email, department)
2. Generate a secure temporary password
3. Create the admin account
4. Send credentials via email (if enabled)

### Creating Professors
When creating a professor via API:

```json
{
  "first_name": "Ahmed",
  "last_name": "Benali",
  "email": "a.benali@university.ma",
  "grade": "Professeur Assistant",
  "professor_type_id": 1,
  "send_welcome_email": true  // Set to false to skip email
}
```

### Creating Students
When creating a student via API:

```json
{
  "first_name": "Fatima",
  "last_name": "El Amrani",
  "email": "f.elamrani@university.ma",
  "major_id": 1,
  "send_welcome_email": true  // Set to false to skip email
}
```

## Email Templates

The service includes professionally designed HTML email templates with:
- Responsive design
- Branded header
- Clear credential display
- Security warnings
- Plain text fallback

### Email Structure
```
Subject: Welcome to Scheduler System - Your [Role] Credentials

Content:
- Welcome message
- Login credentials (email + temporary password)
- Role information
- Security warning to change password
- Support information
```

## Testing Email Service

### 1. Test Email Configuration
```python
from app import create_app
from app.utils.email_service import send_credentials_email

app = create_app()
with app.app_context():
    result = send_credentials_email(
        email='test@example.com',
        name='Test User',
        password='TempPass123!',
        role='admin'
    )
    print('Email sent:', result)
```

### 2. Check Logs
All email operations are logged in `.logs.txt`:
```
2025-12-21 22:30:15.123 | INFO | email_service:send_credentials_email:89 - Credentials email sent successfully to user@example.com (professor)
```

### 3. Common Issues

#### Email Not Sending
- Check SMTP credentials in `.env`
- Verify Gmail App Password (not regular password)
- Check firewall/antivirus blocking port 587
- Review logs for error messages

#### Gmail "Less Secure Apps" Error
- **Solution**: Use App Password instead of account password
- Enable 2FA first, then generate App Password

#### Email Goes to Spam
- Use a verified sender domain
- Consider using SendGrid or similar service for production
- Add SPF/DKIM records to your domain

## Security Best Practices

1. **Never commit `.env` file** - Keep credentials secret
2. **Use App Passwords** for Gmail, not account passwords
3. **Rotate passwords** regularly
4. **Use environment-specific configs** (dev/staging/prod)
5. **Monitor email logs** for unauthorized attempts
6. **Rate limit** email sending to prevent abuse

## Production Recommendations

For production deployment, consider:

1. **Professional Email Service**:
   - SendGrid (99%+ deliverability)
   - AWS SES (cost-effective, scalable)
   - Mailgun (developer-friendly)

2. **Email Queue**:
   - Use Celery or RQ for async email sending
   - Prevent blocking API requests

3. **Email Tracking**:
   - Track open rates
   - Monitor bounces
   - Log delivery status

4. **Templates**:
   - Use Jinja2 templates for maintainability
   - Support multiple languages
   - A/B test subject lines

## Troubleshooting

### Viewing Sent Emails (Development)
If you want to see emails without actually sending them, use:

```bash
pip install mailtrap
```

Update `.env`:
```env
MAIL_SERVER='smtp.mailtrap.io'
MAIL_PORT=2525
MAIL_USERNAME='your-mailtrap-username'
MAIL_PASSWORD='your-mailtrap-password'
```

All emails will be captured in Mailtrap's inbox for testing.

## API Response Examples

### Successful Email
```json
{
  "message": "Professor created successfully",
  "professor": {
    "id": 1,
    "email": "a.benali@university.ma",
    "temporary_password": "xK9#mP2$wL5@"
  },
  "notification": "Welcome email sent successfully"
}
```

### Email Disabled
```json
{
  "notification": "Email not sent (send_welcome_email=false)"
}
```

### Email Failed
```json
{
  "notification": "Failed to send welcome email"
}
```

## Support

For issues or questions:
1. Check application logs in `.logs.txt`
2. Verify email configuration in `.env`
3. Test SMTP connection manually
4. Review Flask-Mail documentation: https://pythonhosted.org/Flask-Mail/

## Next Steps

- [ ] Configure production email service
- [ ] Set up email templates repository
- [ ] Implement password reset via email
- [ ] Add email verification for new accounts
- [ ] Create email notification preferences
