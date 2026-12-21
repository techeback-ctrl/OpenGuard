"""Relay temporary picker requests between an authorized parent and device."""
import asyncio
from uuid import uuid4

from fastapi import Request
from starlette.concurrency import run_in_threadpool

from server.auth_forms import same_origin
from server.auth_ui import valid_session_csrf
from server.device_api import bearer, read_object
from server.device_auth import DeviceAuth
from server.enrollment_api import reply
from server.report_ui import safe
from shared.app_picker import DEVICE_APP_PICKER, MAX_PICKER_BODY, PICKER_TIMEOUT, valid_result
from shared.commands import valid_command_id

MAX_PENDING = 128


class ApplicationPicker:
    def __init__(self, timeout=PICKER_TIMEOUT):
        self.pending = {}
        self.timeout = timeout

    async def request(self, device, choice):
        if device in self.pending:
            return 409, None
        if len(self.pending) >= MAX_PENDING:
            return 503, None
        job = {"request_id": str(uuid4()), "choice_id": choice}
        future = asyncio.get_running_loop().create_future()
        self.pending[device] = (job, future)
        try:
            result = await asyncio.wait_for(future, timeout=self.timeout)
            return (409, None) if "unavailable" in result else (200, result)
        except TimeoutError:
            return 504, None
        finally:
            self.pending.pop(device, None)

    def pull(self, device):
        pending = self.pending.get(device)
        return {"job": pending[0] if pending and not pending[1].done() else None}

    def finish(self, device, data):
        if not isinstance(data, dict) or not valid_command_id(data.get("request_id")):
            return 400
        pending = self.pending.get(device)
        if pending is None:
            return 409
        job, future = pending
        if job["request_id"] != data["request_id"] or future.done():
            return 409
        result = {key: value for key, value in data.items() if key != "request_id"}
        if not valid_result(result, job["choice_id"]):
            return 400
        future.set_result(result)
        return 200


def register_parent_picker(app, editor, picker):
    @app.post("/parent/devices/{device_id}/app-picker")
    async def choose(request: Request, device_id: str):
        if not same_origin(request):
            return reply(status=403)
        session = request.cookies.get("session")
        tokens = request.headers.getlist("x-csrf-token")
        if len(tokens) != 1 or not valid_session_csrf(editor.enrollment, session, tokens[0]):
            return reply(status=403)
        if not await run_in_threadpool(editor.can_pick_application, session, device_id):
            return reply(status=403)
        data = await read_object(request, limit=256)
        if data is None or (data and (set(data) != {"choice_id"} or not valid_command_id(data["choice_id"]))):
            return reply(status=400)
        status, value = await picker.request(device_id, data.get("choice_id"))
        if not await run_in_threadpool(editor.can_pick_application, session, device_id):
            return reply(status=403)
        return reply(value, status)


def register_app_picker(app, editor):
    picker = editor.picker = ApplicationPicker()
    auth = DeviceAuth(editor.policies.path, editor.policies.clock, consent=editor.enrollment.has_consent)
    register_parent_picker(app, editor, picker)

    @app.get(DEVICE_APP_PICKER)
    async def pull(request: Request):
        if not safe(request):
            return reply(status=403)
        device = await run_in_threadpool(auth.lookup, bearer(request))
        return reply(picker.pull(device[0])) if device else reply(status=401)

    @app.post(DEVICE_APP_PICKER)
    async def finish(request: Request):
        if not safe(request):
            return reply(status=403)
        data = await read_object(request, limit=MAX_PICKER_BODY)
        device = await run_in_threadpool(auth.lookup, bearer(request))
        if not device:
            return reply(status=401)
        status = picker.finish(device[0], data)
        return reply({"received": True}, status) if status == 200 else reply(status=status)
