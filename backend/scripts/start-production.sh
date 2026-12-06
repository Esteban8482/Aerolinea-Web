#!/bin/sh
set -eu
python manage.py initialize_runtime
python manage.py collectstatic --noinput
python manage.py check --deploy
exec gunicorn config.wsgi:application --config config/gunicorn.py
