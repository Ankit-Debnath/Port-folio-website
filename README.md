# Personal Portfolio

A full-stack personal portfolio with a React public website and Django REST admin dashboard.

## Local development

The Python virtual environment is in `myvenv`.

```powershell
cd backend
..\myvenv\Scripts\python.exe manage.py runserver 127.0.0.1:8000
```

In another terminal:

```powershell
cd frontend
npm run dev -- --host 127.0.0.1
```

- Website: http://127.0.0.1:5173/
- Admin: http://127.0.0.1:5173/admin
- Django admin: http://127.0.0.1:8000/admin/

## Local administrator

The initial administrator is:

- Username: `admin`
- Password: `admin123`

Change this password before deploying.

## Configuration

Copy `.env.example` to `.env` and configure production hosts, CORS origins, database URL, and the Django secret key.
