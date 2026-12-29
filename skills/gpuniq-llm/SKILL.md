---
name: gpuniq-llm
description: "Integrates the hosted GPUniq LLM API in application code via OpenAI-compatible chat, Responses, embeddings, rerank or Anthropic Messages. Use for client configuration, streaming or diagnostics. For an existing provider migration use gpuniq-migrate."
license: MIT
---

# LLM API

## Integrate at the client boundary

Inspect the project's SDK, version, runtime and existing secret-loading conventions. Use [the compatibility guide](https://docs.gpuniq.com/llm/openai-compat) and the [public catalog](https://api.gpuniq.com/v1/llm/models/catalog). Check `data.models` for an available `slug`, matching `media_kind` and support for the exact endpoint. Text inference needs its own GPUniq API key. MCP OAuth covers the account connector only.

| Client | Base URL | Resulting path |
| --- | --- | --- |
| OpenAI SDK | `https://api.gpuniq.com/v1/openai` | `/v1/openai/chat/completions` or `/v1/openai/responses` |
| Anthropic SDK | `https://api.gpuniq.com` | `/v1/messages` |
| Embeddings or rerank | `https://api.gpuniq.com/v1/openai` | `/v1/openai/embeddings` or `/v1/openai/rerank` |

Keep keys in a server-side secret store or process environment. Never paste secrets into chat, frontend bundles, URLs, tests, logs or version control. Do not change global provider variables, reuse another provider's credentials or send keys to a user-supplied proxy. Do not retrieve a key to demonstrate setup. A code change with a sample variable name needs no live key.

For Python or Node client examples and streaming checks see [client recipes](references/clients.md). Scope the change to the requested integration. Preserve explicit timeouts, streaming semantics, tool call IDs and error handling. Use local mocks asserting method, path, model and response parsing, including errors. Run a small real request only with approval for cost and data transfer. Do not retry a possibly billed completion on an ambiguous disconnect.

Report changed files, the variable names still needed, selected model and test status. Distinguish an offline pass from a working authenticated response. On 401 check the credential source locally, on 400 check request shape and model, on 429 respect the retry window and budget. Keep error bodies containing private input out of reports.
