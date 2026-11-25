"""Настройка уведомлений в Telegram.

    python manage.py telegram_setup          # показать чаты, где боту писали /start
    python manage.py telegram_setup --test   # отправить тестовое сообщение в TELEGRAM_CHAT_ID

Порядок: создайте бота в @BotFather, впишите токен в TELEGRAM_BOT_TOKEN (.env),
напишите боту /start (или добавьте его в группу и напишите что-нибудь),
запустите команду, скопируйте нужный chat_id в TELEGRAM_CHAT_ID и проверьте --test.
"""
import json
import urllib.request

from django.conf import settings
from django.core.management.base import BaseCommand, CommandError


def api(method, payload=None):
    token = settings.TELEGRAM_BOT_TOKEN
    if not token:
        raise CommandError("TELEGRAM_BOT_TOKEN не задан в .env")
    data = json.dumps(payload or {}).encode()
    req = urllib.request.Request(f"https://api.telegram.org/bot{token}/{method}", data=data,
                                 headers={"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=15) as r:
            return json.loads(r.read())
    except Exception as e:
        raise CommandError(f"Telegram ответил ошибкой: {e}. Проверьте токен.")


class Command(BaseCommand):
    help = "Узнать chat_id для уведомлений и проверить отправку"

    def add_arguments(self, parser):
        parser.add_argument("--test", action="store_true", help="отправить тестовое уведомление")

    def handle(self, *args, test=False, **opts):
        me = api("getMe")["result"]
        self.stdout.write(f"Бот: @{me['username']}")
        if test:
            if not settings.TELEGRAM_CHAT_ID:
                raise CommandError("TELEGRAM_CHAT_ID не задан в .env")
            api("sendMessage", {"chat_id": settings.TELEGRAM_CHAT_ID,
                                "text": "✅ IBUY: уведомления о заказах и заявках настроены."})
            self.stdout.write(self.style.SUCCESS("Тестовое сообщение отправлено — проверьте Telegram."))
            return
        chats = {}
        for upd in api("getUpdates").get("result", []):
            msg = upd.get("message") or upd.get("channel_post") or upd.get("my_chat_member") or {}
            chat = msg.get("chat")
            if chat:
                chats[chat["id"]] = chat.get("title") or " ".join(filter(None, [chat.get("first_name"), chat.get("last_name")])) or chat.get("username", "")
        if not chats:
            self.stdout.write(self.style.WARNING(f"Пока пусто. Напишите боту @{me['username']} /start и запустите команду ещё раз."))
            return
        self.stdout.write("Чаты, где писали боту (впишите нужный chat_id в TELEGRAM_CHAT_ID):")
        for cid, name in chats.items():
            self.stdout.write(f"  {cid}   {name}")
