#!/bin/sh
set -eu
if [ -z "${DJANGO_SECRET_KEY:-}" ]; then
  DJANGO_SECRET_KEY="$(python -c 'import secrets; print(secrets.token_urlsafe(48))')"
  export DJANGO_SECRET_KEY
fi
python manage.py migrate --noinput
python manage.py seed_cars
exec gunicorn --bind "0.0.0.0:${PORT:-8080}" --workers 2 djangoproj.wsgi:application