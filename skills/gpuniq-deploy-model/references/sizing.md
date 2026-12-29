# vLLM memory worksheet

Read the exact model revision's configuration. File sizes are better than a model name. Distinguish decimal GB from GiB (2³⁰ bytes). Use these estimates for screening offers only.

- Approximate weight bytes from parameter count × bytes per parameter. BF16 and FP16 take 2, INT8 about 1, and 4-bit about 0.5 before scales, metadata and unquantized layers. Verify that the runtime supports the actual format.
- For a conventional transformer with grouped-query attention, a first KV estimate is `2 × layers × KV heads × head dimension × bytes per cache element × active tokens`. Active tokens cover input and output across concurrent requests. Use KV heads rather than query heads. For sliding windows, latent attention, hybrid caches or offload use the runtime's own sizing.
- Reserve additional memory for runtime allocations, activations, CUDA graphs and fragmentation. Start with the headroom suggested by the template and add measured cache/runtime needs. Do not assume a memory sum across cards is usable.
- Example for an illustrative dense 8B model in BF16 with 32 layers, 8 KV heads of width 128, two-byte cache and two 8192-token sequences. Weights occupy about 14.90 GiB. Cache requires 2 GiB before overhead. The sum of 16.90 GiB is a lower bound. Check disk independently, allowing at least the template's base storage plus actual downloads and staging space.

If capacity is tight, propose fewer concurrent sequences, shorter context or a verified quantized checkpoint. Recalculate before changing a requirement or placing an order.
