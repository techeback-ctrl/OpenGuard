# Final product acceptance — T086/T087

Owner direction: consolidate client-only checks at final product acceptance while continuing independent implementation. This is not a release approval.

- [ ] Authorized disposable Windows 10/11 x64 client VM, snapshot, synthetic accounts/data and independent administrator recovery.
- [ ] Trusted visible Status UI, separate Child Dashboard, standard-user session binding, fail-safe and normal uninstall.
- [ ] Real scoped app/network enforcement, DNS adapter configuration rollback, owned firewall/browser policy restoration; DNS worker exception to SCM recovery; no changes to unrelated users/services/settings.
- [ ] NT6 school and synthetic emergency dependencies, server HTTPS/WSS, IPv6/DoH/DoT/direct-IP and existing connections in consented scope; never call real emergency services.
- [ ] Actual provider SafeSearch where permitted, no adult content, no HTTPS decryption; distinguish synthetic catalog and production coverage.
- [ ] Native quota timing, offline/reconnect/revoke, policy expiry and effective-state command ACK, policy propagation <=60s and online command <5s.
- [ ] Parent/child end-to-end UI, auth/session/ownership, requests, activity generation, privacy inventory/retention, audit and responsive layout.
- [ ] Full regression, dependency/residual risk review, independent human review, Spec Kit analyze and final evidence; no release until all MUST gates pass.

Hosted Windows Server 2022 is not client acceptance. Existing source 03d6cd0 proves socket rollback and service-process recovery with active DNS, not modified adapter rollback or isolated worker exception recovery. See network-safety-closure/README.md.
