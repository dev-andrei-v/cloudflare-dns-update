from __future__ import annotations
import smtplib
import html as html_lib
from datetime import datetime
from email.message import EmailMessage


class EmailNotifier:
    def __init__(
        self,
        smtp_host: str,
        smtp_port: int,
        email_from: str,
        recipients: list[str],
        logo_url: str | None,
        brand_name: str = "DNS Updater",
        subject_prefix: str | None = None,
        brand_primary_color: str = "#0b1e3a",
        brand_accent_color: str = "#065f46",
        footer_text: str | None = None,
    ):
        self.smtp_host = smtp_host
        self.smtp_port = smtp_port
        self.email_from = email_from
        self.recipients = recipients
        self.logo_url = logo_url
        self.brand_name = brand_name
        self.subject_prefix = subject_prefix
        self.brand_primary_color = brand_primary_color
        self.brand_accent_color = brand_accent_color
        self.footer_text = footer_text

    def send(self, old_ip: str, new_ip: str, logs: str) -> None:
        dt = datetime.now()
        subject_lead = self.subject_prefix or f"{self.brand_name} DNS Update Notification"
        subject = f"{subject_lead} — {dt.strftime('%Y-%m-%d %H:%M')}"
        text_lines = [
            subject, "",
            f"Old IP: {old_ip or 'N/A'}",
            f"New IP: {new_ip}",
            "",
            "Results:",
            logs.strip()
        ]
        if self.footer_text:
            text_lines.extend(["", self.footer_text])
        text_body = "\n".join(text_lines)

        safe_logs = html_lib.escape(logs or "")
        html_body = f"""\
<!doctype html><html><body style="margin:0;padding:0;background:#f6f7fb;font-family:system-ui,-apple-system,Segoe UI,Roboto,Arial,sans-serif;">
  <div style="background:{html_lib.escape(self.brand_primary_color)};padding:20px;text-align:center;">
    {f"<img src='{html_lib.escape(self.logo_url)}' width='160' style='display:block;margin:0 auto;max-width:160px;' alt='{html_lib.escape(self.brand_name)}' />" if self.logo_url else f"<div style='font-size:18px;font-weight:700;color:#ffffff;'>{html_lib.escape(self.brand_name)}</div>"}
  </div>
  <div style="max-width:640px;margin:24px auto;background:#fff;border-radius:12px;padding:24px;box-shadow:0 1px 4px rgba(16,24,40,.06);">
    <h1 style="margin:0 0 12px 0;font-size:18px;color:#111827;">{html_lib.escape(subject)}</h1>
    <p style="margin:0 0 6px 0;">Old IP: <code>{html_lib.escape(old_ip or "N/A")}</code></p>
    <p style="margin:0 0 16px 0;color:{html_lib.escape(self.brand_accent_color)};">New IP: <code>{html_lib.escape(new_ip)}</code></p>
    <pre style="margin:0;background:#0f172a;color:#e5e7eb;padding:12px;border-radius:8px;white-space:pre-wrap;font-size:12px;line-height:1.5;">{safe_logs}</pre>
    {f"<p style='margin:16px 0 0 0;font-size:12px;color:#6b7280;'>{html_lib.escape(self.footer_text)}</p>" if self.footer_text else ""}
  </div>
</body></html>
"""

        for to in self.recipients:
            msg = EmailMessage()
            msg["From"] = self.email_from
            msg["To"] = to
            msg["Subject"] = subject
            msg.set_content(text_body)
            msg.add_alternative(html_body, subtype="html")

            with smtplib.SMTP(self.smtp_host, self.smtp_port, timeout=15) as server:
                server.send_message(msg)
