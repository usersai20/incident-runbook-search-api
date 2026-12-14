# Postgres connection pool

## Pool exhaustion

Compare active connections with the configured limit and inspect checkout wait time. Group long transactions by application to find callers holding connections.

## Lock waits

Use pg_blocking_pids to identify the blocking session. Record its transaction age and query fingerprint before contacting the owning service.
