"""Helper to send a prompt to the SCNet main session and read the reply."""
import json
import os
import subprocess
import sys
import time

CLI = os.path.join(os.environ["APPDATA"], "scnet-client", "cli", "scnet.cmd")
SID = "01a2adb1-f7eb-71f5-bbb4-e2e1ceb4f4a9"
TMP = os.environ.get("TEMP", ".")


def call(args, timeout=120):
    p = subprocess.run(["cmd", "/c", CLI] + args, capture_output=True, text=True,
                       encoding="utf-8", errors="replace", timeout=timeout)
    raw = (p.stdout or "").strip()
    if not raw:
        raw = (p.stderr or "").strip()
    i = raw.find("{")
    if i < 0:
        return None, raw
    try:
        return json.loads(raw[i:]), raw
    except Exception:
        return None, raw


def send(msg, mcp=None, approved=None, timeout=60):
    payload = {"sessionId": SID, "input": {"message": msg}}
    if mcp:
        payload["input"]["mcpServerIds"] = mcp
    if approved:
        payload["input"]["approvedWriteOperations"] = approved
    f = os.path.join(TMP, "scnet_prompt_payload.json")
    with open(f, "w", encoding="utf-8") as fh:
        json.dump(payload, fh, ensure_ascii=False)
    d, raw = call(["invoke", "chat.prompt", "--input-file", f,
                   "--confirm-network", "--confirm-write", "--timeout", str(timeout * 1000)],
                  timeout=timeout + 30)
    return d


def open_session(limit=80):
    f = os.path.join(TMP, "scnet_open_payload.json")
    with open(f, "w", encoding="utf-8") as fh:
        json.dump({"sessionId": SID, "messageLimit": limit}, fh)
    d, raw = call(["invoke", "sessions.open", "--input-file", f], timeout=40)
    return d


def wait_idle(polls=60, sleep=2):
    d = None
    for _ in range(polls):
        time.sleep(sleep)
        d = open_session()
        if d and d.get("ok") and not d["result"].get("busy"):
            return d
    return d


def show_last(d, maxlen=1800):
    msgs = d["result"]["messages"]
    m = msgs[-1]
    print("ROLE", m.get("role"))
    for b in m.get("blocks", []):
        t = b.get("type")
        if t == "text":
            print("TEXT:", b.get("text", "")[:maxlen])
        elif t == "toolCall":
            print("TOOL:", b.get("name"), json.dumps(b.get("arguments"), ensure_ascii=False)[:300])
            res = b.get("result") or {}
            for c in res.get("content", []):
                print("  ->", str(c.get("text", ""))[:maxlen])


if __name__ == "__main__":
    msg = sys.stdin.read()
    use_mcp = "--mcp" in sys.argv
    d = send(msg, mcp=["connector-lumacraft"] if use_mcp else None)
    print("SEND ok=", bool(d and d.get("ok")))
    if d and not d.get("ok"):
        print(json.dumps(d, ensure_ascii=False)[:600])
    d2 = wait_idle()
    show_last(d2, maxlen=int(os.environ.get("SHOWLEN", "1800")))
