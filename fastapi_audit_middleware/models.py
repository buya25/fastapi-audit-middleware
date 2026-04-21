from __future__ import annotations

import time
from dataclasses import dataclass, field
from typing import Any, Awaitable, Callable, Optional


@dataclass
class AuditEvent:
    method: str
    path: str
    status_code: int
    duration_ms: float
    client_ip: str
    user_id: Optional[str] = None
    request_id: Optional[str] = None
    extra: dict[str, Any] = field(default_factory=dict)
    timestamp: float = field(default_factory=time.time)


# A sink receives an AuditEvent and may do anything with it (log, write to DB, publish).
AuditSink = Callable[[AuditEvent], Awaitable[None]]
