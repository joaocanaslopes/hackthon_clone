"""Dichotomous key engine. v1 ships without the rules (the QField expressions are still being located)."""
from dataclasses import dataclass, field
from typing import Protocol


@dataclass
class ResultadoChave:
    disponivel: bool
    ramo: str | None = None
    padroes: dict[str, str | None] = field(default_factory=lambda: {"N": None, "P": None, "K": None, "B": None})
    resultado: str | None = None
    fundamentacao: str | None = None
    versao: str | None = None


class MotorChave(Protocol):
    def avaliar(self, visita: dict) -> ResultadoChave: ...


class MotorIndisponivel:
    def avaliar(self, visita: dict) -> ResultadoChave:
        return ResultadoChave(disponivel=False)


def motor_atual() -> MotorChave:
    # The one place to plug in the real key v0.1 rules when they are ported from QField.
    return MotorIndisponivel()
