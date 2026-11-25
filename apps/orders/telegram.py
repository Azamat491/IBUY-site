"""Отправка уведомлений в Telegram через Bot API (без внешних библиотек)."""
import json
import logging
import threading
import urllib.request

from django.conf import settings

log = logging.getLogger("apps.telegram")


def _send(text):
    token, chat = settings.TELEGRAM_BOT_TOKEN, settings.TELEGRAM_CHAT_ID
    if not token or not chat:
        log.info("Telegram не настроен, уведомление:\n%s", text)
        return
    body = json.dumps({"chat_id": chat, "text": text, "parse_mode": "HTML",
                       "disable_web_page_preview": True}).encode()
    req = urllib.request.Request(f"https://api.telegram.org/bot{token}/sendMessage", data=body,
                                 headers={"Content-Type": "application/json"})
    try:
        urllib.request.urlopen(req, timeout=8).read()
    except Exception:  # уведомление не должно ломать оформление заказа
        log.exception("Не удалось отправить уведомление в Telegram")


def notify(text):
    """Отправляет сообщение в фоне, чтобы не задерживать ответ пользователю."""
    threading.Thread(target=_send, args=(text,), daemon=True).start()
