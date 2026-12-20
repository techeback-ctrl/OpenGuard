"""Bounded, transient desktop-application selection contract."""
from shared.commands import valid_command_id
from shared.policy import valid_app

DEVICE_APP_PICKER = "/device/app-picker"
MAX_CHOICES = 100
MAX_LABEL_LENGTH = 120
MAX_PICKER_BODY = 160 * 1024  # Fits MAX_CHOICES even with escaped Unicode labels.
PICKER_TIMEOUT = 18
CHOICE_LIFETIME = 120


def valid_label(value):
    return (isinstance(value, str) and 0 < len(value) <= MAX_LABEL_LENGTH
            and value == value.strip() and value.isprintable()
            and not any(char in value for char in ("/", "\\", ":")))


def valid_choices(value):
    if not isinstance(value, list) or len(value) > MAX_CHOICES:
        return False
    ids = set()
    for item in value:
        if (not isinstance(item, dict) or set(item) != {"id", "label"}
                or not valid_command_id(item["id"]) or item["id"] in ids
                or not valid_label(item["label"])):
            return False
        ids.add(item["id"])
    return True


def valid_identity(value):
    return (isinstance(value, dict) and set(value) == {"name", "sha256"}
            and valid_app({**value, "action": "allow"})
            and ":" not in value["name"] and value["name"].lower().endswith(".exe"))


def valid_job(value):
    return (isinstance(value, dict) and set(value) == {"request_id", "choice_id"}
            and valid_command_id(value["request_id"])
            and (value["choice_id"] is None or valid_command_id(value["choice_id"])))


def valid_result(value, choice_id):
    if not isinstance(value, dict):
        return False
    if set(value) == {"unavailable"}:
        return value["unavailable"] is True
    if choice_id is None:
        return set(value) == {"apps"} and valid_choices(value["apps"])
    return set(value) == {"app"} and valid_identity(value["app"])
