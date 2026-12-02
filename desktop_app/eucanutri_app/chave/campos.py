"""Fields of the visit form, mapped to eucanutri.visitas_verif_carencia.

The option lists below must be aligned with the QField form once its project is found.
"""
from dataclasses import dataclass

SIM_NAO = ["Sim", "Não"]


@dataclass(frozen=True)
class Campo:
    coluna: str
    rotulo: str
    tipo: str  # "sim_nao" | "escolha" | "texto" | "data"
    opcoes: list[str] | None = None


@dataclass(frozen=True)
class Secao:
    titulo: str
    campos: list[Campo]


def _sn(coluna: str, rotulo: str) -> Campo:
    return Campo(coluna, rotulo, "sim_nao", SIM_NAO)


def _txt(coluna: str, rotulo: str) -> Campo:
    return Campo(coluna, rotulo, "texto")


SECOES: list[Secao] = [
    Secao("Contexto e despiste", [
        _sn("evid_seca", "Evidência de seca observada no campo"),
        _sn("evid_encharcamento", "Evidência de encharcamento observada no campo"),
        _sn("evid_geada", "Evidência de geada observada no campo"),
        _sn("evid_herbicida", "Evidência de dano por herbicida"),
        _sn("evid_pragas", "Pragas observadas"),
        _txt("praga_suspeita", "Praga suspeita"),
        _sn("evid_doencas", "Doenças observadas"),
        _txt("doenca_suspeita", "Doença suspeita"),
        _sn("evid_danos_mecanicos", "Danos mecânicos observados"),
        _sn("evid_problema_radicular", "Problema radicular observado"),
        _sn("evid_outro_factor", "Outro fator observado"),
        _txt("outro_factor_desc", "Outro fator (descrição)"),
        _txt("descricao_factores", "Descrição dos fatores"),
        _sn("fertilizacao_recente", "Fertilização recente"),
        Campo("dt_ultima_fertilizacao", "Data da última fertilização", "data"),
        _txt("fertilizacao_descricao", "Fertilização (descrição)"),
        _sn("herbicida_recente", "Herbicida recente"),
        Campo("dt_ultima_herbicida", "Data do último herbicida", "data"),
        _txt("contexto_obervacoes", "Observações do contexto"),
    ]),
    Secao("Sintomas", [
        _sn("sintomas_visiveis", "Há sintomas visíveis"),
        Campo("abrangencia", "Abrangência", "escolha", ["Generalizada", "Localizada"]),
        _sn("inicio_conhecido", "Início dos sintomas conhecido"),
        _txt("fonte_inicio", "Fonte da informação sobre o início"),
        Campo("inicio_tecidos", "Primeiros tecidos afetados", "escolha", ["Velhos", "Jovens", "Todos"]),
        _txt("distrib_actual", "Distribuição atual"),
        _sn("clorose_uniform", "Clorose uniforme"),
        _sn("manchas_roxas", "Manchas roxas"),
        _sn("arroxeamento_geral", "Arroxeamento generalizado"),
        _sn("pontuacoes_vermelhas", "Pontuações vermelhas"),
        _sn("alteracao_marginal", "Alteração marginal"),
        _txt("cor_marginal", "Cor da margem"),
        _sn("padrao_v_invertido", "Padrão em V invertido"),
        _sn("necrose_margem", "Necrose na margem"),
        _sn("necrose_ponta", "Necrose na ponta"),
        _sn("necrose_internerval", "Necrose internerval"),
        _sn("necrose_outro", "Outra necrose"),
        _txt("necrose_outro_descricao", "Outra necrose (descrição)"),
        _sn("deformacao_jovens", "Deformação das folhas jovens"),
        _sn("nervuras_salientes", "Nervuras salientes"),
        _sn("folhas_espessas", "Folhas espessas"),
        _sn("folhas_menores", "Folhas menores"),
        _sn("morte_gomo_apical", "Morte do gomo apical"),
        _sn("perda_dominancia", "Perda de dominância apical"),
        _sn("rebentacao_excessiva", "Rebentação excessiva"),
        _sn("entrenos_curtos", "Entrenós curtos"),
        _sn("queda_precoce", "Queda precoce de folhas"),
        _txt("referencia_comparacao", "Referência de comparação"),
        _txt("observacoes", "Observações"),
    ]),
    Secao("Conclusão do técnico", [
        Campo("hipotese_tecnico", "Hipótese do técnico", "escolha", ["N", "P", "K", "B", "Não nutricional", "Sem carência", "Indeterminado"]),
        _txt("conclusao_tecnica", "Conclusão técnica"),
        _txt("acao_seguinte", "Ação seguinte"),
    ]),
]


def rotulo(coluna: str) -> str:
    return next((c.rotulo for s in SECOES for c in s.campos if c.coluna == coluna), coluna)
