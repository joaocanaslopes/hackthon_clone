-- EucaNutri Database
-- Migration 14: Region names in Portuguese in the visual diagnosis
--
-- Table: eucanutri.diagnose_visual  (154 rows)
-- Same names as eucanutri.parcelas_talhoes:
--   'Tagus Valley' -> 'Vale do Tejo'
--   'North'        -> 'Norte'
--   'South'        -> 'Sul'
--   'Interior'     -> 'Interior'  (unchanged)
--
-- Team decision. The GeoPackage / Excel keep the English names.

BEGIN;

DO $$
DECLARE
    n integer;
BEGIN
    SELECT COUNT(*) INTO n
    FROM eucanutri.diagnose_visual
    WHERE regiao IS NULL
       OR regiao NOT IN ('Tagus Valley', 'North', 'South', 'Interior');

    IF n <> 0 THEN
        RAISE EXCEPTION 'Unexpected region values in % rows', n;
    END IF;
END $$;

UPDATE eucanutri.diagnose_visual
SET regiao = CASE regiao
    WHEN 'Tagus Valley' THEN 'Vale do Tejo'
    WHEN 'North' THEN 'Norte'
    WHEN 'South' THEN 'Sul'
    ELSE regiao
END
WHERE regiao IN ('Tagus Valley', 'North', 'South');

COMMIT;
