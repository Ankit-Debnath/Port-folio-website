# Personal Portfolio Website

A full-stack, responsive personal portfolio for presenting profile information, technical skills, education, experience, achievements, projects, and contact messages. The public experience is built with React, while a Django REST Framework API provides portfolio data and session-authenticated content management.

[![React](https://img.shields.io/badge/React-19-20232A?style=for-the-badge&logo=react&logoColor=61DAFB)](https://react.dev/)
[![Vite](https://img.shields.io/badge/Vite-8-646CFF?style=for-the-badge&logo=vite&logoColor=white)](https://vite.dev/)
[![Django](https://img.shields.io/badge/Django-6.1-092E20?style=for-the-badge&logo=django&logoColor=white)](https://www.djangoproject.com/)
[![DRF](https://img.shields.io/badge/Django_REST_Framework-3.18-A30000?style=for-the-badge&logo=django&logoColor=white)](https://www.django-rest-framework.org/)
[![SQLite](https://img.shields.io/badge/SQLite-Development-003B57?style=for-the-badge&logo=sqlite&logoColor=white)](https://sqlite.org/)
[![PostgreSQL](https://img.shields.io/badge/Neon_PostgreSQL-Production-4169E1?style=for-the-badge&logo=postgresql&logoColor=white)](https://neon.com/)

**Repository:** [Ankit-Debnath/Port-folio-website](https://github.com/Ankit-Debnath/Port-folio-website)

## Table of Contents

- [Project Overview](#project-overview)
- [Features](#features)
- [Screenshots and Demo](#screenshots-and-demo)
- [Technology Stack](#technology-stack)
- [Project Architecture](#project-architecture)
- [Getting Started](#getting-started)
- [Environment Variables](#environment-variables)
- [API Documentation](#api-documentation)
- [Database Configuration](#database-configuration)
- [Deployment](#deployment)
- [Security](#security)
- [Future Improvements](#future-improvements)
- [Author](#author)

## Project Overview

The portfolio has two interfaces:

- **Public portfolio:** Visitors can view profile information, about content, technical skills, education, projects, experience, achievements, social links, and submit contact messages.
- **Admin dashboard:** An authenticated administrator can manage profile information, profile images, projects, skills, education, contact messages, and the administrator password.

The React frontend communicates with Django REST Framework through JSON and multipart HTTP requests. Django uses session authentication and CSRF protection for administrative operations.

## Features

### Public Portfolio

- Responsive portfolio sections for profile, about, skills, education, projects, experience, and contact.
- Profile and project media rendered through Django media URLs.
- Published-project filtering.
- GitHub and live-project links.
- Contact form with server-side name, email, subject, and message validation.
- Light and dark theme with persisted theme selection.
- Mobile navigation and responsive layouts.
- Framer Motion animations with Lucide React icons.

### Admin Dashboard

- Session-based administrator login and logout.
- Dashboard statistics for projects, skills, education, experience, achievements, messages, and unread messages.
- Create, edit, publish/unpublish, and delete projects.
- Create, edit, and delete skills.
- Create, edit, and delete education entries.
- Update profile name, title, bio, email, social links, and profile image.
- View, delete, and reply to contact messages through Gmail.
- Change the administrator password after verifying the current password.

### Authentication and Security

- Django session authentication.
- Administrator-only endpoints using `IsAdminUser`.
- CSRF cookie and CSRF request-header handling.
- Password validation and secure password hashing by Django.
- Public visitor registration is not implemented.
- Configurable CORS and CSRF trusted origins.

## Screenshots and Demo

### Screenshots

> Add public portfolio screenshots here.

```text
docs/screenshots/public-home.png
docs/screenshots/public-projects.png
docs/screenshots/admin-dashboard.png
docs/screenshots/admin-messages.png
```

### Demo

- **Public demo:** Not configured yet.
- **Admin demo:** Not configured yet.
- **API base URL:** Not configured yet.

Replace these placeholders only after the application has been deployed.

## Technology Stack

| Area | Technology |
|---|---|
| Frontend | React 19 |
| Frontend build tool | Vite 8 |
| Styling | Custom CSS |
| Animation | Framer Motion |
| Icons | Lucide React |
| Backend | Django 6.1 |
| API | Django REST Framework 3.18 |
| Authentication | Django session authentication |
| Local database | SQLite |
| Production database | Neon PostgreSQL |
| Database URL parsing | dj-database-url |
| PostgreSQL driver | psycopg binary |
| Static file serving | Whitenoise |
| CORS handling | django-cors-headers |
| Environment loading | python-dotenv |
| Production WSGI server | Gunicorn |
| Frontend hosting | Vercel |
| Backend hosting | Render |

## Project Architecture

```text
Port-folio-website/
├── PRD.md
├── README.md
├── .env.example
├── .gitignore
├── frontend/
│   ├── public/
│   ├── src/
│   │   ├── App.jsx
│   │   ├── App.css
│   │   ├── index.css
│   │   ├── main.jsx
│   │   └── assets/
│   ├── .env
│   ├── .env.example
│   ├── package.json
│   └── vite.config.js
└── backend/
    ├── manage.py
    ├── requirements.txt
    ├── .env
    ├── .env.example
    ├── db.sqlite3
    ├── media/
    ├── config/
    │   ├── settings.py
    │   ├── urls.py
    │   ├── wsgi.py
    │   └── asgi.py
    ├── portfolio/
    │   ├── models.py
    │   ├── serializers.py
    │   ├── views.py
    │   ├── urls.py
    │   ├── admin.py
    │   └── migrations/
    └── contact/
        ├── models.py
        ├── serializers.py
        ├── views.py
        └── migrations/
```

### Frontend

The Vite application contains the public portfolio and `/admin` dashboard in a single React entry component. It uses:

- `VITE_API_BASE_URL` for the Django API origin.
- Browser credentials for session authentication.
- CSRF tokens for state-changing requests.
- Django media URLs for profile and project images.

### Backend

The Django project package is `config`, with `config.wsgi:application` as the WSGI entry point.

The `portfolio` app owns profile, project, skill, education, experience, and achievement models and APIs. The `contact` app owns contact-message submission and administrator message access.

## Getting Started

### Prerequisites

- Python compatible with Django 6.1.
- Node.js 20 or newer recommended.
- npm.
- Git.

### Clone the Repository

```bash
git clone https://github.com/Ankit-Debnath/Port-folio-website.git
cd Port-folio-website
```

### Backend Setup

From the repository root on Windows:

```powershell
python -m venv myvenv
myvenv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r backend/requirements.txt
```

Create the local backend environment file:

```powershell
copy backend\.env.example backend\.env
```

Set `SECRET_KEY` to a strong random value and leave `DATABASE_URL` empty for local SQLite development.

Apply migrations and optionally create an administrator:

```powershell
cd backend
python manage.py migrate
python manage.py createsuperuser
```

Start Django:

```powershell
python manage.py runserver 127.0.0.1:8000
```

Django will be available at `http://127.0.0.1:8000/`.

### Frontend Setup

In a separate terminal:

```powershell
cd frontend
npm install
copy .env.example .env
npm run dev -- --host 127.0.0.1
```

The frontend will normally be available at `http://127.0.0.1:5173/`.

Local frontend environment:

```text
VITE_API_BASE_URL=http://127.0.0.1:8000
```

### Available Frontend Commands

```bash
npm run dev
npm run build
npm run preview
npm run lint
```

## Environment Variables

### Frontend

| Variable | Required | Purpose |
|---|---:|---|
| `VITE_API_BASE_URL` | Yes for deployed frontend | Django backend origin, such as `https://your-backend.onrender.com` |

The `.env.example` files contain safe placeholders. Vite exposes `VITE_*` variables to browser code, so never place Django secrets or database credentials in frontend variables.

Frontend files:

- `frontend/.env.example`
- `frontend/.env`

### Backend

| Variable | Purpose |
|---|---|
| `SECRET_KEY` | Django signing and cryptographic secret |
| `DJANGO_SECRET_KEY` | Optional alternate name for the Django secret |
| `DEBUG` | Enables Django debug mode when `True`; must be `False` in production |
| `DATABASE_URL` | Database connection URL; empty uses SQLite, configured URL uses PostgreSQL |
| `ALLOWED_HOSTS` | Comma-separated hostnames accepted by Django |
| `CORS_ALLOWED_ORIGINS` | Comma-separated exact frontend origins allowed by CORS |
| `CSRF_TRUSTED_ORIGINS` | Comma-separated exact frontend origins trusted for CSRF |

Backend files:

- `backend/.env.example`
- `backend/.env`
- Repository root `.env.example` is a second placeholder reference

Production examples:

```text
SECRET_KEY=<strong-random-secret>
DEBUG=False
DATABASE_URL=<Neon PostgreSQL connection URL>
ALLOWED_HOSTS=<render-service-hostname>
CORS_ALLOWED_ORIGINS=https://<vercel-project>.vercel.app
CSRF_TRUSTED_ORIGINS=https://<vercel-project>.vercel.app
```

## API Documentation

The API root is `/api/`.

### Public Endpoints

| Method | Endpoint | Purpose | Authentication |
|---|---|---|---|
| GET | `/api/profile/` | Retrieve profile information | No |
| GET | `/api/projects/` | List published projects | No |
| GET | `/api/projects/<slug>/` | Retrieve a published project by slug | No |
| GET | `/api/skills/` | List technical skills | No |
| GET | `/api/education/` | List education entries | No |
| GET | `/api/experience/` | List experience entries | No |
| GET | `/api/achievements/` | List achievements | No |
| POST | `/api/contact/` | Submit a contact message | No |

### Authentication Endpoints

| Method | Endpoint | Purpose | Authentication |
|---|---|---|---|
| POST | `/api/auth/login/` | Authenticate an administrator | No |
| POST | `/api/auth/logout/` | End the administrator session | Administrator |
| GET | `/api/auth/me/` | Return the authenticated administrator | Administrator |
| POST | `/api/auth/change-password/` | Change the administrator password | Administrator |
| GET | `/api/csrf/` | Set the CSRF cookie | No |

### Administrator Project and Profile Endpoints

| Method | Endpoint | Purpose | Authentication |
|---|---|---|---|
| GET, POST | `/api/admin/projects/` | List or create projects | Administrator |
| GET, PUT, PATCH, DELETE | `/api/admin/projects/<id>/` | Retrieve, update, or delete a project | Administrator |
| GET, POST | `/api/admin/skills/` | List or create skills | Administrator |
| GET, PUT, PATCH, DELETE | `/api/admin/skills/<id>/` | Retrieve, update, or delete a skill | Administrator |
| GET, POST | `/api/admin/education/` | List or create education entries | Administrator |
| GET, PUT, PATCH, DELETE | `/api/admin/education/<id>/` | Retrieve, update, or delete an education entry | Administrator |
| GET, POST | `/api/admin/experience/` | List or create experience entries | Administrator |
| GET, PUT, PATCH, DELETE | `/api/admin/experience/<id>/` | Retrieve, update, or delete an experience entry | Administrator |
| GET, POST | `/api/admin/achievements/` | List or create achievements | Administrator |
| GET, PUT, PATCH, DELETE | `/api/admin/achievements/<id>/` | Retrieve, update, or delete an achievement | Administrator |
| GET, PATCH | `/api/admin/profile/` | Retrieve or update the profile | Administrator |
| GET | `/api/admin/dashboard/` | Retrieve dashboard statistics | Administrator |
| GET | `/api/admin/messages/` | List contact messages | Administrator |
| GET, PUT, PATCH, DELETE | `/api/admin/messages/<id>/` | Retrieve, update, or delete a contact message | Administrator |

State-changing API requests use Django session authentication and CSRF protection.

## Database Configuration

### Local Development: SQLite

Leave `DATABASE_URL` empty:

```text
DATABASE_URL=
```

Django uses [backend/db.sqlite3](backend/db.sqlite3).

The existing SQLite database and migration files are preserved. Do not delete or reset the SQLite database unless a separate backup and migration process is intentionally performed.

### Production: Neon PostgreSQL

Set `DATABASE_URL` to the Neon PostgreSQL connection URL in Render. The backend uses `dj-database-url` to parse the URL and forces `sslmode=require` for PostgreSQL connections.

For a new PostgreSQL database:

```powershell
cd backend
python manage.py migrate
python manage.py check
```

To safely transfer existing SQLite data:

```powershell
# From the SQLite configuration
cd backend
python manage.py dumpdata --natural-foreign --natural-primary --indent 2 > portfolio-data.json
```

Configure `DATABASE_URL` for Neon in the next terminal/session, then apply migrations and load the export:

```powershell
python manage.py migrate
python manage.py loaddata portfolio-data.json
```

Do not overwrite the SQLite database during this process. Uploaded media files are stored separately and require an additional persistent-storage migration.

## Deployment

### Render Backend

Recommended Render root directory:

```text
backend
```

Build command:

```text
pip install -r requirements.txt && python manage.py migrate && python manage.py collectstatic --noinput
```

Start command:

```text
gunicorn config.wsgi:application --bind 0.0.0.0:$PORT
```

Configure Render environment variables:

- `SECRET_KEY`
- `DEBUG=False`
- `DATABASE_URL`
- `ALLOWED_HOSTS`
- `CORS_ALLOWED_ORIGINS`
- `CSRF_TRUSTED_ORIGINS`

Set `ALLOWED_HOSTS` to the exact Render service hostname. Set CORS and CSRF origins to the exact Vercel frontend origin.

### Neon PostgreSQL

1. Create a Neon project and database.
2. Copy the PostgreSQL connection URL.
3. Store it only in the Render `DATABASE_URL` environment variable.
4. Run migrations through the Render build command or an approved migration command.

Never commit the Neon connection URL or expose it through Vite.

### Vercel Frontend

Configure the Vercel environment variable:

```text
VITE_API_BASE_URL=https://<your-render-service>.onrender.com
```

Set the build directory to `frontend`, the framework preset to Vite, and use:

```text
npm run build
```

The Vercel output directory is `dist`.

After frontend deployment:

- Add the exact Vercel origin to `CORS_ALLOWED_ORIGINS`.
- Add the exact Vercel origin to `CSRF_TRUSTED_ORIGINS`.
- Verify the frontend and backend use HTTPS.
- Verify session and CSRF cookies work across the deployed domains.

### Persistent Media Storage

Profile and project images are stored with Django `FileSystemStorage` in `backend/media/`. Render's filesystem is not a reliable permanent source for uploaded media unless a persistent disk is configured and mounted.

Before relying on production uploads, configure persistent external storage such as object storage or an image CDN and update Django storage settings. This README does not claim that external media storage is currently implemented.

## Security

- `.env` files are excluded by Git ignore rules.
- `.env.example` files contain placeholders only.
- Django secrets and database URLs must remain server-side.
- `DEBUG=False` is required in production.
- PostgreSQL connections use SSL.
- Session and CSRF cookies are secure in production settings.
- Production cookie cross-site behavior is configured for separate Vercel and Render domains.
- CORS uses explicit origins rather than wildcard origins.
- Django administrator endpoints require `IsAdminUser`.
- Contact-message creation is public; message administration is restricted.
- The repository should not contain `backend/.env`, `frontend/.env`, or real Neon credentials.

Run Django deployment checks before production release:

```powershell
cd backend
python manage.py check --deploy
```

## Future Improvements

These items are proposed enhancements, not currently implemented features:

- External persistent storage for profile and project uploads.
- Automated test coverage for React, Django APIs, authentication, and uploads.
- Project search and filtering.
- SEO metadata and social preview images.
- Dark/light theme refinement for every Django and browser state.
- Deployment-specific CI checks.
- Custom domain and visitor analytics.
- Automated contact email notifications.

## Author

**Ankit Debnath**

- GitHub: [https://github.com/Ankit-Debnath](https://github.com/Ankit-Debnath)
- Repository: [https://github.com/Ankit-Debnath/Port-folio-website](https://github.com/Ankit-Debnath/Port-folio-website)

Contributions and improvements are welcome through reviewed pull requests.
