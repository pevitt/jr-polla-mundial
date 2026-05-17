import json
import logging

from django.conf import settings
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_POST

from utils.integrations.telegram.client import TelegramClient

from . import handlers

logger = logging.getLogger(__name__)


def _parse_command(text: str) -> tuple[str, list[str]]:
    parts = text.strip().split()
    if not parts:
        return "", []
    command = parts[0].split("@")[0].lower()
    return command, parts[1:]


@csrf_exempt
@require_POST
def webhook(request):
    secret = getattr(settings, "TELEGRAM_WEBHOOK_SECRET", "")
    if secret and request.headers.get("X-Telegram-Bot-Api-Secret-Token") != secret:
        return JsonResponse({"ok": False}, status=403)

    try:
        data = json.loads(request.body)
    except json.JSONDecodeError:
        return JsonResponse({"ok": False}, status=400)

    message = data.get("message") or data.get("edited_message")
    if not message:
        return JsonResponse({"ok": True})

    chat_id = str(message["chat"]["id"])
    telegram_id = message["from"]["id"]
    text = message.get("text", "")

    if not text or not text.startswith("/"):
        return JsonResponse({"ok": True})

    command, args = _parse_command(text)

    try:
        reply = handlers.dispatch(command, args, telegram_id)
    except Exception:
        logger.exception("Unhandled error in bot handler for command %s", command)
        reply = "❌ Ocurrió un error inesperado. Intenta de nuevo."

    if reply:
        try:
            TelegramClient.send_message(chat_id, reply)
        except Exception:
            logger.exception("Failed to send Telegram message to %s", chat_id)

    return JsonResponse({"ok": True})
