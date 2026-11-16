-- EucaNutri Database
-- Migration 15: Remove Fernanda's legacy tables from the public schema
--
-- The data now lives in schema eucanutri. Team decision (Fernanda), knowing that
-- public.foto (85 photos, 60 not in eucanutri.fotografias), public.visita
-- (144 visits) and public.historico (823 change records) are not in eucanutri.
--
-- Dropped tables: public.parcelas_talhoes, visita, amostra_solo, amostra_folha,
--                 diagnose_visual, referencia_classes, foto, historico
-- Dropped:        the trigger functions in schema privado and the schema itself
--
-- Kept: the climate tables (clima_*, catalogo_condicoes_externas,
--       matriz_decisao_imagem) and the views v_*; none depends on the dropped tables.
-- No CASCADE: the migration fails if anything else still depends on them.

BEGIN;

DROP TABLE
    public.amostra_folha,
    public.amostra_solo,
    public.diagnose_visual,
    public.foto,
    public.visita,
    public.parcelas_talhoes,
    public.referencia_classes,
    public.historico;

DROP FUNCTION
    privado.registar_alteracao(),
    privado.preencher_id_parcela(),
    privado.ligar_parcelas(),
    privado.calcular_classes_solo(),
    privado.calcular_classes_folha(),
    privado.recalcular_classes_visita(),
    privado.recalcular_classes_todas(),
    privado.encontrar_parcela(geometry, integer, text),
    privado.classe(text, text, double precision, double precision);

DROP SCHEMA privado;

COMMIT;
