# Multi-Vendor Inventory System

FastAPI backend for stock items, vendors, and purchase orders with many-to-many
vendor approvals per stock item.

## Setup

1) Create and activate a virtual environment.
2) Install dependencies:

```
pip install -r inventory_system/requirements.txt
```

3) Set `DATABASE_URL` in your environment or create a `.env` file.

Example (PowerShell):

```
$env:DATABASE_URL="postgresql://postgres:postgres@localhost:5432/postgres"
```

Example `.env`:

```
DATABASE_URL=postgresql://postgres:postgres@localhost:5432/postgres
LOG_LEVEL=INFO
LOG_FILE=logs/app.log
LOG_MAX_BYTES=10485760
LOG_BACKUP_COUNT=5
```

## Logging

Logs are written to both console and file. Default file path is `logs/app.log`.
You can override via `.env`:

```
LOG_FILE=logs/app.log
LOG_MAX_BYTES=10485760
LOG_BACKUP_COUNT=5
```

## Migrations (Alembic)

We use Alembic for schema changes. Initialize Alembic once, then create and
apply migrations. Use `python -m alembic` if `alembic` is not on PATH.

Initialize (first time only):

```
python -m alembic init alembic
```

Create migration:

```
python -m alembic revision --autogenerate -m "init"
```

Apply migrations:

```
python -m alembic upgrade head
```

If you change models later, run another `revision --autogenerate` and upgrade.

## Run

From the project root:

```
uvicorn inventory_system.main:app --reload
```

The API will be available at `http://127.0.0.1:8000`.

## Example Requests

Create a vendor:

```
curl -X POST http://127.0.0.1:8000/vendors/ \
  -H "Content-Type: application/json" \
  -d "{\"name\":\"Vendor A\",\"contact_email\":\"vendor@example.com\"}"
```

Create a stock item:

```
curl -X POST http://127.0.0.1:8000/stock/ \
  -H "Content-Type: application/json" \
  -d "{\"name\":\"Widget\",\"description\":\"Sample\",\"quantity\":100}"
```

Link vendor to item:

```
curl -X POST http://127.0.0.1:8000/stock/1/vendors \
  -H "Content-Type: application/json" \
  -d "{\"vendor_id\":1}"
```

Create a purchase order (must use linked vendor):

```
curl -X POST http://127.0.0.1:8000/orders/ \
  -H "Content-Type: application/json" \
  -d "{\"stock_item_id\":1,\"vendor_id\":1,\"quantity\":5}"
```

List orders:

```
curl http://127.0.0.1:8000/orders/
```