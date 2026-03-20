# NASA Claims Backend - Quick Start Guide

## Prerequisites Checklist

Before starting, ensure you have:
- [ ] Python 3.10 or higher installed
- [ ] Supabase account created
- [ ] Text editor or IDE

## Step-by-Step Setup

### 1. Create Virtual Environment

```bash
# Create virtual environment
python -m venv venv

# Activate it
# Windows:
venv\Scripts\activate

# Linux/Mac:
source venv/bin/activate
```

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

### 3. Setup Supabase Database

1. Go to [Supabase](https://supabase.com) and create a new project
2. Wait for the project to be ready (2-3 minutes)
3. Go to **Settings > API** and copy:
   - Project URL (SUPABASE_URL)
   - anon/public key (SUPABASE_KEY)
   - service_role key (SUPABASE_SERVICE_KEY)
4. Go to **SQL Editor**
5. Copy all content from `migrations/init_schema.sql`
6. Paste and run in SQL Editor
7. Verify tables were created in **Table Editor**

### 4. Configure Environment

```bash
# Copy example env file
copy .env.example .env

# Edit .env file and add your Supabase credentials:
SUPABASE_URL=your_project_url_here
SUPABASE_KEY=your_anon_key_here
SUPABASE_SERVICE_KEY=your_service_role_key_here

# Generate a secure JWT secret (or use any random string)
JWT_SECRET_KEY=your_very_secure_random_string_here
```

### 5. (Optional) Train ML Model

```bash
# Train the fraud detection model
python -m app.ml.train_model

# This creates: ml_data/fraud_model.pkl
```

Note: The system works without the ML model (uses fallback scoring), but for full functionality, train the model.

### 6. Run the Application

```bash
# Development mode with auto-reload
1

# You should see:
# INFO:     Uvicorn running on http://127.0.0.1:8000
```

### 7. Access API Documentation

Open your browser and go to:
- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

## First Steps - Testing the API

### 1. Login (Get Access Token)

Using the Swagger UI at http://localhost:8000/docs:

1. Find `POST /api/v1/auth/login`
2. Click "Try it out"
3. Use default credentials:
   ```json
   {
     "username": "admin",
     "password": "admin123"
   }
   ```
4. Click "Execute"
5. Copy the `access_token` from the response

### 2. Authorize Requests

1. Click the "Authorize" button at the top of Swagger UI
2. Paste your access token
3. Click "Authorize"
4. Now all requests will include your token

### 3. Submit a Test Claim

1. Find `POST /api/v1/claims/`
2. Click "Try it out"
3. Use this test data:
   ```json
   {
     "deceased_national_id": "1234567890",
     "claimant_national_id": "0987654321",
     "claimant_name": "Jane Smith",
     "claimant_relationship": "spouse",
     "submission_channel": "web"
   }
   ```
4. Click "Execute"
5. You should receive a response with:
   - `claim_id`
   - `claim_number`
   - `status` (approved, rejected, or flagged)

### 4. Check Claim Status

1. Copy the `claim_id` from the previous response
2. Find `GET /api/v1/claims/{claim_id}`
3. Paste the claim_id
4. Click "Execute"
5. View the detailed claim status and decision

### 5. View Processing Reports

1. Find `GET /api/v1/admin/reports/summary`
2. Click "Execute"
3. See statistics about:
   - Total claims processed
   - Approval/rejection rates
   - Fraud detection metrics

## Understanding the Decision

The system processes each claim through 9 stages:

1. **Validation** - Checks data format
2. **Internal Verification** - NASA database checks
3. **Registry Verification** - Civil registry status
4. **Risk Identification** - Detects fraud indicators
5. **Risk Scoring** - Calculates rule-based score
6. **AI Fraud Detection** - ML-based fraud probability
7. **Decision Engine** - Makes final decision
8. **Status Update** - Updates database
9. **Audit Logging** - Creates audit trail

### Decision Outcomes

- **APPROVED** (Score 0-25): Low risk, claim approved
- **FLAGGED** (Score 26-50): Moderate risk, needs investigation
- **REJECTED** (Score 51+): High risk, claim rejected

## Testing Different Scenarios

### Scenario 1: Valid Claim (Should be Approved)
```json
{
  "deceased_national_id": "1234567890",
  "claimant_national_id": "0987654321",
  "claimant_name": "Jane Smith",
  "claimant_relationship": "spouse"
}
```
Mock registry shows person as deceased. Should be approved.

### Scenario 2: Person Still Alive (Should be Rejected)
```json
{
  "deceased_national_id": "0987654321",
  "claimant_national_id": "1234567890",
  "claimant_name": "John Doe",
  "claimant_relationship": "child"
}
```
Mock registry shows person as alive. Should be rejected.

### Scenario 3: Person Not Found (Should be Flagged)
```json
{
  "deceased_national_id": "9999999999",
  "claimant_national_id": "8888888888",
  "claimant_name": "Unknown Person",
  "claimant_relationship": "spouse"
}
```
Person not in contributor database. Should be flagged.

## Common Issues & Solutions

### Issue: "Failed to create claim record"
**Solution**: Check Supabase connection. Verify SUPABASE_URL and keys in .env

### Issue: "Contributor not found"
**Solution**: The deceased person must exist in contributors table. Check migrations/init_schema.sql for sample data.

### Issue: "ML model not loaded"
**Solution**: This is OK! System uses fallback scoring. To use ML model, run: `python -m app.ml.train_model`

### Issue: "Authentication failed"
**Solution**:
1. Verify you ran the migration script
2. Check if admin user exists in Supabase users table
3. Password is "admin123" (change in production!)

## Next Steps

1. **Add More Test Data**: Insert more contributors in Supabase
2. **Test Investigation Flow**: Flag a claim and use investigator role
3. **View Audit Logs**: Check `/api/v1/admin/audit-logs`
4. **Customize Risk Scores**: Edit `app/utils/constants.py`
5. **Train Better ML Model**: Add more training data to `ml_data/sample_training_data.csv`

## Production Deployment

Before deploying to production:

1. [ ] Change admin password
2. [ ] Use strong JWT_SECRET_KEY
3. [ ] Configure proper CORS origins
4. [ ] Enable HTTPS
5. [ ] Set DEBUG=False
6. [ ] Review and adjust risk thresholds
7. [ ] Set up proper logging and monitoring
8. [ ] Create database backups
9. [ ] Add rate limiting
10. [ ] Security audit

## Support

For issues or questions:
- Check the main README.md
- Review API documentation at /docs
- Check Supabase logs
- Review application logs in console

## Architecture Overview

```
Client → FastAPI → Authentication → Claim Orchestrator
                                           ↓
                        ┌──────────────────────────────────┐
                        │    9-Stage Processing Pipeline    │
                        │                                   │
                        │  1. Validation                    │
                        │  2. Internal Verification (NASA)  │
                        │  3. Registry Verification         │
                        │  4. Risk Identification           │
                        │  5. Rule-Based Scoring            │
                        │  6. AI Fraud Detection            │
                        │  7. Decision Engine               │
                        │  8. Status Update                 │
                        │  9. Audit Logging                 │
                        └──────────────────────────────────┘
                                           ↓
                        Supabase Database ← Complete Audit Trail
```

Happy coding! 🚀
