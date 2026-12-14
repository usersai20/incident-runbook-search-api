# Kubernetes pod restarts

## OOMKilled

Compare peak container memory with its limit. Check the previous container logs for a growing batch size or heap pressure.

## CrashLoopBackOff

Read the previous exit code and startup logs. Compare mounted configuration names with the last healthy revision and inspect probe events.
