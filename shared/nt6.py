"""Reviewed exact-host exceptions; this module never contacts source URLs."""

# Adding a host requires source review in code. This is not a suffix allowlist.
REVIEWED_HOSTS = {
    "portal.hcmus.edu.vn": {
        "category": "school",
        "source": "https://hcmus.edu.vn/wp-content/uploads/2025/09/Huong-dan-DKHP-Portal-V2.pdf",
    },
    "student.hcmus.edu.vn": {
        "category": "school",
        "source": "https://ktdbcl.hcmus.edu.vn/attachments/article/798/HuongDanTraCuuKetQuaHocTap.pdf",
    },
    "tongdai111.vn": {
        "category": "child_help",
        "source": "https://tongdai111.vn/sites/gioi-thieu",
    },
    "bvhttdl.gov.vn": {
        "category": "rescue_info",
        "source": "https://bvhttdl.gov.vn/tong-dai-112-tiep-nhan-noi-dung-thong-tin-ve-su-co-thien-tai-tham-hoa-20251001090420177.htm",
    },
}
CATEGORIES = frozenset(("school", "child_help", "rescue_info"))
MAX_VERSION = 2**53 - 1


def catalog(version, hosts):
    if (type(version) is not int or not 1 <= version <= MAX_VERSION
            or not isinstance(hosts, list) or not 1 <= len(hosts) <= len(REVIEWED_HOSTS)
            or any(not isinstance(h, str) or h not in REVIEWED_HOSTS for h in hosts)
            or len(set(hosts)) != len(hosts)):
        raise ValueError("invalid NT6 version or unreviewed host")
    entries = [{"host": host, **REVIEWED_HOSTS[host]} for host in sorted(hosts)]
    if {entry["category"] for entry in entries} != CATEGORIES:
        raise ValueError("every NT6 category requires a reviewed host")
    return {"version": version, "entries": entries}


def validate_catalog(value):
    if not isinstance(value, dict) or set(value) != {"version", "entries"}:
        raise ValueError("invalid NT6 catalog")
    entries = value["entries"]
    if (not isinstance(entries, list) or len(entries) > len(REVIEWED_HOSTS)
            or any(not isinstance(entry, dict) or "host" not in entry for entry in entries)):
        raise ValueError("invalid NT6 entries")
    if value != catalog(value["version"], [entry["host"] for entry in entries]):
        raise ValueError("NT6 provenance or ordering mismatch")
    return value


def valid_constraints(value):
    if (not isinstance(value, dict) or set(value) not in
            ({"nt6_required"}, {"nt6_required", "nt6_catalog"})
            or value["nt6_required"] is not True):
        return False
    try:
        if "nt6_catalog" in value:
            validate_catalog(value["nt6_catalog"])
    except ValueError:
        return False
    return True
