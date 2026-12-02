"""Refresh the local snapshot of the read tables and the external-context cache."""
from collections.abc import Callable
from datetime import date, datetime, timezone

from eucanutri_app.dados.armazenamento import Armazenamento

TABELAS_LEITURA: dict[str, str] = {
    "parcelas_talhoes": "id_parcela",
    "analises_folhas": "id_amostra_folha",
    "analises_solo": "id_amostra_solo",
    "diagnose_visual": "id_diagnose",
    "referencia_classes": "id_referencia",
    "sintomas_nutrientes": "id_sintoma",
    "fotografias": "id_foto",
    "visitas_verif_carencia": "id_visita_verif_carencia",
    "tecnicos_talhoes": "id_parcela",  # RLS returns only the logged-in technician's rows, so id_parcela is unique
}


def descarregar_tudo(cliente, sessao, armazenamento: Armazenamento,
                     ao_progresso: Callable[[str], None] | None = None) -> dict[str, int]:
    # Fetch everything first: a failure halfway leaves the previous snapshot untouched.
    novas = {}
    for tabela in TABELAS_LEITURA:
        if ao_progresso:
            ao_progresso(tabela)
        novas[tabela] = cliente.selecionar(tabela, sessao)
    for tabela, linhas in novas.items():
        armazenamento.substituir_tabela(tabela, linhas, TABELAS_LEITURA[tabela])
    armazenamento.definir_meta("ultima_atualizacao", datetime.now(timezone.utc).isoformat())
    return {tabela: len(linhas) for tabela, linhas in novas.items()}


def atualizar_contexto(cliente, sessao, armazenamento: Armazenamento, id_parcela: str, data: date) -> list[dict]:
    linhas = cliente.rpc("contexto_parcela", {"id_parcela": id_parcela, "data_observacao": data.isoformat()}, sessao) or []
    anteriores = [l for l in armazenamento.linhas("contexto") if l["id_parcela"] != id_parcela]
    anteriores.append({"chave": f"{id_parcela}|{data.isoformat()}", "id_parcela": id_parcela,
                       "data": data.isoformat(), "linhas": linhas})
    armazenamento.substituir_tabela("contexto", anteriores, "chave")
    return linhas


def contexto_em_cache(armazenamento: Armazenamento, id_parcela: str) -> list[dict] | None:
    guardados = sorted(armazenamento.linhas("contexto", id_parcela=id_parcela), key=lambda l: l["data"])
    return guardados[-1]["linhas"] if guardados else None
