-- Migration: Add demographic columns to contributors table
-- Required for Stage 4 risk checks: geographic anomaly + cross-reference mismatch

ALTER TABLE contributors ADD COLUMN IF NOT EXISTS gender TEXT;
ALTER TABLE contributors ADD COLUMN IF NOT EXISTS nationality TEXT;
ALTER TABLE contributors ADD COLUMN IF NOT EXISTS country TEXT;

-- Update existing seed data with demographics
UPDATE contributors SET gender = 'male', nationality = 'american', country = 'united states'
WHERE national_id = '1234567890';

UPDATE contributors SET gender = 'female', nationality = 'american', country = 'united states'
WHERE national_id = '0987654321';

UPDATE contributors SET gender = 'male', nationality = 'american', country = 'united states'
WHERE national_id = '5555555555';
