-- EucaNutri Database
-- Migration 16: Read access for the secret key (service_role) on schema eucanutri
--
-- Used by src/exportar_gpkg.py, which exports the schema to a GeoPackage
-- through the Data API. Read-only; anon and authenticated get nothing.

BEGIN;

GRANT USAGE ON SCHEMA eucanutri TO service_role;
GRANT SELECT ON ALL TABLES IN SCHEMA eucanutri TO service_role;
ALTER DEFAULT PRIVILEGES IN SCHEMA eucanutri GRANT SELECT ON TABLES TO service_role;

COMMIT;
