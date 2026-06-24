web: gunicorn magik_factory.wsgi --bind 0.0.0.0:$PORT --workers 3
release: python manage.py migrate --noinput
