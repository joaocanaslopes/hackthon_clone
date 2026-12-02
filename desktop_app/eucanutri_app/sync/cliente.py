"""Supabase over HTTPS (Auth, PostgREST, Storage, RPC) with the technician's own session."""
from dataclasses import dataclass

import httpx

from eucanutri_app.config import Config

PAGINA = 1000


class SessaoExpirada(Exception):
    """The server answered 401: the technician must log in again."""


class SemRede(Exception):
    """No connection to Supabase."""


@dataclass(frozen=True)
class Sessao:
    access_token: str
    refresh_token: str
    user_id: str
    nome: str
    expira_em: int


class ClienteSupabase:
    def __init__(self, config: Config, http: httpx.Client | None = None):
        self._url = config.supabase_url
        self._chave = config.chave_publica
        self._http = http or httpx.Client(timeout=20)

    def _pedido(self, metodo: str, caminho: str, sessao: Sessao | None = None, **kwargs) -> httpx.Response:
        cabecalhos = {"apikey": self._chave, **kwargs.pop("headers", {})}
        if sessao:
            cabecalhos["Authorization"] = f"Bearer {sessao.access_token}"
        try:
            resposta = self._http.request(metodo, self._url + caminho, headers=cabecalhos, **kwargs)
        except (httpx.ConnectError, httpx.TimeoutException) as erro:
            raise SemRede(str(erro)) from erro
        if resposta.status_code == 401:
            raise SessaoExpirada()
        resposta.raise_for_status()
        return resposta

    def _sessao(self, dados: dict) -> Sessao:
        utilizador = dados["user"]
        nome = (utilizador.get("user_metadata") or {}).get("full_name") or utilizador.get("email", "")
        return Sessao(dados["access_token"], dados["refresh_token"], utilizador["id"], nome, int(dados.get("expires_at", 0)))

    def entrar(self, email: str, senha: str) -> Sessao:
        resposta = self._pedido("POST", "/auth/v1/token", params={"grant_type": "password"}, json={"email": email, "password": senha})
        return self._sessao(resposta.json())

    def renovar(self, refresh_token: str) -> Sessao:
        resposta = self._pedido("POST", "/auth/v1/token", params={"grant_type": "refresh_token"}, json={"refresh_token": refresh_token})
        return self._sessao(resposta.json())

    def selecionar(self, tabela: str, sessao: Sessao, esquema: str = "eucanutri", colunas: str = "*") -> list[dict]:
        linhas: list[dict] = []
        while True:
            inicio = len(linhas)
            cabecalhos = {"Accept-Profile": esquema, "Range-Unit": "items", "Range": f"{inicio}-{inicio + PAGINA - 1}"}
            pagina = self._pedido("GET", f"/rest/v1/{tabela}", sessao, params={"select": colunas}, headers=cabecalhos).json()
            linhas.extend(pagina)
            if len(pagina) < PAGINA:
                return linhas

    def inserir_ou_atualizar(self, tabela: str, linhas: list[dict], sessao: Sessao, chave: str) -> None:
        cabecalhos = {"Content-Profile": "eucanutri", "Prefer": "resolution=merge-duplicates,return=minimal"}
        self._pedido("POST", f"/rest/v1/{tabela}", sessao, params={"on_conflict": chave}, json=linhas, headers=cabecalhos)

    def rpc(self, funcao: str, args: dict, sessao: Sessao, esquema: str = "public") -> list[dict] | None:
        resposta = self._pedido("POST", f"/rest/v1/rpc/{funcao}", sessao, json=args, headers={"Content-Profile": esquema})
        return resposta.json() if resposta.content else None

    def enviar_ficheiro(self, bucket: str, caminho: str, dados: bytes, tipo: str, sessao: Sessao) -> None:
        cabecalhos = {"Content-Type": tipo, "x-upsert": "true"}
        self._pedido("POST", f"/storage/v1/object/{bucket}/{caminho}", sessao, content=dados, headers=cabecalhos)

    def baixar_ficheiro(self, bucket: str, caminho: str, sessao: Sessao) -> bytes:
        return self._pedido("GET", f"/storage/v1/object/authenticated/{bucket}/{caminho}", sessao).content
