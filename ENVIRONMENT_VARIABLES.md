# Environment Variables

These variables configure the backend services and security. Create `backend/.env` using the placeholders in [backend/.env.example](backend/.env.example).

## Required (Backend)
- `DB_HOST`: PostgreSQL host
- `DB_PORT`: PostgreSQL port (default `5432`)
- `DB_NAME`: Database name
- `DB_USER`: Database user
- `DB_PASSWORD`: Database password
- `SECRET_KEY`: Flask app secret (sessions, signing)
- `JWT_SECRET_KEY`: JWT signing key

## Optional (Email)
- `MAIL_SERVER`: SMTP server (e.g., `smtp.gmail.com`)
- `MAIL_PORT`: SMTP port (e.g., `587`)
- `MAIL_USE_TLS`: `True` or `False`
- `MAIL_USERNAME`: SMTP username
- `MAIL_PASSWORD`: SMTP password
- `MAIL_DEFAULT_SENDER`: From address (e.g., `noreply@attendance.com`)

## Optional (Frontend)
- `FRONTEND_URL`: Client URL for email links (default `http://localhost:3000`)

## References
- Configuration: [backend/config.py](backend/config.py)
- App setup: [backend/app.py](backend/app.py)
- Email service: [backend/email_service.py](backend/email_service.py)
