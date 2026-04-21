import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from fastapi_audit_middleware import AuditEvent, AuditMiddleware


def build_app(events: list, **middleware_kwargs):
    app = FastAPI()

    @app.get("/ping")
    def ping():
        return {"ok": True}

    @app.get("/health")
    def health():
        return {"status": "up"}

    async def sink(event: AuditEvent):
        events.append(event)

    app.add_middleware(AuditMiddleware, sink=sink, **middleware_kwargs)
    return app


def test_event_is_emitted_after_request():
    events: list[AuditEvent] = []
    client = TestClient(build_app(events))
    client.get("/ping")
    assert len(events) == 1
    e = events[0]
    assert e.method == "GET"
    assert e.path == "/ping"
    assert e.status_code == 200


def test_duration_is_positive():
    events: list[AuditEvent] = []
    client = TestClient(build_app(events))
    client.get("/ping")
    assert events[0].duration_ms > 0


def test_excluded_path_produces_no_event():
    events: list[AuditEvent] = []
    client = TestClient(build_app(events, exclude_paths=["/health"]))
    client.get("/health")
    assert len(events) == 0


def test_non_excluded_path_still_audited_when_exclusions_set():
    events: list[AuditEvent] = []
    client = TestClient(build_app(events, exclude_paths=["/health"]))
    client.get("/ping")
    assert len(events) == 1


def test_request_id_header_injected_into_response():
    events: list[AuditEvent] = []
    client = TestClient(build_app(events, add_request_id=True))
    response = client.get("/ping")
    assert "x-request-id" in response.headers


def test_existing_request_id_is_echoed():
    events: list[AuditEvent] = []
    client = TestClient(build_app(events, add_request_id=True))
    response = client.get("/ping", headers={"x-request-id": "my-id-123"})
    assert response.headers["x-request-id"] == "my-id-123"
    assert events[0].request_id == "my-id-123"


def test_user_id_extractor_called():
    events: list[AuditEvent] = []

    def extractor(request):
        return "user-42"

    client = TestClient(build_app(events, user_id_extractor=extractor))
    client.get("/ping")
    assert events[0].user_id == "user-42"


def test_event_timestamp_is_set():
    events: list[AuditEvent] = []
    client = TestClient(build_app(events))
    client.get("/ping")
    assert events[0].timestamp > 0
