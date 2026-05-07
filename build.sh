#!/usr/bin/env bash
# exit on error
set -o errexit

pip install -r requirements.txt

cd Reddit_Clone

python manage.py collectstatic --no-input --clear
python manage.py migrate

# THE NEW LINE: Run the superuser script automatically!
python setup_superuser.py