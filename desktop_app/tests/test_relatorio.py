from datetime import date

from pypdf import PdfReader

from eucanutri_app.chave.motor import MotorIndisponivel
from eucanutri_app.dominio.talhao import Medicao, ResumoTalhao
from eucanutri_app.relatorio.montar import AVISO_FINAL, TEXTO_CHAVE_PENDENTE, montar_relatorio
from eucanutri_app.relatorio.pdf import exportar_pdf

VISITA = {"id_visita_verif_carencia": "v1", "id_parcela": "p1", "dt_visita": "2026-12-02T10:00:00",
          "responsavel_registo": "Ana", "evid_seca": "Sim", "evid_geada": "Não", "hipotese_tecnico": "P"}


def _resumo(folha=None, contexto=None):
    folha = folha or []
    return ResumoTalhao(parcela={"id_parcela": "p1", "dcr_ext_14": "CAFEDE", "cod_talhao": "T038_EG"},
                        folha=folha, solo=[], historico_folha={}, carencias_folha=[], diagnoses=[], fotos=[],
                        contexto=contexto, visitas=[])


def _imagem(top):
    probs = {c: 0.02 for c in ["B", "K", "N", "P", "normal", "não nutricional"]}
    probs[top] = 0.9
    return probs


def _ev(relatorio, nutriente):
    return next(e for e in relatorio.evidencias if e.nutriente == nutriente)


def test_evidencia_a_favor_de_p_com_analise_e_imagem():
    resumo = _resumo([Medicao("P", 0.06, "Muito baixa", "%", date(2024, 5, 1))])
    rel = montar_relatorio(VISITA, resumo, MotorIndisponivel().avaliar(VISITA), _imagem("P"), "em cache")
    assert [e.nutriente for e in rel.evidencias] == ["N", "P", "K", "B"]
    assert _ev(rel, "P").a_favor == ["Análise foliar 2024-05-01: Muito baixa", "Imagem: 90% P"]


def test_evidencia_contra_quando_imagem_normal():
    resumo = _resumo([Medicao("N", 1.7, "Média", "%", date(2024, 5, 1))])
    rel = montar_relatorio(VISITA, resumo, MotorIndisponivel().avaliar(VISITA), _imagem("normal"), "em cache")
    assert "Análise foliar 2024-05-01: Média" in _ev(rel, "N").contra
    assert "Imagem: classe mais provável normal" in _ev(rel, "N").contra


def test_causas_alternativas_vem_dos_evid_sim():
    contexto = [{"codigo": "CE01", "condicao": "Défice hídrico", "estado": "dados_insuficientes"},
                {"codigo": "CE04", "condicao": "pH do solo", "estado": "provavel"}]
    rel = montar_relatorio(VISITA, _resumo(contexto=contexto), MotorIndisponivel().avaliar(VISITA), None, "em cache")
    assert rel.causas_alternativas == ["Evidência de seca observada no campo", "pH do solo (CE04): provavel"]


def test_chave_pendente_tem_texto_fixo():
    assert TEXTO_CHAVE_PENDENTE == "Resultado da chave: pendente (regras ainda não integradas)"
    assert AVISO_FINAL == "Este relatório apresenta hipóteses para confirmação pelo técnico. Não constitui um diagnóstico."


def test_relatorio_sem_dados(tmp_path):
    rel = montar_relatorio({"id_visita_verif_carencia": "v2", "id_parcela": "p1"}, _resumo(), MotorIndisponivel().avaliar({}), None, "em cache")
    assert all(e.a_favor == [] for e in rel.evidencias)
    assert exportar_pdf(rel, tmp_path / "r.pdf").exists()


def test_pdf_contem_aviso_final(tmp_path):
    rel = montar_relatorio(VISITA, _resumo(), MotorIndisponivel().avaliar(VISITA), _imagem("P"), "em cache")
    texto = " ".join(p.extract_text() for p in PdfReader(exportar_pdf(rel, tmp_path / "r.pdf")).pages)
    texto = " ".join(texto.split())
    assert AVISO_FINAL in texto
    assert TEXTO_CHAVE_PENDENTE in texto
    assert "dados insuficientes" in texto


def test_solo_em_carencia_conta_a_favor_e_da_hipotese():
    resumo = _resumo([Medicao("P", 0.06, "Baixa", "%", date(2024, 5, 1))])
    resumo.solo = [Medicao("P", 7, "Baixa", "mg/kg", None)]
    rel = montar_relatorio(VISITA, resumo, MotorIndisponivel().avaliar(VISITA), None, "em cache")
    assert "Análise de solo sem data: Baixa" in _ev(rel, "P").a_favor
    assert rel.hipoteses == ["P"]
