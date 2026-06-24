#!/usr/bin/env bash
#
# Déploiement Magik Factory Studio sur un serveur Ubuntu/Debian.
# À exécuter SUR LE SERVEUR, en root (ou via sudo).
#
#   curl -fsSL https://raw.githubusercontent.com/asidev7/justindagba/main/deploy/deploy.sh | bash
#   (ou : git clone ... puis bash deploy/deploy.sh)
#
set -euo pipefail

APP_DIR=/var/www/justindagba
REPO=https://github.com/asidev7/justindagba.git
DOMAIN=magikfactorystudio.com
EMAIL=contact@magikfactorystudio.com   # pour Let's Encrypt

echo "==> 1. Paquets système"
apt-get update -y
apt-get install -y python3-venv python3-pip git nginx certbot python3-certbot-nginx

echo "==> 2. Code source"
if [ -d "$APP_DIR/.git" ]; then
  git -C "$APP_DIR" pull
else
  git clone "$REPO" "$APP_DIR"
fi
cd "$APP_DIR"

echo "==> 3. Environnement Python"
python3 -m venv venv
./venv/bin/pip install --upgrade pip
./venv/bin/pip install -r requirements.txt

echo "==> 4. Fichier .env (à créer si absent)"
if [ ! -f .env ]; then
  cp .env.example .env
  SK=$(./venv/bin/python -c "from django.core.management.utils import get_random_secret_key as g; print(g())")
  sed -i "s|^SECRET_KEY=.*|SECRET_KEY=$SK|" .env
  echo "   .env créé depuis .env.example — ÉDITEZ-LE pour le mot de passe email puis relancez."
fi

echo "==> 5. Base de données, données, statiques"
./venv/bin/python manage.py migrate --noinput
./venv/bin/python manage.py loaddata core/fixtures/content.json
./venv/bin/python manage.py collectstatic --noinput
# Superuser admin (idempotent) — change le mot de passe ensuite via /admin
./venv/bin/python manage.py shell -c "from django.contrib.auth import get_user_model as g; U=g(); U.objects.filter(username='admin').exists() or U.objects.create_superuser('admin','$EMAIL','MagikAdmin2026!')" || true

echo "==> 6. Permissions"
chown -R www-data:www-data "$APP_DIR"

echo "==> 7. Service Gunicorn (systemd)"
cp deploy/gunicorn.service /etc/systemd/system/gunicorn-magik.service
systemctl daemon-reload
systemctl enable --now gunicorn-magik
systemctl restart gunicorn-magik

echo "==> 8. Nginx"
cp deploy/nginx-magikfactorystudio.conf /etc/nginx/sites-available/$DOMAIN
ln -sf /etc/nginx/sites-available/$DOMAIN /etc/nginx/sites-enabled/$DOMAIN
rm -f /etc/nginx/sites-enabled/default
nginx -t
systemctl reload nginx

echo "==> 9. SSL Let's Encrypt (Certbot)"
certbot --nginx -d "$DOMAIN" -d "www.$DOMAIN" --non-interactive --agree-tos -m "$EMAIL" --redirect

echo ""
echo "✅ Déploiement terminé. https://$DOMAIN"
echo "   Admin : https://$DOMAIN/admin  (admin / MagikAdmin2026!  — à changer)"
