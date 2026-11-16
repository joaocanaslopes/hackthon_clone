-- EucaNutri Database
-- Migration 04: Forest plot migration
--
-- Source: eucanutri_staging.parcelas_import_qgis
-- Target: eucanutri.parcelas_talhoes
--
-- Preserve 169 plot records from the original 175.
-- Exclude six duplicate candidates without dependencies.
-- Team confirmation of duplicate consolidation is pending.
--
-- Source records are never modified.
-- Requires 02_create_core_tables.sql.

BEGIN;

-- ============================================
-- 1. DOCUMENT DUPLICATE PAIRS
-- ============================================

CREATE TEMP TABLE plot_duplicate_decisions (
    excluded_id varchar PRIMARY KEY,
    retained_id varchar NOT NULL UNIQUE,
    cod_ug bigint NOT NULL,
    cod_talhao varchar NOT NULL
) ON COMMIT DROP;

INSERT INTO plot_duplicate_decisions
    (excluded_id, retained_id, cod_ug, cod_talhao)
VALUES
(
    '{398de8f7-4de9-48a0-b76e-cc82531a891d}',
    '{d3b7ebd9-b731-4d38-90c6-a23ed1748cd3}',
    50002, 'T001_EG'
),
(
    '{1687cf12-6eb7-41ab-ae90-c8aebf52a7bb}',
    '{5326f729-eb17-40b7-97ed-76e03104edeb}',
    50527, 'T003_EG'
),
(
    '{33bb7676-6b90-4f5d-a589-6ad40a514c3f}',
    '{578d5c35-5310-4a7e-b557-554339fc4f97}',
    51255, 'T005_EG'
),
(
    '{1e63532f-32a1-4537-a882-3a464e2933d0}',
    '{b26ec055-bdc7-46e0-8b97-552ba8c12c90}',
    51404, 'T002_EG'
),
(
    '{0b1a7b92-29b2-45c9-816d-0075cf41f416}',
    '{595574c9-a7e9-48d2-b843-a283d799b2dd}',
    53001, 'T038_EG'
),
(
    '{fb6e56af-7f93-4528-ae98-2537c4b065f0}',
    '{f78bb43b-fb81-40b5-94a2-60aaf8733d9b}',
    70043, 'T005_EG'
);

-- ============================================
-- 2. PRE-MIGRATION VALIDATION
-- ============================================

DO $$
DECLARE
    source_count integer;
    decision_count integer;
    invalid_pairs integer;
    linked_exclusions integer;
    invalid_geometry integer;
    invalid_ids integer;
    existing_target integer;
BEGIN

    SELECT COUNT(*)
    INTO source_count
    FROM eucanutri_staging.parcelas_import_qgis;

    SELECT COUNT(*)
    INTO decision_count
    FROM plot_duplicate_decisions;

    -- Verify that every excluded plot has a
    -- matching retained plot with equivalent
    -- identifiers, attributes and geometry.

    SELECT COUNT(*)
    INTO invalid_pairs
    FROM plot_duplicate_decisions d
    LEFT JOIN eucanutri_staging.parcelas_import_qgis x
        ON x.id_parcela = d.excluded_id
    LEFT JOIN eucanutri_staging.parcelas_import_qgis r
        ON r.id_parcela = d.retained_id
    WHERE x.id_parcela IS NULL
       OR r.id_parcela IS NULL
       OR x.cod_ug IS DISTINCT FROM d.cod_ug
       OR r.cod_ug IS DISTINCT FROM d.cod_ug
       OR x.cod_talhao IS DISTINCT FROM d.cod_talhao
       OR r.cod_talhao IS DISTINCT FROM d.cod_talhao
       OR NOT COALESCE(
           ST_Equals(x.geometry, r.geometry),
           FALSE
       )
       OR x.dcr_ext_14 IS DISTINCT FROM r.dcr_ext_14
       OR x.idade IS DISTINCT FROM r.idade
       OR x.clone IS DISTINCT FROM r.clone
       OR x.observacoes IS DISTINCT FROM r.observacoes
       OR x.area_ha IS DISTINCT FROM r.area_ha
       OR x.ciclo IS DISTINCT FROM r.ciclo
       OR x.rotacao IS DISTINCT FROM r.rotacao
       OR x.cd_regime IS DISTINCT FROM r.cd_regime
       OR x.regiao IS DISTINCT FROM r.regiao
       OR x.dt_referen IS DISTINCT FROM r.dt_referen
       OR x.id_original IS DISTINCT FROM r.id_original;

    -- Excluded UUIDs must not have linked records.

    SELECT COUNT(*)
    INTO linked_exclusions
    FROM plot_duplicate_decisions d
    WHERE EXISTS (
        SELECT 1
        FROM eucanutri_staging.analises_solo_import_qgis s
        WHERE s.id_parcela = d.excluded_id
    )
    OR EXISTS (
        SELECT 1
        FROM eucanutri_staging.analises_folhas_import_qgis f
        WHERE f.id_parcela = d.excluded_id
    )
    OR EXISTS (
        SELECT 1
        FROM eucanutri_staging.fotos_import_qgis ft
        WHERE ft.id_parcela = d.excluded_id
    )
    OR EXISTS (
        SELECT 1
        FROM eucanutri_staging.visitas_import_qgis v
        WHERE v.id_parcela = d.excluded_id
    );

    -- Validate all retained geometries.

    SELECT COUNT(*)
    INTO invalid_geometry
    FROM eucanutri_staging.parcelas_import_qgis p
    WHERE NOT EXISTS (
        SELECT 1
        FROM plot_duplicate_decisions d
        WHERE d.excluded_id = p.id_parcela
    )
    AND (
        p.geometry IS NULL
        OR ST_SRID(p.geometry) <> 3763
        OR ST_GeometryType(p.geometry)
            <> 'ST_MultiPolygon'
        OR NOT ST_IsValid(p.geometry)
    );

    -- Verify that retained plot IDs are unique.

    SELECT COUNT(*)
    INTO invalid_ids
    FROM (
        SELECT id_parcela
        FROM eucanutri_staging.parcelas_import_qgis p
        WHERE NOT EXISTS (
            SELECT 1
            FROM plot_duplicate_decisions d
            WHERE d.excluded_id = p.id_parcela
        )
        GROUP BY id_parcela
        HAVING id_parcela IS NULL
            OR COUNT(*) > 1
    ) duplicates;

    SELECT COUNT(*)
    INTO existing_target
    FROM eucanutri.parcelas_talhoes;

    IF source_count <> 175
       OR decision_count <> 6
       OR invalid_pairs <> 0
       OR linked_exclusions <> 0
       OR invalid_geometry <> 0
       OR invalid_ids <> 0
       OR existing_target <> 0
    THEN
        RAISE EXCEPTION
        'Plot migration pre-check failed: source %, pairs %, invalid pairs %, linked exclusions %, invalid geometry %, invalid IDs %, existing target %',
        source_count,
        decision_count,
        invalid_pairs,
        linked_exclusions,
        invalid_geometry,
        invalid_ids,
        existing_target;
    END IF;

END $$;

-- ============================================
-- 3. MIGRATE FOREST PLOTS
-- ============================================

INSERT INTO eucanutri.parcelas_talhoes (
    id_parcela,
    fid_qgis,
    geom,
    cod_ug,
    dcr_ext_14,
    cod_talhao,
    idade,
    clone,
    observacoes,
    area_ha,
    ciclo,
    rotacao,
    cd_regime,
    regiao,
    dt_referen,
    id_original
)
SELECT
    p.id_parcela,
    p.fid,
    p.geometry,
    p.cod_ug,
    p.dcr_ext_14,
    p.cod_talhao,
    p.idade,
    p.clone,
    p.observacoes,
    p.area_ha,
    p.ciclo,
    p.rotacao,
    p.cd_regime,
    p.regiao,
    p.dt_referen,
    p.id_original
FROM eucanutri_staging.parcelas_import_qgis p
WHERE NOT EXISTS (
    SELECT 1
    FROM plot_duplicate_decisions d
    WHERE d.excluded_id = p.id_parcela
);

-- ============================================
-- 4. POST-MIGRATION VALIDATION
-- ============================================

DO $$
DECLARE
    final_count integer;
    mismatch_count integer;
    excluded_present integer;
BEGIN

    SELECT COUNT(*)
    INTO final_count
    FROM eucanutri.parcelas_talhoes;

    SELECT COUNT(*)
    INTO mismatch_count
    FROM eucanutri.parcelas_talhoes t
    LEFT JOIN eucanutri_staging.parcelas_import_qgis s
        ON t.id_parcela = s.id_parcela
    WHERE s.id_parcela IS NULL
       OR t.fid_qgis IS DISTINCT FROM s.fid
       OR t.cod_ug IS DISTINCT FROM s.cod_ug
       OR t.dcr_ext_14 IS DISTINCT FROM s.dcr_ext_14
       OR t.cod_talhao IS DISTINCT FROM s.cod_talhao
       OR t.idade IS DISTINCT FROM s.idade
       OR t.clone IS DISTINCT FROM s.clone
       OR t.observacoes IS DISTINCT FROM s.observacoes
       OR t.area_ha IS DISTINCT FROM s.area_ha
       OR t.ciclo IS DISTINCT FROM s.ciclo
       OR t.rotacao IS DISTINCT FROM s.rotacao
       OR t.cd_regime IS DISTINCT FROM s.cd_regime
       OR t.regiao IS DISTINCT FROM s.regiao
       OR t.dt_referen IS DISTINCT FROM s.dt_referen
       OR t.id_original IS DISTINCT FROM s.id_original
       OR NOT COALESCE(
           ST_Equals(t.geom, s.geometry),
           FALSE
       );

    SELECT COUNT(*)
    INTO excluded_present
    FROM eucanutri.parcelas_talhoes t
    JOIN plot_duplicate_decisions d
        ON t.id_parcela = d.excluded_id;

    IF final_count <> 169
       OR mismatch_count <> 0
       OR excluded_present <> 0
    THEN
        RAISE EXCEPTION
        'Plot migration post-check failed: total %, mismatches %, excluded present %',
        final_count,
        mismatch_count,
        excluded_present;
    END IF;

END $$;

COMMIT;
