from typing import List
from .cloudflare_client import DnsRecordSpec, CloudflareClient

class DnsUpdater:
    def __init__(self, cf: CloudflareClient, domain: str, ttl: int, proxied: bool):
        self.cf = cf
        self.domain = domain
        self.ttl = ttl
        self.proxied = proxied

    def update_all(self, ip: str) -> tuple[bool, str]:
        specs: List[DnsRecordSpec] = [
            DnsRecordSpec("A", self.domain, ip, self.ttl, self.proxied),
            DnsRecordSpec("A", f"dns.{self.domain}", ip, self.ttl, self.proxied),
            DnsRecordSpec("A", f"mail.{self.domain}", ip, self.ttl, self.proxied),
            DnsRecordSpec("TXT", self.domain, f"v=spf1 a mx ip4:{ip} ~all", self.ttl),
        ]

        results = []
        ok = True

        for spec in specs:
            success, msg = self.cf.upsert(spec)
            results.append(msg)
            ok = ok and success

        return ok, "\n".join(results)
