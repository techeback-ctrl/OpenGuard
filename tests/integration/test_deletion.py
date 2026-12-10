"""T075 first RED: parent deletion must exist and require explicit confirmation."""
import uuid

from test_offline_sync import lab, device
from test_enrollment import endpoint, post, SESSION


def test_parent_delete_initial_receipt(lab, endpoint, device):
    data = {"confirmation": True, "idempotency_key": str(uuid.uuid4())}
    headers = {"Cookie": "session="+SESSION, "X-CSRF-Token": lab[1].csrf(SESSION)}
    code, value = post(endpoint, "/children/"+device["child_id"]+"/delete-data", data, headers)
    assert code == 200
    assert value["generation"] == 1 and value["server_status"] == "agent_pending"
    assert value["devices"] == [{"device_id":device["device_id"],"status":"pending",
                                 "ack_at":None,"device_status":"active"}]
