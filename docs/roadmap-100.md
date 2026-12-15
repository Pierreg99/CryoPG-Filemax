# 100 production gates / 100 Produktionsphasen

Reference gates do not establish production readiness. See phases.json for dependencies and evidence.

| Phase | Work | Acceptance | Gate |
|---|---|---|---|
| 001 | Inventory repository and pin source SHA | Remote tree and SHA recorded | PASS |
| 002 | Replay Python reference regression | All original tests pass | PASS |
| 003 | Define contract version and compatibility policy | Versioned reference profile and compatibility policy locally reviewed; shared fixture tests pass; production parity excluded | PASS |
| 004 | Document threat model | Independent review of trust boundaries | BLOCKED |
| 005 | Set up reproducible Rust toolchain | Pinned rustc and cargo versions execute | BLOCKED |
| 006 | Build Rust core offline | cargo build --locked --offline succeeds | BLOCKED |
| 007 | Run Rust regression | cargo test --locked succeeds | BLOCKED |
| 008 | Set up CI matrix | Windows Linux macOS jobs run | NOT_RUN |
| 009 | Define baseline performance fixtures | Repeatable fixture and metrics captured | NOT_RUN |
| 010 | Foundation acceptance | All preceding gates accepted | NOT_RUN |
| 011 | Root-relative navigation | Negative traversal tests on each host | NOT_RUN |
| 012 | Metadata contract | Timestamp and size parity tests | NOT_RUN |
| 013 | Unicode matching | Shared Unicode fixture parity | NOT_RUN |
| 014 | Bounded search | Limit and cancellation tests | NOT_RUN |
| 015 | Virtual filesystem interface | Provider conformance tests | NOT_RUN |
| 016 | Streaming copy | Byte equality and failure cleanup | NOT_RUN |
| 017 | Move and rename | Cross-volume and collision tests | NOT_RUN |
| 018 | Deletion and trash | Explicit confirmation and restoration tests | NOT_RUN |
| 019 | Undo journal | Crash recovery tests | NOT_RUN |
| 020 | File Core acceptance | Full cross-platform core regression | NOT_RUN |
| 021 | Linux descriptor reference adapter | Local Linux symlink replacement and FD tests; production integration is 022 and 062 | PASS |
| 022 | Linux native Rust integration | Native Rust adapter test suite | NOT_RUN |
| 023 | Windows reparse-point adapter | Junction and reparse-point negative tests | NOT_RUN |
| 024 | macOS security-scoped access | Native sandbox integration tests | NOT_RUN |
| 025 | Android SAF adapter | Emulator document tree permissions | NOT_RUN |
| 026 | Android physical devices | Physical device functional tests | NOT_RUN |
| 027 | iOS document access | Simulator and device authorization tests | NOT_RUN |
| 028 | Web File System Access | Supported browser permission tests | NOT_RUN |
| 029 | BSD and ARM64 adapters | Native target builds and smoke tests | NOT_RUN |
| 030 | Adapter acceptance | Platform-specific limits published | NOT_RUN |
| 031 | Design tokens | Contrast and theme checks | NOT_RUN |
| 032 | Explorer shell | Native window and navigation smoke tests | NOT_RUN |
| 033 | Multi-panel layout | Independent panel state tests | NOT_RUN |
| 034 | Tabs and history | Session recovery tests | NOT_RUN |
| 035 | Tree and breadcrumbs | Keyboard navigation tests | NOT_RUN |
| 036 | Inspector | Metadata rendering tests | NOT_RUN |
| 037 | Drag and drop | Native interaction tests | NOT_RUN |
| 038 | Accessibility | Screen reader and keyboard verification | NOT_RUN |
| 039 | Settings persistence | Migration and reset tests | NOT_RUN |
| 040 | Studio acceptance | End-to-end navigation suite | NOT_RUN |
| 041 | Search index | Incremental index correctness | NOT_RUN |
| 042 | Full-text search | Query and Unicode fixtures | NOT_RUN |
| 043 | Regex search | Resource limit and timeout tests | NOT_RUN |
| 044 | Image preview | Malformed image tests | NOT_RUN |
| 045 | PDF and document preview | Isolated parser and fixture tests | NOT_RUN |
| 046 | Media preview | Supported codec and limit tests | NOT_RUN |
| 047 | ZIP support | Traversal and bomb rejection tests | NOT_RUN |
| 048 | TAR and GZIP support | Link and expansion limit tests | NOT_RUN |
| 049 | 7z and RAR reader | Native codec fixture tests | NOT_RUN |
| 050 | Preview acceptance | Parser isolation and regression | NOT_RUN |
| 051 | SFTP adapter | Host-key and transfer tests | NOT_RUN |
| 052 | SMB adapter | Authenticated integration tests | NOT_RUN |
| 053 | WebDAV adapter | TLS and conflict tests | NOT_RUN |
| 054 | NFS adapter | Mount authorization checks | NOT_RUN |
| 055 | FTP adapter | Explicit insecure-mode policy and test | NOT_RUN |
| 056 | Google Drive adapter | Authorized test account integration | NOT_RUN |
| 057 | OneDrive and Dropbox adapters | Authorized test accounts integration | NOT_RUN |
| 058 | S3 adapter | Scoped credentials and mock/live checks | NOT_RUN |
| 059 | Sync journal | Conflict and crash recovery tests | NOT_RUN |
| 060 | Network acceptance | Real authorized endpoint tests | NOT_RUN |
| 061 | Permission policy | Deny-by-default contract tests | NOT_RUN |
| 062 | Race-resistant traversal | Native race and mount boundary tests | NOT_RUN |
| 063 | Secrets storage | OS keychain integration | NOT_RUN |
| 064 | Encryption | Known-answer and tamper tests | NOT_RUN |
| 065 | Integrity hashing | Known-answer streaming tests | NOT_RUN |
| 066 | Backup snapshots | Version and restore tests | NOT_RUN |
| 067 | Resource isolation | Process and filesystem resource probes | NOT_RUN |
| 068 | Audit log | Redaction and tamper detection tests | NOT_RUN |
| 069 | Supply-chain security | Dependency lock SBOM and audit | NOT_RUN |
| 070 | Security acceptance | Independent threat-model review | NOT_RUN |
| 071 | Local semantic index | Offline fixture relevance tests | NOT_RUN |
| 072 | Duplicate detection | Hash and collision fixtures | NOT_RUN |
| 073 | Classification | Reproducible labeled dataset | NOT_RUN |
| 074 | Assistant proposals | No mutation without approval tests | NOT_RUN |
| 075 | Automation rules | Deterministic dry-run tests | NOT_RUN |
| 076 | Workflow builder | Validation and cycle rejection tests | NOT_RUN |
| 077 | Batch operations | Bounded execution and rollback tests | NOT_RUN |
| 078 | Provider gateway | Opt-in spend and privacy tests | NOT_RUN |
| 079 | Agent permissions | Least-privilege negative tests | NOT_RUN |
| 080 | Automation acceptance | Budget and permission gates | NOT_RUN |
| 081 | Versioned SDK | Compatibility contract tests | NOT_RUN |
| 082 | Plugin manifest | Schema and validation tests | NOT_RUN |
| 083 | Plugin capability policy | Unapproved permission rejection | NOT_RUN |
| 084 | Plugin runtime isolation | Native sandbox escape negative tests | NOT_RUN |
| 085 | Rust SDK packaging | Install and sample build | NOT_RUN |
| 086 | TypeScript SDK | Package install and contract tests | NOT_RUN |
| 087 | Mobile SDK | Android and iOS sample tests | NOT_RUN |
| 088 | Registry | Signed manifest and revocation tests | NOT_RUN |
| 089 | Marketplace UI | Consent and verification tests | NOT_RUN |
| 090 | Plugin acceptance | Independent integration review | NOT_RUN |
| 091 | Windows packages | Install upgrade uninstall tests | NOT_RUN |
| 092 | Linux packages | Target distribution install tests | NOT_RUN |
| 093 | macOS package | Signed native install test | NOT_RUN |
| 094 | Android APK/AAB | Emulator and physical install | NOT_RUN |
| 095 | iOS distribution | Authorized signing and install | NOT_RUN |
| 096 | Web PWA and server image | Browser and container smoke tests | NOT_RUN |
| 097 | Update and rollback | Signature and downgrade tests | NOT_RUN |
| 098 | DE/EN masterclass | Examples and links verified | NOT_RUN |
| 099 | Release security and SBOM | Independent release review | NOT_RUN |
| 100 | Final production acceptance | All required platform gates passed | NOT_RUN |
