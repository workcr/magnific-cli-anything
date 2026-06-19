# CLI-Anything Magnific

Agent-native command-line harness for the Magnific remote MCP server.

Magnific's MCP server is hosted at `https://mcp.magnific.com` and uses OAuth. This harness keeps agent prompts small by exposing a narrow CLI over the MCP tool names instead of asking agents to load the full MCP schema each time.

## How It Works

This project exposes a small CLI over Magnific's MCP tools:

```text
agent -> cli-anything-magnific -> mcpc -> https://mcp.magnific.com
```

Agents call short, stable commands such as `image generate` and `video generate`. The CLI handles OAuth sessions through `mcpc`, forwards requests to Magnific's MCP server, and returns JSON that agents can parse without loading the full MCP schema or model catalog into the prompt.

This reduces agent prompt/context token usage. It does not change Magnific generation cost, credits, account plan behavior, or model availability.

## Install From Source

```bash
git clone https://github.com/workcr/magnific-cli-anything.git
cd magnific-cli-anything
npm install
python3 -m pip install -e .
```

`npm install` installs `mcpc`, the MCP command-line client used as the transport layer. `pip install -e .` installs the Python CLI entry points:

```bash
cli-anything-magnific
magnific
```

## Authenticate

```bash
cli-anything-magnific auth
```

This launches the OAuth flow handled by `mcpc`. It stores its token state outside the prompt so agents can call Magnific later without carrying credentials in context.

If authentication succeeds, verify the session:

```bash
cli-anything-magnific test-auth --json
cli-anything-magnific balance --json
```

## Commands

```bash
cli-anything-magnific balance --json
cli-anything-magnific tools --json
cli-anything-magnific image models --json
cli-anything-magnific image generate --prompt "editorial product photo of a ceramic mug" --model imagen-nano-banana-2-flash --aspect-ratio 1:1 --resolution 2k --json
cli-anything-magnific video models --json
cli-anything-magnific video generate --prompt "slow dolly shot through a neon alley" --model bytedance-seedance-pro-2.0 --duration 5 --aspect-ratio 16:9 --resolution 720p --json
cli-anything-magnific wait creation_123 --json
cli-anything-magnific show creation_123 --json
cli-anything-magnific call images_upscale --args '{"creationIdentifier":"creation_123","scale":"2x"}' --json
```

From a cloned repository, agents can also use the launcher without activating a virtualenv:

```bash
bin/cli-anything-magnific tools --json
```

## Agent Notes

Use high-level subcommands first. Use `call TOOL --args JSON` only when a Magnific MCP tool is not covered by a convenience command.

The CLI always emits JSON when `--json` is set, and successful raw MCP responses are passed through as JSON when possible.

For best token savings, avoid calling `tools --json`, `image models --json`, or `video models --json` on every task. Cache preferred model slugs in the agent's own instructions and call the generation commands directly.

## Security

Do not commit `~/.mcpc`, shell history, browser cookies, OAuth callback URLs, or generated local virtual environments. OAuth tokens and client credentials are managed by `mcpc` outside this repository.

## CLI-Hub / registry

This is a standalone CLI-Anything harness. To list it on the
[CLI-Hub](https://hkuds.github.io/CLI-Anything/hub/), a registry entry was
submitted to [HKUDS/CLI-Anything](https://github.com/HKUDS/CLI-Anything) via a
registry-only PR — see [`hkuds-registry-entry.json`](./hkuds-registry-entry.json)
and their [CONTRIBUTING.md](https://github.com/HKUDS/CLI-Anything/blob/main/CONTRIBUTING.md).
