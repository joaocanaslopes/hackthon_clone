-- EucaNutri Database
-- Migration 17: Deficiency symptoms by nutrient (task 690)
--
-- New table: eucanutri.sintomas_nutrientes  19 rows, one per symptom
--
-- Source: RAIZ (2019). Avaliação nutricional por diagnose visual - Nota
-- explicativa da ficha de campo operacional, março 2019
-- (Docuentos/Guia visual simplificado.pdf), pages 2-6.
-- Texts follow the guide. The guide gives no symptoms for Cu, Zn, Fe, Mn
-- ("outras carências"), so they are not in the table.

BEGIN;

CREATE TABLE eucanutri.sintomas_nutrientes (
    id_sintoma          bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    nutriente           character varying NOT NULL,
    mobilidade          character varying NOT NULL,
    primeiros_sintomas  character varying NOT NULL,
    ordem               integer NOT NULL,
    sintoma             text NOT NULL,
    fonte               character varying NOT NULL,
    pagina              integer NOT NULL,
    UNIQUE (nutriente, ordem)
);

COMMENT ON TABLE eucanutri.sintomas_nutrientes IS
'Deficiency symptoms by nutrient for Eucalyptus globulus,
one row per symptom, from the RAIZ visual diagnosis guide (2019).';
COMMENT ON COLUMN eucanutri.sintomas_nutrientes.mobilidade IS
'Mobility of the nutrient in the plant (móvel / imóvel), page 6 of the guide.';
COMMENT ON COLUMN eucanutri.sintomas_nutrientes.primeiros_sintomas IS
'Where the first symptoms appear.';

ALTER TABLE eucanutri.sintomas_nutrientes ENABLE ROW LEVEL SECURITY;
GRANT SELECT ON eucanutri.sintomas_nutrientes TO service_role;

INSERT INTO eucanutri.sintomas_nutrientes
    (nutriente, mobilidade, primeiros_sintomas, ordem, sintoma, fonte, pagina)
SELECT s.nutriente, s.mobilidade, s.primeiros_sintomas, s.ordem, s.sintoma,
       'RAIZ (2019). Avaliação nutricional por diagnose visual - Nota explicativa da ficha de campo operacional',
       s.pagina
FROM (VALUES
    ('N', 'móvel', 'tecidos mais velhos (terço inferior da copa e base de ramos)', 1,
     'Amarelecimento (clorose) progressivo das folhas.', 2),
    ('N', 'móvel', 'tecidos mais velhos (terço inferior da copa e base de ramos)', 2,
     'Pequenas pontuações avermelhadas distribuídas no limbo foliar.', 2),
    ('N', 'móvel', 'tecidos mais velhos (terço inferior da copa e base de ramos)', 3,
     'Senescência precoce das folhas, com subsequente desfolha.', 2),

    ('P', 'móvel', 'tecidos mais velhos (terço inferior da copa e base de ramos)', 1,
     'Pontuações ou manchas roxas sobre o limbo foliar, próximas à margem, que podem evoluir para necrose de cor branca ou castanha.', 3),
    ('P', 'móvel', 'tecidos mais velhos (terço inferior da copa e base de ramos)', 2,
     'Folhas com cor arroxeada generalizada em caso de deficiência severa.', 3),
    ('P', 'móvel', 'tecidos mais velhos (terço inferior da copa e base de ramos)', 3,
     'Atraso da floração, com grande queda na produção de sementes.', 3),

    ('K', 'móvel', 'tecidos mais velhos (terço inferior da copa e base de ramos)', 1,
     'Coloração avermelhada ou amarelada ao longo das margens (clorose marginal em forma de "V" invertido), progredindo para necrose apical ou internerval.', 3),
    ('K', 'móvel', 'tecidos mais velhos (terço inferior da copa e base de ramos)', 2,
     'Senescência precoce das folhas.', 3),
    ('K', 'móvel', 'tecidos mais velhos (terço inferior da copa e base de ramos)', 3,
     'Árvores mais sensíveis à deficiência hídrica do solo.', 3),

    ('Mg', 'móvel', 'tecidos mais velhos (terço inferior da copa e base de ramos)', 1,
     'Clorose internerval das folhas, com reticulado verde e grosso sobre fundo amarelado ou arroxeado.', 4),
    ('Mg', 'móvel', 'tecidos mais velhos (terço inferior da copa e base de ramos)', 2,
     'Necrose localizada próxima à base da folha, dependendo do grau da deficiência.', 4),
    ('Mg', 'móvel', 'tecidos mais velhos (terço inferior da copa e base de ramos)', 3,
     'Amarelecimento e senescência das folhas em caso de deficiência severa.', 4),

    ('Ca', 'imóvel', 'tecidos mais jovens (terço superior da copa e gemas apicais)', 1,
     'Deformação e encarquilhamento das folhas novas (margens do limbo voltadas para o lado superior da folha).', 4),
    ('Ca', 'imóvel', 'tecidos mais jovens (terço superior da copa e gemas apicais)', 2,
     'Clorose evoluindo para necrose nas margens e pontas das folhas.', 4),
    ('Ca', 'imóvel', 'tecidos mais jovens (terço superior da copa e gemas apicais)', 3,
     'Cessa o crescimento apical (morte das gemas apicais e de rebentos novos).', 4),

    ('B', 'imóvel', 'tecidos mais jovens (terço superior da copa e gemas apicais)', 1,
     'Deformação ou coloração marginal amarelada ou arroxeada das folhas, podendo progredir a todo o limbo com exceção da região basal.', 2),
    ('B', 'imóvel', 'tecidos mais jovens (terço superior da copa e gemas apicais)', 2,
     'Folhas menores, mais grossas, encarquilhadas e quebradiças, com nervuras muito salientes.', 2),
    ('B', 'imóvel', 'tecidos mais jovens (terço superior da copa e gemas apicais)', 3,
     'Perda de dominância apical por morte da gema apical ("seca de ponteiro"), em caso de deficiência severa.', 2),
    ('B', 'imóvel', 'tecidos mais jovens (terço superior da copa e gemas apicais)', 4,
     'Rebentação excessiva com entrenós mais curtos; fissuras na casca, de onde podem emergir gomas escuras.', 2)
) AS s(nutriente, mobilidade, primeiros_sintomas, ordem, sintoma, pagina);

DO $$
BEGIN
    IF (SELECT COUNT(*) FROM eucanutri.sintomas_nutrientes) <> 19 THEN
        RAISE EXCEPTION 'Expected 19 symptoms';
    END IF;
END $$;

COMMIT;
