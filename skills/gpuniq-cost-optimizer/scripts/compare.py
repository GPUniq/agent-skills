"""Estimate flat-rate text costs from a saved public GPUniq catalog, offline."""
import argparse
import json
from decimal import Decimal, InvalidOperation
from pathlib import Path


def rate(value):
    if isinstance(value, bool):
        raise ValueError("Invalid USD rate")
    try:
        amount = Decimal(str(value))
    except InvalidOperation as error:
        raise ValueError("Expected a numeric USD rate") from error
    if not amount.is_finite() or amount < 0:
        raise ValueError("Expected a finite nonnegative USD rate")
    return amount


def estimate(catalog, slugs, inputs, outputs, requests=1, cached=0, gpu_hour=None):
    if not slugs or requests < 1 or outputs < 0 or not 0 <= cached <= inputs:
        raise ValueError("Use positive request counts and nonnegative tokens, cached <= input")
    hourly = None if gpu_hour is None else rate(gpu_hour)
    if hourly == 0:
        raise ValueError("GPU hourly price must be positive")

    models = catalog["data"]["models"]
    rows = []
    for slug in slugs:
        matches = [m for m in models if m["slug"] == slug]
        if len(matches) != 1 or not matches[0]["available"] or matches[0]["media_kind"] != "text":
            raise ValueError(f"Expected a unique, available text model: {slug!r}")
        model = matches[0]
        caps = model.get("capabilities") or {}
        if caps.get("context_tokens") and inputs + outputs > caps["context_tokens"]:
            raise ValueError(f"Workload exceeds context: {slug!r}")
        if caps.get("max_output_tokens") and outputs > caps["max_output_tokens"]:
            raise ValueError(f"Workload exceeds output cap: {slug!r}")

        prompt = rate(model["retail_input_usd_per_mtok"])
        reply = rate(model["retail_output_usd_per_mtok"])
        scale = Decimal(requests) / 1_000_000
        total = (inputs * prompt + outputs * reply) * scale
        row = {"model": slug, "baseline_usd": str(total)}
        if cached:
            hit = model.get("retail_cached_input_usd_per_mtok")
            row["if_cache_hits_usd"] = (
                None if hit is None else str(total + cached * (rate(hit) - prompt) * scale)
            )
        if hourly is not None:
            row["baseline_break_even_gpu_hours"] = str(total / hourly)
        rows.append(row)
    return rows


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("catalog", type=Path)
    parser.add_argument("models", nargs="+")
    parser.add_argument("--input", type=int, required=True, help="Input tokens per request")
    parser.add_argument("--output", type=int, required=True, help="Output tokens per request")
    parser.add_argument("--requests", type=int, default=1)
    parser.add_argument("--cached", type=int, default=0, help="Of the input, tokens served from cache")
    parser.add_argument("--gpu-hour", help="USD per machine hour")
    args = parser.parse_args()
    try:
        catalog = json.loads(args.catalog.read_text(encoding="utf-8"), parse_float=Decimal)
        rows = estimate(catalog, args.models, args.input, args.output, args.requests,
                        args.cached, args.gpu_hour)
    except (ValueError, KeyError, TypeError, OSError, ArithmeticError) as error:
        parser.error(str(error))
    print(json.dumps({"basis": "Public flat token rates only, before account adjustments",
                      "requests": args.requests, "estimates": rows}, indent=2))


if __name__ == "__main__":
    main()
