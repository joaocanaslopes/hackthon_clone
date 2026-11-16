-- EucaNutri Database
-- Migration 07: Nutritional reference classes (copy of the QGIS GeoPackage)
--
-- Source: eucanutri_staging.referencia_classes_import_qgis
--         (= layer referencia_classes of eucanutri (5).gpkg)
-- Target: eucanutri.referencia_classes  145 rows
--
-- Copied exactly; id_referencia keeps the GeoPackage fid.
--
-- Source tables are never modified.

BEGIN;

SET LOCAL extra_float_digits = 1;

DO $$
DECLARE
    staging_count integer;
    target_count integer;
BEGIN
    SELECT COUNT(*) INTO staging_count
    FROM eucanutri_staging.referencia_classes_import_qgis;

    SELECT COUNT(*) INTO target_count
    FROM eucanutri.referencia_classes;

    IF staging_count <> 145 OR target_count <> 0 THEN
        RAISE EXCEPTION
        'Reference classes pre-check failed: staging %, existing target %',
        staging_count, target_count;
    END IF;
END $$;

INSERT INTO eucanutri.referencia_classes (
    id_referencia, tipo, idade, variavel, classe, ordem,
    minimo_incl, maximo_excl, unidade
)
OVERRIDING SYSTEM VALUE
SELECT
    fid, tipo, idade, variavel, classe, ordem,
    minimo_incl, maximo_excl, unidade
FROM eucanutri_staging.referencia_classes_import_qgis
ORDER BY fid;

SELECT setval(
    pg_get_serial_sequence('eucanutri.referencia_classes', 'id_referencia'),
    (SELECT MAX(id_referencia) FROM eucanutri.referencia_classes)
);

DO $$
DECLARE
    fp text;
BEGIN
    SELECT COUNT(*) || ' ' || md5(string_agg(concat_ws('|',
        id_referencia, coalesce(tipo, ''), coalesce(idade, ''),
        coalesce(variavel, ''), coalesce(classe, ''),
        coalesce(ordem::text, ''), coalesce(minimo_incl::text, ''),
        coalesce(maximo_excl::text, ''), coalesce(unidade, '')
    ), E'\n' ORDER BY id_referencia))
    INTO fp
    FROM eucanutri.referencia_classes;

    IF fp <> '145 b5aade9f95b67b29650798874dd77997' THEN
        RAISE EXCEPTION
        'Reference classes differ from the GeoPackage: %', fp;
    END IF;
END $$;

COMMIT;
