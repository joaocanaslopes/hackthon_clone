"""Local SQLite store: snapshot of the read tables, own visits and photos, metadata."""
import json
import sqlite3
from datetime import datetime, timezone
from pathlib import Path

_ESQUEMA = """
CREATE TABLE IF NOT EXISTS snapshot (tabela TEXT, chave TEXT, dados TEXT, PRIMARY KEY (tabela, chave));
CREATE TABLE IF NOT EXISTS visitas (id TEXT PRIMARY KEY, estado TEXT, dados TEXT, atualizado_em TEXT);
CREATE TABLE IF NOT EXISTS fotos (id TEXT PRIMARY KEY, id_visita TEXT, caminho TEXT, estado TEXT, dados TEXT);
CREATE TABLE IF NOT EXISTS meta (chave TEXT PRIMARY KEY, valor TEXT);
"""


class Armazenamento:
    def __init__(self, caminho: Path):
        self._con = sqlite3.connect(str(caminho), check_same_thread=False)
        self._con.execute("PRAGMA journal_mode=WAL")
        self._con.executescript(_ESQUEMA)

    def substituir_tabela(self, tabela: str, linhas: list[dict], chave: str) -> None:
        with self._con:
            self._con.execute("DELETE FROM snapshot WHERE tabela = ?", (tabela,))
            self._con.executemany(
                "INSERT OR REPLACE INTO snapshot VALUES (?, ?, ?)",
                [(tabela, str(l[chave]), json.dumps(l, default=str)) for l in linhas],
            )

    def linhas(self, tabela: str, **filtros) -> list[dict]:
        cursor = self._con.execute("SELECT dados FROM snapshot WHERE tabela = ? ORDER BY rowid", (tabela,))
        linhas = [json.loads(d) for (d,) in cursor]
        return [l for l in linhas if all(l.get(k) == v for k, v in filtros.items())]

    def guardar_visita(self, visita: dict, estado: str) -> None:
        dados = {k: v for k, v in visita.items() if k != "_estado"}
        agora = datetime.now(timezone.utc).isoformat()
        with self._con:
            self._con.execute(
                "INSERT OR REPLACE INTO visitas VALUES (?, ?, ?, ?)",
                (visita["id_visita_verif_carencia"], estado, json.dumps(dados, default=str), agora),
            )

    def visita(self, id_visita: str) -> dict | None:
        linha = self._con.execute("SELECT estado, dados FROM visitas WHERE id = ?", (id_visita,)).fetchone()
        return {**json.loads(linha[1]), "_estado": linha[0]} if linha else None

    def visitas(self, estado: str | None = None) -> list[dict]:
        sql, args = "SELECT estado, dados FROM visitas", ()
        if estado:
            sql, args = sql + " WHERE estado = ?", (estado,)
        return [{**json.loads(d), "_estado": e} for e, d in self._con.execute(sql + " ORDER BY atualizado_em", args)]

    def guardar_foto(self, foto: dict, caminho_ficheiro: Path, estado: str) -> None:
        with self._con:
            self._con.execute(
                "INSERT OR REPLACE INTO fotos VALUES (?, ?, ?, ?, ?)",
                (foto["id_foto"], foto["id_visita_verif_carencia"], str(caminho_ficheiro), estado, json.dumps(foto, default=str)),
            )

    def fotos_da_visita(self, id_visita: str) -> list[dict]:
        cursor = self._con.execute("SELECT caminho, estado, dados FROM fotos WHERE id_visita = ? ORDER BY rowid", (id_visita,))
        return [{**json.loads(d), "_caminho": c, "_estado": e} for c, e, d in cursor]

    def marcar_foto(self, id_foto: str, estado: str) -> None:
        with self._con:
            self._con.execute("UPDATE fotos SET estado = ? WHERE id = ?", (estado, id_foto))

    def meta(self, chave: str) -> str | None:
        linha = self._con.execute("SELECT valor FROM meta WHERE chave = ?", (chave,)).fetchone()
        return linha[0] if linha else None

    def definir_meta(self, chave: str, valor: str) -> None:
        with self._con:
            self._con.execute("INSERT OR REPLACE INTO meta VALUES (?, ?)", (chave, valor))
