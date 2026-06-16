# Healthcare CRM Call Logger

A comprehensive call logging and management system designed for healthcare organizations to track, document, and analyze patient and administrative calls within their CRM workflow.

## Features

- **Call Logging**: Automatically capture and log incoming and outgoing calls
- **Call Recording**: Optional call recording with secure storage
- **Call Notes**: Detailed note-taking during and after calls
- **Contact Management**: Integrated contact directory with patient information
- **Call Analytics**: Track call duration, frequency, and outcomes
- **Caller Identification**: Identify callers and link to patient records
- **Call History**: Complete audit trail of all communications
- **Integration**: Seamless integration with existing CRM systems

## Requirements

- Python 3.8 or higher
- Healthcare facility HIPAA compliance standards
- Secure database storage
- VoIP or telephony system integration

## Installation

### From Source

1. Clone the repository:
```bash
git clone https://github.com/agulledgehoward-hub/healthcare-crm-call-logger.git
cd healthcare-crm-call-logger
```

2. Create a virtual environment:
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

4. Configure your environment:
```bash
cp .env.example .env
# Edit .env with your database and system credentials
```

5. Initialize the database:
```bash
python manage.py migrate
```

6. Start the application:
```bash
python manage.py runserver
```

## Configuration

### Environment Variables

Key environment variables to configure:

- `DATABASE_URL`: Connection string for your database
- `SECRET_KEY`: Django secret key for security
- `DEBUG`: Enable debug mode (False in production)
- `ALLOWED_HOSTS`: Comma-separated list of allowed hostnames
- `CALL_RECORDING_PATH`: Directory for storing call recordings
- `HIPAA_COMPLIANCE_MODE`: Enable HIPAA security features

### Database

This application supports:
- PostgreSQL (recommended for production)
- MySQL
- SQLite (development only)

## Usage

### Logging a Call

1. Navigate to the Call Logger dashboard
2. Click "New Call"
3. Select or search for the contact
4. Fill in call details:
   - Call type (inbound/outbound)
   - Duration
   - Call notes
   - Outcome
5. Save the call record

### Viewing Call History

- Access the Call History page to view all logged calls
- Filter by date, contact, or call type
- Search for specific calls by keywords

### Generating Reports

- Use the Analytics dashboard for call volume reports
- Export call logs in CSV or PDF format
- View performance metrics and trends

## API

The application provides REST API endpoints for:
- Creating and retrieving call records
- Managing contacts
- Generating call reports
- Accessing call history

### Example API Request

```bash
curl -X POST http://localhost:8000/api/calls/ \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -d '{
    "contact_id": 123,
    "duration": 300,
    "call_type": "inbound",
    "notes": "Patient discussed appointment scheduling"
  }'
```

## Security & Compliance

- **HIPAA Compliance**: Built-in features for healthcare data protection
- **Encryption**: All call records and personal data are encrypted at rest
- **Access Control**: Role-based access control for team members
- **Audit Logging**: Complete audit trail of all system access and data modifications
- **Data Retention**: Configurable retention policies for call records

## Contributing

Contributions are welcome! Please follow these steps:

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/your-feature`)
3. Commit your changes (`git commit -m 'Add your feature'`)
4. Push to the branch (`git push origin feature/your-feature`)
5. Open a Pull Request

### Development Setup

1. Install development dependencies:
```bash
pip install -r requirements-dev.txt
```

2. Run tests:
```bash
python manage.py test
```

3. Check code quality:
```bash
flake8 .
black --check .
```

## Support

For issues and feature requests, please create an issue in the GitHub repository.

For support, contact: support@healthcarecrmcalllogger.com

## License

This project is licensed under the MIT License - see the LICENSE file for details.

## Changelog

### Version 1.0.0 (Initial Release)
- Initial release with core call logging functionality
- Contact management system
- Basic call analytics
- HIPAA compliance features

---

**Note**: This application handles sensitive healthcare information. Ensure proper security measures and compliance with applicable healthcare regulations in your jurisdiction before deployment.
