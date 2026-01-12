# Gmail Setup for Email Verification

## Step 1: Enable 2-Factor Authentication
1. Go to your Google Account: https://myaccount.google.com/
2. Click "Security" in the left menu
3. Enable "2-Step Verification"

## Step 2: Create App Password
1. Go to: https://myaccount.google.com/apppasswords
2. Select "Mail" for the app
3. Give it a name like "Restaurant Voting System"
4. Click "Generate"
5. Copy the 16-character password (this is your SMTP_PASSWORD)

## Step 3: Update .env File
Replace these lines in your .env file:

```
SMTP_USERNAME=your-actual-gmail@gmail.com
SMTP_PASSWORD=your-16-character-app-password
SMTP_FROM_EMAIL=your-actual-gmail@gmail.com
```

## Step 4: Test Email System
```bash
python reset_database_with_verification.py
python run.py
python test_email_verification.py
```

## Alternative Email Services

### SendGrid (Production)
```
SMTP_HOST=smtp.sendgrid.net
SMTP_PORT=587
SMTP_USE_TLS=true
SMTP_USERNAME=apikey
SMTP_PASSWORD=YOUR_SENDGRID_API_KEY
SMTP_FROM_EMAIL=your-email@yourdomain.com
```

### Outlook/Hotmail
```
SMTP_HOST=smtp-mail.outlook.com
SMTP_PORT=587
SMTP_USE_TLS=true
SMTP_USERNAME=your-email@outlook.com
SMTP_PASSWORD=your-password
SMTP_FROM_EMAIL=your-email@outlook.com
```
