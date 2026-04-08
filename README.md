# Carbon Footprint

Full-stack carbon footprint dashboard with a Django REST Framework backend and a Vite React frontend.

## Backend

```powershell
cd backend
python -m pip install -r requirements.txt
$env:POSTGRES_DB="carbonfootprint"
$env:POSTGRES_USER="postgres"
$env:POSTGRES_PASSWORD="postgres"
$env:POSTGRES_HOST="localhost"
$env:POSTGRES_PORT="5432"
python manage.py migrate
python manage.py runserver
```

To load demo data for the dashboard:

```powershell
python manage.py seed_demo_data
```

## Frontend

```powershell
cd frontend
npm.cmd install
npm.cmd run dev
```

The frontend runs at `http://localhost:5173` and proxies API calls to Django at `http://127.0.0.1:8000`.

## PostgreSQL Helper

If Docker is available, start a matching local database from the project root:

```powershell
docker compose up -d postgres
```

Then run the backend migrations.
