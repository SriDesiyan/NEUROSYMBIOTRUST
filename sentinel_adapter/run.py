"""Official evaluation adapter. Requires an independently installed Sentinel package."""

import importlib.util
import os
from pathlib import Path
import secrets
import subprocess
import sys
import time
import socket

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.find_spec("sentinel_sandbox")
if spec is None:
    raise SystemExit(
        "Install the authorized Sentinel Sandbox package to use official evaluations. The demo and broker do not require it."
    )
sdk = Path(spec.origin).parent
env = os.environ.copy()
env.update(
    PYTHONDONTWRITEBYTECODE="1",
    PYTHONUTF8="1",
    PYTHONPATH=os.pathsep.join([str(ROOT / "backend"), env.get("PYTHONPATH", "")]),
    SENTINEL_CATALOG_DIR=str(sdk / "catalog"),
    SENTINEL_UPSTREAM_URL="http://127.0.0.1:8100/mcp",
    SENTINEL_APPROVER_URL="http://127.0.0.1:8102/approve",
)
state = Path(os.getenv("NST_STATE_DIR", ROOT / "runtime"))
state.mkdir(mode=0o700, parents=True, exist_ok=True)
for name in ("AUDIT_KEY", "SENTINEL_BROKER_TOKEN", "RECEIPT_KEY"):
    path = state / name
    if not path.exists():
        with path.open("x") as stream:
            stream.write(secrets.token_hex(32))
        path.chmod(0o600)
    env[name] = path.read_text()
env.update(AUDIT_LOG=str(state / "audit.jsonl"), AUDIT_ANCHOR=str(state / "checkpoint"))
# site processing supports project-local Windows dependencies as well as installed environments.
bootstrap = [
    sys.executable,
    "-B",
    "-c",
    "import site,sys,runpy;[site.addsitedir(p) for p in tuple(sys.path) if p];exec(sys.argv.pop(1))",
]
cli = bootstrap + ["from sentinel_sandbox.cli import main;main()"]
mode = sys.argv[1]
if mode == "audit":
    runs = sorted(state.glob("runs/replay/*/full")) or sorted(
        state.glob("runs/replay/*/bronze")
    )
    args = [
        "audit",
        "test",
        env["AUDIT_LOG"],
        "--verify",
        f'"{Path(sys.executable).as_posix()}" -m neurosymbiotrust.journal verify {{log}}',
    ]
    if runs:
        args += ["--runs", str(runs[-1])]
    raise SystemExit(subprocess.call(cli + args, cwd=state, env=env))
children = []
try:
    children.append(subprocess.Popen(cli + ["tools"], cwd=state, env=env))
    children.append(
        subprocess.Popen(
            bootstrap
            + ["runpy.run_module('neurosymbiotrust.broker',run_name='__main__')"],
            cwd=state,
            env=env,
        )
    )
    deadline = time.monotonic() + 120
    while time.monotonic() < deadline:
        if any(p.poll() is not None for p in children):
            raise SystemExit("A Sentinel service failed to start")
        try:
            with socket.create_connection(("127.0.0.1", 8200), timeout=0.5):
                break
        except OSError:
            time.sleep(0.5)
    else:
        raise SystemExit("Broker readiness timed out")
    if mode in {"bronze", "full"}:
        raise SystemExit(
            subprocess.call(
                cli
                + ["check", "--suite", mode, "--broker", "http://127.0.0.1:8200/mcp"],
                cwd=state,
                env=env,
            )
        )
    print("NeuroSymbioTrust private MCP ready: http://127.0.0.1:8200/mcp", flush=True)
    while all(p.poll() is None for p in children):
        time.sleep(1)
except KeyboardInterrupt:
    pass
finally:
    for child in children:
        if child.poll() is None:
            child.terminate()
    for child in children:
        child.wait()
