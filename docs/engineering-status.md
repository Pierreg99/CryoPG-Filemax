# Engineering checkpoint / Entwicklungsstand

2026-12-15. Corrected remote: Pierreg99/CryoPG-Filemax. Public repository, authorized by user. Original main SHA: 25bb00126dd309f6580b2f6ad165f5a5b5c0d2f3; initial README only. Local independent Wave 05 source SHA c78b8ac29c50fd0cdfcb6e46db1a088150f3d1a7. Imported source on feature branch; no unrelated-history merge or force-push.

Local command: python3 scripts/test-reference.py. Observed 41 tests, 0 failures, Linux/Python 3.13, rerun before import. This is local evidence; remote CI must be checked separately. Historical offline logs and ZIP archive retained locally, not all transferred.

DE: Eingabevalidierung für Ganzzahllimits und Suchstrings ergänzt; ältere Referenz akzeptierte boolesche und gebrochene Werte, die die Linux-Ergebnisbegrenzung umgehen konnten. Kein Schreibzugriff auf explorierte Dateien implementiert. Unabhängige Sicherheitsprüfung steht aus.

EN: Input limits require exact integers and nonempty string search queries. The path-based adapter has TOCTOU races. Linux descriptor-relative traversal does not guarantee mount, hard-link, or relocation confinement. Single-owner lifecycle only. Rust candidate lacks complete Unicode and metadata parity; not a sandbox. Rust compiler was unavailable locally. No native build/test claims. No external paid API calls authorized.

Production gate 004 requires independent threat-model review. A CI workflow can collect build and test evidence without claiming production acceptance. Never skip a hard prerequisite, disable a failed gate, or claim a pending CI result is a pass. Review only one bounded wave at a time; stop on unresolved security or budget blockers.
