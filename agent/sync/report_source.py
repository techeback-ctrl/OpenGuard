"""Core-side authenticated report source; never pass a device token to the UI."""
import http.client
import ssl
import sqlite3

from shared.events import validate_state
from shared.pinned_https import InvalidResponse, RemoteRejected
from shared.reporting import PERIODS


class ChildReportSource:
    def __init__(self, transport, credentials, outbox):
        self.transport, self.credentials, self.outbox = transport, credentials, outbox
        self.last_success = None

    def _fetch(self, period):
        token = self.credentials()
        scope = validate_state(self.transport.request("/events/state",token),
                               self.outbox.device,self.outbox.child)
        report = self.transport.request("/events/report/"+period,token)
        if (report.get("device_id") != self.outbox.device or report.get("child_id") != self.outbox.child
                or report.get("period") != period
                or report.get("generation") != scope["current_generation"]
                or report.get("deleted_through") != scope["deleted_through"]
                or type(report.get("server_time_utc")) is not int
                or report["server_time_utc"] < scope["server_time_utc"]):
            raise InvalidResponse("report scope or freshness invalid")
        self.last_success = report["server_time_utc"]
        return report

    def read(self, period):
        if period not in PERIODS:
            raise ValueError("unsupported report period")
        report, status, pending = None, "unavailable", None
        try:
            pending = self.outbox.count()
            report = self._fetch(period)
            status = "online"
        except RemoteRejected as error:
            status = "unauthorized" if error.status in (401,403) else "unavailable"
        except (ssl.SSLError, InvalidResponse, ValueError, sqlite3.Error):
            status = "untrusted"
        except (OSError, http.client.HTTPException):
            status = "offline"
        return {"status":status,"report":report,"last_success":self.last_success,"local_pending":pending}
