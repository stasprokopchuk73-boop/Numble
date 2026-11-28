import os
from pathlib import Path

from cryptography.fernet import Fernet


def write_secret(path: str, data: str, key: str) -> None:
    p = Path(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_bytes(Fernet(key.encode()).encrypt(data.encode()))
    os.chmod(p, 0o600)


def read_secret(path: str, key: str) -> str:
    return Fernet(key.encode()).decrypt(Path(path).read_bytes()).decode()
