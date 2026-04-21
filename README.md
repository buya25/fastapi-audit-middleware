# fastapi-audit-middleware

[![PyPI](https://img.shields.io/pypi/v/fastapi-audit-middleware)](https://pypi.org/project/fastapi-audit-middleware/)
[![license](https://img.shields.io/pypi/l/fastapi-audit-middleware)](LICENSE)

> Starlette / FastAPI middleware that emits a structured `AuditEvent` after every request — method, path, status code, duration, user ID, and request ID.

---

## Installation

```bash
pip install fastapi-audit-middleware
```

---

## Quick start

```python
from fastapi import FastAPI
from fastapi_audit_middleware import AuditMiddleware, AuditEvent

app = FastAPI()

async def my_sink(event: AuditEvent) -> None:
    print(f"[AUDIT] {event.method} {event.path} → {event.status_code} ({event.duration_ms}ms)")

app.add_middleware(
    AuditMiddleware,
    sink=my_sink,
    exclude_paths=["/health", "/metrics"],
)
```

---

## Configuration

| Parameter | Type | Default | Description |
|---|---|---|---|
| `sink` | `async (AuditEvent) -> None` | required | Receives every audit event |
| `exclude_paths` | `list[str]` | `[]` | Paths to skip (exact match) |
| `user_id_extractor` | `(Request) -> str \| None` | `None` | Extract user ID after auth |
| `add_request_id` | `bool` | `True` | Inject `X-Request-ID` header |

---

## AuditEvent fields

| Field | Type | Description |
|---|---|---|
| `method` | `str` | HTTP method |
| `path` | `str` | URL path |
| `status_code` | `int` | Response status |
| `duration_ms` | `float` | Request duration in ms |
| `client_ip` | `str` | Client IP address |
| `user_id` | `str \| None` | From `user_id_extractor` |
| `request_id` | `str \| None` | From header or generated UUID |
| `extra` | `dict` | Attach custom fields |
| `timestamp` | `float` | Unix timestamp |

---

## Running tests

```bash
pip install -e ".[dev]"
pytest
```

---

## License

[MIT](LICENSE) © Yabs Mullo Ouma
