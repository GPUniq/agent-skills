---
name: gpuniq-deploy-model
description: "Deploys a public Hugging Face model on GPUniq using the vLLM rental template. Use for dedicated inference, sizing and serving readiness. For a hosted per-token API use gpuniq-llm."
license: MIT
---

# Serve a model

Confirm the model is public, compatible with the template and suitable for the intended use. The template accepts a plain `organization/model` ID. Never pass a URL, shell syntax, private token, custom image, arbitrary flags or environment variables. If a gated artifact is essential, explain why this template is unsuitable.

1. Read the model card and actual weight sizes for the intended precision. Use [the memory worksheet](references/sizing.md) when context, quantization or concurrency matters. Reserve disk for the runtime, weights and temporary files. Follow `list_gpu_templates` notes. The catalog cannot guarantee a model will load.
2. Search with `template: "vllm"`, `model`, `context_length`, `disk_gb`, hours and the required memory per device. Prefer one fitting GPU unless sharding is documented for the template. Preserve these options at quote time. For a cost-only request, stop with the plan.
3. After an approved launch, confirm the rental is running and wait separately for the model service. A present `openai_api` field identifies the rental-specific API. Direct the user to the secure rental view for credentials. Do not echo the key or send it to the shared GPUniq gateway. If a URL is plain HTTP, establish a verified secure path before sending credentials or prompts.
4. With authorized access, verify readiness by listing served models via the protected endpoint, then use an approved tiny request if needed. If loading fails, inspect sanitized errors for disk space, architecture support and KV-cache exhaustion. Report time left and charges. Never start a second machine as an automatic fallback.

## Rental boundary

Use the account MCP at `https://api.gpuniq.com/mcp/account` ([setup](https://gpuniq.com/mcp)). If an earlier order is pending or uncertain, reconcile it first via `list_gpu_rentals` and `get_gpu_rental`. Check [the dashboard](https://gpuniq.com/rented) for orders from other apps. Do not book a replacement while the earlier outcome is unknown. Discovery and cost comparisons never authorize an order. For an explicit launch, use `list_gpu_templates` and `find_gpus`, then `price_gpu_rental` with the same template, options and disk, the string `gpu_id` and whole `hours`. A quote requires rental permission and an SSH public key on the account. Keep private keys out of chat.

Show the machine, location, configuration, hours, USD total, balance and daily allowance check. Setup time counts and files are deleted at the end. Wait for agreement on this quote. Only then call `rent_gpu` with its `quote_id` and exact `total_usd` as `max_cost_usd`. Requote expired or changed offers. Reconcile timeouts with `list_gpu_rentals` and the same quote, never a fresh order. Use `get_gpu_rental` for status and end time. Keep credentials and tokenized links out of transcripts. Require separate confirmation before extending or deleting a rental.
