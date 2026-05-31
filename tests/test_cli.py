from click.testing import CliRunner

from magnific_cli_anything import cli
from magnific_cli_anything import bridge


def test_call_requires_json_object() -> None:
    result = CliRunner().invoke(cli.main, ["call", "images_generate", "--args", "[]"])
    assert result.exit_code != 0
    assert "--args must be a JSON object" in result.output


def test_image_generate_builds_arguments(monkeypatch) -> None:
    captured = {}

    def fake_call_tool(tool, arguments=None):
        captured["tool"] = tool
        captured["arguments"] = arguments
        return type(
            "Result",
            (),
            {"data": {"ok": True}, "stdout": "", "stderr": "", "returncode": 0},
        )()

    monkeypatch.setattr(cli.bridge, "call_tool", fake_call_tool)
    result = CliRunner().invoke(
        cli.main,
        [
            "image",
            "generate",
            "--prompt",
            "test prompt",
            "--aspect-ratio",
            "1:1",
            "--resolution",
            "2k",
            "--extra",
            '{"seed":42}',
            "--json",
        ],
    )
    assert result.exit_code == 0
    assert captured == {
        "tool": "images_generate",
        "arguments": {"prompt": "test prompt", "aspectRatio": "1:1", "resolution": "2k", "seed": 42},
    }


def test_video_generate_builds_arguments(monkeypatch) -> None:
    captured = {}

    def fake_call_tool(tool, arguments=None):
        captured["tool"] = tool
        captured["arguments"] = arguments
        return type(
            "Result",
            (),
            {"data": {"ok": True}, "stdout": "", "stderr": "", "returncode": 0},
        )()

    monkeypatch.setattr(cli.bridge, "call_tool", fake_call_tool)
    result = CliRunner().invoke(
        cli.main,
        [
            "video",
            "generate",
            "--prompt",
            "test clip",
            "--duration",
            "5",
            "--resolution",
            "720p",
            "--reference",
            "image:creation:abc123",
            "--json",
        ],
    )
    assert result.exit_code == 0
    assert captured == {
        "tool": "video_generate",
        "arguments": {
            "video": {
                "clips": [
                    {
                        "prompt": "test clip",
                        "duration": 5.0,
                        "resolution": "720p",
                        "references": [{"type": "image", "url": "creation:abc123"}],
                    }
                ]
            }
        },
    }


def test_wait_and_show_use_live_schema_names(monkeypatch) -> None:
    calls = []

    def fake_call_tool(tool, arguments=None):
        calls.append((tool, arguments))
        return type(
            "Result",
            (),
            {"data": {"ok": True}, "stdout": "", "stderr": "", "returncode": 0},
        )()

    monkeypatch.setattr(cli.bridge, "call_tool", fake_call_tool)
    runner = CliRunner()
    assert runner.invoke(cli.main, ["wait", "creation_1", "--json"]).exit_code == 0
    assert runner.invoke(cli.main, ["show", "creation_1", "--json"]).exit_code == 0

    assert calls == [
        ("creations_wait", {"identifiers": ["creation_1"]}),
        ("creations_get", {"creationIdentifier": "creation_1"}),
    ]


def test_image_upscale_uses_live_schema_names(monkeypatch) -> None:
    captured = {}

    def fake_call_tool(tool, arguments=None):
        captured["tool"] = tool
        captured["arguments"] = arguments
        return type(
            "Result",
            (),
            {"data": {"ok": True}, "stdout": "", "stderr": "", "returncode": 0},
        )()

    monkeypatch.setattr(cli.bridge, "call_tool", fake_call_tool)
    result = CliRunner().invoke(cli.main, ["image", "upscale", "creation_1", "--scale", "4x", "--json"])

    assert result.exit_code == 0
    assert captured == {
        "tool": "images_upscale",
        "arguments": {"creationIdentifier": "creation_1", "scale": "4x"},
    }


def test_bridge_resolves_local_mcpc(monkeypatch, tmp_path) -> None:
    helper = tmp_path / "mcpc"
    helper.write_text("")
    monkeypatch.setattr(bridge.shutil, "which", lambda name: None)
    monkeypatch.setattr(bridge.os.path, "abspath", lambda path: str(helper))
    monkeypatch.setattr(bridge.os.path, "exists", lambda path: path == str(helper))

    captured = {}

    def fake_run(command, **kwargs):
        captured["command"] = command
        return type("Completed", (), {"stdout": "{}", "stderr": "", "returncode": 0})()

    monkeypatch.setattr(bridge.subprocess, "run", fake_run)
    monkeypatch.setattr(bridge, "ensure_session", lambda: None)
    bridge.list_tools()
    assert captured["command"][0] == str(helper)


def test_auth_uses_interactive_login(monkeypatch) -> None:
    calls = []

    def fake_interactive(args):
        calls.append(("interactive", args))
        return type(
            "Result",
            (),
            {"data": {"ok": True}, "stdout": "", "stderr": "", "returncode": 0},
        )()

    def fake_connect():
        calls.append(("connect", []))
        return type(
            "Result",
            (),
            {"data": {"ok": True}, "stdout": "", "stderr": "", "returncode": 0},
        )()

    monkeypatch.setattr(bridge, "_run_interactive", fake_interactive)
    monkeypatch.setattr(bridge, "connect", fake_connect)
    bridge.auth()

    assert calls == [
        ("interactive", ["login", "https://mcp.magnific.com", "--no-client-metadata-url"]),
        ("connect", []),
    ]
