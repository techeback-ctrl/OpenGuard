"""Structured child requests, no free text, URL, file path or attachments."""
from shared.commands import valid_command_id
from shared.policy import valid_id
from shared.request_domains import valid_request_domain

CREATE_FIELDS = {"request_id","device_id","kind","subject_type","subject"}
DECISION_FIELDS = {"decision","expected_version"}
MAX_PENDING = 20
MAX_LIST = 100
MAX_PAGE = 10000
EXTRA_CTA = "Xin thêm giờ"
DOMAIN_CTA = "Con nghĩ trang này bị chặn nhầm"
APP_CTA = "Con nghĩ ứng dụng này bị chặn nhầm"


def valid_page(page):
    return type(page) is int and 1 <= page <= MAX_PAGE
UNVERIFIED_GRANT = "Chưa xác minh được việc cộng giờ. Không gửi lại yêu cầu này."


def valid_create(data,domains):
    if (not isinstance(data,dict) or set(data)!=CREATE_FIELDS
            or not valid_command_id(data["request_id"]) or not valid_id(data["device_id"])):
        return False
    return valid_subject(data["kind"], data["subject_type"], data["subject"], domains)


def valid_subject(kind, typ, subject, domains):
    if kind=="extra_time":
        return typ is None and subject is None
    if kind!="mistaken_block" or not isinstance(subject,str):
        return False
    if typ=="app":
        from shared.events import APP

        return APP.fullmatch(subject) is not None
    return typ=="domain" and valid_request_domain(subject, domains)


def valid_decision(data):
    if not isinstance(data,dict) or set(data) not in (DECISION_FIELDS, DECISION_FIELDS | {"minutes"}):
        return False
    if "minutes" in data and (data["decision"] != "grant" or data["expected_version"] is not None
                              or type(data["minutes"]) is not int or data["minutes"] not in (15, 30, 60)):
        return False
    decision,version = data["decision"],data["expected_version"]
    if decision=="deny":
        return version is None
    return decision=="grant" and (version is None or type(version) is int and 0<=version<2**63-1)
