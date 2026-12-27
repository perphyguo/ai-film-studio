"""Wrapper around the SCNet desktop client CLI (scnet.cmd)."""
import json
import os
import subprocess
import sys

CLI = os.path.join(os.environ.get("APPDATA", ""), "scnet-client", "cli", "scnet.cmd")


def run_cli(args, timeout=180):
    proc = subprocess.run(
        ["cmd", "/c", CLI] + args,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        timeout=timeout,
    )
    return proc.stdout


def invoke(method, payload, timeout=180):
    tmp = os.path.join(os.environ.get("TEMP", "."), "_scnet_in_%d.json" % os.getpid())
    with open(tmp, "w", encoding="utf-8") as fh:
        json.dump(payload, fh, ensure_ascii=False)
    args = ["invoke", method, "--input-file", tmp,
            "--confirm-network", "--confirm-write", "--timeout", str(timeout * 1000)]
    return run_cli(args, timeout=timeout + 20)


if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "caps":
        sys.stdout.write(run_cli(["capabilities", sys.argv[2], "--schemas"], timeout=60))
    elif cmd == "invoke":
        print(invoke(sys.argv[2], json.loads(sys.argv[3])))
    elif cmd == "open":
        limit = int(sys.argv[3]) if len(sys.argv) > 3 else 30
        print(run_cli(["invoke", "sessions.open", "--input-file", sys.argv[4]]))
