# CI evidence collection

Initial import verified by comparing all 12 source/test/contract Git blob hashes with the local Wave 05 checkpoint. Local reference regression: 41 passed, no failures. Commit 5a01c0d61349cc454699f25ffce464a8097154f4 contains the imported test suite. Historical logs remain local.

Foundation CI uses ordinary hosted Linux, Windows and macOS runners, with read-only permissions and one concurrent runner per job matrix. Python regression must succeed before the Rust candidate matrix. Rust 1.85.1 is an explicitly selected baseline, not a claim of latest Rust. Cargo.lock is prepared for the dependency-free crate and must be validated by actual Cargo execution. Actions currently use major-version tags; immutable action SHA pinning remains an explicit supply-chain task.

CI is an evidence-collection prerequisite, not a substitute for independent security review. No automatic release or merge. Pending results must not be reported as passed. Windows/macOS may skip Linux-only tests; report pass and skip counts separately.
