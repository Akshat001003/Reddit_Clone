# Reddit Clone

![Status](https://img.shields.io/badge/Status-Live-brightgreen)
![Django](https://img.shields.io/badge/Django-Backend-092E20?logo=django)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-Database-336791?logo=postgresql)
![Cloudinary](https://img.shields.io/badge/Cloudinary-Media_Storage-3448C5?logo=cloudinary)
![Render](https://img.shields.io/badge/Render-Deployment-46E3B7?logo=render)

A fully responsive, full-stack web application inspired by Reddit. This platform allows users to join communities, post content, engage in discussions, and interact via real-time messaging.

**🚀 Live Demo:** [https://reddit-clone-wi9e.onrender.com/](https://reddit-clone-wi9e.onrender.com/)

---

## 📖 Table of Contents
- [Reddit Clone](#reddit-clone)
  - [📖 Table of Contents](#-table-of-contents)
  - [✨ Features](#-features)
  - [🛠 Tech Stack](#-tech-stack)
  - [📂 Project Architecture](#-project-architecture)
  - [💻 Local Installation](#-local-installation)
  - [🔐 Environment Variables](#-environment-variables)
  - [☁️ Deployment](#️-deployment)

---

## ✨ Features

* **User Authentication:** Secure sign-up, login, and logout functionalities.
* **Communities (Subreddits):** Users can create, manage, and explore topic-based communities.
* **Post Creation:** Support for creating rich posts including text, images, and videos.
* **Interactive Discussions:** Nested comment threads for dynamic conversations.
* **Real-time Chat:** Integrated direct messaging between users.
* **Responsive Design:** Fully mobile-responsive interface featuring an expandable sidebar and flexible navigation.
* **Display Modes:** Seamless switching between Light, Dark, and Auto display themes.
* **Notifications:** Alerts for user interactions, messages, and community updates.
* **Production-Ready Storage:** User-uploaded media is stored securely on Cloudinary, while static assets (CSS/JS) are efficiently served via WhiteNoise.

---

## 🛠 Tech Stack

**Frontend:**
* HTML5 / CSS3 / Vanilla JavaScript
* Custom CSS variables for theme management (Light/Dark mode)

**Backend:**
* Python
* Django (Web Framework)
* WhiteNoise (Static file serving)

**Database & Storage:**
* PostgreSQL (Hosted on [Supabase](https://supabase.com/))
* [Cloudinary](https://cloudinary.com/) (Media & Image management)

**Deployment:**
* [Render](https://render.com/) (Web Service hosting)
* Gunicorn (WSGI HTTP Server)

---

## 📂 Project Architecture

```text
Reddit_Clone/
├── communities/       # App: Handles subreddits and community logic
├── posts/             # App: Handles post creation, feeds, and comments
├── users/             # App: Handles authentication, profiles, and chat
├── Reddit_Clone/      # Core settings and routing
├── templates/         # Global HTML templates
├── static/            # CSS, JavaScript, and static images
├── media/             # Local media uploads (for development)
├── build.sh           # Deployment script for Render
├── requirements.txt   # Python dependencies
└── manage.py          # Django project management script
```

---

## 💻 Local Installation

To run this project locally, follow these steps:

**1. Clone the repository**
```bash
git clone [https://github.com/your-username/reddit_clone.git](https://github.com/your-username/reddit_clone.git)
cd reddit_clone
```

**2. Create and activate a virtual environment**
```bash
# Windows
python -m venv venv
venv\Scripts\activate

# macOS / Linux
python3 -m venv venv
source venv/bin/activate
```

**3. Install dependencies**
```bash
pip install -r requirements.txt
```

**4. Set up your Environment Variables**
Create a `.env` file in the root directory (where `manage.py` is located) and add the variables listed in the [Environment Variables](#-environment-variables) section below.

**5. Apply Database Migrations**
```bash
python manage.py migrate
```

**6. Create a Superuser (Admin)**
```bash
python manage.py createsuperuser
```

**7. Run the Local Development Server**
```bash
python manage.py runserver
```
Your app will now be running at `http://127.0.0.1:8000/`.

---

## 🔐 Environment Variables

For the application to run successfully, you need to configure the following environment variables. In development, use a `.env` file. In production, add these to your Render Environment settings.

```ini
# Core Django Settings
SECRET_KEY=your_django_secret_key
# Leave DEBUG undefined or set to False in production
DEBUG=True 

# Database Configuration (Supabase Pooler URL)
DATABASE_URL=postgresql://[user]:[password]@[host]:5432/[database]

# Cloudinary Media Storage
CLOUDINARY_NAME=your_cloud_name
CLOUDINARY_KEY=your_api_key
CLOUDINARY_SECRET=your_api_secret

# Python Version (Required for Render)
PYTHON_VERSION=3.12.3
```

---

## ☁️ Deployment

This project is configured for automated deployment on **Render**. 

1. Push your code to GitHub.
2. Connect the repository to a new Render **Web Service**.
3. Set the **Build Command** to: `./build.sh`
4. Set the **Start Command** to: `cd Reddit_Clone && gunicorn Reddit_Clone.wsgi:application`
5. Input all necessary environment variables in the Render dashboard.
6. Deploy!