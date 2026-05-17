from django.conf import settings
from django.core.management.base import BaseCommand

from utils.integrations.telegram.client import TelegramClient


class Command(BaseCommand):
    help = "Register the Telegram webhook URL with the Bot API"

    def add_arguments(self, parser):
        parser.add_argument(
            "url", type=str, help="Public HTTPS base URL (e.g. https://myapp.fly.dev)"
        )

    def handle(self, *args, **options):
        base_url = options["url"].rstrip("/")
        webhook_url = f"{base_url}/bot/webhook/"
        secret = getattr(settings, "TELEGRAM_WEBHOOK_SECRET", "")
        result = TelegramClient.set_webhook(webhook_url, secret_token=secret)
        if result.get("ok"):
            self.stdout.write(self.style.SUCCESS(f"Webhook registered: {webhook_url}"))
        else:
            self.stderr.write(f"Failed: {result}")
