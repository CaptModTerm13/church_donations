# Church Donations Tracking App

A production-ready Flask web application to track church donations. Built with Flask, SQLAlchemy, Bootstrap 5, and SQLite (easily switchable to PostgreSQL/MySQL). Ready for Azure App Service deployment.

## Features

- Record donations with fields: date_of_payment, payee_name, address, offered_amount, installment1, installment2, installment4, total_amount
- Auto-calculation of total_amount (sum of installments)
- Bootstrap 5 responsive UI (mobile-friendly)
- Paginated donations table
- Reports: total offered, total received, per-day total, per-person total
- REST API endpoints for CRUD and reporting
- Form validation via WTForms
- SQLAlchemy ORM + migrations (Flask-Migrate)
- Automated tests (pytest) for API routes
- Azure deployment assets (Procfile, runtime.txt, azure-pipelines.yml)

## Tech Stack

- Python 3.11 (compatible 3.10+)
- Flask 2.x
- SQLite (default) / PostgreSQL / MySQL
- Bootstrap 5 (CDN)
- Gunicorn for production server

## Local Setup

### 1. Clone & Create Virtual Environment
```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install --upgrade pip
pip install -r requirements.txt
```

### 2. Run Dev Server
```powershell
set FLASK_APP=run.py; set FLASK_ENV=development; flask run
```
Visit http://127.0.0.1:5000

### 3. Database (SQLite Default)
Initial tables auto-created in tests. For dev:
```powershell
flask shell
>>> from app.extensions import db
>>> from app.models import Donation
>>> db.create_all()
```

### 4. Run Tests
```powershell
pytest
```

## Switching to PostgreSQL (Azure)
Set `DATABASE_URL` environment variable, e.g.:
```
postgresql+psycopg://username:password@host:5432/dbname
```
Install driver:
```powershell
pip install psycopg[binary]
```
Add to requirements if permanent.

## Deployment (Azure App Service)
1. Create Azure Web App (Linux) with Python 3.11 runtime.
2. Configure App Settings:
   - `DATABASE_URL` (if using external DB)
   - `SECRET_KEY`
3. Deploy via GitHub Actions or Azure Pipelines (sample `infrastructure/azure-pipelines.yml`).
4. Azure will use `startup.txt`/`Procfile` (we provide `Procfile`) with Gunicorn.

### Manual Zip Deploy
```powershell
Compress-Archive -Path * -DestinationPath deploy.zip
# Upload deploy.zip in Azure Portal
```

## Environment Variables
| Name | Description | Default |
|------|-------------|---------|
| SECRET_KEY | Flask secret | dev-secret-key |
| DATABASE_URL | SQLAlchemy URL | sqlite:///donations.db |
| PAGINATION_PAGE_SIZE | Items per page | 10 |

## API Endpoints
| Method | Path | Description |
|--------|------|-------------|
| GET | /api/donations | List paginated donations |
| POST | /api/donations | Create donation |
| GET | /api/donations/<id> | Get donation |
| PUT/PATCH | /api/donations/<id> | Update donation |
| DELETE | /api/donations/<id> | Delete donation |
| GET | /api/reports/summary | Totals summary |
| GET | /api/reports/day/<YYYY-MM-DD> | Day total |
| GET | /api/reports/person?name= | Per-person total |

## Migrations
Initialize once:
```powershell
flask db init
flask db migrate -m "Initial"
flask db upgrade
```

## Testing Strategy
- Unit/API tests ensure CRUD/report correctness.
- Edge cases: invalid dates, missing fields, numeric validation.

## Improvements / Next Steps
- Add authentication (admin login)
- Export reports to CSV
- Add pagination to report views
- Add JavaScript fetch for dynamic reports
- Add UI editing & deletion
- Add logging & error monitoring

## License
MIT
