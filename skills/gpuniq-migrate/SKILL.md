---
name: gpuniq-migrate
description: "Migrates existing OpenAI, Anthropic, OpenRouter or custom client integrations to GPUniq with a scoped provider switch, compatibility tests and rollback. Use for an existing codebase, not a new client or a live cutover without approval."
license: MIT
---

# API migration

1. Map callers to SDK versions, base URLs, endpoint paths, streaming, model aliases, structured output, external tools, embeddings and background jobs. Inspect names of environment variables, never their values. Identify browser calls that need a server boundary. For an audit request stop with the inventory and proposed diff.
2. Resolve each target from [the public GPUniq catalog](https://api.gpuniq.com/v1/llm/models/catalog). Verify `available`, `slug`, modality, limits and `supported_endpoints`. Compare [wire protocols](https://docs.gpuniq.com/llm/openai-compat). Separate unsupported features. Never silently substitute models, re-index vectors or translate tool calls into plain text.
3. For an authorized patch, keep the current path available behind an explicit provider selection. Pair each origin with its own server-side credential. Use `https://api.gpuniq.com/v1/openai` for OpenAI SDK calls or `https://api.gpuniq.com` for Anthropic Messages. Check the final path for missing or duplicate version segments. Keep the token in a secret store such as a scoped `GPUNIQ_API_KEY` variable. Never forward another provider's key or use an MCP access token.
4. Add offline fixtures for normal completions, fragmented streaming tool arguments, usage, cancellation, 401 and 429. Assert that an unset GPUniq secret fails closed and rollback restores the original endpoint and credential pair. Never automatically fail over a request that could already be billed.
5. For an approved canary use synthetic or explicitly cleared prompts and a bounded budget. Measure end-to-end latency, error rate, quality and cost per successful task against the same workload. Keep traffic switching, deployment and secret rotation separate from preparing the change.

Deliver the mapping, changed files, compatibility gaps, tests, remaining operator-owned secrets and one concrete rollback step. If an SDK reads a global base URL at import time, instantiate a separate scoped client instead.
