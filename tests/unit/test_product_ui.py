"""Visibility fail-safe and sanitized connection labels."""
from agent.tray.notification import VisibleSampler
from agent.tray.setup import status_text
from agent.service.setup_ipc import UNAVAILABLE


def test_icon_failure_disables_visible_scope():
    class Sampler:
        def read(self):
            return {"visible":True,"foreground":True,"locked":False,"idle_sec":1,"sampled_ns":7}
    class Icon:
        ready=False
    icon=Icon()
    sampler=VisibleSampler(Sampler(),icon)
    value=sampler.read()
    assert not value["visible"] and not value["foreground"] and value["idle_sec"]==300
    icon.ready=True
    assert sampler.read()==Sampler().read()


def test_status_does_not_invent_policy_or_network():
    status,policy,reason=status_text(UNAVAILABLE)
    assert "Không kết nối" in status and "Policy xác nhận: --" in policy
    assert "chưa sẵn sàng" in policy and "Chưa có" in reason
