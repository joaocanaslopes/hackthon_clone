-- EucaNutri Database
-- Migration 12: Remove the long-format result tables
--
-- Dropped: eucanutri.resultados_folhas  (copy of GeoPackage layer folha_long, 2050 rows)
--          eucanutri.resultados_solo    (copy of GeoPackage layer solo_long, 1737 rows)
--
-- Team decision: not needed in Supabase. The wide tables analises_folhas and
-- analises_solo stay. The original text values ('<', 's/r', '129.8*', '<0.5')
-- remain only in the GeoPackage (eucanutri (5).gpkg) and the original Excel.
-- No other table references these two.

BEGIN;

DROP TABLE eucanutri.resultados_folhas;
DROP TABLE eucanutri.resultados_solo;

COMMIT;
