from __future__ import annotations
import ipaddress
import requests
from typing import Optional


class PublicIpProvider:
    def __init__(self, session: requests.Session):
        self.session = session

    def get(self) -> Optional[str]:
        providers = [
            "https://api.ipify.org?format=json",
            "https://ifconfig.me/ip",
            "https://api.bigdatacloud.net/data/client-ip",
        ]

        for url in providers:
            try:
                r = self.session.get(url, timeout=10)
                if r.status_code != 200:
                    continue

                if "ipify" in url:
                    ip = r.json().get("ip", "").strip()
                elif "bigdatacloud" in url:
                    ip = r.json().get("ipString", "").strip()
                else:
                    ip = r.text.strip()

                if self._is_valid_ipv4(ip):
                    return ip
            except Exception:
                continue

        return None

    @staticmethod
    def _is_valid_ipv4(value: str) -> bool:
        try:
            ipaddress.IPv4Address(value)
            return True
        except Exception:
            return False
