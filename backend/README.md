# Backend (Django) for Cinemap Project

This is a Python Django + DRF backend serving cinema data.

## Structure
- `config/`: Main Django project settings.
- `cinemas/`: Django app for cinema features.
  - `models.py`: Database models.
  - `views.py`: API views.
  - `serializers.py`: DRF serializers.
  - `urls.py`: App URLs.
  - `management/commands/seed_cinemas.py`: Seed data script.
- `db.sqlite3`: Local development database.

## Setup
1. Open this directory (`backend`) in terminal.
2. Create and activate a virtual environment (optional but recommended).
3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
4. Run migrations:
   ```bash
   python manage.py migrate
   ```
5. Seed data (if not already done):
   ```bash
   python manage.py seed_cinemas
   ```

## Running
Run the development server:
```bash
python manage.py runserver
```
Server runs on http://localhost:8000

## API Endpoints
- `GET /api/cinemas/`: Get all cinemas.
- `GET /api/cinemas/<id>/`: Get a cinema by ID.

