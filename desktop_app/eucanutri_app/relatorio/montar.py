"""Builds the visit report: evidence for and against each nutrient, alternative causes, limits."""
from dataclasses import dataclass
from datetime import date

from eucanutri_app.chave.campos import SECOES
from eucanutri_app.chave.motor import ResultadoChave
from eucanutri_app.dominio.talhao import CLASSES_CARENCIA, ResumoTalhao

NUTRIENTES = ["N", "P", "K", "B"]
CLASSES_ADEQUADAS = ("Média", "Alta", "Muito alta")
LIMIAR_IMAGEM = 0.40
ESTADOS_SEM_EVIDENCIA = ("dados_insuficientes", "ausente")
TEXTO_CHAVE_PENDENTE = "Resultado da chave: pendente (regras ainda não integradas)"
AVISO_FINAL = "Este relatório apresenta hipóteses para confirmação pelo técnico. Não constitui um diagnóstico."
COLUNAS_EVIDENCIA = [c for s in SECOES for c in s.campos if c.coluna.startswith("evid_") and c.tipo == "sim_nao"]


@dataclass
class Evidencia:
    nutriente: str
    a_favor: list[str]
    contra: list[str]


@dataclass
class Relatorio:
    titulo: str
    talhao: dict
    data_visita: date
    tecnico: str
    chave: ResultadoChave
    imagem: dict[str, float] | None
    laboratorio: ResumoTalhao
    contexto: list[dict] | None
    contexto_origem: str
    causas_alternativas: list[str]
    evidencias: list[Evidencia]
    hipotese_tecnico: str | None
    aviso_final: str


def _evidencia(nutriente: str, resumo: ResumoTalhao, chave: ResultadoChave, imagem: dict[str, float] | None) -> Evidencia:
    a_favor, contra = [], []
    medicao = next((m for m in resumo.folha if m.nutriente == nutriente), None)
    if medicao and medicao.classe:
        texto = f"Análise foliar {medicao.data or 'sem data'}: {medicao.classe}"
        if medicao.classe in CLASSES_CARENCIA:
            a_favor.append(texto)
        elif medicao.classe in CLASSES_ADEQUADAS:
            contra.append(texto)
    if imagem:
        topo = max(imagem, key=imagem.get)
        if topo == nutriente and imagem[topo] >= LIMIAR_IMAGEM:
            a_favor.append(f"Imagem: {round(imagem[topo] * 100)}% {nutriente}")
        elif topo in ("normal", "não nutricional"):
            contra.append(f"Imagem: classe mais provável {topo}")
    if chave.disponivel and chave.padroes.get(nutriente) == "Compatível":
        a_favor.append(f"Chave dicotómica: padrão compatível com {nutriente}")
    return Evidencia(nutriente, a_favor, contra)


def _causas(visita: dict, contexto: list[dict] | None) -> list[str]:
    causas = [c.rotulo for c in COLUNAS_EVIDENCIA if visita.get(c.coluna) == "Sim"]
    for linha in contexto or []:
        if linha.get("estado") not in ESTADOS_SEM_EVIDENCIA:
            causas.append(f"{linha.get('condicao')} ({linha.get('codigo')}): {linha.get('estado')}")
    return causas


def montar_relatorio(visita: dict, resumo: ResumoTalhao, chave: ResultadoChave,
                     imagem: dict[str, float] | None, contexto_origem: str) -> Relatorio:
    parcela = resumo.parcela
    dt = visita.get("dt_visita")
    return Relatorio(
        titulo=f"Relatório de visita · {parcela.get('dcr_ext_14') or ''} {parcela.get('cod_talhao') or ''}".strip(),
        talhao=parcela,
        data_visita=date.fromisoformat(str(dt)[:10]) if dt else date.today(),
        tecnico=visita.get("responsavel_registo") or "",
        chave=chave,
        imagem=imagem,
        laboratorio=resumo,
        contexto=resumo.contexto,
        contexto_origem=contexto_origem,
        causas_alternativas=_causas(visita, resumo.contexto),
        evidencias=[_evidencia(n, resumo, chave, imagem) for n in NUTRIENTES],
        hipotese_tecnico=visita.get("hipotese_tecnico"),
        aviso_final=AVISO_FINAL,
    )
