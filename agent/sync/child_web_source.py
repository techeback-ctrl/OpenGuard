"""Core owns the access token; only short-lived child ticket crosses IPC."""
import http.client
import ssl

from agent.sync.credentials import require_view_token, view_request
from shared.child_web import UNAVAILABLE,valid_issue,valid_view
from shared.pinned_https import InvalidResponse,RemoteRejected


class ChildWebSource:
    def __init__(self,transport,credentials):
        self.transport,self.credentials=transport,credentials

    def issue(self,consent):
        # The existing UI validates only loopback login links. Never mint an unusable ticket.
        if consent is not True or self.transport.host not in ("localhost", "127.0.0.1"):
            return UNAVAILABLE.copy()
        try:
            token = self.credentials()
            value = view_request(self.transport, self.credentials, token, "/auth/child/ticket", {"consent":True})
            if not valid_issue(value):
                raise InvalidResponse("invalid child handoff")
            model={"status":"online",**value,
                   "login_url":f"https://{self.transport.host}:{self.transport.port}/ui/child/login"}
            if not valid_view(model):
                raise InvalidResponse("invalid configured child origin")
            require_view_token(self.credentials, token)
            return model
        except (ssl.SSLError,InvalidResponse,RemoteRejected,ValueError,TypeError,KeyError,OSError,http.client.HTTPException):
            return UNAVAILABLE.copy()
