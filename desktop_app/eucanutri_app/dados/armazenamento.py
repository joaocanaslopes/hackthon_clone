"""Local SQLite store: snapshot of the read tables, own visits and photos, metadata.

One connection shared by the UI and the sync worker thread, so every operation holds a lock.
"""
import json
import sqlite3
import threading
from datetime import datetime, timezone
from functools import wraps
from pathlib import Path

_ESQUEMA = """
CREATE TABLE IF NOT EXISTS snapshot (tabela TEXT, chave TEXT, dados TEXT, PRIMARY KEY (tabela, chave));
CREATE TABLE IF NOT EXISTS visitas (id TEXT PRIMARY KEY, estado TEXT, dados TEXT, atualizado_em TEXT);
CREATE TABLE IF NOT EXISTS fotos (id TEXT PRIMARY KEY, id_visita TEXT, caminho TEXT, estado TEXT, dados TEXT);
CREATE TABLE IF NOT EXISTS meta (chave TEXT PRIMARY KEY, valor TEXT);
"""
_CAMPOS_LOCAIS_DA_LINHA = ("_estado", "_atualizado_em")


def _bloqueado(metodo):
    @wraps(metodo)
    def envolvido(self, *args, **kwargs):
        with self._bloqueio:
            return metodo(self, *args, **kwargs)
    return envolvido


class Armazenamento:
    def __init__(self, caminho: Path):
        self._bloqueio = threading.RLock()
        self._con = sqlite3.connect(str(caminho), check_same_thread=False)
        self._con.execute("PRAGMA journal_mode=WAL")
        self._con.executescript(_ESQUEMA)

    @_bloqueado
    def substituir_tabela(self, tabela: str, linhas: list[dict], chave: str) -> None:
        with self._con:
            self._con.execute("DELETE FROM snapshot WHERE tabela = ?", (tabela,))
            self._con.executemany(
                "INSERT OR REPLACE INTO snapshot VALUES (?, ?, ?)",
                [(tabela, str(l[chave]), json.dumps(l, default=str)) for l in linhas],
            )

    @_bloqueado
    def linhas(self, tabela: str, **filtros) -> list[dict]:
        cursor = self._con.execute("SELECT dados FROM snapshot WHERE tabela = ? ORDER BY rowid", (tabela,))
        linhas = [json.loads(d) for (d,) in cursor]
        return [l for l in linhas if all(l.get(k) == v for k, v in filtros.items())]

    @_bloqueado
    def guardar_visita(self, visita: dict, estado: str) -> None:
        dados = {k: v for k, v in visita.items() if k not in _CAMPOS_LOCAIS_DA_LINHA}
        agora = datetime.now(timezone.utc).isoformat()
        with self._con:
            self._con.execute(
                "INSERT OR REPLACE INTO visitas VALUES (?, ?, ?, ?)",
                (visita["id_visita_verif_carencia"], estado, json.dumps(dados, default=str), agora),
            )

    @_bloqueado
    def marcar_visita(self, id_visita: str, estado: str, se_atualizado_em: str | None = None) -> bool:
        """Change only the state; with se_atualizado_em, only if nobody saved the visit since it was read."""
        sql, args = "UPDATE visitas SET estado = ? WHERE id = ?", [estado, id_visita]
        if se_atualizado_em is not None:
            sql, args = sql + " AND atualizado_em = ?", args + [se_atualizado_em]
        with self._con:
            return self._con.execute(sql, args).rowcount == 1

    @staticmethod
    def _visita_de(estado, dados, atualizado_em) -> dict:
        return {**json.loads(dados), "_estado": estado, "_atualizado_em": atualizado_em}

    @_bloqueado
    def visita(self, id_visita: str) -> dict | None:
        linha = self._con.execute("SELECT estado, dados, atualizado_em FROM visitas WHERE id = ?", (id_visita,)).fetchone()
        return self._visita_de(*linha) if linha else None

    @_bloqueado
    def visitas(self, estado: str | None = None) -> list[dict]:
        sql, args = "SELECT estado, dados, atualizado_em FROM visitas", ()
        if estado:
            sql, args = sql + " WHERE estado = ?", (estado,)
        return [self._visita_de(*linha) for linha in self._con.execute(sql + " ORDER BY atualizado_em", args)]

    @_bloqueado
    def guardar_foto(self, foto: dict, caminho_ficheiro: Path, estado: str) -> None:
        with self._con:
            self._con.execute(
                "INSERT OR REPLACE INTO fotos VALUES (?, ?, ?, ?, ?)",
                (foto["id_foto"], foto["id_visita_verif_carencia"], str(caminho_ficheiro), estado, json.dumps(foto, default=str)),
            )

    @_bloqueado
    def fotos_da_visita(self, id_visita: str) -> list[dict]:
        cursor = self._con.execute("SELECT caminho, estado, dados FROM fotos WHERE id_visita = ? ORDER BY rowid", (id_visita,))
        return [{**json.loads(d), "_caminho": c, "_estado": e} for c, e, d in cursor]

    @_bloqueado
    def marcar_foto(self, id_foto: str, estado: str) -> None:
        with self._con:
            self._con.execute("UPDATE fotos SET estado = ? WHERE id = ?", (estado, id_foto))

    @_bloqueado
    def meta(self, chave: str) -> str | None:
        linha = self._con.execute("SELECT valor FROM meta WHERE chave = ?", (chave,)).fetchone()
        return linha[0] if linha else None

    @_bloqueado
    def definir_meta(self, chave: str, valor: str) -> None:
        with self._con:
            self._con.execute("INSERT OR REPLACE INTO meta VALUES (?, ?)", (chave, valor))
