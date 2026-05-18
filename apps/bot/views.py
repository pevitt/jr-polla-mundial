import json
import logging

from django.conf import settings
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_POST

from utils.integrations.telegram.client import TelegramClient

from . import handlers

logger = logging.getLogger(__name__)

_KEYBOARD_BUTTONS = {
    "⚽ Pronosticar",
    "📋 Mis pronósticos",
    "🏆 Posiciones",
    "🥇 Campeón / Goleador",
}


def _parse_command(text: str) -> tuple[str, list[str]]:
    parts = text.strip().split()
    if not parts:
        return "", []
    command = parts[0].split("@")[0].lower()
    return command, parts[1:]


def _send_reply(chat_id: str, reply) -> None:
    if isinstance(reply, dict):
        TelegramClient.send_message(chat_id, reply["text"], reply_markup=reply.get("reply_markup"))
    elif reply:
        TelegramClient.send_message(chat_id, reply)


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

    # Handle inline button taps
    callback_query = data.get("callback_query")
    if callback_query:
        callback_query_id = callback_query["id"]
        telegram_id = callback_query["from"]["id"]
        chat_id = str(callback_query["message"]["chat"]["id"])
        message_id = callback_query["message"]["message_id"]
        cb_data = callback_query.get("data", "")
        try:
            reply = handlers.handle_callback(cb_data, telegram_id, chat_id, message_id)
        except Exception:
            logger.exception("Unhandled error in callback handler for data %s", cb_data)
            reply = "❌ Ocurrió un error inesperado."
        try:
            TelegramClient.answer_callback_query(callback_query_id)
        except Exception:
            logger.exception("Failed to answer callback query %s", callback_query_id)
        if reply:
            try:
                if isinstance(reply, dict) and reply.get("action") == "edit":
                    TelegramClient.edit_message(
                        chat_id, message_id, reply["text"], reply.get("reply_markup")
                    )
                else:
                    _send_reply(chat_id, reply)
            except Exception:
                logger.exception("Failed to send Telegram message to %s", chat_id)
        return JsonResponse({"ok": True})

    # Handle regular messages
    message = data.get("message") or data.get("edited_message")
    if not message:
        return JsonResponse({"ok": True})

    chat_id = str(message["chat"]["id"])
    telegram_id = message["from"]["id"]
    text = message.get("text", "").strip()

    if not text:
        return JsonResponse({"ok": True})

    reply = None
    try:
        if text.startswith("/"):
            command, args = _parse_command(text)
            reply = handlers.dispatch(command, args, telegram_id)
        elif text in _KEYBOARD_BUTTONS:
            reply = handlers.dispatch_button(text, telegram_id)
        else:
            reply = handlers.handle_text_input(text, telegram_id)
    except Exception:
        logger.exception("Unhandled error processing message: %s", text)
        reply = "❌ Ocurrió un error inesperado. Intenta de nuevo."

    if reply:
        try:
            _send_reply(chat_id, reply)
        except Exception:
            logger.exception("Failed to send Telegram message to %s", chat_id)

    return JsonResponse({"ok": True})
