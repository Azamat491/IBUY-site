#!/usr/bin/env bash
# Установка сайта IBUY на чистый VPS (Ubuntu 22.04 / 24.04). Запускать от root:
#   bash /opt/ibuy/deploy/install.sh
# Скрипт можно запускать повторно — уже сделанные шаги он пропустит.
set -euo pipefail

APP=/opt/ibuy
DATA=/var/lib/ibuy
USER_NAME=ibuy
say() { printf "\n\033[1;36m▸ %s\033[0m\n" "$*"; }
ask() { local v; read -r -p "$1" v; echo "$v"; }

[ "$(id -u)" = 0 ] || { echo "Запустите от root: sudo bash $0"; exit 1; }
[ -f "$APP/manage.py" ] || { echo "Не найден $APP/manage.py — сначала скачайте код (см. docs/DEPLOY.md)"; exit 1; }

DOMAIN=$(ask "Домен сайта без https (например ibuyrussia.ru): ")
DOMAIN=${DOMAIN#https://}; DOMAIN=${DOMAIN#http://}; DOMAIN=${DOMAIN%/}
IP=$(curl -4 -s --max-time 5 https://ifconfig.me || hostname -I | awk '{print $1}')

say "Ставлю системные пакеты"
apt-get update -qq
DEBIAN_FRONTEND=noninteractive apt-get install -y -qq python3-venv python3-pip nginx certbot python3-certbot-nginx sqlite3 ufw >/dev/null

say "Создаю пользователя $USER_NAME и папки для данных"
id "$USER_NAME" &>/dev/null || useradd --system --home "$DATA" --shell /usr/sbin/nologin "$USER_NAME"
mkdir -p "$DATA/media" /var/backups/ibuy
chown -R "$USER_NAME:$USER_NAME" "$DATA"

say "Устанавливаю Python-зависимости"
[ -d "$APP/.venv" ] || python3 -m venv "$APP/.venv"
"$APP/.venv/bin/pip" install -q --upgrade pip
"$APP/.venv/bin/pip" install -q -r "$APP/requirements.txt"

if [ ! -f "$APP/.env" ]; then
  say "Настройки (.env)"
  echo "Токен Telegram-бота для уведомлений о заказах (из @BotFather)."
  echo "Ввод скрыт. Можно оставить пустым и вписать позже в $APP/.env"
  read -r -s -p "TELEGRAM_BOT_TOKEN: " TG_TOKEN; echo
  SECRET=$(python3 -c 'import secrets; print(secrets.token_urlsafe(50))')
  cat > "$APP/.env" <<ENV
DJANGO_DEBUG=0
DJANGO_SECRET_KEY=$SECRET
DJANGO_ALLOWED_HOSTS=$DOMAIN,www.$DOMAIN,$IP
DJANGO_CSRF_TRUSTED_ORIGINS=https://$DOMAIN,https://www.$DOMAIN,http://$DOMAIN,http://$IP
# Станет 1 автоматически, когда заработает https (deploy/https.sh)
DJANGO_HTTPS=0
DATABASE_URL=sqlite:///$DATA/db.sqlite3
IBUY_MEDIA_ROOT=$DATA/media
TELEGRAM_BOT_TOKEN=$TG_TOKEN
TELEGRAM_CHAT_ID=
IBUY_TG_CHANNEL=IBUYrussia
IBUY_TG_ADMIN=IBUYadministrator
ENV
  chmod 600 "$APP/.env"; chown "$USER_NAME:$USER_NAME" "$APP/.env"
fi

manage() { (cd "$APP" && sudo -u "$USER_NAME" "$APP/.venv/bin/python" manage.py "$@"); }

say "База данных и статика"
manage migrate --noinput
(cd "$APP" && "$APP/.venv/bin/python" manage.py collectstatic --noinput -v0)

if [ "$(manage shell -c 'from apps.shop.models import Product; print(Product.objects.count())' 2>/dev/null | tail -1)" = "0" ]; then
  if [ "$(ask 'Заполнить сайт демо-товарами из канала с фото? (y/n): ')" = "y" ]; then
    manage seed_demo
    manage import_tg_photos || echo "Фото можно догрузить позже: manage.py import_tg_photos"
  fi
fi

if [ "$(manage shell -c 'from django.contrib.auth.models import User; print(User.objects.filter(is_superuser=True).count())' 2>/dev/null | tail -1)" = "0" ]; then
  say "Создаём вход в админку (логин и пароль придумайте сами)"
  manage createsuperuser
fi

say "Автозапуск сайта (systemd)"
cat > /etc/systemd/system/ibuy.service <<UNIT
[Unit]
Description=IBUY site (gunicorn)
After=network.target

[Service]
User=$USER_NAME
Group=www-data
WorkingDirectory=$APP
EnvironmentFile=$APP/.env
RuntimeDirectory=ibuy
ExecStart=$APP/.venv/bin/gunicorn config.wsgi:application --workers 3 --timeout 60 --bind unix:/run/ibuy/gunicorn.sock --umask 007
Restart=always

[Install]
WantedBy=multi-user.target
UNIT
systemctl daemon-reload
systemctl enable --now ibuy >/dev/null
systemctl restart ibuy

say "Веб-сервер (nginx)"
cat > /etc/nginx/sites-available/ibuy <<NGINX
server {
    listen 80;
    server_name $DOMAIN www.$DOMAIN $IP;
    client_max_body_size 12m;

    location /static/ { alias $APP/staticfiles/; expires 30d; access_log off; }
    location /media/  { alias $DATA/media/; expires 30d; access_log off; }

    location / {
        proxy_pass http://unix:/run/ibuy/gunicorn.sock;
        proxy_set_header Host \$host;
        proxy_set_header X-Forwarded-For \$proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto \$scheme;
        proxy_read_timeout 90s;
    }
}
NGINX
ln -sf /etc/nginx/sites-available/ibuy /etc/nginx/sites-enabled/ibuy
rm -f /etc/nginx/sites-enabled/default
nginx -t -q && systemctl reload nginx

say "Файрвол"
ufw allow OpenSSH >/dev/null; ufw allow 'Nginx Full' >/dev/null; ufw --force enable >/dev/null

say "Ежедневная резервная копия (база + фото, хранится 14 дней)"
cat > /etc/cron.daily/ibuy-backup <<CRON
#!/bin/sh
D=\$(date +%F)
sqlite3 $DATA/db.sqlite3 ".backup /var/backups/ibuy/db-\$D.sqlite3"
tar -czf /var/backups/ibuy/media-\$D.tar.gz -C $DATA media
find /var/backups/ibuy -type f -mtime +14 -delete
CRON
chmod +x /etc/cron.daily/ibuy-backup

say "Готово! Сайт работает по адресу: http://$IP"
echo "Админка: http://$IP/admin/"
echo
echo "Дальше:"
echo "  1. В DNS домена $DOMAIN укажите A-запись на $IP (и для www тоже) — см. docs/DEPLOY.md"
echo "  2. Когда домен откроется по http://$DOMAIN, включите https:  bash $APP/deploy/https.sh"
echo "  3. Уведомления в Telegram:  bash $APP/deploy/telegram.sh"
