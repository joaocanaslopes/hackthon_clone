"""One full sync: upload the queue (renewing an expired session once), then refresh data and context."""
from datetime import date

from eucanutri_app.dados.armazenamento import Armazenamento
from eucanutri_app.sync.cliente import SessaoExpirada
from eucanutri_app.sync.descarregar import atualizar_contexto, descarregar_tudo
from eucanutri_app.sync.enviar import ResultadoEnvio, enviar_pendentes


def _data_visita(visita: dict) -> date:
    texto = str(visita.get("dt_visita") or "")[:10]
    return date.fromisoformat(texto) if texto else date.today()


def sincronizar(cliente, guarda, armazenamento: Armazenamento) -> ResultadoEnvio:
    sessao = guarda.carregar()
    if sessao is None:
        return ResultadoEnvio(sessao_expirada=True)
    pendentes = armazenamento.visitas("pendente")
    resultado = enviar_pendentes(cliente, sessao, armazenamento)
    if resultado.sessao_expirada:
        try:
            sessao = cliente.renovar(sessao.refresh_token)
        except Exception:
            return resultado
        guarda.guardar(sessao)
        resultado = enviar_pendentes(cliente, sessao, armazenamento)
        if resultado.sessao_expirada:
            return resultado

    descarregar_tudo(cliente, sessao, armazenamento)
    enviadas = {v["id_visita_verif_carencia"] for v in armazenamento.visitas("enviada")}
    for visita in pendentes:
        if visita["id_visita_verif_carencia"] in enviadas:
            atualizar_contexto(cliente, sessao, armazenamento, visita["id_parcela"], _data_visita(visita))
    return resultado
