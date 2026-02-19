from __future__ import annotations
from datetime import datetime
from pathlib import Path


class Logger:
    def __init__(self, log_file: str):
        self.log_file = log_file

    def info(self, msg: str, write: bool = False) -> None:
        self._print("INFO", msg)
        if write:
            self._write("INFO", msg)
        
    def warn(self, msg: str, write: bool = False) -> None:
        self._print("WARN", msg)
        if write:   
            self._write("WARN", msg)

    def error(self, msg: str, write: bool = False) -> None:
        self._print("ERROR", msg)
        if write:
            self._write("ERROR", msg)

    def _print(self, level: str,msg: str) -> None:
        ts = datetime.now().isoformat(sep=" ", timespec="seconds")
        line = f"[{ts}] [{level}] {msg}"
        print(line)

    def _write(self, level: str, msg: str) -> None:
        ts = datetime.now().isoformat(sep=" ", timespec="seconds")
        line = f"[{ts}] [{level}] {msg}"
        Path(self.log_file).parent.mkdir(parents=True, exist_ok=True)
        with open(self.log_file, "a", encoding="utf-8") as f:
            f.write(line + "\n")
