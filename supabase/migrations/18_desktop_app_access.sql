-- EucaNutri Database
-- Migration 18: Access for the EucaNutri desktop app (RAIZ technicians)
--
-- Technicians log in with their own Supabase Auth account (role authenticated).
-- They read the stand history and write their own diagnostic visits and photos.
-- created_by is filled by the database from the login, so a technician can only
-- change rows they created. Visits imported from QField (created_by null) are read-only.
--
-- Applied to project gcwxfaihhanxpltnigjl on 2026-12-02 (migration desktop_app_access).
-- Schema eucanutri was already exposed in Supabase > Settings > API > Exposed schemas.

BEGIN;

-- Ownership ---------------------------------------------------------------------------------
ALTER TABLE eucanutri.visitas_verif_carencia ADD COLUMN IF NOT EXISTS created_by uuid DEFAULT auth.uid();
ALTER TABLE eucanutri.fotos_visitas ADD COLUMN IF NOT EXISTS created_by uuid DEFAULT auth.uid();
COMMENT ON COLUMN eucanutri.visitas_verif_carencia.created_by IS 'Auth user who created the visit in the desktop app; null for QField imports.';
COMMENT ON COLUMN eucanutri.fotos_visitas.created_by IS 'Auth user who uploaded the photo from the desktop app.';

-- Read --------------------------------------------------------------------------------------
GRANT USAGE ON SCHEMA eucanutri TO authenticated;
GRANT SELECT ON eucanutri.parcelas_talhoes, eucanutri.analises_folhas, eucanutri.analises_solo,
                eucanutri.diagnose_visual, eucanutri.referencia_classes, eucanutri.sintomas_nutrientes,
                eucanutri.fotografias, eucanutri.visitas_verif_carencia, eucanutri.fotos_visitas
      TO authenticated;

CREATE POLICY tecnicos_ler ON eucanutri.parcelas_talhoes    FOR SELECT TO authenticated USING (true);
CREATE POLICY tecnicos_ler ON eucanutri.analises_folhas     FOR SELECT TO authenticated USING (true);
CREATE POLICY tecnicos_ler ON eucanutri.analises_solo       FOR SELECT TO authenticated USING (true);
CREATE POLICY tecnicos_ler ON eucanutri.diagnose_visual     FOR SELECT TO authenticated USING (true);
CREATE POLICY tecnicos_ler ON eucanutri.referencia_classes  FOR SELECT TO authenticated USING (true);
CREATE POLICY tecnicos_ler ON eucanutri.sintomas_nutrientes FOR SELECT TO authenticated USING (true);
CREATE POLICY tecnicos_ler ON eucanutri.fotografias         FOR SELECT TO authenticated USING (true);
CREATE POLICY tecnicos_ler ON eucanutri.visitas_verif_carencia FOR SELECT TO authenticated USING (true);
CREATE POLICY tecnicos_ler ON eucanutri.fotos_visitas       FOR SELECT TO authenticated USING (true);

-- Write own visits and photos (upsert = INSERT ... ON CONFLICT DO UPDATE) -------------------------
GRANT INSERT, UPDATE ON eucanutri.visitas_verif_carencia, eucanutri.fotos_visitas TO authenticated;

CREATE POLICY tecnicos_inserir ON eucanutri.visitas_verif_carencia
    FOR INSERT TO authenticated WITH CHECK (created_by = auth.uid());
CREATE POLICY tecnicos_alterar ON eucanutri.visitas_verif_carencia
    FOR UPDATE TO authenticated USING (created_by = auth.uid()) WITH CHECK (created_by = auth.uid());
CREATE POLICY tecnicos_inserir ON eucanutri.fotos_visitas
    FOR INSERT TO authenticated WITH CHECK (created_by = auth.uid());
CREATE POLICY tecnicos_alterar ON eucanutri.fotos_visitas
    FOR UPDATE TO authenticated USING (created_by = auth.uid()) WITH CHECK (created_by = auth.uid());

-- Photos in Storage: fotos/visitas/<auth uid>/<id_foto>.<ext> -------------------------------------
CREATE POLICY tecnicos_fotos_ler ON storage.objects FOR SELECT TO authenticated
    USING (bucket_id = 'fotos' AND (storage.foldername(name))[1] = 'visitas' AND (storage.foldername(name))[2] = auth.uid()::text);
CREATE POLICY tecnicos_fotos_inserir ON storage.objects FOR INSERT TO authenticated
    WITH CHECK (bucket_id = 'fotos' AND (storage.foldername(name))[1] = 'visitas' AND (storage.foldername(name))[2] = auth.uid()::text);
CREATE POLICY tecnicos_fotos_alterar ON storage.objects FOR UPDATE TO authenticated
    USING (bucket_id = 'fotos' AND (storage.foldername(name))[1] = 'visitas' AND (storage.foldername(name))[2] = auth.uid()::text);

-- External context ------------------------------------------------------------------------------
GRANT EXECUTE ON FUNCTION public.contexto_parcela(varchar, date) TO authenticated;
GRANT EXECUTE ON FUNCTION public.ce_guardar_contexto_visita(varchar) TO authenticated;

COMMIT;
