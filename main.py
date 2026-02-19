import time
import requests
from dotenv import load_dotenv

from cf_dns_updater.config import AppConfig
from cf_dns_updater.logging_utils import Logger
from cf_dns_updater.state_store import StateStore
from cf_dns_updater.ip_provider import PublicIpProvider
from cf_dns_updater.cloudflare_client import CloudflareClient
from cf_dns_updater.dns_updater import DnsUpdater
from cf_dns_updater.notifier_email import EmailNotifier

load_dotenv()

def main_loop():
    config = AppConfig.load()
    logger = Logger(config.log_file)
    state = StateStore(config.old_ip_file)

    session = requests.Session()

    ip_provider = PublicIpProvider(session)
    cf_client = CloudflareClient(
        api_base=config.cf_api_base,
        token=config.cf_token,
        zone_id=config.zone_id,
        session=session,
    )

    updater = DnsUpdater(
        cf_client,
        domain=config.domain,
        ttl=config.ttl,
        proxied=config.proxied,
    )

    notifier = None
    if config.email_enabled:
        notifier = EmailNotifier(
            smtp_host=config.smtp_host,
            smtp_port=config.smtp_port,
            email_from=config.email_from,
            recipients=config.email_to_notify,
            logo_url=config.email_logo_url,
            brand_name=config.email_brand_name,
            subject_prefix=config.email_subject_prefix,
            brand_primary_color=config.email_brand_primary_color,
            brand_accent_color=config.email_brand_accent_color,
            footer_text=config.email_footer_text,
        )
    else:
        logger.info("Email notifications disabled (EMAIL_ENABLED=false)")

    while True:
        try:
            current_ip = ip_provider.get()
            if not current_ip:
                logger.warn("Could not determine public IP")
                time.sleep(config.wait_time)
                continue

            old_ip = state.read_old_ip()
            if old_ip == current_ip:
                logger.info(f"IP unchanged ({current_ip})")
                time.sleep(config.wait_time)
                continue

            success, logs = updater.update_all(current_ip)

            logger.info(logs)
            if notifier:
                notifier.send(old_ip, current_ip, logs)

            state.write_ip(current_ip)

        except Exception as e:
            logger.error(f"Fatal error: {e}")

        time.sleep(config.wait_time)

if __name__ == "__main__":
    main_loop()
