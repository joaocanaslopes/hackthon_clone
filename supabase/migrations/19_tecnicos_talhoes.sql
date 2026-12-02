-- EucaNutri Database
-- Migration 19: Stands assigned to each technician (desktop app home page)
--
-- The team fills this table in Supabase (Table Editor) when it decides who follows which stand.
-- A technician only reads their own rows; only the project owner (dashboard / service role) writes.
-- Empty table = the app shows the technician's starred stands, or all stands.

CREATE TABLE IF NOT EXISTS eucanutri.tecnicos_talhoes (
    user_id    uuid    NOT NULL REFERENCES auth.users (id) ON DELETE CASCADE,
    id_parcela varchar NOT NULL REFERENCES eucanutri.parcelas_talhoes (id_parcela) ON UPDATE CASCADE ON DELETE CASCADE,
    criado_em  timestamptz NOT NULL DEFAULT now(),
    PRIMARY KEY (user_id, id_parcela)
);
CREATE INDEX IF NOT EXISTS tecnicos_talhoes_id_parcela_idx ON eucanutri.tecnicos_talhoes (id_parcela);

COMMENT ON TABLE eucanutri.tecnicos_talhoes IS
    'Stands each technician follows, shown first on the desktop app home page. Filled by the project team.';

ALTER TABLE eucanutri.tecnicos_talhoes ENABLE ROW LEVEL SECURITY;
REVOKE ALL ON eucanutri.tecnicos_talhoes FROM anon, authenticated;
GRANT SELECT ON eucanutri.tecnicos_talhoes TO authenticated;
CREATE POLICY tecnicos_ler_os_seus ON eucanutri.tecnicos_talhoes
    FOR SELECT TO authenticated USING (user_id = auth.uid());
