---
name: gpuniq-find-gpu
description: "Finds and compares GPUniq cloud GPUs by workload, budget, GPU count, country, VRAM and estimated duration. Use for availability or a quote only. This skill never orders or changes a rental."
license: MIT
---

# Find a GPU

## Choose the search

For market trends without sign-in use the public [price MCP](https://api.gpuniq.com/mcp). Inspect its advertised tools for market overview, rental options or GPU history. Keep market-level data separate from a purchasable machine and account quote. With no connection, direct the user to [MCP setup](https://gpuniq.com/mcp). Never request credentials in chat.

For actual offers use the account server at `https://api.gpuniq.com/mcp/account`. Call `list_gpu_templates` to choose among `pytorch`, `comfyui`, `vllm` and `ubuntu-vm` and inspect supported options. Resolve model size, simultaneous jobs, memory per device, disk, region, GPU count and hours when they matter. Keep hard requirements distinct from preferences.

## Compare like for like

1. Use `find_gpus` with `template` and relevant filters. A two-hour training search could use `{"template":"pytorch","gpu_count":1,"min_vram_gb_per_gpu":24,"disk_gb":80,"hours":2}`. Use two uppercase letters for `country`. Keep `gpu_id` as a string even when all characters are digits.
2. Report GPU model and count, VRAM **per device**, country, disk, hourly rate for the **whole machine** and expected cost for the requested period. Do not multiply the rate by GPU count. Check that the job supports sharding before combining cards. For training include data staging, checkpointing and export time.
3. For an exact quote use `price_gpu_rental` with the selected `gpu_id`, template options, disk and hours. Use its `total_usd` and `valid_minutes`. It can require rental permission and an SSH public key even though it starts nothing. Without permission, label rate × time as an estimate.
4. Recommend the cheapest fit and a meaningful alternative. Give the search time. When no offer matches, identify the binding constraint and propose one relaxation without silently violating the brief. If asked to rent, switch to an explicit quote-and-approval workflow such as `gpuniq-rent-gpu`.

Example: two 16 GB devices cannot run an unsharded workload needing 24 GB on one device. A machine listed at $0.62/h for two cards costs roughly $1.24 for two hours, regardless of card count. These numbers illustrate the arithmetic only.
