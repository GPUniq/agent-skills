# GPUniq Agent Skills

Generate images and videos, find a cloud GPU for a workload, or bring a model into your app. This repository contains 18 skills for coding assistants and a remote MCP connector for [GPUniq](https://gpuniq.com). No GPUniq CLI is required.

**[Copy the setup prompt](https://gpuniq.com/mcp)** · [Русский](https://gpuniq.com/ru/mcp) · [Deutsch](https://gpuniq.com/de/mcp) · [API docs](https://docs.gpuniq.com/llm) · [Privacy](https://gpuniq.com/legal/privacy-policy)

## Install

Choose one route. If you already have the GPUniq account connector, keep it and use the skills-only command. If the name is taken by another server, choose a distinct name. Keep the public price server separate.

### Skills CLI

From a trusted directory with Git, Node.js 22.20+ and npm, choose the skills, assistant and installation scope interactively.

```sh
npx skills add GPUniq/agent-skills
```

For all skills in the current user's Codex profile, use the tested CLI and release below. Substitute `claude-code` or `cursor` for `codex` as needed. Check for local edits to existing GPUniq skills before using unattended mode. Codex and Cursor can share the user skills directory.

```sh
npx -y skills@1.13.1 add GPUniq/agent-skills@v1.0.0 -g -a codex -s '*' -y --no-telemetry
```

This installs the skills. For account tools, add the server once in your assistant.

**Claude Code**

```sh
claude mcp add --transport http --scope user gpuniq-account https://api.gpuniq.com/mcp/account
claude mcp login gpuniq-account
```

**Codex** with remote MCP support

```sh
codex mcp add gpuniq-account --url https://api.gpuniq.com/mcp/account
```

Complete the browser sign-in when prompted. If still signed out, run `codex mcp login gpuniq-account`.

**Cursor** — merge this entry into `mcpServers` in `~/.cursor/mcp.json`, keeping your other entries, then connect from MCP settings.

```json
{
  "mcpServers": {
    "gpuniq-account": { "url": "https://api.gpuniq.com/mcp/account" }
  }
}
```

### Native plugins

For clients with plugin support these commands install the skills **and** the account MCP together. Skip them if you used the preceding route.

| Client | Add marketplace | Install plugin |
| --- | --- | --- |
| Claude Code | `claude plugin marketplace add GPUniq/agent-skills` | `claude plugin install gpuniq@gpuniq` |
| Codex | `codex plugin marketplace add GPUniq/agent-skills` | `codex plugin add gpuniq@gpuniq` |

Restart the assistant if necessary. Open its MCP settings to sign in. Browser-only Claude and ChatGPT users can follow [the custom connector steps](https://gpuniq.com/mcp) where supported. The connector provides account tools. A web chat cannot run this local installer on your computer.

### Verify without spending

Approve access in your browser and choose your daily spending limit. GPU rentals require a separate permission. Leave it off unless needed. Start a fresh session and ask:

> Check my GPUniq balance, list available image models and GPU templates, and confirm which GPUniq skills you see. Do not start a job or rent anything.

Images, videos and rentals use your balance. Review the exact price before approving work. Rental time includes startup and downloads. Files are deleted when a rental ends. Save outputs before stopping. For public GPU prices only, use `https://api.gpuniq.com/mcp` instead, with no login.

Hosted text inference uses a [separate server-side API key](https://docs.gpuniq.com/llm/openai-compat). A rental serving a model has its own access credentials. Never paste passwords, keys, signed URLs or OAuth codes into a setup prompt.

## Try a workflow

| Creative skill | Try asking |
| --- | --- |
| [Generate](skills/gpuniq-generate) | Quote a slow push-in on this coffee still, then wait. |
| [Product photography](skills/gpuniq-product-photoshoot) | Plan studio, detail and lifestyle shots of this backpack. |
| [Marketplace cards](skills/gpuniq-marketplace-cards) | Turn this spec sheet into an accurate listing image set. |
| [Thumbnails](skills/gpuniq-youtube-thumbnail) | Give me two covers that test the crop without changing the claim. |
| [Brand kit](skills/gpuniq-brandkit) | Export accessible colors and a small style guide for our shop. |
| [Faceless video](skills/gpuniq-faceless-video) | Assemble these clips with my narration and make SRT captions. |
| [Short ads](skills/gpuniq-ugc-ads) | Plan two hooks for the same 15-second product demo. |
| [Character consistency](skills/gpuniq-character) | Keep this original mascot consistent across three scenes. |
| [Website visuals](skills/gpuniq-web-assets) | Fit the campaign art to mobile and desktop without losing the subject. |

| Compute skill | Try asking |
| --- | --- |
| [Find a GPU](skills/gpuniq-find-gpu) | Compare two-hour PyTorch offers with 24 GB per card. |
| [Rentals](skills/gpuniq-rent-gpu) | Check the end time of my existing rental. |
| [Serve a model](skills/gpuniq-deploy-model) | Size a public model on vLLM and quote the machine before launch. |
| [ComfyUI](skills/gpuniq-comfyui) | Find a preloaded image editing workflow with enough disk space. |
| [Training](skills/gpuniq-training) | Plan a resumable LoRA job with a two-hour limit. |

| API skill | Try asking |
| --- | --- |
| [Model selection](skills/gpuniq-models) | Compare available vision models for large documents. |
| [LLM API](skills/gpuniq-llm) | Add a server-side streaming chat client and an offline test. |
| [Migration](skills/gpuniq-migrate) | Audit OpenAI SDK calls and propose a reversible migration. |
| [Costs](skills/gpuniq-cost-optimizer) | Compare a million input tokens with the cost of a dedicated GPU. |

## Development

Skills can be installed individually. Each contains its own instructions and any needed references. Python 3.10+ runs the optional offline tools for pricing, palette export and captions. Local clip assembly also requires FFmpeg with libx264 and ffprobe. No helper sends files over the network.

Run `python3 -B -m unittest discover -s tests -v` from the repository root. See [scenario checks](tests/scenarios.md) for behavioral examples. See [credits](NOTICE.md) and [MIT license](LICENSE).
