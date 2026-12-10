"""Hybrid deletion ACK contract; scope and UTC microseconds, no activity data."""
from shared.commands import timestamp
from shared.policy import valid_id

ACK_FIELDS = {"device_id", "child_id", "generation", "deleted_through", "local_commit_status"}


def deletion_ack(state):
    if state["current_generation"] == 0:
        return None
    return {"device_id": state["device_id"], "child_id": state["child_id"],
            "generation": state["current_generation"], "deleted_through": state["deleted_through"],
            "local_commit_status": "committed"}


def valid_ack(value):
    return (isinstance(value, dict) and set(value) == ACK_FIELDS
            and valid_id(value["device_id"]) and valid_id(value["child_id"])
            and timestamp(value["generation"]) and value["generation"] > 0
            and timestamp(value["deleted_through"])
            and value["local_commit_status"] == "committed")


def confirmation(ack, status):
    return {**ack, "ack_status": status}


def confirmed(ack, response):
    return (valid_ack(ack) and isinstance(response, dict)
            and valid_ack({k: v for k, v in response.items() if k != "ack_status"})
            and response in (confirmation(ack, "confirmed"), confirmation(ack, "not_required")))
