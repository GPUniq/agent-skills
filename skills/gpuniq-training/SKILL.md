---
name: gpuniq-training
description: "Plans GPUniq PyTorch rentals for training, fine-tuning, LoRA and resumable experiments. Use for training resource estimates, an authorized run or checkpoint recovery. For serving use gpuniq-deploy-model."
license: MIT
---

# Training on GPUs

Read the repository's training entry point, model architecture, dataset size, rights, privacy constraints, sequence length or image resolution, precision, optimizer and target steps. Separate full fine-tuning from adapters. Count trainable weights, frozen weights, gradients, optimizer states, peak activations and temporary buffers. Give a range with explicit assumptions when a profiler trace is unavailable.

1. Prefer one device for a baseline that fits. Multiple GPUs require explicit distributed training support. Include dataset, model cache, several checkpoints and temporary exports in disk sizing. Select `template: "pytorch"`. Check runtime and driver requirements before pricing.
2. Use measured seconds per step or examples per second from a comparable job. Estimate steps × seconds plus provisioning, downloads, evaluation and checkpoint transfer. Set a stop time before the lease ends. Do not multiply throughput by GPU count without evidence.
3. A rental is not permission to copy private data or run arbitrary training code. Confirm the target and data transfer scope, inspect dependencies, pin inputs and keep credentials out of notebooks and command history. Prefer a small authorized smoke run that verifies data shapes, loss and memory.
4. Save the exact config, seed, data version, training step, optimizer and scheduler state. Prove a checkpoint can resume before scaling. Monitor loss, throughput, VRAM and time left. Stop the training process on divergence or impending expiry and export the latest good state. Deleting the rental is a separate decision.
5. Return the run record with validation metrics, actual elapsed cost, checkpoint location and what remains untested. Never describe a plan or placeholder as a trained model.

## Rental boundary

Use the account MCP at `https://api.gpuniq.com/mcp/account` ([setup](https://gpuniq.com/mcp)). If an earlier order is pending or uncertain, reconcile it first via `list_gpu_rentals` and `get_gpu_rental`. Check [the dashboard](https://gpuniq.com/rented) for orders from other apps. Do not book a replacement while the earlier outcome is unknown. Discovery and cost comparisons never authorize an order. For an explicit launch, use `list_gpu_templates` and `find_gpus`, then `price_gpu_rental` with the same template, options and disk, the string `gpu_id` and whole `hours`. A quote requires rental permission and an SSH public key on the account. Keep private keys out of chat.

Show the machine, location, configuration, hours, USD total, balance and daily allowance check. Setup time counts and files are deleted at the end. Wait for agreement on this quote. Only then call `rent_gpu` with its `quote_id` and exact `total_usd` as `max_cost_usd`. Requote expired or changed offers. Reconcile timeouts with `list_gpu_rentals` and the same quote, never a fresh order. Use `get_gpu_rental` for status and end time. Keep credentials and tokenized links out of transcripts. Require separate confirmation before extending or deleting a rental.
