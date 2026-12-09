"""Previsões da IA e validações no Supabase.

ESCRITAS: `gravar_visita`, `executar_plano_previsao`, `gravar_validacao` e `gravar_validacao_campo` são as únicas
funções que escrevem na base de dados. Só são chamadas dentro de `if st.button(...)` de commit, depois de o técnico
rever o que vai ser gravado.
O resto deste módulo só monta linhas (sem efeitos) ou lê.
"""
import mimetypes
from dataclasses import dataclass, field
from pathlib import Path

from eucanutri_web import ponte  # noqa: F401
from eucanutri_app.sync.enviar import chave_storage
from eucanutri_web.ia.hibrido import CLASSES, VERSAO_REGRAS, ResultadoDiagnostico

DECISOES = {
    "confirmada": "Confirmar a classe prevista",
    "corrigida": "Corrigir para outra classe",
    "rejeitada": "Rejeitar (fotografia/previsão sem valor diagnóstico)",
    "inconclusiva": "Inconclusiva (precisa de mais informação)",
}
# Validação direta de visitas que não passaram pela IA (eucanutri.validacoes_campo): a referência é a hipótese do técnico.
DECISOES_CAMPO = {
    "confirmada": "Confirmar a hipótese do técnico",
    "corrigida": "Corrigir / definir outra classe",
    "rejeitada": "Rejeitar (fotografia sem valor diagnóstico)",
    "inconclusiva": "Inconclusiva (precisa de mais informação)",
}
# O questionário (campo hipotese_tecnico) não usa os nomes das classes do modelo: N, P, K, B, Não nutricional,
# Sem carência, Indeterminado. "Indeterminado" (ou vazio) não tem classe equivalente.
_CLASSE_DA_HIPOTESE = {
    "n": "N", "p": "P", "k": "K", "b": "B",
    "não nutricional": "não nutricional", "nao nutricional": "não nutricional",
    "sem carência": "normal", "sem carencia": "normal",
}
BUCKET_FOTOS = "fotos"


# --- montar linhas (puro) ---------------------------------------------------------------------------------------

def _arredondar(probabilidades: dict[str, float]) -> dict[str, float]:
    return {c: round(float(probabilidades[c]), 6) for c in CLASSES}


def linha_previsao(resultado: ResultadoDiagnostico, id_foto: str, localizacao: dict | None, clima: dict | None,
                   nome_tecnico: str) -> dict:
    """Linha para eucanutri.previsoes_modelo. criado_por fica a cargo da base de dados (auth.uid())."""
    return {
        "id_foto": id_foto,
        "modelo": resultado.modelo,
        "versao_modelo": resultado.versao_modelo,
        "versao_regras": VERSAO_REGRAS,
        "classe_prevista_original": resultado.classe_original,
        "confianca_original": round(resultado.confianca_original, 5),
        "probabilidades_originais": _arredondar(resultado.probabilidades_originais),
        "classe_prevista": resultado.classe,
        "confianca": round(resultado.confianca, 5),
        "probabilidades_ajustadas": _arredondar(resultado.probabilidades_ajustadas),
        "regras_aplicadas": list(resultado.regras),
        "contexto": dict(resultado.filtros),
        "localizacao": localizacao,
        "clima": clima,
        "criado_por_nome": nome_tecnico or None,
    }


def erros_validacao(decisao: str, classe_validada: str | None, classe_prevista: str, fundamento: str,
                    apta_treino: bool, tecnico_nome: str) -> list[str]:
    """As mesmas regras da base de dados (CHECK + trigger), verificadas antes de gravar."""
    erros = []
    if decisao not in DECISOES:
        erros.append("Escolha uma decisão.")
    if decisao in ("confirmada", "corrigida") and classe_validada not in CLASSES:
        erros.append("Indique a classe final.")
    if decisao == "confirmada" and classe_validada != classe_prevista:
        erros.append(f"Para confirmar, a classe final tem de ser a prevista ({classe_prevista}); "
                     "escolha 'corrigida' para outra classe.")
    if decisao == "corrigida" and classe_validada == classe_prevista:
        erros.append("Uma correção tem de indicar uma classe diferente da prevista.")
    if decisao == "corrigida" and not (fundamento or "").strip():
        erros.append("Uma correção tem de ter fundamento.")
    if apta_treino and decisao not in ("confirmada", "corrigida"):
        erros.append("Só fotografias com classe confirmada ou corrigida podem ser marcadas aptas para treino.")
    if not (tecnico_nome or "").strip():
        erros.append("Identifique o técnico.")
    return erros


def linha_validacao(id_previsao: str, decisao: str, classe_validada: str | None, fundamento: str,
                    apta_treino: bool, tecnico_nome: str) -> dict:
    """Linha para eucanutri.validacoes_previsao. tecnico_id e validado_em ficam a cargo da base de dados."""
    com_classe = decisao in ("confirmada", "corrigida")
    return {
        "id_previsao": id_previsao,
        "decisao": decisao,
        "classe_validada": classe_validada if com_classe else None,
        "fundamento": (fundamento or "").strip() or None,
        "apta_treino": bool(apta_treino) and com_classe,
        "tecnico_nome": tecnico_nome.strip(),
    }


def classe_da_hipotese(hipotese: str | None) -> str | None:
    """Classe do modelo equivalente à hipótese do técnico no questionário; None se não houver (vazio, 'Indeterminado')."""
    return _CLASSE_DA_HIPOTESE.get((hipotese or "").strip().casefold())


def erros_validacao_campo(decisao: str, classe_validada: str | None, classe_hipotese: str | None, fundamento: str,
                          apta_treino: bool, tecnico_nome: str) -> list[str]:
    """As regras da tabela validacoes_campo (CHECK) verificadas antes de gravar, mais a coerência com a hipótese:
    confirmar = a classe da hipótese do técnico; corrigir = outra classe (qualquer, se não houver hipótese com classe)."""
    erros = []
    com_classe = decisao in ("confirmada", "corrigida")
    if decisao not in DECISOES_CAMPO:
        erros.append("Escolha uma decisão.")
    if com_classe and classe_validada not in CLASSES:
        erros.append("Indique a classe final.")
    elif decisao == "confirmada" and classe_hipotese is None:
        erros.append("A visita não tem uma hipótese do técnico com classe para confirmar; escolha 'corrigida' "
                     "e indique a classe com fundamento.")
    elif decisao == "confirmada" and classe_validada != classe_hipotese:
        erros.append(f"Para confirmar, a classe final tem de ser a da hipótese do técnico ({classe_hipotese}); "
                     "escolha 'corrigida' para outra classe.")
    elif decisao == "corrigida" and classe_hipotese is not None and classe_validada == classe_hipotese:
        erros.append(f"Uma correção tem de indicar uma classe diferente da hipótese do técnico ({classe_hipotese}).")
    if decisao in ("corrigida", "rejeitada") and not (fundamento or "").strip():
        erros.append("Uma correção ou rejeição tem de ter fundamento.")
    if apta_treino and not com_classe:
        erros.append("Só fotografias com classe confirmada ou corrigida podem ser marcadas aptas para treino.")
    if not (tecnico_nome or "").strip():
        erros.append("Identifique o técnico.")
    return erros


def linha_validacao_campo(id_foto: str, decisao: str, classe_validada: str | None, fundamento: str,
                          apta_treino: bool, tecnico_nome: str, tecnico_id: str) -> dict:
    """Linha para eucanutri.validacoes_campo. tecnico_id é o auth.uid() da sessão (a RLS exige que seja o próprio);
    validado_em fica a cargo da base de dados."""
    com_classe = decisao in ("confirmada", "corrigida")
    return {
        "id_foto": id_foto,
        "decisao": decisao,
        "classe_validada": classe_validada if com_classe else None,
        "fundamento": (fundamento or "").strip() or None,
        "apta_treino": bool(apta_treino) and com_classe,
        "tecnico_id": tecnico_id,
        "tecnico_nome": tecnico_nome.strip(),
    }


def caminho_storage(user_id: str, id_foto: str, nome_ficheiro: str) -> str:
    """O mesmo formato da desktop_app: visitas/<auth uid>/<id_foto seguro>.<ext>."""
    return f"visitas/{user_id}/{chave_storage(id_foto)}{Path(nome_ficheiro).suffix.lower() or '.jpg'}"


@dataclass
class PlanoPrevisao:
    """O que um commit de previsão vai gravar, por ordem. Mostrado ao técnico antes de confirmar."""
    linha_previsao: dict
    visita_nova: dict | None = None             # eucanutri.visitas_verif_carencia (só se a visita ainda não existe)
    foto_nova: dict | None = None               # eucanutri.fotos_visitas (só se a fotografia é nova)
    foto_bytes: bytes | None = None
    passos: list[str] = field(default_factory=list)

    def descrever(self) -> list[str]:
        passos = []
        if self.visita_nova:
            passos.append(f"Criar a visita {self.visita_nova['id_visita_verif_carencia']} "
                          f"(talhão {self.visita_nova['id_parcela']}) em visitas_verif_carencia")
        if self.foto_nova:
            passos.append(f"Enviar a fotografia para Storage ({BUCKET_FOTOS}/…) e criar {self.foto_nova['id_foto']} "
                          "em fotos_visitas")
        passos.append(f"Inserir a previsão ({self.linha_previsao['modelo']}: "
                      f"{self.linha_previsao['classe_prevista']}) em previsoes_modelo")
        return passos


# --- escritas (só a partir de botões de commit) -----------------------------------------------------------------

def gravar_visita(cliente, sessao, visita: dict) -> None:
    """Upsert por id (como a desktop_app): repetir após uma falha de rede não duplica."""
    cliente.inserir_ou_atualizar("visitas_verif_carencia", [visita], sessao, "id_visita_verif_carencia")


def executar_plano_previsao(cliente, sessao, plano: PlanoPrevisao) -> dict:
    """Grava visita (se nova) → fotografia (se nova) → previsão. Os dois primeiros passos são idempotentes;
    a previsão é o último passo, por isso uma falha a meio nunca deixa uma previsão sem fotografia."""
    if plano.visita_nova:
        gravar_visita(cliente, sessao, plano.visita_nova)
    if plano.foto_nova:
        foto = dict(plano.foto_nova)
        caminho = caminho_storage(sessao.user_id, foto["id_foto"], foto.get("filename") or "foto.jpg")
        tipo = mimetypes.guess_type(caminho)[0] or "image/jpeg"
        cliente.enviar_ficheiro(BUCKET_FOTOS, caminho, plano.foto_bytes, tipo, sessao)
        foto["photo_path"] = caminho
        cliente.inserir_ou_atualizar("fotos_visitas", [foto], sessao, "id_foto")
    gravadas = cliente.inserir("previsoes_modelo", [plano.linha_previsao], sessao)
    return gravadas[0] if gravadas else {}


def gravar_validacao(cliente, sessao, linha: dict) -> dict:
    gravadas = cliente.inserir("validacoes_previsao", [linha], sessao)
    return gravadas[0] if gravadas else {}


def gravar_validacao_campo(cliente, sessao, linha: dict) -> dict:
    """INSERT em eucanutri.validacoes_campo (só inserção: uma nova revisão da mesma fotografia substitui a anterior)."""
    gravadas = cliente.inserir("validacoes_campo", [linha], sessao)
    return gravadas[0] if gravadas else {}


# --- leituras ---------------------------------------------------------------------------------------------------

def pendentes(cliente, sessao, limite: int = 200) -> list[dict]:
    return cliente.consultar("v_previsoes_pendentes", sessao, ordem="criado_em.asc", limite=limite)


def elegiveis_treino(cliente, sessao, limite: int = 500) -> list[dict]:
    """Exemplos elegíveis de todas as origens; `origem_rotulo` = 'previsao_ia' ou 'campo_direto'."""
    return cliente.consultar("v_exemplos_elegiveis_treino_todos", sessao, ordem="validado_em.desc", limite=limite)


def fotos_sem_previsao_pendentes(cliente, sessao, limite: int = 200) -> list[dict]:
    """Fotografias de visitas sem previsão da IA e sem validação de campo (fila de validação direta). Ordenadas aqui
    (mais recentes primeiro) para não depender de colunas da vista."""
    linhas = cliente.consultar("v_fotos_sem_previsao_pendentes", sessao, limite=limite)
    return sorted(linhas, key=lambda f: str(f.get("dt_visita") or ""), reverse=True)


def validacoes_campo_recentes(cliente, sessao, limite: int = 100) -> list[dict]:
    return cliente.consultar("validacoes_campo", sessao, ordem="validado_em.desc", limite=limite)


def validacoes_recentes(cliente, sessao, limite: int = 100) -> list[dict]:
    return cliente.consultar("validacoes_previsao", sessao, ordem="validado_em.desc", limite=limite)


def previsoes_das_fotos(cliente, sessao, ids_fotos: list[str]) -> list[dict]:
    if not ids_fotos:
        return []
    lista = ",".join(f'"{i}"' for i in ids_fotos)
    return cliente.consultar("previsoes_modelo", sessao, filtros=[("id_foto", f"in.({lista})")],
                             ordem="criado_em.desc")


def fotos_da_visita(cliente, sessao, id_visita: str) -> list[dict]:
    return cliente.consultar("fotos_visitas", sessao, filtros=[("id_visita_verif_carencia", f"eq.{id_visita}")])


def descarregar_foto(cliente, sessao, photo_path: str) -> bytes:
    return cliente.baixar_ficheiro(BUCKET_FOTOS, photo_path, sessao)


def contexto_externo_visita(cliente, sessao, id_visita: str) -> list[dict]:
    """CE01–CE12 guardados para a visita (public.v_ce_contexto_visitas_atual), só para pistas nas perguntas."""
    return cliente.consultar("v_ce_contexto_visitas_atual", sessao, esquema="public",
                             filtros=[("id_visita_verif_carencia", f"eq.{id_visita}")])
