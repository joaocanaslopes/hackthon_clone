-- EucaNutri Database
-- Migration 10: Field photos (copy of the QGIS GeoPackage)
--
-- Source: eucanutri_staging.fotos_import_qgis
--         (= layer fotos_visitas of eucanutri (5).gpkg)
-- Target: eucanutri.fotografias  41 rows
--
-- Copied exactly, including the point geometry (EPSG:3763).
-- Not copied, because they are not in the GeoPackage layer:
--   * id_parcela  (staging has it, added after the QGIS export)
--   * photo_path  (staging has a path on a personal computer)
-- Both stay empty.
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
    FROM eucanutri_staging.fotos_import_qgis;

    SELECT COUNT(*) INTO target_count
    FROM eucanutri.fotografias;

    IF staging_count <> 41 OR target_count <> 0 THEN
        RAISE EXCEPTION
        'Photos pre-check failed: staging %, existing target %',
        staging_count, target_count;
    END IF;
END $$;

INSERT INTO eucanutri.fotografias (
    id_foto, id_visita_verif_carencia, geom, label_foto, observacoes,
    photo, filename, directory, altitude, direction, rotation,
    longitude, latitude, timestamp, precisao_horizontal_m
)
SELECT
    id_foto, id_visita_verif_carencia, geometry, label_foto, observacoes,
    photo, filename, directory, altitude, direction, rotation,
    longitude, latitude, timestamp, precisao_horizontal_m
FROM eucanutri_staging.fotos_import_qgis
ORDER BY fid;

DO $$
DECLARE
    fp text;
    fp_geom text;
BEGIN
    SELECT COUNT(*) || ' ' || md5(string_agg(concat_ws('|',
        id_foto, coalesce(id_visita_verif_carencia, ''),
        coalesce(label_foto, ''), coalesce(observacoes, ''),
        coalesce(photo, ''), coalesce(filename, ''), coalesce(directory, ''),
        coalesce(altitude::text, ''), coalesce(direction::text, ''),
        coalesce(rotation::text, ''), coalesce(longitude, ''),
        coalesce(latitude, ''), coalesce(timestamp::text, ''),
        coalesce(precisao_horizontal_m::text, '')
    ), E'\n' ORDER BY id_foto COLLATE "C"))
    INTO fp
    FROM eucanutri.fotografias;

    -- Point coordinates, to the micrometre.
    SELECT md5(string_agg(
        id_foto
        || '|' || to_char(round(ST_X(ST_GeometryN(geom, 1))::numeric, 6), 'FM999999990.000000')
        || '|' || to_char(round(ST_Y(ST_GeometryN(geom, 1))::numeric, 6), 'FM999999990.000000'),
        E'\n' ORDER BY id_foto COLLATE "C"))
    INTO fp_geom
    FROM eucanutri.fotografias;

    IF fp <> '41 66a2475447dce4ac9bb9331836a9e18d'
       OR fp_geom <> '08b4475af71f6197492aa0485dc592b5'
    THEN
        RAISE EXCEPTION
        'Photos differ from the GeoPackage: attributes %, geometry %',
        fp, fp_geom;
    END IF;
END $$;

COMMIT;
