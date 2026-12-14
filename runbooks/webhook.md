# Webhook delivery

## Duplicate events

Match event IDs across attempts and compare acknowledgement latency with the retry deadline. Verify that the receiver deduplicates by event ID.

## Signature mismatch

Compare the raw payload bytes at the sender and receiver. Check timestamp skew and signing key versions without logging secrets.
