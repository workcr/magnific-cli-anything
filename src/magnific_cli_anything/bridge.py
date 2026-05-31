from __future__ import annotations

import json
import os
import shutil
import shlex
import subprocess
from dataclasses import dataclass
from typing import Any


MAGNIFIC_MCP_URL = "https://mcp.magnific.com"
MAGNIFIC_SESSION = "@magnific"


class BridgeError(RuntimeError):
    def __init__(self, message: str, returncode: int | None = None, stderr: str = "") -> None:
        super().__init__(message)
        self.returncode = returncode
        self.stderr = stderr


@dataclass(frozen=True)
class BridgeResult:
    ok: bool
    command: list[str]
    data: Any
    stdout: str
    stderr: str
    returncode: int


def _mcpc_executable() -> str:
    executable = shutil.which("mcpc")
    if executable is not None:
        return executable
    local = os.path.abspath(
        os.path.join(os.path.dirname(__file__), "..", "..", "node_modules", ".bin", "mcpc")
    )
    return local if os.path.exists(local) else "mcpc"


def _run(args: list[str], *, timeout: int | None = None, input_text: str | None = None) -> BridgeResult:
    command = [_mcpc_executable(), *args]
    completed = subprocess.run(
        command,
        text=True,
        capture_output=True,
        timeout=timeout,
        input=input_text,
        check=False,
    )
    data: Any = None
    stdout = completed.stdout.strip()
    if stdout:
        try:
            data = json.loads(stdout)
        except json.JSONDecodeError:
            data = stdout
    if completed.returncode != 0:
        raise BridgeError(
            f"Magnific MCP command failed: {' '.join(shlex.quote(part) for part in command)}",
            returncode=completed.returncode,
            stderr=completed.stderr.strip(),
        )
    return BridgeResult(
        ok=True,
        command=command,
        data=data,
        stdout=stdout,
        stderr=completed.stderr.strip(),
        returncode=completed.returncode,
    )


def _run_interactive(args: list[str]) -> BridgeResult:
    command = [_mcpc_executable(), *args]
    completed = subprocess.run(command, check=False)
    if completed.returncode != 0:
        raise BridgeError(
            f"Magnific MCP command failed: {' '.join(shlex.quote(part) for part in command)}",
            returncode=completed.returncode,
        )
    return BridgeResult(
        ok=True,
        command=command,
        data={"ok": True},
        stdout="",
        stderr="",
        returncode=completed.returncode,
    )


def auth() -> BridgeResult:
    result = _run_interactive(["login", MAGNIFIC_MCP_URL, "--no-client-metadata-url"])
    connect()
    return result


def test_auth() -> BridgeResult:
    ensure_session()
    return _run(["--json", MAGNIFIC_SESSION, "ping"])


def list_tools() -> BridgeResult:
    ensure_session()
    return _run(["--json", MAGNIFIC_SESSION, "tools-list"])


def call_tool(tool: str, arguments: dict[str, Any] | None = None) -> BridgeResult:
    ensure_session()
    return _run(
        ["--json", MAGNIFIC_SESSION, "tools-call", tool],
        input_text=json.dumps(arguments or {}, separators=(",", ":")),
    )


def connect() -> BridgeResult:
    return _run(["connect", MAGNIFIC_MCP_URL, MAGNIFIC_SESSION])


def ensure_session() -> None:
    try:
        _run(["--json", MAGNIFIC_SESSION, "ping"], timeout=10)
    except BridgeError:
        connect()
