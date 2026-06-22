# -*- coding: utf-8 -*-
"""
db_connection.py

Gerenciador de conexão com SQL Server via pyodbc:
 - Autenticação Windows (Trusted Connection) ou SQL Server (usuário/senha)
 - Teste de conexão
 - Perfis salvos em disco (~/.sql_corrector/connections.json)
 - Senha armazenada com criptografia simétrica (Fernet) quando o pacote
   'cryptography' está disponível; caso contrário cai para uma ofuscação
   simples em base64 (claramente avisada como NÃO segura).

Requer o driver ODBC do SQL Server instalado no sistema operacional
(ex.: "ODBC Driver 17 for SQL Server" ou "ODBC Driver 18 for SQL Server").
"""

from __future__ import annotations

import base64
import json
import os
from dataclasses import dataclass, asdict
from pathlib import Path
from typing import List, Optional, Tuple

try:
    import pyodbc
except ImportError:  # pragma: no cover - tratado na camada de GUI
    pyodbc = None

APP_DIR = Path.home() / ".sql_corrector"
PROFILES_FILE = APP_DIR / "connections.json"
KEY_FILE = APP_DIR / "secret.key"


# ---------------------------------------------------------------------------
# Criptografia simples da senha (opcional, melhor-esforço)
# ---------------------------------------------------------------------------

def _get_fernet():
    try:
        from cryptography.fernet import Fernet
    except ImportError:
        return None

    APP_DIR.mkdir(parents=True, exist_ok=True)
    if KEY_FILE.exists():
        key = KEY_FILE.read_bytes()
    else:
        key = Fernet.generate_key()
        KEY_FILE.write_bytes(key)
        try:
            os.chmod(KEY_FILE, 0o600)
        except OSError:
            pass
    return Fernet(key)


def encrypt_password(plain: str) -> str:
    if not plain:
        return ""
    fernet = _get_fernet()
    if fernet is not None:
        return "enc:" + fernet.encrypt(plain.encode("utf-8")).decode("ascii")
    # fallback inseguro, apenas ofuscação
    return "b64:" + base64.b64encode(plain.encode("utf-8")).decode("ascii")


def decrypt_password(stored: str) -> str:
    if not stored:
        return ""
    if stored.startswith("enc:"):
        fernet = _get_fernet()
        if fernet is None:
            raise RuntimeError(
                "Senha foi criptografada com 'cryptography', mas o pacote não "
                "está instalado neste ambiente. Instale com: pip install cryptography"
            )
        return fernet.decrypt(stored[4:].encode("ascii")).decode("utf-8")
    if stored.startswith("b64:"):
        return base64.b64decode(stored[4:].encode("ascii")).decode("utf-8")
    return stored  # texto puro (não deveria ocorrer)


# ---------------------------------------------------------------------------
# Perfil de conexão
# ---------------------------------------------------------------------------

@dataclass
class ConnectionProfile:
    name: str = "Padrão"
    server: str = "localhost"
    port: int = 1433
    database: str = "ETRADE"
    auth_type: str = "windows"  # "windows" ou "sql"
    username: str = ""
    password_enc: str = ""      # já criptografada/ofuscada
    encrypt: bool = True
    trust_server_certificate: bool = True
    driver: str = "ODBC Driver 17 for SQL Server"
    timeout: int = 10

    def to_dict(self) -> dict:
        return asdict(self)

    @classmethod
    def from_dict(cls, d: dict) -> "ConnectionProfile":
        valid = set(cls.__dataclass_fields__.keys())
        return cls(**{k: v for k, v in d.items() if k in valid})

    def set_password(self, plain: str) -> None:
        self.password_enc = encrypt_password(plain)

    def get_password(self) -> str:
        return decrypt_password(self.password_enc)

    def build_connection_string(self) -> str:
        parts = [
            f"DRIVER={{{self.driver}}}",
            f"SERVER={self.server},{self.port}" if self.port else f"SERVER={self.server}",
            f"DATABASE={self.database}",
        ]
        if self.auth_type == "windows":
            parts.append("Trusted_Connection=yes")
        else:
            parts.append(f"UID={self.username}")
            parts.append(f"PWD={self.get_password()}")
        parts.append(f"Encrypt={'yes' if self.encrypt else 'no'}")
        parts.append(f"TrustServerCertificate={'yes' if self.trust_server_certificate else 'no'}")
        parts.append(f"Connection Timeout={self.timeout}")
        return ";".join(parts) + ";"


# ---------------------------------------------------------------------------
# Gerenciador
# ---------------------------------------------------------------------------

class ConnectionManager:
    def __init__(self):
        self._connection = None
        self._active_profile: Optional[ConnectionProfile] = None

    # ---- persistência de perfis -----------------------------------------
    @staticmethod
    def list_profiles() -> List[ConnectionProfile]:
        if not PROFILES_FILE.exists():
            return []
        try:
            data = json.loads(PROFILES_FILE.read_text(encoding="utf-8"))
        except (json.JSONDecodeError, OSError):
            return []
        return [ConnectionProfile.from_dict(p) for p in data.get("profiles", [])]

    @staticmethod
    def save_profile(profile: ConnectionProfile) -> None:
        APP_DIR.mkdir(parents=True, exist_ok=True)
        profiles = ConnectionManager.list_profiles()
        profiles = [p for p in profiles if p.name != profile.name]
        profiles.append(profile)
        data = {"profiles": [p.to_dict() for p in profiles]}
        PROFILES_FILE.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")

    @staticmethod
    def delete_profile(name: str) -> None:
        profiles = [p for p in ConnectionManager.list_profiles() if p.name != name]
        data = {"profiles": [p.to_dict() for p in profiles]}
        APP_DIR.mkdir(parents=True, exist_ok=True)
        PROFILES_FILE.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")

    # ---- conexão -----------------------------------------------------------
    @staticmethod
    def available_drivers() -> List[str]:
        if pyodbc is None:
            return []
        try:
            return [d for d in pyodbc.drivers() if "SQL Server" in d]
        except Exception:
            return []

    def test_connection(self, profile: ConnectionProfile) -> Tuple[bool, str]:
        if pyodbc is None:
            return False, (
                "O pacote 'pyodbc' não está instalado. Instale com:\n"
                "    pip install pyodbc\n"
                "e certifique-se de ter o driver ODBC do SQL Server instalado."
            )
        try:
            conn_str = profile.build_connection_string()
            conn = pyodbc.connect(conn_str, timeout=profile.timeout)
            cur = conn.cursor()
            cur.execute("SELECT @@VERSION;")
            version = cur.fetchone()[0]
            conn.close()
            short_version = version.splitlines()[0] if version else "?"
            return True, f"Conexão OK.\n{short_version}"
        except Exception as exc:  # pragma: no cover
            return False, f"Falha ao conectar: {exc}"

    def connect(self, profile: ConnectionProfile):
        if pyodbc is None:
            raise RuntimeError(
                "O pacote 'pyodbc' não está instalado. Instale com: pip install pyodbc"
            )
        if self._connection is not None:
            try:
                self._connection.close()
            except Exception:
                pass
        self._connection = pyodbc.connect(profile.build_connection_string(), timeout=profile.timeout)
        self._connection.autocommit = False
        self._active_profile = profile
        return self._connection

    def get_connection(self):
        if self._connection is None:
            raise RuntimeError("Não há conexão ativa. Conecte-se antes na aba 'Conexão'.")
        return self._connection

    def is_connected(self) -> bool:
        return self._connection is not None

    def active_profile_label(self) -> str:
        if self._active_profile is None:
            return "Nenhuma conexão ativa"
        p = self._active_profile
        return f"{p.name} — {p.server}/{p.database} ({'Windows' if p.auth_type == 'windows' else p.username})"

    def active_database_name(self) -> str:
        return self._active_profile.database if self._active_profile else "?"

    def disconnect(self) -> None:
        if self._connection is not None:
            try:
                self._connection.close()
            except Exception:
                pass
        self._connection = None
        self._active_profile = None
