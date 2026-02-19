from __future__ import annotations
from dataclasses import dataclass
import os


def _env(name: str, default: str | None = None) -> str:
    v = os.environ.get(name, default)
    if v is None or v.strip() == "":
        raise RuntimeError(f"Missing required env var: {name}")
    return v.strip()


def _env_int(name: str, default: int) -> int:
    v = os.environ.get(name)
    if v is None or v.strip() == "":
        return default
    return int(v)


def _env_bool(name: str, default: bool) -> bool:
    v = os.environ.get(name)
    if v is None:
        return default
    return v.strip().lower() in ("1", "true", "yes", "y", "on")


@dataclass(frozen=True)
class AppConfig:
    wait_time: int

    log_file: str
    old_ip_file: str

    # Cloudflare
    cf_api_base: str
    cf_token: str
    zone_id: str
    domain: str
    ttl: int
    proxied: bool

    # Email
    email_enabled: bool
    smtp_host: str
    smtp_port: int
    email_to_notify: list[str]
    email_from: str
    email_logo_url: str | None
    email_brand_name: str
    email_subject_prefix: str | None
    email_brand_primary_color: str
    email_brand_accent_color: str
    email_footer_text: str | None

    @staticmethod
    def load() -> "AppConfig":
        email_enabled = _env_bool("EMAIL_ENABLED", True)
        return AppConfig(
            wait_time=_env_int("WAIT_TIME", 60),

            log_file=_env("LOG_FILE"),
            old_ip_file=_env("OLD_IP_FILE"),

            cf_api_base=os.environ.get("CF_API", "https://api.cloudflare.com/client/v4").rstrip("/"),
            cf_token=_env("CF_API_TOKEN"),
            zone_id=_env("CF_ZONE_ID"),
            domain=_env("DOMAIN"),
            ttl=_env_int("CF_TTL", 1),                 # 1 = Auto
            proxied=_env_bool("CF_PROXIED", False),

            email_enabled=email_enabled,
            smtp_host=_env("SMTP_HOST", "") if email_enabled else "",
            smtp_port=_env_int("SMTP_PORT", 25),
            email_to_notify=[x.strip() for x in _env("EMAIL_TO_NOTIFY", "").split(",") if x.strip()] if email_enabled else [],
            email_from=_env("EMAIL_FROM", "") if email_enabled else "",
            email_logo_url=os.environ.get("EMAIL_LOGO_URL") or None,
            email_brand_name=((os.environ.get("EMAIL_BRAND_NAME") or "DNS Updater").strip() or "DNS Updater"),
            email_subject_prefix=(os.environ.get("EMAIL_SUBJECT_PREFIX") or "").strip() or None,
            email_brand_primary_color=((os.environ.get("EMAIL_BRAND_PRIMARY_COLOR") or "#0b1e3a").strip() or "#0b1e3a"),
            email_brand_accent_color=((os.environ.get("EMAIL_BRAND_ACCENT_COLOR") or "#065f46").strip() or "#065f46"),
            email_footer_text=(os.environ.get("EMAIL_FOOTER_TEXT") or "").strip() or None,
        )
