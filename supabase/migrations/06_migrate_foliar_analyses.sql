-- EucaNutri Database
-- Migration 06: Foliar analyses (copy of the QGIS GeoPackage)
--
-- Source:  eucanutri_staging.analises_folhas_import_qgis
--          (= layer analises_folhas of eucanutri (5).gpkg)
-- Targets: eucanutri.analises_folhas    190 rows  (layer analises_folhas)
--          eucanutri.resultados_folhas 2050 rows  (layer folha_long)
--
-- Values are copied exactly as they are in the GeoPackage.
-- Nothing is recalculated or reclassified.
--   * id_amostra_folha keeps the GeoPackage id (1-190).
--   * id_resultado keeps the folha_long fid (1-2050).
--   * The 10 Cu values written by the lab as "<0.5" stay 0.5 in
--     analises_folhas, as in the GeoPackage. In resultados_folhas
--     they carry qualificador '<' and valor_original '<0.5',
--     as in folha_long.
--
-- folha_long is not in staging; it is rebuilt from the same wide
-- values and checked row by row against the GeoPackage through an
-- md5 fingerprint (see section 5).
--
-- Original data check: values, classes and genetic material are
-- compared with public.amostra_folha (the original RAIZ data).
--
-- Source tables are never modified.

BEGIN;

SET LOCAL extra_float_digits = 1;

-- ============================================
-- 1. ORIGINAL LAB TEXT THAT IS NOT A PLAIN NUMBER (folha_long)
-- ============================================
-- In folha_long, valor_original is the lab text. For almost every
-- row it is the number itself ("1.45", "32.0"). These 52 Cu rows
-- are written differently and are kept literally:
--   * 10 "<0.5" (below the detection limit, qualificador '<')
--   * 42 whole numbers written without ".0" ("4", "10")

CREATE TEMP TABLE foliar_original_text (
    id_origem bigint NOT NULL,
    amostra_original integer NOT NULL,
    variavel varchar NOT NULL,
    qualificador varchar,
    valor_original text NOT NULL,
    PRIMARY KEY (id_origem, amostra_original, variavel)
) ON COMMIT DROP;

INSERT INTO foliar_original_text VALUES
    (19, 1, 'Cu', NULL, '4'),
    (21, 1, 'Cu', NULL, '3'),
    (21, 2, 'Cu', NULL, '3'),
    (22, 1, 'Cu', '<', '<0.5'),
    (25, 1, 'Cu', NULL, '6'),
    (27, 1, 'Cu', '<', '<0.5'),
    (28, 1, 'Cu', NULL, '3'),
    (30, 4, 'Cu', NULL, '3'),
    (33, 1, 'Cu', NULL, '1'),
    (37, 1, 'Cu', '<', '<0.5'),
    (37, 2, 'Cu', '<', '<0.5'),
    (38, 3, 'Cu', '<', '<0.5'),
    (39, 1, 'Cu', '<', '<0.5'),
    (40, 1, 'Cu', '<', '<0.5'),
    (40, 2, 'Cu', '<', '<0.5'),
    (41, 1, 'Cu', '<', '<0.5'),
    (41, 2, 'Cu', '<', '<0.5'),
    (42, 1, 'Cu', NULL, '6'),
    (42, 2, 'Cu', NULL, '5'),
    (43, 1, 'Cu', NULL, '10'),
    (43, 2, 'Cu', NULL, '7'),
    (44, 1, 'Cu', NULL, '8'),
    (44, 2, 'Cu', NULL, '8'),
    (45, 1, 'Cu', NULL, '7'),
    (46, 1, 'Cu', NULL, '9'),
    (47, 1, 'Cu', NULL, '10'),
    (47, 2, 'Cu', NULL, '8'),
    (48, 1, 'Cu', NULL, '5'),
    (49, 1, 'Cu', NULL, '10'),
    (49, 2, 'Cu', NULL, '9'),
    (49, 3, 'Cu', NULL, '10'),
    (50, 1, 'Cu', NULL, '10'),
    (51, 1, 'Cu', NULL, '7'),
    (52, 1, 'Cu', NULL, '6'),
    (53, 1, 'Cu', NULL, '5'),
    (53, 2, 'Cu', NULL, '5'),
    (54, 1, 'Cu', NULL, '6'),
    (55, 1, 'Cu', NULL, '7'),
    (56, 1, 'Cu', NULL, '6'),
    (57, 1, 'Cu', NULL, '8'),
    (58, 1, 'Cu', NULL, '8'),
    (59, 1, 'Cu', NULL, '9'),
    (60, 1, 'Cu', NULL, '8'),
    (60, 2, 'Cu', NULL, '8'),
    (61, 1, 'Cu', NULL, '6'),
    (63, 1, 'Cu', NULL, '9'),
    (69, 1, 'Cu', NULL, '3'),
    (77, 1, 'Cu', NULL, '6'),
    (79, 1, 'Cu', NULL, '7'),
    (83, 1, 'Cu', NULL, '3'),
    (111, 1, 'Cu', NULL, '8'),
    (139, 1, 'Cu', NULL, '6');

-- ============================================
-- 2. PRE-MIGRATION VALIDATION
-- ============================================

DO $$
DECLARE
    staging_count integer;
    distinct_ids integer;
    missing_plots integer;
    original_mismatches integer;
    target_count integer;
BEGIN

    SELECT COUNT(*), COUNT(DISTINCT id_amostra_folha)
    INTO staging_count, distinct_ids
    FROM eucanutri_staging.analises_folhas_import_qgis;

    SELECT COUNT(*) INTO missing_plots
    FROM eucanutri_staging.analises_folhas_import_qgis s
    LEFT JOIN eucanutri.parcelas_talhoes p
        ON p.id_parcela = s.id_parcela
    WHERE p.id_parcela IS NULL;

    -- Compare with the original RAIZ data. The only expected
    -- difference is the 10 Cu "<0.5": public stores 0.4.

    SELECT COUNT(*) INTO original_mismatches
    FROM eucanutri_staging.analises_folhas_import_qgis s
    LEFT JOIN public.amostra_folha a
        ON a.id_visita = s.id_origem
       AND a.amostra = s.amostra_original
    LEFT JOIN foliar_original_text d
        ON d.id_origem = s.id_origem
       AND d.amostra_original = s.amostra_original
       AND d.variavel = 'Cu'
       AND d.qualificador = '<'
    WHERE a.id_visita IS NULL
       OR s.n_pct IS DISTINCT FROM a.azoto
       OR s.p_pct IS DISTINCT FROM a.fosforo
       OR s.k_pct IS DISTINCT FROM a.potassio
       OR s.ca_pct IS DISTINCT FROM a.calcio
       OR s.mg_pct IS DISTINCT FROM a.magnesio
       OR s.s_pct::double precision IS DISTINCT FROM a.enxofre
       OR s.c_pct::double precision IS DISTINCT FROM a.carbono
       OR s.b_mg_kg IS DISTINCT FROM a.boro
       OR s.zn_mg_kg IS DISTINCT FROM a.zinco
       OR s.fe_mg_kg IS DISTINCT FROM a.ferro
       OR s.mn_mg_kg IS DISTINCT FROM a.manganes
       OR (d.id_origem IS NULL AND s.cu_mg_kg IS DISTINCT FROM a.cobre)
       OR (d.id_origem IS NOT NULL AND (s.cu_mg_kg <> 0.5 OR a.cobre <> 0.4))
       OR s.n_classe IS DISTINCT FROM a.azoto_classe
       OR s.p_classe IS DISTINCT FROM a.fosforo_classe
       OR s.k_classe IS DISTINCT FROM a.potassio_classe
       OR s.ca_classe IS DISTINCT FROM a.calcio_classe
       OR s.mg_classe IS DISTINCT FROM a.magnesio_classe
       OR s.b_classe IS DISTINCT FROM a.boro_classe
       OR s.cu_classe IS DISTINCT FROM a.cobre_classe
       OR s.zn_classe IS DISTINCT FROM a.zinco_classe
       OR s.fe_classe IS DISTINCT FROM a.ferro_classe
       OR s.mn_classe IS DISTINCT FROM a.manganes_classe
       OR s.material_genetico IS DISTINCT FROM a.material_genetico;

    SELECT (SELECT COUNT(*) FROM eucanutri.analises_folhas)
         + (SELECT COUNT(*) FROM eucanutri.resultados_folhas)
    INTO target_count;

    IF staging_count <> 190
       OR distinct_ids <> 190
       OR missing_plots <> 0
       OR original_mismatches <> 0
       OR target_count <> 0
    THEN
        RAISE EXCEPTION
        'Foliar pre-check failed: staging %, ids %, missing plots %, differences from original data %, existing target %',
        staging_count, distinct_ids, missing_plots,
        original_mismatches, target_count;
    END IF;

END $$;

-- ============================================
-- 3. COPY analises_folhas
-- ============================================

INSERT INTO eucanutri.analises_folhas (
    id_amostra_folha, id_origem, amostra_original, id_parcela,
    amostra_lab, material_genetico, dt_recolha, dt_analise,
    data_estimada, laboratorio, custo_eur,
    n_pct, n_classe, p_pct, p_classe, k_pct, k_classe,
    ca_pct, ca_classe, mg_pct, mg_classe,
    s_pct, s_classe, c_pct, c_classe,
    b_mg_kg, b_classe, cu_mg_kg, cu_classe, zn_mg_kg, zn_classe,
    fe_mg_kg, fe_classe, mn_mg_kg, mn_classe
)
OVERRIDING SYSTEM VALUE
SELECT
    id_amostra_folha, id_origem, amostra_original, id_parcela,
    amostra_lab, material_genetico, dt_recolha, dt_analise,
    data_estimada = 1, laboratorio, custo_eur,
    n_pct, n_classe, p_pct, p_classe, k_pct, k_classe,
    ca_pct, ca_classe, mg_pct, mg_classe,
    s_pct::double precision, s_classe,
    c_pct::double precision, c_classe,
    b_mg_kg, b_classe, cu_mg_kg, cu_classe, zn_mg_kg, zn_classe,
    fe_mg_kg, fe_classe, mn_mg_kg, mn_classe
FROM eucanutri_staging.analises_folhas_import_qgis
ORDER BY id_amostra_folha;

SELECT setval(
    pg_get_serial_sequence('eucanutri.analises_folhas', 'id_amostra_folha'),
    (SELECT MAX(id_amostra_folha) FROM eucanutri.analises_folhas)
);

-- ============================================
-- 4. COPY folha_long INTO resultados_folhas
-- ============================================

INSERT INTO eucanutri.resultados_folhas (
    id_resultado, id_amostra_folha, variavel, valor,
    qualificador, valor_original, unidade, classe
)
OVERRIDING SYSTEM VALUE
SELECT
    ROW_NUMBER() OVER (
        ORDER BY a.id_origem, a.amostra_original, v.ordem
    ),
    a.id_amostra_folha,
    v.variavel,
    v.valor,
    d.qualificador,
    -- Same text as folha_long ("32.0", "1.45", "<0.5").
    COALESCE(
        d.valor_original,
        CASE WHEN v.valor = TRUNC(v.valor)
             THEN TRUNC(v.valor)::bigint::text || '.0'
             ELSE v.valor::text
        END
    ),
    v.unidade,
    v.classe
FROM eucanutri.analises_folhas a
CROSS JOIN LATERAL (
    VALUES
        (1,  'N',  a.n_pct,    '%',     a.n_classe),
        (2,  'P',  a.p_pct,    '%',     a.p_classe),
        (3,  'K',  a.k_pct,    '%',     a.k_classe),
        (4,  'Ca', a.ca_pct,   '%',     a.ca_classe),
        (5,  'Mg', a.mg_pct,   '%',     a.mg_classe),
        (6,  'S',  a.s_pct,    '%',     a.s_classe),
        (7,  'C',  a.c_pct,    '%',     a.c_classe),
        (8,  'B',  a.b_mg_kg,  'mg/kg', a.b_classe),
        (9,  'Cu', a.cu_mg_kg, 'mg/kg', a.cu_classe),
        (10, 'Zn', a.zn_mg_kg, 'mg/kg', a.zn_classe),
        (11, 'Fe', a.fe_mg_kg, 'mg/kg', a.fe_classe),
        (12, 'Mn', a.mn_mg_kg, 'mg/kg', a.mn_classe)
) AS v (ordem, variavel, valor, unidade, classe)
LEFT JOIN foliar_original_text d
    ON d.id_origem = a.id_origem
   AND d.amostra_original = a.amostra_original
   AND d.variavel = v.variavel
WHERE v.valor IS NOT NULL;

SELECT setval(
    pg_get_serial_sequence('eucanutri.resultados_folhas', 'id_resultado'),
    (SELECT MAX(id_resultado) FROM eucanutri.resultados_folhas)
);

-- ============================================
-- 5. POST-MIGRATION VALIDATION (against the GeoPackage)
-- ============================================

DO $$
DECLARE
    fp_samples text;
    fp_results text;
BEGIN

    -- Layer analises_folhas of the GeoPackage.
    SELECT COUNT(*) || ' ' || md5(string_agg(concat_ws('|',
        id_amostra_folha, id_origem, coalesce(id_parcela, ''),
        coalesce(amostra_lab, ''), coalesce(material_genetico, ''),
        coalesce(dt_recolha::text, ''), coalesce(dt_analise::text, ''),
        coalesce(data_estimada::text, ''), coalesce(laboratorio, ''),
        coalesce(custo_eur::text, ''),
        coalesce(n_pct::text, ''),  coalesce(n_classe, ''),
        coalesce(p_pct::text, ''),  coalesce(p_classe, ''),
        coalesce(k_pct::text, ''),  coalesce(k_classe, ''),
        coalesce(ca_pct::text, ''), coalesce(ca_classe, ''),
        coalesce(mg_pct::text, ''), coalesce(mg_classe, ''),
        coalesce(s_pct::text, ''),  coalesce(s_classe, ''),
        coalesce(c_pct::text, ''),  coalesce(c_classe, ''),
        coalesce(b_mg_kg::text, ''),  coalesce(b_classe, ''),
        coalesce(cu_mg_kg::text, ''), coalesce(cu_classe, ''),
        coalesce(zn_mg_kg::text, ''), coalesce(zn_classe, ''),
        coalesce(fe_mg_kg::text, ''), coalesce(fe_classe, ''),
        coalesce(mn_mg_kg::text, ''), coalesce(mn_classe, '')
    ), E'\n' ORDER BY id_amostra_folha))
    INTO fp_samples
    FROM eucanutri.analises_folhas;

    -- Layer folha_long of the GeoPackage.
    SELECT COUNT(*) || ' ' || md5(string_agg(concat_ws('|',
        r.id_resultado, a.id_origem, a.amostra_original, r.variavel,
        coalesce(r.valor::text, ''), coalesce(r.qualificador, ''),
        coalesce(r.valor_original, ''), coalesce(r.unidade, ''),
        coalesce(r.classe, '')
    ), E'\n' ORDER BY r.id_resultado))
    INTO fp_results
    FROM eucanutri.resultados_folhas r
    JOIN eucanutri.analises_folhas a USING (id_amostra_folha);

    IF fp_samples <> '190 9cf4753355c05e6892dae1d189376413'
       OR fp_results <> '2050 d68315f89d6fc203094d5a54f74513a8'
    THEN
        RAISE EXCEPTION
        'Foliar data differs from the GeoPackage: analises_folhas %, folha_long %',
        fp_samples, fp_results;
    END IF;

END $$;

COMMIT;
