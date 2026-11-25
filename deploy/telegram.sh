#!/usr/bin/env bash
# Настройка уведомлений о заказах и заявках в Telegram. Запускать от root.
set -euo pipefail
APP=/opt/ibuy
manage() { (cd "$APP" && sudo -u ibuy "$APP/.venv/bin/python" manage.py "$@"); }

if ! grep -q '^TELEGRAM_BOT_TOKEN=.\+' "$APP/.env"; then
  read -r -s -p "Токен бота из @BotFather (ввод скрыт): " T; echo
  sed -i "s|^TELEGRAM_BOT_TOKEN=.*|TELEGRAM_BOT_TOKEN=$T|" "$APP/.env"
fi
echo "Напишите своему боту в Telegram /start (или добавьте бота в рабочий чат и напишите там что-нибудь)."
read -r -p "Написали? Нажмите Enter… " _
manage telegram_setup
read -r -p "Вставьте chat_id, куда присылать уведомления: " CHAT
sed -i "s|^TELEGRAM_CHAT_ID=.*|TELEGRAM_CHAT_ID=$CHAT|" "$APP/.env"
systemctl restart ibuy
manage telegram_setup --test
