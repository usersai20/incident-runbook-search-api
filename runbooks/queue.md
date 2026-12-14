# Worker queue

## Rising backlog

Compare arrival and completion rates with the age of the oldest job. If arrivals are stable, inspect worker concurrency and downstream latency.

## Dead letter spike

Group rejected jobs by exception and schema version. Validate one redacted sample against the current parser before considering replay.
