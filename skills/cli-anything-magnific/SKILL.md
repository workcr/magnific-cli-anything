---
name: cli-anything-magnific
description: Use Magnific.com through an agent-native CLI wrapper around the remote Magnific MCP server for image generation, video generation, upscaling, model discovery, and creation lookup.
---

# CLI-Anything Magnific

Use this skill when an agent needs Magnific.com image or video generation with low prompt/token overhead.

## Prerequisites

Install the harness:

```bash
git clone https://github.com/workcr/magnific-cli-anything.git
cd magnific-cli-anything
npm install
python3 -m pip install -e .
```

Authenticate once:

```bash
cli-anything-magnific auth
```

Magnific uses OAuth through `https://mcp.magnific.com`; do not ask the user for an API key.

Refresh the persistent MCP session if needed:

```bash
cli-anything-magnific connect --json
```

## Core Commands

Check account credits:

```bash
cli-anything-magnific balance --json
```

List image models:

```bash
cli-anything-magnific image models --json
```

Generate an image:

```bash
cli-anything-magnific image generate --prompt "clean product photo of a matte black espresso cup on brushed steel" --aspect-ratio 1:1 --json
```

List video models:

```bash
cli-anything-magnific video models --json
```

Generate a video:

```bash
cli-anything-magnific video generate --prompt "slow cinematic push-in on a futuristic city at sunrise" --duration 5 --aspect-ratio 16:9 --json
```

Wait for a creation:

```bash
cli-anything-magnific wait CREATION_IDENTIFIER --json
```

Fetch a creation:

```bash
cli-anything-magnific show CREATION_IDENTIFIER --json
```

Call any raw Magnific MCP tool:

```bash
cli-anything-magnific call images_upscale --args '{"identifier":"CREATION_IDENTIFIER","scale":2}' --json
```

## Agent Guidance

Prefer high-level commands over raw `call`.

Always use `--json` for machine-readable results.

When the command is not on PATH, use:

```bash
bin/cli-anything-magnific
```

Run `cli-anything-magnific tools --json` when you need the live MCP tool list. The Magnific MCP server is the source of truth.

Use `--extra '{"key":"value"}'` on generation commands when the selected model needs a parameter not exposed as a first-class CLI flag.
