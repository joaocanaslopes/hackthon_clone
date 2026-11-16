-- EucaNutri Database
-- Core database tables
--
-- Creates:
--   1. parcelas_talhoes
--   2. analises_solo
--   3. resultados_solo
--
-- Preserves QGIS plot identifiers and historical
-- RAIZ laboratory data without modifying source tables.

BEGIN;

-- ============================================
-- 1. FOREST PLOTS
-- ============================================

CREATE TABLE eucanutri.parcelas_talhoes (
    id_parcela varchar PRIMARY KEY,
    fid_qgis bigint UNIQUE,
    geom geometry(MultiPolygon, 3763),

    cod_ug bigint,
    dcr_ext_14 varchar,
    cod_talhao varchar,
    idade double precision,
    clone varchar,
    observacoes text,
    area_ha double precision,
    ciclo integer,
    rotacao integer,
    cd_regime integer,
    regiao varchar,
    dt_referen date,
    id_original text
);

COMMENT ON TABLE eucanutri.parcelas_talhoes IS
'Georeferenced forest plots preserving
original QGIS identifiers and attributes.';


-- ============================================
-- 2. SOIL ANALYSES
-- ============================================

CREATE TABLE eucanutri.analises_solo (
    id_amostra_solo bigint
        GENERATED ALWAYS AS IDENTITY PRIMARY KEY,

    id_origem bigint NOT NULL,
    amostra_original integer NOT NULL,

    id_parcela varchar NOT NULL
        REFERENCES eucanutri.parcelas_talhoes(id_parcela),

    amostra_lab varchar,
    laboratorio varchar,
    dt_colheita date,
    dt_analise date,
    data_estimada boolean,
    prof_amostragem_cm varchar,
    zona_homogenea text,
    textura text,
    custo_eur double precision,

    ph_h2o double precision,
    ph_h2o_classe varchar,
    mo_pct double precision,
    mo_pct_classe varchar,

    n_pct double precision,

    p_mg_kg double precision,
    p_classe varchar,

    k_cmolc_kg double precision,
    k_classe varchar,

    ca_cmolc_kg double precision,
    ca_classe varchar,

    mg_cmolc_kg double precision,
    mg_classe varchar,

    na_cmolc_kg double precision,
    na_classe varchar,

    b_mg_kg double precision,
    b_classe varchar,

    cu_mg_kg double precision,
    cu_classe varchar,

    fe_mg_kg double precision,
    fe_classe varchar,

    mn_mg_kg double precision,
    mn_classe varchar,

    zn_mg_kg double precision,
    zn_classe varchar,

    ce_dsm double precision,

    gsb_pct double precision,
    gsb_pct_classe varchar,

    terra_fina_pct double precision,

    validation_status text DEFAULT 'pending',
    source_reference text,
    last_reviewed_at timestamptz,

    CONSTRAINT soil_origin_sample_unique
        UNIQUE (id_origem, amostra_original)
);

COMMENT ON TABLE eucanutri.analises_solo IS
'Individual RAIZ soil samples linked
directly to forest plots.

Historical identifiers and sample numbers
are preserved for traceability.

Soil analyses are independent of
dichotomous-key field visits.';


-- ============================================
-- 3. ORIGINAL SOIL LABORATORY RESULTS
-- ============================================

CREATE TABLE eucanutri.resultados_solo (
    id_resultado bigint
        GENERATED ALWAYS AS IDENTITY PRIMARY KEY,

    id_amostra_solo bigint NOT NULL
        REFERENCES eucanutri.analises_solo(
            id_amostra_solo
        ),

    variavel varchar NOT NULL,
    valor double precision,
    qualificador varchar,
    valor_original text,
    unidade varchar,
    classe varchar,
    source_reference text,

    CONSTRAINT soil_result_unique
        UNIQUE (id_amostra_solo, variavel),

    CONSTRAINT soil_qualifier_check
        CHECK (
            qualificador IS NULL
            OR qualificador IN (
                '<',
                'pendente',
                'outlier'
            )
        )
);

COMMENT ON TABLE eucanutri.resultados_solo IS
'Original RAIZ soil laboratory results.

Preserves numeric values, analytical
qualifiers, original measurements,
units, nutritional classes and
source references.';

COMMIT;
