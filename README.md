# Magik Factory Studio

Site vitrine / portfolio de **Justin Dagba — The Magik Finger**.
Django 5/6 · Tailwind CSS (CDN) · Alpine.js · GSAP · AOS.

## Démarrage

```bash
cd magik_factory
pip install -r requirements.txt

python manage.py migrate
python manage.py seed          # remplit services, témoignages, FAQ, stats
python manage.py createsuperuser
python manage.py runserver
```

Site : http://127.0.0.1:8000 · Admin : http://127.0.0.1:8000/admin

## Gérer le contenu

Tout se pilote depuis l'admin Django :
- **Projets** (portfolio, avec image + catégorie + « mis en avant »)
- **Services**, **Témoignages**, **FAQ**, **Statistiques**
- **Messages de contact** reçus via le formulaire

## Pages

`/` Accueil · `/a-propos/` · `/services/` · `/portfolio/` · `/contact/` · `/faq/`

## Production

```bash
python manage.py collectstatic --noinput
gunicorn magik_factory.wsgi
```

Définir dans `.env` : `DEBUG=False`, `SECRET_KEY`, `ALLOWED_HOSTS`, et la config email SMTP.
