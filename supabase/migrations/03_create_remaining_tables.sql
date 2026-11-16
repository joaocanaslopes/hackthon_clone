-- EucaNutri Database
-- Create remaining project tables.
-- Preserve historical data and source traceability.
-- No source tables are modified.
-- Requires 02_create_core_tables.sql.

BEGIN;

-- ============================================
-- 1. FOLIAR ANALYSES
-- ============================================

CREATE TABLE eucanutri.analises_folhas (
    id_amostra_folha bigint
        GENERATED ALWAYS AS IDENTITY PRIMARY KEY,

    id_origem bigint NOT NULL,
    amostra_original integer NOT NULL,

    id_parcela varchar NOT NULL
        REFERENCES eucanutri.parcelas_talhoes(id_parcela),

    amostra_lab varchar,
    material_genetico varchar,
    dt_recolha date,
    dt_analise date,
    data_estimada boolean,
    laboratorio varchar,
    custo_eur double precision,

    n_pct double precision,
    n_classe varchar,
    p_pct double precision,
    p_classe varchar,
    k_pct double precision,
    k_classe varchar,
    ca_pct double precision,
    ca_classe varchar,
    mg_pct double precision,
    mg_classe varchar,
    s_pct double precision,
    s_classe varchar,
    c_pct double precision,
    c_classe varchar,

    b_mg_kg double precision,
    b_classe varchar,
    cu_mg_kg double precision,
    cu_classe varchar,
    zn_mg_kg double precision,
    zn_classe varchar,
    fe_mg_kg double precision,
    fe_classe varchar,
    mn_mg_kg double precision,
    mn_classe varchar,

    validation_status text DEFAULT 'pending',
    source_reference text,
    last_reviewed_at timestamptz,

    CONSTRAINT foliar_origin_sample_unique
        UNIQUE (id_origem, amostra_original)
);

COMMENT ON TABLE eucanutri.analises_folhas IS
'Individual foliar laboratory samples linked
directly to forest plots.';


-- ============================================
-- 2. ORIGINAL FOLIAR LABORATORY RESULTS
-- ============================================

CREATE TABLE eucanutri.resultados_folhas (
    id_resultado bigint
        GENERATED ALWAYS AS IDENTITY PRIMARY KEY,

    id_amostra_folha bigint NOT NULL
        REFERENCES eucanutri.analises_folhas(
            id_amostra_folha
        ),

    variavel varchar NOT NULL,
    valor double precision,
    qualificador varchar,
    valor_original text,
    unidade varchar,
    classe varchar,
    source_reference text,

    CONSTRAINT foliar_result_unique
        UNIQUE (id_amostra_folha, variavel),

    CONSTRAINT foliar_qualifier_check
        CHECK (
            qualificador IS NULL
            OR qualificador IN (
                '<',
                'pendente',
                'outlier'
            )
        )
);

COMMENT ON TABLE eucanutri.resultados_folhas IS
'Original foliar laboratory results,
including qualifiers, units, classes
and source references.';


-- ============================================
-- 3. FIELD DIAGNOSTIC VISITS
-- ============================================

CREATE TABLE eucanutri.visitas_verif_carencia (
    id_visita_verif_carencia varchar PRIMARY KEY,

    id_parcela varchar NOT NULL
        REFERENCES eucanutri.parcelas_talhoes(id_parcela),

    dt_visita timestamp,
    responsavel_registo varchar,
    clone varchar,
    idade varchar,

    sintomas_visiveis varchar,
    abrangencia varchar,

    evid_seca varchar,
    evid_encharcamento varchar,
    evid_geada varchar,
    evid_herbicida varchar,
    evid_pragas varchar,
    praga_suspeita varchar,
    evid_doencas varchar,
    doenca_suspeita varchar,
    evid_danos_mecanicos varchar,
    evid_problema_radicular varchar,
    evid_outro_factor varchar,
    outro_factor_desc varchar,
    descricao_factores varchar,

    fertilizacao_recente varchar,
    dt_ultima_fertilizacao date,
    fertilizacao_descricao varchar,
    herbicida_recente varchar,
    dt_ultima_herbicida date,
    contexto_obervacoes varchar,

    inicio_conhecido varchar,
    distrib_actual varchar,
    clorose_uniform varchar,
    manchas_roxas varchar,
    arroxeamento_geral varchar,
    pontuacoes_vermelhas varchar,
    alteracao_marginal varchar,
    cor_marginal varchar,
    padrao_v_invertido varchar,
    necrose_margem varchar,
    necrose_ponta varchar,
    necrose_internerval varchar,
    necrose_outro varchar,
    necrose_outro_descricao varchar,
    deformacao_jovens varchar,
    nervuras_salientes varchar,
    folhas_espessas varchar,
    folhas_menores varchar,
    morte_gomo_apical varchar,
    perda_dominancia varchar,
    rebentacao_excessiva varchar,
    entrenos_curtos varchar,
    queda_precoce varchar,

    referencia_comparacao varchar,
    observacoes varchar,

    chave_versao varchar,
    ramo_chave varchar,
    padrao_n varchar,
    padrao_p varchar,
    padrao_k varchar,
    padrao_b varchar,
    n_padroes_compativeis integer,
    avaliacao_condicionada boolean,
    despiste_incompleto boolean,
    dados_em_falta varchar,

    resultado_chave varchar,
    fundamentacao_chave text,
    limitacoes_chave text,
    dt_calculo timestamp,

    hipotese_tecnico varchar,
    estado_validacao varchar,
    conclusao_tecnica text,
    metodo_validacao varchar,
    validado_por varchar,
    dt_validacao timestamp,
    acao_seguinte varchar,

    fonte_inicio varchar,
    inicio_tecidos varchar
);

COMMENT ON TABLE eucanutri.visitas_verif_carencia IS
'Field visits using the EucaNutri
dichotomous nutritional diagnostic key.';


-- ============================================
-- 4. PHOTOGRAPHS
-- ============================================

CREATE TABLE eucanutri.fotografias (
    id_foto varchar PRIMARY KEY,

    id_parcela varchar
        REFERENCES eucanutri.parcelas_talhoes(id_parcela),

    id_visita_verif_carencia varchar
        REFERENCES eucanutri.visitas_verif_carencia(
            id_visita_verif_carencia
        ),

    -- Verified QGIS geometry: MultiPoint, EPSG:3763
    geom geometry(MultiPoint, 3763),

    label_foto varchar,
    observacoes text,
    photo text,
    filename varchar,
    directory text,
    altitude double precision,
    direction double precision,
    rotation integer,
    longitude varchar,
    latitude varchar,
    timestamp timestamp,
    precisao_horizontal_m double precision,
    photo_path text
);

COMMENT ON TABLE eucanutri.fotografias IS
'Georeferenced photographs linked to forest
plots and optionally to diagnostic field visits.
Geometry: MultiPoint, EPSG:3763.';


-- ============================================
-- 5. NUTRITIONAL REFERENCE CLASSES
-- ============================================

CREATE TABLE eucanutri.referencia_classes (
    id_referencia bigint
        GENERATED ALWAYS AS IDENTITY PRIMARY KEY,

    tipo varchar NOT NULL,
    idade varchar NOT NULL,
    variavel varchar NOT NULL,
    classe varchar NOT NULL,
    ordem integer,
    minimo_incl double precision,
    maximo_excl double precision,
    unidade varchar,

    CONSTRAINT reference_class_unique
        UNIQUE (tipo, idade, variavel, classe)
);

COMMENT ON TABLE eucanutri.referencia_classes IS
'Nutritional classification thresholds
used for soil and foliar analyses.';


-- ============================================
-- 6. HISTORICAL VISUAL DIAGNOSIS
-- ============================================

CREATE TABLE eucanutri.diagnose_visual (
    id_diagnose bigint
        GENERATED ALWAYS AS IDENTITY PRIMARY KEY,

    id_origem bigint NOT NULL,
    ficha integer NOT NULL,

    id_parcela varchar
        REFERENCES eucanutri.parcelas_talhoes(id_parcela),

    regiao varchar,
    ano integer,
    material_genetico varchar,
    vitalidade_normal varchar,
    abrangencia varchar,
    desordem_nao_nutricional varchar,
    tipo_desordem text,
    desordem_nutricional varchar,
    obs text,

    CONSTRAINT visual_origin_record_unique
        UNIQUE (id_origem, ficha)
);

COMMENT ON TABLE eucanutri.diagnose_visual IS
'Historical RAIZ visual diagnosis records
linked to plots when verified.
Independent of current diagnostic visits.';

COMMIT;
