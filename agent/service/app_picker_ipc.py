"""Allow the bound Standard User to answer an outstanding selection job."""
from agent.service.ipc import ReportPipe, ReportPipeClient
from shared.app_picker import MAX_PICKER_BODY
from shared.commands import valid_command_id


class ApplicationPickerPipe(ReportPipe):
    require_standard = True
    request_limit = MAX_PICKER_BODY

    def __init__(self, name, user_sid, session, picker):
        super().__init__(name, user_sid, session, lambda _: None)
        self.picker = picker

    def dispatch(self, request, actual):
        if actual != self.expected or not isinstance(request, dict):
            return {"job": None}
        if request == {"operation": "app_picker_pull"}:
            return self.picker.local_job()
        if (set(request) != {"operation", "request_id", "result"}
                or request["operation"] != "app_picker_finish" or not valid_command_id(request["request_id"])):
            return {"received": False}
        return {"received": self.picker.local_result(request["request_id"], request["result"])}


class ApplicationPickerPipeClient(ReportPipeClient):
    request_limit = MAX_PICKER_BODY

    def pull(self):
        return self.exchange({"operation": "app_picker_pull"})

    def finish(self, job, result, current):
        return self.exchange({"operation": "app_picker_finish", "request_id": job["request_id"],
                              "result": result}, current=current)
