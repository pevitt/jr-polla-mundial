import requests
from django.conf import settings


class TelegramClient:
    BASE_URL = "https://api.telegram.org/bot{token}/{method}"

    @classmethod
    def _url(cls, method: str) -> str:
        return cls.BASE_URL.format(token=settings.TELEGRAM_BOT_TOKEN, method=method)

    @classmethod
    def send_message(cls, chat_id: str, text: str, parse_mode: str = "HTML") -> dict:
        response = requests.post(
            cls._url("sendMessage"),
            json={"chat_id": chat_id, "text": text, "parse_mode": parse_mode},
        )
        response.raise_for_status()
        return response.json()

    @classmethod
    def set_webhook(cls, url: str, secret_token: str = "") -> dict:
        payload = {"url": url}
        if secret_token:
            payload["secret_token"] = secret_token
        response = requests.post(cls._url("setWebhook"), json=payload)
        response.raise_for_status()
        return response.json()

    @classmethod
    def send_photo(cls, chat_id: str, photo_url: str, caption: str = None) -> dict:
        payload = {"chat_id": chat_id, "photo": photo_url}
        if caption:
            payload["caption"] = caption
        response = requests.post(cls._url("sendPhoto"), json=payload)
        response.raise_for_status()
        return response.json()
