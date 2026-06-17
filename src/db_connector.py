import json
import pyodbc
from contextlib import contextmanager
from pathlib import Path


def load_config() -> dict:
    config_path = Path(__file__).parent.parent / "config.json"
    with open(config_path, encoding="utf-8") as f:
        return json.load(f)


def build_connection_string(cfg: dict) -> str:
    db = cfg["database"]
    return (
        f"DRIVER={db['driver']};"
        f"SERVER={db['server']};"
        f"DATABASE={db['database']};"
        f"Trusted_Connection={db['trusted_connection']};"
    )


def _candidate_connection_strings(cfg: dict) -> list[str]:
    """
    Yerel named instance baglantilarinda shared-memory fallback'i dener.

    Bazi makinelerde SQL Browser/TCP kapali oldugu icin
    SUNUCUADI\\INSTANCE gibi named instance'lar yalnizca
    shared memory (`Network=dbmslpcn`) ile erisilebilir olur.
    """
    base = build_connection_string(cfg)
    candidates = [base]

    server = cfg.get("database", {}).get("server", "")
    if "\\" in server:
        candidates.append(base + "Network=dbmslpcn;")

    return candidates


@contextmanager
def get_connection():
    cfg = load_config()
    last_error = None
    conn = None

    for conn_str in _candidate_connection_strings(cfg):
        try:
            conn = pyodbc.connect(conn_str)
            break
        except pyodbc.Error as exc:
            last_error = exc

    if conn is None:
        raise last_error

    try:
        yield conn
    finally:
        conn.close()
