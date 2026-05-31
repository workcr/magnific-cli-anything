from __future__ import annotations

import json
import sys
from typing import Any

import click

from . import __version__
from . import bridge


def _print(payload: Any, *, as_json: bool) -> None:
    if as_json:
        click.echo(json.dumps(payload, indent=2, sort_keys=True))
        return
    if isinstance(payload, str):
        click.echo(payload)
    else:
        click.echo(json.dumps(payload, indent=2, sort_keys=True))


def _success(result: bridge.BridgeResult, *, as_json: bool) -> None:
    payload = result.data if result.data is not None else {"ok": True, "stdout": result.stdout}
    _print(payload, as_json=as_json)


def _args_json(value: str | None) -> dict[str, Any]:
    if not value:
        return {}
    try:
        parsed = json.loads(value)
    except json.JSONDecodeError as exc:
        raise click.BadParameter(f"invalid JSON: {exc}") from exc
    if not isinstance(parsed, dict):
        raise click.BadParameter("--args must be a JSON object")
    return parsed


def _optional_args(**kwargs: Any) -> dict[str, Any]:
    return {key: value for key, value in kwargs.items() if value is not None}


def _reference(value: str) -> dict[str, str]:
    if ":" not in value:
        return {"type": "image", "identifier": value}
    reference_type, identifier = value.split(":", 1)
    if not reference_type or not identifier:
        raise click.BadParameter("references must be IDENTIFIER or TYPE:IDENTIFIER")
    return {"type": reference_type, "identifier": identifier}


def _video_reference(value: str) -> dict[str, str]:
    if ":" not in value:
        return {"type": "image", "url": value}
    reference_type, url = value.split(":", 1)
    if not reference_type or not url:
        raise click.BadParameter("video references must be URL or TYPE:URL")
    return {"type": reference_type, "url": url}


@click.group(context_settings={"help_option_names": ["-h", "--help"]})
@click.version_option(__version__)
def main() -> None:
    """Agent-native CLI wrapper for Magnific's remote MCP server."""


@main.command()
@click.option("--json", "as_json", is_flag=True, help="Emit JSON output.")
def auth(as_json: bool) -> None:
    """Authenticate with Magnific OAuth."""
    _success(bridge.auth(), as_json=as_json)


@main.command()
@click.option("--json", "as_json", is_flag=True, help="Emit JSON output.")
def connect(as_json: bool) -> None:
    """Start or refresh the persistent Magnific MCP session."""
    _success(bridge.connect(), as_json=as_json)


@main.command("test-auth")
@click.option("--json", "as_json", is_flag=True, help="Emit JSON output.")
def test_auth(as_json: bool) -> None:
    """Verify stored Magnific OAuth credentials."""
    _success(bridge.test_auth(), as_json=as_json)


@main.command()
@click.option("--json", "as_json", is_flag=True, help="Emit JSON output.")
def tools(as_json: bool) -> None:
    """List live tools exposed by Magnific MCP."""
    _success(bridge.list_tools(), as_json=as_json)


@main.command()
@click.option("--json", "as_json", is_flag=True, help="Emit JSON output.")
def balance(as_json: bool) -> None:
    """Show Magnific account credit balance."""
    _success(bridge.call_tool("account_balance"), as_json=as_json)


@main.command()
@click.argument("tool")
@click.option("--args", "args_text", default="{}", help="JSON object passed to the MCP tool.")
@click.option("--json", "as_json", is_flag=True, help="Emit JSON output.")
def call(tool: str, args_text: str, as_json: bool) -> None:
    """Call any Magnific MCP tool by name."""
    _success(bridge.call_tool(tool, _args_json(args_text)), as_json=as_json)


@main.command()
@click.argument("identifier")
@click.option("--json", "as_json", is_flag=True, help="Emit JSON output.")
def wait(identifier: str, as_json: bool) -> None:
    """Wait for an in-progress creation to finish."""
    _success(bridge.call_tool("creations_wait", {"identifiers": [identifier]}), as_json=as_json)


@main.command()
@click.argument("identifier")
@click.option("--json", "as_json", is_flag=True, help="Emit JSON output.")
def show(identifier: str, as_json: bool) -> None:
    """Fetch a Magnific creation by identifier."""
    _success(bridge.call_tool("creations_get", {"creationIdentifier": identifier}), as_json=as_json)


@main.group()
def image() -> None:
    """Image generation, editing, model listing, and upscaling."""


@image.command("models")
@click.option("--json", "as_json", is_flag=True, help="Emit JSON output.")
def image_models(as_json: bool) -> None:
    """List Magnific image models."""
    _success(bridge.call_tool("images_models_list"), as_json=as_json)


@image.command("generate")
@click.option("--prompt", required=True, help="Image prompt.")
@click.option("--model", help="Magnific image model slug. Sent as MCP `mode`.")
@click.option("--aspect-ratio", help="Aspect ratio, for example 1:1 or 16:9.")
@click.option("--count", type=int, help="Number of images if supported by the chosen model.")
@click.option("--resolution", help="Resolution if supported by the chosen model, for example 1k or 4k.")
@click.option("--quality", help="Quality if supported by the chosen model, for example medium or high.")
@click.option("--reference", multiple=True, help="Reference as IDENTIFIER or TYPE:IDENTIFIER. Repeatable.")
@click.option("--extra", default="{}", help="Additional JSON object merged into the tool arguments.")
@click.option("--json", "as_json", is_flag=True, help="Emit JSON output.")
def image_generate(
    prompt: str,
    model: str | None,
    aspect_ratio: str | None,
    count: int | None,
    resolution: str | None,
    quality: str | None,
    reference: tuple[str, ...],
    extra: str,
    as_json: bool,
) -> None:
    """Generate an image using Magnific MCP."""
    args = _optional_args(
        prompt=prompt,
        mode=model,
        aspectRatio=aspect_ratio,
        count=count,
        resolution=resolution,
        quality=quality,
    )
    if reference:
        args["references"] = [_reference(item) for item in reference]
    args.update(_args_json(extra))
    _success(bridge.call_tool("images_generate", args), as_json=as_json)


@image.command("upscale")
@click.argument("identifier")
@click.option("--scale", type=click.Choice(["2x", "4x"]), help="Upscale factor.")
@click.option("--extra", default="{}", help="Additional JSON object merged into the tool arguments.")
@click.option("--json", "as_json", is_flag=True, help="Emit JSON output.")
def image_upscale(identifier: str, scale: str | None, extra: str, as_json: bool) -> None:
    """Upscale an existing Magnific creation."""
    args = _optional_args(creationIdentifier=identifier, scale=scale)
    args.update(_args_json(extra))
    _success(bridge.call_tool("images_upscale", args), as_json=as_json)


@main.group()
def video() -> None:
    """Video generation and model listing."""


@video.command("models")
@click.option("--json", "as_json", is_flag=True, help="Emit JSON output.")
def video_models(as_json: bool) -> None:
    """List Magnific video models."""
    _success(bridge.call_tool("video_models_list"), as_json=as_json)


@video.command("generate")
@click.option("--prompt", required=True, help="Video prompt.")
@click.option("--model", help="Magnific video model slug. Sent as MCP `slug`.")
@click.option("--duration", type=float, help="Duration in seconds if supported.")
@click.option("--aspect-ratio", help="Aspect ratio, for example 16:9 or 9:16.")
@click.option("--resolution", help="Resolution if supported by the chosen model, for example 720p or 1080p.")
@click.option("--sound-effects/--no-sound-effects", default=None, help="Enable or disable sound effects when supported.")
@click.option("--reference", multiple=True, help="Reference as URL or TYPE:URL. Repeatable.")
@click.option("--extra", default="{}", help="Additional JSON object merged into the tool arguments.")
@click.option("--json", "as_json", is_flag=True, help="Emit JSON output.")
def video_generate(
    prompt: str,
    model: str | None,
    duration: float | None,
    aspect_ratio: str | None,
    resolution: str | None,
    sound_effects: bool | None,
    reference: tuple[str, ...],
    extra: str,
    as_json: bool,
) -> None:
    """Generate a video using Magnific MCP."""
    clip = _optional_args(
        prompt=prompt,
        slug=model,
        duration=duration,
        aspectRatio=aspect_ratio,
        resolution=resolution,
        withSoundEffects=sound_effects,
    )
    if reference:
        clip["references"] = [_video_reference(item) for item in reference]
    clip.update(_args_json(extra))
    args = {"video": {"clips": [clip]}}
    _success(bridge.call_tool("video_generate", args), as_json=as_json)


def _entry() -> None:
    try:
        main()
    except bridge.BridgeError as exc:
        payload = {"ok": False, "error": str(exc), "stderr": exc.stderr, "returncode": exc.returncode}
        click.echo(json.dumps(payload, indent=2, sort_keys=True), err=True)
        sys.exit(exc.returncode or 1)


if __name__ == "__main__":
    _entry()
