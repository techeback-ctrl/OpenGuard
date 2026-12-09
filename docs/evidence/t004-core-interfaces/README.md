# T004 — Core interfaces, initial increment

Baseline d4382503350b1df3f4977b4eb91470c9b2628b1c. Pure Python observation and bounded exchange ports; no new dependency, schema, wire protocol, enforcement or deployment.

Local isolated staging, not full repository: python -m pytest -q --tb=short: RED control 3 failures (idle, elapsed time, offline). After correcting fake behavior and defining protocols, python -m pytest -q --strict-markers --strict-config: 3 passed in 0.04s. Tested blobs: interfaces 1de9ffde30c895ca82ff5fe26f6d297b07ed702f; conftest a399c427c99f92a06acd04edec988664d6bcdfa4; tests 473d13ef1c7e670ba2ff9a219e98c3e432c2472b. This is mock behavior evidence only. Full regression NOT RUN.

Threat boundary review (initial, not independent): OS observation only, no privileged actions; visibility loss must be handled by later safety logic. UTC is not trusted time; monotonic differences only within lifetime, reboot handling deferred. Transport bytes are opaque, not an arbitrary remote command API; concrete adapters must enforce TLS, identity, scope, bounded payloads and privacy. Fake transport does not exercise TLS or sockets. Session/foreground observations, WSS lifecycle and native adapters remain to be designed in affected scope. No primary AC PASS, no gate waiver. T004 remains open; full regression and independent review pending. Existing T001–T003 blockers unchanged.
