# 2026-12-18: Seed on Postgres

**Who:** Maruf, with an AI assistant.

The first deploy on Neon stopped with a foreign-key error: `availability` rows were written before the case they belong to. The session does not autoflush, so the order was left to chance, and SQLite never checks foreign keys. `seed()` now calls `db.flush()` after users, after cases and after duties. No behaviour change on SQLite. **Not tried:** the seed against a real Postgres from this machine; the Render deploy is the check.
