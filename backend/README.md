# NASA Deceased-Benefit Claims Processing Backend

A comprehensive fraud detection and claims processing system for the National Agency for Social Security Administration (NASA).

## Features

- **9-Stage Processing Pipeline**: Automated claim validation, verification, and decision-making
- **Fraud Detection**: Combined rule-based and AI-powered fraud scoring
- **Audit Logging**: Complete traceability for compliance and investigations
- **JWT Authentication**: Secure API with role-based access control
- **Mock Registry**: Simulated external civil registry for testing

## Technology Stack

- **FastAPI**: Modern, high-performance Python web framework
- **Supabase**: PostgreSQL database with real-time capabilities
- **Scikit-learn**: Machine learning for fraud pattern detection
- **JWT**: Secure token-based authentication

## Project Structure

```
backend/
├── app/
│   ├── api/                 # API endpoints
│   ├── auth/                # Authentication & authorization
│   ├── models/              # Data models
│   ├── schemas/             # Request/response schemas
│   ├── services/            # Business logic (9-stage pipeline)
│   ├── external/            # External service clients
│   ├── ml/                  # Machine learning models
│   └── utils/               # Utilities and constants
├── migrations/              # Database migrations
├── ml_data/                 # ML training data and models
└── tests/                   # Test suite
```

## Setup Instructions

### 1. Prerequisites

- Python 3.10+
- Supabase account
- Virtual environment tool (venv, conda, etc.)

### 2. Installation

```bash
# Create virtual environment
python -m venv venv

# Activate virtual environment
# Windows:
venv\Scripts\activate
# Linux/Mac:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### 3. Environment Configuration

```bash
# Copy example environment file
cp .env.example .env

# Edit .env with your credentials
# - Add your Supabase URL and keys
# - Generate a secure JWT secret key
```

### 4. Database Setup

1. Go to your Supabase project
2. Open SQL Editor
3. Run the migration script: `migrations/init_schema.sql`
4. Verify tables are created

### 5. Run the Application

```bash
# Development mode with auto-reload
uvicorn app.main:app --reload --port 8000

# Production mode
uvicorn app.main:app --host 0.0.0.0 --port 8000
```

### 6. Access API Documentation

- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

## API Endpoints

### Authentication
- `POST /api/v1/auth/login` - User login
- `POST /api/v1/auth/register` - User registration
- `POST /api/v1/auth/refresh` - Refresh access token

### Claims
- `POST /api/v1/claims` - Submit new claim
- `GET /api/v1/claims/{id}` - Get claim details
- `GET /api/v1/claims` - List all claims (with filters)
- `PUT /api/v1/claims/{id}/investigate` - Manual investigation

### Admin
- `GET /api/v1/admin/reports` - Analytics and reports
- `GET /api/v1/admin/audit-logs` - View audit trail

## Processing Pipeline

The system processes claims through 9 stages:

1. **Input Validation** - Format and completeness checks
2. **Internal Verification** - NASA database verification
3. **External Verification** - Civil registry verification
4. **Risk Identification** - Detect fraud indicators
5. **Risk Scoring** - Rule-based scoring
6. **AI Fraud Detection** - ML-based fraud probability// alternatives open ai recoommedation,
7. **Decision Engine** - Combined decision logic
8. **Decision Outcome** - Update claim status
9. **Audit Logging** - Complete audit trail // remove this

## Risk Scoring

### Risk Indicators & Scores
- Alive in registry: 40 points  // percentage
- Major identity mismatch: 35 points
- Duplicate claim: 30 points
- Timing anomaly: 20 points
- Minor mismatch: 10 points

### Risk Levels
- **Safe** (0-25): Auto-approve
- **Suspicious** (26-50): Flag for investigation
- **Likely Fraud** (51+): Auto-reject

## Default Credentials

**Admin User** (Change password in production!)
- Username: `admin`
- Password: `admin123`
- Email: `admin@nasa.gov`

## Testing

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=app tests/

# Run specific test file
pytest tests/test_pipeline.py
```

## Development

### Running Tests
```bash
pytest tests/ -v
```

### Code Style
```bash
# Format code
black app/

# Lint code
flake8 app/
```

## Security Notes

- Change default admin password immediately
- Use strong JWT secret keys in production
- Enable HTTPS in production
- Configure CORS appropriately
- Regularly update dependencies

## Future Enhancements

- [ ] Real Civil Registry integration
- [ ] Admin dashboard UI
- [ ] Advanced ML model training
- [ ] Real-time notifications
- [ ] Batch claim processing
- [ ] Comprehensive reporting

## License

Proprietary - NASA Internal Use Only

## Support

For issues or questions, contact the development team.
