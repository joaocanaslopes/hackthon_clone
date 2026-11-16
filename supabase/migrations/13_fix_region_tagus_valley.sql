-- EucaNutri Database
-- Migration 13: Region name in the visual diagnosis
--
-- Table: eucanutri.diagnose_visual  (36 rows)
-- 'Tagus Valley and Sado' -> 'Tagus Valley'
--
-- Team decision: the region is only Tagus Valley; there is no Sado.
-- The GeoPackage / Excel still say 'Tagus Valley and Sado'.

BEGIN;

DO $$
DECLARE
    n integer;
BEGIN
    SELECT COUNT(*) INTO n
    FROM eucanutri.diagnose_visual
    WHERE regiao = 'Tagus Valley and Sado';

    IF n <> 36 THEN
        RAISE EXCEPTION 'Expected 36 rows with Tagus Valley and Sado, found %', n;
    END IF;
END $$;

UPDATE eucanutri.diagnose_visual
SET regiao = 'Tagus Valley'
WHERE regiao = 'Tagus Valley and Sado';

COMMIT;
