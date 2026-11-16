-- EucaNutri Database
-- Migration 09: Field visits with the diagnostic key (copy of the QGIS GeoPackage)
--
-- Source: eucanutri_staging.visitas_import_qgis
--         (= layer visitas_verif_carencia of eucanutri (5).gpkg)
-- Target: eucanutri.visitas_verif_carencia  4 rows
--
-- Copied exactly, all columns.
-- One cell differs between staging and the GeoPackage:
--   visita_carencia_{442e2044-...}.avaliacao_condicionada is empty in
--   the GeoPackage but became false in staging. It is copied as in
--   the GeoPackage (empty).
--
-- Source tables are never modified.

BEGIN;

SET LOCAL extra_float_digits = 1;

DO $$
DECLARE
    staging_count integer;
    missing_plots integer;
    target_count integer;
BEGIN
    SELECT COUNT(*) INTO staging_count
    FROM eucanutri_staging.visitas_import_qgis;

    SELECT COUNT(*) INTO missing_plots
    FROM eucanutri_staging.visitas_import_qgis v
    LEFT JOIN eucanutri.parcelas_talhoes p
        ON p.id_parcela = v.id_parcela
    WHERE p.id_parcela IS NULL;

    SELECT COUNT(*) INTO target_count
    FROM eucanutri.visitas_verif_carencia;

    IF staging_count <> 4 OR missing_plots <> 0 OR target_count <> 0 THEN
        RAISE EXCEPTION
        'Field visits pre-check failed: staging %, missing plots %, existing target %',
        staging_count, missing_plots, target_count;
    END IF;
END $$;

INSERT INTO eucanutri.visitas_verif_carencia (
    id_visita_verif_carencia, id_parcela, dt_visita, responsavel_registo,
    clone, idade, sintomas_visiveis, abrangencia,
    evid_seca, evid_encharcamento, evid_geada, evid_herbicida,
    evid_pragas, praga_suspeita, evid_doencas, doenca_suspeita,
    evid_danos_mecanicos, evid_problema_radicular, evid_outro_factor,
    outro_factor_desc, descricao_factores,
    fertilizacao_recente, dt_ultima_fertilizacao, fertilizacao_descricao,
    herbicida_recente, dt_ultima_herbicida, contexto_obervacoes,
    inicio_conhecido, distrib_actual, clorose_uniform, manchas_roxas,
    arroxeamento_geral, pontuacoes_vermelhas, alteracao_marginal,
    cor_marginal, padrao_v_invertido, necrose_margem, necrose_ponta,
    necrose_internerval, necrose_outro, necrose_outro_descricao,
    deformacao_jovens, nervuras_salientes, folhas_espessas, folhas_menores,
    morte_gomo_apical, perda_dominancia, rebentacao_excessiva,
    entrenos_curtos, queda_precoce, referencia_comparacao, observacoes,
    chave_versao, ramo_chave, padrao_n, padrao_p, padrao_k, padrao_b,
    n_padroes_compativeis, avaliacao_condicionada, despiste_incompleto,
    dados_em_falta, resultado_chave, fundamentacao_chave, limitacoes_chave,
    dt_calculo, hipotese_tecnico, estado_validacao, conclusao_tecnica,
    metodo_validacao, validado_por, dt_validacao, acao_seguinte,
    fonte_inicio, inicio_tecidos
)
SELECT
    id_visita_verif_carencia, id_parcela, dt_visita, responsavel_registo,
    clone, idade, sintomas_visiveis, abrangencia,
    evid_seca, evid_encharcamento, evid_geada, evid_herbicida,
    evid_pragas, praga_suspeita, evid_doencas, doenca_suspeita,
    evid_danos_mecanicos, evid_problema_radicular, evid_outro_factor,
    outro_factor_desc, descricao_factores,
    fertilizacao_recente, dt_ultima_fertilizacao, fertilizacao_descricao,
    herbicida_recente, dt_ultima_herbicida, contexto_obervacoes,
    inicio_conhecido, distrib_actual, clorose_uniform, manchas_roxas,
    arroxeamento_geral, pontuacoes_vermelhas, alteracao_marginal,
    cor_marginal, padrao_v_invertido, necrose_margem, necrose_ponta,
    necrose_internerval, necrose_outro, necrose_outro_descricao,
    deformacao_jovens, nervuras_salientes, folhas_espessas, folhas_menores,
    morte_gomo_apical, perda_dominancia, rebentacao_excessiva,
    entrenos_curtos, queda_precoce, referencia_comparacao, observacoes,
    chave_versao, ramo_chave, padrao_n, padrao_p, padrao_k, padrao_b,
    n_padroes_compativeis,
    CASE
        WHEN id_visita_verif_carencia
             = 'visita_carencia_{442e2044-2ce0-43a2-a62b-04a25ac3ad48}'
        THEN NULL                      -- empty in the GeoPackage
        ELSE avaliacao_condicionada
    END,
    despiste_incompleto,
    dados_em_falta, resultado_chave, fundamentacao_chave, limitacoes_chave,
    dt_calculo, hipotese_tecnico, estado_validacao, conclusao_tecnica,
    metodo_validacao, validado_por, dt_validacao, acao_seguinte,
    fonte_inicio, inicio_tecidos
FROM eucanutri_staging.visitas_import_qgis
ORDER BY fid;

DO $$
DECLARE
    fp text;
BEGIN
    SELECT COUNT(*) || ' ' || md5(string_agg(concat_ws('|',
        id_visita_verif_carencia, coalesce(id_parcela, ''),
        coalesce(dt_visita::text, ''), coalesce(responsavel_registo, ''),
        coalesce(clone, ''), coalesce(idade, ''),
        coalesce(sintomas_visiveis, ''), coalesce(abrangencia, ''),
        coalesce(evid_seca, ''), coalesce(evid_encharcamento, ''),
        coalesce(evid_geada, ''), coalesce(evid_herbicida, ''),
        coalesce(evid_pragas, ''), coalesce(praga_suspeita, ''),
        coalesce(evid_doencas, ''), coalesce(doenca_suspeita, ''),
        coalesce(evid_danos_mecanicos, ''), coalesce(evid_problema_radicular, ''),
        coalesce(evid_outro_factor, ''), coalesce(outro_factor_desc, ''),
        coalesce(descricao_factores, ''), coalesce(fertilizacao_recente, ''),
        coalesce(dt_ultima_fertilizacao::text, ''), coalesce(fertilizacao_descricao, ''),
        coalesce(herbicida_recente, ''), coalesce(dt_ultima_herbicida::text, ''),
        coalesce(contexto_obervacoes, ''), coalesce(inicio_conhecido, ''),
        coalesce(distrib_actual, ''), coalesce(clorose_uniform, ''),
        coalesce(manchas_roxas, ''), coalesce(arroxeamento_geral, ''),
        coalesce(pontuacoes_vermelhas, ''), coalesce(alteracao_marginal, ''),
        coalesce(cor_marginal, ''), coalesce(padrao_v_invertido, ''),
        coalesce(necrose_margem, ''), coalesce(necrose_ponta, ''),
        coalesce(necrose_internerval, ''), coalesce(necrose_outro, ''),
        coalesce(necrose_outro_descricao, ''), coalesce(deformacao_jovens, ''),
        coalesce(nervuras_salientes, ''), coalesce(folhas_espessas, ''),
        coalesce(folhas_menores, ''), coalesce(morte_gomo_apical, ''),
        coalesce(perda_dominancia, ''), coalesce(rebentacao_excessiva, ''),
        coalesce(entrenos_curtos, ''), coalesce(queda_precoce, ''),
        coalesce(referencia_comparacao, ''), coalesce(observacoes, ''),
        coalesce(chave_versao, ''), coalesce(ramo_chave, ''),
        coalesce(padrao_n, ''), coalesce(padrao_p, ''),
        coalesce(padrao_k, ''), coalesce(padrao_b, ''),
        coalesce(n_padroes_compativeis::text, ''),
        coalesce(avaliacao_condicionada::text, ''),
        coalesce(despiste_incompleto::text, ''),
        coalesce(dados_em_falta, ''), coalesce(resultado_chave, ''),
        coalesce(fundamentacao_chave, ''), coalesce(limitacoes_chave, ''),
        coalesce(dt_calculo::text, ''), coalesce(hipotese_tecnico, ''),
        coalesce(estado_validacao, ''), coalesce(conclusao_tecnica, ''),
        coalesce(metodo_validacao, ''), coalesce(validado_por, ''),
        coalesce(dt_validacao::text, ''), coalesce(acao_seguinte, ''),
        coalesce(fonte_inicio, ''), coalesce(inicio_tecidos, '')
    ), E'\n' ORDER BY id_visita_verif_carencia COLLATE "C"))
    INTO fp
    FROM eucanutri.visitas_verif_carencia;

    IF fp <> '4 d77ca907211b8255f89c32296c2a176f' THEN
        RAISE EXCEPTION
        'Field visits differ from the GeoPackage: %', fp;
    END IF;
END $$;

COMMIT;
