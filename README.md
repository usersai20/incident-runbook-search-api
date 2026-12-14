# Incident Runbook Search API

A FastAPI service that searches eight fictional incident runbooks and quotes the best matching section with a filename and heading. Runs locally without model credentials or an external database.

> Kafka consumer lag is rising after a deploy. What should I check first?

Compare partition assignments and rebalance counts before and after the deploy. If membership is stable, compare processing time per record against the previous release and check downstream latency.

Source · [kafka.md — Rising lag after a deploy](runbooks/kafka.md#rising-lag-after-a-deploy)

## Run locally

Use Python 3.11 or 3.12. From the repository root run

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m uvicorn app:app
```

In a second terminal, load all 16 sections and try both outcomes.

```sh
source .venv/bin/activate
python -c 'import httpx; from evaluate import seed; seed(httpx.Client(base_url="http://127.0.0.1:8000"))'
curl -s http://127.0.0.1:8000/ask -H 'Content-Type: application/json' \
  -d '{"question":"Kafka consumer lag is rising after a deploy. What should I check first?"}'
curl -s http://127.0.0.1:8000/ask -H 'Content-Type: application/json' \
  -d '{"question":"What is the Redis cache monthly cost?"}'
```

The second response says “I couldn’t find this in the runbooks.” Its citation list is empty even when Redis appears among the search candidates.

## API and retrieval

- `POST /documents` accepts `{"name":"host.md","markdown":"# Host\n## Disk pressure\nInspect usage."}`. Use a single title followed by unique level-two headings with nonempty bodies. Uploading the same name replaces all its sections. Invalid updates return 422 and preserve existing content.
- `POST /ask` accepts a JSON question. Each distinct matching term earns two points, plus one if it appears in the title or heading. The API ranks sections and returns up to three distinct filenames in `top_documents`.
- To quote the highest-ranked section, every non-stopword query term must match, with at least two distinct terms and one title or heading match. Only that section appears in `citations`.

This is an extractive baseline. Exact token matching can miss paraphrases and cannot prove that a passage answers a question. The index lives in one process and resets on restart. Keep this unauthenticated demo local and use a single worker.

## Reproduce the evaluation

```sh
python evaluate.py
python -m pytest -q
```

| Measure | Result |
| --- | ---: |
| Expected runbook among the first three distinct candidates | 16/16 |
| Correct filename and section cited | 16/16 |
| Unsupported questions declined without citations | 4/4 |

The [20 labeled questions](questions.csv) are a small regression set written alongside the runbooks. These figures describe that set only. Tests also compare each returned passage with the original Markdown and exercise empty indexes, weak matches and document replacement.
