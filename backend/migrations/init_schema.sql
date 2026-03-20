-- NSSA Deceased-Benefit Claims Database Schema
-- Run this in your Supabase SQL Editor
-- Note: Civil Registry data lives in MongoDB Atlas (external system)

-- Enable UUID extension
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- 1. SOCIAL SECURITY DATABASE TABLE
CREATE TABLE IF NOT EXISTS social_security_records (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    national_id TEXT NOT NULL,
    contributor_name TEXT NOT NULL,
    date_of_birth DATE NOT NULL,
    registration_date DATE NOT NULL,
    contribution_start_date DATE NOT NULL,
    current_employment_status TEXT CHECK (current_employment_status IN ('active', 'inactive', 'retired', 'deceased')),
    total_contribution_months INTEGER DEFAULT 0,
    total_contributions NUMERIC(15, 2) DEFAULT 0.00,
    last_monthly_payment_date DATE,
    last_monthly_payment_amount NUMERIC(12, 2),
    is_eligible_for_benefits BOOLEAN DEFAULT FALSE,
    eligibility_notes TEXT,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    CONSTRAINT unique_ss_record UNIQUE (national_id)
);

CREATE INDEX IF NOT EXISTS idx_ss_records_national_id ON social_security_records(national_id);
CREATE INDEX IF NOT EXISTS idx_ss_records_registration_date ON social_security_records(registration_date);
CREATE INDEX IF NOT EXISTS idx_ss_records_employment_status ON social_security_records(current_employment_status);
CREATE INDEX IF NOT EXISTS idx_ss_records_eligible ON social_security_records(is_eligible_for_benefits);

-- 2. EMPLOYMENT HISTORY TABLE
CREATE TABLE IF NOT EXISTS employment_history (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    ss_record_id UUID NOT NULL,
    national_id TEXT NOT NULL,
    company_name TEXT NOT NULL,
    employment_start_date DATE NOT NULL,
    employment_end_date DATE,
    position TEXT,
    salary NUMERIC(12, 2),
    is_current_employer BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    FOREIGN KEY (ss_record_id) REFERENCES social_security_records(id) ON DELETE CASCADE
);

CREATE INDEX IF NOT EXISTS idx_employment_history_ss_record_id ON employment_history(ss_record_id);
CREATE INDEX IF NOT EXISTS idx_employment_history_national_id ON employment_history(national_id);
CREATE INDEX IF NOT EXISTS idx_employment_history_company ON employment_history(company_name);

-- 3. MONTHLY PAYMENT HISTORY TABLE
CREATE TABLE IF NOT EXISTS monthly_payment_history (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    ss_record_id UUID NOT NULL,
    national_id TEXT NOT NULL,
    payment_date DATE NOT NULL,
    payment_amount NUMERIC(12, 2) NOT NULL,
    payment_month INTEGER NOT NULL,
    payment_year INTEGER NOT NULL,
    payment_status TEXT CHECK (payment_status IN ('completed', 'pending', 'delayed', 'failed')),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    FOREIGN KEY (ss_record_id) REFERENCES social_security_records(id) ON DELETE CASCADE
);

CREATE INDEX IF NOT EXISTS idx_payment_history_ss_record_id ON monthly_payment_history(ss_record_id);
CREATE INDEX IF NOT EXISTS idx_payment_history_national_id ON monthly_payment_history(national_id);
CREATE INDEX IF NOT EXISTS idx_payment_history_payment_date ON monthly_payment_history(payment_date);

-- 4. CONTRIBUTORS TABLE
-- People who registered with NSSA (verified against external Civil Registry in MongoDB)
CREATE TABLE IF NOT EXISTS contributors (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    national_id TEXT UNIQUE NOT NULL,
    full_name TEXT NOT NULL,
    date_of_birth DATE NOT NULL,
    age_at_claim_submission INTEGER,
    date_of_death DATE,
    gender TEXT,
    nationality TEXT,
    country TEXT,
    ss_record_id UUID,
    total_contributions NUMERIC(12, 2) DEFAULT 0.00,
    contribution_start_date DATE,
    contribution_end_date DATE,
    is_eligible BOOLEAN DEFAULT TRUE,
    eligibility_reason TEXT,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    FOREIGN KEY (ss_record_id) REFERENCES social_security_records(id) ON DELETE SET NULL
);

CREATE INDEX IF NOT EXISTS idx_contributors_national_id ON contributors(national_id);
CREATE INDEX IF NOT EXISTS idx_contributors_date_of_death ON contributors(date_of_death);
CREATE INDEX IF NOT EXISTS idx_contributors_is_eligible ON contributors(is_eligible);

-- 5. USERS TABLE (for authentication)
CREATE TABLE IF NOT EXISTS users (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    username TEXT UNIQUE NOT NULL,
    email TEXT UNIQUE NOT NULL,
    hashed_password TEXT NOT NULL,
    full_name TEXT NOT NULL,
    role TEXT NOT NULL CHECK (role IN ('admin', 'investigator', 'operator')),
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    last_login TIMESTAMP WITH TIME ZONE
);

CREATE INDEX IF NOT EXISTS idx_users_username ON users(username);
CREATE INDEX IF NOT EXISTS idx_users_email ON users(email);

-- 6. CLAIMS TABLE
CREATE TABLE IF NOT EXISTS claims (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    claim_number TEXT UNIQUE NOT NULL,
    deceased_national_id TEXT NOT NULL,
    claimant_national_id TEXT NOT NULL,
    claimant_name TEXT NOT NULL,
    claimant_relationship TEXT NOT NULL,
    submission_date TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    submission_channel TEXT,
    device_info JSONB,
    location_data JSONB,
    status TEXT NOT NULL CHECK (status IN ('pending', 'approved', 'rejected', 'flagged')) DEFAULT 'pending',
    final_decision TEXT,
    decision_reason TEXT,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    FOREIGN KEY (deceased_national_id) REFERENCES contributors(national_id) ON DELETE CASCADE
);

CREATE INDEX IF NOT EXISTS idx_claims_claim_number ON claims(claim_number);
CREATE INDEX IF NOT EXISTS idx_claims_deceased_national_id ON claims(deceased_national_id);
CREATE INDEX IF NOT EXISTS idx_claims_claimant_national_id ON claims(claimant_national_id);
CREATE INDEX IF NOT EXISTS idx_claims_status ON claims(status);
CREATE INDEX IF NOT EXISTS idx_claims_submission_date ON claims(submission_date);

-- 7. RISK INDICATORS TABLE
CREATE TABLE IF NOT EXISTS risk_indicators (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    claim_id UUID NOT NULL,
    indicator_type TEXT NOT NULL,
    severity TEXT NOT NULL CHECK (severity IN ('low', 'medium', 'high')),
    description TEXT NOT NULL,
    detected_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    FOREIGN KEY (claim_id) REFERENCES claims(id) ON DELETE CASCADE
);

CREATE INDEX IF NOT EXISTS idx_risk_indicators_claim_id ON risk_indicators(claim_id);
CREATE INDEX IF NOT EXISTS idx_risk_indicators_severity ON risk_indicators(severity);

-- 8. RISK SCORES TABLE
CREATE TABLE IF NOT EXISTS risk_scores (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    claim_id UUID UNIQUE NOT NULL,
    rule_based_score NUMERIC(5, 2) NOT NULL,
    ai_fraud_score NUMERIC(5, 2) NOT NULL,
    combined_score NUMERIC(5, 2) NOT NULL,
    risk_level TEXT NOT NULL CHECK (risk_level IN ('safe', 'suspicious', 'likely_fraud')),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    FOREIGN KEY (claim_id) REFERENCES claims(id) ON DELETE CASCADE
);

CREATE INDEX IF NOT EXISTS idx_risk_scores_claim_id ON risk_scores(claim_id);
CREATE INDEX IF NOT EXISTS idx_risk_scores_risk_level ON risk_scores(risk_level);

-- 9. AUDIT LOGS TABLE
CREATE TABLE IF NOT EXISTS audit_logs (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    claim_id UUID NOT NULL,
    stage TEXT NOT NULL,
    action TEXT NOT NULL,
    input_data JSONB,
    output_data JSONB,
    status TEXT NOT NULL CHECK (status IN ('success', 'failure', 'warning')),
    error_message TEXT,
    timestamp TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    user_id UUID,
    FOREIGN KEY (claim_id) REFERENCES claims(id) ON DELETE CASCADE,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE SET NULL
);

CREATE INDEX IF NOT EXISTS idx_audit_logs_claim_id ON audit_logs(claim_id);
CREATE INDEX IF NOT EXISTS idx_audit_logs_stage ON audit_logs(stage);
CREATE INDEX IF NOT EXISTS idx_audit_logs_timestamp ON audit_logs(timestamp);
CREATE INDEX IF NOT EXISTS idx_audit_logs_status ON audit_logs(status);

-- Function to update updated_at timestamp automatically
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = NOW();
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

-- Trigger for contributors table
CREATE TRIGGER update_contributors_updated_at
BEFORE UPDATE ON contributors
FOR EACH ROW
EXECUTE FUNCTION update_updated_at_column();

-- Trigger for claims table
CREATE TRIGGER update_claims_updated_at
BEFORE UPDATE ON claims
FOR EACH ROW
EXECUTE FUNCTION update_updated_at_column();

-- ============================================================
-- SEED DATA
-- ============================================================

-- Insert sample admin user (password: admin123 - change in production!)
INSERT INTO users (username, email, hashed_password, full_name, role, is_active)
VALUES (
    'admin',
    'admin@nasa.gov',
    '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewY5aeUZI4wQEU.W',
    'System Administrator',
    'admin',
    TRUE
) ON CONFLICT (username) DO NOTHING;

-- Insert sample social security records
INSERT INTO social_security_records (national_id, contributor_name, date_of_birth, registration_date, contribution_start_date, current_employment_status, total_contribution_months, total_contributions, last_monthly_payment_date, last_monthly_payment_amount, is_eligible_for_benefits, eligibility_notes)
VALUES
(
    '1234567890',
    'John Doe',
    '1955-05-15',
    '1985-01-15',
    '1985-01-20',
    'deceased',
    360,
    180000.00,
    '2023-10-15',
    1500.00,
    TRUE,
    'Age 68 at death. Met minimum contribution requirements.'
),
(
    '0987654321',
    'Jane Smith',
    '1960-08-22',
    '1988-05-10',
    '1988-05-15',
    'active',
    432,
    220000.00,
    '2024-01-15',
    1800.00,
    TRUE,
    'Age 63. Currently eligible for benefits.'
),
(
    '5555555555',
    'Robert Johnson',
    '1950-01-10',
    '1980-03-01',
    '1980-03-15',
    'deceased',
    480,
    250000.00,
    '2022-05-15',
    2000.00,
    TRUE,
    'Age 72 at death. Fully eligible.'
)
ON CONFLICT (national_id) DO NOTHING;

-- Insert employment history
INSERT INTO employment_history (ss_record_id, national_id, company_name, employment_start_date, employment_end_date, position, salary, is_current_employer)
SELECT id, '1234567890', 'Tech Corp', '1985-01-20', '2010-05-30', 'Software Engineer', 2000.00, FALSE
FROM social_security_records WHERE national_id = '1234567890'
ON CONFLICT DO NOTHING;

INSERT INTO employment_history (ss_record_id, national_id, company_name, employment_start_date, employment_end_date, position, salary, is_current_employer)
SELECT id, '1234567890', 'Finance Inc', '2010-06-15', '2023-11-10', 'Manager', 2500.00, FALSE
FROM social_security_records WHERE national_id = '1234567890'
ON CONFLICT DO NOTHING;

INSERT INTO employment_history (ss_record_id, national_id, company_name, employment_start_date, employment_end_date, position, salary, is_current_employer)
SELECT id, '0987654321', 'Healthcare Ltd', '1988-05-15', NULL, 'Nurse', 1800.00, TRUE
FROM social_security_records WHERE national_id = '0987654321'
ON CONFLICT DO NOTHING;

-- Insert monthly payment history
INSERT INTO monthly_payment_history (ss_record_id, national_id, payment_date, payment_amount, payment_month, payment_year, payment_status)
SELECT id, '1234567890', DATE '2023-10-15', 1500.00, 10, 2023, 'completed'
FROM social_security_records WHERE national_id = '1234567890'
ON CONFLICT DO NOTHING;

INSERT INTO monthly_payment_history (ss_record_id, national_id, payment_date, payment_amount, payment_month, payment_year, payment_status)
SELECT id, '0987654321', DATE '2024-01-15', 1800.00, 1, 2024, 'completed'
FROM social_security_records WHERE national_id = '0987654321'
ON CONFLICT DO NOTHING;

INSERT INTO monthly_payment_history (ss_record_id, national_id, payment_date, payment_amount, payment_month, payment_year, payment_status)
SELECT id, '0987654321', DATE '2023-12-15', 1800.00, 12, 2023, 'completed'
FROM social_security_records WHERE national_id = '0987654321'
ON CONFLICT DO NOTHING;

-- Insert contributors (verified against Civil Registry in MongoDB, linked to SS records)
INSERT INTO contributors (national_id, full_name, date_of_birth, age_at_claim_submission, date_of_death, gender, nationality, country, ss_record_id, total_contributions, contribution_start_date, contribution_end_date, is_eligible, eligibility_reason)
VALUES
(
    '1234567890', 'John Doe', '1955-05-15', 70,
    '2023-11-10', 'male', 'american', 'united states',
    (SELECT id FROM social_security_records WHERE national_id = '1234567890'),
    180000.00, '1985-01-20', '2023-11-10', TRUE, 'Eligible for benefits'
),
(
    '0987654321', 'Jane Smith', '1960-08-22', 65,
    NULL, 'female', 'american', 'united states',
    (SELECT id FROM social_security_records WHERE national_id = '0987654321'),
    220000.00, '1988-05-15', NULL, TRUE, 'Currently eligible for benefits'
),
(
    '5555555555', 'Robert Johnson', '1950-01-10', 75,
    '2022-06-15', 'male', 'american', 'united states',
    (SELECT id FROM social_security_records WHERE national_id = '5555555555'),
    250000.00, '1980-03-15', '2022-06-15', TRUE, 'Fully eligible'
)
ON CONFLICT (national_id) DO NOTHING;

COMMIT;
