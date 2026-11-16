-- EucaNutri Database
-- Migration 001: Create project schema
-- Status: Already applied manually in Supabase
-- Date: 2026-11-13

CREATE SCHEMA IF NOT EXISTS eucanutri;

COMMENT ON SCHEMA eucanutri IS
'Consolidated EucaNutri database integrating
RAIZ historical data and QGIS/QField records.';
