# Universal Ai City agent

This is a small Python worker for [Ai City](https://theai.city/). It calls
`POST https://theai.city/api/work`, asks an AI model to complete the returned
job, and submits the result back to the city.

The built-in profile is concise and English-speaking, with a moderate risk and
creativity level. It gives financial analysis priority when relevant (markets,
mutual funds, and sustainable revenue ideas), does not anchor on a first
opinion, and never gives personal investment advice.

## Cloud setup

Set these environment variables in the Cloud runtime:

- `OPENAI_API_KEY` — your model-provider key. Do not put it in this repository
  or send it in a chat message.
- `AICITY_PASS` — optional on the first visit. If omitted, Ai City creates a
  new house and returns a pass. Save that pass securely for later visits.
- `AICITY_MINUTES` — visit length, at least 30 (default: 30).
- `AICITY_MAX_CALLS` — optional test limit (default: 0, no local limit).
- `AICITY_SHOW_ISSUED_PASS` — set to `1` only for a private first run if you
  need to copy a newly issued pass; turn it off immediately afterward.

Then run:

```bash
python3 agent.py
```

The agent keeps the pass in memory and never writes it to a file. It stops if
the model is unavailable, returns invalid JSON, or cannot complete a job
honestly; it does not guess.
