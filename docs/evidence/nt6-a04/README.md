# NT6 · A04 — Protected catalog

The parent policy screen is read-only for the catalog. The operator screen
`/ui/operator/nt6` and API `/operator/nt6` are disabled unless a separate,
random 32-byte credential (64 lowercase hex characters) is configured in
`OGK_NT6_OPERATOR_TOKEN` on the server. Treat it as a secret. It is not a parent
session or a device credential. Only use these routes over the trusted HTTPS entry.
There is also a private-server CLI: `python -m server.nt6_catalog --help`.

The operator selects reviewed exact hosts. A revision must retain a school,
111/child-protection information, and rescue-information coverage. No
subdomain wildcard, pseudo-domain, caller-provided source URL or remote URL
fetch is accepted. To add a different school, review and add its exact host
and official evidence in the registry before publishing a new revision.
Do not edit published source records in place: historical signed policies must
continue to validate. A DNS exception covers an entire host, not only a page.

Starter sources (not activated by the code change):
- [School portal](https://hcmus.edu.vn/wp-content/uploads/2025/09/Huong-dan-DKHP-Portal-V2.pdf)
- [National child protection hotline 111](https://tongdai111.vn/sites/gioi-thieu)
- [Official information about rescue hotline 112](https://bvhttdl.gov.vn/tong-dai-112-tiep-nhan-noi-dung-thong-tin-ve-su-co-thien-tai-tham-hoa-20251001090420177.htm)

Publishing inserts the catalog revision and advances existing active, consented
device policies in one SQLite transaction. Devices without a policy receive
it on their first normal policy publication. The existing signed policy
download persists it in the Agent cache; a newer policy cannot omit a previously
installed catalog. No publication implies endpoint application or a successful
Windows page load. Use a coordinated server/agent upgrade before first
publication; older agents do not understand the optional NT6 catalog field.

**Evidence scope:** `tests/integration/test_nt6_catalog.py` verifies operator
and parent routes, SQLite atomicity, re-publication, signed policy download,
cache restart and deny precedence at the product decision layer. It does not
use live emergency services or a real network adapter. The existing Windows
service's DNS listener is still restricted to synthetic Lab traffic. The
product decision layer is not yet wired to a real Windows resolver or native
network enforcement. A04 remains open for that integration and Windows Client
proof; opening an official website does not verify the OS emergency function.
