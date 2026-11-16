-- EucaNutri Database
-- Migration 08: Historical visual diagnosis (copy of the QGIS GeoPackage)
--
-- Source: eucanutri_staging.diagnose_visual_import_qgis
--         (= layer diagnose_visual of eucanutri (5).gpkg)
-- Target: eucanutri.diagnose_visual  154 rows
--
-- Copied exactly; id_diagnose keeps the GeoPackage fid,
-- id_origem = the GeoPackage column "id".
-- id_parcela stays empty: the GeoPackage layer has no plot link.
--
-- Source tables are never modified.

BEGIN;

SET LOCAL extra_float_digits = 1;

DO $$
DECLARE
    staging_count integer;
    distinct_keys integer;
    target_count integer;
BEGIN
    SELECT COUNT(*), COUNT(DISTINCT (id, ficha))
    INTO staging_count, distinct_keys
    FROM eucanutri_staging.diagnose_visual_import_qgis;

    SELECT COUNT(*) INTO target_count
    FROM eucanutri.diagnose_visual;

    IF staging_count <> 154
       OR distinct_keys <> 154
       OR target_count <> 0
    THEN
        RAISE EXCEPTION
        'Visual diagnosis pre-check failed: staging %, keys %, existing target %',
        staging_count, distinct_keys, target_count;
    END IF;
END $$;

INSERT INTO eucanutri.diagnose_visual (
    id_diagnose, id_origem, ficha, regiao, ano, material_genetico,
    vitalidade_normal, abrangencia, desordem_nao_nutricional,
    tipo_desordem, desordem_nutricional, obs
)
OVERRIDING SYSTEM VALUE
SELECT
    fid, id, ficha, regiao, ano, material_genetico,
    vitalidade_normal, abrangencia, desordem_nao_nutricional,
    tipo_desordem, desordem_nutricional, obs
FROM eucanutri_staging.diagnose_visual_import_qgis
ORDER BY fid;

SELECT setval(
    pg_get_serial_sequence('eucanutri.diagnose_visual', 'id_diagnose'),
    (SELECT MAX(id_diagnose) FROM eucanutri.diagnose_visual)
);

DO $$
DECLARE
    fp text;
BEGIN
    SELECT COUNT(*) || ' ' || md5(string_agg(concat_ws('|',
        id_diagnose, coalesce(ano::text, ''), coalesce(id_origem::text, ''),
        coalesce(regiao, ''), coalesce(ficha::text, ''),
        coalesce(material_genetico, ''), coalesce(vitalidade_normal, ''),
        coalesce(abrangencia, ''), coalesce(desordem_nao_nutricional, ''),
        coalesce(tipo_desordem, ''), coalesce(desordem_nutricional, ''),
        coalesce(obs, '')
    ), E'\n' ORDER BY id_diagnose))
    INTO fp
    FROM eucanutri.diagnose_visual;

    IF fp <> '154 43220b0364e0668b2a9304b23e10714b' THEN
        RAISE EXCEPTION
        'Visual diagnosis differs from the GeoPackage: %', fp;
    END IF;
END $$;

COMMIT;
