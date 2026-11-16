-- EucaNutri Database
-- Migration 11: Remove soil-analysis columns that are not in the QGIS GeoPackage
--
-- Table: eucanutri.analises_solo
-- Dropped: cu_classe, fe_classe, mn_classe, zn_classe, last_reviewed_at
--
-- These five columns were added after the GeoPackage export, are not part
-- of the GeoPackage layer analises_solo, and are empty in every row.
-- The check below stops the migration if any of them has data.

BEGIN;

DO $$
DECLARE
    filled integer;
BEGIN
    SELECT COUNT(cu_classe) + COUNT(fe_classe) + COUNT(mn_classe)
         + COUNT(zn_classe) + COUNT(last_reviewed_at)
    INTO filled
    FROM eucanutri.analises_solo;

    IF filled <> 0 THEN
        RAISE EXCEPTION
        'Columns to drop are not empty: % filled values', filled;
    END IF;
END $$;

ALTER TABLE eucanutri.analises_solo
    DROP COLUMN cu_classe,
    DROP COLUMN fe_classe,
    DROP COLUMN mn_classe,
    DROP COLUMN zn_classe,
    DROP COLUMN last_reviewed_at;

COMMIT;
