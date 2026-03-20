-- Migration: Remove civil_registry table from Supabase
-- Civil registry data now lives in MongoDB Atlas
-- Run this in Supabase SQL Editor BEFORE running the updated init_schema.sql

-- Remove FK constraint from contributors to civil_registry
ALTER TABLE contributors DROP CONSTRAINT IF EXISTS contributors_civil_registry_id_fkey;

-- Remove the civil_registry_id column from contributors
ALTER TABLE contributors DROP COLUMN IF EXISTS civil_registry_id;

-- Drop the civil_registry table and its indexes
DROP INDEX IF EXISTS idx_civil_registry_national_id;
DROP INDEX IF EXISTS idx_civil_registry_date_of_death;
DROP INDEX IF EXISTS idx_civil_registry_is_deceased;
DROP TABLE IF EXISTS civil_registry CASCADE;
