# Kafka consumer lag

## Rising lag after a deploy

Compare partition assignments and rebalance counts before and after the deploy. If membership is stable, compare processing time per record against the previous release and check downstream latency.

## Single partition backlog

Compare input rates across partitions. If one partition receives most records, sample key frequencies for skew. If rates are balanced, inspect the assigned worker for repeated failures at one offset.
