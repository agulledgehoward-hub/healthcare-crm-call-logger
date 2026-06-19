# Healthcare CRM Call Logger Assistant

**Name:** `healthcare-crm-assist`

**Version:** 1.0.0

**Description:** Claude Code skill providing command automation and quick file access for the healthcare CRM call logger project. Streamlines development workflows with shortcuts to common tasks and essential project files.

## Overview

This skill enhances Claude Code integration with the healthcare CRM call logger by providing:
- Quick commands for common development tasks
- Easy access to key project files and configuration
- Automated setup and database management helpers
- Call logging workflow shortcuts
- API and integration utilities

## Capabilities

### File Access Commands

Quick shortcuts to navigate and modify key project files:

- **`/call-models`** - Open call logging data models
- **`/contact-models`** - Open contact management models  
- **`/api-views`** - Open API view definitions
- **`/settings`** - Open environment and project settings
- **`/requirements`** - View and manage dependencies
- **`/middleware`** - Open middleware configuration
- **`/migrations`** - Access database migration files
- **`/tests`** - Open test suite

### Command Automation

Common development workflows:

- **`/dev-setup`** - Run full development environment setup
  - Creates virtual environment
  - Installs dependencies
  - Configures environment
  - Initializes database
  
- **`/run-server`** - Start development server with debugging
  - Runs `python manage.py runserver`
  - Enables verbose logging
  
- **`/run-tests`** - Execute test suite
  - Runs all tests with coverage
  - Generates coverage report
  
- **`/check-quality`** - Run code quality checks
  - Executes flake8 and black
  - Reports style violations
  
- **`/migrate`** - Run database migrations
  - Applies pending migrations
  - Reports migration status
  
- **`/create-migration`** - Generate new migration
  - Creates migration for model changes
  - Supports custom migration names

### File Management

Quickly work with newly added files:

- **`/add-model`** - Create new model in call logger
  - Template for HIPAA-compliant models
  - Auto-registers in admin
  
- **`/add-view`** - Create new API view
  - Includes authentication checks
  - Adds serializer stubs
  
- **`/add-serializer`** - Create DRF serializer
  - Includes validation patterns
  - HIPAA compliance checks built-in
  
- **`/add-test`** - Create test file for new feature
  - Includes auth and permission tests
  - Database transaction handling

### Integration Helpers

CRM and telephony integration:

- **`/test-call-log`** - Create test call record via API
  - Simulates inbound/outbound call logging
  - Includes call notes and outcomes
  
- **`/test-contact-link`** - Test contact association
  - Links test calls to contacts
  - Validates audit trail
  
- **`/export-calls`** - Generate call report
  - Exports to CSV/PDF
  - Date range filtering
  
- **`/audit-log`** - View system audit trail
  - Recent access logs
  - Data modification history

## Usage Examples

### Setup New Development Environment
```
/dev-setup
```
Creates virtual environment, installs dependencies, configures `.env`, runs migrations, and validates database connection.

### Access Call Model
```
/call-models
```
Opens the call logging model definition, showing all fields, relationships, and HIPAA compliance decorators.

### Run Tests with Coverage
```
/run-tests --coverage
```
Executes test suite and displays coverage report for call logging and contact management modules.

### Create New Call Status Serializer
```
/add-serializer call_status
```
Generates new serializer in `serializers/` directory with validation for call status transitions.

### Generate Call Report for Date Range
```
/export-calls --start 2024-01-01 --end 2024-01-31
```
Creates CSV export of all calls in date range with patient identifiers anonymized per HIPAA.

### Check Code Quality
```
/check-quality
```
Runs flake8 and black on entire codebase, reports violations and style issues.

## Integration Points

### Django Application
- Works with Django 3.8+ management commands
- Supports all custom management commands
- Integrates with project settings and configurations

### API Framework
- Compatible with Django REST Framework serializers and viewsets
- Includes authentication and permission helpers
- Supports token and session-based auth

### Database
- PostgreSQL, MySQL, SQLite support
- Migration management and validation
- Audit trail tracking for compliance

### CRM Integration
- Facilitates VoIP system integration testing
- Contact and patient record linking
- Call outcome tracking and reporting

## Requirements

- Python 3.8+
- Django 3.2+
- Django REST Framework 3.12+
- Project dependencies from `requirements.txt`

## Configuration

Add to `.claude/settings.json` to enable automatic commands:

```json
{
  "skills": {
    "healthcare-crm-assist": {
      "autoCommands": true,
      "quickAccess": true,
      "fileTemplates": true
    }
  }
}
```

## Keyboard Shortcuts (Optional)

Suggested key bindings for frequent use:

- `Ctrl+K H` - Open healthcare CRM file menu
- `Ctrl+K T` - Run test suite  
- `Ctrl+K S` - Start dev server
- `Ctrl+K M` - Create migration

## Compliance & Security

All commands respect:
- **HIPAA Requirements**: Handles PHI with appropriate encryption and logging
- **Audit Trails**: All database operations logged
- **Access Control**: Role-based permission validation
- **Data Encryption**: Sensitive fields encrypted at rest

## Troubleshooting

### Virtual Environment Issues
```
/dev-setup --reset
```
Clears and recreates virtual environment, useful if dependencies conflict.

### Database Connection Errors
```
/migrate --check
```
Validates database connection and migration status without applying changes.

### Import Errors
```
/check-quality --fix
```
Auto-fixes import sorting and style violations.

## Support & Contributing

Report issues and feature requests via GitHub issues. For skill improvements, submit pull requests with:
- Use case description
- Command definition changes
- Test coverage for new commands

## Version History

### 1.0.0 (Initial Release)
- File access shortcuts for core models and views
- Development workflow automation (setup, testing, migrations)
- File management templates for common patterns
- Integration helpers for call logging workflows
- HIPAA compliance support in all operations

## Related Documentation

- [Healthcare CRM Call Logger README](./README.md)
- [Django Management Commands](https://docs.djangoproject.com/en/stable/ref/django-admin/)
- [Django REST Framework](https://www.django-rest-framework.org/)
- [HIPAA Compliance Guide](./docs/hipaa-compliance.md)

---

**Last Updated:** 2024
**Maintained By:** Healthcare CRM Team
**License:** MIT
