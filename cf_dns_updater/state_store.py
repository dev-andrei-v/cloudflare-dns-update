from __future__ import annotations
from pathlib import Path


class StateStore:
    def __init__(self, ip_file: str):
        self.ip_file = Path(ip_file)

    def read_old_ip(self) -> str:
        if not self.ip_file.exists():
            self.ip_file.parent.mkdir(parents=True, exist_ok=True)
            self.ip_file.touch()
            return ""
        return self.ip_file.read_text(encoding="utf-8").strip()

    def write_ip(self, ip: str) -> None:
        self.ip_file.parent.mkdir(parents=True, exist_ok=True)
        self.ip_file.write_text(ip, encoding="utf-8")
