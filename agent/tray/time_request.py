"""A child-initiated request through the existing request contract. Never a grant."""
from agent.tray.requests import new_request


def request_time(client, current):
    if not client or not current():
        return "rejected"
    view = client.list()
    if view.get("status") != "online":
        return "offline"
    if view.get("retry"):
        return "busy"
    if any(row.get("kind") == "extra_time" and row.get("status") == "pending"
           for row in view["requests"]):
        return "pending"
    data = new_request("extra_time")
    if not current():
        return "rejected"
    reply = client.submit(data)
    if reply.get("status") != "accepted":
        return reply.get("status", "uncertain")
    receipt = reply.get("request")
    if isinstance(receipt, dict) and data.items() <= receipt.items():
        return "accepted"
    return "uncertain"
