from eucanutri_app.chave.campos import SECOES
from eucanutri_app.chave.motor import MotorIndisponivel, motor_atual

# Columns of eucanutri.visitas_verif_carencia on 2026-12-02.
COLUNAS_VISITA = (
    "id_visita_verif_carencia id_parcela dt_visita responsavel_registo clone idade sintomas_visiveis abrangencia "
    "evid_seca evid_encharcamento evid_geada evid_herbicida evid_pragas praga_suspeita evid_doencas doenca_suspeita "
    "evid_danos_mecanicos evid_problema_radicular evid_outro_factor outro_factor_desc descricao_factores "
    "fertilizacao_recente dt_ultima_fertilizacao fertilizacao_descricao herbicida_recente dt_ultima_herbicida "
    "contexto_obervacoes inicio_conhecido distrib_actual clorose_uniform manchas_roxas arroxeamento_geral "
    "pontuacoes_vermelhas alteracao_marginal cor_marginal padrao_v_invertido necrose_margem necrose_ponta "
    "necrose_internerval necrose_outro necrose_outro_descricao deformacao_jovens nervuras_salientes folhas_espessas "
    "folhas_menores morte_gomo_apical perda_dominancia rebentacao_excessiva entrenos_curtos queda_precoce "
    "referencia_comparacao observacoes chave_versao ramo_chave padrao_n padrao_p padrao_k padrao_b "
    "n_padroes_compativeis avaliacao_condicionada despiste_incompleto dados_em_falta resultado_chave "
    "fundamentacao_chave limitacoes_chave dt_calculo hipotese_tecnico estado_validacao conclusao_tecnica "
    "metodo_validacao validado_por dt_validacao acao_seguinte fonte_inicio inicio_tecidos"
).split()


def _colunas():
    return [c.coluna for s in SECOES for c in s.campos]


def test_motor_atual_indisponivel():
    resultado = motor_atual().avaliar({"clorose_uniform": "Sim"})
    assert isinstance(motor_atual(), MotorIndisponivel)
    assert not resultado.disponivel
    assert resultado.padroes == {"N": None, "P": None, "K": None, "B": None}
    assert resultado.resultado is None and resultado.ramo is None


def test_todas_as_colunas_existem_na_tabela():
    assert set(_colunas()) <= set(COLUNAS_VISITA)
    assert len(_colunas()) == len(set(_colunas()))


def test_colunas_da_chave_nao_estao_no_formulario():
    proibidas = {"ramo_chave", "padrao_n", "padrao_p", "padrao_k", "padrao_b", "resultado_chave", "fundamentacao_chave"}
    assert not proibidas & set(_colunas())


def test_seccoes_e_tipos():
    assert [s.titulo for s in SECOES] == ["Contexto e despiste", "Sintomas", "Conclusão do técnico"]
    campos = {c.coluna: c for s in SECOES for c in s.campos}
    assert campos["evid_seca"].tipo == "sim_nao" and campos["evid_seca"].opcoes == ["Sim", "Não"]
    assert campos["inicio_tecidos"].opcoes == ["Velhos", "Jovens", "Todos"]
    assert campos["dt_ultima_fertilizacao"].tipo == "data"
