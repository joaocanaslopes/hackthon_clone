"""Keeps the session in Windows Credential Manager so the app opens offline."""
import json
from dataclasses import asdict

import keyring
from keyring.errors import PasswordDeleteError

from eucanutri_app.sync.cliente import Sessao

SERVICO = "EucaNutri"
NOME = "sessao"


class GuardaSessao:
    def guardar(self, sessao: Sessao) -> None:
        keyring.set_password(SERVICO, NOME, json.dumps(asdict(sessao)))

    def carregar(self) -> Sessao | None:
        texto = keyring.get_password(SERVICO, NOME)
        return Sessao(**json.loads(texto)) if texto else None

    def apagar(self) -> None:
        try:
            keyring.delete_password(SERVICO, NOME)
        except PasswordDeleteError:
            pass
