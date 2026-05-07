import os
import django
from django.contrib.auth import get_user_model

# Set up the Django environment
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'Reddit_Clone.settings')
django.setup()

User = get_user_model()

# Define your desired admin credentials
ADMIN_USERNAME = os.environ.get('ADMIN_USERNAME', 'admin')
ADMIN_EMAIL = os.environ.get('ADMIN_EMAIL', 'admin@example.com')
ADMIN_PASSWORD = os.environ.get('ADMIN_PASSWORD', 'admin123') # Change this!

# Check if the user already exists
if not User.objects.filter(username=ADMIN_USERNAME).exists():
    print(f"Creating superuser: {ADMIN_USERNAME}")
    User.objects.create_superuser(
        username=ADMIN_USERNAME,
        email=ADMIN_EMAIL,
        password=ADMIN_PASSWORD
    )
    print("Superuser created successfully.")
else:
    print(f"Superuser '{ADMIN_USERNAME}' already exists. Skipping creation.")