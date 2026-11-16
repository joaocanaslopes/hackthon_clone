-- EucaNutri Database
-- Migration 05: Soil analyses from the current EucaNutri GeoPackage
--
-- Source: eucanutri_supabase_2026-11-16.gpkg, layer analises_solo
-- Target: eucanutri.analises_solo  144 rows
--
-- Source rows are embedded below; no staging schema is required.
-- id_amostra_solo values are preserved from the GeoPackage.
-- Historical ID 118 contains two separate samples: 1 and 2.
-- Long-format soil results are not loaded.
-- Source data is never modified.

BEGIN;

SET LOCAL extra_float_digits = 1;

-- ============================================
-- 1. EMBEDDED SOIL ANALYSIS SOURCE DATA
-- ============================================

CREATE TEMP TABLE soil_migration_source ON COMMIT DROP AS
SELECT
    NULLIF(r->>0, '')::bigint AS id_amostra_solo,
    NULLIF(r->>1, '')::bigint AS id_origem,
    NULLIF(r->>2, '')::integer AS amostra_original,
    NULLIF(r->>3, '')::varchar AS id_parcela,
    NULLIF(r->>4, '')::varchar AS amostra_lab,
    NULLIF(r->>5, '')::varchar AS laboratorio,
    NULLIF(r->>6, '')::date AS dt_colheita,
    NULLIF(r->>7, '')::date AS dt_analise,
    NULLIF(r->>8, '')::boolean AS data_estimada,
    NULLIF(r->>9, '')::varchar AS prof_amostragem_cm,
    NULLIF(r->>10, '')::text AS zona_homogenea,
    NULLIF(r->>11, '')::text AS textura,
    NULLIF(r->>12, '')::double precision AS custo_eur,
    NULLIF(r->>13, '')::double precision AS ph_h2o,
    NULLIF(r->>14, '')::varchar AS ph_h2o_classe,
    NULLIF(r->>15, '')::double precision AS mo_pct,
    NULLIF(r->>16, '')::varchar AS mo_pct_classe,
    NULLIF(r->>17, '')::double precision AS n_pct,
    NULLIF(r->>18, '')::double precision AS p_mg_kg,
    NULLIF(r->>19, '')::varchar AS p_classe,
    NULLIF(r->>20, '')::double precision AS k_cmolc_kg,
    NULLIF(r->>21, '')::varchar AS k_classe,
    NULLIF(r->>22, '')::double precision AS ca_cmolc_kg,
    NULLIF(r->>23, '')::varchar AS ca_classe,
    NULLIF(r->>24, '')::double precision AS mg_cmolc_kg,
    NULLIF(r->>25, '')::varchar AS mg_classe,
    NULLIF(r->>26, '')::double precision AS na_cmolc_kg,
    NULLIF(r->>27, '')::varchar AS na_classe,
    NULLIF(r->>28, '')::double precision AS b_mg_kg,
    NULLIF(r->>29, '')::varchar AS b_classe,
    NULLIF(r->>30, '')::double precision AS cu_mg_kg,
    NULLIF(r->>31, '')::double precision AS fe_mg_kg,
    NULLIF(r->>32, '')::double precision AS mn_mg_kg,
    NULLIF(r->>33, '')::double precision AS zn_mg_kg,
    NULLIF(r->>34, '')::double precision AS ce_dsm,
    NULLIF(r->>35, '')::double precision AS gsb_pct,
    NULLIF(r->>36, '')::varchar AS gsb_pct_classe,
    NULLIF(r->>37, '')::double precision AS terra_fina_pct,
    NULLIF(r->>38, '')::text AS validation_status,
    NULLIF(r->>39, '')::text AS source_reference
FROM jsonb_array_elements(
    $soil_data$[[145,1,1,"{b7e8383e-39f7-4447-9059-238495d5fefb}",null,null,null,null,null,"0-40",null,null,null,5.6,null,11.1,null,null,0.87,"Muito baixa",0.15,"Média",0.18,null,0.17,null,0.22,null,null,null,null,null,null,null,null,25.6,null,null,"pending","eucanutri_visualizacao.xlsx:solo_tabela!2"],[146,2,1,"{0528bcc5-06ac-4aa0-afc4-91007c280e7d}",null,null,null,null,null,"0-30",null,null,null,5.3,null,2.5,null,null,1.4,"Muito baixa",0.19,"Média",0.68,null,0.73,null,0.09,null,null,null,null,null,null,null,null,37.5,null,null,"pending","eucanutri_visualizacao.xlsx:solo_tabela!3"],[147,3,1,"{f2765cdd-9b07-4fc1-b408-6fdfb78249f0}",null,null,null,null,null,"0-30",null,null,null,5.0,null,14.2,null,null,1.75,"Muito baixa",0.2,"Alta",1.98,null,0.42,null,0.08,null,null,null,null,null,null,null,null,53.3,null,null,"pending","eucanutri_visualizacao.xlsx:solo_tabela!4"],[148,4,1,"{203461c4-bf95-4d49-94ed-c5d81ab7d119}",null,null,null,null,null,"0-40",null,null,null,5.1,null,2.6,null,null,0.87,"Muito baixa",0.11,"Média",0.57,null,0.3,null,0.05,null,null,null,null,null,null,null,null,41.4,null,null,"pending","eucanutri_visualizacao.xlsx:solo_tabela!5"],[149,5,1,"{8f47af4c-a790-4b5e-b666-23a50d01847a}",null,null,null,null,null,"0-25",null,null,null,4.9,null,2.4,null,null,3.06,"Muito baixa",0.23,"Alta",0.67,null,0.67,null,null,null,null,null,null,null,null,null,null,25.4,null,null,"pending","eucanutri_visualizacao.xlsx:solo_tabela!6"],[150,6,1,"{e04c1f4e-a837-4721-b03d-d6655060776e}",null,null,null,null,null,"0-35",null,null,null,5.4,null,2.3,null,null,4.37,"Muito baixa",0.1,"Baixa",0.51,null,0.35,null,0.06,null,null,null,null,null,null,null,null,43.4,null,null,"pending","eucanutri_visualizacao.xlsx:solo_tabela!7"],[151,7,1,"{1fb9968f-3949-498e-bc28-783adb1b2944}",null,null,null,null,null,"0-35",null,null,null,5.5,null,3.3,null,null,1.53,"Muito baixa",0.12,"Média",0.33,null,0.64,null,0.14,null,null,null,null,null,null,null,null,36.8,null,null,"pending","eucanutri_visualizacao.xlsx:solo_tabela!8"],[152,8,1,"{13ea3342-6410-412c-8850-da437f6c20e7}",null,null,null,null,null,"0-30",null,null,null,5.5,null,2.8,null,null,2.62,"Muito baixa",0.13,"Média",0.3,null,0.75,null,0.13,null,null,null,null,null,null,null,null,32.7,null,null,"pending","eucanutri_visualizacao.xlsx:solo_tabela!9"],[153,9,1,"{5326f729-eb17-40b7-97ed-76e03104edeb}",null,null,null,null,null,"0-40",null,null,null,5.7,null,2.7,null,null,4.72,"Muito baixa",0.22,"Alta",3.48,null,2.49,null,0.06,null,null,null,null,null,null,null,null,74.8,null,null,"pending","eucanutri_visualizacao.xlsx:solo_tabela!10"],[154,10,1,"{191a57e1-8399-410a-a88f-92d2be43df28}",null,null,null,null,null,"0-40",null,null,null,5.5,null,2.3,null,null,1.09,"Muito baixa",0.15,"Média",0.56,null,0.16,null,0.05,null,null,null,null,null,null,null,null,59.0,null,null,"pending","eucanutri_visualizacao.xlsx:solo_tabela!11"],[155,11,1,"{45f086dd-0d3f-4675-8ac9-bee8cc170621}",null,null,null,null,null,"0-35",null,null,null,5.1,null,2.9,null,null,1.16,"Muito baixa",0.12,"Média",0.24,null,0.11,null,null,null,null,null,null,null,null,null,null,20.7,null,null,"pending","eucanutri_visualizacao.xlsx:solo_tabela!12"],[156,12,1,"{0bc688c5-b6ca-46df-8344-7db97c60ed3b}",null,null,null,null,null,"0-40",null,null,null,5.4,null,2.9,null,null,1.75,"Muito baixa",0.32,"Muito alta",0.3,null,0.29,null,null,null,null,null,null,null,null,null,null,33.4,null,null,"pending","eucanutri_visualizacao.xlsx:solo_tabela!13"],[157,13,1,"{9ca6d3b3-6e60-41a5-8264-f8899a902364}",null,null,null,null,null,"0-30",null,null,null,5.4,null,3.8,null,null,1.64,"Muito baixa",0.25,"Alta",1.27,null,0.32,null,0.06,null,null,null,null,null,null,null,null,56.8,null,null,"pending","eucanutri_visualizacao.xlsx:solo_tabela!14"],[158,14,1,"{e1db2c4c-9c60-4ffc-9ed9-2b18b202a604}",null,null,null,null,null,"0-25",null,null,null,5.7,null,5.3,null,null,1.75,"Muito baixa",0.29,"Alta",2.46,null,0.61,null,0.05,null,null,null,null,null,null,null,null,86.8,null,null,"pending","eucanutri_visualizacao.xlsx:solo_tabela!15"],[159,15,1,"{33632ce1-dccb-402f-8a87-e926a47e1f96}",null,null,null,null,null,"0-35",null,null,null,5.1,null,4.8,null,null,2.4,"Muito baixa",0.09,"Baixa",0.79,null,0.1,null,0.18,null,null,null,null,null,null,null,null,26.2,null,null,"pending","eucanutri_visualizacao.xlsx:solo_tabela!16"],[160,16,1,"{381cc43a-b210-4e39-8d32-8c635ee325f4}",null,null,null,null,null,"0-15",null,null,null,5.3,null,7.4,null,null,4.37,"Muito baixa",0.13,"Média",0.85,null,0.5,null,0.39,null,null,null,null,null,null,null,null,52.1,null,null,"pending","eucanutri_visualizacao.xlsx:solo_tabela!17"],[161,17,1,"{03da24c1-87a1-4800-87cd-88a89a68e8e3}",null,null,null,null,null,"0-18",null,null,null,5.9,null,4.9,null,null,1.97,"Muito baixa",0.32,"Muito alta",2.08,null,1.48,null,0.21,null,null,null,null,null,null,null,null,88.2,null,null,"pending","eucanutri_visualizacao.xlsx:solo_tabela!18"],[162,18,1,"{b26ec055-bdc7-46e0-8b97-552ba8c12c90}",null,null,null,null,null,"0-25",null,null,null,5.5,null,1.3,null,null,1.31,"Muito baixa",0.07,"Baixa",0.49,null,0.19,null,0.07,null,null,null,null,null,null,null,null,81.2,null,null,"pending","eucanutri_visualizacao.xlsx:solo_tabela!19"],[163,19,1,"{d3b7ebd9-b731-4d38-90c6-a23ed1748cd3}",null,null,null,null,null,"0-30",null,null,null,5.7,null,2.9,null,null,0.87,"Muito baixa",null,"Muito baixa",0.12,null,null,null,null,null,null,null,null,null,null,null,null,24.1,null,null,"pending","eucanutri_visualizacao.xlsx:solo_tabela!20"],[164,20,1,"{8ee8fb4d-00a9-40c1-9d09-ec47e329896f}",null,null,null,null,null,"0-40",null,null,null,5.4,null,1.9,null,null,0.44,"Muito baixa",0.03,"Muito baixa",0.24,null,null,null,null,null,null,null,null,null,null,null,null,29.1,null,null,"pending","eucanutri_visualizacao.xlsx:solo_tabela!21"],[165,21,1,"{4441c648-bad2-4aff-8bdb-4ece38e56fb7}",null,null,null,null,null,"0-30",null,null,null,5.4,null,3.8,null,null,2.4,"Muito baixa",0.12,"Média",0.19,null,0.4,null,0.07,null,null,null,null,null,null,null,null,null,null,null,"pending","eucanutri_visualizacao.xlsx:solo_tabela!22"],[166,22,1,"{1f0b92d6-7696-49fc-9275-ff2989288a3f}",null,null,null,null,null,"0-25",null,null,null,5.9,null,3.0,null,null,2.6,"Muito baixa",0.3,"Alta",1.47,null,0.51,null,null,null,null,null,null,null,null,null,null,null,null,null,"pending","eucanutri_visualizacao.xlsx:solo_tabela!23"],[167,23,1,"{6b2e72a7-47b4-419a-9fea-5b33ac4f9455}",null,null,null,null,null,"0-25",null,null,null,5.4,null,9.0,null,null,5.7,"Baixa",0.18,"Média",0.42,null,0.24,null,null,null,null,null,null,null,null,null,null,null,null,null,"pending","eucanutri_visualizacao.xlsx:solo_tabela!24"],[168,24,1,"{98af472a-e563-4de7-a567-2d3267fabfc2}",null,null,null,null,null,"0-27",null,null,null,5.5,null,8.7,null,null,5.2,"Baixa",0.12,"Média",2.49,null,0.31,null,0.05,null,null,null,null,null,null,null,null,null,null,null,"pending","eucanutri_visualizacao.xlsx:solo_tabela!25"],[169,25,1,"{db407cdb-042f-4c93-b51b-3e4dc2a8d2a2}",null,null,null,null,null,"0-40",null,null,null,5.2,null,6.5,null,null,1.7,"Muito baixa",0.07,"Baixa",0.09,null,null,null,null,null,null,null,null,null,null,null,null,null,null,null,"pending","eucanutri_visualizacao.xlsx:solo_tabela!26"],[170,26,1,"{9adc2d57-c2c7-433e-8412-c44bfd607dbc}",null,null,null,null,null,"0-25",null,null,null,5.5,null,3.4,null,null,0.9,"Muito baixa",0.11,"Média",0.17,null,0.52,null,0.18,null,null,null,null,null,null,null,null,null,null,null,"pending","eucanutri_visualizacao.xlsx:solo_tabela!27"],[171,27,1,"{df3cdb72-cd73-4c40-8de5-8a354b2c581f}",null,null,null,null,null,"0-35",null,null,null,5.4,null,3.6,null,null,1.7,"Muito baixa",0.16,"Média",0.37,null,0.37,null,0.11,null,null,null,null,null,null,null,null,null,null,null,"pending","eucanutri_visualizacao.xlsx:solo_tabela!28"],[172,28,1,"{e5e17b0f-96df-4028-8369-d81f0f70faa7}",null,null,null,null,null,"0-40",null,null,null,5.1,null,1.2,null,null,3.9,"Muito baixa",null,"Muito baixa",0.14,null,null,null,null,null,null,null,null,null,null,null,null,null,null,null,"pending","eucanutri_visualizacao.xlsx:solo_tabela!29"],[173,29,1,"{8494560c-8b56-4819-8044-abde74a5500d}",null,null,null,null,null,"0-30",null,null,null,5.6,null,2.7,null,null,1.3,"Muito baixa",0.15,"Média",0.8,null,0.94,null,0.1,null,null,null,null,null,null,null,null,null,null,null,"pending","eucanutri_visualizacao.xlsx:solo_tabela!30"],[174,30,1,"{f78bb43b-fb81-40b5-94a2-60aaf8733d9b}",null,null,null,null,null,"0-30",null,null,null,5.4,null,2.1,null,null,0.9,"Muito baixa",0.09,"Baixa",0.66,null,0.58,null,0.05,null,null,null,null,null,null,null,null,null,null,null,"pending","eucanutri_visualizacao.xlsx:solo_tabela!31"],[175,31,1,"{7b0a830a-2730-4313-aeec-0a95de5c9fc3}",null,null,null,null,null,"0-32",null,null,null,5.3,null,2.3,null,null,1.7,"Muito baixa",0.14,"Média",0.25,null,0.53,null,null,null,null,null,null,null,null,null,null,null,null,null,"pending","eucanutri_visualizacao.xlsx:solo_tabela!32"],[176,33,1,"{e9bce38a-9872-4e16-b38f-c55cfd11b687}",null,null,null,null,null,"0-30",null,null,null,5.6,null,3.2,null,null,2.2,"Muito baixa",0.2,"Alta",1.53,null,0.76,null,null,null,null,null,null,null,null,null,null,null,null,null,"pending","eucanutri_visualizacao.xlsx:solo_tabela!33"],[177,34,1,"{6e804ecb-f2c6-459f-9d14-3939f93e16dd}",null,null,null,null,null,"0-25",null,null,null,5.1,null,7.5,null,null,2.2,"Muito baixa",0.07,"Baixa",0.11,null,0.11,null,null,null,null,null,null,null,null,null,null,null,null,null,"pending","eucanutri_visualizacao.xlsx:solo_tabela!34"],[178,35,1,"{6ae7ca61-35b2-4016-b589-9c2fd99a86b2}",null,null,null,null,null,"0-20",null,null,null,5.5,null,8.5,null,null,2.2,"Muito baixa",0.09,"Baixa",null,null,null,null,0.15,null,null,null,null,null,null,null,null,null,null,null,"pending","eucanutri_visualizacao.xlsx:solo_tabela!35"],[179,36,1,"{a66b058d-a09e-4aab-a61b-6f5b881a5dc3}",null,null,null,null,null,"0-30",null,null,null,4.7,null,10.2,null,null,3.1,"Muito baixa",0.11,"Média",0.11,null,null,null,0.05,null,null,null,null,null,null,null,null,null,null,null,"pending","eucanutri_visualizacao.xlsx:solo_tabela!36"],[180,37,1,"{849bc726-1bab-4a5d-847b-c15e3e471bc0}",null,null,null,null,null,"0-28",null,null,null,5.6,null,3.3,null,null,19.9,"Média",0.21,"Alta",0.6,null,0.79,null,0.14,null,null,null,null,null,null,null,null,null,null,null,"pending","eucanutri_visualizacao.xlsx:solo_tabela!37"],[181,38,1,"{eb59cfed-2b8d-47e8-b6ba-653f1c95c162}",null,null,null,null,null,"0-20",null,null,null,5.8,null,3.3,null,null,1.7,"Muito baixa",0.22,"Alta",1.17,null,1.68,null,0.19,null,null,null,null,null,null,null,null,null,null,null,"pending","eucanutri_visualizacao.xlsx:solo_tabela!38"],[182,39,1,"{3dbdd0a5-27de-45e3-87d1-44e25b4a8fd4}",null,null,null,null,null,"0-40",null,null,null,5.6,null,1.5,null,null,2.6,"Muito baixa",0.09,"Baixa",0.33,null,0.15,null,null,null,null,null,null,null,null,null,null,null,null,null,"pending","eucanutri_visualizacao.xlsx:solo_tabela!39"],[183,40,1,"{1ea17c65-1943-475e-ba1a-84e84a8d1b9f}",null,null,null,null,null,"0-28",null,null,null,5.5,null,1.8,null,null,7.4,"Baixa",0.23,"Alta",1.34,null,0.28,null,null,null,null,null,null,null,null,null,null,null,null,null,"pending","eucanutri_visualizacao.xlsx:solo_tabela!40"],[184,41,1,"{7b71bdf7-7281-4b01-95ab-a20d2296e549}",null,null,null,null,null,"0-35",null,null,null,5.6,null,2.4,null,null,3.5,"Muito baixa",0.11,"Média",0.48,null,0.2,null,null,null,null,null,null,null,null,null,null,null,null,null,"pending","eucanutri_visualizacao.xlsx:solo_tabela!41"],[185,42,1,"{483c382d-7e36-485f-97d7-6d643db7855f}",null,null,null,null,null,"0-30",null,"FL",null,5.0,null,3.4,null,null,8.0,"Baixa",0.2,"Alta",0.96,null,0.45,null,null,null,null,null,0.3,42.0,7.0,null,null,44.0,null,null,"pending","eucanutri_visualizacao.xlsx:solo_tabela!42"],[186,43,1,"{81485a74-4a54-4499-9578-a5bc465b8dbb}",null,null,null,null,null,"0-30",null,"FL",null,5.8,null,1.6,null,null,12.0,"Média",0.17,"Média",1.26,null,1.05,null,null,null,null,null,0.3,200.0,9.0,null,null,62.0,null,null,"pending","eucanutri_visualizacao.xlsx:solo_tabela!43"],[187,44,1,"{d4658cfe-a01d-481b-a3b6-0d37ef7bfa98}",null,null,null,null,null,"0-30",null,"FL",null,4.5,null,7.4,null,null,null,"Muito baixa",0.13,"Média",0.19,null,0.22,null,null,null,null,null,0.6,120.0,3.0,null,null,18.0,null,null,"pending","eucanutri_visualizacao.xlsx:solo_tabela!44"],[188,45,1,"{67b99e0d-45ae-4287-84bd-e2d690b861b5}",null,null,null,null,null,"0-30",null,"FL",null,5.5,null,8.9,null,null,null,"Muito baixa",0.11,"Média",3.33,null,0.33,null,null,null,null,null,0.5,94.0,13.0,null,null,84.0,null,null,"pending","eucanutri_visualizacao.xlsx:solo_tabela!45"],[189,46,1,"{f2f63aa9-c13f-459b-ac21-55dc2101ab55}",null,null,null,null,null,"0-30",null,"FAA",null,4.6,null,6.8,null,null,null,"Muito baixa",0.13,"Média",0.51,null,0.25,null,0.04,null,null,null,null,100.0,1.0,null,null,26.0,null,null,"pending","eucanutri_visualizacao.xlsx:solo_tabela!46"],[190,47,1,"{79dbb7ed-ae66-4a2f-a590-efa2f6ae8181}",null,null,null,null,null,"0-30",null,"FA/F",null,4.4,null,12.7,null,null,7.0,"Baixa",0.165,"Média",0.26,null,0.22,null,null,null,null,null,0.9,162.0,12.0,1.1,null,17.0,null,null,"pending","eucanutri_visualizacao.xlsx:solo_tabela!47"],[191,48,1,"{a6991eff-1059-4ca5-bd06-d491509f9f80}",null,null,null,null,null,"0-30",null,"FA",null,4.7,null,5.6,null,null,6.0,"Baixa",0.07,"Baixa",0.44,null,null,null,null,null,null,null,null,58.0,4.0,null,null,28.0,null,null,"pending","eucanutri_visualizacao.xlsx:solo_tabela!48"],[192,49,1,"{f11455e8-76e5-4268-8a3e-27efb0a7fb06}",null,null,null,null,null,"0-30",null,"F/FA",null,5.1,null,4.8,null,null,null,"Muito baixa",0.07,"Baixa",0.08,null,null,null,null,null,null,null,0.5,32.0,26.0,null,null,13.0,null,null,"pending","eucanutri_visualizacao.xlsx:solo_tabela!49"],[193,50,1,"{2eb091eb-ea40-42d0-8e73-e613a903ec8e}",null,null,null,null,null,"0-30",null,"F",null,4.2,null,9.8,null,null,5.0,"Baixa",0.07,"Baixa",0.19,null,0.11,null,null,null,null,null,0.9,110.0,5.0,2.2,null,13.0,null,null,"pending","eucanutri_visualizacao.xlsx:solo_tabela!50"],[194,51,1,"{05bf4dd2-34d5-4481-8af4-f0f438981bd4}",null,null,null,null,null,"0-30",null,"FL",null,4.3,null,7.5,null,null,5.0,"Baixa",0.05,"Baixa",0.07,null,null,null,null,null,null,null,0.4,67.0,6.0,null,null,9.0,null,null,"pending","eucanutri_visualizacao.xlsx:solo_tabela!51"],[195,52,1,"{578d5c35-5310-4a7e-b557-554339fc4f97}",null,null,null,null,null,"0-35",null,"FL",null,5.0,null,2.3,null,null,13.0,"Média",0.18,"Média",0.41,null,0.18,null,null,null,null,null,null,77.0,42.0,null,null,35.0,null,null,"pending","eucanutri_visualizacao.xlsx:solo_tabela!52"],[196,53,1,"{578d5c35-5310-4a7e-b557-554339fc4f97}",null,null,null,null,null,"0-30",null,"F",null,4.7,null,4.4,null,null,5.0,"Baixa",0.14,"Média",0.63,null,0.29,null,null,null,null,null,0.7,75.0,23.0,null,null,42.0,null,null,"pending","eucanutri_visualizacao.xlsx:solo_tabela!53"],[197,54,1,"{8634e807-270a-4cc6-80df-e05b67934bff}",null,null,null,null,null,"0-30",null,"F",null,5.6,null,1.6,null,null,null,"Muito baixa",0.15,"Média",1.02,null,1.06,null,0.06,null,null,null,0.8,77.0,74.0,0.6,null,77.0,null,null,"pending","eucanutri_visualizacao.xlsx:solo_tabela!54"],[198,55,1,"{884d789c-6cce-468e-b527-7dddbf40623d}",null,null,null,null,null,"0-25",null,"FAA",null,5.5,null,3.1,null,null,null,"Muito baixa",0.1,"Baixa",0.61,null,0.35,null,null,null,null,null,0.3,170.0,29.0,0.5,null,46.0,null,null,"pending","eucanutri_visualizacao.xlsx:solo_tabela!55"],[199,56,1,"{deeadedd-9d86-4390-ae8a-f27915511882}",null,null,null,null,null,"0-30",null,"FA",null,5.5,null,2.0,null,null,null,"Muito baixa",0.19,"Média",1.55,null,1.0,null,null,null,null,null,null,43.0,33.0,null,null,90.0,null,null,"pending","eucanutri_visualizacao.xlsx:solo_tabela!56"],[200,57,1,"{789e5218-a4d3-4caa-b372-5e8218822b1b}",null,null,null,null,null,"0-30",null,"FL",null,5.6,null,2.1,null,null,14.0,"Média",0.12,"Média",1.67,null,2.27,null,null,null,null,null,0.4,140.0,21.0,null,null,68.0,null,null,"pending","eucanutri_visualizacao.xlsx:solo_tabela!57"],[201,58,1,"{62185682-0cd2-451f-86c4-f9511afcd616}",null,null,null,null,null,"0-30",null,"AF",null,4.9,null,5.4,null,null,null,"Muito baixa",0.07,"Baixa",0.61,null,0.28,null,0.07,null,null,null,null,100.0,1.0,null,null,48.0,null,null,"pending","eucanutri_visualizacao.xlsx:solo_tabela!58"],[202,59,1,"{0839ec2c-de22-44e3-b9d2-169917a4c3a7}",null,null,null,null,null,"0-30",null,"AF",null,5.4,null,1.5,null,null,null,"Muito baixa",0.06,"Baixa",0.46,null,0.08,null,null,null,null,null,null,14.0,5.0,null,null,73.0,null,null,"pending","eucanutri_visualizacao.xlsx:solo_tabela!59"],[203,60,1,"{a877de00-cf1f-467b-ab51-781e1ff7c750}",null,null,null,null,null,"0-30",null,"FA/F",null,5.0,null,3.8,null,null,null,"Muito baixa",0.06,"Baixa",0.54,null,0.11,null,null,null,null,null,null,169.0,1.0,null,null,30.0,null,null,"pending","eucanutri_visualizacao.xlsx:solo_tabela!60"],[204,61,1,"{5326f729-eb17-40b7-97ed-76e03104edeb}",null,null,null,null,null,"0-30",null,"F",null,4.4,null,5.9,null,null,null,"Muito baixa",0.08,"Baixa",0.17,null,null,null,null,null,null,null,null,73.0,1.0,2.0,null,13.0,null,null,"pending","eucanutri_visualizacao.xlsx:solo_tabela!61"],[205,62,1,"{98303270-4c42-4a2a-9817-a456aa38bad3}",null,null,null,null,null,"0-30",null,null,null,5.0,null,3.7,null,null,null,"Muito baixa",0.19,"Média",0.18,null,0.21,null,0.05,null,null,null,0.8,100.0,4.1,0.3,null,20.5,null,null,"pending","eucanutri_visualizacao.xlsx:solo_tabela!62"],[206,63,1,"{056d7ee0-3d90-4a8c-b1e8-077f5ba7d250}",null,null,null,null,null,"0-30",null,null,null,4.3,null,4.7,null,null,null,"Muito baixa",0.06,"Baixa",0.25,null,0.08,null,0.06,null,null,null,0.1,230.0,0.6,0.7,null,8.9,null,null,"pending","eucanutri_visualizacao.xlsx:solo_tabela!63"],[207,64,1,"{3810457b-9f0d-4a1c-b4f4-4eb8c2471511}",null,null,null,null,null,"0-30",null,null,null,4.5,null,11.0,null,null,null,"Muito baixa",0.08,"Baixa",0.09,null,0.1,null,0.04,null,null,null,0.8,210.0,2.7,0.7,null,9.1,null,null,"pending","eucanutri_visualizacao.xlsx:solo_tabela!64"],[208,65,1,"{f7688671-efba-4823-ae47-29516d2412d7}",null,null,null,null,null,"0-30",null,null,null,4.6,null,8.5,null,null,null,"Muito baixa",0.11,"Média",0.19,null,0.14,null,0.12,null,null,null,0.6,300.0,2.1,1.3,null,17.3,null,null,"pending","eucanutri_visualizacao.xlsx:solo_tabela!65"],[209,66,1,"{03c1fc4e-59eb-4b08-923d-57f6bca78df1}",null,null,null,null,null,"0-30",null,null,null,5.1,null,3.1,null,null,null,"Muito baixa",0.19,"Média",0.55,null,0.2,null,0.09,null,null,null,0.7,72.0,33.0,0.3,null,36.3,null,null,"pending","eucanutri_visualizacao.xlsx:solo_tabela!66"],[210,67,1,"{31b7bae5-2432-438c-9027-2fd6ebc2587d}",null,null,null,null,null,"0-30",null,null,null,5.1,null,4.0,null,null,5.0,"Baixa",0.32,"Muito alta",1.4,null,0.73,null,0.23,null,null,null,0.6,87.0,49.0,0.7,null,67.5,null,null,"pending","eucanutri_visualizacao.xlsx:solo_tabela!67"],[211,68,1,"{c3c10c34-655e-4173-9ab8-500470eefc19}",null,null,null,null,null,"0-30",null,null,null,4.8,null,6.7,null,null,7.0,"Baixa",0.19,"Média",0.11,null,0.16,null,0.14,null,null,null,1.6,210.0,6.6,0.7,null,16.9,null,null,"pending","eucanutri_visualizacao.xlsx:solo_tabela!68"],[212,69,1,"{c78d2eff-752c-4d13-8b72-79daf1b2f912}",null,null,null,null,null,"0-30",null,null,null,4.7,null,9.4,null,null,9.0,"Baixa",0.17,"Média",0.08,null,0.13,null,0.11,null,null,null,0.7,220.0,5.8,0.3,null,15.9,null,null,"pending","eucanutri_visualizacao.xlsx:solo_tabela!69"],[213,70,1,"{5558cbab-9770-4855-acc2-5ea631970497}",null,null,null,null,null,"0-30",null,null,null,4.8,null,5.2,null,null,null,"Muito baixa",0.14,"Média",0.12,null,0.15,null,0.05,null,null,null,1.2,130.0,2.4,0.3,null,15.5,null,null,"pending","eucanutri_visualizacao.xlsx:solo_tabela!70"],[214,71,1,"{4b748cef-d170-4b8e-a327-3702060e10b1}",null,null,null,null,null,"0-30",null,null,null,4.8,null,4.8,null,null,null,"Muito baixa",0.14,"Média",0.59,null,0.69,null,0.1,null,null,null,0.9,170.0,2.2,0.6,null,37.3,null,null,"pending","eucanutri_visualizacao.xlsx:solo_tabela!71"],[215,72,1,"{8476fc55-9bad-43e2-a64b-adb1e685583f}",null,null,null,null,null,"0-40",null,null,null,5.0,null,5.0,null,null,6.0,"Baixa",0.21,"Alta",1.34,null,0.37,null,0.15,null,null,null,0.1,96.0,1.4,0.3,null,66.3,null,null,"pending","eucanutri_visualizacao.xlsx:solo_tabela!72"],[216,73,1,"{36b52ef9-150a-4ab0-b3f0-88df7ce96082}",null,null,null,null,null,"0-20",null,null,null,4.9,null,3.6,null,null,null,"Muito baixa",0.11,"Média",1.03,null,0.23,null,0.13,null,null,null,0.1,180.0,3.3,0.3,null,73.2,null,null,"pending","eucanutri_visualizacao.xlsx:solo_tabela!73"],[217,74,1,"{89e54a3e-6765-4997-8ae9-8755065db432}",null,null,null,null,null,"0-40",null,null,null,5.2,null,1.8,null,null,null,"Muito baixa",0.16,"Média",0.96,null,0.83,null,0.13,null,null,null,0.1,58.0,22.0,0.3,null,74.3,null,null,"pending","eucanutri_visualizacao.xlsx:solo_tabela!74"],[218,75,1,"{de8b0537-fd15-43d7-9e2a-d9a47c1b4228}",null,null,null,null,null,"0-30",null,null,null,5.1,null,2.5,null,null,null,"Muito baixa",0.29,"Alta",0.55,null,0.31,null,0.1,null,null,null,0.1,67.0,4.8,0.3,null,63.1,null,null,"pending","eucanutri_visualizacao.xlsx:solo_tabela!75"],[219,76,1,"{cfde62fd-78df-49cd-9a0e-f83e76ff8c7e}",null,null,null,null,null,"0-40",null,null,null,5.0,null,1.3,null,null,null,"Muito baixa",0.12,"Média",0.52,null,0.23,null,0.08,null,null,null,0.7,4.9,4.2,0.3,null,62.5,null,null,"pending","eucanutri_visualizacao.xlsx:solo_tabela!76"],[220,77,1,"{99da8ff3-aec6-4f5b-9d24-045a1896a2bc}",null,null,null,null,null,"0-30",null,null,null,5.0,null,3.2,null,null,5.0,"Baixa",0.19,"Média",0.99,null,1.04,null,0.3,null,null,null,2.1,98.0,67.0,0.3,null,67.2,null,null,"pending","eucanutri_visualizacao.xlsx:solo_tabela!77"],[221,78,1,"{39c2e2c2-10d7-4c41-ac6e-a836a6bccb40}",null,null,null,null,null,"0-30",null,null,null,5.3,null,1.6,null,null,null,"Muito baixa",0.19,"Média",4.36,null,2.88,null,0.62,null,null,null,0.7,59.0,42.0,0.3,null,90.6,null,null,"pending","eucanutri_visualizacao.xlsx:solo_tabela!78"],[222,79,1,"{65a51c6e-aa5d-4d23-b028-8c25488e3c89}",null,null,null,null,null,"0-30",null,null,null,4.6,null,3.3,null,null,6.0,"Baixa",0.18,"Média",0.42,null,0.59,null,0.16,null,null,null,0.9,170.0,1.8,0.3,null,25.9,null,null,"pending","eucanutri_visualizacao.xlsx:solo_tabela!79"],[223,80,1,"{31c4532e-b96e-44ae-a855-8b441450f349}",null,null,null,null,null,"0-20",null,null,null,4.7,null,3.9,null,null,null,"Muito baixa",0.15,"Média",0.51,null,0.48,null,0.14,null,null,null,0.4,170.0,15.0,0.3,null,34.3,null,null,"pending","eucanutri_visualizacao.xlsx:solo_tabela!80"],[224,81,1,"{9fc58db4-ae82-4630-abff-31914fd378ef}",null,null,null,null,null,"0-30",null,null,null,5.1,null,2.4,null,null,null,"Muito baixa",0.22,"Alta",1.0,null,1.89,null,0.49,null,null,null,2.1,78.0,110.0,0.3,null,80.7,null,null,"pending","eucanutri_visualizacao.xlsx:solo_tabela!81"],[225,82,1,"{3f4b87d3-a02e-48a8-afc5-f3ca438fb28a}",null,null,null,null,null,"0-30",null,null,null,4.3,null,9.0,null,null,null,"Muito baixa",0.09,"Baixa",null,null,null,null,0.06,null,0.3,"Muito baixa",0.26,76.0,1.0,null,null,11.1,null,null,"pending","eucanutri_visualizacao.xlsx:solo_tabela!82"],[226,83,1,"{416169b1-10aa-4522-a165-97287162cf92}",null,null,null,null,null,"0-30",null,null,null,4.1,null,11.0,null,null,10.0,"Média",0.12,"Média",0.06,null,null,null,0.07,null,0.5,"Baixa",null,130.0,2.0,null,null,7.5,null,null,"pending","eucanutri_visualizacao.xlsx:solo_tabela!83"],[227,84,1,"{13800ba0-16bd-4d74-a530-fe7fea5f4dae}",null,null,null,null,null,"0-25",null,null,null,4.5,null,5.6,null,null,null,"Muito baixa",0.07,"Baixa",0.12,null,null,null,null,null,0.5,"Baixa",0.95,65.0,1.0,null,null,14.6,null,null,"pending","eucanutri_visualizacao.xlsx:solo_tabela!84"],[228,85,1,"{b8c45107-916a-4b6d-9d86-29b86c6c7924}",null,null,null,null,null,"0-30",null,null,null,4.7,null,5.4,null,null,null,"Muito baixa",0.1,"Baixa",0.26,null,0.16,null,0.07,null,0.4,"Muito baixa",0.93,90.0,12.0,null,null,22.9,null,null,"pending","eucanutri_visualizacao.xlsx:solo_tabela!85"],[229,86,1,"{0d28d2e0-5d48-40a3-b19c-77c441a98a4c}",null,null,null,null,null,"0-30",null,null,null,4.3,null,5.1,null,null,13.0,"Média",0.08,"Baixa",0.17,null,0.11,null,0.06,null,0.6,"Baixa",0.88,82.0,2.0,null,null,20.3,null,null,"pending","eucanutri_visualizacao.xlsx:solo_tabela!86"],[230,87,1,"{a35d41ce-4a98-4d30-bfa1-bc7f01199647}",null,null,null,null,null,"0-30",null,null,null,4.2,null,11.0,null,null,7.0,"Baixa",0.13,"Média",0.53,null,0.15,null,0.07,null,0.8,"Baixa",1.1,240.0,7.0,3.9,null,21.0,null,null,"pending","eucanutri_visualizacao.xlsx:solo_tabela!87"],[231,88,1,"{0bc2f504-18b0-426f-ad12-d2ab1253f3c6}",null,null,null,null,null,"0-30",null,null,null,4.5,null,10.0,null,null,5.0,"Baixa",0.12,"Média",0.12,null,0.17,null,0.11,null,0.8,"Baixa",2.0,220.0,4.0,2.1,null,13.0,null,null,"pending","eucanutri_visualizacao.xlsx:solo_tabela!88"],[232,89,1,"{4442c4ce-5ad4-4d55-b414-8cdaba523a60}",null,null,null,null,null,"0-30",null,null,null,4.4,null,5.6,null,null,5.0,"Baixa",0.14,"Média",0.37,null,0.16,null,0.05,null,0.7,"Baixa",0.66,79.0,11.0,0.8,null,23.0,null,null,"pending","eucanutri_visualizacao.xlsx:solo_tabela!89"],[233,90,1,"{83d1e7d7-c077-4fa6-ab6e-f2ef0f72573e}",null,null,null,null,null,"0-30",null,null,null,5.0,null,2.3,null,null,7.0,"Baixa",0.15,"Média",0.95,null,0.56,null,null,null,0.6,"Baixa",0.77,35.0,13.0,null,null,56.9,null,null,"pending","eucanutri_visualizacao.xlsx:solo_tabela!90"],[234,91,1,"{b806914c-110b-4a1d-aefd-a95fa6384fc0}",null,null,null,null,null,"0-30",null,null,null,5.0,null,5.7,null,null,null,"Muito baixa",0.2,"Alta",0.99,null,0.27,null,0.06,null,0.6,"Baixa",0.54,76.0,19.0,null,null,46.8,null,null,"pending","eucanutri_visualizacao.xlsx:solo_tabela!91"],[235,92,1,"{f8fca4cc-2f74-4010-b369-91e25c546912}",null,null,null,null,null,"0-30",null,null,null,5.0,null,3.7,null,null,5.0,"Baixa",0.15,"Média",0.77,null,0.28,null,0.07,null,0.5,"Baixa",0.6,69.0,24.0,null,null,45.2,null,null,"pending","eucanutri_visualizacao.xlsx:solo_tabela!92"],[236,93,1,"{376a3db5-8f19-4e2b-af55-6526db055b07}",null,null,null,null,null,"0-30",null,null,null,4.9,null,6.8,null,null,5.0,"Baixa",0.23,"Alta",1.38,null,0.26,null,0.05,null,0.7,"Baixa",1.0,55.0,9.0,1.3,null,48.0,null,null,"pending","eucanutri_visualizacao.xlsx:solo_tabela!93"],[237,94,1,"{84fdd4ac-3615-4038-95bc-b4bc3136f99d}",null,null,null,null,null,"0-25",null,null,null,4.95,null,2.2,null,null,11.0,"Média",0.12,"Média",2.08,null,0.49,null,0.06,null,0.6,"Baixa",1.15,83.0,55.0,1.9,null,80.9,null,null,"pending","eucanutri_visualizacao.xlsx:solo_tabela!94"],[238,95,1,"{fff0c156-7da4-4b86-9dd5-6e613df8624f}",null,null,null,null,null,"0-30",null,null,null,5.2,null,1.6,null,null,null,"Muito baixa",0.08,"Baixa",1.14,null,0.31,null,null,null,0.4,"Muito baixa",null,39.0,41.0,2.4,null,80.4,null,null,"pending","eucanutri_visualizacao.xlsx:solo_tabela!95"],[239,96,1,"{9aa912fb-8548-4f3e-acf8-a5be09f6c7b1}",null,null,null,null,null,"0-25",null,null,null,5.2,null,2.1,null,null,29.0,"Alta",0.26,"Alta",1.9,null,1.28,null,0.06,null,0.3,"Muito baixa",0.35,73.0,17.0,2.1,null,83.5,null,null,"pending","eucanutri_visualizacao.xlsx:solo_tabela!96"],[240,97,1,"{e58246d5-d84d-4309-8e4f-114e30f744af}",null,null,null,null,null,"0-30",null,null,null,5.4,null,2.3,null,null,6.0,"Baixa",0.12,"Média",1.12,null,0.16,null,null,null,0.5,"Baixa",null,67.0,2.0,null,null,70.5,null,null,"pending","eucanutri_visualizacao.xlsx:solo_tabela!97"],[241,98,1,"{f78bb43b-fb81-40b5-94a2-60aaf8733d9b}",null,null,null,null,null,"0-30",null,null,null,5.1,null,4.3,null,null,6.0,"Baixa",0.14,"Média",1.6,null,0.32,null,null,null,0.5,"Baixa",1.3,130.0,2.0,1.3,null,72.9,null,null,"pending","eucanutri_visualizacao.xlsx:solo_tabela!98"],[242,99,1,"{dac6be95-1eca-4d7e-a586-f414f3b2d0a7}",null,null,null,null,null,"0-30",null,null,null,4.6,null,5.8,null,null,9.0,"Baixa",0.16,"Média",0.73,null,0.21,null,0.09,null,0.9,"Baixa",null,36.0,28.0,null,null,50.0,null,null,"pending","eucanutri_visualizacao.xlsx:solo_tabela!99"],[243,100,1,"{e2277440-cca4-4778-83d5-9e46b6ec80da}",null,null,null,null,null,"0-30",null,null,null,5.55,null,3.4,null,null,null,"Muito baixa",0.33,"Muito alta",2.3,null,0.67,null,0.1,null,0.8,"Baixa",1.79,135.0,655.0,2.6,null,91.9,null,null,"pending","eucanutri_visualizacao.xlsx:solo_tabela!100"],[244,101,1,"{3955a166-6ff6-4e90-9102-98e84da8037e}",null,null,null,null,null,"0-30",null,null,null,5.1,null,4.1,null,null,null,"Muito baixa",0.21,"Alta",0.79,null,1.27,null,0.43,null,0.8,"Baixa",1.1,150.0,17.0,0.8,null,60.1,null,null,"pending","eucanutri_visualizacao.xlsx:solo_tabela!101"],[245,102,1,"{721f39cd-0d16-424e-bbf8-1c899312119d}",null,null,null,null,null,"0-20",null,null,null,5.2,null,3.2,null,null,null,"Muito baixa",0.17,"Média",0.23,null,0.87,null,0.19,null,0.5,"Baixa",0.7,69.0,11.0,null,null,29.4,null,null,"pending","eucanutri_visualizacao.xlsx:solo_tabela!102"],[246,103,1,"{47065256-a733-4ac9-8c04-d2cb95b692d8}",null,null,null,null,null,"0-25",null,null,null,5.5,null,3.9,null,null,null,"Muito baixa",0.17,"Média",1.65,null,0.56,null,0.14,null,0.7,"Baixa",0.36,71.0,12.0,null,null,74.6,null,null,"pending","eucanutri_visualizacao.xlsx:solo_tabela!103"],[247,104,1,"{ab5f8f9e-778e-463a-b90e-fbe12d5b0275}",null,null,null,null,null,"0-10",null,null,null,4.0,null,13.0,null,0.36,10.0,"Média",0.24,"Alta",0.92,null,0.52,null,0.16,null,0.8,"Baixa",0.9,570.0,17.0,6.0,0.39,36.6,null,null,"pending","eucanutri_visualizacao.xlsx:solo_tabela!104"],[248,105,1,"{57cb224a-eebc-4b8f-9052-7f9411005ebf}",null,null,null,null,null,"0-15",null,null,null,3.9,null,15.0,null,0.38,17.0,"Média",0.18,"Média",0.53,null,0.42,null,0.2,null,1.0,"Média",0.7,470.0,8.0,4.9,0.39,26.4,null,null,"pending","eucanutri_visualizacao.xlsx:solo_tabela!105"],[249,106,1,"{595574c9-a7e9-48d2-b843-a283d799b2dd}",null,null,null,null,null,"0-30",null,null,null,4.4,null,4.3,null,0.25,11.0,"Média",0.25,"Alta",2.01,null,0.87,null,0.06,null,0.2,"Muito baixa",0.6,110.0,20.0,0.6,0.22,66.3,null,null,"pending","eucanutri_visualizacao.xlsx:solo_tabela!106"],[250,107,1,"{595574c9-a7e9-48d2-b843-a283d799b2dd}",null,null,null,null,null,"0-30",null,null,null,4.6,null,3.6,null,0.11,10.0,"Média",0.14,"Média",1.41,null,1.49,null,0.18,null,0.3,"Muito baixa",0.7,230.0,32.0,0.8,0.14,69.2,null,null,"pending","eucanutri_visualizacao.xlsx:solo_tabela!107"],[251,108,1,"{d3b7ebd9-b731-4d38-90c6-a23ed1748cd3}",null,null,null,null,null,"0-25",null,null,null,5.4,null,5.2,null,0.15,15.0,"Média",0.23,"Alta",2.76,null,0.48,null,0.02,null,0.5,"Baixa",0.3,100.0,5.0,0.6,0.08,92.9,null,null,"pending","eucanutri_visualizacao.xlsx:solo_tabela!108"],[252,109,1,"{92038373-bd8d-42da-9051-015f65302d86}",null,null,null,null,null,"0-32.5",null,null,null,4.5,null,3.1,null,0.05,25.0,"Alta",0.11,"Média",0.97,null,0.35,null,0.07,null,0.4,"Muito baixa",0.3,150.0,3.0,0.6,0.14,61.7,null,null,"pending","eucanutri_visualizacao.xlsx:solo_tabela!109"],[253,110,1,"{d4d67a45-be97-44f6-8607-69782f166445}",null,null,null,null,null,"0-30",null,null,null,4.0,null,8.7,null,0.28,7.0,"Baixa",0.13,"Média",0.13,null,0.19,null,0.09,null,0.4,"Muito baixa",1.0,160.0,1.0,0.5,0.21,13.6,null,null,"pending","eucanutri_visualizacao.xlsx:solo_tabela!110"],[254,111,1,"{a92d82bc-6738-4a50-a307-3edceb502cf7}",null,null,null,null,null,"0-20",null,null,null,4.9,null,2.4,null,0.05,6.0,"Baixa",0.17,"Média",0.49,null,0.59,null,0.18,null,0.4,"Muito baixa",0.3,67.0,56.0,0.7,0.06,44.0,null,null,"pending","eucanutri_visualizacao.xlsx:solo_tabela!111"],[255,112,1,"{11b06b01-badd-4f89-8f50-c952da0199a8}",null,null,null,null,null,"0-30",null,null,null,4.8,null,3.3,null,0.11,6.0,"Baixa",0.29,"Alta",1.54,null,0.63,null,0.08,null,0.7,"Baixa",2.6,230.0,1500.0,2.8,0.17,41.0,null,null,"pending","eucanutri_visualizacao.xlsx:solo_tabela!112"],[256,113,1,"{b01be3d4-c195-4cef-b7ea-e80ca8ad07ac}",null,null,null,null,null,"0-35",null,null,null,5.3,null,3.1,null,0.11,7.0,"Baixa",0.17,"Média",1.54,null,2.25,null,0.42,null,0.4,"Muito baixa",0.1,160.0,350.0,0.8,0.07,83.1,null,null,"pending","eucanutri_visualizacao.xlsx:solo_tabela!113"],[257,114,1,"{c9739123-e182-4d6d-9f0a-3899073b52e3}",null,null,null,null,null,"0-35",null,null,null,4.9,null,4.1,null,0.13,8.0,"Baixa",0.19,"Média",0.8,null,1.18,null,0.28,null,0.6,"Baixa",2.0,120.0,89.0,1.0,0.15,62.5,null,null,"pending","eucanutri_visualizacao.xlsx:solo_tabela!114"],[258,115,1,"{eebddc1c-8653-4423-bd19-b82e4fafe8db}",null,null,null,null,null,"0-35",null,null,null,4.2,null,5.9,null,0.2,10.0,"Média",0.15,"Média",0.35,null,0.25,null,0.05,null,0.5,"Baixa",1.1,140.0,5.0,0.6,0.25,20.4,null,null,"pending","eucanutri_visualizacao.xlsx:solo_tabela!115"],[259,116,1,"{e49478a3-ce0b-4d5d-83b2-2909cff503d9}",null,null,null,null,null,"0-20",null,null,null,5.0,null,5.6,null,0.17,12.0,"Média",0.38,"Muito alta",4.08,null,0.95,null,0.2,null,1.0,"Média",1.1,140.0,300.0,0.7,0.11,89.3,null,null,"pending","eucanutri_visualizacao.xlsx:solo_tabela!116"],[260,117,1,"{9da0cf97-3074-464d-a7da-b24b9730d541}",null,null,null,null,null,"0-30",null,null,null,4.7,null,1.8,null,0.05,8.0,"Baixa",0.09,"Baixa",1.38,null,1.79,null,0.2,null,0.1,"Muito baixa",0.6,90.0,24.0,0.3,0.14,69.5,null,null,"pending","eucanutri_visualizacao.xlsx:solo_tabela!117"],[261,118,1,"{edb6f315-120f-44dc-86a0-0b5b42337824}",null,null,null,null,null,"0-30",null,null,null,4.3,null,6.1,null,0.16,8.0,"Baixa",0.18,"Média",0.38,null,0.27,null,0.07,null,0.7,"Baixa",0.7,130.0,7.0,0.3,0.49,24.1,null,null,"pending","eucanutri_visualizacao.xlsx:solo_tabela!118"],[262,118,2,"{edb6f315-120f-44dc-86a0-0b5b42337824}",null,null,null,null,null,"0-30",null,null,null,4.5,null,4.7,null,0.15,8.0,"Baixa",0.22,"Alta",0.58,null,0.43,null,0.06,null,0.5,"Baixa",0.5,110.0,10.0,0.3,0.19,34.3,null,null,"pending","eucanutri_visualizacao.xlsx:solo_tabela!119"],[263,119,1,"{e9b747eb-c072-4ac4-aaaa-c2b05f9f08ba}",null,null,null,null,null,"0-20",null,null,null,3.6,null,20.0,null,0.4,14.0,"Média",0.19,"Média",0.33,null,0.6,null,0.12,null,1.0,"Média",0.8,620.0,4.0,1.2,0.1,13.9,null,null,"pending","eucanutri_visualizacao.xlsx:solo_tabela!120"],[264,120,1,"{76755248-9a5f-49a3-91ac-5da0d65cb928}",null,null,null,null,null,"0-25",null,null,null,4.6,null,5.3,null,0.1,7.0,"Baixa",0.28,"Alta",0.23,null,0.31,null,0.17,null,1.0,"Média",0.3,160.0,6.0,0.3,0.08,31.9,null,null,"pending","eucanutri_visualizacao.xlsx:solo_tabela!121"],[265,121,1,"{7071fd13-3f6a-47ac-bdf7-ed684e6514dc}",null,null,null,null,null,"0-40",null,null,null,4.5,null,2.6,null,0.05,7.0,"Baixa",0.34,"Muito alta",2.77,null,4.21,null,0.11,null,0.3,"Muito baixa",0.8,100.0,21.0,0.7,0.27,74.7,null,null,"pending","eucanutri_visualizacao.xlsx:solo_tabela!122"],[266,122,1,"{64e671f8-11ba-412a-958a-063f4444be4b}",null,null,null,null,null,"0-20",null,null,null,3.9,null,9.4,null,0.27,9.0,"Baixa",0.12,"Média",0.21,null,0.08,null,0.06,null,0.5,"Baixa",0.3,110.0,1.0,0.6,0.27,16.3,null,null,"pending","eucanutri_visualizacao.xlsx:solo_tabela!123"],[267,123,1,"{eb2343f9-dd4a-41f9-9371-ba2703a4336d}",null,null,null,null,null,"0-20",null,null,null,4.4,null,1.7,null,0.05,7.0,"Baixa",0.08,"Baixa",0.32,null,0.13,null,0.04,null,0.2,"Muito baixa",0.1,34.0,10.0,0.3,0.11,45.6,null,null,"pending","eucanutri_visualizacao.xlsx:solo_tabela!124"],[268,124,1,"{a8e35daf-9d34-4da3-bf2c-c76f54e4da51}",null,null,null,null,null,null,"1 e 2",null,null,4.4,null,6.1,null,0.13,10.5,"Média",0.14,"Média",0.33,null,0.18,null,0.08,null,0.5,"Baixa",0.4,225.0,3.3,0.8,0.08,22.4,null,39.5,"pending","eucanutri_visualizacao.xlsx:solo_tabela!125"],[269,125,1,"{de2574bd-95bd-479a-bbcb-e7b54de01f60}",null,null,null,null,null,null,"2 e 4",null,null,5.0,null,2.1,null,0.13,5.0,"Baixa",0.29,"Alta",1.21,null,1.23,null,0.08,null,0.3,"Muito baixa",0.6,84.0,15.0,0.9,0.07,73.1,null,45.0,"pending","eucanutri_visualizacao.xlsx:solo_tabela!126"],[270,126,1,"{21dd65af-9709-470b-9911-9609d9164bd7}",null,null,null,null,null,null,"2",null,null,4.8,null,2.2,null,0.05,6.0,"Baixa",0.08,"Baixa",0.78,null,0.19,null,0.02,null,0.2,"Muito baixa",0.3,120.0,0.8,0.3,0.06,73.2,null,72.0,"pending","eucanutri_visualizacao.xlsx:solo_tabela!127"],[271,127,1,"{4e764332-66ae-4a45-8bdb-377ce8e90408}",null,null,null,null,null,null,"2",null,null,6.0,null,8.3,null,0.26,11.0,"Média",0.25,"Alta",10.0,null,2.52,null,0.1,null,1.0,"Média",4.6,170.0,580.0,4.0,0.21,100.0,null,30.0,"pending","eucanutri_visualizacao.xlsx:solo_tabela!128"],[272,128,1,"{81da8034-4626-4df4-a521-0439080ecc0c}",null,null,null,null,null,null,"2",null,null,4.2,null,6.2,null,0.14,7.0,"Baixa",0.08,"Baixa",0.19,null,0.11,null,0.02,null,0.3,"Muito baixa",0.5,88.0,2.4,0.5,0.11,23.2,null,52.0,"pending","eucanutri_visualizacao.xlsx:solo_tabela!129"],[273,129,1,"{9f27ab43-db44-417d-a5c8-572913813ab1}",null,null,null,null,null,null,"2",null,null,4.7,null,12.0,null,0.25,8.0,"Baixa",0.09,"Baixa",0.03,null,0.12,null,0.18,null,0.6,"Baixa",1.0,290.0,1.2,1.3,0.1,15.5,null,36.0,"pending","eucanutri_visualizacao.xlsx:solo_tabela!130"],[274,130,1,"{374fb80d-5db9-4dc6-ba99-896d8391b57d}",null,null,null,null,null,null,"2",null,null,4.4,null,9.0,null,0.23,8.0,"Baixa",0.1,"Baixa",0.03,null,0.09,null,0.1,null,0.8,"Baixa",1.0,190.0,0.5,0.9,0.12,12.0,null,33.0,"pending","eucanutri_visualizacao.xlsx:solo_tabela!131"],[275,131,1,"{e84eb0fc-c05e-4349-80d1-e9fb36be8e16}",null,null,null,null,null,null,"4",null,null,4.6,null,2.1,null,0.05,9.0,"Baixa",0.05,"Baixa",0.17,null,0.08,null,0.02,null,0.3,"Muito baixa",0.4,62.0,0.8,1.0,0.06,20.9,null,49.0,"pending","eucanutri_visualizacao.xlsx:solo_tabela!132"],[276,132,1,"{16d177ce-8abd-404f-912c-530af668bf23}",null,null,null,null,null,null,"14",null,null,4.2,null,9.6,null,0.29,8.0,"Baixa",0.1,"Baixa",0.21,null,0.13,null,0.05,null,0.7,"Baixa",0.8,160.0,1.8,0.6,0.15,14.7,null,54.0,"pending","eucanutri_visualizacao.xlsx:solo_tabela!133"],[277,133,1,"{b04dd868-58f4-4ca6-bc73-9bcba2b27518}",null,null,null,null,null,null,null,null,null,4.0,null,17.0,null,0.38,5.0,"Baixa",0.16,"Média",0.35,null,0.27,null,0.14,null,0.9,"Baixa",0.4,400.0,1.4,3.1,0.25,17.2,null,73.0,"pending","eucanutri_visualizacao.xlsx:solo_tabela!134"],[278,134,1,"{b26ec055-bdc7-46e0-8b97-552ba8c12c90}",null,null,null,null,null,null,"1",null,null,5.5,null,1.9,null,0.05,10.0,"Média",0.12,"Média",0.94,null,0.34,null,0.11,null,0.3,"Muito baixa",0.3,57.0,160.0,0.7,0.08,85.8,null,90.0,"pending","eucanutri_visualizacao.xlsx:solo_tabela!135"],[279,135,1,"{917dabd8-606a-4429-a75e-2c6a962aa653}",null,null,null,null,null,null,"2",null,null,4.9,null,1.2,null,0.05,5.0,"Baixa",0.04,"Muito baixa",0.68,null,0.21,null,0.02,null,0.1,"Muito baixa",0.5,45.0,22.0,1.2,0.08,84.3,null,94.0,"pending","eucanutri_visualizacao.xlsx:solo_tabela!136"],[280,136,1,"{f03869d5-42af-404b-aca8-888de31e982f}",null,null,null,null,null,null,"1 e 2",null,null,5.3,null,2.6,null,0.13,4.3,"Muito baixa",0.18,"Média",1.37,null,1.84,null,0.23,null,0.7,"Baixa",2.0,80.0,360.0,1.6,0.05,78.2,null,32.5,"pending","eucanutri_visualizacao.xlsx:solo_tabela!137"],[281,137,1,"{f2ba6d9b-6a21-436f-bfe9-a1e6937e00e6}",null,null,null,null,null,null,"2",null,null,5.1,null,3.4,null,0.05,11.0,"Média",0.17,"Média",1.19,null,1.04,null,0.11,null,1.0,"Média",0.6,140.0,38.0,1.8,0.04,67.8,null,42.0,"pending","eucanutri_visualizacao.xlsx:solo_tabela!138"],[282,138,1,"{9a5244d6-abd0-4ee2-ab75-ffdf7a1c3a5d}",null,null,null,null,null,null,"1 e 2",null,null,4.8,null,3.1,null,0.15,null,"Muito alta",0.38,"Muito alta",0.53,null,1.5,null,0.2,null,0.7,"Baixa",1.4,74.5,142.5,1.6,0.15,59.5,null,23.5,"pending","eucanutri_visualizacao.xlsx:solo_tabela!139"],[283,139,1,"{ddbbd32f-f0b3-4480-aeb4-1340bdff48b5}",null,null,null,null,null,null,"1",null,null,4.5,null,5.6,null,0.16,7.0,"Baixa",0.26,"Alta",0.44,null,0.41,null,0.05,null,0.4,"Muito baixa",0.7,94.0,5.9,0.5,0.12,29.0,null,43.0,"pending","eucanutri_visualizacao.xlsx:solo_tabela!140"],[284,140,1,"{fc960f95-e1b5-4b4f-b96d-64a9db8f6a9a}",null,null,null,null,null,null,"4",null,null,5.0,null,2.1,null,0.05,6.0,"Baixa",0.18,"Média",1.59,null,1.88,null,0.1,null,0.4,"Muito baixa",0.6,37.0,53.0,0.6,0.09,86.2,null,46.0,"pending","eucanutri_visualizacao.xlsx:solo_tabela!141"],[285,141,1,"{f4033ab5-6cd6-4686-abb7-765059b60bf3}",null,null,null,null,null,null,"1 e 2",null,null,4.8,null,8.7,null,0.22,7.5,"Baixa",0.22,"Alta",0.42,null,0.38,null,0.11,null,0.5,"Baixa",0.9,130.0,4.6,0.4,0.1,33.0,null,33.5,"pending","eucanutri_visualizacao.xlsx:solo_tabela!142"],[286,142,1,"{cf31da6e-4f65-452d-b584-2e94b3f3b4cb}",null,null,null,null,null,null,"3 e 5",null,null,4.9,null,9.3,null,0.24,8.5,"Baixa",0.29,"Alta",0.63,null,0.55,null,0.15,null,0.9,"Baixa",0.7,230.0,18.3,1.1,0.06,35.1,null,40.5,"pending","eucanutri_visualizacao.xlsx:solo_tabela!143"],[287,143,1,"{f8fca4cc-2f74-4010-b369-91e25c546912}",null,null,null,null,null,null,"6 e 8",null,null,4.9,null,5.5,null,0.26,7.0,"Baixa",0.17,"Média",0.77,null,0.42,null,0.06,null,0.5,"Baixa",0.9,92.5,10.1,0.4,0.05,36.3,null,37.0,"pending","eucanutri_visualizacao.xlsx:solo_tabela!144"],[288,144,1,"{769093cb-97ff-48ae-8828-3226004d9d30}",null,null,null,null,null,null,"1 e 2",null,null,5.1,null,2.2,null,0.09,5.0,"Baixa",0.2,"Alta",0.75,null,0.96,null,0.09,null,0.4,"Muito baixa",0.5,48.0,14.5,0.3,0.07,67.7,null,43.0,"pending","eucanutri_visualizacao.xlsx:solo_tabela!145"]]$soil_data$::jsonb
) AS source_rows(r);

-- ============================================
-- 2. PRE-MIGRATION VALIDATION
-- ============================================

DO $$
DECLARE
    source_count integer;
    distinct_ids integer;
    distinct_samples integer;
    id118_count integer;
    id118_sample_keys integer;
    missing_plots integer;
    target_count integer;
BEGIN
    SELECT
        COUNT(*),
        COUNT(DISTINCT id_amostra_solo),
        COUNT(DISTINCT (id_origem, amostra_original))
    INTO source_count, distinct_ids, distinct_samples
    FROM soil_migration_source;

    SELECT COUNT(*), COUNT(DISTINCT amostra_original)
    INTO id118_count, id118_sample_keys
    FROM soil_migration_source
    WHERE id_origem = 118;

    SELECT COUNT(*)
    INTO missing_plots
    FROM soil_migration_source s
    LEFT JOIN eucanutri.parcelas_talhoes p
        ON p.id_parcela = s.id_parcela
    WHERE p.id_parcela IS NULL;

    SELECT COUNT(*) INTO target_count
    FROM eucanutri.analises_solo;

    IF source_count <> 144
       OR distinct_ids <> 144
       OR distinct_samples <> 144
       OR id118_count <> 2
       OR id118_sample_keys <> 2
       OR missing_plots <> 0
       OR target_count <> 0
    THEN
        RAISE EXCEPTION
        'Soil migration pre-check failed: source %, distinct IDs %, distinct samples %, ID 118 rows %, ID 118 samples %, missing plots %, existing target %',
        source_count, distinct_ids, distinct_samples, id118_count,
        id118_sample_keys, missing_plots, target_count;
    END IF;

    IF NOT EXISTS (
        SELECT 1 FROM soil_migration_source
        WHERE id_origem = 118 AND amostra_original = 1
    ) OR NOT EXISTS (
        SELECT 1 FROM soil_migration_source
        WHERE id_origem = 118 AND amostra_original = 2
    ) THEN
        RAISE EXCEPTION
        'Soil migration pre-check failed: ID 118 must contain samples 1 and 2';
    END IF;
END $$;

-- ============================================
-- 3. COPY SOIL ANALYSES
-- ============================================

INSERT INTO eucanutri.analises_solo (
    id_amostra_solo,
    id_origem,
    amostra_original,
    id_parcela,
    amostra_lab,
    laboratorio,
    dt_colheita,
    dt_analise,
    data_estimada,
    prof_amostragem_cm,
    zona_homogenea,
    textura,
    custo_eur,
    ph_h2o,
    ph_h2o_classe,
    mo_pct,
    mo_pct_classe,
    n_pct,
    p_mg_kg,
    p_classe,
    k_cmolc_kg,
    k_classe,
    ca_cmolc_kg,
    ca_classe,
    mg_cmolc_kg,
    mg_classe,
    na_cmolc_kg,
    na_classe,
    b_mg_kg,
    b_classe,
    cu_mg_kg,
    fe_mg_kg,
    mn_mg_kg,
    zn_mg_kg,
    ce_dsm,
    gsb_pct,
    gsb_pct_classe,
    terra_fina_pct,
    validation_status,
    source_reference
)
OVERRIDING SYSTEM VALUE
SELECT
    s.id_amostra_solo,
    s.id_origem,
    s.amostra_original,
    s.id_parcela,
    s.amostra_lab,
    s.laboratorio,
    s.dt_colheita,
    s.dt_analise,
    s.data_estimada,
    s.prof_amostragem_cm,
    s.zona_homogenea,
    s.textura,
    s.custo_eur,
    s.ph_h2o,
    s.ph_h2o_classe,
    s.mo_pct,
    s.mo_pct_classe,
    s.n_pct,
    s.p_mg_kg,
    s.p_classe,
    s.k_cmolc_kg,
    s.k_classe,
    s.ca_cmolc_kg,
    s.ca_classe,
    s.mg_cmolc_kg,
    s.mg_classe,
    s.na_cmolc_kg,
    s.na_classe,
    s.b_mg_kg,
    s.b_classe,
    s.cu_mg_kg,
    s.fe_mg_kg,
    s.mn_mg_kg,
    s.zn_mg_kg,
    s.ce_dsm,
    s.gsb_pct,
    s.gsb_pct_classe,
    s.terra_fina_pct,
    s.validation_status,
    s.source_reference
FROM soil_migration_source s
ORDER BY s.id_amostra_solo;

SELECT setval(
    pg_get_serial_sequence('eucanutri.analises_solo', 'id_amostra_solo'),
    (SELECT MAX(id_amostra_solo) FROM eucanutri.analises_solo),
    true
);

-- ============================================
-- 4. POST-MIGRATION VALIDATION
-- ============================================

DO $$
DECLARE
    target_count integer;
    distinct_ids integer;
    distinct_samples integer;
    id118_count integer;
    missing_plots integer;
    mismatched_records integer;
BEGIN
    SELECT
        COUNT(*),
        COUNT(DISTINCT id_amostra_solo),
        COUNT(DISTINCT (id_origem, amostra_original))
    INTO target_count, distinct_ids, distinct_samples
    FROM eucanutri.analises_solo;

    SELECT COUNT(*) INTO id118_count
    FROM eucanutri.analises_solo
    WHERE id_origem = 118;

    SELECT COUNT(*) INTO missing_plots
    FROM eucanutri.analises_solo a
    LEFT JOIN eucanutri.parcelas_talhoes p
        ON p.id_parcela = a.id_parcela
    WHERE p.id_parcela IS NULL;

    SELECT COUNT(*) INTO mismatched_records
    FROM eucanutri.analises_solo t
    FULL JOIN soil_migration_source s
        ON t.id_amostra_solo = s.id_amostra_solo
    WHERE t.id_amostra_solo IS NULL
       OR s.id_amostra_solo IS NULL
       OR t.id_amostra_solo IS DISTINCT FROM s.id_amostra_solo
       OR t.id_origem IS DISTINCT FROM s.id_origem
       OR t.amostra_original IS DISTINCT FROM s.amostra_original
       OR t.id_parcela IS DISTINCT FROM s.id_parcela
       OR t.amostra_lab IS DISTINCT FROM s.amostra_lab
       OR t.laboratorio IS DISTINCT FROM s.laboratorio
       OR t.dt_colheita IS DISTINCT FROM s.dt_colheita
       OR t.dt_analise IS DISTINCT FROM s.dt_analise
       OR t.data_estimada IS DISTINCT FROM s.data_estimada
       OR t.prof_amostragem_cm IS DISTINCT FROM s.prof_amostragem_cm
       OR t.zona_homogenea IS DISTINCT FROM s.zona_homogenea
       OR t.textura IS DISTINCT FROM s.textura
       OR t.custo_eur IS DISTINCT FROM s.custo_eur
       OR t.ph_h2o IS DISTINCT FROM s.ph_h2o
       OR t.ph_h2o_classe IS DISTINCT FROM s.ph_h2o_classe
       OR t.mo_pct IS DISTINCT FROM s.mo_pct
       OR t.mo_pct_classe IS DISTINCT FROM s.mo_pct_classe
       OR t.n_pct IS DISTINCT FROM s.n_pct
       OR t.p_mg_kg IS DISTINCT FROM s.p_mg_kg
       OR t.p_classe IS DISTINCT FROM s.p_classe
       OR t.k_cmolc_kg IS DISTINCT FROM s.k_cmolc_kg
       OR t.k_classe IS DISTINCT FROM s.k_classe
       OR t.ca_cmolc_kg IS DISTINCT FROM s.ca_cmolc_kg
       OR t.ca_classe IS DISTINCT FROM s.ca_classe
       OR t.mg_cmolc_kg IS DISTINCT FROM s.mg_cmolc_kg
       OR t.mg_classe IS DISTINCT FROM s.mg_classe
       OR t.na_cmolc_kg IS DISTINCT FROM s.na_cmolc_kg
       OR t.na_classe IS DISTINCT FROM s.na_classe
       OR t.b_mg_kg IS DISTINCT FROM s.b_mg_kg
       OR t.b_classe IS DISTINCT FROM s.b_classe
       OR t.cu_mg_kg IS DISTINCT FROM s.cu_mg_kg
       OR t.fe_mg_kg IS DISTINCT FROM s.fe_mg_kg
       OR t.mn_mg_kg IS DISTINCT FROM s.mn_mg_kg
       OR t.zn_mg_kg IS DISTINCT FROM s.zn_mg_kg
       OR t.ce_dsm IS DISTINCT FROM s.ce_dsm
       OR t.gsb_pct IS DISTINCT FROM s.gsb_pct
       OR t.gsb_pct_classe IS DISTINCT FROM s.gsb_pct_classe
       OR t.terra_fina_pct IS DISTINCT FROM s.terra_fina_pct
       OR t.validation_status IS DISTINCT FROM s.validation_status
       OR t.source_reference IS DISTINCT FROM s.source_reference;

    IF target_count <> 144
       OR distinct_ids <> 144
       OR distinct_samples <> 144
       OR id118_count <> 2
       OR missing_plots <> 0
       OR mismatched_records <> 0
    THEN
        RAISE EXCEPTION
        'Soil migration post-check failed: target %, distinct IDs %, distinct samples %, ID 118 rows %, missing plots %, mismatches %',
        target_count, distinct_ids, distinct_samples, id118_count,
        missing_plots, mismatched_records;
    END IF;
END $$;

COMMIT;
