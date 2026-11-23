#!/usr/bin/env bash
# Обновить сайт до последней версии из GitHub. Запускать от root:  bash /opt/ibuy/deploy/update.sh
set -euo pipefail
APP=/opt/ibuy
cd "$APP"
git pull --ff-only
"$APP/.venv/bin/pip" install -q -r requirements.txt
sudo -u ibuy "$APP/.venv/bin/python" manage.py migrate --noinput
"$APP/.venv/bin/python" manage.py collectstatic --noinput -v0
systemctl restart ibuy
echo "Сайт обновлён: $(git log -1 --format='%h %s')"
