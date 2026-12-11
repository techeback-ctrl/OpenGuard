# DNS Filtering & Network Enforcement — isolated Lab increment

Date 2026-12-11 UTC+7. Branch `001-openguard-kids-mvp`.
Related existing FR-006/023–025, AC-006/023–025, T045–T047 and T050–T052; no new normative task IDs. Preserve Q3 and other dependent acceptance gates.

## Baseline and scope

[Application Lab evidence](../safe-lock-app-lab/README.md) source 4a7a92c: 421 Linux, 223 selected Windows, 3 SCM PASS. DNS work is restricted to explicit disposable loopback listeners and synthetic names. No system DNS configuration, external resolver, firewall, browser registry/policy, OS lockdown, HTTPS interception or collection of actual user activity. DoH/direct IP gates apply only to the cooperative fixed-route Lab client; they are not machine-wide network enforcement.

## Architecture and protocol

- [domain_rules.py](../../../agent/policy/domain_rules.py): NT6 synthetic school/emergency/status/server namespaces first, valid-operation/visibility and Safe Lock gates, parent deny before allow, category then default. Label-boundary subdomain matching and strict normalized ASCII/IDN names. Unknown public namespaces refused by this Lab-only boundary. Real NT6 access and dependencies not established.
- [domain_categories.csv](../../../fixtures/domain_categories.csv): 216 unique neutral .test entries, 36 per education, entertainment, social, games, age-inappropriate, unclassified group. Age 6–11 defaults deny social/games/age-inappropriate. All catalog items synthetic, not a curated production website list. Per-domain signed parent overrides; real category configuration UI and independently curated production list remain open.
- [listener.py](../../../agent/dns/listener.py): explicit 127.0.0.1 ephemeral TCP and UDP sharing the same port, bounded socket lifetime and TCP message framing, maximum eight frames per connection. No auto-start or host DNS changes. The intended production 127.0.0.1:53 binding/attribution is not accepted.
- [wire.py](../../../agent/dns/wire.py): dnslib 0.9.26 exact universal wheel lock; one IN question, A/AAAA/CNAME subset, ordinary clean query with fresh transaction ID, configured loopback upstream only, question/ID and response validation, TCP fallback after UDP TC, 512-byte UDP reply limit, 4096-byte message bound. EDNS options stripped, no ECS/child/device/credential/history forwarded. No general recursive resolver, DNSSEC, negative caching or full RR support claimed. dnslib wheel [PyPI](https://pypi.org/project/dnslib/0.9.26/) SHA-256 e68719e633d761747c7e91bd241019ef5a2b61a63f56025939e144c841a70e0d, no publisher attestation; Lab candidate only, dependency review still open.
- [proxy.py](../../../agent/dns/proxy.py): local REFUSED before any upstream connection; no fallback outside configured resolver; validates answer owner/CNAME chain and rejects blocked or unrelated aliases, strips extra authority/additional data. Only positive results cached. Revalidate policy snapshot before returning cached/upstream data. SERVFAIL if state changes during resolution. No fake success or logging of actual queries.
- [cache.py](../../../agent/dns/cache.py): memory LRU 128, positive TTL max 300s, age by monotonic clock, clear on state/policy changes, rollback and explicit close; no caching while safe stop. Cache exists for transient synthetic DNS only, no persisted history.
- [safesearch.py](../../../agent/dns/safesearch.py): CNAME maps www.google.com to forcesafesearch.google.com, www.bing.com and edgeservices.bing.com to strict.bing.com; target lookup only via synthetic resolver. A/AAAA/CNAME tested; no live provider or public search content. [Google guidance](https://support.google.com/websearch/answer/186669); [Bing guidance](https://support.microsoft.com/en-us/bing/blocking-explicit-content-with-safesearch); [RFC 7766](https://www.rfc-editor.org/rfc/rfc7766.html).
- NativeQuota exposes read-only domain state based on authenticated policy and committed quota/commands, without extra accounting. Fixed-route [network fixture](../../../tools/dns_lab/network.py) uses real loopback TLS, blocks unauthorized DoH/direct IP requests at its own admission boundary, respects school safety and releases its restrictions at safe stop. No external DoH or direct-IP targets. Independent TLS negative control demonstrates DNS refusal alone cannot block already-addressed connections.
- Existing WSS ACK still synthetic journal effect, not verified OS firewall effect. No claim of controlling existing connections or browser-level encrypted DNS throughout Windows.

## First actual CI — RED / partial success

Source [a342807](https://github.com/techeback-ctrl/OpenGuard/commit/a342807ed3fd10811e4def975c6f5fe2219e9ec4).
- [Windows 48740328108](https://github.com/techeback-ctrl/OpenGuard/actions/runs/48740328108) job 149830703576: focused 27 passed, 5 failed in 22.82s. UDP blocked 50/50, education false-positive 0/20 in .043s; TCP blocked 50/50, education false-positive 0/20 in .528s. Upstream and TTL tests passed. Overall Windows FAILURE, full regression skipped.
- [Linux 48740328165](https://github.com/techeback-ctrl/OpenGuard/actions/runs/48740328165) job 149830703114: 448 passed, 3 failed, 16 skipped, 1 warning in 109.63s.
- [SCM 48740328106](https://github.com/techeback-ctrl/OpenGuard/actions/runs/48740328106) job 149830703097: SUCCESS, 1.53s + 55.15s + 17.19s.
- Errors: invalid synthetic safe-stop revision (version 1 instead of 0); Windows school route DNS unavailable after LOCK, plausible race with per-second UI deadline (sole cause not proven); DoH fixture HTTP 500 with actual bytearray .encode AttributeError; two Windows nslookup no-response cases. Linux integration reached safe-stop DoH and failed there. No false green claimed.

## Correction and revised CI

Source [37b3c27](https://github.com/techeback-ctrl/OpenGuard/commit/37b3c27dd7153b301795b1420dbc843a364c7f8b).
- Correct test safe-stop version to 0; keep strict validator.
- QuotaEngine.policy_view reads trusted current time, signed policy, transactional counter and committed command state directly. Independent of UI one-second lease; read-only day/balance/decision, never reserves a second, never persists new quota or extends trust. NativeQuota.domain_state uses this path. Added portable regression for no extra debit, immediate LOCK/UNLOCK, expired proof.
- Convert DoH DNSRecord.pack bytearray into bytes before constructing Response.
- Keep both nslookup cases; use exact FQDN, no search suffix, TCP and bounded timeout, collect synthetic request/response trace. No system DNS edits or retries to other resolvers.
- [Linux 48740766973](https://github.com/techeback-ctrl/OpenGuard/actions/runs/48740766973), [Windows 48740767025](https://github.com/techeback-ctrl/OpenGuard/actions/runs/48740767025) running. Expected 452 Linux passing +16 skips and 256 selected Windows, 33 DNS focused. SCM first source green but revised source SCM not triggered by final test-only push; exact final-source rerun still required.

## Remaining acceptance

Formal AC-023/024/025, safety/privacy/architecture, physical Windows 10/11 and independent review OPEN. Need real per-account DNS attribution, local service port 53, configured approved resolver, browser and nslookup evidence, privacy-minimal blocked explanation with actual rule author, real NT6 access and safe dependencies, scoped firewall/DNS/DoH/DoT/IPv6/direct-IP/existing-session behavior and rollback. No production release or provider approval. No real emergency calls. Do not infer browsing duration from DNS. Current synthetic catalog tests cannot establish production filtering accuracy. No code on main or deployment.

## Second-round results and final native diagnostic correction

Source 37b3c27: Linux [48740766973](https://github.com/techeback-ctrl/OpenGuard/actions/runs/48740766973) SUCCESS, 452 passed, 16 skipped, 1 warning in 100.35s. Windows [48740767025](https://github.com/techeback-ctrl/OpenGuard/actions/runs/48740767025) focused 31 passed, 2 failed in 38.61s. All prior portable failures fixed in this run: actual WSS LOCK/UNLOCK + school NT6 fixture connectivity, DoH and direct-IP cooperative gates and independent TLS negative control passed. UDP 50/50 blocked, 0/20 educational false positive in .030s; TCP same counts in .639s. Only nslookup failed, trace empty for both high-port TCP queries. No proof of the exact Windows tool/transport root cause.

Final code [2e38112](https://github.com/techeback-ctrl/OpenGuard/commit/2e38112b41a6d5ff4d4502e4eb37544c53301f08) retains both native cases and adds local loopback-only PTR diagnostic response, never forwards reverse queries. Listener now permits port 53 exclusively for explicit GITHUB_ACTIONS=true/OGK_WINDOWS_LAB=1 on Windows, otherwise ephemeral; Windows exclusive socket bind, fail on conflict, no stopping other services or changing DNS configuration. Nslookup uses the standard port on 127.0.0.1 and exact FQDN. Require actual CNAME text AND observed matching synthetic query/NOERROR trace. Added portable fixed PTR positive and outside reverse negative test. No public names forwarded outside fixture, no live browser or real resolver claims.
- [Linux 48741122305](https://github.com/techeback-ctrl/OpenGuard/actions/runs/48741122305)
- [Windows 48741122294](https://github.com/techeback-ctrl/OpenGuard/actions/runs/48741122294)
- [SCM 48741122610](https://github.com/techeback-ctrl/OpenGuard/actions/runs/48741122610)

All launched on exact final code. Expected 453 Linux passes (+16 skips), 257 selected Windows, 34 focused DNS cases, 3 SCM. Final gate OPEN until completed receipts. No actual packet firewall or host DNS redirection, and no relaxation of scoped Lab or synthetic requirements.

### Final-code progress receipt

The final source 2e38112 Windows focused DNS step has been observed SUCCESS. Both retained nslookup cases and local PTR case are part of this gate. Exact counts and textual logs require the completed Windows job; no full Windows PASS claimed early.
- Run [48741122305](https://github.com/techeback-ctrl/OpenGuard/actions/runs/48741122305), job 149833352909: in_progress; Install pinned DNS Lab candidate=success; Isolated regression=in_progress
- Run [48741122294](https://github.com/techeback-ctrl/OpenGuard/actions/runs/48741122294), job 149833352185: in_progress; Install pinned DNS Lab candidate=success; Focused DNS UDP TCP, SafeSearch and network acceptance=success; Focused Safe Lock and owned application acceptance=success; Fast native quota command and stopwatch repro=in_progress; Focused WSS lifecycle regression (three repetitions)=pending; Focused synthetic quota regression=pending; Focused native session and quota UI acceptance=pending; Windows loopback regression=pending
- Run [48741122610](https://github.com/techeback-ctrl/OpenGuard/actions/runs/48741122610), job 149833352772: success; No broken requirements found.; 1 passed in 1.47s; 1 passed in 57.82s; 1 passed in 17.87s
Scoped source inspection: max Python file 203 lines, max function 32 lines in changed scope; static line/indentation inspection only, not whole-repo acceptance. Main unchanged 47a6b41d8b26de4d8ec6c261bc47eda95212da49. Final gate remains OPEN until all required exact-revision logs verified.

### Verified final DNS filtering regression

Source `2e38112b41a6d5ff4d4502e4eb37544c53301f08`, 2026-12-11 UTC+7.
- [Linux 48741122305](https://github.com/techeback-ctrl/OpenGuard/actions/runs/48741122305), job 149833352909: 453 passed, 16 platform/opt-in skips, 1 warning in 118.65s.
- [Windows 48741122294](https://github.com/techeback-ctrl/OpenGuard/actions/runs/48741122294), job 149833352185: 34 DNS focused passed in 31.42s. UDP blocked 50/50, education false positive 0/20 in .042s; TCP same in .654s. Both Windows nslookup CNAME checks succeeded on loopback port 53. Safe Lock/NT6 and independent TLS negative controls passed. Application focused 19, fast quota UI 1, WSS focused 6, native 7, quota 26, native UI 20 all passed. Selected full regression 257 passed in 1139.69s. No failures or errors.
- [SCM 48741122610](https://github.com/techeback-ctrl/OpenGuard/actions/runs/48741122610), job 149833352772: 1.47s + 57.82s + 17.87s, all three tests PASS.
- Existing stopwatch 20.015s/20.020s elapsed, both 20s measured. Synthetic command ACK+UI all under 5s in logged focused tests. No assertion of real Windows-wide enforcement.

Hosted DNS Lab increment PASS for this source only. Physical Windows 10/11, actual browser provider, curated real catalog, OS network configuration/attribution/enforcement, effective-state ACK and independent review remain open. Next Service integration has separate evidence.
