#!/usr/bin/env python3
"""Refresh agy (Gemini CLI) OpenArt MCP Bearer header from the OpenArt CLI credential.

Why: agy's ~/.gemini/config/mcp_config.json only had {"url": ...} and agy CLI does
not run the OAuth PKCE flow that the Antigravity IDE does, so initialize returned
401 Unauthorized. OpenArt CLI keeps its own auto-refreshing OAuth credential at
~/.openart/cli-credentials.json with scope full_access; reusing it as the MCP
Bearer token is the smallest fix. The token is NEVER printed or copied into the
project tree.

Usage:  python agy_openart_mcp_refresh.py
Exit 0 = refreshed/OK, 1 = failure (message only, no secrets).
"""
import json
import os
import subprocess
import sys
from datetime import datetime, timedelta, timezone

CLI = os.path.expandvars(r"%LOCALAPPDATA%\Programs\openart\bin\openart.exe")
CRED = os.path.join(os.path.expanduser("~"), ".openart", "cli-credentials.json")
CFG = os.path.join(os.path.expanduser("~"), ".gemini", "config", "mcp_config.json")
URL = "https://mcp.openart.ai/mcp"


def load_cred():
    with open(CRED, encoding="utf-8") as f:
        return json.load(f)


def parse_expiry(value):
    # e.g. 2026-12-24T16:03:18.6477994+08:00 (7-digit fraction -> truncate)
    head = value[:26]
    try:
        return datetime.fromisoformat(head).astimezone()
    except ValueError:
        return datetime.fromisoformat(value[:19] + value[-6:]).astimezone()


def main():
    cred = load_cred()
    now = datetime.now(timezone.utc).astimezone()
    if parse_expiry(cred["expiry"]) - now < timedelta(minutes=5):
        # Any authenticated API call makes the CLI refresh its OAuth credential.
        subprocess.run([CLI, "account", "--json"], capture_output=True, timeout=90)
        cred = load_cred()
    token = cred.get("accessToken", "")
    if not token:
        print("FAIL: empty accessToken; run `openart login`")
        return 1
    with open(CFG, encoding="utf-8") as f:
        cfg = json.load(f)
    srv = cfg.setdefault("mcpServers", {}).setdefault("openart", {})
    if not (srv.get("url") or srv.get("serverUrl")):
        srv["url"] = URL
    srv["disabled"] = False
    srv.setdefault("headers", {})["Authorization"] = "Bearer " + token
    tmp = CFG + ".tmp"
    with open(tmp, "w", encoding="utf-8", newline="\n") as f:
        json.dump(cfg, f, ensure_ascii=False, indent=2)
        f.write("\n")
    os.replace(tmp, CFG)
    expiry = parse_expiry(cred["expiry"])
    print("OK: agy openart MCP header refreshed; expiry %s (in %d min)" %
          (expiry.strftime("%Y-%m-%d %H:%M %z"),
           int((expiry - now).total_seconds() // 60)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
