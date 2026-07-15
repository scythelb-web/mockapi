# 🔧 MockAPI

**Spin up fake REST APIs from a JSON file.** One command, zero code, instant mock server.

<p align="center">
  <img src="https://img.shields.io/badge/python-3.10+-blue" alt="Python 3.10+">
  <img src="https://img.shields.io/badge/license-MIT-green" alt="MIT">
  <img src="https://img.shields.io/badge/status-open%20source-58a6ff" alt="Open Source">
</p>

## Why?

Every frontend dev has been blocked waiting for a backend endpoint. JSON Server is bloated. Writing a mock in Express is overkill. You just need routes that return data — now.

**MockAPI fixes this.** Define your API in `routes.json`, run one command, and you've got a fully functional REST API with path params, status codes, latency simulation, and error mode toggles.

## Features

- 📝 **JSON-defined routes** — GET, POST, PUT, PATCH, DELETE
- 🔀 **Path parameters** — `/api/users/:id` just works
- 🎯 **Custom status codes** — return 201, 204, 422, whatever
- ⏱️ **Simulated latency** — add `latency_ms` to test loading states
- 💥 **Error toggle** — click to force 500 errors on any route
- 📊 **Request log** — see every request in real-time
- 🎨 **Dark theme** — obviously

## Quick Start

```bash
git clone https://github.com/scythelb-web/mockapi.git
cd mockapi
pip install -r requirements.txt
python3 -m uvicorn app.main:app --host 0.0.0.0 --port 8787
```

Dashboard: http://localhost:8787
Mock API: http://localhost:8787/api/users

### Define your API

Edit `routes.json`:

```json
{
  "routes": [
    {"method": "GET",    "path": "/api/users",     "response": [{"id": 1, "name": "Alice"}]},
    {"method": "POST",   "path": "/api/users",     "status": 201, "response": {"created": true}},
    {"method": "GET",    "path": "/api/users/:id", "response": {"id": 1, "name": "Alice"}},
    {"method": "DELETE", "path": "/api/users/:id", "status": 204, "response": null},
    {"method": "GET",    "path": "/api/slow",      "latency_ms": 2000, "response": {"ok": true}},
    {"method": "GET",    "path": "/api/fail",      "error_status": 503, "error_response": {"down": true}}
  ],
  "latency_ms": 0
}
```

Restart the server to pick up changes.

## Endpoints

| Method | Path | Description |
|--------|------|-------------|
| GET | `/` | Dashboard |
| ANY | `/api/*` | Your mock routes |
| GET | `/api/routes` | List all defined routes |
| POST | `/api/routes/{path}/toggle-error` | Toggle error mode |
| GET | `/api/logs` | Request log |
| DELETE | `/api/logs` | Clear request log |

## Config

| Variable | Default | Description |
|----------|---------|-------------|
| `MOCKAPI_PORT` | `8787` | Server port |
| `MOCKAPI_HOST` | `0.0.0.0` | Bind address |
| `MOCKAPI_CONFIG` | `routes.json` | Route config file |

## Tech Stack

- **FastAPI** — dynamic route registration
- **SQLite** — request log storage
- **Vanilla JS** — dashboard
- **Zero dependencies** beyond FastAPI + uvicorn

## License

MIT — use it, fork it, ship it.
