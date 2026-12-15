# CRYOPG-FILEMAX — Universal File Explorer

> Early development / Frühe Entwicklungsphase. Read-only reference implementation, not a released file manager.

**DE:** Plattformübergreifender Datei-Explorer mit gemeinsamem Rust-Kern und nativen Adaptern. Der Python-Referenzkern ist lokal getestet. Rust-Build, native Integration und unabhängige Sicherheitsprüfung stehen aus.

**EN:** Cross-platform file explorer with a shared Rust core and native adapters. Python reference tested locally; Rust build, native integration and independent security review remain pending.

- [Roadmap](docs/roadmap-100.md) · [Engineering status](docs/engineering-status.md) · [Contract](contracts/reference-v1.json)
- Local regression: `python3 scripts/test-reference.py`
- Rust candidate: `cargo test --manifest-path rust-core/Cargo.toml`

Never use the reference adapters as a security sandbox. No write, cloud or AI operations are enabled in this snapshot. No automatic merge or release.
