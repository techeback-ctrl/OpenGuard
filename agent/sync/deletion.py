"""Send deletion ACK only after the Outbox has committed local reconciliation."""
from shared.deletion import confirmed


def sync_deletion(transport, outbox, token):
    ack = outbox.deletion_ack()
    if ack is None:
        return False
    response = transport.request("/deletion/ack", token, ack)
    if not confirmed(ack, response):
        raise ValueError("unmatched deletion confirmation")
    return True
