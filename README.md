# Cloudflare DNS Updater

Updates Cloudflare DNS records when your public IPv4 changes, and can send an email notification with optional brand customization.

## What it updates

- `A` for `<DOMAIN>`
- `A` for `dns.<DOMAIN>`
- `A` for `mail.<DOMAIN>`
- `TXT` SPF for `<DOMAIN>` with `v=spf1 a mx ip4:<ip> ~all`

## Requirements

- Python 3.11+
- A Cloudflare API token with DNS edit permissions for your zone
- Reachable SMTP server (only if email notifications are enabled)

## Setup

1. Install dependencies:

```bash
pip install -r requirements.txt
```

2. Create your env file:

```bash
cp .env.example .env
```

3. Fill required values in `.env`:

- `LOG_FILE`
- `OLD_IP_FILE`
- `CF_API_TOKEN`
- `CF_ZONE_ID`
- `DOMAIN`
- `EMAIL_ENABLED`
- If `EMAIL_ENABLED=true`: `SMTP_HOST`, `EMAIL_FROM`, `EMAIL_TO_NOTIFY`

## Configuration

### Core

- `WAIT_TIME` default `60`
- `LOG_FILE` path to runtime log file
- `OLD_IP_FILE` path where last known IP is stored

### Cloudflare

- `CF_API` default `https://api.cloudflare.com/client/v4`
- `CF_API_TOKEN` required
- `CF_ZONE_ID` required
- `DOMAIN` required (apex domain, example: `example.com`)
- `CF_TTL` default `1` (`1` means Auto)
- `CF_PROXIED` default `false` (`true/false`, `1/0`, `yes/no` accepted)

### Email

- `EMAIL_ENABLED` default `true`
- `SMTP_HOST` required when `EMAIL_ENABLED=true`
- `SMTP_PORT` default `25`
- `EMAIL_FROM` required when `EMAIL_ENABLED=true`
- `EMAIL_TO_NOTIFY` required when `EMAIL_ENABLED=true`, comma-separated recipients

### Email branding (optional)

- `EMAIL_LOGO_URL` URL for logo in email header
- `EMAIL_BRAND_NAME` default `DNS Updater`
- `EMAIL_SUBJECT_PREFIX` overrides default subject lead
- `EMAIL_BRAND_PRIMARY_COLOR` default `#0b1e3a` (header background)
- `EMAIL_BRAND_ACCENT_COLOR` default `#065f46` (new IP line)
- `EMAIL_FOOTER_TEXT` footer text shown in plain + HTML email

Note: branding options are only used when `EMAIL_ENABLED=true`.

## Run

```bash
python main.py
```

## Run with Docker

Build image:

```bash
docker build -t cloudflare-dns-updater .
```

Run container:

```bash
docker run --rm --env-file .env cloudflare-dns-updater
```
