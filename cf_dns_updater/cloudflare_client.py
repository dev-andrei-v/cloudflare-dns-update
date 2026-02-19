from __future__ import annotations
from dataclasses import dataclass
from typing import Any, Optional
import json
import time
import requests


@dataclass(frozen=True)
class DnsRecordSpec:
    record_type: str
    name: str
    content: str
    ttl: int
    proxied: Optional[bool] = None


class CloudflareClient:
    def __init__(self, api_base: str, token: str, zone_id: str, session: requests.Session):
        self.api_base = api_base.rstrip("/")
        self.zone_id = zone_id
        self.session = session
        self.session.headers.update({
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json",
            "Accept": "application/json",
        })

    def upsert(self, spec: DnsRecordSpec) -> tuple[bool, str]:
        """
        Returns (success, message). Success includes no-op.
        """
        record = self._find_record(spec.record_type, spec.name)
        payload: dict[str, Any] = {
            "type": spec.record_type,
            "name": spec.name,
            "content": spec.content,
            "ttl": spec.ttl,
        }
        if spec.record_type in ("A", "AAAA") and spec.proxied is not None:
            payload["proxied"] = bool(spec.proxied)

        if record is None:
            return self._create(payload)

        if str(record.get("content", "")).strip() == spec.content.strip():
            return True, f"OK (no change): {spec.record_type} {spec.name} already {spec.content}"

        return self._update(record["id"], payload)

    def _find_record(self, record_type: str, name: str) -> Optional[dict[str, Any]]:
        url = f"{self.api_base}/zones/{self.zone_id}/dns_records"
        params = {"type": record_type, "name": name, "per_page": 100, "page": 1}
        r = self._request("GET", url, params=params)

        data = r.json()
        if not data.get("success"):
            raise RuntimeError(f"Cloudflare list failed: {data.get('errors')}")
        results = data.get("result") or []
        return results[0] if results else None

    def _create(self, payload: dict[str, Any]) -> tuple[bool, str]:
        url = f"{self.api_base}/zones/{self.zone_id}/dns_records"
        r = self._request("POST", url, data=json.dumps(payload))
        data = r.json()
        if data.get("success"):
            return True, f"CREATED: {payload['type']} {payload['name']} -> {payload['content']}"
        return False, f"FAILED create: {payload['type']} {payload['name']} ({r.status_code}) errors={data.get('errors')}"

    def _update(self, record_id: str, payload: dict[str, Any]) -> tuple[bool, str]:
        url = f"{self.api_base}/zones/{self.zone_id}/dns_records/{record_id}"
        r = self._request("PUT", url, data=json.dumps(payload))
        data = r.json()
        if data.get("success"):
            return True, f"UPDATED: {payload['type']} {payload['name']} -> {payload['content']}"
        return False, f"FAILED update: {payload['type']} {payload['name']} ({r.status_code}) errors={data.get('errors')}"

    def _request(self, method: str, url: str, **kwargs) -> requests.Response:
        # retry on rate-limit + transient errors
        retry_statuses = {429, 500, 502, 503, 504}
        delays = [0, 1, 2, 4, 8]

        last = None
        for delay in delays:
            if delay:
                time.sleep(delay)
            resp = self.session.request(method, url, timeout=20, **kwargs)
            last = resp
            if resp.status_code not in retry_statuses:
                return resp
        return last  # type: ignore
