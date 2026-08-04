#!/usr/bin/env bash
# Render build script — runs before the web process starts
set -o errexit

pip install -r requirements/production.txt

DJANGO_SETTINGS_MODULE=config.settings.production python manage.py collectstatic --no-input
DJANGO_SETTINGS_MODULE=config.settings.production python manage.py migrate
