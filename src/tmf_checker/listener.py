"""A local HTTP listener for hub notifications: standard library only.

It accepts a POST on any path (servers differ in whether they append
`/listener/<eventName>` to the registered callback) and keeps each one: the path, the
headers and the body. It answers 204, what the specs' listener operations declare (v4
declares 201; a server must accept both). It never calls anything itself.
"""

from __future__ import annotations

import json
import threading
import time
from collections.abc import Callable
from dataclasses import dataclass
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from typing import Any

MAX_BODY = 1 << 20  # a notification larger than 1 MiB is kept truncated


@dataclass(frozen=True)
class Notification:
    path: str
    headers: dict[str, str]
    body: bytes
    received: float  # time.monotonic()

    def json(self) -> Any:
        try:
            return json.loads(self.body) if self.body.strip() else None
        except ValueError:
            return None

    def evidence(self) -> dict[str, Any]:
        text = self.body.decode("utf-8", "replace")
        return {
            "notification": f"POST {self.path}",
            "notification_body": text if len(text) <= 2000 else text[:2000] + "…",
        }


class Listener:
    """`with Listener("127.0.0.1", 0) as listener:` serves until the block ends."""

    def __init__(self, host: str, port: int) -> None:
        self.received: list[Notification] = []
        self._lock = threading.Condition()
        outer = self

        class Handler(BaseHTTPRequestHandler):
            def log_message(self, *args: Any) -> None:  # quiet
                pass

            def do_POST(self) -> None:  # noqa: N802
                length = int(self.headers.get("Content-Length") or 0)
                body = self.rfile.read(min(length, MAX_BODY))
                note = Notification(
                    self.path,
                    {k.lower(): v for k, v in self.headers.items()},
                    body,
                    time.monotonic(),
                )
                with outer._lock:
                    outer.received.append(note)
                    outer._lock.notify_all()
                self.send_response(204)
                self.send_header("Content-Length", "0")
                self.end_headers()

        self._server = ThreadingHTTPServer((host, port), Handler)
        self._thread = threading.Thread(target=self._server.serve_forever, args=(0.05,))
        self._thread.daemon = True

    @property
    def port(self) -> int:
        return int(self._server.server_address[1])

    def __enter__(self) -> Listener:
        self._thread.start()
        return self

    def __exit__(self, *exc: object) -> None:
        self._server.shutdown()
        self._server.server_close()

    def wait(self, done: Callable[[list[Notification]], bool], seconds: float) -> None:
        """Until `done(received)` is true or `seconds` have passed."""
        deadline = time.monotonic() + seconds
        with self._lock:
            while not done(list(self.received)):
                left = deadline - time.monotonic()
                if left <= 0:
                    return
                self._lock.wait(left)
