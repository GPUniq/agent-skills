---
name: gpuniq-cost-optimizer
description: "Estimates GPUniq LLM token costs, compares workload budgets and calculates break-even dedicated GPU hours. Use for spend analysis and optimization without changing billing or ordering compute."
license: MIT
---

# Cost comparison

Start with aggregate counts and the target quality and latency. Keep raw prompts, personal data and billing credentials out of the worksheet. Separate actual receipts, list-price projections and hypothetical savings.

For text models, fetch [public prices](https://api.gpuniq.com/v1/llm/models/catalog) without a key. Match each exact `slug` in `data.models`. Check availability and the pricing unit. Use the optional Python 3.10+ [calculator](scripts/compare.py) from this skill directory with a local catalog file. Replace MODEL_A and MODEL_B with verified IDs.

```sh
python3 scripts/compare.py catalog.json MODEL_A MODEL_B --input 2000 --output 300 --requests 1000 --gpu-hour 0.75
```

The example hourly rate is illustrative. Inputs are tokens **per request**. The baseline uses separate public input and output USD per million rates. `--cached` is a subset of input tokens and gives a conditional scenario only if a cached rate is published. Do not assume a hit or count a discount twice. Account for reasoning, context tiers, retries, tools and per-call fees separately when applicable. For media use the connector's matching estimate tool for the complete request. Do not treat token rates as image or video prices.

For a dedicated machine, use a matching `find_gpus` whole-machine price, disk included. Divide projected API spend by the hourly rate for the maximum break-even hours. Check realistic throughput, model quality, idle time, startup, operations and storage before making a recommendation. For example, 10,000 calls taking 2 seconds each at concurrency one need at least 5.56 hours plus startup. A cheaper hour need not mean a cheaper task.

Report the assumptions, range, data date, charge units, and a way to validate with a representative sample. In OpenAI-compatible chat receipts `usage.cost` is the recorded USD charge when present. Missing usage is unknown, never zero. No paid runs, limit changes or production routing changes during analysis.
