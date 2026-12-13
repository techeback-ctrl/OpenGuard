"""Only current, scoped device reports may cross from the Core to the UI."""
import http.client
import ssl
import sqlite3
from threading import Lock

from agent.sync.credentials import require_view_token, view_request
from shared.events import validate_state
from shared.pinned_https import InvalidResponse, RemoteRejected
from shared.reporting import PERIODS


class ChildReportSource:
    def __init__(self, transport, credentials, outbox):
        self.transport, self.credentials, self.outbox = transport, credentials, outbox
        self._previous = None
        self.last_success = None
        self._views = Lock()

    def _remember(self, state):
        self._previous = {k: state[k] for k in ("current_generation", "deleted_through", "server_time_utc")}

    def _fetch(self, period, token):
        raw = view_request(self.transport, self.credentials, token, "/events/state")
        scope = validate_state(raw, self.outbox.device, self.outbox.child)
        # Even a failed second GET must not bring back a superseded generation.
        with self._views:
            require_view_token(self.credentials, token)
            self.outbox.check_progress(self._previous, scope)
            self._remember(scope)
        report = view_request(self.transport, self.credentials, token, "/events/report/"+period)
        state = {"device_id": report["device_id"], "child_id": report["child_id"],
                 "current_generation": report["generation"], "deleted_through": report["deleted_through"],
                 "server_time_utc": report["server_time_utc"]}
        validate_state(state, self.outbox.device, self.outbox.child)
        if (report["period"] != period or state["current_generation"] != scope["current_generation"]
                or state["deleted_through"] != scope["deleted_through"]
                or state["server_time_utc"] < scope["server_time_utc"]):
            raise InvalidResponse("report scope or freshness invalid")
        return state, report

    def _view(self, period, token):
        try:
            state, report = self._fetch(period, token)
        except ssl.SSLError:
            raise
        except (OSError, http.client.HTTPException):
            state = report = None
        # No network or token refresh under either lock. Only retain deletion and time bounds.
        with self._views, self.outbox.report_snapshot(state, self._previous) as pending:
            require_view_token(self.credentials, token)
            if state is not None:
                self._remember(state)
                self.last_success = state["server_time_utc"]
            return {"status": "online" if report is not None else "offline", "report": report,
                    "last_success": self.last_success, "local_pending": pending}

    def read(self, period):
        if period not in PERIODS:
            raise ValueError("unsupported report period")
        try:
            return self._view(period, self.credentials())
        except RemoteRejected as error:
            status = "unauthorized" if error.status in (401, 403) else "unavailable"
        except (InvalidResponse, ValueError, TypeError, KeyError, sqlite3.Error, OSError, http.client.HTTPException):
            status = "untrusted"
        return {"status": status, "report": None, "last_success": None, "local_pending": None}
