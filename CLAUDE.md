# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

**Healthcare CRM Call Logger** is a Django-based call logging and management system for healthcare organizations. It enables tracking, documentation, and analysis of patient and administrative calls within CRM workflows, with built-in HIPAA compliance and security features.

### Key Characteristics
- **Type**: Web application (Django backend, potentially React/Vue frontend)
- **Language**: Python 3.8+
- **Primary Use**: Healthcare facility operations
- **Compliance**: HIPAA-required healthcare data protection
- **Database Support**: PostgreSQL (prod), MySQL, SQLite (dev)

## Development Setup

### Initial Setup
```bash
# Create and activate virtual environment
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Create .env file from template
cp .env.example .env
# Edit .env with your database and system credentials

# Initialize database
python manage.py migrate

# Create superuser (if needed)
python manage.py createsuperuser
```

### Running the Application
```bash
# Development server
python manage.py runserver

# Production: Use gunicorn or equivalent WSGI server
```

## Common Development Commands

### Testing
```bash
# Run all tests
python manage.py test

# Run tests for specific app
python manage.py test app_name

# Run with verbose output
python manage.py test --verbosity=2

# Run specific test class or method
python manage.py test app_name.tests.TestClassName.test_method_name
```

### Code Quality
```bash
# Lint with flake8
flake8 .

# Format with black
black .
black --check .  # Check without modifying

# Type checking (if using mypy)
mypy .

# Run development dependencies
pip install -r requirements-dev.txt
```

### Database Management
```bash
# Create migrations
python manage.py makemigrations

# Apply migrations
python manage.py migrate

# Show migration SQL without applying
python manage.py sqlmigrate app_name migration_number

# Rollback migrations
python manage.py migrate app_name zero
```

### Utilities
```bash
# Django shell
python manage.py shell

# Collect static files (production)
python manage.py collectstatic --noinput

# Create new Django app
python manage.py startapp app_name
```

## Architecture Overview

### Django Application Structure
The project follows Django's modular architecture with apps (Django packages) organized by domain:

- **Core apps** (call logging, contact management): Handle domain logic
- **API layer**: REST endpoints for call operations, contacts, reports
- **Security/Auth**: Role-based access control, HIPAA compliance features
- **Database models**: Call records, contact information, audit logs
- **Utilities**: Encryption, audit logging, data retention management

### Critical Security Considerations

**HIPAA Compliance (Non-Negotiable)**
- All patient data must be encrypted at rest and in transit (TLS 1.2+)
- Call recordings stored in secure, access-controlled locations
- Audit logging for all data access and modifications
- No PHI (Protected Health Information) in logs, error messages, or comments
- PII should be encrypted in the database
- Session timeouts and strong authentication required

**Key Security Features to Implement/Maintain**
- Role-based access control (RBAC) for team members
- Data retention policies with automatic purging
- Encryption for sensitive fields (patient names, numbers, recordings)
- Complete audit trail tracking who accessed what and when
- Secure storage for call recordings outside main database
- API authentication with token-based approach

### Configuration Management

**Environment Variables** (required in `.env`):
```
DATABASE_URL=postgresql://user:password@localhost/dbname
SECRET_KEY=your-secret-key-here
DEBUG=False  # ALWAYS False in production
ALLOWED_HOSTS=yourdomain.com,api.yourdomain.com
CALL_RECORDING_PATH=/secure/path/to/recordings
HIPAA_COMPLIANCE_MODE=True
```

**Database Considerations**
- PostgreSQL recommended for production (better for HIPAA audit requirements)
- Migrations tracked in version control
- Never commit `.env` or database dumps with real data

## Important Development Guidelines

### Healthcare Data Handling
1. **Never log PHI**: Avoid logging patient names, phone numbers, medical conditions
2. **Encryption by default**: All patient-related data should be encrypted
3. **Audit everything**: Track all data access for compliance verification
4. **Data minimization**: Only collect necessary information
5. **Retention policies**: Implement automatic deletion of old call records per policy

### Code Organization
- Django apps should be single-responsibility (e.g., `calls`, `contacts`, `analytics`)
- Models in `models.py`, views in `views.py`, serializers in `serializers.py`
- Create `admin.py` for Django admin interface (useful for development)
- Use `signals.py` for cross-cutting concerns like audit logging
- Place utility functions in `utils.py` or dedicated utility modules

### Testing Requirements
- Unit tests for all business logic
- Integration tests for API endpoints
- Security-focused tests (auth, data access controls)
- No production data in test fixtures

### API Design
- REST API endpoints for CRUD operations on calls, contacts, reports
- Token-based authentication (JWT or DRF tokens)
- Input validation on all endpoints
- Proper HTTP status codes (201 for create, 204 for no content, etc.)
- Consistent error response format

## Git Workflow

- **Main branch** (`main`): Production-ready code
- **Feature branches**: Named descriptively (`feature/call-analytics`, `fix/recording-storage`)
- **Commit messages**: Clear, concise descriptions of changes
- **PRs required**: All changes go through pull request for review

## Key Files and Directories (When Populated)

```
healthcare-crm-call-logger/
├── README.md                 # User-facing documentation
├── CLAUDE.md                 # This file
├── requirements.txt          # Python dependencies
├── requirements-dev.txt      # Development dependencies
├── manage.py                 # Django management script
├── .env.example              # Environment variable template
├── .gitignore                # Git ignore rules
│
├── config/                   # Django project settings
│   ├── settings.py           # Project configuration
│   ├── urls.py              # URL routing
│   ├── wsgi.py              # Production WSGI app
│   └── asgi.py              # Async support (if needed)
│
├── calls/                    # Call logging app
│   ├── models.py            # Call and related data models
│   ├── views.py             # View logic
│   ├── serializers.py       # API serializers
│   ├── tests.py             # Call app tests
│   └── migrations/          # Database schema changes
│
├── contacts/                # Contact management app
│   ├── models.py            # Contact models
│   ├── views.py             # Contact views
│   └── tests.py
│
├── api/                     # API layer
│   ├── urls.py              # API endpoint routes
│   ├── permissions.py       # Custom permissions
│   └── filters.py           # Query filtering logic
│
├── analytics/               # Reporting and analytics
│   ├── models.py
│   ├── views.py
│   └── tests.py
│
└── tests/                   # Integration tests
    └── test_*.py            # Test files
```

## Common Tasks and Solutions

### Adding a New Feature
1. Create Django app: `python manage.py startapp feature_name`
2. Define models in `models.py`
3. Create migrations: `python manage.py makemigrations`
4. Write tests before implementation
5. Implement views and serializers
6. Add URL routes
7. Update admin interface if needed

### Working with Call Records
- Call records are the core entity; they link contacts, timestamps, and outcomes
- Always validate HIPAA compliance when modifying call fields
- Recording files should be stored separately with access controls

### Database Migrations
- Always generate migrations for model changes: `python manage.py makemigrations`
- Review migration files before committing
- Never modify existing migrations without good reason
- Test migrations locally before deploying

## Debugging and Troubleshooting

**Django Shell** for quick testing:
```bash
python manage.py shell
from calls.models import Call
Call.objects.all()
```

**Check Settings**:
```bash
python manage.py diffsettings  # Compare with default Django settings
```

## Performance Considerations

- Use database indexes on frequently queried fields (contact_id, call_date)
- Implement query optimization with `select_related()` and `prefetch_related()`
- Cache call analytics results if queries are slow
- Use pagination for large result sets in API endpoints
- Consider async task queue (Celery) for long-running operations like report generation

## Deployment Checklist

Before deploying to production:
- [ ] `DEBUG=False` in settings
- [ ] Strong `SECRET_KEY` configured
- [ ] Database backups configured and tested
- [ ] HTTPS/TLS enabled
- [ ] All migrations applied to production database
- [ ] Static files collected
- [ ] HIPAA audit logging verified
- [ ] Access controls tested
- [ ] Data encryption verified for sensitive fields
