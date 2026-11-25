#!/usr/bin/env bash
# Бесплатный сертификат https (Let's Encrypt) для домена. Запускать от root,
# когда домен уже указывает на этот сервер (A-запись в DNS).
set -euo pipefail
APP=/opt/ibuy
DOMAIN=$(grep '^DJANGO_ALLOWED_HOSTS=' "$APP/.env" | cut -d= -f2 | cut -d, -f1)
read -r -p "Почта для уведомлений Let's Encrypt о сроке сертификата: " EMAIL

certbot --nginx -d "$DOMAIN" -d "www.$DOMAIN" --redirect --agree-tos -m "$EMAIL" --non-interactive
sed -i 's/^DJANGO_HTTPS=0/DJANGO_HTTPS=1/' "$APP/.env"
systemctl restart ibuy
echo "Готово: https://$DOMAIN  (сертификат продлевается автоматически)"
