# =============================================================
#  database.py — Operações com SQLite
# =============================================================

import sqlite3
import json
from datetime import datetime
from config import DB_PATH


def get_conn():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    """Cria as tabelas se não existirem."""
    conn = get_conn()
    c = conn.cursor()
    c.executescript("""
        CREATE TABLE IF NOT EXISTS imoveis (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            site_nome   TEXT    NOT NULL,
            site_url    TEXT    NOT NULL,
            imovel_url  TEXT    NOT NULL UNIQUE,
            titulo      TEXT,
            descoberto  TEXT    NOT NULL,
            notificado  INTEGER NOT NULL DEFAULT 0
        );

        CREATE TABLE IF NOT EXISTS verificacoes (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            site_nome   TEXT    NOT NULL,
            data_hora   TEXT    NOT NULL,
            total_links INTEGER NOT NULL DEFAULT 0,
            novos       INTEGER NOT NULL DEFAULT 0,
            status      TEXT    NOT NULL DEFAULT 'ok',
            erro        TEXT
        );

        CREATE INDEX IF NOT EXISTS idx_imovel_url ON imoveis (imovel_url);
        CREATE INDEX IF NOT EXISTS idx_descoberto ON imoveis (descoberto);
    """)
    conn.commit()
    conn.close()


def imovel_existe(url: str) -> bool:
    conn = get_conn()
    row = conn.execute("SELECT 1 FROM imoveis WHERE imovel_url = ?", (url,)).fetchone()
    conn.close()
    return row is not None


def salvar_imovel(site_nome: str, site_url: str, imovel_url: str, titulo: str = None):
    """Insere um imóvel novo. Retorna True se inserido, False se já existia."""
    conn = get_conn()
    try:
        conn.execute(
            "INSERT INTO imoveis (site_nome, site_url, imovel_url, titulo, descoberto) VALUES (?,?,?,?,?)",
            (site_nome, site_url, imovel_url, titulo, datetime.now().strftime("%Y-%m-%d %H:%M:%S")),
        )
        conn.commit()
        return True
    except sqlite3.IntegrityError:
        return False
    finally:
        conn.close()


def marcar_notificados(ids: list):
    if not ids:
        return
    conn = get_conn()
    conn.execute(
        f"UPDATE imoveis SET notificado=1 WHERE id IN ({','.join('?'*len(ids))})",
        ids,
    )
    conn.commit()
    conn.close()


def buscar_nao_notificados():
    conn = get_conn()
    rows = conn.execute(
        "SELECT * FROM imoveis WHERE notificado = 0 ORDER BY descoberto DESC"
    ).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def buscar_novos_do_dia(data=None):
    if data is None:
        data = datetime.now().strftime("%Y-%m-%d")
    conn = get_conn()
    rows = conn.execute(
        "SELECT * FROM imoveis WHERE descoberto LIKE ? ORDER BY descoberto DESC",
        (f"{data}%",),
    ).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def buscar_todos(limit=200):
    conn = get_conn()
    rows = conn.execute(
        "SELECT * FROM imoveis ORDER BY descoberto DESC LIMIT ?", (limit,)
    ).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def registrar_verificacao(site_nome, total, novos, status="ok", erro=None):
    conn = get_conn()
    conn.execute(
        "INSERT INTO verificacoes (site_nome, data_hora, total_links, novos, status, erro) VALUES (?,?,?,?,?,?)",
        (site_nome, datetime.now().strftime("%Y-%m-%d %H:%M:%S"), total, novos, status, erro),
    )
    conn.commit()
    conn.close()


def buscar_verificacoes(limit=50):
    conn = get_conn()
    rows = conn.execute(
        "SELECT * FROM verificacoes ORDER BY data_hora DESC LIMIT ?", (limit,)
    ).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def estatisticas():
    conn = get_conn()
    total = conn.execute("SELECT COUNT(*) FROM imoveis").fetchone()[0]
    hoje = conn.execute(
        "SELECT COUNT(*) FROM imoveis WHERE descoberto LIKE ?",
        (datetime.now().strftime("%Y-%m-%d") + "%",),
    ).fetchone()[0]
    por_site = conn.execute(
        "SELECT site_nome, COUNT(*) as qtd FROM imoveis GROUP BY site_nome ORDER BY qtd DESC"
    ).fetchall()
    conn.close()
    return {
        "total": total,
        "hoje": hoje,
        "por_site": [dict(r) for r in por_site],
    }
