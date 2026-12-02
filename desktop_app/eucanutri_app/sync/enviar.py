"""Upload queued visits and their photos. Every step is an upsert, so a retry never duplicates."""
import mimetypes
import re
from dataclasses import dataclass, field
from pathlib import Path

from eucanutri_app.dados.armazenamento import Armazenamento
from eucanutri_app.sync.cliente import SessaoExpirada


@dataclass
class ResultadoEnvio:
    enviadas: int = 0
    falhadas: list[tuple[str, str]] = field(default_factory=list)
    sessao_expirada: bool = False


def _sem_locais(linha: dict) -> dict:
    return {k: v for k, v in linha.items() if not k.startswith("_")}


def chave_storage(id_foto: str) -> str:
    """Storage keys only take a safe character set: 'foto_visita_{uuid}' becomes 'foto_visita_uuid'."""
    return re.sub(r"[^A-Za-z0-9_.-]", "", id_foto)


def _enviar_visita(cliente, sessao, armazenamento: Armazenamento, visita: dict) -> None:
    id_visita = visita["id_visita_verif_carencia"]
    cliente.inserir_ou_atualizar("visitas_verif_carencia", [_sem_locais(visita)], sessao, "id_visita_verif_carencia")
    for foto in armazenamento.fotos_da_visita(id_visita):
        if foto["_estado"] == "enviada":
            continue
        ficheiro = Path(foto["_caminho"])
        caminho = f"visitas/{sessao.user_id}/{chave_storage(foto['id_foto'])}{ficheiro.suffix.lower()}"
        tipo = mimetypes.guess_type(ficheiro.name)[0] or "application/octet-stream"
        cliente.enviar_ficheiro("fotos", caminho, ficheiro.read_bytes(), tipo, sessao)
        cliente.inserir_ou_atualizar("fotos_visitas", [{**_sem_locais(foto), "photo_path": caminho}], sessao, "id_foto")
        armazenamento.marcar_foto(foto["id_foto"], "enviada")
    try:
        cliente.rpc("ce_guardar_contexto_visita", {"p_visita": id_visita}, sessao)
    except SessaoExpirada:
        raise
    except Exception:
        pass  # best effort: the visit and photos are on the server; the context can be saved later by the team
    # Only the state changes, and only if the technician did not edit the visit while it was being sent.
    armazenamento.marcar_visita(id_visita, "enviada", visita.get("_atualizado_em"))


def enviar_pendentes(cliente, sessao, armazenamento: Armazenamento) -> ResultadoEnvio:
    resultado = ResultadoEnvio()
    for visita in armazenamento.visitas("pendente"):
        try:
            _enviar_visita(cliente, sessao, armazenamento, visita)
            resultado.enviadas += 1
        except SessaoExpirada:
            resultado.sessao_expirada = True
            return resultado
        except Exception as erro:  # network or server error: keep it queued, try the next one
            resultado.falhadas.append((visita["id_visita_verif_carencia"], str(erro) or type(erro).__name__))
    return resultado
